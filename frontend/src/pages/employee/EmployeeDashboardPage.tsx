import { useData } from "../../context/DataContext"
import { Recent } from "../../components/dashboard/Recent"
import { DashboardSummary } from "../../components/dashboard/DashboardSummary"

export function EmployeeDashboardPage() {
  const { rows } = useData()
  const upcoming = rows.filter(a => a.stato === "ASSEGNATO").sort((a, b) => a.giorni - b.giorni)
  return <>
    <DashboardSummary />
    <div className="split">
      <Recent title="Corsi recenti" items={rows.slice(0, 5)} />
      <Recent title="Prossime scadenze" items={upcoming.slice(0, 5)} />
    </div>
  </>
}
