import { Link } from "react-router-dom"
import { type Assignment } from "../../types/models"
import { full, date } from "../../utils/format"
import { useData } from "../../context/DataContext"
import { Badge } from "../common/Badge"
import { Remaining } from "../assignments/Remaining"

export function Recent({ items, title }: { items: Assignment[], title: string }) {
  const { admin, root } = useData()
  const url = root + (admin ? "/assegnazioni" : "/corsi")
  return <section className="panel">
    <div className="title"><h2>{title}</h2><Link to={url}>Vedi tutti →</Link></div>
    {!items.length && <p>Nessun corso da mostrare.</p>}
    {items.map(a => <Link className="row" key={a.id} to={url + "/" + a.id}>
      <div>{a.corso.titolo}<p>{admin ? full(a.dipendente) : a.corso.categoria} · {date(a.data_scadenza)}</p></div>
      {title === "Prossime scadenze" ? <Remaining a={a} /> : <Badge value={a.stato} />}</Link>)}</section>
}
