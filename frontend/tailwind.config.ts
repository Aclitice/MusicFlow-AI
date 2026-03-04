import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        background: "#0a0a0f",
        surface: "#141420",
        "surface-hover": "#1c1c2e",
        border: "#2a2a3e",
        primary: "#6366f1",
        "primary-hover": "#818cf8",
        accent: "#a855f7",
        muted: "#6b7280",
        "text-primary": "#f1f5f9",
        "text-secondary": "#94a3b8",
      },
    },
  },
  plugins: [],
};

export default config;
