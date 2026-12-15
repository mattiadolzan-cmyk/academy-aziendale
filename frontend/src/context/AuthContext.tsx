import { createContext, useContext, useState, useEffect, type ReactNode } from "react"
import { type User } from "../types/models"
import { authService } from "../services/authService"

import { tokenService } from "../services/tokenService"

type Auth = {
  user: User | null
  setUser: (u: User | null) => void
  expired: boolean
  logout: () => Promise<void>
}
const AuthContext = createContext<Auth>({ user: null, setUser: () => {}, expired: false, logout: async () => {} })
export const useAuth = () => useContext(AuthContext)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null), [loading, setLoading] = useState(true)
  const [expired, setExpired] = useState(false)
  async function logout() {
    try {
      await authService.logout()
    } finally {
      setUser(null)
    }
  }
  useEffect(() => {
    const clear = () => { setExpired(true); setUser(null) }
    window.addEventListener("expired", clear)
    if (tokenService.refresh()) {
      authService.me().then(setUser).catch(() => setUser(null)).finally(() => setLoading(false))
    } else setLoading(false)
    return () => window.removeEventListener("expired", clear)
  }, [])
  if (loading) return <main>Caricamento…</main>
  return <AuthContext.Provider value={{ user, expired, logout, setUser: u => { setExpired(false); setUser(u) } }}>{children}</AuthContext.Provider>
}
