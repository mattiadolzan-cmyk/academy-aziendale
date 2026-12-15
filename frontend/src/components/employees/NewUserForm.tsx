import { type FormEvent } from "react"
import { authService } from "../../services/authService"
import { useNewPassword } from "../../hooks/useNewPassword"
import { NewPasswordFields } from "../auth/NewPasswordFields"
import { useData } from "../../context/DataContext"

export function NewUserForm() {
  const fields = useNewPassword()
  const { run, busy } = useData()
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!fields.ready || busy) return
    const form = new FormData(e.currentTarget)
    const role = form.get("ruolo") === "REFERENTE_ACADEMY" ? "REFERENTE_ACADEMY" : "DIPENDENTE"
    run(() => authService.register({
      nome: String(form.get("nome")),
      cognome: String(form.get("cognome")),
      email: String(form.get("email")),
      password: fields.password,
      ruolo: role
    }))
  }
  return <form className="panel stack" onSubmit={submit}>
      <label>Nome<input name="nome" required maxLength={100} /></label>
      <label>Cognome<input name="cognome" required maxLength={100} /></label>
      <label>Email<input name="email" type="email" required /></label>
      <NewPasswordFields fields={fields} />
      <label>Ruolo<select name="ruolo">
        <option value="DIPENDENTE">Dipendente</option>
        <option value="REFERENTE_ACADEMY">Referente Academy</option>
      </select>
      </label>
      <button disabled={busy || !fields.ready}>Crea utente</button>
  </form>
}
