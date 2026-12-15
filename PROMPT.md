# SIMULAZIONE ESAME ITS — ACADEMY AZIENDALE

## 1. Ruolo e obiettivo

Agisci come Senior Full Stack Developer, Software Architect e QA Engineer.

Devi progettare, sviluppare, testare e documentare un'applicazione web full stack per una simulazione d'esame ITS.

Titolo del progetto:

**Academy aziendale: gestione di percorsi formativi interni**

L'applicazione deve permettere a un'azienda di gestire la formazione interna dei propri dipendenti attraverso un catalogo di corsi, un sistema di assegnazioni, la gestione delle scadenze e statistiche sui completamenti.

La valutazione avverrà principalmente attraverso il comportamento osservabile dell'applicazione dal frontend.

Tutte le funzionalità obbligatorie devono quindi essere realmente utilizzabili attraverso l'interfaccia grafica.

Il progetto deve essere completo, funzionante, semplice da avviare e facilmente spiegabile durante un esame.

Non sviluppare un'architettura enterprise inutilmente complessa.

## 2. Ambiente di sviluppo

Il progetto viene sviluppato su Windows utilizzando:

- Visual Studio Code.
- Windows PowerShell.
- Codex CLI.
- PostgreSQL installato localmente.
- pgAdmin 4.

La cartella corrente è quella dedicata alla simulazione d'esame.

Prima di iniziare:

- Analizza i file già presenti.
- Verifica la versione di Python.
- Verifica la versione di Node.js e npm.
- Verifica la disponibilità di Git.
- Verifica che PostgreSQL sia installato e in esecuzione.
- Verifica la possibilità di connettersi al database.
- Non eliminare file esistenti senza autorizzazione.
- Non reinstallare strumenti già funzionanti.
- Segnala eventuali dipendenze mancanti.

Se sono necessarie credenziali PostgreSQL, chiedimi di inserirle nel file `.env` locale.

Non inserire password reali nel codice sorgente o nel repository Git.

## 3. Stack tecnologico obbligatorio

### Frontend

- React.
- Vite.
- TypeScript.
- React Router.
- Tailwind CSS.
- Axios oppure Fetch API.
- Recharts per i grafici.
- Lucide React per le icone.

Il frontend deve essere una Single Page Application con Client-Side Rendering.

Non utilizzare Next.js o Server-Side Rendering.

### Backend

- Python.
- FastAPI.
- SQLAlchemy 2.0.
- Psycopg 3.
- Pydantic.
- Alembic.
- JWT.
- Argon2.
- Pytest.

### Database

Utilizza esclusivamente PostgreSQL come database relazionale.

Il database deve essere realmente utilizzato per la persistenza dei dati.

Non utilizzare database NoSQL, database simulati, dati salvati in JSON o localStorage come sostituti del database.

### Documentazione API

Utilizza Swagger/OpenAPI, integrato in FastAPI.

### Infrastruttura

L'applicazione deve funzionare localmente senza richiedere obbligatoriamente Docker.

Docker Compose può essere predisposto come miglioramento opzionale dopo aver verificato il funzionamento dell'applicazione locale.

## 4. Modalità di lavoro

Prima di implementare il progetto crea:

- `AGENTS.md`: regole di sviluppo del progetto.
- `REQUIREMENTS.md`: requisiti funzionali e tecnici.
- `ROADMAP.md`: piano di implementazione.
- `CHECKLIST.md`: checklist dei requisiti.
- `README.md`: documentazione da aggiornare durante lo sviluppo.

Successivamente procedi autonomamente con l'implementazione.

Non fermarti alla sola progettazione.

Non chiedere conferma dopo ogni singola fase.

Chiedi il mio intervento soltanto quando:

- Sono necessarie credenziali.
- Mancano strumenti che richiedono un'installazione manuale.
- Esistono decisioni realmente bloccanti.
- Sono necessarie operazioni distruttive o modifiche esterne al progetto.

Dopo ogni fase esegui le verifiche necessarie.

Correggi gli errori prima di proseguire.

Non dichiarare completate funzionalità che non sono state implementate e verificate.

## 5. Struttura del progetto

Utilizza una struttura simile alla seguente:

```text
academy-aziendale/
├── AGENTS.md
├── REQUIREMENTS.md
├── ROADMAP.md
├── CHECKLIST.md
├── README.md
├── .gitignore
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── utente.py
│   │   │   ├── corso.py
│   │   │   └── assegnazione.py
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── security/
│   │   ├── dependencies/
│   │   └── utils/
│   ├── alembic/
│   ├── tests/
│   ├── scripts/
│   │   └── seed.py
│   ├── alembic.ini
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   │   ├── auth/
│   │   │   ├── dipendente/
│   │   │   └── academy/
│   │   ├── layouts/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── context/
│   │   ├── routes/
│   │   ├── types/
│   │   ├── utils/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── .env.example
│
└── docs/
    ├── DATABASE.md
    ├── API.md
    └── TESTING.md
```

La struttura è indicativa e può essere semplificata se necessario.

Mantieni una chiara separazione tra frontend e backend.

Nel backend separa:

- Router: gestione delle richieste HTTP.
- Service: logica applicativa.
- Repository: accesso al database.
- Model: rappresentazione delle tabelle.
- Schema: validazione e serializzazione dei dati.
- Security: autenticazione e autorizzazione.

Evita duplicazioni e astrazioni inutili.

