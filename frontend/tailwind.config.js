/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'Noto Sans Telugu', 'system-ui', 'sans-serif'],
      },
      colors: {
        navy: {
          950: '#050914',
          900: '#0A1124',
          850: '#0F1A34',
          800: '#152242',
          700: '#1E315C',
        },
        shield: {
          blue: '#3B82F6',
          cyan: '#06B6D4',
        },
      },
    },
  },
  plugins: [],
};
