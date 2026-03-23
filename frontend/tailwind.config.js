/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        sidebar: "#0f0f0f",
        surface: "#1a1a1a",
        card: "#222222",
        border: "#2e2e2e",
        accent: "#7c6ff7",
        "accent-hover": "#6a5fe0",
        muted: "#666666",
      },
    },
  },
  plugins: [],
};