## 6. Descrizione del caso d'uso

Un'azienda vuole realizzare una piattaforma interna per gestire i percorsi formativi dei propri dipendenti.

I referenti Academy possono creare corsi, organizzarli per categoria, assegnarli ai dipendenti e monitorare l'avanzamento della formazione.

I dipendenti possono visualizzare i propri corsi, consultare le scadenze e segnare i corsi come completati.

I referenti Academy possono inoltre consultare statistiche aggregate per mese e categoria.

## 7. Ruoli applicativi

Implementa due ruoli:

- DIPENDENTE.
- REFERENTE_ACADEMY.

### Dipendente

Può:

- Accedere all'applicazione.
- Visualizzare la propria dashboard.
- Visualizzare esclusivamente i corsi assegnati a sé.
- Filtrare i propri corsi per stato.
- Filtrare i propri corsi per categoria.
- Filtrare i propri corsi per scadenza.
- Visualizzare il dettaglio dei corsi assegnati.
- Segnare un proprio corso come completato.
- Visualizzare le scadenze.
- Visualizzare i corsi completati.
- Visualizzare i corsi non completati e scaduti.

Non può:

- Visualizzare le assegnazioni degli altri dipendenti.
- Creare o modificare corsi.
- Eliminare corsi.
- Creare assegnazioni.
- Modificare assegnazioni.
- Annullare assegnazioni.
- Accedere alle statistiche aziendali.
- Modificare il proprio ruolo.

### Referente Academy

Può:

- Accedere all'applicazione.
- Visualizzare la propria dashboard.
- Visualizzare tutti i corsi.
- Creare corsi.
- Modificare corsi.
- Disattivare corsi.
- Eliminare corsi quando consentito.
- Visualizzare l'elenco dei dipendenti.
- Assegnare corsi ai dipendenti.
- Visualizzare tutte le assegnazioni.
- Filtrare le assegnazioni.
- Modificare assegnazioni.
- Annullare assegnazioni.
- Visualizzare statistiche e riepiloghi.

Tutti i controlli di autorizzazione devono essere implementati anche lato backend.

Nascondere pulsanti nel frontend non è sufficiente.

## 8. Database relazionale PostgreSQL

Crea un database denominato `academy`.

Utilizza SQLAlchemy per definire le entità e Alembic per gestire le migrazioni.

### Tabella utenti

| Campo | Tipo | Vincoli |
|---|---|---|
| id | INTEGER | Primary Key, autoincrementale |
| nome | VARCHAR(100) | NOT NULL |
| cognome | VARCHAR(100) | NOT NULL |
| email | VARCHAR(255) | UNIQUE, NOT NULL |
| password_hash | VARCHAR(255) | NOT NULL |
| ruolo | ENUM | NOT NULL |

Valori del ruolo:

- DIPENDENTE.
- REFERENTE_ACADEMY.

Normalizza le email prima di salvarle e garantiscine l'unicità.

Non salvare password in chiaro.

### Tabella corsi_academy

| Campo | Tipo | Vincoli |
|---|---|---|
| id | INTEGER | Primary Key, autoincrementale |
| titolo | VARCHAR(255) | NOT NULL |
| descrizione | TEXT | |
| categoria | VARCHAR(100) | NOT NULL |
| durata_ore | NUMERIC(6,2) | NOT NULL, maggiore di zero |
| obbligatorio | BOOLEAN | DEFAULT FALSE |
| attivo | BOOLEAN | DEFAULT TRUE |

Categorie di esempio:

- Sicurezza.
- Informatica.
- Privacy.
- Comunicazione.
- Risorse umane.
- Formazione tecnica.

### Tabella assegnazioni_corsi

| Campo | Tipo | Vincoli |
|---|---|---|
| id | INTEGER | Primary Key, autoincrementale |
| corso_id | INTEGER | Foreign Key, NOT NULL |
| dipendente_id | INTEGER | Foreign Key, NOT NULL |
| data_assegnazione | DATE | NOT NULL |
| data_scadenza | DATE | NOT NULL |
| stato | ENUM | NOT NULL |
| data_completamento | DATE | NULL |

Stati consentiti:

- ASSEGNATO.
- COMPLETATO.
- SCADUTO.
- ANNULLATO.

### Relazioni

- Un utente con ruolo DIPENDENTE può avere molte assegnazioni.
- Un corso può avere molte assegnazioni.
- Ogni assegnazione appartiene a un dipendente.
- Ogni assegnazione riguarda un corso.

La relazione tra dipendenti e corsi è molti-a-molti, rappresentata attraverso la tabella assegnazioni_corsi.

### Vincoli di integrità

Implementa:

- Primary Key.
- Foreign Key.
- Unique Constraint.
- Check Constraint.
- Indici per le colonne utilizzate frequentemente nei filtri.
- NOT NULL dove necessario.
- ON DELETE RESTRICT per impedire l'eliminazione dei corsi con assegnazioni collegate.

Non utilizzare cancellazioni a cascata che eliminino lo storico delle assegnazioni.

Verifica lato service che dipendente_id identifichi realmente un utente con ruolo DIPENDENTE.

Gestisci le transazioni e il rollback in caso di errore.

Utilizza query parametrizzate tramite SQLAlchemy.

### Migrazioni

Configura Alembic e crea una migrazione iniziale contenente tutte le tabelle, i vincoli e le relazioni.

