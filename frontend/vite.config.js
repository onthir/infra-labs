import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The frontend talks to the Django API on its OWN origin (cross-origin),
// per the decoupled design -- see src/api.js. We deliberately do NOT proxy
// /api through Vite, so the cross-origin session + CSRF flow is exercised
// in development exactly as it will be in production.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
});
