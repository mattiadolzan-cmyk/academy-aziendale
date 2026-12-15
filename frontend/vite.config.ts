import { defineConfig, loadEnv } from "vite"
import react from "@vitejs/plugin-react"
import tailwindcss from "@tailwindcss/vite"

export default defineConfig(({ command, mode }) => {
  if (command === "build") {
    const env = loadEnv(mode, ".", ["VITE_API_URL", "RENDER"])
    const api = env.VITE_API_URL?.trim().replace(/\/+$/, "")
    if (env.RENDER === "true" || (api && api !== "/api")) {
      if (!api) throw Error("Impostare VITE_API_URL sul sito statico Render")
      const url = new URL(api)
      if (url.protocol !== "https:" || url.pathname !== "/api" || url.search || url.hash ||
          url.username || url.password || ["localhost", "127.0.0.1", "[::1]"].includes(url.hostname)) {
        throw Error("Usare l’URL HTTPS del Web Service con un solo suffisso /api")
      }
    }
  }
  return { plugins: [react(), tailwindcss()] }
})