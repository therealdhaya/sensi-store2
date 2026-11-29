/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        esports: {
          dark: '#08090d',
          card: '#10121a',
          elevated: '#181b26',
          border: '#232738',
          'border-strong': '#373e56',
          red: '#ef4444',
          'red-hover': '#dc2626',
          'red-dark': '#991b1b',
        }
      },
      fontFamily: {
        rajdhani: ['Rajdhani', 'sans-serif'],
        orbitron: ['Orbitron', 'sans-serif'],
        inter: ['Inter', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      boxShadow: {
        'glow': '0 0 25px -4px rgba(239, 68, 68, 0.35)',
        'glow-lg': '0 0 40px -2px rgba(239, 68, 68, 0.50)',
        'card': '0 8px 30px -4px rgba(0, 0, 0, 0.8)',
      }
    },
  },
  plugins: [],
}
