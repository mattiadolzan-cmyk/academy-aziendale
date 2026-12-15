import { type ReactNode } from "react"
import { Brand } from "../components/layout/Brand"

export function AuthLayout({ children }: { children: ReactNode }) {
  return <div className="login">
    <section>
      <Brand />
      <div><small>FORMAZIONE INTERNA</small><h1>Il tuo spazio<br />per crescere.</h1></div>
      <svg viewBox="0 0 540 240" aria-hidden="true">{Array.from({ length: 18 },
         (_, i) => <path key={i} d={`M-20 ${70 + i * 11} Q130 ${320 - i * 11} 275 ${130 + i * 4} T570 ${18 + i * 9}`}
          stroke="currentColor" fill="none" strokeWidth="2" />)}</svg>
    </section>
    {children}
  </div>
}
