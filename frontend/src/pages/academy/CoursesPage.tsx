import { useState } from "react"
import { Link } from "react-router-dom"
import { Plus } from "lucide-react"
import { categories } from "../../utils/format"
import { useData } from "../../context/DataContext"
import { Filters } from "../../components/common/Filters"
import { CourseTable } from "../../components/courses/CourseTable"

export function CoursesPage() {
  const { courses } = useData()
  const [v, set] = useState<Record<string, string>>({})
  const list = courses.filter(c => c.titolo.toLowerCase().includes((v.Titolo || "").toLowerCase()) && (!v.Categoria || v.Categoria === c.categoria) && (!v.Stato || v.Stato === String(c.attivo)))
  return <>
    <div className="title"><h1>Catalogo corsi</h1><Link className="btn" to="nuovo"><Plus />Nuovo corso</Link></div>
    <Filters fields={{ Titolo: "search", Categoria: categories(courses),
      Stato: [["true", "Attivo"], ["false", "Inattivo"]] }} values={v} set={set} />
    <CourseTable list={list} />
  </>
}
