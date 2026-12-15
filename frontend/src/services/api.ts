import type { TokenPair } from "../types/models"
import { tokenService as tokens } from "./tokenService"

const configured = import.meta.env.VITE_API_URL?.trim().replace(/\/+$/, "")
const base = configured || (import.meta.env.DEV ? "http://localhost:8000/api" : "/api")
const publicPaths = ["/utenti/login", "/utenti/signup", "/utenti/refresh", "/utenti/logout"]
let pending: Promise<void> | undefined
let closing = false

function send(path: string, method: string, body: unknown, access = "") {
  const headers = new Headers()
  if (body !== undefined) headers.set("Content-Type", "application/json")
  if (access) headers.set("Authorization", "Bearer " + access)
  return fetch(base + path, { method, headers, credentials: "omit", body: JSON.stringify(body) })
    .catch(() => { throw Error("Server non raggiungibile. Controlla la connessione.") })
}

function expire() {
  tokens.clear()
  window.dispatchEvent(new Event("expired"))
}

async function renew() {
  const refresh = tokens.refresh()
  if (!refresh) {
    expire()
    throw Error("Sessione scaduta")
  }
  const response = await send("/utenti/refresh", "POST", { refresh_token: refresh })
  if (!response.ok) {
    if (response.status === 401 && tokens.refresh() === refresh) expire()
    throw Error((await response.json()).detail || "Rinnovo non riuscito")
  }
  const pair: TokenPair = await response.json()
  if (tokens.refresh() === refresh) tokens.save(pair)
}

function refreshOnce() {
  if (closing) throw Error("Uscita in corso")
  if (!pending) pending = renew().finally(() => { pending = undefined })
  return pending
}

export async function logout() {
  closing = true
  try {
    await pending?.catch(() => undefined)
    const refresh = tokens.refresh()
    if (refresh) await api<void>("/utenti/logout", "POST", { refresh_token: refresh })
  } finally {
    tokens.clear()
    closing = false
  }
}

export async function api<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  const protectedCall = !publicPaths.includes(path)
  const session = tokens.session()
  if (protectedCall && tokens.expired()) await refreshOnce()
  if (session !== tokens.session() || (protectedCall && closing)) throw Error("Sessione terminata")

  const access = protectedCall ? tokens.access() : ""
  let res = await send(path, method, body, access)
  // Solo il 401 della dipendenza Bearer precede sempre l'esecuzione dell'operazione.
  if (protectedCall && res.status === 401 && session === tokens.session() && !closing) {
    if (tokens.access() === access) await refreshOnce()
    if (session === tokens.session() && !closing) {
      res = await send(path, method, body, tokens.access())
      if (res.status === 401 && session === tokens.session()) expire()
    }
  }
  if (res.status === 204) return undefined as T
  const data = await res.json()
  if (!res.ok) throw Error(data.detail || "Richiesta non riuscita")
  return data
}
