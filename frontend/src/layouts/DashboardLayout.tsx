import { useState, useEffect } from "react"
import { Outlet, useNavigate, useLocation } from "react-router-dom"
import { type User } from "../types/models"
import { useAuth } from "../context/AuthContext"
import { courseService } from "../services/courseService"
import { assignmentService } from "../services/assignmentService"
import { employeeService } from "../services/employeeService"
import { type Store, Data } from "../context/DataContext"
import { Header } from "../components/layout/Header"
import { Sidebar } from "../components/layout/Sidebar"

export function DashboardLayout({ user, admin }: { user: User, admin: boolean }) {
  const root = admin ? "/academy" : "/dipendente"
  const nav = useNavigate(), loc = useLocation()
  const [menu, setMenu] = useState(false), [busy, setBusy] = useState(false)
  const [error, setError] = useState(""), [notice, setNotice] = useState("")
  const [data, setData] = useState<Pick<Store, "people" | "courses" | "rows">>()
  const [version, refresh] = useState(0)
  useEffect(() => {
    let live = true
    setMenu(false); setError("")
    Promise.all([assignmentService.list(), courseService.list(), admin ? employeeService.list() : Promise.resolve([])])
      .then(([rows, courses, people]) => { if (live) setData({ rows, courses, people }) })
      .catch(e => { if (live) setError(e.message) })
    return () => { live = false }
  }, [loc.pathname, version, admin])
  useEffect(() => { const t = setTimeout(() => setNotice(""), 3500); return () => clearTimeout(t) }, [notice])
  function run(action: () => Promise<unknown>, to?: string) {
    return execute(action, () => {
      setNotice("Operazione completata")
      setData(undefined)
      refresh(n => n + 1)
      if (to) nav(to)
    })
  }

  const auth = useAuth()
  function logout() {
    return execute(auth.logout, () => {})
  }

  async function execute(action: () => Promise<unknown>, onSuccess: () => void) {
    setBusy(true); setError(""); setNotice("")
    try {
      await action()
      onSuccess()
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return <div className="shell">
    <Sidebar admin={admin} root={root} menu={menu} busy={busy}
      close={() => setMenu(false)} logout={logout} />
    <div className="min-w-0">
      <Header admin={admin} user={user} toggle={() => setMenu(!menu)} />
      <main>{error && <div role="alert">{error} <button onClick={() => refresh(n => n + 1)}>Riprova</button></div>}
        {notice && <div role="status">{notice}</div>}
        {data ? <Data.Provider value={{ ...data, admin, user, root, run, busy }}><Outlet key={loc.pathname} /></Data.Provider> : !error && "Caricamento…"}</main>
    </div>
  </div>
}
