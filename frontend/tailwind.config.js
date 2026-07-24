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
        primary: {
          DEFAULT: '#2563EB',
          50: '#EFF6FF',
          100: '#DBEAFE',
          500: '#2563EB',
          600: '#1D4ED8',
          700: '#1E40AF',
        },
        secondary: {
          DEFAULT: '#4F46E5',
          600: '#4338CA',
        },
        accent: {
          DEFAULT: '#10B981',
          500: '#10B981',
          600: '#059669',
        },
        danger: {
          DEFAULT: '#EF4444',
          500: '#EF4444',
        },
        background: '#F8FAFC',
        card: '#FFFFFF',
        textDark: '#1E293B',
      },
      borderRadius: {
        'card': '16px',
        'default': '12px',
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      },
      boxShadow: {
        'soft': '0 10px 30px -10px rgba(37, 99, 235, 0.08)',
        'glass': '0 8px 32px 0 rgba(31, 38, 135, 0.07)',
      }
    },
  },
  plugins: [],
}
