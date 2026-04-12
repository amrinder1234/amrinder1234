# Superpowers

A plugin system that gives your app superpowers.

## Quick Start

```bash
npm start
```

## Creating a Plugin

Drop a `.js` file into the `plugins/` directory:

```js
module.exports = {
  name: "my-plugin",
  version: "1.0.0",
  description: "What it does",

  register(manager) {
    manager.addHook("greet", this.name, (ctx) => {
      console.log(`Hello ${ctx.user}!`);
    });
  },

  destroy() {
    // cleanup when unregistered
  },
};
```

## Plugin API

| Method | Description |
|---|---|
| `manager.addHook(name, pluginName, handler)` | Register a hook handler |
| `manager.runHook(name, ...args)` | Run all handlers for a hook |
| `manager.runHookWaterfall(name, value)` | Run handlers as a transform chain |
| `manager.register(plugin)` | Register a plugin |
| `manager.unregister(name)` | Remove a plugin |
| `manager.listPlugins()` | List all plugins |
| `manager.getPlugin(name)` | Get a plugin by name |

## Testing

```bash
npm test
```
