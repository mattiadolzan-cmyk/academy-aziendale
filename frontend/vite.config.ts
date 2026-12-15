import { defineConfig, loadEnv } from "vite"
import react from "@vitejs/plugin-react"
import tailwindcss from "@tailwindcss/vite"

function buildApiUrl(value: string | undefined, render: boolean) {
  const api = value?.trim().replace(/\/+$/, "")
  if (!api || api === "/api") {
    if (render) throw Error("Impostare VITE_API_URL con l'indirizzo HTTPS del Web Service Render")
    return "/api"
  }
  if (!URL.canParse(api) || !/^https:\/\//i.test(api) || /[\s\\?#]/.test(api)) {
    throw Error("VITE_API_URL deve essere un URL HTTPS senza virgolette, spazi, query o frammenti")
  }
  const url = new URL(api)
  if (url.username || url.password || ["localhost", "127.0.0.1", "[::1]"].includes(url.hostname)) {
    throw Error("VITE_API_URL deve indicare un server pubblico senza credenziali")
  }
  if (url.pathname !== "/" && url.pathname !== "/api") {
    throw Error("Percorso VITE_API_URL non valido. Usare il dominio del backend con /api una sola volta")
  }
  return url.origin + "/api"
}

export default defineConfig(({ command, mode }) => {
  const plugins = [react(), tailwindcss()]
  if (command !== "build") return { plugins }

  // loadEnv dà precedenza alle variabili di processo rispetto ai file .env.
  const env = loadEnv(mode, ".", ["VITE_API_URL", "RENDER"])
  const api = buildApiUrl(env.VITE_API_URL, env.RENDER === "true")
  return { plugins, define: { "import.meta.env.VITE_API_URL": JSON.stringify(api) } }
})
