import { useState, useEffect } from "react"
import { type Group } from "../types/models"
import { getStatistics } from "../services/statisticsService"
import { useData } from "../context/DataContext"

export function useStatistics() {
  const { rows } = useData()
  const [v, set] = useState<Record<string, string>>({}), [groups, update] = useState<Group[]>(), [error, fail] = useState("")
  useEffect(() => {
    let live = true
    update(undefined); fail("")
    if (v.Dal && v.Al && v.Dal > v.Al) fail("Intervallo di date non valido")
    else getStatistics(v).then(data => { if (live) update(data) }).catch(e => { if (live) fail(e.message) })
    return () => { live = false }
  }, [v, rows])
  return { v, set, groups, error }
}
