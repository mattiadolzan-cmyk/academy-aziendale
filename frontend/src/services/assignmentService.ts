import { type Assignment, type AssignmentInput } from "../types/models"
import { api } from "./api"

const endpoint = "/assegnazioni-corsi"

export const assignmentService = {
  list: () => api<Assignment[]>(endpoint),
  save: (body: AssignmentInput, id?: number) =>
    id ? api<Assignment>(endpoint + "/" + id, "PUT", body) : api<Assignment>(endpoint, "POST", body),
  cancel: (id: number) => api<Assignment>(endpoint + "/" + id + "/annulla", "PUT"),
  complete: (id: number) => api<Assignment>(endpoint + "/" + id + "/completa", "PUT")
}
