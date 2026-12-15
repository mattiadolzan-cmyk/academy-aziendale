import { useParams } from "react-router-dom"
import { openTask } from "../../utils/format"
import { useData } from "../../context/DataContext"
import { Missing } from "../Missing"
import { AssignmentForm } from "../../components/assignments/AssignmentForm"

export function AssignmentEditorPage() {
  const { id } = useParams()
  const assignment = useData().rows.find(item => item.id === Number(id))
  if (id && (!assignment || !openTask(assignment))) return <Missing />
  return <>
    <h1>{id ? "Modifica assegnazione" : "Nuova assegnazione"}</h1>
    <AssignmentForm a={assignment} />
  </>
}