Il database deve poter essere inizializzato tramite:

```powershell
alembic upgrade head
```

Non affidarti esclusivamente a `create_all()` per la gestione dello schema.

## 9. Configurazione PostgreSQL locale

PostgreSQL è installato direttamente sul computer Windows.

Configurazione iniziale prevista:

- Host: localhost.
- Porta: 5432.
- Utente amministrativo iniziale: postgres.
- Database applicativo: academy.

Verifica che questi valori corrispondano alla configurazione effettiva.

Predisponi un file `backend/.env.example`:

```env
DATABASE_URL=postgresql+psycopg://academy_user:PASSWORD@localhost:5432/academy
JWT_SECRET=replace_with_secure_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
FRONTEND_URL=http://localhost:5173
APP_ENV=development
```

Crea preferibilmente un utente PostgreSQL dedicato all'applicazione, con i permessi necessari sul database academy.

Non utilizzare il superutente postgres per il normale funzionamento dell'applicazione.

Fornisci le istruzioni per creare database e utente tramite pgAdmin o psql.

Se hai accesso agli strumenti necessari, automatizza la configurazione dopo che avrò fornito localmente le credenziali.

Il file `.env` deve essere escluso da Git.

Genera una chiave JWT sicura per l'ambiente locale.

## 10. Autenticazione

Implementa un sistema di autenticazione basato su JWT.

Funzionalità:

- Login tramite email e password.
- Creazione degli utenti.
- Generazione di un token di autenticazione.
- Scadenza del token.
- Recupero dell'utente autenticato.
- Logout.
- Gestione delle credenziali errate.
- Gestione dei token non validi o scaduti.

Utilizza Argon2 per l'hashing delle password.

Non restituire mai password_hash nelle risposte API.

Il backend deve recuperare l'identità dell'utente autenticato e verificare il suo ruolo effettivo.

Non fidarti di ruoli o identificativi inviati dal frontend.

Preferisci una gestione della sessione tramite cookie HttpOnly, SameSite appropriato e Secure in produzione, con protezione CSRF per le operazioni che modificano i dati.

Se scegli Bearer token, documenta chiaramente come viene conservato e come funziona il logout.

Non consentire la registrazione pubblica di utenti con ruolo REFERENTE_ACADEMY.

Gli utenti iniziali possono essere creati tramite seed.

L'eventuale endpoint di registrazione deve essere protetto e accessibile esclusivamente a un referente autorizzato.

## 11. Autorizzazioni e sicurezza

Implementa dependency FastAPI riutilizzabili per:

- Recuperare l'utente autenticato.
- Verificare che l'utente sia un referente Academy.
- Verificare che l'utente sia un dipendente.
- Verificare la proprietà di un'assegnazione.

Un dipendente deve ricevere soltanto le assegnazioni associate al proprio identificativo.

Non permettere di aggirare questa regola modificando gli URL, i parametri delle richieste o i body JSON.

Proteggi tutte le API applicative, ad eccezione del login necessario per autenticarsi.

Non creare API pubbliche per la consultazione dei dati aziendali.

Configura CORS per consentire soltanto le origini necessarie.

Non esporre stack trace o informazioni riservate nelle risposte HTTP.

## 12. Regole funzionali obbligatorie

Implementa tutte le seguenti regole:

1. Solo gli utenti autenticati possono accedere alle pagine riservate.
2. Un dipendente può visualizzare esclusivamente i corsi assegnati a sé.
3. Un referente Academy può visualizzare tutti i corsi e tutte le assegnazioni.
4. Solo un referente Academy può creare, modificare, disattivare o eliminare corsi.
5. Solo un referente Academy può assegnare corsi ai dipendenti.
6. Un dipendente può completare esclusivamente i corsi assegnati a sé.
7. Un corso non può essere eliminato se esistono assegnazioni collegate.
8. Un corso non attivo non può essere utilizzato per nuove assegnazioni.
9. Solo un referente Academy può accedere alle statistiche.
10. Solo un referente Academy può modificare o annullare assegnazioni.
11. La disattivazione di un corso non deve eliminare le assegnazioni esistenti.
12. Un'assegnazione deve riferirsi a un corso esistente e a un utente con ruolo DIPENDENTE.

Queste regole devono essere rispettate sia dal frontend sia dal backend.

## 13. Gestione degli stati

### ASSEGNATO

Il corso è stato assegnato al dipendente e non è ancora stato completato, annullato o scaduto.

### COMPLETATO

Il dipendente ha segnato il corso come completato.

Il backend deve impostare automaticamente la data di completamento.

### SCADUTO

Il corso non è stato completato entro la data di scadenza.

La scadenza deve essere determinata automaticamente dal backend.

Un corso con scadenza nella giornata corrente non deve essere considerato scaduto prima della fine della giornata.

La visualizzazione, i filtri e le statistiche devono rimanere coerenti anche dopo il riavvio dell'applicazione.

Non dipendere esclusivamente da un processo schedulato per aggiornare gli stati.

### ANNULLATO

L'assegnazione è stata annullata da un referente Academy.

Mantieni lo storico dell'assegnazione.

### Transizioni proposte

Poiché la traccia non specifica tutte le transizioni, adotta le seguenti regole e documentale:

