/** @type {import('tailwindcss').Config} */
export default {
  content: ["./src/**/*.{astro,html,js,jsx,md,mdx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        dark: {
          bg: "#15171c",
          card: "#1f232b",
          border: "#2e3440",
          text: "#e6e8ec",
          muted: "#9aa3b2",
          accent: "#5aa9ff",
        },
        rarity: {
          common: "#1f3d2c",
          uncommon: "#34391c",
          rare: "#45361a",
          "very-rare": "#4a2422",
        },
      },
      fontFamily: {
        sans: ['system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
