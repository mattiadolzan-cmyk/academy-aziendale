import { type User, type Credentials, type Registration, type Signup } from "../types/models"
import type { LoginResult } from "../types/models"
import { api, logout } from "./api"
import { tokenService } from "./tokenService"

export const authService = {
  me: () => api<User>("/utenti/me"),
  async login(body: Credentials) {
    const result = await api<LoginResult>("/utenti/login", "POST", body)
    tokenService.clear()
    tokenService.save(result)
    return result.user
  },
  logout,
  signup: (body: Signup) => api<User>("/utenti/signup", "POST", body),
  register: (body: Registration) => api<User>("/utenti/register", "POST", body)
}