- ASSEGNATO può diventare COMPLETATO, SCADUTO o ANNULLATO.
- SCADUTO può diventare COMPLETATO oppure ANNULLATO.
- SCADUTO può tornare ASSEGNATO se la scadenza viene prorogata.
- COMPLETATO è uno stato finale.
- ANNULLATO è uno stato finale.
- Non è possibile completare un corso già completato o annullato.
- Il referente può modificare le assegnazioni non concluse.
- Se viene modificato il corso associato, il nuovo corso deve essere attivo.

Centralizza la logica delle transizioni nel service delle assegnazioni.

## 14. Validazioni lato server

Implementa tramite Pydantic e service tutte le validazioni richieste.

### Utenti

- Email obbligatoria.
- Email valida.
- Email univoca.
- Password non vuota.
- Ruolo appartenente ai valori consentiti.

### Corsi

- Titolo obbligatorio.
- Titolo non composto soltanto da spazi.
- Categoria obbligatoria.
- Durata maggiore di zero.
- Valori booleani validi.

### Assegnazioni

- Corso obbligatorio ed esistente.
- Dipendente obbligatorio ed esistente.
- Ruolo del dipendente corretto.
- Corso attivo per nuove assegnazioni.
- Data di assegnazione valida.
- Data di scadenza non precedente alla data di assegnazione.
- Data di completamento non precedente alla data di assegnazione.
- Stato appartenente ai valori consentiti.
- Coerenza tra stato e data di completamento.

### Filtri

- Identificativi validi.
- Stati validi.
- Date valide.
- Periodi coerenti.
- Mese nel formato YYYY-MM.

Utilizza schemi distinti per creazione, modifica e risposta.

Impedisci modifiche arbitrarie ai campi protetti.

Replica le principali validazioni anche nel frontend.

La validazione backend rimane obbligatoria.

## 15. API REST

Utilizza il prefisso `/api`.

### Autenticazione

```text
POST /api/utenti/login
POST /api/utenti/register
POST /api/utenti/logout
GET  /api/utenti/me
```

### Dipendenti

```text
GET /api/dipendenti
GET /api/dipendenti/{id}
```

Accessibili esclusivamente ai referenti Academy.

### Corsi

```text
GET    /api/corsi
GET    /api/corsi/{id}
POST   /api/corsi
PUT    /api/corsi/{id}
DELETE /api/corsi/{id}
PUT    /api/corsi/{id}/disattiva
```

Filtri:

```text
?categoria=Sicurezza
?attivo=true
?ricerca=antincendio
```

Il referente può visualizzare l'intero catalogo.

Il dipendente può consultare esclusivamente i corsi associati alle proprie assegnazioni.

### Assegnazioni

```text
GET  /api/assegnazioni-corsi
GET  /api/assegnazioni-corsi/{id}
POST /api/assegnazioni-corsi
PUT  /api/assegnazioni-corsi/{id}
PUT  /api/assegnazioni-corsi/{id}/completa
PUT  /api/assegnazioni-corsi/{id}/annulla
```

Utilizza l'annullamento logico invece dell'eliminazione fisica delle assegnazioni.

Filtri:

```text
?stato=ASSEGNATO
?categoria=Sicurezza
?corsoId=1
?dipendenteId=2
?scadenzaDa=2026-01-01
?scadenzaA=2026-12-31
```

Il filtro dipendenteId deve essere riservato ai referenti Academy.

### Statistiche

```text
GET /api/statistiche/academy
```

Filtri:

```text
?mese=2026-05
?categoria=Sicurezza
?dipendenteId=2
?dataDa=2026-01-01
?dataA=2026-12-31
```

Risposta di esempio:

```json
[
  {
    "mese": "2026-05",
    "categoria": "Sicurezza",
    "numeroAssegnazioni": 18,
    "numeroCompletamenti": 12,
    "percentualeCompletamento": 66.67
  }
]
```

L'endpoint deve essere accessibile esclusivamente ai referenti Academy.

Puoi adattare i nomi degli endpoint se necessario, purché tutte le funzionalità siano disponibili, documentate e testabili.

## 16. Gestione degli errori HTTP

Utilizza codici HTTP appropriati:

- 200: operazione riuscita.
- 201: risorsa creata.
- 204: operazione riuscita senza contenuto.
- 400: richiesta non valida.
- 401: utente non autenticato.
- 403: operazione non autorizzata.
- 404: risorsa non trovata.
- 409: conflitto con una regola applicativa.
- 422: errore di validazione.
- 500: errore interno.

Restituisci messaggi comprensibili in italiano.

Esempi:

- Credenziali non valide.
- Non sei autorizzato a eseguire questa operazione.
- Il corso selezionato non è attivo.
- Impossibile eliminare il corso: sono presenti assegnazioni collegate.
- La data di scadenza non può precedere la data di assegnazione.
- Questa assegnazione è già stata completata.

Il frontend deve mostrare correttamente gli errori restituiti dal backend.

## 17. Design del frontend

Realizza un'interfaccia moderna, professionale e coerente con una piattaforma aziendale.

Tutti i testi devono essere in italiano.

Utilizza:

- Sidebar laterale.
- Header.
- Nome e ruolo dell'utente autenticato.
- Dashboard con card riepilogative.
- Tabelle.
- Form.
- Badge per gli stati.
- Icone Lucide.
- Finestre di conferma.
- Notifiche di successo ed errore.
- Indicatori di caricamento.
- Messaggi per liste vuote.
- Layout responsive.
- Navigazione mobile utilizzabile.

