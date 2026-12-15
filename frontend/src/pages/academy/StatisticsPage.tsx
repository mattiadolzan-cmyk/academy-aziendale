import { full, percent, categories } from "../../utils/format"
import { useData } from "../../context/DataContext"
import { Filters } from "../../components/common/Filters"
import { StatisticsChart } from "../../components/statistics/StatisticsChart"
import { StatisticsTable } from "../../components/statistics/StatisticsTable"
import { useStatistics } from "../../hooks/useStatistics"

export function StatisticsPage() {
  const { people, courses } = useData()
  const { v, set, groups, error } = useStatistics()
  const n = groups?.reduce((s, g) => s + g.numeroAssegnazioni, 0) || 0, d = groups?.reduce((s, g) => s + g.numeroCompletamenti, 0) || 0
  return <>
    <h1>Statistiche</h1>
    <p>Per mese di assegnazione e categoria. Sono inclusi i completamenti successivi ed escluse le assegnazioni annullate.</p>
    <Filters fields={{ Mese: "month", Dal: "date", Al: "date", Categoria: categories(courses), Dipendente: people.map(u => [String(u.id), full(u)]) }} values={v} set={set} />
    {error ? <p role="alert">{error}</p> : !groups ? "Caricamento…" : <>
      <section className="panel mb-5">
        <h2>Completamento complessivo · {percent(d, n)}</h2>
        <p>{d} su {n} assegnazioni</p>
        {n > 0 && <StatisticsChart groups={groups} />}</section>
      <StatisticsTable groups={groups} />
    </>}</>
}
