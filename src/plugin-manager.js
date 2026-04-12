const path = require("path");
const fs = require("fs");

class PluginManager {
  constructor() {
    this.plugins = new Map();
    this.hooks = new Map();
  }

  /**
   * Register a plugin. Each plugin must have: name, version, description, and a register() function.
   */
  register(plugin) {
    if (!plugin.name) {
      throw new Error("Plugin must have a name");
    }
    if (this.plugins.has(plugin.name)) {
      throw new Error(`Plugin "${plugin.name}" is already registered`);
    }

    this.plugins.set(plugin.name, plugin);

    // Let the plugin register its hooks
    if (typeof plugin.register === "function") {
      plugin.register(this);
    }

    return this;
  }

  /**
   * Unregister a plugin by name.
   */
  unregister(name) {
    if (!this.plugins.has(name)) {
      throw new Error(`Plugin "${name}" is not registered`);
    }

    const plugin = this.plugins.get(name);
    if (typeof plugin.destroy === "function") {
      plugin.destroy();
    }

    // Remove all hooks registered by this plugin
    for (const [hookName, handlers] of this.hooks) {
      this.hooks.set(
        hookName,
        handlers.filter((h) => h.pluginName !== name)
      );
    }

    this.plugins.delete(name);
    return this;
  }

  /**
   * Add a hook handler.
   */
  addHook(hookName, pluginName, handler) {
    if (!this.hooks.has(hookName)) {
      this.hooks.set(hookName, []);
    }
    this.hooks.get(hookName).push({ pluginName, handler });
    return this;
  }

  /**
   * Run a hook — calls every handler with the given args.
   */
  runHook(hookName, ...args) {
    const handlers = this.hooks.get(hookName) || [];
    handlers.forEach(({ handler }) => handler(...args));
  }

  /**
   * Run a waterfall hook — each handler transforms the value and passes it to the next.
   */
  runHookWaterfall(hookName, value, ...args) {
    const handlers = this.hooks.get(hookName) || [];
    return handlers.reduce(
      (current, { handler }) => handler(current, ...args),
      value
    );
  }

  /**
   * Auto-load all plugins from the plugins/ directory.
   */
  async loadPluginsFromDir(dir) {
    const pluginsDir = dir || path.join(__dirname, "..", "plugins");

    if (!fs.existsSync(pluginsDir)) {
      fs.mkdirSync(pluginsDir, { recursive: true });
      return;
    }

    const entries = fs.readdirSync(pluginsDir);
    for (const entry of entries) {
      const fullPath = path.join(pluginsDir, entry);
      const stat = fs.statSync(fullPath);

      let pluginModule;
      if (stat.isDirectory()) {
        pluginModule = require(fullPath);
      } else if (entry.endsWith(".js")) {
        pluginModule = require(fullPath);
      } else {
        continue;
      }

      this.register(pluginModule);
    }
  }

  /**
   * List all registered plugins.
   */
  listPlugins() {
    return Array.from(this.plugins.values()).map((p) => ({
      name: p.name,
      version: p.version || "0.0.0",
      description: p.description || "",
    }));
  }

  /**
   * Get a plugin by name.
   */
  getPlugin(name) {
    return this.plugins.get(name) || null;
  }
}

module.exports = PluginManager;
