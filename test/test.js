const PluginManager = require("../src/plugin-manager");

let passed = 0;
let failed = 0;

function assert(condition, msg) {
  if (condition) {
    console.log(`  PASS: ${msg}`);
    passed++;
  } else {
    console.error(`  FAIL: ${msg}`);
    failed++;
  }
}

console.log("Plugin Manager Tests\n");

// Test: register and list
console.log("# Register & List");
const pm = new PluginManager();
pm.register({ name: "test-a", version: "1.0.0", description: "A" });
pm.register({ name: "test-b", version: "2.0.0", description: "B" });
assert(pm.listPlugins().length === 2, "Should have 2 plugins registered");

// Test: duplicate registration
console.log("\n# Duplicate Registration");
let threw = false;
try {
  pm.register({ name: "test-a" });
} catch {
  threw = true;
}
assert(threw, "Should throw on duplicate plugin name");

// Test: hooks
console.log("\n# Hooks");
const pm2 = new PluginManager();
let hookCalled = false;
pm2.register({
  name: "hook-test",
  register(manager) {
    manager.addHook("test-hook", "hook-test", () => {
      hookCalled = true;
    });
  },
});
pm2.runHook("test-hook");
assert(hookCalled, "Hook should be called");

// Test: waterfall hooks
console.log("\n# Waterfall Hooks");
const pm3 = new PluginManager();
pm3.register({
  name: "upper",
  register(manager) {
    manager.addHook("transform", "upper", (v) => v.toUpperCase());
  },
});
pm3.register({
  name: "wrap",
  register(manager) {
    manager.addHook("transform", "wrap", (v) => `[${v}]`);
  },
});
const result = pm3.runHookWaterfall("transform", "hello");
assert(result === "[HELLO]", `Waterfall result should be "[HELLO]", got "${result}"`);

// Test: unregister
console.log("\n# Unregister");
const pm4 = new PluginManager();
let destroyCalled = false;
pm4.register({
  name: "removable",
  register(manager) {
    manager.addHook("x", "removable", () => {});
  },
  destroy() {
    destroyCalled = true;
  },
});
pm4.unregister("removable");
assert(pm4.listPlugins().length === 0, "Should have 0 plugins after unregister");
assert(destroyCalled, "Destroy should be called on unregister");

// Test: getPlugin
console.log("\n# Get Plugin");
const pm5 = new PluginManager();
pm5.register({ name: "findme", version: "3.0.0" });
assert(pm5.getPlugin("findme").version === "3.0.0", "Should find plugin by name");
assert(pm5.getPlugin("nope") === null, "Should return null for unknown plugin");

// Test: gemini plugin
console.log("\n# Gemini Plugin");
const geminiPlugin = require("../plugins/gemini-plugin");
assert(geminiPlugin.name === "gemini", "Gemini plugin should have name 'gemini'");

const extracted = geminiPlugin._internal.extractText({
  candidates: [{ content: { parts: [{ text: "hello " }, { text: "world" }] } }],
});
assert(extracted === "hello world", `extractText should join parts, got "${extracted}"`);

assert(
  geminiPlugin._internal.extractText({}) === "",
  "extractText should return '' for malformed response"
);

(async () => {
  const prevKey = process.env.GEMINI_API_KEY;
  delete process.env.GEMINI_API_KEY;
  let missingKeyThrew = false;
  try {
    await geminiPlugin._internal.generate("hi");
  } catch (e) {
    missingKeyThrew = /missing API key/i.test(e.message);
  }
  if (prevKey !== undefined) process.env.GEMINI_API_KEY = prevKey;
  assert(missingKeyThrew, "generate() should throw when GEMINI_API_KEY is missing");

  const pmG = new PluginManager();
  pmG.register(geminiPlugin);
  assert(
    typeof pmG.gemini?.generate === "function",
    "Gemini plugin should attach manager.gemini.generate"
  );
  assert(
    pmG.getPlugin("gemini") !== null,
    "Gemini plugin should be registered on the manager"
  );

  // Summary
  console.log(`\n---\nResults: ${passed} passed, ${failed} failed`);
  process.exit(failed > 0 ? 1 : 0);
})();
