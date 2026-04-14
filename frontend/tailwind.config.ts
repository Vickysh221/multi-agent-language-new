import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        parchment: "#f6efe4",
        ember: "#c85f34",
        ink: "#1f2523",
        moss: "#647067",
        card: "#fffaf2",
      },
      boxShadow: {
        soft: "0 18px 45px rgba(31, 37, 35, 0.08)",
      },
      fontFamily: {
        display: ["Georgia", "Times New Roman", "serif"],
        body: ["ui-sans-serif", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
} satisfies Config;
