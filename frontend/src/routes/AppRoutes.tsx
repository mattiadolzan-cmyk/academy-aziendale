import { Route, Routes, Navigate } from "react-router-dom"
import { LoginPage } from "../pages/auth/LoginPage"
import { RegisterPage } from "../pages/auth/RegisterPage"
import { ProtectedRoute } from "./ProtectedRoute"
import { RoleRoute } from "./RoleRoute"
import { Missing } from "../pages/Missing"
import { CoursesPage } from "../pages/academy/CoursesPage"
import { AssignmentsPage } from "../pages/academy/AssignmentsPage"
import { MyCoursesPage } from "../pages/employee/MyCoursesPage"
import { DeadlinesPage } from "../pages/employee/DeadlinesPage"
import { CourseDetailPage } from "../pages/CourseDetailPage"
import { AssignmentDetailPage } from "../pages/AssignmentDetailPage"
import { CourseEditorPage } from "../pages/academy/CourseEditorPage"
import { AssignmentEditorPage } from "../pages/academy/AssignmentEditorPage"
import { AcademyDashboardPage } from "../pages/academy/AcademyDashboardPage"
import { EmployeeDashboardPage } from "../pages/employee/EmployeeDashboardPage"
import { EmployeesPage } from "../pages/academy/EmployeesPage"
import { StatisticsPage } from "../pages/academy/StatisticsPage"

export function AppRoutes() {
  return <Routes>
    <Route path="/" element={<LoginPage />} />
    <Route path="/login" element={<LoginPage />} />
    <Route path="/register" element={<RegisterPage />} />
    <Route element={<ProtectedRoute />}>
      <Route path="academy" element={<RoleRoute admin />}>
        <Route index element={<Navigate to="dashboard" replace />} />
        <Route path="dashboard" element={<AcademyDashboardPage />} />
        <Route path="corsi" element={<CoursesPage />} />
        <Route path="corsi/nuovo" element={<CourseEditorPage />} />
        <Route path="corsi/:id" element={<CourseDetailPage />} />
        <Route path="corsi/:id/modifica" element={<CourseEditorPage />} />
        <Route path="dipendenti" element={<EmployeesPage />} />
        <Route path="statistiche" element={<StatisticsPage />} />
        <Route path="assegnazioni" element={<AssignmentsPage />} />
        <Route path="assegnazioni/nuova" element={<AssignmentEditorPage />} />
        <Route path="assegnazioni/:id" element={<AssignmentDetailPage />} />
        <Route path="assegnazioni/:id/modifica" element={<AssignmentEditorPage />} />
        <Route path="*" element={<Missing />} />
      </Route>
      <Route path="dipendente" element={<RoleRoute admin={false} />}>
        <Route index element={<Navigate to="dashboard" replace />} />
        <Route path="dashboard" element={<EmployeeDashboardPage />} />
        <Route path="corsi" element={<MyCoursesPage />} />
        <Route path="corsi/:id" element={<AssignmentDetailPage />} />
        <Route path="scadenze" element={<DeadlinesPage />} />
        <Route path="*" element={<Missing />} />
      </Route>
    </Route>
    <Route path="*" element={<Missing />} />
  </Routes>
}