Palette suggerita:

```text
Primary:    #2563EB
Background: #F8FAFC
Surface:    #FFFFFF
Text:       #0F172A
Secondary:  #64748B
Success:    #16A34A
Warning:    #D97706
Danger:     #DC2626
```

Colori degli stati:

- Assegnato: blu.
- Completato: verde.
- Scaduto: rosso.
- Annullato: grigio.

Utilizza componenti React riutilizzabili.

Non inserire dati dimostrativi direttamente nei componenti.

Tutti i dati devono provenire dalle API reali.

## 18. Pagina Home e Login

Route:

```text
/
/login
```

La pagina deve contenere:

- Nome Academy aziendale.
- Campo email.
- Campo password.
- Pulsante Accedi.
- Validazione dei campi.
- Indicatore di caricamento.
- Messaggio di errore in caso di credenziali errate.

Dopo il login, reindirizza automaticamente l'utente alla dashboard del proprio ruolo.

Se la sessione è ancora valida, mantieni l'autenticazione anche dopo il refresh della pagina.

## 19. Dashboard Dipendente

Route:

```text
/dipendente/dashboard
```

Mostra:

- Messaggio di benvenuto.
- Numero totale dei corsi assegnati.
- Numero dei corsi completati.
- Numero dei corsi da completare.
- Numero dei corsi scaduti.
- Prossime scadenze.
- Elenco sintetico dei corsi recenti.

Menu:

- Dashboard.
- I miei corsi.
- Scadenze.
- Logout.

I riepiloghi devono essere calcolati utilizzando i dati reali dell'utente autenticato.

## 20. Area I miei corsi

Route:

```text
/dipendente/corsi
/dipendente/corsi/{assegnazioneId}
```

Mostra per ogni assegnazione:

- Titolo del corso.
- Categoria.
- Durata prevista.
- Data di assegnazione.
- Data di scadenza.
- Stato.
- Eventuale data di completamento.

Implementa filtri per:

- Stato.
- Categoria.
- Scadenza.

Permetti di consultare:

- Tutti i corsi assegnati.
- Corsi completati.
- Corsi da completare.
- Corsi scaduti.
- Corsi annullati.

La pagina di dettaglio deve mostrare anche:

- Descrizione del corso.
- Eventuale obbligatorietà.
- Durata prevista.
- Informazioni sull'assegnazione.

Inserisci il pulsante:

**Segna come completato**

Il pulsante deve essere disponibile soltanto quando l'operazione è consentita.

Mostra una conferma prima del completamento.

Dopo il completamento aggiorna immediatamente lo stato, la data di completamento e i riepiloghi.

## 21. Area Scadenze

Route:

```text
/dipendente/scadenze
```

Mostra:

- Corsi in scadenza.
- Corsi scaduti.
- Data di scadenza.
- Giorni rimanenti.
- Eventuali giorni di ritardo.
- Collegamento al dettaglio.

Ordina i corsi in base alla scadenza.

Distingui chiaramente i corsi scaduti da quelli ancora nei termini.

## 22. Dashboard Referente Academy

Route:

```text
/academy/dashboard
```

Mostra:

- Numero dei dipendenti.
- Numero dei corsi attivi.
- Numero delle assegnazioni.
- Numero dei corsi completati.
- Numero dei corsi scaduti.
- Percentuale di completamento.
- Ultime assegnazioni.
- Grafico riepilogativo, se possibile.

Menu:

- Dashboard.
- Catalogo corsi.
- Dipendenti.
- Assegnazioni.
- Statistiche.
- Logout.

## 23. Gestione catalogo corsi

Route:

```text
/academy/corsi
/academy/corsi/nuovo
/academy/corsi/{id}
/academy/corsi/{id}/modifica
```

Realizza una tabella con:

- Titolo.
- Categoria.
- Durata.
- Obbligatorietà.
- Stato attivo/non attivo.
- Azioni.

Funzionalità:

- Visualizzazione catalogo.
- Creazione corso.
- Visualizzazione dettaglio.
- Modifica corso.
- Disattivazione corso.
- Eventuale riattivazione.
- Eliminazione corso se consentita.
- Ricerca per titolo.
- Filtro per categoria.
- Filtro per stato attivo/non attivo.

Il form di creazione e modifica deve includere:

- Titolo.
- Descrizione.
- Categoria.
- Durata prevista in ore.
- Obbligatorietà.
- Stato attivo/non attivo.

Mostra una richiesta di conferma prima di eliminare o disattivare un corso.

Se esistono assegnazioni collegate, il backend deve bloccare l'eliminazione.

I corsi non attivi non devono essere disponibili nel form per nuove assegnazioni.

## 24. Gestione dipendenti

Route:

```text
/academy/dipendenti
```

Mostra:

- Nome.
- Cognome.
- Email.
- Numero dei corsi assegnati, se disponibile.
- Numero dei corsi completati, se disponibile.

Implementa una ricerca per nome, cognome o email.

La gestione CRUD completa dei dipendenti non è obbligatoria.

Dai priorità alle funzionalità richieste dalla traccia.

## 25. Gestione assegnazioni

Route:

```text
/academy/assegnazioni
/academy/assegnazioni/nuova
/academy/assegnazioni/{id}
/academy/assegnazioni/{id}/modifica
```

La tabella deve mostrare:

