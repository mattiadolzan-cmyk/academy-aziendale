import { useState, type FormEvent } from "react"
import { Link, useLocation } from "react-router-dom"
import { ArrowRight } from "lucide-react"
import { authService } from "../../services/authService"
import { useAuth } from "../../context/AuthContext"
import { PasswordInput } from "./PasswordInput"

export function LoginForm() {
  const { state } = useLocation()
  const { setUser, expired } = useAuth()
  const [error, setError] = useState(expired ? "Sessione scaduta. Accedi di nuovo." : "")
  const [busy, setBusy] = useState(false)

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setBusy(true)
    setError("")
    const form = new FormData(e.currentTarget)
    try {
      setUser(await authService.login({ email: String(form.get("email")), password: String(form.get("password")) }))
    } catch (e) {
      setError((e as Error).message)
      setBusy(false)
    }
  }

  return <form onSubmit={submit}>
    <h2>Accedi</h2>
    {state?.registered && !error && <p role="status">Registrazione completata con successo</p>}
    <p>Usa le tue credenziali aziendali.</p>
    <label>Email<input name="email" type="email" autoComplete="username" required /></label>
    <PasswordInput login />
    {error && <p role="alert">{error}</p>}
    <button disabled={busy}>{busy ? "Accesso…" : "Accedi"}<ArrowRight size={18} /></button>
    <p className="mt-4">Non hai ancora un account? <Link to="/register">Registrati qui</Link></p>
  </form>
}
