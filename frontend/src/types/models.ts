export type Role = "DIPENDENTE" | "REFERENTE_ACADEMY"
export type User = { id: number, nome: string, cognome: string, email: string, ruolo: Role }
export type Course = { id: number, titolo: string, categoria: string, descrizione: string | null, durata_ore: string, attivo: boolean, obbligatorio: boolean }
export type Assignment = { id: number, corso_id: number, dipendente_id: number, corso: Course, dipendente: User, data_assegnazione: string, data_scadenza: string, data_completamento: string | null, stato: "ASSEGNATO" | "COMPLETATO" | "SCADUTO" | "ANNULLATO", giorni: number }
export type Group = { mese: string, categoria: string, numeroAssegnazioni: number, numeroCompletamenti: number, percentualeCompletamento: number }

export type Credentials = { email: string, password: string }
export type Registration = Credentials & Pick<User, "nome" | "cognome" | "ruolo">
export type CourseInput = Omit<Course, "id">
export type AssignmentInput = Pick<Assignment, "data_assegnazione" | "data_scadenza"> & {
  corso_id: number
  dipendente_id: number
}

export type Signup = Omit<Registration, "ruolo">

export interface TokenPair {
  access_token: string
  refresh_token: string
  token_type: "bearer"
  expires_in: number
}

export type LoginResult = TokenPair & { user: User }
