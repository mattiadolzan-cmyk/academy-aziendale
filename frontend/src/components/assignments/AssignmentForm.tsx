import { useState, type FormEvent } from "react"
import { Link } from "react-router-dom"
import { type Assignment } from "../../types/models"
import { full, today } from "../../utils/format"
import { assignmentService } from "../../services/assignmentService"
import { useData } from "../../context/DataContext"

export function AssignmentForm({ a }: { a?: Assignment }) {
  const { courses, people, run, busy } = useData()
  const [start, setStart] = useState(a?.data_assegnazione || today())
  const back = "/academy/assegnazioni"
  function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const body = {
      corso_id: Number(form.get("corso_id")),
      dipendente_id: Number(form.get("dipendente_id")),
      data_assegnazione: String(form.get("data_assegnazione")),
      data_scadenza: String(form.get("data_scadenza"))
    }
    run(() => assignmentService.save(body, a?.id), back)
  }
  return <form onSubmit={save} className="panel stack max-w-2xl">
      <label>Dipendente<select required name="dipendente_id" defaultValue={a?.dipendente.id || ""}>
        <option value="">Seleziona dipendente</option>{people.map(u => <option key={u.id} value={u.id}>{full(u)} · {u.email}</option>)}</select>
      </label>
      <label>Corso<select required name="corso_id" defaultValue={a?.corso.id || ""}>
        <option value="">Seleziona corso</option>{courses.filter(x => x.attivo || x.id === a?.corso.id).map(x => <option key={x.id} value={x.id}>{x.titolo}{!x.attivo && " (inattivo)"}</option>)}</select>
      </label>
      <label>Data di assegnazione<input required type="date" name="data_assegnazione" value={start} onChange={e => setStart(e.target.value)} />
      </label>
      <label>Data di scadenza<input required type="date" min={start} name="data_scadenza" defaultValue={a?.data_scadenza} />
      </label>
      <div className="actions">
        <button disabled={busy}>{busy ? "Salvataggio…" : "Salva"}</button>
        <Link to={back}>Indietro</Link>
      </div>
    </form>
}
