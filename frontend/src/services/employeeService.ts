import { type User } from "../types/models"
import { api } from "./api"

export const employeeService = {
  list: () => api<User[]>("/dipendenti")
}
