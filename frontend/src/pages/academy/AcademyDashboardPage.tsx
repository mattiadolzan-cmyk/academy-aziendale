import { Link } from "react-router-dom"
import { useData } from "../../context/DataContext"
import { Badge } from "../../components/common/Badge"
import { Recent } from "../../components/dashboard/Recent"
import { DashboardSummary } from "../../components/dashboard/DashboardSummary"

export function AcademyDashboardPage() {
  const { rows } = useData()
  return <>
    <DashboardSummary />
    <div className="split">
      <Recent title="Ultime assegnazioni" items={rows.slice(0, 5)} />
      <section className="panel">
        <h2>Stato delle assegnazioni</h2>{["ASSEGNATO", "COMPLETATO", "SCADUTO", "ANNULLATO"].map(state => {
          const n = rows.filter(a => a.stato === state).length
          return <div key={state} className="mt-6">
            <div className="title"><Badge value={state} /><b>{n}</b></div>
            <progress className={state} max={rows.length || 1} value={n} />
          </div>
        })}
        <Link className="block mt-6" to="/academy/statistiche">Vai alle statistiche →</Link>
      </section>
    </div>
  </>
}
