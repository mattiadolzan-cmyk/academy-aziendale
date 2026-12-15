import type { useNewPassword } from "../../hooks/useNewPassword"
import { PasswordInput } from "./PasswordInput"
import { PasswordRequirements } from "./PasswordRequirements"

export function NewPasswordFields({ fields }: { fields: ReturnType<typeof useNewPassword> }) {
  return <>
    <div>
      <PasswordInput onChange={fields.setPassword} />
      <PasswordRequirements requirements={fields.requirements} />
    </div>
    <PasswordInput confirm onChange={fields.setConfirmation} />
    {fields.error && <p role="alert">{fields.error}</p>}
  </>
}