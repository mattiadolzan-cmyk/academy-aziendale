import { Link } from "react-router-dom"

export function Missing({ forbidden = false }) {
  return <section className="panel m-8">
    <h2>{forbidden ? "403 · Accesso negato" : "404 · Pagina non trovata"}</h2>
    <Link to="/">Torna alla dashboard</Link>
  </section>
}