- Dipendente.
- Corso.
- Categoria.
- Data di assegnazione.
- Data di scadenza.
- Stato.
- Eventuale data di completamento.
- Azioni.

Filtri obbligatori:

- Dipendente.
- Corso.
- Categoria.
- Stato.

Form di creazione:

- Selezione del dipendente.
- Selezione di un corso attivo.
- Data di assegnazione.
- Data di scadenza.

Lo stato iniziale deve essere ASSEGNATO, salvo il rilevamento automatico di una scadenza già trascorsa.

Consenti al referente di:

- Creare assegnazioni.
- Visualizzare il dettaglio.
- Modificare assegnazioni.
- Annullare assegnazioni.

L'annullamento deve richiedere conferma.

Mostra soltanto le azioni compatibili con lo stato dell'assegnazione.

## 26. Statistiche Academy

Route:

```text
/academy/statistiche
```

La pagina delle statistiche è obbligatoria.

Mostra dati aggregati per mese e categoria.

Per ogni gruppo mostra:

- Mese.
- Categoria.
- Numero di assegnazioni.
- Numero di completamenti.
- Percentuale di completamento.

Formula:

```text
Percentuale = (Numero completamenti / Numero assegnazioni) * 100
```

Arrotonda il risultato a due decimali.

Gestisci il caso in cui non siano presenti assegnazioni.

### Filtri

- Mese.
- Periodo.
- Categoria.
- Dipendente.

### Visualizzazione

Implementa obbligatoriamente una tabella riepilogativa.

Aggiungi, se possibile:

- Grafico a barre con assegnazioni e completamenti.
- Grafico a ciambella con gli stati.
- Card con percentuale complessiva.

I grafici sono miglioramenti opzionali, mentre tabella e filtri sono obbligatori.

### Implementazione backend

Utilizza SQLAlchemy e le funzionalità di aggregazione PostgreSQL:

- JOIN.
- WHERE.
- GROUP BY.
- COUNT.
- SUM oppure COUNT con FILTER.
- DATE_TRUNC.
- ORDER BY.

Non calcolare le statistiche esclusivamente nel frontend.

### Criterio di aggregazione proposto

La traccia non specifica completamente il criterio temporale.

Adotta e documenta questa interpretazione:

- Raggruppa le assegnazioni per mese della data di assegnazione e categoria.
- Conta come completate le assegnazioni appartenenti allo stesso gruppo che risultano COMPLETATO.
- Considera anche i completamenti avvenuti in mesi successivi.
- Escludi le assegnazioni annullate dal denominatore della percentuale.
- Includi le assegnazioni scadute non annullate.
- Calcola la percentuale complessiva utilizzando i totali, senza fare la media delle singole percentuali.

Rendi esplicito nell'interfaccia che le assegnazioni annullate sono escluse dal calcolo.

## 27. Protezione delle route React

Implementa:

- AuthContext.
- ProtectedRoute.
- RoleRoute.
- Recupero dell'utente autenticato.
- Gestione della sessione.
- Logout.
- Pagina 403.
- Pagina 404.
- Reindirizzamento al login.

Un dipendente non deve poter accedere alle pagine Academy digitando manualmente l'URL.

Un utente non autenticato non deve poter accedere alle pagine riservate.

Il menu deve cambiare automaticamente in base al ruolo.

Il controllo frontend non sostituisce quello del backend.

## 28. Dataset iniziale

Crea uno script di seed eseguibile senza duplicare i dati.

Inserisci almeno:

- 2 referenti Academy.
- 6 dipendenti.
- 12 corsi.
- 5 categorie.
- 30 assegnazioni.
- Corsi attivi e non attivi.
- Assegnazioni distribuite su più mesi.
- Assegnazioni in tutti e quattro gli stati.
- Corsi senza assegnazioni.
- Corsi con assegnazioni.
- Dipendenti con assegnazioni differenti.

Utilizza date relative alla data di esecuzione del seed, in modo da avere sempre corsi scaduti e corsi con scadenze future.

Non sovrascrivere o cancellare dati già presenti senza autorizzazione.

Esempi di corsi:

- Sicurezza sul lavoro.
- Formazione antincendio.
- GDPR e protezione dei dati.
- Introduzione alla cybersecurity.
- Microsoft Excel.
- Comunicazione efficace.
- Gestione dei progetti.
- Primo soccorso.
- Formazione tecnica aziendale.
- Gestione del tempo.
- Lavoro di squadra.
- Introduzione ai sistemi informativi.

### Credenziali dimostrative

Referente Academy:

```text
Email: academy@example.com
Password: Academy123!
```

Dipendente 1:

```text
Email: mario.rossi@example.com
Password: Dipendente123!
```

Dipendente 2:

```text
Email: lucia.bianchi@example.com
Password: Dipendente123!
```

Documenta tutte le credenziali dimostrative nel README.

Questi account devono essere utilizzati esclusivamente nell'ambiente dimostrativo.

## 29. Swagger e documentazione API

Utilizza la documentazione automatica di FastAPI.

URL locali previsti:

```text
http://localhost:8000/docs
http://localhost:8000/redoc
```

Documenta:

- Endpoint.
- Parametri.
- Request body.
- Response body.
- Autenticazione.
- Ruoli autorizzati.
- Codici di errore.
- Esempi di richiesta e risposta.

Configura Swagger affinché sia possibile autenticarsi e testare le API protette.

La documentazione API deve essere realmente utilizzabile durante la valutazione.

