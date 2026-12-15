import { Navigate, Outlet } from "react-router-dom"
import { useAuth } from "../context/AuthContext"

export function ProtectedRoute() { return useAuth().user ? <Outlet /> : <Navigate replace to="/login" /> }
