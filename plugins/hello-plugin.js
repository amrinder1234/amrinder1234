/**
 * Hello Plugin — a sample plugin demonstrating the Superpowers plugin system.
 */
module.exports = {
  name: "hello",
  version: "1.0.0",
  description: "Greets users with a superpower hello",

  register(manager) {
    manager.addHook("greet", this.name, (ctx) => {
      console.log(`  [hello] Hey ${ctx.user}! You have superpowers!`);
    });

    manager.addHook("transform", this.name, (value) => {
      return value.toUpperCase();
    });
  },
};
