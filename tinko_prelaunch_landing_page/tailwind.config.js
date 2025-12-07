module.exports = {
  content: [
    "./index.html",
    "./*.html",
    "./dashboard/**/*.html"
  ],
  theme: {
    extend: {
      colors: {
        tinko: {
          blue: "#0044CC",
          dark: "#002a80",
          light: "#E6F0FF",
          text: "#0F172A",
          gray: "#64748B",
          orange: "#DE6B06"
        }
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', "sans-serif"],
        jakarta: ['"Plus Jakarta Sans"', "sans-serif"]
      },
      boxShadow: {
        premium: "0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03)",
        "premium-hover": "0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.025)"
      }
    }
  },
  plugins: []
};
