import { Menu } from "lucide-react"
import { type User } from "../../types/models"
import { full } from "../../utils/format"

export function Header({ user, admin, toggle }: { user: User, admin: boolean, toggle: () => void }) {
  return <header>
        <button aria-label="Menu" className="toggle" onClick={toggle}><Menu /></button>
        <span className="avatar">{user.nome[0]}{user.cognome[0]}</span>
        <div><b>{full(user)}</b><p>{admin ? "Referente Academy" : "Dipendente"}</p></div>
      </header>
}
