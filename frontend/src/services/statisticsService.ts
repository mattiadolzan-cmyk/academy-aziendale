import { type Group } from "../types/models"
import { api } from "./api"

export function getStatistics(filters: Record<string, string>) {
  const params = new URLSearchParams()
  const names = { mese: "Mese", categoria: "Categoria", dipendenteId: "Dipendente", dataDa: "Dal", dataA: "Al" }
  for (const [key, name] of Object.entries(names)) {
    if (filters[name]) params.set(key, filters[name])
  }
  return api<Group[]>("/statistiche/academy?" + params)
}
