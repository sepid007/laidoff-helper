import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import { assertLoopbackBind } from "./loopback";

function refuseNonLoopback(): Plugin {
  return {
    name: "refuse-non-loopback",
    configureServer(server) {
      assertLoopbackBind(server.config.server.host);
    },
  };
}

export default defineConfig({
  plugins: [react(), refuseNonLoopback()],
  server: {
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
  test: {
    environment: "jsdom",
    setupFiles: "./tests/setup.ts",
    css: true,
  },
});
