import { useAuth } from "../context/AuthContext"
import { Missing } from "../pages/Missing"
import { DashboardLayout } from "../layouts/DashboardLayout"

export function RoleRoute({ admin }: { admin: boolean }) {
  const { user } = useAuth()
  if (!user || (user.ruolo === "REFERENTE_ACADEMY") !== admin) return <Missing forbidden />
  return <DashboardLayout user={user} admin={admin} />
}
