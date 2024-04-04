
const Path = require("path");
const pwd = process.env.PWD;
const projectPaths = [
  Path.join(pwd, "../blog_cms/templates/**/*.html"),
  Path.join(pwd, "../apps/*/templates/**/*.html"),
];

const contentPaths = [...projectPaths];

module.exports = {
  content: contentPaths,
  darkMode: 'class',
  theme: {
    container: {
      padding: {
        DEFAULT: '1.5rem',
        md: '2rem',
        lg: '4rem',
      },
      center: true,
    },
    extend: {
      colors: {
        // Coffee colors
        coffee: {
          light: '#D4A876',
          DEFAULT: '#8E583E',
          dark: '#5C342A',
        },
        // Techy colors
        code: {
          light: '#91D2F4',
          DEFAULT: '#61A5C2',
          dark: '#3A748F',
        },
        // Neutral colors
        neutral: {
          light: '#F4F4F4',
          DEFAULT: '#E5E5E5',
          dark: '#CCCCCC',
        },
      },
      fontFamily: {
        dm: ['DM Sans', 'sans-serif'],
        lora: ['Lora', 'serif'],
        orbitron: ['Orbitron', 'sans-serif'],
      },
    },
  },
  plugins: [
    require('@tailwindcss/typography'),
  ],
}
