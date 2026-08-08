/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        base: {
          950: '#05070d',
          900: '#0a0e1a',
          850: '#0d1220',
          800: '#111827',
          700: '#1a2234',
          600: '#26314a',
        },
        brand: {
          cyan: '#22d3ee',
          violet: '#8b5cf6',
          blue: '#3b82f6',
        },
        status: {
          low: '#34d399',
          medium: '#fbbf24',
          high: '#fb923c',
          emergency: '#fb7185',
        },
      },
      boxShadow: {
        glow: '0 0 0 1px rgba(139,92,246,0.15), 0 8px 40px -8px rgba(34,211,238,0.25)',
        card: '0 1px 0 0 rgba(255,255,255,0.04) inset, 0 20px 40px -20px rgba(0,0,0,0.55)',
      },
      backgroundImage: {
        'grid-glow':
          'radial-gradient(circle at 20% -10%, rgba(139,92,246,0.20), transparent 40%), radial-gradient(circle at 90% 10%, rgba(34,211,238,0.14), transparent 35%)',
        'aurora': 'linear-gradient(120deg, #22d3ee 0%, #8b5cf6 50%, #3b82f6 100%)',
      },
      keyframes: {
        float: { '0%,100%': { transform: 'translateY(0)' }, '50%': { transform: 'translateY(-6px)' } },
        pulseGlow: { '0%,100%': { opacity: 0.55 }, '50%': { opacity: 1 } },
        shimmer: { '0%': { backgroundPosition: '0% 50%' }, '100%': { backgroundPosition: '200% 50%' } },
      },
      animation: {
        float: 'float 5s ease-in-out infinite',
        pulseGlow: 'pulseGlow 2.4s ease-in-out infinite',
        shimmer: 'shimmer 3s linear infinite',
      },
    },
  },
  plugins: [],
};
