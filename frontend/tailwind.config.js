/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        background: {
          light: "#f8fafc",
          dark: "#030712"
        },
        card: {
          light: "rgba(255, 255, 255, 0.7)",
          dark: "rgba(17, 24, 39, 0.6)"
        },
        border: {
          light: "rgba(226, 232, 240, 0.8)",
          dark: "rgba(55, 65, 81, 0.4)"
        },
        brand: {
          50: "#eef2ff",
          100: "#e0e7ff",
          500: "#6366f1",
          600: "#4f46e5",
          700: "#4338ca",
          900: "#1e1b4b"
        }
      },
      backdropBlur: {
        xs: "2px",
      }
    },
  },
  plugins: [],
}
