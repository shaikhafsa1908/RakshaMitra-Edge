/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "rgb(var(--bg) / <alpha-value>)",
        surface: "rgb(var(--surface) / <alpha-value>)",
        surface2: "rgb(var(--surface2) / <alpha-value>)",
        line: "rgb(var(--line) / <alpha-value>)",
        ink: "rgb(var(--ink) / <alpha-value>)",
        muted: "rgb(var(--muted) / <alpha-value>)",
        brand: "rgb(var(--brand) / <alpha-value>)",
        violet: "rgb(var(--violet) / <alpha-value>)",
        ok: "rgb(var(--ok) / <alpha-value>)",
        warn: "rgb(var(--warn) / <alpha-value>)",
        danger: "rgb(var(--danger) / <alpha-value>)",
      },
      fontFamily: {
        sans: ['"Inter"', "ui-sans-serif", "system-ui", "Segoe UI", "Roboto", "Noto Sans", "Noto Sans Devanagari", "Noto Sans Telugu", "Noto Naskh Arabic", "sans-serif"],
        mono: ['"JetBrains Mono"', "ui-monospace", "SFMono-Regular", "Consolas", "monospace"],
      },
      boxShadow: { soft: "0 8px 30px -12px rgb(var(--shadow) / 0.35)", glow: "0 0 0 1px rgb(var(--brand) / 0.35), 0 10px 40px -12px rgb(var(--brand) / 0.45)" },
      borderRadius: { xl2: "1.25rem" },
    },
  },
  plugins: [],
};
