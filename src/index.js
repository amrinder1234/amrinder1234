const PluginManager = require("./plugin-manager");

const manager = new PluginManager();

// Auto-load all plugins from the plugins directory
manager.loadPluginsFromDir().then(() => {
  console.log("Superpowers activated!\n");

  // List registered plugins
  const plugins = manager.listPlugins();
  console.log(`Loaded ${plugins.length} plugin(s):`);
  plugins.forEach((p) => {
    console.log(`  - ${p.name} v${p.version}: ${p.description}`);
  });

  // Execute all plugin hooks
  console.log("\nRunning 'greet' hook:");
  manager.runHook("greet", { user: "Developer" });

  console.log("\nRunning 'transform' hook:");
  const result = manager.runHookWaterfall("transform", "hello world");
  console.log(`  Result: "${result}"`);
});
