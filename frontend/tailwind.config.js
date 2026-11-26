/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          bg: '#FAFAF9',          // Warm light background
          surface: '#FFFFFF',     // Crisp white cards
          surfaceAlt: '#F4F4F5',  // Subtle light gray surface
          border: '#E4E4E7',      // Clean border
          borderLight: '#F4F4F5',
          text: '#09090B',        // Deep dark slate text
          textMuted: '#71717A',   // Clean readable muted text
          amber: '#D97706',       // Warm primary amber
          amberHover: '#B45309',
          amberDim: 'rgba(217, 119, 6, 0.08)',
          amberGlow: 'rgba(217, 119, 6, 0.20)',
          cream: '#FFFBEB',       // Light amber pill background
          creamBorder: '#FDE68A',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['Fira Code', 'Consolas', 'monospace'],
      }
    },
  },
  plugins: [],
}
