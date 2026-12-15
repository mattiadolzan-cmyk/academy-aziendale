import { Navigate } from "react-router-dom"
import { type User } from "../../types/models"
import { useAuth } from "../../context/AuthContext"
import { AuthLayout } from "../../layouts/AuthLayout"
import { LoginForm } from "../../components/auth/LoginForm"

const home = (u: User) => (u.ruolo === "DIPENDENTE" ? "/dipendente" : "/academy") + "/dashboard"

export function LoginPage() {
  const { user } = useAuth()
  if (user) return <Navigate replace to={home(user)} />
  return <AuthLayout><LoginForm /></AuthLayout>
}
