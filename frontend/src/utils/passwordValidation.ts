export function validatePassword(password: string) {
  const length = Array.from(password).length
  const requirements = [
    { label: "Almeno 8 caratteri", met: length >= 8 },
    { label: "Almeno una lettera maiuscola", met: /\p{Lu}/u.test(password) },
    { label: "Almeno un numero o un carattere speciale", met: /[\p{N}\p{P}\p{S}]/u.test(password) }
  ]
  const tooLong = length > 512
  return { requirements, tooLong, valid: !tooLong && requirements.every(item => item.met) }
}