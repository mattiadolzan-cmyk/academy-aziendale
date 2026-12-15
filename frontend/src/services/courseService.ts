import { type Course, type CourseInput } from "../types/models"
import { api } from "./api"

export const courseService = {
  list: () => api<Course[]>("/corsi"),
  save: (body: CourseInput, id?: number) =>
    id ? api<Course>("/corsi/" + id, "PUT", body) : api<Course>("/corsi", "POST", body),
  deactivate: (id: number) => api<Course>("/corsi/" + id + "/disattiva", "PUT"),
  remove: (id: number) => api<void>("/corsi/" + id, "DELETE")
}
