import { useState } from "react"
import { Link } from "react-router-dom"
import { Plus } from "lucide-react"
import { full, openTask, categories } from "../../utils/format"
import { useData } from "../../context/DataContext"
import { Filters } from "../common/Filters"
import { AssignmentTable } from "./AssignmentTable"

export function AssignmentList({ deadlines = false }: { deadlines?: boolean }) {
  const { rows, courses, people, admin } = useData()
  const [v, set] = useState<Record<string, string>>({})
  const invalid = !!(v.Dal && v.Al && v.Dal > v.Al)
  const list = deadlines ? rows.filter(openTask).sort((a, b) => a.giorni - b.giorni) : rows.filter(a =>
    (!v.Dipendente || v.Dipendente === String(a.dipendente.id)) && (!v.Corso || v.Corso === String(a.corso.id)) &&
    (!v.Categoria || v.Categoria === a.corso.categoria) && (!v.Stato || v.Stato === a.stato || (v.Stato === "open" && openTask(a))) &&
    (!v.Dal || a.data_scadenza >= v.Dal) && (!v.Al || a.data_scadenza <= v.Al))
  const fields: Record<string, string | [string, string][]> = { Stato: [["open", "Da completare"], ["ASSEGNATO", "Assegnato"], ["COMPLETATO", "Completato"], ["SCADUTO", "Scaduto"], ["ANNULLATO", "Annullato"]], Categoria: categories(courses), Dal: "date", Al: "date" }
  if (admin) { fields.Dipendente = people.map(u => [String(u.id), full(u)]); fields.Corso = courses.map(c => [String(c.id), c.titolo]) }
  return <>
    <div className="title">
      <h1>{admin ? "Assegnazioni" : deadlines ? "Scadenze" : "I miei corsi"}</h1>{admin && <Link className="btn" to="nuova"><Plus />Nuova assegnazione</Link>}</div>
    {!deadlines && <><p>Le date filtrano per scadenza.</p><Filters fields={fields} values={v} set={set} /></>}
    {invalid ? <p role="alert">Intervallo di date non valido</p> : <AssignmentTable list={list} deadlines={deadlines} />}</>
}
