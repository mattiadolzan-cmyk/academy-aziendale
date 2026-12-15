import { type Group } from "../../types/models"
import { Table } from "../common/Table"

export function StatisticsTable({ groups }: { groups: Group[] }) {
  return <Table empty={!groups.length} cols={["Mese", "Categoria", "Assegnazioni", "Completamenti", "Percentuale"]}>{groups.map(g => <tr key={g.mese + g.categoria}>
        <td>{g.mese}</td>
        <td>{g.categoria}</td>
        <td>{g.numeroAssegnazioni}</td>
        <td>{g.numeroCompletamenti}</td>
        <td>{g.percentualeCompletamento.toFixed(2).replace(".", ",")}%</td>
      </tr>)}</Table>
}
