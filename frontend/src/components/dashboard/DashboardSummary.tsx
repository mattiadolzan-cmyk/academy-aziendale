import { BookOpen, Users, ClipboardList, CheckCircle2, Clock, Percent, AlertCircle } from "lucide-react"
import { percent } from "../../utils/format"
import { useData } from "../../context/DataContext"

export function DashboardSummary() {
  const { admin, user, people, courses, rows } = useData()
  const valid = rows.filter(a => a.stato !== "ANNULLATO")
  const done = valid.filter(a => a.stato === "COMPLETATO").length
  const late = valid.filter(a => a.stato === "SCADUTO").length
  const cards: [string, number | string, typeof Users][] = [
    [admin ? "Assegnazioni" : "Corsi assegnati", valid.length, ClipboardList], ["Completati", done, CheckCircle2], ["Scaduti", late, AlertCircle]]
  if (admin) cards.push(["Dipendenti", people.length, Users], ["Corsi attivi", courses.filter(c => c.attivo).length, BookOpen], ["Completamento", percent(done, valid.length), Percent])
  else cards.push(["Da completare", valid.length - done, Clock])
  return <>
    <small>DASHBOARD</small>
    <h1>Ciao, {user.nome}</h1>
    <p>{admin ? "Panoramica della formazione aziendale" : "Il tuo percorso formativo"} · Assegnazioni annullate escluse dai conteggi</p>
    <div className={"cards " + (admin ? "six" : "")}>{cards.map(([label, value, Icon]) => <div key={label} className="panel"><Icon /><p>{label}</p><strong>{value}</strong></div>)}</div>
  </>
}
