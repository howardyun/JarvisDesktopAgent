/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        "jarvis-bg": "#0d1117",
        "jarvis-card": "#161b22",
        "jarvis-border": "#30363d",
        "jarvis-text": "#c9d1d9",
        "jarvis-muted": "#8b949e",
        "jarvis-accent": "#58a6ff",
        "jarvis-green": "#3fb950",
        "jarvis-red": "#f85149",
      },
    },
  },
  plugins: [],
};
