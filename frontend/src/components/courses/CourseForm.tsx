import { type FormEvent } from "react"
import { Link } from "react-router-dom"
import { type Course } from "../../types/models"
import { categories } from "../../utils/format"
import { courseService } from "../../services/courseService"
import { useData } from "../../context/DataContext"

export function CourseForm({ c }: { c?: Course }) {
  const { courses, run, busy } = useData()
  const back = "/academy/corsi"
  function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    if (c?.attivo && !form.has("attivo") && !confirm("Disattivare il corso?")) return
    const body = {
      titolo: String(form.get("titolo")),
      descrizione: String(form.get("descrizione")),
      categoria: String(form.get("categoria")),
      durata_ore: String(form.get("durata_ore")),
      attivo: form.has("attivo"),
      obbligatorio: form.has("obbligatorio")
    }
    run(() => courseService.save(body, c?.id), back)
  }
  return <form onSubmit={save} className="panel stack max-w-2xl">
      <label>Titolo<input name="titolo" required pattern=".*\S.*" maxLength={255} defaultValue={c?.titolo} /></label>
      <label>Descrizione<textarea name="descrizione" rows={4} defaultValue={c?.descrizione || ""} /></label>
      <label>Categoria<input name="categoria" required pattern=".*\S.*" list="cats" maxLength={100} defaultValue={c?.categoria} />
      </label>
      <datalist id="cats">{categories(courses).map(([v]) => <option key={v}>{v}</option>)}</datalist>
      <label>Durata in ore<input type="number" step=".01" min=".01" max="9999.99" required name="durata_ore" defaultValue={c?.durata_ore} />
      </label>
      <label><input type="checkbox" name="obbligatorio" defaultChecked={c?.obbligatorio} /> Obbligatorio</label>
      <label><input type="checkbox" name="attivo" defaultChecked={c?.attivo ?? true} /> Attivo</label>
      <div className="actions">
        <button disabled={busy}>{busy ? "Salvataggio…" : "Salva"}</button>
        <Link to={back}>Indietro</Link>
      </div>
    </form>
}
