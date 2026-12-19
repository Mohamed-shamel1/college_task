/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#F8F5EE",
        card: "#FFFDFA",
        primary: "#264D40",
        secondary: "#B98454",
        ink: "#242821",
        muted: "#687268",
        border: "#E5DFD4",
        bboa: "#A47551",
        apo: "#527CBA",
        sboa: "#398A70",
        aoo: "#D89A43",
        gja: "#9073BB",
      },
      borderRadius: {
        lab: "16px",
      },
      fontFamily: {
        en: ["Manrope", "system-ui", "sans-serif"],
        ar: ["Cairo", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 2px 10px rgba(36, 40, 33, 0.04)",
      },
    },
  },
  plugins: [],
};
