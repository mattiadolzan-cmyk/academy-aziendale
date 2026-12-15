import { useParams } from "react-router-dom"
import { CourseDetail } from "../components/courses/CourseDetail"
import { useData } from "../context/DataContext"
import { Missing } from "./Missing"

export function AssignmentDetailPage() {
  const { id } = useParams()
  const item = useData().rows.find(row => row.id === Number(id))
  return item ? <CourseDetail course={item.corso} assignment={item} /> : <Missing />
}
