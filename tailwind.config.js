/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/**/*.{js,ts,jsx,tsx}',
    './components/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      fontFamily: {
        display: ['var(--font-display)'],
        body: ['var(--font-body)'],
      },
      colors: {
        cream: '#F5F0E8',
        charcoal: '#1A1A1A',
        blush: '#D4A5A5',
        sage: '#8FAF8F',
        gold: '#C9A84C',
      },
    },
  },
  plugins: [],
}
