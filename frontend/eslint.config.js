const babelParser = require("@babel/eslint-parser");
const js = require("@eslint/js");
const globals = require("globals");

module.exports = [
  js.configs.recommended,
  {
    files: ["src/**/*.js"],
    languageOptions: {
      parser: babelParser,
      sourceType: "module",
      globals: globals.browser,
    },
    rules: { semi: "error" },
  },
];
