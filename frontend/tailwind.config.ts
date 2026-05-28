import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        line: "#e6e8ee",
        panel: "#ffffff",
        muted: "#f5f6f8",
        ink: "#1f2933",
        rise: "#d94b3d",
        fall: "#15946b",
        amber: "#c77722"
      }
    }
  },
  plugins: []
};

export default config;
