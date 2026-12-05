import type { Config } from "tailwindcss";

export default {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        forest: {
          950: "#0B1F14",
          900: "#122A1A",
          800: "#1A3A24",
          700: "#234B30",
          600: "#2F6340",
          500: "#3D7A4F",
        },
        ivory: {
          DEFAULT: "#FFFDF5",
          100: "#FFFDF5",
          200: "#F7F3E8",
          300: "#EDE6D4",
        },
        gold: {
          DEFAULT: "#D4AF37",
          soft: "#C9A84A",
          deep: "#A8892A",
        },
        leaf: "#5FAD5A",
      },
      fontFamily: {
        display: ["var(--font-display)", "Georgia", "serif"],
        sans: ["var(--font-sans)", "system-ui", "sans-serif"],
      },
      boxShadow: {
        soft: "0 12px 40px rgba(11, 31, 20, 0.18)",
      },
      keyframes: {
        kenburns: {
          "0%": { transform: "scale(1) translate(0, 0)" },
          "100%": { transform: "scale(1.08) translate(-1%, -1%)" },
        },
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(12px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "200% 0" },
          "100%": { backgroundPosition: "-200% 0" },
        },
      },
      animation: {
        kenburns: "kenburns 18s ease-in-out infinite alternate",
        fadeUp: "fadeUp 0.7s ease-out both",
        shimmer: "shimmer 1.6s linear infinite",
      },
    },
  },
  plugins: [],
} satisfies Config;
