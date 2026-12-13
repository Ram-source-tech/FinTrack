/** @type {import('tailwindcss').Config} */
export default { content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'], theme: { extend: { fontFamily: { sans: ['DM Sans','sans-serif'], display: ['Manrope','sans-serif'] }, colors: { ink: '#0b1020', panel: '#121a2c', mint: '#5eead4' }, boxShadow: { glow: '0 0 40px rgba(94,234,212,.10)' } } }, plugins: [] }
