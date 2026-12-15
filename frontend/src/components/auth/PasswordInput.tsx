type Props = {
  confirm?: boolean
  login?: boolean
  onChange?: (value: string) => void
}

export function PasswordInput({ confirm = false, login = false, onChange }: Props) {
  return <label>{confirm ? "Conferma password" : "Password"}
    <input type="password" required name={confirm ? "confirm" : "password"}
      aria-describedby={!confirm && !login ? "password-rules" : undefined}
      onChange={event => onChange?.(event.target.value)}
      autoComplete={login ? "current-password" : "new-password"} />
  </label>
}