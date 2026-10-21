/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eef6f3',
          100: '#d8eae5',
          200: '#b4d5ce',
          300: '#91c3bb',
          400: '#70b4ac',
          500: '#24777c',
          600: '#155e63',
          700: '#114c50',
          800: '#123e42',
          900: '#153438',
        }
      }
    },
  },
  plugins: [],
}
