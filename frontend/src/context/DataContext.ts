import { createContext, useContext } from "react"
import { type User, type Course, type Assignment } from "../types/models"

export type Store = {
  admin: boolean, user: User, people: User[], courses: Course[], rows: Assignment[], root: string,
  run: (action: () => Promise<unknown>, to?: string) => Promise<void>, busy: boolean
}
export const Data = createContext<Store | null>(null)
export const useData = () => useContext(Data)!
