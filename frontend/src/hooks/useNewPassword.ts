import { useState } from "react"
import { validatePassword } from "../utils/passwordValidation"

export function useNewPassword() {
  const [password, setPassword] = useState("")
  const [confirmation, setConfirmation] = useState("")
  const { requirements, valid, tooLong } = validatePassword(password)
  const matches = password === confirmation
  return {
    password, setPassword, setConfirmation, requirements,
    ready: valid && matches,
    error: tooLong ? "La password non può superare 512 caratteri."
      : confirmation && !matches ? "Le password non coincidono." : ""
  }
}