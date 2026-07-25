import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Vite is the build tool / dev server for the React app.
// The `proxy` below forwards any request starting with "/api" to the
// FastAPI backend running on port 8000. This lets the frontend call
// "/api/topics/weakness" and avoids browser CORS errors during development.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        // strip the "/api" prefix before forwarding:
        // "/api/topics/weakness" -> "http://127.0.0.1:8000/topics/weakness"
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});