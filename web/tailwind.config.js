/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        mono: ['"Share Tech Mono"', 'monospace'],
        display: ['Rajdhani', 'sans-serif'],
      },
      colors: {
        x0: {
          bg:       '#030508',
          surface:  '#080d12',
          panel:    '#0c1219',
          border:   '#0f2a1a',
          green:    '#00ff6e',
          green2:   '#00cc58',
          dim:      '#1a4d2e',
          text:     '#c8f5d8',
          muted:    '#4a7a5a',
          red:      '#ff3a3a',
          yellow:   '#ffd700',
          cyan:     '#00e5ff',
          orange:   '#ff6b00',
        },
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'scanline': 'scanline 8s linear infinite',
        'flicker': 'flicker 0.15s infinite',
        'blink': 'blink 1s step-end infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
      },
      keyframes: {
        scanline: {
          '0%':   { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(100vh)' },
        },
        flicker: {
          '0%, 100%': { opacity: 1 },
          '50%':      { opacity: 0.95 },
        },
        blink: {
          '0%, 100%': { opacity: 1 },
          '50%':      { opacity: 0 },
        },
        glow: {
          '0%':   { textShadow: '0 0 4px #00ff6e, 0 0 8px #00ff6e' },
          '100%': { textShadow: '0 0 8px #00ff6e, 0 0 20px #00ff6e, 0 0 40px #00cc58' },
        },
      },
    },
  },
  plugins: [],
}