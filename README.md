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

## Gemini Plugin

Ships with a `gemini` plugin that integrates Google's Gemini API.

Set your key (never commit it):

```bash
export GEMINI_API_KEY=your-key-here
```

Use it through the plugin manager:

```js
const text = await manager.runHookWaterfall(
  "gemini:complete",
  "Explain how AI works in a few words"
);

// or directly:
const { text } = await manager.gemini.generate("Hello, Gemini");
```

Options: `{ model, apiKey, host, generationConfig }`. Defaults to `gemini-flash-latest`.

## Testing

```bash
npm test
```
