import { useState, type FormEvent } from "react"
import { Link, useNavigate } from "react-router-dom"
import { ArrowRight } from "lucide-react"
import { authService } from "../../services/authService"
import { useNewPassword } from "../../hooks/useNewPassword"
import { NewPasswordFields } from "./NewPasswordFields"

export function RegisterForm() {
  const fields = useNewPassword()
  const navigate = useNavigate()
  const [error, setError] = useState("")
  const [busy, setBusy] = useState(false)

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!fields.ready || busy) return
    const form = e.currentTarget
    const data = new FormData(form)
    setError("")
    setBusy(true)
    try {
      await authService.signup({
        nome: String(data.get("nome")).trim(),
        cognome: String(data.get("cognome")).trim(),
        email: String(data.get("email")),
        password: fields.password
      })
      navigate("/login", { replace: true, state: { registered: true } })
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return <form onSubmit={submit}>
    <h2>Registrati</h2>
    <p>Crea il tuo account dipendente.</p>
    <label>Nome<input name="nome" required pattern=".*\S.*" maxLength={100} autoComplete="given-name" /></label>
    <label>Cognome<input name="cognome" required pattern=".*\S.*" maxLength={100} autoComplete="family-name" /></label>
    <label>Email<input name="email" type="email" required maxLength={255} autoComplete="email" /></label>
    <NewPasswordFields fields={fields} />
    {error && <p role="alert">{error}</p>}
    <button disabled={busy || !fields.ready}>{busy ? "Registrazione…" : "Registrati"}<ArrowRight size={18} /></button>
    <p className="mt-4">Hai già un account? <Link to="/login">Accedi qui</Link></p>
  </form>
}
