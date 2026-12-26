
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
        coffee: {
          light: '#D4A876',
          DEFAULT: '#8E583E',
          dark: '#5C342A',
        },
        code: {
          light: '#91D2F4',
          DEFAULT: '#61A5C2',
          dark: '#3A748F',
        },
        neutral: {
          light: '#F4F4F4',
          DEFAULT: '#E5E5E5',
          dark: '#CCCCCC',
        },
      },
      typography: ({ theme }) => ({
        DEFAULT: {
          css: {
            // Matches the background of the highlight.js theme
            pre: { backgroundColor: '#23241f' },
            'pre code.hljs': { padding: 0 },
            '--tw-prose-body': theme('colors.coffee.dark'),
            '--tw-prose-headings': theme('colors.coffee.dark'),
            '--tw-prose-links': theme('colors.coffee.dark'),
            '--tw-prose-bold': theme('colors.coffee.dark'),
            '--tw-prose-invert-body': theme('colors.neutral.light'),
          },
        },
      }),
      fontFamily: {
        dm: ['DM Sans', 'sans-serif'],
        lora: ['Lora', 'serif'],
        orbitron: ['Orbitron', 'sans-serif'],
      },
    },
  },
  plugins: [
    require('@tailwindcss/typography'),
    require('@tailwindcss/forms'),
  ],
}
