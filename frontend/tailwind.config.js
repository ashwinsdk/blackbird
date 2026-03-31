/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{html,ts}"],
  theme: {
    extend: {
      colors: {
        ink: "#000000",
        panel: "#111111",
        line: "#ffffff",
        accent: "#00e6a8",
        danger: "#ff4f4f",
        warning: "#ffd166"
      },
      boxShadow: {
        brutal: "8px 8px 0 #ffffff"
      },
      fontFamily: {
        ui: ["Inter", "SF Pro Display", "system-ui", "sans-serif"]
      }
    }
  },
  plugins: []
};