## 30. Test automatici backend

Utilizza Pytest e un database PostgreSQL separato per i test.

Non eseguire test distruttivi sul database principale.

### Autenticazione

Verifica:

- Login corretto.
- Login con password errata.
- Login con email inesistente.
- Accesso senza autenticazione.
- Token scaduto.
- Token non valido.
- Tentativo di creazione non autorizzata di un referente.

### Autorizzazioni

Verifica:

- Dipendente che visualizza le proprie assegnazioni.
- Dipendente che tenta di visualizzare assegnazioni altrui.
- Dipendente che tenta di completare assegnazioni altrui.
- Dipendente che tenta di creare corsi.
- Dipendente che tenta di creare assegnazioni.
- Dipendente che tenta di accedere alle statistiche.
- Referente che visualizza tutte le assegnazioni.

### Corsi

Verifica:

- Creazione valida.
- Titolo mancante.
- Categoria mancante.
- Durata pari a zero.
- Durata negativa.
- Modifica.
- Disattivazione.
- Eliminazione senza assegnazioni.
- Blocco dell'eliminazione con assegnazioni.

### Assegnazioni

Verifica:

- Creazione valida.
- Corso inesistente.
- Dipendente inesistente.
- Utente con ruolo errato.
- Corso non attivo.
- Scadenza precedente all'assegnazione.
- Completamento corretto.
- Completamento ripetuto.
- Completamento di un'assegnazione annullata.
- Annullamento corretto.
- Rilevamento delle scadenze.
- Modifica della scadenza.
- Funzionamento dei filtri.

### Statistiche

Verifica:

- Raggruppamento per mese.
- Raggruppamento per categoria.
- Filtro per dipendente.
- Filtro per periodo.
- Percentuale di completamento.
- Gestione delle assegnazioni annullate.
- Gestione dei risultati vuoti.
- Accesso negato ai dipendenti.

### Database

Verifica:

- Unicità delle email.
- Integrità referenziale.
- Foreign key.
- Vincoli sulle date.
- Vincoli sulla durata.
- Migrazioni.
- Persistenza dei dati.
- Transazioni e rollback.

## 31. Test frontend

Verifica manualmente o mediante test end-to-end:

- Login con entrambi i ruoli.
- Logout.
- Navigazione.
- Protezione delle route.
- Visualizzazione delle dashboard.
- Creazione e modifica dei corsi.
- Disattivazione ed eliminazione dei corsi.
- Creazione delle assegnazioni.
- Modifica delle assegnazioni.
- Annullamento delle assegnazioni.
- Completamento di un corso.
- Aggiornamento delle statistiche.
- Funzionamento dei filtri.
- Messaggi di errore.
- Messaggi di conferma.
- Layout responsive.
- Persistenza dei dati dopo il riavvio.

Se gli strumenti disponibili lo consentono, utilizza Playwright per automatizzare i flussi principali.

Esegui inoltre la build TypeScript del frontend.

Correggi gli errori di compilazione.

Non dichiarare superati test che non sono stati realmente eseguiti.

## 32. Configurazione e avvio locale

L'applicazione deve funzionare utilizzando PostgreSQL installato localmente.

Porte previste:

```text
Frontend: 5173
Backend: 8000
PostgreSQL: 5432
```

Predisponi un ambiente virtuale Python.

Esempio indicativo per PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Predisponi le migrazioni e il seed.

