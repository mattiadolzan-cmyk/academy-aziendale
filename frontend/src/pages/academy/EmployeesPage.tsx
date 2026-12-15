import { NewUserForm } from "../../components/employees/NewUserForm"
import { useState } from "react"
import { full, openTask } from "../../utils/format"
import { useData } from "../../context/DataContext"
import { Table } from "../../components/common/Table"

export function EmployeesPage() {
  const { people, rows } = useData()
  const [search, set] = useState(""), [show, toggle] = useState(false)
  const list = people.filter(u => (full(u) + " " + u.email).toLowerCase().includes(search.toLowerCase()))
  return <>
    <div className="title">
      <h1>Dipendenti</h1>
      <button onClick={() => toggle(!show)}>{show ? "Chiudi" : "Nuovo utente"}</button>
    </div>
    {show && <NewUserForm />}
    <label className="block my-5 max-w-md">Cerca per nome, cognome o email<input type="search" value={search} onChange={e => set(e.target.value)} />
    </label>
    <Table empty={!list.length} cols={["Nome", "Cognome", "Email", "Assegnati", "Completati"]}>{list.map(u => {
      const tasks = rows.filter(a => a.dipendente.id === u.id && a.stato !== "ANNULLATO")
      return <tr key={u.id}>
        <td>{u.nome}</td>
        <td>{u.cognome}</td>
        <td>{u.email}</td>
        <td>{tasks.length}</td>
        <td>{tasks.filter(a => !openTask(a)).length}</td>
      </tr>
    })}</Table>
  </>
}
