import { type Assignment } from "../../types/models"

export function Remaining({ a }: { a: Assignment }) {
  return <span className={a.giorni < 0 ? "late" : ""}>{a.giorni === 0 ? "Oggi" : Math.abs(a.giorni) + (Math.abs(a.giorni) === 1 ? " giorno" : " giorni") + (a.giorni < 0 ? " di ritardo" : " alla scadenza")}</span>
}
