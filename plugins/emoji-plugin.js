/**
 * Emoji Plugin — adds emoji flair to transformed text.
 */
module.exports = {
  name: "emoji",
  version: "1.0.0",
  description: "Adds emoji superpowers to your text",

  register(manager) {
    manager.addHook("greet", this.name, (ctx) => {
      console.log(`  [emoji] Welcome ${ctx.user}! Superpowers activated!`);
    });

    manager.addHook("transform", this.name, (value) => {
      return `>>> ${value} <<<`;
    });
  },
};
