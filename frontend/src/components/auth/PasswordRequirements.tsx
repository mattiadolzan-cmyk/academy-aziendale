import { Check, X } from "lucide-react"
import type { validatePassword } from "../../utils/passwordValidation"

type Props = Pick<ReturnType<typeof validatePassword>, "requirements">

export function PasswordRequirements({ requirements }: Props) {
  return <ul id="password-rules" aria-label="Requisiti della password" aria-live="polite" className="mt-2 text-sm">
    {requirements.map(({ label, met }) => {
      const Icon = met ? Check : X
      return <li key={label} className={met ? "flex items-center gap-2 text-green-700" : "flex items-center gap-2 text-red-700"}>
        <Icon size={16} aria-hidden="true" />
        <span className="sr-only">{met ? "Soddisfatto" : "Da soddisfare"}</span>
        {label}
      </li>
    })}
  </ul>
}