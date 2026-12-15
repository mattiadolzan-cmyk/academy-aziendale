import { defineConfig } from "@playwright/test"
export default defineConfig({
  testDir: "./e2e", workers: 1, timeout: 60000,
  use: { baseURL: "http://localhost:5174", channel: "msedge" },
  webServer: [
    {
      command: ".\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --port 8001", cwd: "../backend",
      env: { APP_ENV: "test", FRONTEND_URL: "http://localhost:5174" }, url: "http://localhost:8001/docs"
    },
    { command: "npm run dev -- --port 5174", env: { VITE_API_URL: "http://localhost:8001/api" }, url: "http://localhost:5174" }
  ]
})