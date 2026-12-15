import { Link } from "react-router-dom"
import { full, openTask, date, today } from "../../utils/format"
import { courseService } from "../../services/courseService"
import { assignmentService } from "../../services/assignmentService"
import { useData } from "../../context/DataContext"
import type { Course, Assignment } from "../../types/models"
import { Badge } from "../common/Badge"

type Props = { course: Course, assignment?: Assignment }

export function CourseDetail({ course: c, assignment: a }: Props) {
  const { rows, admin, run, busy, root } = useData()
  const catalog = !a
  const back = root + (catalog || !admin ? "/corsi" : "/assegnazioni")
  const linked = rows.some(x => x.corso.id === c.id)
  return <>
    <Link to={back}>← Torna all’elenco</Link>
    <h1>{c.titolo}</h1>
    <section className="panel stack">
      <Badge value={a ? a.stato : c.attivo ? "ATTIVO" : "INATTIVO"} />
      <b>{c.categoria} · {+c.durata_ore} ore · {c.obbligatorio ? "Obbligatorio" : "Facoltativo"}</b>
      <p className="whitespace-pre-line">{c.descrizione || "Nessuna descrizione"}</p>
      {a && <>
        <h2>{full(a.dipendente)}</h2>
        <p>Assegnato il {date(a.data_assegnazione)} · Scadenza {date(a.data_scadenza)} · Completato il {date(a.data_completamento)}</p>
      </>}
      <div className="actions">{admin && (!a || openTask(a)) && <Link className="btn" to="modifica">Modifica</Link>}
        {catalog && <>
          {c.attivo && <button className="light" disabled={busy} onClick={() => confirm("Disattivare il corso?") && run(() => courseService.deactivate(c.id))}>Disattiva</button>}
          {linked ? <p>Eliminazione bloccata per conservare le assegnazioni.</p> : <button className="danger" disabled={busy} onClick={() => confirm("Eliminare il corso?") && run(() => courseService.remove(c.id), back)}>Elimina</button>}</>}
        {a && openTask(a) && (admin ? <button disabled={busy} className="danger" onClick={() => confirm("Annullare l’assegnazione?") && run(() => assignmentService.cancel(a.id))}>Annulla assegnazione</button> :
          a.data_assegnazione <= today() && <button disabled={busy} onClick={() => confirm("Confermi il completamento?") && run(() => assignmentService.complete(a.id))}>Segna come completato</button>)}</div>
    </section>
  </>
}