Esempio indicativo:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m scripts.seed
```

Avvio backend:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Avvio frontend da un secondo terminale:

```powershell
cd frontend
npm install
npm run dev
```

Adatta questi comandi alla struttura effettivamente implementata.

Predisponi, se utile, uno script PowerShell per semplificare l'avvio dell'applicazione.

Non modificare globalmente le impostazioni di sicurezza di PowerShell.

## 33. README e documentazione

Crea un README.md completo in italiano.

Deve contenere:

- Titolo del progetto.
- Descrizione.
- Obiettivi.
- Tecnologie utilizzate.
- Architettura.
- Struttura delle cartelle.
- Modello relazionale.
- Diagramma ER, preferibilmente Mermaid.
- Ruoli applicativi.
- Funzionalità.
- Prerequisiti.
- Configurazione PostgreSQL.
- Creazione del database.
- Configurazione delle variabili d'ambiente.
- Installazione delle dipendenze.
- Migrazioni.
- Esecuzione del seed.
- Avvio backend.
- Avvio frontend.
- Credenziali di test.
- Accesso a Swagger.
- Esecuzione dei test.
- Decisioni implementative.
- Eventuali limitazioni.
- Eventuali istruzioni di deployment.

Tutti i comandi devono essere compatibili con Windows PowerShell e con la struttura effettiva del progetto.

Documenta anche le operazioni eventualmente necessarie in pgAdmin.

## 34. Qualità del codice

Il codice deve essere:

- Leggibile.
- Organizzato.
- Manutenibile.
- Coerente con le convenzioni dei framework utilizzati.
- Facilmente spiegabile durante un esame ITS.

Evita:

- Funzioni e componenti eccessivamente lunghi.
- Duplicazioni.
- Logica applicativa nei componenti grafici.
- Query SQL concatenate manualmente.
- Password nel codice.
- Funzionalità obbligatorie simulate.
- Dipendenze inutili.
- Architetture troppo complesse.
- Microservizi non necessari.
- TODO nelle funzionalità obbligatorie.

Utilizza nomi coerenti e comprensibili.

Mantieni l'interfaccia e la documentazione in italiano.

## 35. Deployment facoltativo

La pubblicazione dell'applicazione su un server pubblico è facoltativa e può contribuire al punteggio aggiuntivo.

Completa prima tutte le funzionalità obbligatorie.

Predisponi eventualmente:

- Build di produzione React.
- Configurazione backend di produzione.
- Dockerfile.
- Docker Compose.
- Variabili d'ambiente di produzione.
- Istruzioni per il deployment.

L'eventuale URL pubblico del frontend deve contenere nome e cognome dell'allievo.

Esempio:

```text
https://academy-mattia-dolzan.nomehost.dominio
```

Non effettuare acquisti, abbonamenti o deployment esterni senza la mia autorizzazione.

## 36. Roadmap di implementazione

Procedi nel seguente ordine.

### Fase 1 — Analisi

- Verifica dell'ambiente.
- Analisi dei requisiti.
- Creazione dei file Markdown.
- Progettazione dell'architettura.
- Progettazione del database.

### Fase 2 — Database

- Configurazione PostgreSQL.
- Configurazione SQLAlchemy.
- Definizione delle entità.
- Relazioni.
- Vincoli.
- Migrazioni Alembic.

### Fase 3 — Backend di base

- Configurazione FastAPI.
- Schemi Pydantic.
- Repository.
- Service.
- Router.
- Gestione degli errori.

### Fase 4 — Autenticazione

- Password hashing.
- Login.
- JWT.
- Autorizzazione per ruoli.
- Protezione delle API.

### Fase 5 — Funzionalità applicative

- Catalogo corsi.
- Dipendenti.
- Assegnazioni.
- Stati.
- Scadenze.
- Filtri.
- Statistiche.

### Fase 6 — Dataset

- Script di seed.
- Utenti dimostrativi.
- Corsi.
- Assegnazioni.
- Credenziali.

### Fase 7 — Frontend

- Configurazione React.
- Layout.
- Login.
- Protezione delle route.
- Dashboard dipendente.
- Area corsi.
- Scadenze.
- Dashboard Academy.
- Catalogo.
- Dipendenti.
- Assegnazioni.
- Statistiche.

### Fase 8 — Testing

- Test backend.
- Test delle autorizzazioni.
- Test delle validazioni.
- Test database.
- Test frontend.
- Build.
- Correzione degli errori.

### Fase 9 — Consegna

- README.
- Documentazione API.
- Diagramma ER.
- Istruzioni di esecuzione.
- Checklist finale.
- Report conclusivo.

## 37. Criteri di valutazione

Assicurati che il progetto soddisfi i seguenti criteri:

- Correttezza funzionale.
- Completezza dei requisiti.
- Qualità e usabilità del frontend.
- Autenticazione.
- Autorizzazione.
- Validazioni lato server.
- Coerenza del modello relazionale.
- Qualità delle API.
- Testabilità delle API.
- Dataset iniziale realistico.
- Organizzazione del codice.
- Leggibilità.
- Manutenibilità.
- Persistenza dei dati.
- Eventuale deployment pubblico.

I requisiti funzionali della traccia sono vincolanti.

Le tecnologie, l'organizzazione interna e gli endpoint possono essere adattati se il risultato rimane coerente, completo e verificabile.

## 38. Materiale da consegnare

Al termine prepara:

- Codice sorgente completo del frontend.
- Codice sorgente completo del backend.
- Migrazioni del database.
- Script di seed.
- Credenziali degli utenti di test.
- Documentazione API.
- README.
- Istruzioni per eseguire l'applicazione.
- Eventuale URL pubblico del frontend.
- Eventuale URL della documentazione API pubblicata.

## 39. Report finale

Al termine dello sviluppo restituisci un report contenente:

1. Funzionalità implementate.
2. Architettura utilizzata.
3. Struttura finale del progetto.
4. Modello relazionale.
5. Comandi per avviare l'applicazione.
6. URL locali.
7. Credenziali di test.
8. Risultati effettivi dei test.
9. Risultato della build frontend.
10. Requisiti verificati.
11. Eventuali problemi riscontrati.
12. Eventuali limitazioni.
13. Eventuali requisiti non soddisfatti.
14. Decisioni implementative non specificate dalla traccia.
15. Miglioramenti futuri.

Aggiorna CHECKLIST.md associando ogni requisito alla relativa implementazione e, quando disponibile, al test corrispondente.

Non nascondere eventuali problemi.

## 40. Istruzione finale

Inizia immediatamente analizzando la cartella corrente e verificando l'ambiente di sviluppo.

Crea i file di progettazione e procedi con l'implementazione completa dell'applicazione.

Utilizza Python e FastAPI per il backend, React e TypeScript per il frontend e PostgreSQL come database relazionale.

Non limitarti a suggerire codice: crea realmente i file del progetto, installa le dipendenze necessarie quando consentito, esegui i comandi, verifica il funzionamento e correggi gli errori.

Se PostgreSQL richiede credenziali, chiedimi di configurarle localmente nel file .env.

La priorità assoluta è realizzare un'applicazione funzionante che soddisfi tutti i requisiti obbligatori della simulazione d'esame.

Privilegia semplicità, correttezza e completezza rispetto a funzionalità aggiuntive non richieste.

Procedi.
