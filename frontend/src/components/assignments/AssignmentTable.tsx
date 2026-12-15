import { Link } from "react-router-dom"
import { type Assignment } from "../../types/models"
import { full, openTask, date } from "../../utils/format"
import { useData } from "../../context/DataContext"
import { Badge } from "../common/Badge"
import { Table } from "../common/Table"
import { Remaining } from "./Remaining"

export function AssignmentTable({ list, deadlines }: { list: Assignment[], deadlines: boolean }) {
  const { root, admin } = useData()
  return <Table empty={!list.length} cols={[...(admin ? ["Dipendente"] : []), "Corso", "Categoria", ...(deadlines ? [] : ["Assegnato il"]), "Scadenza", "Stato", deadlines ? "Tempo" : "Completato il", "Azioni"]}>
      {list.map(a => {
        const url = root + (admin ? "/assegnazioni/" : "/corsi/") + a.id
        return <tr key={a.id}>{admin && <td>{full(a.dipendente)}</td>}
          <td><Link to={url}>{a.corso.titolo}</Link><p>{+a.corso.durata_ore} h</p></td>
          <td>{a.corso.categoria}</td>{!deadlines && <td>{date(a.data_assegnazione)}</td>}
          <td>{date(a.data_scadenza)}</td>
          <td><Badge value={a.stato} /></td>
          <td>{deadlines ? <Remaining a={a} /> : date(a.data_completamento)}</td>
          <td>
            <Link to={url}>Dettaglio</Link>{admin && openTask(a) && <Link className="block" to={url + "/modifica"}>Modifica</Link>}</td>
        </tr>
      })}</Table>
}
