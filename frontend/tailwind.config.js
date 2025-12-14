/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './public/**/*.html',
    './src/**/*.{vue,js,ts,jsx,tsx}'
  ],
  theme: {
    extend: {
      colors: {
        brand: '#4d6bfe',
        'brand-light': '#6b82ff',
        'brand-dark': '#3651e5',
        line: '#e5e7eb',
        subtle: '#f9fafb'
      }
    }
  },
  plugins: []
}

