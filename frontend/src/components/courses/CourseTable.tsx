import { Link } from "react-router-dom"
import { type Course } from "../../types/models"
import { Badge } from "../common/Badge"
import { Table } from "../common/Table"

export function CourseTable({ list }: { list: Course[] }) {
  return <Table empty={!list.length} cols={["Titolo", "Categoria", "Durata", "Obbligatorio", "Stato", "Azioni"]}>
      {list.map(c => <tr key={c.id}>
        <td><Link to={String(c.id)}>{c.titolo}</Link></td>
        <td>{c.categoria}</td>
        <td>{+c.durata_ore} h</td>
        <td>{c.obbligatorio ? "Sì" : "No"}</td>
        <td><Badge value={c.attivo ? "ATTIVO" : "INATTIVO"} /></td>
        <td><Link to={c.id + "/modifica"}>Modifica</Link> · <Link to={String(c.id)}>Dettaglio</Link></td>
      </tr>)}</Table>
}
