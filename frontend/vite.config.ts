import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Uses /college_task/ on GitHub Pages (GITHUB_ACTIONS=true) and relative base locally
export default defineConfig({
  base: process.env.GITHUB_ACTIONS ? "/college_task/" : "./",
  plugins: [react()],
  server: {
    port: 5173,
    host: "127.0.0.1",
  },
  build: {
    outDir: "dist",
    sourcemap: false,
  },
});
