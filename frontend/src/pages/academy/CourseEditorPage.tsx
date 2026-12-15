import { useParams } from "react-router-dom"
import { useData } from "../../context/DataContext"
import { Missing } from "../Missing"
import { CourseForm } from "../../components/courses/CourseForm"

export function CourseEditorPage() {
  const { id } = useParams()
  const course = useData().courses.find(item => item.id === Number(id))
  if (id && !course) return <Missing />
  return <>
    <h1>{id ? "Modifica corso" : "Nuovo corso"}</h1>
    <CourseForm c={course} />
  </>
}
