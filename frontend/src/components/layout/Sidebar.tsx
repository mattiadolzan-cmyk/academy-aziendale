import { NavLink } from "react-router-dom"
import { LayoutDashboard, BookOpen, CalendarDays, Users, ClipboardList, ChartColumn, LogOut } from "lucide-react"
import { Brand } from "./Brand"

type Props = {
  admin: boolean
  root: string
  menu: boolean
  busy: boolean
  close: () => void
  logout: () => void
}

export function Sidebar({ admin, root, menu, busy, close, logout }: Props) {
  const items: [string, string, typeof BookOpen][] = [["dashboard", "Dashboard", LayoutDashboard], ["corsi", admin ? "Catalogo corsi" : "I miei corsi", BookOpen]]
  if (admin) items.push(["dipendenti", "Dipendenti", Users], ["assegnazioni", "Assegnazioni", ClipboardList], ["statistiche", "Statistiche", ChartColumn])
  else items.push(["scadenze", "Scadenze", CalendarDays])
  return <aside className={menu ? "shown" : ""}>
      <Brand />
      <small>AREA {admin ? "ACADEMY" : "PERSONALE"}</small>
      {items.map(([path, label, Icon]) => <NavLink onClick={close} key={path} to={root + "/" + path}><Icon size={19} />{label}</NavLink>)}
      <button disabled={busy} onClick={logout}><LogOut size={18} />Logout</button>
    </aside>
}
