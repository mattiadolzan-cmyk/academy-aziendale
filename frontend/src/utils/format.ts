import { type User, type Course, type Assignment } from "../types/models"

export const full = (u: User) => u.nome + " " + u.cognome
export const openTask = (a: Assignment) => ["ASSEGNATO", "SCADUTO"].includes(a.stato)
export const date = (v: string | null) => v ? v.split("-").reverse().join("/") : "—"
export const today = () => new Date().toLocaleDateString("sv-SE")
export const percent = (n: number, d: number) => (d ? n * 100 / d : 0).toFixed(2).replace(".", ",") + "%"
export const categories = (courses: Course[]) => Array.from(new Set(courses.map(c => c.categoria))).sort().map(x => [x, x] as [string, string])
