import type { TokenPair } from "../types/models"

const key = "academy.refresh"
let access = ""
let expiresAt = 0
let generation = 0

export const tokenService = {
  session: () => generation,
  access: () => access,
  refresh: () => sessionStorage.getItem(key),
  expired: () => Date.now() >= expiresAt,
  save(pair: TokenPair) {
    sessionStorage.setItem(key, pair.refresh_token)
    access = pair.access_token
    expiresAt = Date.now() + pair.expires_in * 1000
  },
  clear() {
    generation++
    access = ""
    expiresAt = 0
    sessionStorage.removeItem(key)
  }
}
