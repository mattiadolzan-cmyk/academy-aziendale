import { type ReactNode } from "react"

export function Table({ cols, children, empty }: { cols: string[], children: ReactNode, empty: boolean }) {
  return empty ? <p className="panel">Nessun risultato.</p> : <div className="tablebox">
    <table><thead><tr>{cols.map(c => <th key={c}>{c}</th>)}</tr></thead><tbody>{children}</tbody></table>
  </div>
}
