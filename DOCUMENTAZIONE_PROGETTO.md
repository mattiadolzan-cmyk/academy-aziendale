# Academy aziendale · Gestione di percorsi formativi interni

**Documentazione tecnica per la simulazione d’esame ITS**  
Edizione del 15 dicembre 2026 · React, FastAPI e PostgreSQL

[Copione per la commissione](#cap-21) · [Avvio Windows](#cap-22) · [Schede API](#cap-17) · [Ripasso orale](#cap-26) · [JWT](#jwt) · [Postman](#postman) · [Rinnovo](#api-21)

## Indice navigabile

[Riferimento ITS e scelte di progetto](#its) · [Percorso di una richiesta](#percorso)

1. [Il progetto in un minuto](#cap-1)
2. [Tecnologie e responsabilità](#cap-2)
3. [Architettura e percorso di una richiesta](#cap-3)
4. [Struttura effettiva del frontend](#cap-4)
5. [Pagine, rotte e operazioni](#cap-5)
6. [Componenti React e proprietà](#cap-6)
7. [Stato, navigazione e sessione React](#cap-7)
8. [Servizi e comunicazione HTTP](#cap-8)
9. [Struttura effettiva del backend](#cap-9)
10. [FastAPI dal router alla risposta](#cap-10)
11. [Dizionario del database PostgreSQL](#cap-11)
12. [Relazioni, cardinalità e integrità](#cap-12)
13. [SQLAlchemy e migrazioni Alembic](#cap-13)
14. [Autenticazione e autorizzazione](#cap-14)
15. [Validazioni e messaggi](#cap-15)
16. [Regole applicative e statistiche](#cap-16)
17. [Riferimento completo delle API](#cap-17)
18. [Laboratorio Swagger UI](#cap-18)
19. [Test positivi in ordine di esecuzione](#cap-19)
20. [Errori HTTP e test negativi](#cap-20)
21. [Dimostrazione davanti alla commissione](#cap-21)
22. [Installazione e avvio su Windows](#cap-22)
23. [Diagnosi dei problemi frequenti](#cap-23)
24. [Test automatici e prove disponibili](#cap-24)
25. [Architettura cloud e pubblicazione su Render](#cap-25)
26. [Domande e risposte per il colloquio](#cap-26)
27. [Conformità alla traccia e sviluppi successivi](#cap-27)

<a id="its"></a>

## Riferimento ITS e scelte di progetto

Il riferimento indicato è [battistaar/its_2527_api_server](https://github.com/battistaar/its_2527_api_server), ramo `main`. **Commit non verificato**. Il clone HTTPS non ha raggiunto GitHub sulla porta 443. Dal web sono stati consultati l'elenco della radice e [package.json](https://github.com/battistaar/its_2527_api_server/blob/main/package.json). I contenuti di src e lo storico non erano leggibili. La seguente è la parte verificata dello scaffolding.

```text
its_2527_api_server/
├── src/
├── .editorconfig
├── .gitignore
├── gen-data.ts
├── package-lock.json
├── package.json
├── products.json
└── tsconfig.json
```

Lo script start indica `tsx src/index.ts`. Lo sviluppo usa nodemon con osservazione di src, la compilazione passa da tsc e gen-data richiama gen-data.ts. La presenza di una dipendenza documenta una scelta di strumenti, ma non basta a dimostrare la struttura interna, i flussi Passport, il comportamento degli errori, il CRUD o la presenza di refresh e repository. Le corrispondenze sotto traducono gli obiettivi didattici della consegna. L'implementazione specifica di Academy è descritta sulla base dei suoi sorgenti.

| Strumento dichiarato nel progetto ITS | Soluzione Academy | Responsabilità |
|---|---|---|
| TypeScript, tsx, nodemon | Python e Uvicorn con --reload | Entry point app.main:app e riavvio in sviluppo |
| Express, body-parser, cors | FastAPI, APIRouter, middleware CORS | Instradamento, lettura JSON e origini autorizzate |
| class-transformer e class-validator | Schemi Pydantic | Trasformazione nei tipi dichiarati e validazione dei DTO |
| passport-local e bcrypt | services/auth.py e Argon2 | Ricerca per email e verifica dell'hash |
| passport-jwt e jsonwebtoken | HTTPBearer, Current e PyJWT | Estrazione, firma e controllo dei claim |
| Mongoose | SQLAlchemy, Psycopg e PostgreSQL | Modelli relazionali, transazioni, chiavi esterne e query |
| Morgan | Logging del server Uvicorn | Avvio e diagnostica. scripts/serve.py disattiva gli access log. |

### Prima e dopo in Academy

Prima della separazione, un solo router raccoglieva 21 operazioni e gestiva direttamente anche scritture e regole. Servizi, repository, modelli e schemi erano ciascuno in un modulo unico. La sicurezza riuniva dipendenze, password e rotazione. Oggi sei router suddividono le richieste per dominio. Il [capitolo 9](#cap-9) mostra l'albero e il [capitolo 17](#cap-17) collega ogni operazione ai moduli che la eseguono.

La funzione decorata con APIRouter è il **controller**. FastAPI le passa i DTO e risolve le dipendenze. Una seconda classe con gli stessi parametri aggiungerebbe solo un passaggio. I dipendenti hanno rotte proprie ma usano il servizio utenti perché sono righe della stessa tabella distinte dal ruolo. Gli schemi Login e Signup condividono la validazione email in schemas/user.py. Le risposte con token sono in schemas/auth.py. Il registro di rotazione monouso, i controlli di proprietà e le statistiche SQL sono requisiti di Academy. La loro presenza nel progetto ITS resta da verificare.

Il principio di responsabilità singola si vede quando cambia una regola. Per cambiare una scadenza si parte da domain.py, per una JOIN da repositories, per il formato del corpo da schemas. Si usano moduli di servizio, funzioni repository e iniezione delle dipendenze di FastAPI. Non sono state introdotte classi base generiche di persistenza, contenitori di servizi o una gerarchia di controller.

```mermaid
flowchart TD
    H["Richiesta HTTP"] --> M["Middleware origine e CORS"]
    M --> F["FastAPI e router"]
    F --> D["Depends: DB, Current, Manager, Employee, Owned"]
    F --> V["Pydantic: parametri e DTO"]
    D --> R["Controller del dominio"]
    V --> R
    R --> S["Servizio applicativo"]
    S --> B["Regole pure in domain.py"]
    S --> Q["Repository SQLAlchemy"]
    D --> Q
    Q --> P[("PostgreSQL")]
    S --> O["Schema di risposta"]
    O --> J["Risposta HTTP e JSON"]
    F -.-> E["Gestori degli errori"]
    E --> J
```

<a id="cap-1"></a>

## 1. Il progetto in un minuto

**Academy aziendale** risponde a tre domande che il solo catalogo non può risolvere. Chi deve frequentare un corso? Entro quando? Quante persone lo hanno completato?

Il referente crea per esempio il corso *Microsoft Excel*. Quando lo assegna a Mario e a Lucia nascono due registrazioni distinte. Mario può completare la propria oggi e Lucia può essere ancora in tempo. Il titolo è condiviso, le scadenze e i risultati sono individuali. È questa distinzione fra **corso** e **assegnazione** che spiega sia lo schema dati sia i controlli dell'applicazione.

| Attore | Operazioni disponibili | Limite da ricordare |
|---|---|---|
| Visitatore | Accesso e registrazione autonoma | Può creare solo un account dipendente. |
| `DIPENDENTE` | Dashboard personale, corsi propri, filtri, dettagli, scadenze e completamento | Non sceglie il proprietario e non può consultare statistiche aziendali. |
| `REFERENTE_ACADEMY` | Dashboard aziendale, amministrazione degli utenti, catalogo, assegnazioni e report | Non può completare corsi al posto del dipendente né cancellare lo storico. |

Il browser presenta e raccoglie i dati. FastAPI decide quali richieste accettare e come applicare le regole. PostgreSQL conserva i dati tra riavvii e impone i vincoli. Il completamento è una dichiarazione del dipendente. Il progetto non misura la visione di lezioni e non somministra esami.

**Percorso di studio.** Per un ripasso rapido segui prima il completamento nel capitolo 3, poi il diagramma ER nel 12 e gli stati nel 16. Per provare l'applicazione parti dal capitolo 22. Il capitolo 21 è il copione per la commissione.

**Attendibilità dei dati.** Il 15 dicembre 2026 sono stati letti i sorgenti, la traccia `PROMPT.md`, lo schema generato da FastAPI, il file `openapi.json` e il catalogo PostgreSQL in transazione di sola lettura. Le verifiche precedenti sono riportate nel capitolo 24. Le procedure con scritture descritte qui sono istruzioni per un ambiente di prova, non operazioni effettuate durante la redazione.

<a id="cap-2"></a>

## 2. Tecnologie e responsabilità

| Tecnologia | Che cosa fa nel progetto e perché | Collegamento concreto |
|---|---|---|
| React e React DOM | Libreria a componenti e adattatore per il browser. Aggiornano tabelle, moduli e contatori quando cambia lo stato. | `main.tsx` monta `App` nel nodo di `index.html`. |
| TypeScript e TSX | Tipi statici per dati, funzioni e proprietà dei componenti. TSX permette di descrivere l'interfaccia dentro le funzioni. | `types/models.ts` distingue ad esempio corso ricevuto e dati inviati. `tsc` verifica gli utilizzi. |
| Vite e plugin React | Server di sviluppo e compilazione degli asset distribuibili. | `vite.config.ts` abilita React e Tailwind. `package.json` usa il caricatore `runner` negli script npm. |
| React Router DOM | Associa URL a elementi React e gestisce la cronologia della SPA. | `AppRoutes.tsx` annida pagine e controlli di accesso. |
| Fetch e URLSearchParams | API del browser per comunicazione HTTP asincrona e codifica dei filtri. | `services/api.ts` include il Bearer, `statisticsService.ts` costruisce la query. |
| CSS e Tailwind CSS | Regole globali e classi di utilità per spaziatura, colori e adattamento agli schermi. | `style.css` importa Tailwind tramite il plugin Vite. |
| Lucide React | Icone SVG come componenti, utilizzabili con dimensioni e colori coerenti. | Menu, pulsanti e indicatori delle password. |
| Recharts | Grafici React che trasformano gruppi già calcolati in barre confrontabili. | `StatisticsChart.tsx` usa BarChart, assi, legenda, suggerimenti e contenitore adattivo. `react-is` è una dipendenza dichiarata di supporto. |
| Python | Linguaggio del server, degli script e delle regole di dominio. | `datetime.date` gestisce giornate, `Decimal` gestisce arrotondamenti. |
| FastAPI e Uvicorn | Framework per API tipizzate e server ASGI che riceve HTTP. | Uvicorn carica `app.main:app`. FastAPI risolve le dipendenze ed esegue le funzioni del router. |
| Pydantic e validatore email | Costruiscono oggetti da dati esterni e convalidano campi e relazioni tra campi. | `schemas/` usa EmailStr, tipi letterali e validatori. `pydantic_core` permette un errore specifico per la password. |
| SQLAlchemy 2 | ORM e costruttore di query. Collega oggetti Python e righe, esprimendo anche aggregazioni. | `models/`, `repositories/` e `database.py` condividono il motore. |
| Psycopg 3 | Driver PostgreSQL che trasferisce parametri e risultati. | Dialetto `postgresql+psycopg` e connessione amministrativa in `setup_db.py`. |
| PostgreSQL | Database relazionale transazionale. Mantiene chiavi, storico e aggregazioni per mese. | Tre tabelle di dominio, registro dei refresh, enumerazioni, indici e tabella Alembic. |
| Alembic | Versiona lo schema per poterlo riprodurre in più ambienti. | `env.py` usa il motore SQLAlchemy, `001.py` crea le strutture iniziali. |
| python-dotenv | Legge configurazioni locali senza inserirle nei sorgenti. | `config.py` e `setup_db.py` leggono il file del backend. |
| Argon2 tramite argon2-cffi | Funzione di hashing per conservare un verificatore della password. | `PasswordHasher` viene usato alla creazione, nel seed e al login. |
| JWT e PyJWT | Formato firmato e libreria che codifica e verifica l'identità a scadenza. | `auth/tokens.py` usa HS256. Il trasporto avviene mediante Bearer. |
| OpenAPI e Swagger UI | Specifica leggibile da strumenti e interfaccia interattiva che la interpreta. | FastAPI espone `/openapi.json` e `/docs`. ReDoc offre una seconda vista. |
| Pytest, unittest, TestClient e HTTPX | Test di funzioni pure e richieste simulate attraverso l'app ASGI con PostgreSQL reale. | `backend/tests` sostituisce la dipendenza di sessione per isolare le scritture. |
| Playwright Test | Automazione del browser per provare l'interazione fra SPA e API. | `frontend/e2e` e `playwright.config.ts` usano Microsoft Edge e porte dedicate. |
| PowerShell, npm e pip | Automatizzano l'avvio e installano le dipendenze JavaScript e Python. | `setup.ps1` prepara gli ambienti, `start.ps1` riutilizza le installazioni. |

<a id="cap-3"></a>

## 3. Architettura e percorso di una richiesta

```mermaid
flowchart LR
  U["Utente"] -->|clic| R["React nel browser"]
  R -->|"Fetch HTTP, JSON e Bearer"| F["API REST FastAPI"]
  F --> V["Dipendenze e schemi Pydantic"]
  V --> S["Servizi e repository"]
  S --> O["SQLAlchemy"]
  O -->|"SQL parametrizzato via Psycopg"| P[("PostgreSQL")]
  P -->|righe| O
  O -->|oggetti| S
  S -->|risultato| F
  F -->|"stato HTTP e JSON"| R
  W["Swagger UI"] -->|stesse API| F
```

Il frontend è una **SPA con rendering lato client**. Il server invia HTML iniziale e JavaScript. React costruisce le pagine nel browser. FastAPI restituisce dati alle richieste applicative. Le linee di ritorno nel diagramma rappresentano il risultato della stessa chiamata.

### Esempio orale · Mario completa un corso

1. Mario apre `/dipendente/corsi/1`. L'ID nella rotta è quello dell'assegnazione. `AssignmentDetailPage` cerca l'elemento nelle righe già caricate.
2. `CourseDetail` mostra **Segna come completato** se la riga è aperta, l'utente è dipendente e il corso è iniziato. Un dialogo nativo chiede conferma.
3. Il callback passato a `run` invoca `assignmentService.complete(1)`. Fetch invia `PUT /api/assegnazioni-corsi/1/completa` con Bearer e senza corpo. Mario non fornisce né il suo ID né la data di completamento.
4. FastAPI converte l'ID positivo. `current` verifica il JWT e legge l'utente. `Employee` controlla il ruolo. `owned` recupera la riga con blocco in scrittura e confronta `dipendente_id` con l'utente.
5. `services.assignment.transition` rifiuta stati finali e date di inizio future. In caso positivo assegna `COMPLETATO` e `date.today()`. `repo.save` esegue il commit. PostgreSQL verifica coerenza di stato e date.
6. `output` costruisce `AssignmentOut`, compresi corso, dipendente e giorni. FastAPI risponde 200. Un secondo completamento viene respinto con 409.
7. `DashboardLayout` mostra la conferma, invalida i dati e aggiorna le liste. Alla visita del report il referente vede il completamento nel mese di assegnazione. Non ci sono notifiche in tempo reale alle altre schede.

Se Lucia tenta la stessa chiamata sulla riga di Mario ottiene 403 prima della transizione. Se due richieste legittime arrivano insieme il blocco della riga serializza le modifiche.

<a id="cap-4"></a>

## 4. Struttura effettiva del frontend

```text
frontend/
├── .env.example
├── e2e/
│   ├── academy.spec.ts
│   └── registration.spec.ts
├── index.html
├── package-lock.json
├── package.json
├── playwright.config.ts
├── src/
│   ├── App.tsx
│   ├── components/
│   │   ├── assignments/
│   │   │   ├── AssignmentForm.tsx
│   │   │   ├── AssignmentList.tsx
│   │   │   ├── AssignmentTable.tsx
│   │   │   └── Remaining.tsx
│   │   ├── auth/
│   │   │   ├── LoginForm.tsx
│   │   │   ├── NewPasswordFields.tsx
│   │   │   ├── PasswordInput.tsx
│   │   │   ├── PasswordRequirements.tsx
│   │   │   └── RegisterForm.tsx
│   │   ├── common/
│   │   │   ├── Badge.tsx
│   │   │   ├── Filters.tsx
│   │   │   └── Table.tsx
│   │   ├── courses/
│   │   │   ├── CourseDetail.tsx
│   │   │   ├── CourseForm.tsx
│   │   │   └── CourseTable.tsx
│   │   ├── dashboard/
│   │   │   ├── DashboardSummary.tsx
│   │   │   └── Recent.tsx
│   │   ├── employees/
│   │   │   └── NewUserForm.tsx
│   │   ├── layout/
│   │   │   ├── Brand.tsx
│   │   │   ├── Header.tsx
│   │   │   └── Sidebar.tsx
│   │   └── statistics/
│   │       ├── StatisticsChart.tsx
│   │       └── StatisticsTable.tsx
│   ├── context/
│   │   ├── AuthContext.tsx
│   │   └── DataContext.ts
│   ├── hooks/
│   │   ├── useNewPassword.ts
│   │   └── useStatistics.ts
│   ├── layouts/
│   │   ├── AuthLayout.tsx
│   │   └── DashboardLayout.tsx
│   ├── main.tsx
│   ├── pages/
│   │   ├── AssignmentDetailPage.tsx
│   │   ├── CourseDetailPage.tsx
│   │   ├── Missing.tsx
│   │   ├── academy/
│   │   │   ├── AcademyDashboardPage.tsx
│   │   │   ├── AssignmentEditorPage.tsx
│   │   │   ├── AssignmentsPage.tsx
│   │   │   ├── CourseEditorPage.tsx
│   │   │   ├── CoursesPage.tsx
│   │   │   ├── EmployeesPage.tsx
│   │   │   └── StatisticsPage.tsx
│   │   ├── auth/
│   │   │   ├── LoginPage.tsx
│   │   │   └── RegisterPage.tsx
│   │   └── employee/
│   │       ├── DeadlinesPage.tsx
│   │       ├── EmployeeDashboardPage.tsx
│   │       └── MyCoursesPage.tsx
│   ├── routes/
│   │   ├── AppRoutes.tsx
│   │   ├── ProtectedRoute.tsx
│   │   └── RoleRoute.tsx
│   ├── services/
│   │   ├── api.ts
│   │   ├── assignmentService.ts
│   │   ├── authService.ts
│   │   ├── tokenService.ts
│   │   ├── courseService.ts
│   │   ├── employeeService.ts
│   │   └── statisticsService.ts
│   ├── style.css
│   ├── types/
│   │   └── models.ts
│   └── utils/
│       ├── format.ts
│       └── passwordValidation.ts
├── tsconfig.json
└── vite.config.ts
```

L'albero elenca i sorgenti e i file di configurazione. `node_modules` contiene i pacchetti installati, `dist` la compilazione distribuibile e `test-results` gli artefatti delle prove. Sono esclusi perché riproducibili. Non ci sono cartelle sorgente `assets` o `styles`. Il disegno della pagina di accesso è SVG incorporato, le icone vengono da Lucide e lo stile globale è in `src/style.css`.

| File o cartella | Responsabilità e collegamenti |
|---|---|
| `index.html`, `src/main.tsx`, `src/App.tsx` | Contenitore HTML, montaggio con createRoot, composizione di BrowserRouter, AuthProvider e AppRoutes. |
| `package.json`, `package-lock.json` | Comandi e intervalli delle dipendenze nel primo, risoluzione puntuale dei pacchetti nel secondo. |
| `tsconfig.json`, `vite.config.ts`, `.env.example` | Controllo rigoroso TypeScript, destinazione ES2022, plugin React e Tailwind, verifica della base HTTPS durante la build cloud ed esempio locale. |
| `src/pages` | Una schermata per rotta. Le sottocartelle distinguono autenticazione, referente e dipendente. I due dettagli e la pagina di errore sono condivisibili. Vedi capitolo 5. |
| `src/components` | I gruppi per funzione distinguono presentazione, moduli e tabelle. Ricevono dati e callback dalle pagine o leggono il contesto. Vedi capitolo 6. |
| `src/layouts` | AuthLayout riusa la cornice pubblica. DashboardLayout mantiene navigazione, dati e notifiche tra rotte private. |
| `src/routes` | AppRoutes dichiara gli URL. ProtectedRoute richiede la sessione e RoleRoute sceglie se mostrare layout o errore 403. |
| `src/context` | AuthContext conserva il profilo. DataContext espone il tipo Store, il contesto Data e useData per evitare di passare tutte le liste a ogni livello. |
| `src/hooks` | useNewPassword coordina i due input. useStatistics isola query, validazione dell'intervallo e risposta asincrona. |
| `src/services` | Un client comune, tokenService e cinque servizi applicativi collegano le azioni dell'interfaccia agli URL del capitolo 8. |
| `src/services/tokenService.ts` | Mantiene access e scadenza in memoria, refresh in sessionStorage. La generazione distingue sessioni successive. |
| `src/types/models.ts` | Definisce Role, User, Course, Assignment, Group, TokenPair, LoginResult, Credentials, Registration, Signup, CourseInput e AssignmentInput. Pick e Omit distinguono i dati scrivibili dalle risposte. |
| `src/utils/format.ts` | full unisce nome e cognome, date inverte anno-mese-giorno, today usa la data locale, percent formatta la percentuale, categories deduplica e ordina, openTask riconosce assegnato e scaduto. |
| `src/utils/passwordValidation.ts` | Funzione pura che produce i risultati dei controlli, il limite massimo e la validità complessiva. |
| `src/style.css` | Colori, tipografia, layout, moduli, badge e regole responsive. Le tabelle possono scorrere in orizzontale. |
| `playwright.config.ts` ed `e2e` | Configurazione e scenari di navigazione. Separarli evita di includere i test nel codice dell'applicazione. |

<a id="cap-5"></a>

## 5. Pagine, rotte e operazioni

Le pagine sotto `pages/` usano **R** per referente ed **E** per dipendente. `/academy` e `/dipendente` portano alla rispettiva dashboard. Nelle rotte private il caricamento comune **L** comprende GET delle assegnazioni e dei corsi, più GET dei dipendenti per R. Si ripete al cambio di percorso o dopo una modifica riuscita. Le rotte di dettaglio cercano l'ID in queste liste. Un errore di rete o di scrittura appare nel layout con **Riprova**, un 401 termina la sessione. Riprova ricarica le liste senza ripetere una scrittura.

### Accesso e sessione

| File e URL | Accesso e componenti | Stato, azioni, controlli ed errori |
|---|---|---|
| `auth/LoginPage.tsx` · `/` e `/login` | Pubblico, AuthLayout e LoginForm | Email e password obbligatorie, tipo email HTML. POST login, stato di caricamento e avviso per credenziali errate. Legge il messaggio di registrazione dallo stato della navigazione. Un profilo già presente produce il reindirizzamento per ruolo. |
| `auth/RegisterPage.tsx` · `/register` | Pubblico, AuthLayout e RegisterForm | Nome, cognome, email, password e conferma. NewPasswordFields controlla in diretta i requisiti. POST signup senza ruolo né conferma. Il conflitto 409 resta sul modulo. Dopo 201 naviga al login con “Registrazione completata con successo”. |
| `Missing.tsx` · rotte sconosciute e accesso vietato | Comune, Link | Mostra 404 per percorso o risorsa non disponibile e 403 quando forbidden è vero. Torna a `/`. È una vista React, distinta dal codice HTTP di una risposta API. |

### Area Academy

| File e URL | Componenti e stato | Interazioni, API e validazioni |
|---|---|---|
| `academy/AcademyDashboardPage.tsx` · `/academy/dashboard` | DashboardSummary, Recent, Badge e barre progress. Dati L di R. | Mostra dipendenti, corsi attivi, assegnazioni valide, completamenti, scaduti e percentuale. Ultime cinque righe e collegamento alle statistiche. Le barre comprendono anche gli annullati, le card li escludono. |
| `academy/CoursesPage.tsx` · `/academy/corsi` | Filters e CourseTable. L di R e dizionario locale dei filtri. | Ricerca parziale senza distinzione di maiuscole, categoria esatta, attivo o inattivo. Azzera, nuovo, dettaglio e modifica. Nessun risultato mostra un messaggio. |
| `CourseDetailPage.tsx` · `/academy/corsi/:id` | CourseDetail, Badge. Corso trovato in L di R. | ID assente → Missing. Pulsante di modifica, PUT disattiva e DELETE con conferma. Se esiste storico la vista spiega il blocco e non propone la cancellazione. |
| `academy/CourseEditorPage.tsx` · `/academy/corsi/nuovo` e `/academy/corsi/:id/modifica` | CourseForm, dati iniziali L di R, FormData. | POST o PUT corsi. Titolo e categoria non vuoti, limiti di lunghezza, durata numerica e caselle booleane. Chiede conferma per disattivare. Riattivazione spuntando Attivo. Ritorno al catalogo, ID ignoto → Missing. |
| `academy/EmployeesPage.tsx` · `/academy/dipendenti` | NewUserForm e Table. L di R, testo di ricerca e apertura del modulo. | Filtra localmente nome, cognome o email e conta incarichi non annullati e conclusi. POST register per creare l'utente con ruolo selezionato. Campi obbligatori, conferma password e controllo duplicati sul server. L'elenco mostra solo dipendenti. |
| `academy/AssignmentsPage.tsx` · `/academy/assegnazioni` | AssignmentList, Filters e AssignmentTable. L di R e filtri locali. | Filtri per persona, corso, categoria, stato, scadenze inclusive. L'opzione Da completare comprende gli scaduti. Intervallo invertito → avviso. Nuova, dettaglio e modifica di righe aperte. |
| `academy/AssignmentEditorPage.tsx` · `/academy/assegnazioni/nuova` e `/academy/assegnazioni/:id/modifica` | AssignmentForm, L di R, data iniziale controllata e valori iniziali della riga. | POST o PUT assegnazioni. Selezioni e date obbligatorie. Inizio predefinito oggi, minimo scadenza uguale all'inizio. Mostra corsi attivi e l'eventuale corso corrente inattivo. ID assente o stato finale in modifica → Missing. |
| `AssignmentDetailPage.tsx` · `/academy/assegnazioni/:id` | CourseDetail con corso e assegnazione da L di R. | Dati dipendente e date. Modifica o PUT annulla dopo conferma soltanto per righe aperte. Aggiornamento dopo risposta. ID mancante → Missing. |
| `academy/StatisticsPage.tsx` · `/academy/statistiche` | Filters, StatisticsChart, StatisticsTable e useStatistics. L di R, filtri, gruppi ed errore. | GET statistiche a ogni variazione. Mese, periodo di assegnazione, categoria e dipendente. Blocca date invertite. Distingue caricamento, errore e insieme vuoto. Grafico solo con dati e percentuale complessiva ponderata. |

### Area personale

| File e URL | Componenti e stato | Interazioni, API e validazioni |
|---|---|---|
| `employee/EmployeeDashboardPage.tsx` · `/dipendente/dashboard` | DashboardSummary e due Recent su L di E. | Conteggi personali, ultimi cinque corsi e fino a cinque assegnazioni ancora nei termini ordinate per giorni. Collega al dettaglio e alla lista. |
| `employee/MyCoursesPage.tsx` · `/dipendente/corsi` | AssignmentList e AssignmentTable su L di E. | Stato, categoria e intervallo di scadenza locali. Include annullati nello storico. Nessun selettore di altri dipendenti. Con date invertite compare l'avviso. |
| `employee/DeadlinesPage.tsx` · `/dipendente/scadenze` | AssignmentList in modalità scadenze, Remaining. L di E. | Seleziona solo aperte e le ordina per giorni crescenti. Mostra ritardo, oggi o giorni rimanenti e link al dettaglio. Lista vuota gestita da Table. |
| `AssignmentDetailPage.tsx` · `/dipendente/corsi/:id` | CourseDetail e Badge. Cerca l'assegnazione personale in L di E. | Mostra descrizione, categoria, durata, obbligatorietà e date. Dopo conferma chiama PUT completa. Pulsante assente se finale o prima dell'inizio. Una riga altrui non è nella lista e mostra Missing. Una richiesta diretta può invece ricevere 403. |

<a id="cap-6"></a>

## 6. Componenti React e proprietà

Un componente è una funzione che descrive una parte dell'interfaccia. Una pagina è un componente associato a una rotta e decide quali dati o viste mostrare. I componenti più piccoli ricevono **props**, cioè proprietà passate dal genitore. I tipi dichiarano quali valori sono ammessi. Una callback è una funzione passata come proprietà per comunicare l'azione del figlio al genitore.

### Esempio dal progetto

`PasswordInput` riceve due opzioni booleane e una callback facoltativa. Il campo usa la stessa struttura per accesso, nuova password e conferma.

```tsx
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
```

Il genitore passa il gestore senza eseguirlo. La modifica del campo aggiorna lo stato dell'hook e React ridisegna i requisiti.

```tsx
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
```

### Inventario di `src/components`

| Gruppo | File e funzione |
|---|---|
| `auth` | `LoginForm.tsx` autentica e imposta il profilo. `RegisterForm.tsx` invia il profilo pubblico. `NewPasswordFields.tsx` compone input, conferma ed errore. `PasswordInput.tsx` sceglie nome e completamento automatico. `PasswordRequirements.tsx` traduce i controlli in spunte e croci con testo accessibile. |
| `common` | `Badge.tsx` usa lo stato come classe CSS. `Table.tsx` riceve intestazioni, righe come children e flag empty. `Filters.tsx` costruisce input o select da una mappa, aggiorna una copia dei valori e permette di azzerarli. |
| `layout` | `Brand.tsx` mostra nome e icona. `Header.tsx` riceve utente, ruolo grafico e callback del menu. `Sidebar.tsx` costruisce voci per ruolo, selezione attiva e logout. |
| `dashboard` | `DashboardSummary.tsx` calcola le card a partire da righe valide. `Recent.tsx` riceve titolo e righe, crea collegamenti coerenti con il ruolo e mostra stato o tempo residuo. |
| `courses` | `CourseTable.tsx` presenta il catalogo filtrato. `CourseForm.tsx` trasforma il modulo in CourseInput e richiama save. `CourseDetail.tsx` riceve un Course e, per il dettaglio di un incarico, una Assignment opzionale. Decide quali azioni proporre. |
| `assignments` | `AssignmentForm.tsx` prepara ID numerici e date. `AssignmentList.tsx` filtra o ordina per scadenza. `AssignmentTable.tsx` adatta colonne e link al ruolo. `Remaining.tsx` rende leggibile il numero di giorni. |
| `employees` | `NewUserForm.tsx` riusa i campi password e invia il ruolo al solo servizio amministrativo. |
| `statistics` | `StatisticsChart.tsx` trasforma mese e categoria in etichette delle barre. `StatisticsTable.tsx` visualizza i conteggi e la percentuale con due cifre decimali. |

Un esempio di riuso è la stessa lista per assegnazioni aziendali, corsi personali e scadenze. Il comportamento cambia tramite contesto e proprietà `deadlines`. I dialoghi sono chiamate native a `confirm`. Il progetto non richiede un componente per ogni elemento HTML.

<a id="cap-7"></a>

## 7. Stato, navigazione e sessione React

| Strumento | Impiego effettivo |
|---|---|
| `useState` | Conserva valori che fanno cambiare la vista. Esempi sono registrazione in corso, errori, filtri, menu mobile e dati caricati. |
| `useEffect` | Avvia il recupero del profilo al montaggio, ricarica liste al cambio di rotta e richiede gruppi al variare dei filtri. Le funzioni di pulizia rimuovono eventi e timer. |
| `useContext` e Context API | AuthProvider fornisce user, setUser, expired e logout. DashboardLayout fornisce Store ai discendenti con Data.Provider. useAuth e useData sono scorciatoie tipizzate di accesso. |
| `useNewPassword` | Tiene password e conferma, invoca validatePassword e calcola ready ed error. È istanziato separatamente nei due moduli. |
| `useStatistics` | Tiene filtri, risposta e messaggio. Un flag live impedisce a una risposta superata di sovrascrivere quella corrente. Lo stesso accorgimento è usato nel caricamento del layout. |
| BrowserRouter, Routes, Route, Outlet | BrowserRouter osserva l'indirizzo. Le route annidate selezionano la pagina da rendere nel punto Outlet. |
| Link e NavLink | Navigano all'interno della SPA. NavLink evidenzia la voce corrente. |
| Navigate, useNavigate, useParams, useLocation | Redirect dichiarativo, navigazione dopo un'azione, estrazione di id, lettura del percorso e del messaggio post-registrazione. |

**All'avvio e al refresh.** Se esiste academy.refresh, GET me richiede prima una nuova coppia e poi ricostruisce il profilo. Senza refresh si parte anonimi. Durante l'attesa compare Caricamento. Se il rinnovo è valido l'utente torna alla rotta richiesta. In caso di errore il profilo viene azzerato. Su login il ruolo DIPENDENTE porta a `/dipendente/dashboard`, altrimenti a `/academy/dashboard`.

**Accesso diretto.** ProtectedRoute rimanda l'anonimo a `/login`. RoleRoute confronta il ruolo con l'area prima di istanziare il layout. L'indirizzo privato sbagliato mostra 403. Questi controlli rendono comprensibile la navigazione, mentre il controllo decisivo resta sul server.

**Aggiornamenti.** Il layout usa Promise.all sulle liste. Dopo una scrittura riuscita azzera i dati, incrementa un contatore di aggiornamento e può navigare all'elenco. Il messaggio positivo scompare dopo 3,5 secondi. La pagina viene ricreata quando cambia il percorso, quindi i filtri locali non sono una preferenza persistente.

**Uscita.** AuthContext attende authService.logout e azzera il profilo anche su errore. Il client cancella i token locali. Se la revoca non raggiunge il server, il refresh può restare utilizzabile. Un rinnovo respinto con 401 emette expired e LoginForm mostra la scadenza. ProtectedRoute torna a /login.

<a id="cap-8"></a>

## 8. Servizi e comunicazione HTTP

Un'API REST identifica risorse tramite URL e usa metodi HTTP per leggerle o cambiarle. Qui GET legge, POST crea o esegue operazioni di sessione, PUT modifica o applica una transizione, DELETE rimuove un corso. JSON rappresenta oggetti, liste e valori, con date espresse come stringhe. Un 204 è privo di corpo.

### Il client unico

`async` restituisce una promessa. `await` sospende il proseguimento della funzione mentre la pagina resta interattiva. Il tipo generico T descrive il valore atteso dal chiamante. Il controllo dei dati in ingresso sul server compete a Pydantic.

```ts
import type { TokenPair } from "../types/models"
import { tokenService as tokens } from "./tokenService"

const configured = import.meta.env.VITE_API_URL?.trim().replace(/\/+$/, "")
const base = configured || (import.meta.env.DEV ? "http://localhost:8000/api" : "/api")
const publicPaths = ["/utenti/login", "/utenti/signup", "/utenti/refresh", "/utenti/logout"]
let pending: Promise<void> | undefined
let closing = false

function send(path: string, method: string, body: unknown, access = "") {
  const headers = new Headers()
  if (body !== undefined) headers.set("Content-Type", "application/json")
  if (access) headers.set("Authorization", "Bearer " + access)
  return fetch(base + path, { method, headers, credentials: "omit", body: JSON.stringify(body) })
    .catch(() => { throw Error("Server non raggiungibile. Controlla la connessione.") })
}

function expire() {
  tokens.clear()
  window.dispatchEvent(new Event("expired"))
}

async function renew() {
  const refresh = tokens.refresh()
  if (!refresh) {
    expire()
    throw Error("Sessione scaduta")
  }
  const response = await send("/utenti/refresh", "POST", { refresh_token: refresh })
  if (!response.ok) {
    if (response.status === 401 && tokens.refresh() === refresh) expire()
    throw Error((await response.json()).detail || "Rinnovo non riuscito")
  }
  const pair: TokenPair = await response.json()
  if (tokens.refresh() === refresh) tokens.save(pair)
}

function refreshOnce() {
  if (closing) throw Error("Uscita in corso")
  if (!pending) pending = renew().finally(() => { pending = undefined })
  return pending
}

export async function logout() {
  closing = true
  try {
    await pending?.catch(() => undefined)
    const refresh = tokens.refresh()
    if (refresh) await api<void>("/utenti/logout", "POST", { refresh_token: refresh })
  } finally {
    tokens.clear()
    closing = false
  }
}

export async function api<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  const protectedCall = !publicPaths.includes(path)
  const session = tokens.session()
  if (protectedCall && tokens.expired()) await refreshOnce()
  if (session !== tokens.session() || (protectedCall && closing)) throw Error("Sessione terminata")

  const access = protectedCall ? tokens.access() : ""
  let res = await send(path, method, body, access)
  // Solo il 401 della dipendenza Bearer precede sempre l'esecuzione dell'operazione.
  if (protectedCall && res.status === 401 && session === tokens.session() && !closing) {
    if (tokens.access() === access) await refreshOnce()
    if (session === tokens.session() && !closing) {
      res = await send(path, method, body, tokens.access())
      if (res.status === 401 && session === tokens.session()) expire()
    }
  }
  if (res.status === 204) return undefined as T
  const data = await res.json()
  if (!res.ok) throw Error(data.detail || "Richiesta non riuscita")
  return data
}
```

Il prefisso predefinito è `http://localhost:8000/api`. Le chiamate seguenti indicano i suffissi. Tutte usano lo stesso trattamento degli errori. In assenza di rete compare il messaggio italiano del client. Con HTTP non riuscito viene usato detail. L'esito arriva al modulo o al layout tramite il relativo catch.

| Servizio e funzione | Metodo e percorso | Ingresso → uscita |
|---|---|---|
| authService.me | GET `/utenti/me` | Bearer → User. |
| authService.login | POST `/utenti/login` | Credentials → LoginResult. Il servizio salva la coppia e restituisce user al form. |
| renew in api.ts | POST `/utenti/refresh` | refresh_token → TokenPair. |
| authService.logout | POST `/utenti/logout` | refresh_token → 204 e pulizia locale. |
| authService.signup | POST `/utenti/signup` | Signup con nome, cognome, email e password → User dipendente. |
| authService.register | POST `/utenti/register` | Registration include ruolo → User. |
| courseService.list | GET `/corsi` | Nessun filtro inviato dalla SPA → Course[]. |
| courseService.save | POST `/corsi` o PUT `/corsi/{id}` | CourseInput e ID opzionale che seleziona la modifica → Course. |
| courseService.deactivate, remove | PUT `/corsi/{id}/disattiva` oppure DELETE `/corsi/{id}` | ID → corso aggiornato oppure 204. |
| employeeService.list | GET `/dipendenti` | Solo R → User[]. |
| assignmentService.list | GET `/assegnazioni-corsi` | Nessun parametro → Assignment[] già limitato dal server. |
| assignmentService.save | POST `/assegnazioni-corsi` o PUT `/assegnazioni-corsi/{id}` | ID corso e dipendente, inizio e scadenza, eventuale ID nel percorso → Assignment. |
| assignmentService.cancel, complete | PUT `/assegnazioni-corsi/{id}/annulla` o `/completa` | ID senza corpo → Assignment aggiornata. |
| statisticsService.getStatistics | GET `/statistiche/academy` | Traduce Mese, Categoria, Dipendente, Dal, Al in mese, categoria, dipendenteId, dataDa, dataA. Omette campi vuoti → Group[]. |

### Un esempio completo · il login

Il modulo legge FormData e attende il servizio. Il profilo viene passato al contesto.

```tsx
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setBusy(true)
    setError("")
    const form = new FormData(e.currentTarget)
    try {
      setUser(await authService.login({ email: String(form.get("email")), password: String(form.get("password")) }))
    } catch (e) {
      setError((e as Error).message)
      setBusy(false)
    }
  }
```


```ts
import { type User, type Credentials, type Registration, type Signup } from "../types/models"
import type { LoginResult } from "../types/models"
import { api, logout } from "./api"
import { tokenService } from "./tokenService"

export const authService = {
  me: () => api<User>("/utenti/me"),
  async login(body: Credentials) {
    const result = await api<LoginResult>("/utenti/login", "POST", body)
    tokenService.clear()
    tokenService.save(result)
    return result.user
  },
  logout,
  signup: (body: Signup) => api<User>("/utenti/signup", "POST", body),
  register: (body: Registration) => api<User>("/utenti/register", "POST", body)
}
```

Il router riceve le credenziali e restituisce la coppia firmata con il profilo filtrato da Person.

```python
from fastapi import APIRouter

from app.dependencies import DB, Current
from app.schemas.auth import LoginResult, TokenPair, RefreshRequest
from app.schemas.user import Login, Person
from app.services import auth as service

router = APIRouter()


@router.post("/utenti/login", response_model=LoginResult)
def login(data: Login, db: DB):
    return service.login(db, data)


@router.post("/utenti/refresh", response_model=TokenPair)
def refresh(data: RefreshRequest, db: DB):
    return service.refresh(db, data.refresh_token)


@router.get("/utenti/me", response_model=Person)
def me(user: Current):
    return user


@router.post("/utenti/logout", status_code=204)
def logout(data: RefreshRequest, db: DB):
    service.logout(db, data.refresh_token)
```

In services/auth.py il servizio effettua la verifica e coordina la scrittura.

```python
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from argon2.exceptions import VerificationError
from fastapi import HTTPException

from app import config
from app.auth.password import hasher
from app.auth.tokens import decode, sign, unauthorized
from app.repositories import user as users, refresh_token as refreshes


def authenticate(db, credentials):
    user = users.by_email(db, credentials.email)
    try:
        if user and hasher.verify(user.password_hash, credentials.password):
            return user
    except VerificationError:
        pass
    raise HTTPException(401, "Credenziali non valide")


def issue(db, user_id, previous=None):
    now = datetime.now(timezone.utc).replace(microsecond=0)
    access_exp = now + timedelta(minutes=config.minutes)
    refresh_exp = now + timedelta(days=config.days)
    row = refreshes.register(db, user_id, uuid4().hex, now, refresh_exp, previous)
    pair = {
        "access_token": sign(user_id, "access", now, access_exp, uuid4().hex),
        "refresh_token": sign(user_id, "refresh", now, refresh_exp, row.jti),
        "token_type": "bearer",
        "expires_in": config.minutes * 60,
    }
    db.commit()
    return pair


def consume_refresh(db, raw):
    claims = decode(raw, "refresh")
    # Il blocco dura fino al commit di issue o logout. Il secondo client vede la revoca.
    row = refreshes.lock_refresh(db, claims["jti"])
    now = datetime.now(timezone.utc)
    if (row is None or row.revoked_at is not None or row.expires_at <= now
            or row.utente_id != int(claims["sub"]) or row.utente is None):
        unauthorized("refresh")
    row.revoked_at = now
    return row
```

**CORS.** Le porte 5173 e 8000 definiscono origini diverse. Il middleware ammette l'origine FRONTEND_URL, Authorization, i quattro metodi applicativi e Content-Type. Per le richieste che lo richiedono il browser invia prima OPTIONS. Il controllo dell'origine per le scritture è distinto da CORS. VITE_API_URL è incorporata dal frontend, quindi non deve contenere segreti.

<a id="cap-9"></a>

## 9. Struttura effettiva del backend

```text
backend/
├── .env
├── .env.example
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       ├── 001.py
│       └── 002.py
├── alembic.ini
├── app/
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── password.py
│   │   └── tokens.py
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── domain.py
│   ├── errors.py
│   ├── main.py
│   ├── middleware.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── assignment.py
│   │   ├── base.py
│   │   ├── course.py
│   │   ├── refresh_token.py
│   │   └── user.py
│   ├── openapi.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── assignment.py
│   │   ├── common.py
│   │   ├── course.py
│   │   ├── refresh_token.py
│   │   ├── statistics.py
│   │   └── user.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── assignment.py
│   │   ├── auth.py
│   │   ├── course.py
│   │   ├── employee.py
│   │   ├── statistics.py
│   │   └── user.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── assignment.py
│   │   ├── auth.py
│   │   ├── common.py
│   │   ├── course.py
│   │   ├── statistics.py
│   │   └── user.py
│   └── services/
│       ├── __init__.py
│       ├── assignment.py
│       ├── auth.py
│       ├── common.py
│       ├── course.py
│       ├── statistics.py
│       └── user.py
├── requirements.txt
├── scripts/
│   ├── check_db.py
│   ├── seed.py
│   ├── serve.py
│   ├── setup_db.py
│   └── start_render.py
└── tests/
    ├── conftest.py
    ├── test_api.py
    ├── test_domain.py
    ├── test_password_policy.py
    ├── test_render.py
    ├── test_signup.py
    ├── test_structure.py
    └── test_tokens.py
```

La cartella app raccoglie moduli trasversali e pacchetti per responsabilità. I file __init__.py identificano i pacchetti. Quello di models importa le classi affinché Base.metadata sia completo quando Alembic lo carica.

| Percorso relativo a backend | Compito |
|---|---|
| `app/main.py` | Inizializza FastAPI, CORS, controllo origine, risposte di errore e inclusione dei sei router con prefisso /api e controllo tecnico /health. |
| `app/config.py` | Risolve il percorso di .env, controlla il dialetto PostgreSQL, seleziona il database di test e verifica chiavi distinte, algoritmo, durate e origine. |
| `app/database.py` | Motore, fabbrica di sessioni e dipendenza connection con rollback. |
| `app/auth/password.py` | `validate_password`. Definisce i criteri Unicode e l’istanza Argon2 condivisa da registrazione, login e seed. |
| `app/auth/tokens.py` | `sign, unauthorized, decode`. Firma con chiavi separate e verifica claim e rappresentazione della firma. Distingue i due 401. |
| `app/dependencies.py` | `current, role, owned`. Risolve sessione, identità, ruolo e proprietà per i controller. DB, Current, Manager, Employee e Owned sono alias Annotated. |
| `app/middleware.py` | `csrf`. Controlla le origini delle scritture e aggiunge no-store. |
| `app/errors.py` | `forbid, error, validation, conflict, internal`. Uniforma detail e gli errori di validazione, integrità e server. forbid centralizza il divieto 403. |
| `app/domain.py` | `effective_state, completion_rate`. Calcola stato effettivo e percentuale senza dipendere da HTTP o dal database. |
| `app/models/base.py` | `Base`. Radice dichiarativa e metadati ORM. |
| `app/models/user.py` | `User`. Utenti, enum ruolo, email univoca e relazione con i rinnovi. |
| `app/models/refresh_token.py` | `RefreshToken`. Registro con jti e FK al titolare e al successore. |
| `app/models/course.py` | `Course`. Catalogo, durata positiva, categoria e flag. |
| `app/models/assignment.py` | `Assignment`. Incarichi, relazioni con persona e corso, stato e cronologia. |
| `app/schemas/common.py` | `Schema, ApiError`. Configurazione condivisa, nome normalizzato e corpo degli errori. |
| `app/schemas/user.py` | `Login, Signup, Register, Person`. Email, profili pubblici e credenziali. La policy di creazione non si applica al login. |
| `app/schemas/auth.py` | `RefreshRequest, TokenPair, LoginResult`. Corpo per rinnovo e logout, coppia JWT e risposta login. |
| `app/schemas/course.py` | `CourseCreate, CourseEdit, CourseOut`. Distingue valori predefiniti in creazione, flag obbligatori in modifica e ID in uscita. |
| `app/schemas/assignment.py` | `AssignmentCreate, AssignmentEdit, AssignmentOut`. Valida ID e ordine delle date. La risposta include corso e dipendente. |
| `app/schemas/statistics.py` | `Summary`. Una riga aggregata mensile per categoria. |
| `app/routes/auth.py` | `login, refresh, me, logout`. Accesso, profilo, rinnovo e uscita. |
| `app/routes/user.py` | `signup, registra`. Registrazione pubblica e amministrativa. |
| `app/routes/employee.py` | `dipendenti, dipendente`. Elenco e dettaglio dipendenti riservati al referente. |
| `app/routes/course.py` | `corsi, corso, crea_corso, modifica_corso, disattiva, elimina`. Catalogo, ricerca, modifiche, disattivazione e cancellazione. |
| `app/routes/assignment.py` | `assegnazioni, dettaglio, assegna, modifica, annulla, completa`. Ricerca, dettaglio, creazione, modifica e azioni sullo stato. |
| `app/routes/statistics.py` | `statistiche`. Raccoglie i filtri di periodo, categoria e persona. |
| `app/services/common.py` | `period, update`. Controlla gli intervalli e applica a un oggetto i valori già validati del DTO. |
| `app/services/auth.py` | `authenticate, issue, consume_refresh, login, refresh, logout`. Confronta le credenziali e coordina la transazione di rotazione o revoca. |
| `app/services/user.py` | `create_user, employees, employee`. Gestisce duplicati, hashing e ruolo del destinatario. Condivide gli utenti con il router dipendenti. |
| `app/services/course.py` | `catalog, detail, create, edit, deactivate, delete`. Determina la visibilità del catalogo, valida il dettaglio e coordina le scritture. |
| `app/services/assignment.py` | `search, state, output, transition`. Limita la ricerca al proprietario, controlla stati finali e attività del corso e compone la risposta. |
| `app/services/statistics.py` | `statistics`. Valida il periodo e trasforma i gruppi SQL in risposte con percentuale. |
| `app/repositories/common.py` | `get, save`. Recupero per PK con blocco opzionale e salvataggio delle scritture semplici. |
| `app/repositories/user.py` | `by_email, employees, find`. Ricerca per login, rilettura dell’identità e lista dei dipendenti. |
| `app/repositories/course.py` | `catalog, delete`. Filtri del catalogo, sottoquery per dipendente e DELETE transazionale. |
| `app/repositories/assignment.py` | `assignments`. Filtri sugli incarichi con caricamento delle relazioni tramite selectinload. |
| `app/repositories/statistics.py` | `report`. JOIN, raggruppamento per mese e categoria e conteggio condizionale. |
| `app/repositories/refresh_token.py` | `lock_refresh, register`. Lettura con blocco e flush del successore. Il commit resta nel servizio di autenticazione. |
| `alembic.ini`, `alembic/env.py` | Percorsi del progetto, collegamento al motore e ai metadati ORM. Modalità con connessione o emissione SQL offline. |
| `alembic/script.py.mako`, `alembic/versions/001.py` | Modello per nuove revisioni e prima migrazione con upgrade e downgrade. |
| `alembic/versions/002.py` | Aggiunge il registro di rinnovo senza riscrivere lo storico. |
| `app/openapi.py` | describe completa la specifica generata da FastAPI con esempi, errori e categorie. |
| `tests/test_structure.py` | Controlla unicità delle rotte, colonne ORM e visibilità dei dati nei servizi. |
| `tests/test_tokens.py` | Verifica emissione, firme, tipi, scadenze, rotazione simultanea, rollback, revoca, OpenAPI e CORS. |
| `scripts/setup_db.py` | Inizializza configurazione, ruolo e database locali se mancanti. Non cambia la password di un ruolo esistente. |
| `scripts/check_db.py` | Prova SELECT 1 e il permesso USAGE sullo schema public. Non verifica da solo che tutte le tabelle esistano. |
| `scripts/seed.py` | Inizializzazione dimostrativa relativa alla data di esecuzione. Si ferma se trova utenti o corsi. |
| `scripts/start_render.py` | Lancia migrazioni, seed opzionale e server su PORT. |
| `tests/test_render.py` | Verifica URL, CORS, proxy, health, schema vuoto e doppia inizializzazione. |
| `scripts/serve.py` | Registra il PID effettivo del processo Python e avvia Uvicorn per start.ps1. |
| `tests` | Fixture e prove suddivise tra API, dominio, registrazione e criteri password. Dettaglio nel capitolo 24. |
| `requirements.txt` | Dipendenze applicative e di test installate da pip. Include gli extra binary di Psycopg ed email di Pydantic. |
| `.env.example` e `.env` | Modello di configurazione e valori privati locali. Il secondo è escluso da Git. |

`backend/.venv` contiene interprete, strumenti e pacchetti Python separati dal sistema. Gli script puntano a questo ambiente, anche se esiste una seconda .venv nella radice. Cache, log e bytecode sono esclusi dall'albero.

<a id="cap-10"></a>

## 10. FastAPI dal router alla risposta

Uvicorn importa `app.main` e cerca la variabile `app`. La sintassi `app.main:app` separa modulo e oggetto ASGI. I decoratori dei moduli in `routes/` associano un metodo HTTP, un percorso, eventuale stato di successo e schema di risposta a una funzione. `app.include_router(module.router, prefix="/api")` rende disponibili le operazioni sotto `/api`.

| Fase | Esempio nella creazione di un'assegnazione |
|---|---|
| Ricezione | Uvicorn riceve POST e FastAPI risolve la rotta. Il middleware controlla l'origine della scrittura. |
| Dipendenze | DB fornisce la sessione. Manager richiede un utente autenticato con il ruolo del referente. |
| Validazione | AssignmentCreate converte ID e date e controlla che la scadenza non preceda l'inizio. |
| Regole applicative | transition controlla ruolo del destinatario, esistenza e attività del corso e determina lo stato. |
| Persistenza | repo.get e repo.save interagiscono con la sessione SQLAlchemy. I vincoli PostgreSQL vengono verificati in scrittura. |
| Risposta | output aggiunge dati correlati e giorni. AssignmentOut definisce il JSON del 201. |

I controller dichiarano parametri, autorizzazioni e modelli. Il servizio decide come applicare le regole. Per DELETE il servizio richiama repositories/course.py, che carica la riga con blocco, esegue la cancellazione e conferma la transazione. Una violazione dei vincoli passa a errors.conflict.

<a id="percorso"></a>

### Esempio completo di completamento

```mermaid
sequenceDiagram
    participant UI as React
    participant API as FastAPI
    participant DI as Dipendenze
    participant S as services.assignment
    participant R as repositories.common
    participant DB as PostgreSQL
    UI->>API: PUT completa con Bearer e ID
    API->>DI: DB, Employee e Owned
    DI->>DB: Identità e ruolo da utenti tramite user.find
    DI->>R: get con lock
    R->>DB: SELECT FOR UPDATE
    DB-->>DI: Incarico
    DI->>DI: Controllo proprietario
    DI-->>API: Utente e riga autorizzati
    API->>S: transition con azione completa
    S->>S: Stato finale e data di inizio
    S->>R: save
    R->>DB: UPDATE e COMMIT
    S-->>API: AssignmentOut
    API-->>UI: 200 e stato COMPLETATO
    UI->>API: Ricarica liste autorizzate
```

Una lettura fallita prima del servizio evita la transizione. Se l'utente è autorizzato ma l'incarico è già concluso, transition restituisce 409. In caso di errore connection esegue rollback della transazione ancora aperta.



**Modello e schema.** User mappa la riga con password_hash e chiave primaria. Person definisce i soli campi restituibili. Signup riceve password in ingresso senza ruolo. Register aggiunge il ruolo. Un'unica tabella può quindi avere rappresentazioni diverse a seconda dell'operazione.

**Errori.** I gestori in errors.py sono registrati in main.py. HTTPException conserva codice e dettaglio delle regole. Il gestore RequestValidationError traduce il primo problema in un messaggio italiano. IntegrityError produce 409, con un messaggio specifico per la violazione di chiave esterna 23503. Il gestore generico restituisce 500. Il middleware aggiunge Cache-Control no-store alle risposte che lo attraversano.

<a id="cap-11"></a>

## 11. Dizionario del database PostgreSQL

Il database applicativo è `academy`. La lettura dello schema public conferma cinque tabelle e la revisione 002. Nella colonna Obbligatorio, Sì significa che il database non ammette NULL anche quando può calcolare un valore predefinito. I limiti dei moduli e di Pydantic sono indicati separatamente nel capitolo 15.

### utenti · classe User

| Campo | Tipo PostgreSQL | Obbligatorio | Chiave | Vincoli | Descrizione |
|---|---|---|---|---|---|
| id | integer | Sì | PK | SERIAL, sequenza automatica | Identificativo univoco della riga. |
| nome | varchar(100) | Sì | — | NOT NULL | Nome mostrato nell’interfaccia. |
| cognome | varchar(100) | Sì | — | NOT NULL | Cognome usato per ordinare i dipendenti. |
| email | varchar(255) | Sì | UNIQUE | email = lower(trim(email)) | Identità di accesso normalizzata. |
| password_hash | varchar(255) | Sì | — | NOT NULL | Verificatore Argon2, escluso dalle risposte. |
| ruolo | ruolo (ENUM) | Sì | — | DIPENDENTE o REFERENTE_ACADEMY | Permessi applicativi. Nessun valore predefinito nel DB. |

### corsi_academy · classe Course

| Campo | Tipo PostgreSQL | Obbligatorio | Chiave | Vincoli | Descrizione |
|---|---|---|---|---|---|
| id | integer | Sì | PK | SERIAL, sequenza automatica | Identificativo univoco della riga. |
| titolo | varchar(255) | Sì | — | NOT NULL | Nome del corso. Non è univoco. |
| descrizione | text | No | — | NULL ammesso | Dettagli facoltativi. |
| categoria | varchar(100) | Sì | — | Indice | Etichetta testuale usata in filtri e report. |
| durata_ore | numeric(6,2) | Sì | — | CHECK maggiore di zero | Ore con due decimali, quattro cifre intere. |
| obbligatorio | boolean | Sì | — | DEFAULT false | Informazione sulla frequenza richiesta. |
| attivo | boolean | Sì | — | DEFAULT true | Consente nuove assegnazioni. |

### assegnazioni_corsi · classe Assignment

| Campo | Tipo PostgreSQL | Obbligatorio | Chiave | Vincoli | Descrizione |
|---|---|---|---|---|---|
| id | integer | Sì | PK | SERIAL, sequenza automatica | Identificativo univoco della riga. |
| corso_id | integer | Sì | FK | corsi_academy.id, ON DELETE RESTRICT | Corso interessato. |
| dipendente_id | integer | Sì | FK | utenti.id, ON DELETE RESTRICT | Destinatario, ruolo controllato dal servizio. |
| data_assegnazione | date | Sì | — | NOT NULL | Giorno iniziale e riferimento del report. |
| data_scadenza | date | Sì | — | CHECK ≥ data_assegnazione | Ultimo giorno valido incluso. |
| stato | stato (ENUM) | Sì | — | ASSEGNATO, COMPLETATO, SCADUTO, ANNULLATO | Stato memorizzato all’ultima scrittura. |
| data_completamento | date | No | — | CHECK ≥ data_assegnazione se valorizzata | Presente se e solo se stato = COMPLETATO. |

### refresh_tokens · registro delle credenziali di rinnovo

| Campo | Tipo PostgreSQL | Obbligatorio | Chiave | Vincoli | Descrizione |
|---|---|---|---|---|---|
| id | integer SERIAL | Sì | PK | sequenza | Identifica la riga. |
| utente_id | integer | Sì | FK utenti.id | RESTRICT, indice | Titolare. |
| jti | varchar(32) | Sì | UK | UNIQUE | UUID casuale in esadecimale. |
| created_at | timestamptz | Sì | — | NOT NULL | Emissione UTC. |
| expires_at | timestamptz | Sì | — | indice | Termine del rinnovo. |
| revoked_at | timestamptz | No | — | nullable | Revoca per rotazione o logout. |
| replaced_by | integer | No | FK refresh_tokens.id | UNIQUE, NO ACTION | Successore dopo rotazione. |

Un utente può avere zero o più rinnovi, anche per accessi indipendenti. Ogni riga può avere al massimo un successore e un predecessore. PostgreSQL indicizza PK e UNIQUE. Il JWT completo non è memorizzato. La firma viene verificata prima della ricerca per jti. Le righe scadute restano nel registro.

### alembic_version · tabella tecnica

| Campo | Tipo PostgreSQL | Obbligatorio | Chiave | Vincoli | Descrizione |
|---|---|---|---|---|---|
| version_num | varchar(32) | Sì | PK | alembic_version_pkc | Identificativo della revisione applicata, rilevato 002. |

Una **chiave primaria** è un identificatore univoco obbligatorio. Un vincolo **UNIQUE** vieta duplicati su una chiave alternativa, qui l'email. **NOT NULL** vieta l'assenza del valore, ma non vieta da solo una stringa vuota. **CHECK** verifica una condizione della riga. L'enumerazione limita i valori ammessi. Il vincolo aggiuntivo `(stato='COMPLETATO') = (data_completamento IS NOT NULL)` vieta sia completamenti senza data sia date inserite su stati diversi.

**Indici verificati.** Oltre agli indici delle cinque chiavi primarie e di utenti.email, la revisione crea `ix_corsi_academy_categoria` e cinque indici `ix_assegnazioni_corsi_…` sulle colonne corso_id, dipendente_id, data_assegnazione, data_scadenza e stato. Possono ridurre il costo di ricerca e join a fronte di spazio e manutenzione in scrittura. Il filtro dello stato effettivo è in Python, quindi non sfrutta automaticamente l'indice sullo stato persistito. Non esiste un vincolo univoco sulla coppia dipendente-corso.

<a id="cap-12"></a>

## 12. Relazioni, cardinalità e integrità

```mermaid
erDiagram
  utenti ||--o{ refresh_tokens : possiede
  refresh_tokens |o--o| refresh_tokens : sostituisce
  refresh_tokens {
    int id PK
    int utente_id FK
    varchar jti UK
    timestamptz created_at
    timestamptz expires_at
    timestamptz revoked_at
    int replaced_by FK, UK
  }
  utenti ||--o{ assegnazioni_corsi : riceve
  corsi_academy ||--o{ assegnazioni_corsi : riguarda
  utenti {
    int id PK
    varchar nome
    varchar cognome
    varchar email UK
    varchar password_hash
    ruolo ruolo
  }
  corsi_academy {
    int id PK
    varchar titolo
    text descrizione
    varchar categoria
    numeric durata_ore
    boolean obbligatorio
    boolean attivo
  }
  assegnazioni_corsi {
    int id PK
    int corso_id FK
    int dipendente_id FK
    date data_assegnazione
    date data_scadenza
    stato stato
    date data_completamento
  }
  alembic_version {
    varchar version_num PK
  }
```

Il simbolo doppia barra indica esattamente uno. Il cerchio con la biforcazione indica zero o molti. Un utente può non avere incarichi oppure averne molti. Lo stesso vale per un corso. Ogni incarico si riferisce invece a un solo utente e un solo corso. Due relazioni uno-a-molti realizzano così una relazione molti-a-molti con attributi propri. La tabella Alembic è indipendente.

Una chiave esterna impone l'esistenza della riga destinazione. L'applicazione controlla inoltre che l'utente referenziato sia effettivamente un dipendente. Entrambe le chiavi esterne delle assegnazioni usano RESTRICT. Anche una riga annullata mantiene il riferimento. Per ritirare un corso già usato si disattiva il corso. Cancellarlo romperebbe la ricostruzione delle assegnazioni.

PostgreSQL è adatto perché offre vincoli, transazioni, controllo della concorrenza e raggruppamenti temporali. Il modello evita di copiare titolo e categoria in ogni assegnazione. Di conseguenza una modifica al corso influenza anche la lettura delle vecchie assegnazioni e la loro categoria nei report. Non esistono versioni storiche del titolo.

<a id="cap-13"></a>

## 13. SQLAlchemy e migrazioni Alembic

Un ORM collega classi e oggetti a tabelle e righe. Le classi derivano da Base. Column rappresenta un campo, ForeignKey il vincolo e relationship consente accessi come `row.corso`. Il motore è condiviso, la sessione che tiene traccia degli oggetti è creata per la richiesta.

### Connessione e transazioni

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .config import url

engine = create_engine(url, pool_pre_ping=True, hide_parameters=True)
Session = sessionmaker(engine, expire_on_commit=False)

def connection():
    with Session() as db:
        try:
            yield db
        except Exception:
            db.rollback()
            raise
```

pool_pre_ping verifica le connessioni riusate e hide_parameters limita l'esposizione dei parametri negli errori SQLAlchemy. expire_on_commit=False permette di usare ancora i valori dopo il salvataggio. La dipendenza usa yield e un gestore di contesto. Un'eccezione provoca rollback e viene rilanciata. Un commit già concluso non viene invertito da un errore successivo.

### CRUD nel progetto

| Operazione | Esempio reale | Effetto SQL |
|---|---|---|
| Creare | Course costruito con i campi di CourseCreate, poi save | INSERT con chiave generata. |
| Leggere | by_email, db.get, select e scalars | SELECT con parametri separati dai valori SQL. |
| Aggiornare | update assegna solo i campi dello schema validato all'oggetto caricato | UPDATE delle proprietà cambiate al flush. |
| Eliminare | elimina recupera Course, chiama delete e commit | DELETE condizionato all'integrità dei riferimenti. |

Salvataggio in `repositories/common.py`.

```python
def save(db, row):
    db.add(row)
    db.commit()
    return row
```

Ricerca in `repositories/user.py`.

```python
def by_email(db, email):
    return db.scalar(select(User).where(User.email == email))
```

La query per email è equivalente, a livello logico, alla seguente, dove $1 rappresenta un parametro associato dal driver.

```sql
SELECT id, nome, cognome, email, password_hash, ruolo
FROM utenti
WHERE email = $1;
```

Per le liste di assegnazioni `selectinload` recupera corsi e persone per gruppi di chiavi. Per i cambi di stato `with_for_update` richiede un blocco della riga fino alla fine della transazione. Una sessione SQLAlchemy dura quanto una richiesta, la sessione di accesso via Bearer collega invece richieste successive.

### Evoluzione dello schema

Una migrazione è una variazione versionata della struttura. `001.py` non ha predecessori. Crea i tipi ruolo e stato, poi utenti e corsi, infine assegnazioni e indici. Alembic gestisce alembic_version. Il downgrade definisce l'ordine inverso ed è distruttivo. Non serve per avviare il progetto. La 002 dipende dalla 001 e aggiunge solo refresh_tokens e relativi indici.

Dalla cartella backend, i comandi operativi sono i seguenti. Upgrade applica le revisioni mancanti. Current mostra la revisione e check confronta i metadati ORM con lo schema per le differenze rilevabili.

```powershell
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
```

Per una futura modifica si aggiornano i modelli, si produce una revisione con `alembic revision --autogenerate -m "descrizione"` nell'ambiente virtuale, si controlla il codice proposto e lo si prova su un archivio separato. I dati iniziali sono responsabilità del seed.

<a id="cap-14"></a>

## 14. Autenticazione e autorizzazione

**Autenticare** significa stabilire chi sta chiamando. **Autorizzare** significa decidere se quella persona può eseguire una determinata operazione su quella specifica risorsa.

1. **Registrazione autonoma.** Signup eredita i campi di accesso, aggiunge nome e cognome e ridefinisce la password per la creazione. Il modello vieta proprietà aggiuntive. Una richiesta che contiene ruolo viene respinta anche se il valore è DIPENDENTE. Il controller invoca service.create_user passando la costante EMP.
2. **Creazione amministrativa.** Register estende Signup con ruolo, predefinito DIPENDENTE. Manager richiede un referente. L'endpoint può quindi creare anche un altro referente. Entrambi i flussi cercano l'email normalizzata e conservano un hash Argon2. La chiave univoca è l'ultima protezione contro scritture concorrenti.
3. **Accesso.** Login accetta email e password. authenticate cerca per email e PasswordHasher.verify confronta la password con il verificatore salvato, comprensivo di sale e parametri. L'hash non va decifrato. Un login fallito restituisce lo stesso 401 per indirizzo assente e password errata.

<a id="jwt"></a>

### Dal login al rinnovo

Un JWT è una stringa in tre segmenti Base64URL separati da punti. L'header dichiara l'algoritmo, il payload contiene le dichiarazioni e la firma autentica i primi due segmenti. HS256 calcola un HMAC con SHA-256 e chiave simmetrica. La firma rileva modifiche e lascia leggibile il contenuto. HTTPS protegge il trasporto. Le due chiavi rimangono nel backend.

| Claim obbligatorio | Uso |
|---|---|
| sub | ID utente come stringa, usato da db.get. |
| type | access per le risorse, refresh per rinnovo e revoca. |
| iat | Istante di emissione in secondi Unix. |
| exp | Istante dopo il quale il JWT viene rifiutato. |
| jti | Identificatore casuale distinto per ogni JWT. Solo quello di rinnovo ha una riga persistente. |

```mermaid
sequenceDiagram
    participant R as React
    participant F as FastAPI
    participant P as PostgreSQL
    R->>F: POST login con email e password
    F->>P: by_email
    P-->>F: Utente e hash
    F->>F: authenticate con Argon2 e issue
    F->>P: INSERT refresh_tokens e commit
    F-->>R: 200 con user e coppia JWT
    R->>R: Salva i token e imposta il profilo
```

### Richiesta autenticata, ruolo e proprietà

`HTTPBearer` estrae l'access. La dipendenza DB apre una Session SQLAlchemy. Prima della lettura dell'utente, current invoca decode con la chiave di accesso e il solo algoritmo configurato HS256. PyJWT controlla firma, emissione e scadenza. La dipendenza verifica anche tipo e identificativi. Un 401 protetto include WWW-Authenticate Bearer. Il ruolo arriva dal record corrente. Cambiarlo nel profilo React non concede permessi.

```mermaid
flowchart TD
    A["Fetch con Bearer"] --> B{"Firma, tipo, claim e tempo validi?"}
    B -->|No| X[401]
    B -->|Sì| C{"Current trova User?"}
    C -->|No| X
    C -->|Sì| D{"Manager o Employee ammesso?"}
    D -->|No| Y[403]
    D -->|Sì| E{"Owned trova la risorsa?"}
    E -->|No| Z[404]
    E -->|Sì| F{"Referente oppure proprietario?"}
    F -->|No| Y
    F -->|Sì| G["Operazione consentita dalla rotta"]
```

Il diagramma descrive i controlli quando richiesti. Per esempio completa richiede Employee e Owned, mentre me usa solo Current. La verifica della proprietà non concede al referente la possibilità di completare.

### Rinnovo automatico e concorrenza

Il modulo tokenService conserva l'access in memoria per 15 minuti e il refresh in sessionStorage con la chiave academy.refresh. F5 conserva il secondo nella scheda. Prima di inviare una richiesta protetta senza access utilizzabile, api attende refreshOnce. Se il server anticipa la scadenza e risponde 401, il client ripete una volta sola dopo il rinnovo. Un 401 tardivo può riusare l'access appena ottenuto da un'altra richiesta. Il backend emette quel 401 prima delle modifiche. Un 403, un errore di rete o un 500 non provoca la ripetizione della scrittura. Login, signup, refresh e logout sono esclusi. La creazione amministrativa richiede invece il Bearer.

```mermaid
sequenceDiagram
    participant A as Richieste React
    participant C as api.ts
    participant F as FastAPI
    participant P as PostgreSQL
    A->>C: Liste in parallelo
    C->>F: GET con access scaduto
    F-->>C: 401
    C->>C: Una promessa pending condivisa
    C->>F: POST refresh con il solo refresh
    F->>P: SELECT FOR UPDATE per jti
    alt Valido e attivo
        F->>P: Revoca, INSERT successore, replaced_by e commit
        F-->>C: 200 nuova coppia
        C->>F: Ripeti con il nuovo access
        F-->>A: Dati
    else Revocato o scaduto
        F-->>C: 401
        C-->>A: expired e ritorno al login
    end
```

`consume_refresh` verifica il JWT, blocca la riga con repositories.refresh_token.lock_refresh e controlla titolare, scadenza e revoca. `issue` usa il flush di register per avere l'ID del successore e un solo commit per entrambe le variazioni. Un errore prima del commit provoca rollback in connection. Due richieste simultanee sullo stesso valore producono un solo successo. Ogni rotazione rinnova la scadenza di sette giorni senza durata massima assoluta. Il blocco impedisce il riuso della singola credenziale. Non viene invalidata tutta la catena in caso di riuso.

### Logout e limiti

```mermaid
sequenceDiagram
    participant R as AuthContext
    participant C as Client HTTP
    participant F as FastAPI
    participant P as PostgreSQL
    R->>C: Logout
    C->>C: Attendi il rinnovo in corso
    C->>F: POST logout con refresh corrente
    F->>P: Blocca la riga e salva revoked_at
    F-->>C: 204
    C->>C: clear
    C-->>R: Profilo azzerato e login
```

Il logout revoca solo il rinnovo indicato. L'access già emesso può funzionare fino a exp. La chiusura della scheda non esegue il logout sul server. Script malevoli eseguiti nell'origine dell'applicazione (XSS) potrebbero leggere sessionStorage o intercettare richieste. Evitare HTML non fidato, limitare gli script con una Content Security Policy e proteggere dipendenze, log e schermate. Il Bearer esplicito riduce il rischio di CSRF legato all'invio automatico di credenziali. Il middleware mantiene i controlli Origin e Sec-Fetch-Site sulle scritture. CORS consente Authorization e Content-Type per FRONTEND_URL. Le risposte sensibili usano no-store.

Per approfondire, [verifica dei JWT, RFC 8725](https://www.rfc-editor.org/rfc/rfc8725) e [protezione dei rinnovi, RFC 9700 §4.14](https://www.rfc-editor.org/rfc/rfc9700#section-4.14). Il progetto implementa un proprio protocollo di login.


### Come viene protetto il singolo incarico

- La lista del dipendente usa l'ID dell'utente autenticato. Specificare dipendenteId produce 403 anche indicando il proprio ID. Il catalogo è ristretto tramite una sottoquery sugli ID dei corsi associati.
- Per dettaglio e completamento la dipendenza seguente controlla l'oggetto richiesto.

```python
def owned(id: PositiveInt, db: DB, user: Current, request: Request):
    row = repo.get(db, Assignment, id, request.method == "PUT")
    if user.ruolo == EMP and row.dipendente_id != user.id:
        forbid()
    return row
```

- Un incarico altrui trovato produce 403. Un corso non associato al dipendente viene invece escluso dalla query del dettaglio corso, con esito 404. La modifica e l'annullamento richiedono Manager, il completamento richiede Employee e Owned.
- Nascondere il pulsante in React non protegge una chiamata fatta da Swagger. Per questo la verifica si ripete a ogni richiesta, prima di effettuare la scrittura.

<a id="cap-15"></a>

## 15. Validazioni e messaggi

Le validazioni HTML e React offrono un riscontro immediato. FastAPI e Pydantic ricevono anche chiamate dirette. PostgreSQL verifica i vincoli quando i dati vengono scritti. Il server restituisce il primo errore individuato. Quando non c'è una traduzione specifica usa `Valore mancante o non valido per <campo>`.

| Dato | Browser | Server e risposta attesa |
|---|---|---|
| Email | Campo obbligatorio di tipo email. Max 255 esplicito nella registrazione pubblica. | EmailStr, limite 255, normalizzazione con trim e minuscole. 422 per formato o campo mancante. 409 “Email già registrata” in creazione. |
| Nome e cognome | Obbligatori, fino a 100. Il modulo pubblico rifiuta i soli spazi e applica trim. | Name elimina spazi esterni e richiede 1–100 caratteri. 422 sul campo. |
| Nuova password | validatePassword e useNewPassword contano i punti di codice. Tre indicatori e limite massimo di 512. | Signup e Register usano NewPassword e validate_password. 422 sotto 8, sopra 512 o con requisiti mancanti. |
| Maiuscola e simbolo o numero | Espressioni Unicode per Lu e almeno una categoria N, P o S. | Stesse categorie tramite unicodedata. Una lettera maiuscola e almeno un numero, un segno di punteggiatura o un simbolo. Gli spazi non valgono come simbolo. 422 con indicazione della parte mancante. |
| Conferma | I due moduli di creazione richiedono uguaglianza, altrimenti “Le password non coincidono.” e pulsante disabilitato. | La conferma non è inviata. Un campo confirm aggiunto al JSON viene respinto con 422. |
| Accesso | Password obbligatoria. | Login richiede 1–512 caratteri, senza le nuove condizioni. 401 se credenziali errate. Nessuna rotta di cambio password. |
| Ruolo | Selezione solo nella creazione amministrativa. | Login non riceve ruolo. Signup lo vieta. Register ammette solo i due valori dell'enumerazione. 422 per ruolo invalido, 403 per chiamante dipendente. |
| Titolo e categoria | Obbligatori con un carattere non bianco, massimo 255 e 100. Suggerimenti per categoria. | Trim, lunghezza minima 1 e rispettivi massimi. 422. Descrizione facoltativa e nullable. |
| Durata | Input numerico da 0,01 a 9999,99 con passo 0,01. | Decimal positivo, massimo sei cifre totali e due decimali. 422. CHECK nel database. |
| Flag del corso | Caselle convertite in booleani. | StrictBool per il corpo. In creazione obbligatorio=false, attivo=true se omessi. In modifica entrambi obbligatori. 422 per valori non booleani. |
| Destinatario e corso | Select obbligatorie e ID convertiti in numeri. | PositiveInt, altrimenti 422. Record assente 404. Utente di ruolo errato 422. Corso inattivo per nuovo abbinamento 409. |
| Inizio e scadenza | Due date obbligatorie. Scadenza minima uguale all'inizio. | Date Pydantic, confronto nel validatore del modello e CHECK. 422 per data non valida o scadenza anticipata. Inizio futuro ammesso. |
| Completamento e stato | Azione visibile per il proprietario di un incarico aperto e già iniziato. | Data calcolata dal server. 409 prima dell'inizio o su stato finale. ENUM e CHECK proteggono coerenza e ordine. Stato e data di completamento inviati dal client sono campi extra, 422. |
| ID nei percorsi e nelle query | Scelte da liste e ricerca nei dati caricati. | ID strettamente positivi. 422 per zero o segno negativo. Un ID positivo inesistente in un filtro può produrre 200 con lista vuota. |
| Filtri elenco | Stato, categoria e date. La scelta locale “Da completare” unisce due stati. | Stato deve essere uno dei quattro valori, altrimenti 422. `open` è solo una scelta della SPA. Categoria testuale esatta. Intervallo invertito 422. |
| Filtri report | Input mese, periodo, categoria e dipendente. Intervallo errato bloccato. | Formato YYYY-MM, mese da 01 a 12 e anno diverso da 0000. 422 per formato o intervallo errato. Mese e date si intersecano. |

Le richieste di creazione o modifica devono contenere soltanto i campi previsti. Il divieto dei campi extra nei modelli del corpo non equivale a un divieto generale di parametri query sconosciuti. Per provare un errore sui filtri usare un parametro riconosciuto con valore invalido.

<a id="cap-16"></a>

## 16. Regole applicative e statistiche

### Catalogo e assegnazione

Il referente crea il corso e può modificarlo integralmente. Il titolo non è un identificatore. Un corso obbligatorio è indicato come tale nel dettaglio, senza regole aggiuntive di completamento. La disattivazione conserva i riferimenti. La riattivazione usa la normale modifica con attivo=true. Un corso mai collegato può essere cancellato.

L'assegnazione lega un dipendente valido a un corso attivo. Sono ammesse più assegnazioni della stessa coppia. Una riga aperta è modificabile anche nelle date. Se il corso è diventato inattivo si può tenere lo stesso abbinamento e aggiornare le date, ma non trasferirlo a un altro dipendente. L'annullamento è logico e riservato al referente.

### Stati e transizioni

```mermaid
stateDiagram-v2
    [*] --> ASSEGNATO : scadenza oggi o futura
    [*] --> SCADUTO : scadenza già passata
    ASSEGNATO --> SCADUTO : giorno successivo o anticipo scadenza
    SCADUTO --> ASSEGNATO : proroga a oggi o oltre
    ASSEGNATO --> COMPLETATO : proprietario dopo inizio
    SCADUTO --> COMPLETATO : completamento tardivo
    ASSEGNATO --> ANNULLATO : referente
    SCADUTO --> ANNULLATO : referente
    COMPLETATO --> [*]
    ANNULLATO --> [*]
```

Il completamento è ammesso anche il giorno di inizio. Gli stati conclusivi restano immutabili. Lo stato memorizzato delle righe aperte rappresenta l'ultima scrittura. Alla lettura il servizio lo ricalcola con la funzione seguente.

```python
def effective_state(status: str | None, due: date, today: date) -> str:
    if status in FINAL:
        return status
    return "SCADUTO" if due < today else "ASSEGNATO"
```

Non serve un processo notturno. L'utente deve aggiornare una schermata rimasta aperta oltre mezzanotte. La data autorevole è quella locale del server. Il browser usa la propria data per mostrare il pulsante. Fusi differenti possono quindi incidere sulla visibilità, ma decide il backend. `giorni` è scadenza meno oggi, anche su righe concluse. Un valore negativo su un completato non lo rende scaduto.

### Il calcolo che conviene spiegare all'esame

Il repository unisce incarichi e corsi, elimina gli annullati, applica i filtri inclusivi, raggruppa per mese di assegnazione e categoria corrente e conta i completati nello stesso insieme. La seguente è la forma SQL equivalente senza i filtri facoltativi.

```sql
SELECT date_trunc('month', a.data_assegnazione) AS mese,
       c.categoria, count(a.id) AS assegnazioni,
       count(a.id) FILTER (WHERE a.stato = 'COMPLETATO') AS completamenti
FROM assegnazioni_corsi AS a
JOIN corsi_academy AS c ON c.id = a.corso_id
WHERE a.stato <> 'ANNULLATO'
GROUP BY 1, 2
ORDER BY 1 DESC, 2;
```

**Esempio didattico.** A marzo sono state inserite quattro assegnazioni di Informatica. Una è annullata, una scaduta, una completata a marzo e una ad aprile. Il gruppo di marzo ha tre assegnazioni valide e due completamenti. Il risultato è 2 ÷ 3 × 100 = **66,67%**. Il completamento di aprile modifica la percentuale di marzo.

La funzione completion_rate usa Decimal e ROUND_HALF_UP ai centesimi. Senza gruppi la risposta è una lista vuota. La SPA mostra 0,00% se il totale è zero. Con un secondo gruppo di una sola assegnazione completata il totale è 3 su 4, quindi 75,00%. Fare la media di 66,67% e 100% darebbe un risultato sbagliato.

<a id="cap-17"></a>

## 17. Riferimento completo delle API

Il contratto espone **21 operazioni su 16 percorsi applicativi**. Con il controllo tecnico /health la specifica contiene 22 operazioni su 17 percorsi. La specifica statica è l'esportazione di app.openapi() in sviluppo. Tutti i corpi JSON usano Content-Type application/json. Le 17 operazioni protette richiedono Authorization: Bearer ACCESS_TOKEN. Gli errori restituiscono detail. Le schede riportano i moduli relativi a backend/app. Ogni rotta protetta usa anche dependencies.current e repositories.user.find. Per le rotte con Owned, dependencies.owned usa repositories.common.get per recuperare la riga.

| Metodo HTTP | Endpoint | Descrizione | Autenticazione | Ruolo autorizzato |
|---|---|---|---|---|
| POST | `/api/utenti/signup` | [Registrazione autonoma](#api-1) | No | Pubblico |
| POST | `/api/utenti/login` | [Login](#api-2) | No | Pubblico |
| POST | `/api/utenti/refresh` | [Rinnovo](#api-21) | Refresh nel corpo | Entrambi |
| GET | `/api/utenti/me` | [Profilo corrente](#api-3) | Bearer JWT | Entrambi |
| POST | `/api/utenti/register` | [Creazione amministrativa](#api-4) | Bearer JWT | Referente |
| POST | `/api/utenti/logout` | [Logout](#api-5) | Refresh nel corpo | Entrambi |
| GET | `/api/dipendenti` | [Lista dipendenti](#api-6) | Bearer JWT | Referente |
| GET | `/api/dipendenti/{id}` | [Dettaglio dipendente](#api-7) | Bearer JWT | Referente |
| GET | `/api/corsi` | [Catalogo e ricerca](#api-8) | Bearer JWT | Entrambi |
| GET | `/api/corsi/{id}` | [Dettaglio corso](#api-9) | Bearer JWT | Entrambi |
| POST | `/api/corsi` | [Creare un corso](#api-10) | Bearer JWT | Referente |
| PUT | `/api/corsi/{id}` | [Modificare o riattivare](#api-11) | Bearer JWT | Referente |
| PUT | `/api/corsi/{id}/disattiva` | [Disattivare](#api-12) | Bearer JWT | Referente |
| DELETE | `/api/corsi/{id}` | [Eliminare un corso privo di storico](#api-13) | Bearer JWT | Referente |
| GET | `/api/assegnazioni-corsi` | [Elencare le assegnazioni](#api-14) | Bearer JWT | Entrambi |
| GET | `/api/assegnazioni-corsi/{id}` | [Dettaglio assegnazione](#api-15) | Bearer JWT | Entrambi |
| POST | `/api/assegnazioni-corsi` | [Creare un’assegnazione](#api-16) | Bearer JWT | Referente |
| PUT | `/api/assegnazioni-corsi/{id}` | [Modificare un’assegnazione](#api-17) | Bearer JWT | Referente |
| PUT | `/api/assegnazioni-corsi/{id}/annulla` | [Annullare un’assegnazione](#api-18) | Bearer JWT | Referente |
| PUT | `/api/assegnazioni-corsi/{id}/completa` | [Completare un corso](#api-19) | Bearer JWT | Dipendente proprietario |
| GET | `/api/statistiche/academy` | [Statistiche mensili](#api-20) | Bearer JWT | Referente |

**Come interpretare gli esempi.** Le risposte sono illustrative e riferite al 15 dicembre 2026. Le liste sono abbreviate. ID 1 del corso, 3 di Mario e 1 dell'assegnazione sono stati verificati localmente. Gli ID **91, 92, 101, 102, 201 e 202** sono esclusivamente segnaposto numerici per rendere valido il JSON. Non eseguire scritture su questi numeri senza sostituirli. Annota i tuoi ID dopo ogni POST. Se cambi la data iniziale aggiorna anche la scadenza, i filtri temporali e i giorni attesi. Le stringhe decimali nelle risposte rappresentano ore.

### Autenticazione e utenti

<a id="api-1"></a>

#### 17.1 · Registrazione autonoma

**POST `/api/utenti/signup`** · `routes.user.signup` · Accesso pubblico

**Servizio** · user.create_user con EMP. **Repository** · user.by_email, common.save.

Crea un account dipendente senza avviare una sessione. Scegli un indirizzo libero. Non inviare ruolo o conferma.

- Percorso senza parametri.
- Query assente.
- Corpo JSON da incollare sotto la riga HTTP.


```http
POST http://localhost:8000/api/utenti/signup
```


```json
{
  "nome": "Sara",
  "cognome": "Laboratorio",
  "email": "sara.lab.its@example.com",
  "password": "Marioabc!"
}
```

**Risposta 201** · Esempio.

```json
{
  "id": 91,
  "nome": "Sara",
  "cognome": "Laboratorio",
  "email": "sara.lab.its@example.com",
  "ruolo": "DIPENDENTE"
}
```

**Possibili errori.** 403 se l’origine della scrittura è respinta. 409 email duplicata. 422 campi mancanti, ruolo aggiunto, email o password non valida. 500 per errore interno.

<a id="api-2"></a>

#### 17.2 · Login

**POST `/api/utenti/login`** · `routes.auth.login` · Accesso pubblico

**Servizio** · auth.login → authenticate → issue. **Repository** · user.by_email, refresh_token.register.

Accedi come referente. Dopo ogni login copia solo il valore di `access_token`, senza virgolette. Apri **Authorize → BearerAuth**, incollalo senza il prefisso Bearer, conferma con **Authorize** e chiudi. Swagger invia `Authorization: Bearer ACCESS_TOKEN`. Verifica con GET `/api/utenti/me`. Conserva separatamente l'ultimo `refresh_token` per il rinnovo o l'uscita. I segnaposto negli esempi non sono credenziali valide. Per Mario usa il secondo corpo riportato subito dopo la scheda.

- Percorso senza parametri.
- Query assente.
- Corpo JSON da incollare sotto la riga HTTP.


```http
POST http://localhost:8000/api/utenti/login
```


```json
{
  "email": "academy@example.com",
  "password": "Academy123!"
}
```

**Risposta 200** · Esempio.

```json
{
  "access_token": "JWT_ACCESS_TOKEN",
  "refresh_token": "JWT_REFRESH_TOKEN",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "id": 1,
    "nome": "Elena",
    "cognome": "Villa",
    "email": "academy@example.com",
    "ruolo": "REFERENTE_ACADEMY"
  }
}
```

**Possibili errori.** 403 se l’origine della scrittura è respinta. 401 credenziali errate. 422 email non valida o password vuota. 500 per errore interno.

**Variante dipendente dello stesso POST.** Dopo il logout sostituisci tutto il corpo con il seguente.

```json
{
  "email": "mario.rossi@example.com",
  "password": "Dipendente123!"
}
```

Risposta attesa 200.

```json
{
  "access_token": "JWT_ACCESS_TOKEN",
  "refresh_token": "JWT_REFRESH_TOKEN",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "id": 3,
    "nome": "Mario",
    "cognome": "Rossi",
    "email": "mario.rossi@example.com",
    "ruolo": "DIPENDENTE"
  }
}
```


<a id="api-3"></a>

#### 17.3 · Profilo corrente

**GET `/api/utenti/me`** · `routes.auth.me` · Bearer richiesto · Entrambi

**Servizio** · profilo già risolto da dependencies.current. **Repository** · user.find.

Controlla chi sta effettuando le richieste. Qui si assume il login di Elena.

- Percorso senza parametri.
- Query assente.
- Nessun corpo da inviare.


```http
GET http://localhost:8000/api/utenti/me
```

**Risposta 200** · Esempio.

```json
{
  "id": 1,
  "nome": "Elena",
  "cognome": "Villa",
  "email": "academy@example.com",
  "ruolo": "REFERENTE_ACADEMY"
}
```

**Possibili errori.** 401 se manca una sessione valida. 500 per errore interno.

<a id="api-4"></a>

#### 17.4 · Creazione amministrativa

**POST `/api/utenti/register`** · `routes.user.registra` · Bearer richiesto · Referente

**Servizio** · user.create_user con ruolo validato. **Repository** · user.by_email, common.save.

Crea un utente. Ruolo omesso significa DIPENDENTE. Il referente può indicare anche REFERENTE_ACADEMY. Non cambia l’identità della sessione corrente.

- Percorso senza parametri.
- Query assente.
- Corpo JSON da incollare sotto la riga HTTP.


```http
POST http://localhost:8000/api/utenti/register
```


```json
{
  "nome": "Paolo",
  "cognome": "Laboratorio",
  "email": "paolo.lab.its@example.com",
  "password": "Marioabc!",
  "ruolo": "DIPENDENTE"
}
```

**Risposta 201** · Esempio.

```json
{
  "id": 92,
  "nome": "Paolo",
  "cognome": "Laboratorio",
  "email": "paolo.lab.its@example.com",
  "ruolo": "DIPENDENTE"
}
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 403 se l’origine della scrittura è respinta. 409 email duplicata. 422 ruolo, dati personali o password non validi. 500 per errore interno.

<a id="api-5"></a>

#### 17.5 · Logout

**POST `/api/utenti/logout`** · `routes.auth.logout` · Entrambi i ruoli, senza Bearer. Nessun parametro di percorso o query. Invia come application/json l'ultimo refresh valido anche se l'access è scaduto.

**Servizio** · auth.logout → consume_refresh. **Repository** · refresh_token.lock_refresh.

```json
{
  "refresh_token": "INCOLLA_IL_REFRESH_CORRENTE"
}
```

**204** senza corpo. Il server revoca il rinnovo. Un access già emesso rimane utilizzabile fino a scadenza. In Swagger usa anche **Authorize → Logout** per rimuoverlo dal client. Solo allora GET me deve dare 401. Per cambiare persona ripeti login e Authorize.

**Errori** · 401 refresh invalido, già utilizzato, scaduto o revocato, 422 corpo mancante o errato, 403 origine respinta, 500 errore interno.

<a id="api-21"></a>

#### 17.5 bis · Rinnovo

**POST `/api/utenti/refresh`** · `routes.auth.refresh` · Entrambi i ruoli. Usa il refresh ottenuto dal login o dall'ultimo rinnovo. Nessun Bearer, parametro path o query. Sostituisci il segnaposto e invia come application/json.

**Servizio** · auth.refresh → consume_refresh → issue. **Repository** · refresh_token.lock_refresh, refresh_token.register.

```json
{
  "refresh_token": "INCOLLA_IL_REFRESH_CORRENTE"
}
```

**200** · Esempio con valori fittizi.

```json
{
  "access_token": "JWT_ACCESS_TOKEN",
  "refresh_token": "JWT_REFRESH_TOKEN",
  "token_type": "bearer",
  "expires_in": 900
}
```

Ogni successo consuma il refresh precedente. Sostituisci il valore salvato e ripeti **Authorize** con il nuovo access, rimuovendo prima quello vecchio con Logout nel pannello. Verifica GET me → 200. La durata del rinnovo riparte da sette giorni. Nessun limite assoluto di sessione.

**Errori** · 401 refresh non valido, scaduto, revocato o riutilizzato, 422 JSON mancante o errato, 403 origine vietata, 500 errore interno.

### Dipendenti

<a id="api-6"></a>

#### 17.6 · Lista dipendenti

**GET `/api/dipendenti`** · `routes.employee.dipendenti` · Bearer richiesto · Referente

**Servizio** · user.employees. **Repository** · user.employees.

Recupera i soli dipendenti ordinati per cognome. Cerca mario.rossi@example.com nella risposta. La ricerca della SPA non è un parametro API.

- Percorso senza parametri.
- Query assente.
- Nessun corpo da inviare.


```http
GET http://localhost:8000/api/dipendenti
```

**Risposta 200** · Esempio di lista, limitata a una riga.

```json
[
  {
    "id": 3,
    "nome": "Mario",
    "cognome": "Rossi",
    "email": "mario.rossi@example.com",
    "ruolo": "DIPENDENTE"
  }
]
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 500 per errore interno.

<a id="api-7"></a>

#### 17.7 · Dettaglio dipendente

**GET `/api/dipendenti/{id}`** · `routes.employee.dipendente` · Bearer richiesto · Referente

**Servizio** · user.employee. **Repository** · common.get.

Controlla che l’utente 3 corrisponda a Mario.

- Percorso con `id = 3`, intero positivo.
- Query assente.
- Nessun corpo da inviare.


```http
GET http://localhost:8000/api/dipendenti/3
```

**Risposta 200** · Esempio.

```json
{
  "id": 3,
  "nome": "Mario",
  "cognome": "Rossi",
  "email": "mario.rossi@example.com",
  "ruolo": "DIPENDENTE"
}
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 422 per ID non positivo. 404 utente assente. 422 se l’ID identifica un referente. 500 per errore interno.

### Catalogo

<a id="api-8"></a>

#### 17.8 · Catalogo e ricerca

**GET `/api/corsi`** · `routes.course.corsi` · Bearer richiesto · Entrambi

**Servizio** · course.catalog. **Repository** · course.catalog.

Senza filtri restituisce il catalogo consentito, ordinato per titolo. La categoria è esatta e ricerca cerca una sottostringa del titolo senza distinguere maiuscole e minuscole.

- Percorso senza parametri.
- Query facoltativa con `categoria`, `attivo`, `ricerca`. Per questa prova inserisci `categoria = Sicurezza`, `attivo = true`, `ricerca = lavoro`.
- Nessun corpo da inviare.


```http
GET http://localhost:8000/api/corsi?categoria=Sicurezza&attivo=true&ricerca=lavoro
```

**Risposta 200** · Esempio di lista, limitata a una riga.

```json
[
  {
    "id": 1,
    "titolo": "Sicurezza sul lavoro",
    "descrizione": "Riconoscere i rischi negli ambienti di lavoro.",
    "categoria": "Sicurezza",
    "durata_ore": "1.00",
    "obbligatorio": true,
    "attivo": true
  }
]
```

**Possibili errori.** 401 se manca una sessione valida. 422 booleano di filtro invalido. 500 per errore interno.

<a id="api-9"></a>

#### 17.9 · Dettaglio corso

**GET `/api/corsi/{id}`** · `routes.course.corso` · Bearer richiesto · Entrambi

**Servizio** · course.detail → catalog. **Repository** · course.catalog.

Recupera il corso con ID 1. Il dipendente deve avere un’assegnazione associata.

- Percorso con `id = 1`, intero positivo.
- Query assente.
- Nessun corpo da inviare.


```http
GET http://localhost:8000/api/corsi/1
```

**Risposta 200** · Esempio.

```json
{
  "id": 1,
  "titolo": "Sicurezza sul lavoro",
  "descrizione": "Riconoscere i rischi negli ambienti di lavoro.",
  "categoria": "Sicurezza",
  "durata_ore": "1.00",
  "obbligatorio": true,
  "attivo": true
}
```

**Possibili errori.** 401 se manca una sessione valida. 422 per ID non positivo. 404 assente o fuori dal catalogo personale. 500 per errore interno.

<a id="api-10"></a>

#### 17.10 · Creare un corso

**POST `/api/corsi`** · `routes.course.crea_corso` · Bearer richiesto · Referente

**Servizio** · course.create. **Repository** · common.save.

Crea un corso dedicato. Annota l’ID assegnato dal server come C. Per la prova di cancellazione ripeti la creazione con un titolo distinguibile e annota T.

- Percorso senza parametri.
- Query assente.
- Corpo JSON da incollare sotto la riga HTTP.


```http
POST http://localhost:8000/api/corsi
```


```json
{
  "titolo": "Esposizione di un progetto",
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

**Risposta 201** · Esempio.

```json
{
  "id": 101,
  "titolo": "Esposizione di un progetto",
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": "2.00",
  "obbligatorio": false,
  "attivo": true
}
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 403 se l’origine della scrittura è respinta. 422 campi mancanti, durata fuori limite o flag non booleani. 500 per errore interno.

<a id="api-11"></a>

#### 17.11 · Modificare o riattivare

**PUT `/api/corsi/{id}`** · `routes.course.modifica_corso` · Bearer richiesto · Referente

**Servizio** · course.edit → common.update. **Repository** · common.get, common.save.

Sostituisci 101 con C. Il corpo completo imposta anche attivo=true. Per riattivare senza alterare altri campi copia i valori correnti, togli id e modifica soltanto attivo.

- Percorso con `id = 101`, intero positivo.
- Query assente.
- Corpo JSON da incollare sotto la riga HTTP.


```http
PUT http://localhost:8000/api/corsi/101
```


```json
{
  "titolo": "Esposizione di un progetto con esempi",
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": 3.5,
  "obbligatorio": true,
  "attivo": true
}
```

**Risposta 200** · Esempio.

```json
{
  "id": 101,
  "titolo": "Esposizione di un progetto con esempi",
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": "3.50",
  "obbligatorio": true,
  "attivo": true
}
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 422 per ID non positivo. 403 se l’origine della scrittura è respinta. 404 corso inesistente. 422 dati incompleti o non validi. 500 per errore interno.

<a id="api-12"></a>

#### 17.12 · Disattivare

**PUT `/api/corsi/{id}/disattiva`** · `routes.course.disattiva` · Bearer richiesto · Referente

**Servizio** · course.deactivate. **Repository** · common.get, common.save.

Usa C. Esegui dopo le prove di assegnazione oppure riattiva prima di assegnare.

- Percorso con `id = 101`, intero positivo.
- Query assente.
- Nessun corpo da inviare.


```http
PUT http://localhost:8000/api/corsi/101/disattiva
```

**Risposta 200** · Esempio.

```json
{
  "id": 101,
  "titolo": "Esposizione di un progetto con esempi",
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": "3.50",
  "obbligatorio": true,
  "attivo": false
}
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 422 per ID non positivo. 403 se l’origine della scrittura è respinta. 404 corso inesistente. 500 per errore interno.

<a id="api-13"></a>

#### 17.13 · Eliminare un corso privo di storico

**DELETE `/api/corsi/{id}`** · `routes.course.elimina` · Bearer richiesto · Referente

**Servizio** · course.delete. **Repository** · course.delete, common.get.

Usa solo T, il secondo corso temporaneo appena creato. Verifica prima titolo e lista vuota con corsoId=T. Non usare il numero di esempio alla cieca.

- Percorso con `id = 102`, intero positivo.
- Query assente.
- Nessun corpo da inviare.


```http
DELETE http://localhost:8000/api/corsi/102
```

**Risposta 204** · Corpo vuoto. Swagger non deve mostrare un oggetto JSON.

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 422 per ID non positivo. 403 se l’origine della scrittura è respinta. 404 corso inesistente. 409 se c’è una qualsiasi assegnazione collegata. 500 per errore interno.

### Assegnazioni

<a id="api-14"></a>

#### 17.14 · Elencare le assegnazioni

**GET `/api/assegnazioni-corsi`** · `routes.assignment.assegnazioni` · Bearer richiesto · Entrambi

**Servizio** · assignment.search → state e output. **Repository** · assignment.assignments.

Prova i filtri completi come referente. Come Mario togli dipendenteId, oppure lascia tutti i campi vuoti per l’intero storico personale. L’ordine è data di assegnazione e ID decrescenti.

- Percorso senza parametri.
- Query facoltativa con `stato`, `categoria`, `corsoId`, `dipendenteId`, `scadenzaDa`, `scadenzaA`. Per questa prova inserisci `stato = ASSEGNATO`, `categoria = Sicurezza`, `corsoId = 1`, `dipendenteId = 3`, `scadenzaDa = 2026-12-01`, `scadenzaA = 2026-12-31`.
- Nessun corpo da inviare.


```http
GET http://localhost:8000/api/assegnazioni-corsi?stato=ASSEGNATO&categoria=Sicurezza&corsoId=1&dipendenteId=3&scadenzaDa=2026-12-01&scadenzaA=2026-12-31
```

**Risposta 200** · Esempio di lista, limitata a una riga.

```json
[
  {
    "id": 1,
    "corso_id": 1,
    "dipendente_id": 3,
    "data_assegnazione": "2026-12-14",
    "data_scadenza": "2026-12-19",
    "stato": "ASSEGNATO",
    "data_completamento": null,
    "corso": {
      "id": 1,
      "titolo": "Sicurezza sul lavoro",
      "descrizione": "Riconoscere i rischi negli ambienti di lavoro.",
      "categoria": "Sicurezza",
      "durata_ore": "1.00",
      "obbligatorio": true,
      "attivo": true
    },
    "dipendente": {
      "id": 3,
      "nome": "Mario",
      "cognome": "Rossi",
      "email": "mario.rossi@example.com",
      "ruolo": "DIPENDENTE"
    },
    "giorni": 4
  }
]
```

**Possibili errori.** 401 se manca una sessione valida. 403 filtro dipendenteId usato dal dipendente. 422 stato, ID, date o intervallo non validi. 500 per errore interno.

<a id="api-15"></a>

#### 17.15 · Dettaglio assegnazione

**GET `/api/assegnazioni-corsi/{id}`** · `routes.assignment.dettaglio` · Bearer richiesto · Entrambi

**Servizio** · assignment.output. **Repository** · common.get tramite Owned.

L’ID è quello della riga di collegamento. Il referente può leggere tutte le righe. Mario può leggere la propria.

- Percorso con `id = 1`, intero positivo.
- Query assente.
- Nessun corpo da inviare.


```http
GET http://localhost:8000/api/assegnazioni-corsi/1
```

**Risposta 200** · Esempio.

```json
{
  "id": 1,
  "corso_id": 1,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-14",
  "data_scadenza": "2026-12-19",
  "stato": "ASSEGNATO",
  "data_completamento": null,
  "corso": {
    "id": 1,
    "titolo": "Sicurezza sul lavoro",
    "descrizione": "Riconoscere i rischi negli ambienti di lavoro.",
    "categoria": "Sicurezza",
    "durata_ore": "1.00",
    "obbligatorio": true,
    "attivo": true
  },
  "dipendente": {
    "id": 3,
    "nome": "Mario",
    "cognome": "Rossi",
    "email": "mario.rossi@example.com",
    "ruolo": "DIPENDENTE"
  },
  "giorni": 4
}
```

**Possibili errori.** 401 se manca una sessione valida. 422 per ID non positivo. 403 assegnazione di un altro dipendente. 404 assegnazione assente. 500 per errore interno.

<a id="api-16"></a>

#### 17.16 · Creare un’assegnazione

**POST `/api/assegnazioni-corsi`** · `routes.assignment.assegna` · Bearer richiesto · Referente

**Servizio** · assignment.transition → user.employee. **Repository** · common.get, common.save.

Sostituisci corso_id con C e verifica l’ID di Mario. Conserva l’id esterno come A. Ripeti per ottenere un secondo incarico B da annullare.

- Percorso senza parametri.
- Query assente.
- Corpo JSON da incollare sotto la riga HTTP.


```http
POST http://localhost:8000/api/assegnazioni-corsi
```


```json
{
  "corso_id": 101,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**Risposta 201** · Esempio.

```json
{
  "id": 201,
  "corso_id": 101,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29",
  "stato": "ASSEGNATO",
  "data_completamento": null,
  "corso": {
    "id": 101,
    "titolo": "Esposizione di un progetto con esempi",
    "descrizione": "Laboratorio per la commissione.",
    "categoria": "Laboratorio orale ITS",
    "durata_ore": "3.50",
    "obbligatorio": true,
    "attivo": true
  },
  "dipendente": {
    "id": 3,
    "nome": "Mario",
    "cognome": "Rossi",
    "email": "mario.rossi@example.com",
    "ruolo": "DIPENDENTE"
  },
  "giorni": 14
}
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 403 se l’origine della scrittura è respinta. 404 corso o persona non trovati. 409 corso inattivo per il nuovo abbinamento. 422 ruolo destinatario errato, campi extra, ID o date non validi. 500 per errore interno.

<a id="api-17"></a>

#### 17.17 · Modificare un’assegnazione

**PUT `/api/assegnazioni-corsi/{id}`** · `routes.assignment.modifica` · Bearer richiesto · Referente

**Servizio** · assignment.transition → user.employee. **Repository** · common.get, common.save.

Sostituisci 201 con A e corso_id con C. Mantieni il destinatario e proroga la scadenza. Il server ricalcola lo stato.

- Percorso con `id = 201`, intero positivo.
- Query assente.
- Corpo JSON da incollare sotto la riga HTTP.


```http
PUT http://localhost:8000/api/assegnazioni-corsi/201
```


```json
{
  "corso_id": 101,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2027-01-05"
}
```

**Risposta 200** · Esempio.

```json
{
  "id": 201,
  "corso_id": 101,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2027-01-05",
  "stato": "ASSEGNATO",
  "data_completamento": null,
  "corso": {
    "id": 101,
    "titolo": "Esposizione di un progetto con esempi",
    "descrizione": "Laboratorio per la commissione.",
    "categoria": "Laboratorio orale ITS",
    "durata_ore": "3.50",
    "obbligatorio": true,
    "attivo": true
  },
  "dipendente": {
    "id": 3,
    "nome": "Mario",
    "cognome": "Rossi",
    "email": "mario.rossi@example.com",
    "ruolo": "DIPENDENTE"
  },
  "giorni": 21
}
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 422 per ID non positivo. 403 se l’origine della scrittura è respinta. 404 corso o persona non trovati. 409 corso inattivo per il nuovo abbinamento. 422 ruolo destinatario errato, campi extra, ID o date non validi. 404 incarico assente. 409 stato finale. 500 per errore interno.

<a id="api-18"></a>

#### 17.18 · Annullare un’assegnazione

**PUT `/api/assegnazioni-corsi/{id}/annulla`** · `routes.assignment.annulla` · Bearer richiesto · Referente

**Servizio** · assignment.transition con annulla. **Repository** · common.get, common.save.

Scegli B. La riga rimane nello storico, esclusa dai conteggi statistici.

- Percorso con `id = 202`, intero positivo.
- Query assente.
- Nessun corpo da inviare.


```http
PUT http://localhost:8000/api/assegnazioni-corsi/202/annulla
```

**Risposta 200** · Esempio.

```json
{
  "id": 202,
  "corso_id": 101,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29",
  "stato": "ANNULLATO",
  "data_completamento": null,
  "corso": {
    "id": 101,
    "titolo": "Esposizione di un progetto con esempi",
    "descrizione": "Laboratorio per la commissione.",
    "categoria": "Laboratorio orale ITS",
    "durata_ore": "3.50",
    "obbligatorio": true,
    "attivo": true
  },
  "dipendente": {
    "id": 3,
    "nome": "Mario",
    "cognome": "Rossi",
    "email": "mario.rossi@example.com",
    "ruolo": "DIPENDENTE"
  },
  "giorni": 14
}
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 422 per ID non positivo. 403 se l’origine della scrittura è respinta. 404 incarico assente. 409 stato finale. 500 per errore interno.

<a id="api-19"></a>

#### 17.19 · Completare un corso

**PUT `/api/assegnazioni-corsi/{id}/completa`** · `routes.assignment.completa` · Bearer richiesto · Dipendente proprietario

**Servizio** · assignment.transition con completa. **Repository** · common.get, common.save.

Accedi come Mario e indica A. La data corrente viene impostata sul server. Esempio dopo la proroga.

- Percorso con `id = 201`, intero positivo.
- Query assente.
- Nessun corpo da inviare.


```http
PUT http://localhost:8000/api/assegnazioni-corsi/201/completa
```

**Risposta 200** · Esempio.

```json
{
  "id": 201,
  "corso_id": 101,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2027-01-05",
  "stato": "COMPLETATO",
  "data_completamento": "2026-12-15",
  "corso": {
    "id": 101,
    "titolo": "Esposizione di un progetto con esempi",
    "descrizione": "Laboratorio per la commissione.",
    "categoria": "Laboratorio orale ITS",
    "durata_ore": "3.50",
    "obbligatorio": true,
    "attivo": true
  },
  "dipendente": {
    "id": 3,
    "nome": "Mario",
    "cognome": "Rossi",
    "email": "mario.rossi@example.com",
    "ruolo": "DIPENDENTE"
  },
  "giorni": 21
}
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 422 per ID non positivo. 403 se l’origine della scrittura è respinta. 403 proprietario diverso. 404 riga assente. 409 stato finale o data iniziale futura. 500 per errore interno.

### Statistiche

<a id="api-20"></a>

#### 17.20 · Statistiche mensili

**GET `/api/statistiche/academy`** · `routes.statistics.statistiche` · Bearer richiesto · Referente

**Servizio** · statistics.statistics → domain.completion_rate. **Repository** · statistics.report.

Senza filtri ottieni tutti i gruppi. Qui si presume la creazione di A e B, con A completata e B annullata. Per un risultato isolato scegli una categoria nuova. Nessun dato produce 200 e [].

- Percorso senza parametri.
- Query facoltativa con `categoria`, `dipendenteId`, `mese`, `dataDa`, `dataA`. Per questa prova inserisci `mese = 2026-12`, `categoria = Laboratorio orale ITS`, `dipendenteId = 3`, `dataDa = 2026-12-01`, `dataA = 2026-12-31`.
- Nessun corpo da inviare.


```http
GET http://localhost:8000/api/statistiche/academy?mese=2026-12&categoria=Laboratorio%20orale%20ITS&dipendenteId=3&dataDa=2026-12-01&dataA=2026-12-31
```

**Risposta 200** · Esempio di lista, limitata a una riga.

```json
[
  {
    "mese": "2026-12",
    "categoria": "Laboratorio orale ITS",
    "numeroAssegnazioni": 1,
    "numeroCompletamenti": 1,
    "percentualeCompletamento": 100
  }
]
```

**Possibili errori.** 401 se manca una sessione valida. 403 per ruolo errato. 422 mese, intervallo, data o dipendenteId non validi. 500 per errore interno.
### Percorsi tecnici FastAPI

**GET `/health`** · Pubblico, definito da app/main.py nella funzione health. Nessun parametro, corpo, token, servizio applicativo o repository. HTTP 200 atteso se il processo risponde.

```json
{"status":"ok"}
```

Nel JSON esportato scegli lo sviluppo locale oppure il server parametrico e sostituisci host con il solo dominio del Web Service. Su Render apri /docs direttamente sul backend. La specifica servita in produzione usa la radice relativa alla stessa origine.


Servono la documentazione e non compaiono come operazioni applicative nello schema. Tutti usano GET pubblico, senza parametri obbligatori o corpo.

| URL | Risposta attesa | Impiego |
|---|---|---|
| http://localhost:8000/docs | 200 HTML | Swagger UI interattiva. |
| http://localhost:8000/redoc | 200 HTML | Consultazione ReDoc. |
| http://localhost:8000/openapi.json | 200 JSON | Specifica completa. L'oggetto contiene openapi, info, paths e components. |
| http://localhost:8000/docs/oauth2-redirect | 200 HTML | Pagina tecnica inclusa da FastAPI. Non partecipa al login con Bearer. |

Un percorso sconosciuto restituisce normalmente 404. Il middleware CORS può rispondere a OPTIONS. Non esiste un endpoint applicativo dedicato a OPTIONS, alla cancellazione degli utenti, al cambio password o alla cancellazione fisica delle assegnazioni.

<a id="cap-18"></a>

## 18. Laboratorio Swagger UI

### Preparazione in sicurezza

Per le scritture usa un database di prova già migrato e popolato con i dati dimostrativi. Verifica che la porta 8000 sia libera. Se un altro server sta già servendo il database principale su 8000, non confonderlo con quello di prova. Per Swagger usa la porta 8000 indicata in servers. Sulla 8001 usa Postman con baseUrl aggiornata. Dalla radice del progetto apri un terminale PowerShell dedicato.

```powershell
Set-Location .\backend
$env:APP_ENV = 'test'
$py = '.\.venv\Scripts\python.exe'
$destinazione = & $py -B -c "from app.database import engine; print(engine.url.database)"
if ($LASTEXITCODE -ne 0 -or $destinazione -ne 'academy_test') {
    throw 'Controllare la configurazione del database di prova'
}
# Solo per predisporre il database di prova, se ancora vuoto
& $py -m alembic upgrade head
if ($LASTEXITCODE) { throw 'Migrazione del database di prova fallita' }
& $py -m scripts.seed
if ($LASTEXITCODE) { throw 'Inizializzazione della demo fallita' }
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Il nome impostato in DATABASE_URL resta academy. È config.py che seleziona academy_test per il processo. Chiudendo il terminale si perde l'impostazione locale. Per una prima installazione vedi il capitolo 22. Le scritture da Swagger restano nel database scelto, a differenza dei test con rollback.

Per usare anche React nella dimostrazione, avvia il frontend da un secondo terminale nella radice. Il comando seguente presuppone che il server di prova appena avviato usi la porta 8000. Se usi la porta 8001 per le API React cambia anche VITE_API_URL. Controlla prima che la porta 5173 sia libera e che FRONTEND_URL del backend corrisponda al frontend.

```powershell
Set-Location .\frontend
$env:VITE_API_URL = 'http://localhost:8000/api'
npm.cmd run dev
```

In questa procedura avvia i due servizi manualmente. Il normale start.bat potrebbe riutilizzare un server preesistente collegato a un database diverso. Ferma i processi dimostrativi con Ctrl+C prima dei test Playwright per evitare conflitti di porte.

### Account del seed

| ID locale di riferimento | Nome | Email | Password solo demo | Ruolo |
|---|---|---|---|---|
| 1 | Elena Villa | academy@example.com | `Academy123!` | Referente |
| 2 | Paolo Serra | paolo.serra@example.com | `Academy123!` | Referente |
| 3 | Mario Rossi | mario.rossi@example.com | `Dipendente123!` | Dipendente |
| 4 | Lucia Bianchi | lucia.bianchi@example.com | `Dipendente123!` | Dipendente |
| 5 | Anna Conti | anna.conti@example.com | `Dipendente123!` | Dipendente |
| 6 | Marco Riva | marco.riva@example.com | `Dipendente123!` | Dipendente |
| 7 | Sara Costa | sara.costa@example.com | `Dipendente123!` | Dipendente |
| 8 | Luca Greco | luca.greco@example.com | `Dipendente123!` | Dipendente |

Gli otto indirizzi sono presenti in academy. Le password sono quelle previste dallo script demo. Le sequenze di un'altra installazione possono assegnare ID diversi. Usare me e l'elenco dei dipendenti per verificarli.

### Esecuzione di una richiesta

1. Apri [Swagger UI](http://localhost:8000/docs) e controlla che il titolo sia Academy aziendale.
2. Cerca il percorso e il metodo della scheda del capitolo 17. Lo stesso percorso può avere più metodi.
3. Espandi la riga e scegli **Try it out**. Se appare soltanto una pagina vuota controlla il caricamento degli asset esterni e apri direttamente la specifica JSON.
4. Per il login usa [17.2](#api-2). In **Request body** seleziona application/json. Incolla esclusivamente il blocco JSON, senza la riga HTTP e senza i delimitatori Markdown.
5. Premi **Execute**. Nella sezione **Server response** controlla **Code** e **Response body**. I modelli precompilati sotto **Responses** sono esempi, non provano che il server abbia eseguito la chiamata.
6. Dopo ogni login copia solo il valore di `access_token`, senza virgolette. Apri **Authorize → BearerAuth**, incollalo senza il prefisso Bearer, conferma con **Authorize** e chiudi. Swagger invia `Authorization: Bearer ACCESS_TOKEN`. Verifica con GET `/api/utenti/me`. Conserva separatamente l'ultimo `refresh_token` per il rinnovo o l'uscita. I segnaposto negli esempi non sono credenziali valide.
7. Per i percorsi con `{id}` digita il numero nel campo path. Per la query usa le singole caselle. Lascia vuoti i filtri inutilizzati, senza digitare null. Le date devono essere nel formato anno-mese-giorno. Non incollare la URL completa nelle caselle.
8. Se non è previsto un corpo premi Execute dopo aver impostato i parametri. Una risposta 204 vuota è un successo. Su 4xx leggi detail. Con 401 ripeti il login se non stai provando proprio l'anonimato.
9. Per rinnovare usa [refresh](#api-21), poi sostituisci entrambi i token. Prima di cambiare persona esegui [logout](#api-5), rimuovi il Bearer da Authorize e ripeti il login.
10. Per importare lo schema usa File → Import file in Swagger Editor con supporto OpenAPI 3.1 e scegli openapi.json. Prova le operazioni sulla UI locale per rispettare CORS. Chiudi il server di prova con Ctrl+C.

<a id="postman"></a>

### Postman e Collection Runner

1. Apri **Import**, scegli [Academy.postman_collection.json](Academy.postman_collection.json) e controlla le variabili della raccolta. Usa baseUrl http://localhost:8000 solo se serve academy_test. Per un server di prova Render usa la sola origine HTTPS assegnata e verifica prima Infrastruttura → GET /health. Esegui il logout prima di cambiare ambiente. Evita variabili di ambiente omonime.
2. In Autenticazione esegui Login Referente Academy oppure Login Dipendente. I valori iniziali derivano dal seed. Lo script salva accessToken e refreshToken e verifica il ruolo in user.
3. Le richieste protette ereditano Bearer Token dalla raccolta. Invia Profilo autenticato e confronta l'ID con quello del login. Le richieste pubbliche e quelle di rinnovo o uscita usano No Auth.
4. Esegui Rinnova e sostituisci i token. Verifica in Test Results che entrambi siano cambiati. Un logout 204 rimuove i valori locali. Non esportare il file con token valorizzati.
5. Le cartelle di dominio preparano account, date e ID in ordine. Per una prova completa usa Run folder, una iterazione sequenziale dalla prima richiesta. Le scritture del Runner persistono sul database scelto. La prova DELETE positiva usa soltanto un corso temporaneo.
6. Esegui le quattro cartelle negative separatamente. Le variabili locali precedente e revocato durano solo durante le prove di riuso. Per i casi di scadenza assegna localmente a expiredAccess e expiredRefresh token ottenuti con un login separato e lasciati scadere senza rinnovo. Se vuote, queste richieste vengono saltate. Cancella i valori dopo la prova.
7. Seleziona **DEMO ESAME – Flusso completo** ed esegui i 19 passaggi. Il referente trova Mario, crea e modifica il corso, lo assegna e rinnova la sessione. Mario completa e riceve 403 sulle statistiche. Il referente verifica il gruppo al 100%. Dopo il logout finale la prova anonima restituisce 401.


### Taccuino degli identificativi

| Simbolo | Da dove ricavarlo | Uso |
|---|---|---|
| M | GET dipendenti, email di Mario | dipendente_id nel corpo e dipendenteId nei filtri. |
| C | POST corsi, campo id | Modifica, assegnazione e disattivazione del corso di prova. |
| T | Secondo POST corsi con titolo differente | Unico corso da eliminare con successo. Non assegnarlo. |
| A | Primo POST assegnazioni, id esterno | Modifica e completamento. |
| B | Secondo POST assegnazioni, id esterno | Annullamento. |
| L | GET assegnazioni filtrato con l'ID di Lucia | Verifiche di accesso negato quando si accede come Mario. |

Nelle risposte annidate `id`, `corso.id` e `dipendente.id` hanno significati diversi. Il campo giorni è calcolato, non va restituito al server nel PUT.

<a id="cap-19"></a>

## 19. Test positivi in ordine di esecuzione

Usa l'ambiente di prova del capitolo 18. Ogni collegamento nella colonna **Richiesta** apre la scheda con il JSON integrale o l'indicazione di corpo assente. I valori nella colonna successiva prevalgono sugli ID e sulle date dimostrative. Ogni passo presuppone il successo dei precedenti. Gli esiti sono attesi, non un nuovo verbale di esecuzione.

| N. | Sessione | Richiesta e corpo | Dati da compilare o prerequisiti | Esito atteso |
|---:|---|---|---|---|
| 1 | Anonimo | [POST `/api/utenti/signup`](#api-1) · JSON | Usa un indirizzo nuovo. | **201** Profilo DIPENDENTE. Nessuna sessione automatica. |
| 2 | Anonimo | [POST `/api/utenti/login`](#api-2) · JSON | Usa il primo JSON, quello di Elena. | **200** Profilo referente e coppia JWT. |
| 2 bis | Elena | [POST refresh](#api-21) · JSON | Ultimo refresh, aggiorna Authorize. | **200** Coppia nuova. |
| 3 | Elena | [GET `/api/utenti/me`](#api-3) · senza corpo | Nessun parametro. | **200** Ruolo REFERENTE_ACADEMY. |
| 4 | Elena | [POST `/api/utenti/register`](#api-4) · JSON | Scegli una seconda email libera. | **201** Nuovo profilo con il ruolo scelto. |
| 5 | Elena | [GET `/api/dipendenti`](#api-6) · senza corpo | Nessun filtro. Annota M e l’ID di Lucia. | **200** Solo profili dipendente. |
| 6 | Elena | [GET `/api/dipendenti/{id}`](#api-7) · senza corpo | id=M. | **200** Nome e indirizzo di Mario. |
| 7 | Elena | [GET `/api/corsi`](#api-8) · senza corpo | Prova prima senza parametri, poi categoria=Sicurezza, attivo=true e ricerca=lavoro. Prova separatamente attivo=false. | **200** Lista coerente con ogni filtro. |
| 8 | Elena | [GET `/api/corsi/{id}`](#api-9) · senza corpo | id del corso Sicurezza sul lavoro, localmente 1. | **200** Dettaglio con durata e categoria. |
| 9 | Elena | [POST `/api/corsi`](#api-10) · JSON | Scegli una categoria nuova. Conserva C. | **201** Corso attivo. |
| 10 | Elena | [PUT `/api/corsi/{id}`](#api-11) · JSON | id=C e stessa categoria del passo precedente. | **200** Titolo aggiornato e durata 3,50. |
| 11 | Elena | [PUT `/api/corsi/{id}/disattiva`](#api-12) · senza corpo | id=C. | **200** attivo=false. |
| 12 | Elena | [PUT `/api/corsi/{id}`](#api-11) · JSON | id=C, conserva i valori e attivo=true. | **200** Corso riattivato. |
| 13 | Elena | [POST `/api/corsi`](#api-10) · JSON | Ripeti il POST con titolo “Solo cancellazione”. Conserva T. | **201** Secondo corso distinto. |
| 14 | Elena | [DELETE `/api/corsi/{id}`](#api-13) · senza corpo | id=T, dopo avere verificato che corsoId=T non dia assegnazioni. | **204** Corpo vuoto. Il corso C è ancora presente. |
| 15 | Elena | [POST `/api/assegnazioni-corsi`](#api-16) · JSON | corso_id=C, dipendente_id=M, inizio oggi e scadenza fra 14 giorni. Conserva A. | **201** Stato ASSEGNATO. |
| 16 | Elena | [PUT `/api/assegnazioni-corsi/{id}`](#api-17) · JSON | id=A, corpo con C e M, aumenta la scadenza di una settimana. | **200** Nuova scadenza e giorni aggiornati. |
| 17 | Elena | [POST `/api/assegnazioni-corsi`](#api-16) · JSON | Ripeti la creazione per C e M, conserva B distinto da A. | **201** Nuovo incarico. |
| 18 | Elena | [PUT `/api/assegnazioni-corsi/{id}/annulla`](#api-18) · senza corpo | id=B. | **200** ANNULLATO, data_completamento nulla. |
| 19 | Elena | [GET `/api/assegnazioni-corsi`](#api-14) · senza corpo | Prova tutti i filtri della scheda sul seed. Poi usa corsoId=C e dipendenteId=M con stato=ASSEGNATO e successivamente ANNULLATO. | **200** Trovi rispettivamente A e B. |
| 20 | Elena | [GET `/api/assegnazioni-corsi/{id}`](#api-15) · senza corpo | id=A. | **200** Oggetti corso e dipendente corretti. |
| 21 | Elena | [GET `/api/statistiche/academy`](#api-20) · senza corpo | Categoria nuova, mese iniziale e M. Adatta il periodo. | **200** Prima del completamento 0 su 1. |
| 22 | Elena | [POST `/api/utenti/logout`](#api-5) · JSON | Ultimo refresh, poi svuota Authorize. | **204** Rinnovo revocato. |
| 23 | Anonimo | [POST `/api/utenti/login`](#api-2) · JSON | Usa il secondo JSON per Mario. | **200** Profilo DIPENDENTE. |
| 24 | Mario | [GET `/api/corsi`](#api-8) · senza corpo | Nessun filtro. | **200** Lista limitata ai propri corsi. |
| 25 | Mario | [GET `/api/assegnazioni-corsi`](#api-14) · senza corpo | Solo corsoId=C. Non usare dipendenteId. | **200** Trovi le proprie righe. |
| 26 | Mario | [GET `/api/assegnazioni-corsi/{id}`](#api-15) · senza corpo | id=A. | **200** Conferma dipendente.id=M. |
| 27 | Mario | [PUT `/api/assegnazioni-corsi/{id}/completa`](#api-19) · senza corpo | id=A, corso già iniziato. | **200** COMPLETATO e data odierna. |
| 28 | Mario | [POST `/api/utenti/logout`](#api-5) · JSON | Ultimo refresh, poi svuota Authorize. | **204** Sessione chiusa. |
| 29 | Anonimo | [POST `/api/utenti/login`](#api-2) · JSON | Ripeti il primo JSON. | **200** Nuovo accesso come Elena. |
| 30 | Elena | [GET `/api/statistiche/academy`](#api-20) · senza corpo | Ripeti esattamente i filtri del passo 21. Poi prova senza filtri. | **200** 100% sul gruppo isolato. Senza filtri appare il riepilogo aziendale. |
| 31 | Elena | [PUT `/api/corsi/{id}/disattiva`](#api-12) · senza corpo | id=C. | **200** Corso disattivato con storico conservato. |
| 32 | Elena | [POST `/api/utenti/logout`](#api-5) · JSON | Ultimo refresh, poi svuota Authorize. | **204** Fine prova. |

**Verifica aggiuntiva dei filtri statistici.** Come Elena ripeti GET statistiche separatamente con mese del test, categoria nuova, dipendenteId=M, dataDa e dataA uguali al giorno di assegnazione. Infine combinali. Ogni risultato deve rispettare tutti i limiti impostati. Un filtro `mese = 1900-01` sul dataset demo dà una lista vuota.

<a id="cap-20"></a>

## 20. Errori HTTP e test negativi

| Codice | Interpretazione nel progetto |
|---|---|
| 200 OK | Lettura, autenticazione, modifica o transizione completata con JSON. |
| 201 Created | Nuovo utente, corso o incarico. |
| 204 No Content | Logout o eliminazione corso riusciti. Nessun JSON. |
| 400 Bad Request | Nessuna regola applicativa esplicita usa 400. Il middleware CORS può rifiutare una pre-richiesta OPTIONS non ammessa. |
| 401 Unauthorized | Credenziali errate, utente non disponibile o Bearer assente, scaduto o non verificabile. |
| 403 Forbidden | Ruolo o proprietà insufficienti, filtro riservato, origine non consentita o non verificabile. |
| 404 Not Found | Risorsa assente o corso fuori dal perimetro personale. Un percorso API inesistente può dare il messaggio standard del framework. |
| 405 Method Not Allowed | Metodo non previsto su un percorso esistente. È una risposta del framework. |
| 409 Conflict | Email già usata, vincolo referenziale, corso inattivo, stato finale, inizio futuro o conflitto di integrità. |
| 422 Unprocessable Entity | Dati non validi nel percorso, nella query o nel corpo. Il gestore espone solo il primo errore. |
| 500 Internal Server Error | Eccezione inattesa. Il client riceve “Errore interno del server”. Consultare i log locali senza riportare segreti. |

**Altri casi da riconoscere.** Le scritture con Origin non ammessa possono dare “Origine non consentita”. Se manca Origin e Sec-Fetch-Site indica un contesto non permesso, il messaggio è “Origine non verificabile”. Un conflitto di integrità diverso da 23503 produce “Dati in conflitto con un record esistente”. Non provocare guasti al database per ottenere un 500.

**Come leggere le 43 schede.** Usa il Bearer del ruolo indicato per ogni prova autenticata. Togli il valore da Authorize per le prove anonime. Le risposte sono attese secondo il codice. Usa il login del capitolo 17 prima di ogni gruppo e cambia utente con logout. Inserisci un solo errore alla volta. Se Swagger blocca un valore fuori dall'enumerazione prima della richiesta, usa un client HTTP sul medesimo server di prova per verificare il 422. Le date del laboratorio si possono aggiornare mantenendo la relazione fra i giorni.
### Prove dedicate ai JWT

Su academy_test esegui il login di Elena o Mario. Per GET me non ci sono corpo o parametri. Imposta il Bearer con Authorize oppure rimuovilo per la prova anonima. Per POST non usare Bearer e sostituisci soltanto il valore di refresh_token nel JSON seguente. Non inviare parametri di query o percorso.

```json
{
  "refresh_token": "INCOLLA_IL_REFRESH_CORRENTE"
}
```

| Obiettivo | Metodo e percorso | Preparazione e valore | Risultato e causa |
|---|---|---|---|
| Anonimo | GET /api/utenti/me | Rimuovi il Bearer | 401, manca l'identità |
| Firma alterata | GET /api/utenti/me | Aggiungi x all'access | 401, firma errata |
| Access scaduto | GET /api/utenti/me | Attendi oltre 15 minuti dal login standard | 401, exp superato |
| Tipo errato | GET /api/utenti/me | Usa il refresh come Bearer | 401, chiave e tipo errati |
| Tipo inverso | POST /api/utenti/refresh | Incolla l'access nel corpo | 401, chiave e tipo errati |
| Refresh malformato | POST /api/utenti/refresh | Usa il valore testuale invalido | 401, formato JWT assente |
| Refresh scaduto | POST /api/utenti/refresh | Usa una coppia separata dopo oltre 7 giorni senza rinnovo | 401, scadenza superata |
| Riutilizzo | POST /api/utenti/refresh | Ripeti il corpo di un rinnovo riuscito | 401, riga già revocata |
| Concorrenza | POST /api/utenti/refresh | Invia due richieste simultanee con lo stesso refresh nuovo | Un 200 e un 401, blocco di riga |
| Dopo logout | POST /api/utenti/refresh | Ripeti il valore usato nel logout riuscito | 401, rinnovo revocato |
| Revoca ripetuta | POST /api/utenti/logout | Ripeti il corpo del logout | 401, revoca già presente |
| Campo obbligatorio | POST /api/utenti/logout o refresh | Invia `{}` | 422, manca refresh_token |

Per GET il 401 include `WWW-Authenticate: Bearer` e il corpo seguente.

```json
{
  "detail": "Sessione scaduta o non valida"
}
```

Per refresh e logout con JWT rifiutato il 401 restituisce questo corpo.

```json
{
  "detail": "Refresh token scaduto, revocato o non valido"
}
```

Un dipendente con access valido riceve invece 403 su GET /api/statistiche/academy. Nessun rinnovo può cambiarne il ruolo.


#### N01 · Password errata

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/login`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "email": "mario.rossi@example.com",
  "password": "PasswordErrata!"
}
```

**Atteso · 401** — La verifica Argon2 non corrisponde al valore memorizzato.

```json
{
  "detail": "Credenziali non valide"
}
```


#### N02 · Email inesistente

**Prima della prova.** Scegli un indirizzo formalmente valido mai registrato. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/login`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "email": "assente.its@example.com",
  "password": "Dipendente123!"
}
```

**Atteso · 401** — Il server non distingue pubblicamente un indirizzo sconosciuto da una password errata.

```json
{
  "detail": "Credenziali non valide"
}
```


#### N03 · Profilo senza accesso

**Prima della prova.** Svuota Authorize oppure apri una finestra privata. **Sessione** — Senza sessione.

**Richiesta** — GET `/api/utenti/me`. **Parametri** — Nessuno.

Nessun corpo JSON.

**Atteso · 401** — Il Bearer manca.

```json
{
  "detail": "Sessione scaduta o non valida"
}
```


#### N04 · Email duplicata

**Prima della prova.** Mario deve essere già presente. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/signup`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "nome": "Sara",
  "cognome": "Laboratorio",
  "email": "MARIO.ROSSI@example.com",
  "password": "Marioabc!"
}
```

**Atteso · 409** — Dopo la conversione in minuscolo l’indirizzo coincide con Mario.

```json
{
  "detail": "Email già registrata"
}
```


#### N05 · Password di prova Mario1

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/signup`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "nome": "Sara",
  "cognome": "Laboratorio",
  "email": "sara.lab.its@example.com",
  "password": "Mario1"
}
```

**Atteso · 422** — La lunghezza è sei.

```json
{
  "detail": "La password deve contenere almeno 8 caratteri."
}
```


#### N06 · Password di prova mario123

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/signup`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "nome": "Sara",
  "cognome": "Laboratorio",
  "email": "sara.lab.its@example.com",
  "password": "mario123"
}
```

**Atteso · 422** — Manca una maiuscola.

```json
{
  "detail": "La password deve contenere almeno una lettera maiuscola."
}
```


#### N07 · Password di prova Marioabc

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/signup`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "nome": "Sara",
  "cognome": "Laboratorio",
  "email": "sara.lab.its@example.com",
  "password": "Marioabc"
}
```

**Atteso · 422** — Sono presenti solo lettere.

```json
{
  "detail": "La password deve contenere almeno un numero o un carattere speciale."
}
```


#### N08 · Nome mancante

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/signup`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "cognome": "Laboratorio",
  "email": "sara.lab.its@example.com",
  "password": "Marioabc!"
}
```

**Atteso · 422** — Signup richiede il nome.

```json
{
  "detail": "Valore mancante o non valido per nome"
}
```


#### N09 · Email malformata

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/signup`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "nome": "Sara",
  "cognome": "Laboratorio",
  "email": "mario",
  "password": "Marioabc!"
}
```

**Atteso · 422** — EmailStr scarta il formato.

```json
{
  "detail": "Valore mancante o non valido per email"
}
```


#### N10 · Autopromozione a referente

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/signup`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "nome": "Sara",
  "cognome": "Laboratorio",
  "email": "sara.lab.its@example.com",
  "password": "Marioabc!",
  "ruolo": "REFERENTE_ACADEMY"
}
```

**Atteso · 422** — Signup non ammette la proprietà ruolo. La richiesta non raggiunge create_user.

```json
{
  "detail": "Valore mancante o non valido per ruolo"
}
```


#### N11 · Creazione amministrativa anonima

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Senza sessione.

**Richiesta** — POST `/api/utenti/register`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "nome": "Paolo",
  "cognome": "Laboratorio",
  "email": "paolo.lab.its@example.com",
  "password": "Marioabc!",
  "ruolo": "DIPENDENTE"
}
```

**Atteso · 401** — Il percorso amministrativo richiede una sessione.

```json
{
  "detail": "Sessione scaduta o non valida"
}
```


#### N12 · Creazione amministrativa da dipendente

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Mario, dipendente.

**Richiesta** — POST `/api/utenti/register`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "nome": "Paolo",
  "cognome": "Laboratorio",
  "email": "paolo.lab.its@example.com",
  "password": "Marioabc!",
  "ruolo": "DIPENDENTE"
}
```

**Atteso · 403** — La dipendenza Manager richiede un referente.

```json
{
  "detail": "Operazione non autorizzata"
}
```


#### N13 · Creazione corso da dipendente

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Mario, dipendente.

**Richiesta** — POST `/api/corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "titolo": "Esposizione di un progetto",
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

**Atteso · 403** — Il dipendente può soltanto consultare il proprio catalogo.

```json
{
  "detail": "Operazione non autorizzata"
}
```


#### N14 · Modifica corso da dipendente

**Prima della prova.** Crea un corso temporaneo attivo C. Sostituisci 101 con C e 3 con l’ID di Mario dove presenti. **Sessione** — Mario, dipendente.

**Richiesta** — PUT `/api/corsi/{id}`. **Parametri** — id=C.

Corpo da copiare.

```json
{
  "titolo": "Esposizione di un progetto con esempi",
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": 3.5,
  "obbligatorio": true,
  "attivo": true
}
```

**Atteso · 403** — Il controllo del ruolo precede la scrittura.

```json
{
  "detail": "Operazione non autorizzata"
}
```


#### N15 · Autoassegnazione

**Prima della prova.** Crea un corso temporaneo attivo C. Sostituisci 101 con C e 3 con l’ID di Mario dove presenti. **Sessione** — Mario, dipendente.

**Richiesta** — POST `/api/assegnazioni-corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "corso_id": 101,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**Atteso · 403** — La creazione è riservata al referente anche quando il destinatario coincide con il chiamante.

```json
{
  "detail": "Operazione non autorizzata"
}
```


#### N16 · Lettura di una riga altrui

**Prima della prova.** Come Elena recupera prima una riga di Lucia, localmente 8. Esci e accedi come Mario. **Sessione** — Mario, dipendente.

**Richiesta** — GET `/api/assegnazioni-corsi/{id}`. **Parametri** — id=8 oppure L.

Nessun corpo JSON.

**Atteso · 403** — Il proprietario non è Mario.

```json
{
  "detail": "Operazione non autorizzata"
}
```


#### N17 · Completamento altrui

**Prima della prova.** Come Elena recupera prima una riga di Lucia, localmente 8. Esci e accedi come Mario. **Sessione** — Mario, dipendente.

**Richiesta** — PUT `/api/assegnazioni-corsi/{id}/completa`. **Parametri** — id=8 oppure L.

Nessun corpo JSON.

**Atteso · 403** — Owned nega l’operazione prima della transizione.

```json
{
  "detail": "Operazione non autorizzata"
}
```


#### N18 · Accesso al riepilogo aziendale

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Mario, dipendente.

**Richiesta** — GET `/api/statistiche/academy`. **Parametri** — Nessuno.

Nessun corpo JSON.

**Atteso · 403** — Il report è riservato ai referenti.

```json
{
  "detail": "Operazione non autorizzata"
}
```


#### N19 · Filtro personale vietato

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Mario, dipendente.

**Richiesta** — GET `/api/assegnazioni-corsi`. **Parametri** — dipendenteId=3.

Nessun corpo JSON.

**Atteso · 403** — Il filtro è riservato al referente anche se Mario usa il proprio ID.

```json
{
  "detail": "Operazione non autorizzata"
}
```


#### N20 · Corso senza titolo

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

**Atteso · 422** — Campo obbligatorio per CourseCreate.

```json
{
  "detail": "Valore mancante o non valido per titolo"
}
```


#### N21 · Corso senza categoria

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "titolo": "Esposizione di un progetto",
  "descrizione": "Laboratorio per la commissione.",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

**Atteso · 422** — Campo obbligatorio per CourseCreate.

```json
{
  "detail": "Valore mancante o non valido per categoria"
}
```


#### N22 · Durata uguale a -1

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "titolo": "Esposizione di un progetto",
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": -1,
  "obbligatorio": false,
  "attivo": true
}
```

**Atteso · 422** — È richiesto un numero strettamente positivo.

```json
{
  "detail": "Valore mancante o non valido per durata_ore"
}
```


#### N23 · Durata uguale a 0

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "titolo": "Esposizione di un progetto",
  "descrizione": "Laboratorio per la commissione.",
  "categoria": "Laboratorio orale ITS",
  "durata_ore": 0,
  "obbligatorio": false,
  "attivo": true
}
```

**Atteso · 422** — È richiesto un numero strettamente positivo.

```json
{
  "detail": "Valore mancante o non valido per durata_ore"
}
```


#### N24 · Corso inesistente

**Prima della prova.** Verifica prima che il numero 2147483647 non esista nel database di prova. **Sessione** — Elena, referente.

**Richiesta** — GET `/api/corsi/{id}`. **Parametri** — id=2147483647.

Nessun corpo JSON.

**Atteso · 404** — La ricerca nel catalogo non restituisce righe.

```json
{
  "detail": "Corso non trovato"
}
```


#### N25 · Dipendente inesistente

**Prima della prova.** Verifica prima che il numero 2147483647 non esista nel database di prova. **Sessione** — Elena, referente.

**Richiesta** — GET `/api/dipendenti/{id}`. **Parametri** — id=2147483647.

Nessun corpo JSON.

**Atteso · 404** — Il recupero per chiave primaria non trova l’utente.

```json
{
  "detail": "Risorsa non trovata"
}
```


#### N26 · Corso inattivo

**Prima della prova.** Controlla con GET corsi e attivo=false che 12 sia Archivio digitale. Se necessario usa il tuo corso di prova disattivato. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/assegnazioni-corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "corso_id": 12,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**Atteso · 409** — Un nuovo incarico richiede un corso attivo.

```json
{
  "detail": "Il corso selezionato non è attivo"
}
```


#### N27 · Destinatario inesistente

**Prima della prova.** Verifica prima che il numero 2147483647 non esista nel database di prova. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/assegnazioni-corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "corso_id": 1,
  "dipendente_id": 2147483647,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**Atteso · 404** — Il servizio cerca prima il dipendente.

```json
{
  "detail": "Risorsa non trovata"
}
```


#### N28 · Corso assente in assegnazione

**Prima della prova.** Verifica prima che il numero 2147483647 non esista nel database di prova. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/assegnazioni-corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "corso_id": 2147483647,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**Atteso · 404** — L’utente è valido ma manca il corso.

```json
{
  "detail": "Risorsa non trovata"
}
```


#### N29 · Referente usato come destinatario

**Prima della prova.** Verifica l’ID 1 di Elena tramite me. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/assegnazioni-corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "corso_id": 1,
  "dipendente_id": 1,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**Atteso · 422** — Il ruolo di Elena è incompatibile con un incarico.

```json
{
  "detail": "Seleziona un dipendente"
}
```


#### N30 · Scadenza prima dell’inizio

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/assegnazioni-corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "corso_id": 1,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-14"
}
```

**Atteso · 422** — Il validatore confronta i due giorni.

```json
{
  "detail": "La data di scadenza non può precedere la data di assegnazione"
}
```


#### N31 · Giorno impossibile

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/assegnazioni-corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "corso_id": 1,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-02-30"
}
```

**Atteso · 422** — La data non esiste nel calendario.

```json
{
  "detail": "Valore mancante o non valido per data_scadenza"
}
```


#### N32 · Stato imposto dal client

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — POST `/api/assegnazioni-corsi`. **Parametri** — Nessuno.

Corpo da copiare.

```json
{
  "corso_id": 1,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29",
  "stato": "COMPLETATO"
}
```

**Atteso · 422** — Il modello di creazione non accetta lo stato.

```json
{
  "detail": "Valore mancante o non valido per stato"
}
```


#### N33 · Cancellazione con storico

**Prima della prova.** Usa solo C del laboratorio. Controlla che GET assegnazioni-corsi con corsoId=C restituisca almeno una riga. Se è vuoto non eseguire il DELETE. **Sessione** — Elena, referente.

**Richiesta** — DELETE `/api/corsi/{id}`. **Parametri** — id=C.

Nessun corpo JSON.

**Atteso · 409** — La chiave esterna con RESTRICT protegge lo storico.

```json
{
  "detail": "Impossibile eliminare il corso con assegnazioni collegate"
}
```

Se il gestore riceve un errore di integrità senza SQLSTATE 23503, restituisce invece `Dati in conflitto con un record esistente` con lo stesso 409. Questo secondo caso è stato osservato nel collaudo isolato.


#### N34 · Completamento ripetuto

**Prima della prova.** Usa un’assegnazione creata nella prova positiva e controllane prima proprietario e stato. **Sessione** — Mario, dipendente.

**Richiesta** — PUT `/api/assegnazioni-corsi/{id}/completa`. **Parametri** — id=A dopo completamento, oppure 4 solo se già conclusa da Mario.

Nessun corpo JSON.

**Atteso · 409** — COMPLETATO è finale.

```json
{
  "detail": "Assegnazione già completata o annullata"
}
```


#### N35 · Completamento dopo annullamento

**Prima della prova.** Usa un’assegnazione creata nella prova positiva e controllane prima proprietario e stato. **Sessione** — Mario, dipendente.

**Richiesta** — PUT `/api/assegnazioni-corsi/{id}/completa`. **Parametri** — id=B dopo annullamento, oppure 5 solo se già annullata e di Mario.

Nessun corpo JSON.

**Atteso · 409** — ANNULLATO è finale.

```json
{
  "detail": "Assegnazione già completata o annullata"
}
```


#### N36 · Completamento anticipato

**Prima della prova.** Crea come Elena una riga di prova per Mario con inizio domani e scadenza dopodomani usando 17.16. Passa a Mario. **Sessione** — Mario, dipendente.

**Richiesta** — PUT `/api/assegnazioni-corsi/{id}/completa`. **Parametri** — id della nuova riga futura.

Nessun corpo JSON.

**Atteso · 409** — La data di completamento non può precedere l’inizio.

```json
{
  "detail": "Il corso non è ancora iniziato"
}
```


#### N37 · Stato inesistente

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — GET `/api/assegnazioni-corsi`. **Parametri** — stato=IN_CORSO.

Nessun corpo JSON.

**Atteso · 422** — Il valore non appartiene ai quattro ammessi.

```json
{
  "detail": "Valore mancante o non valido per stato"
}
```


#### N38 · ID non positivo

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — GET `/api/assegnazioni-corsi`. **Parametri** — corsoId=0.

Nessun corpo JSON.

**Atteso · 422** — PositiveInt esclude zero.

```json
{
  "detail": "Valore mancante o non valido per corsoId"
}
```


#### N39 · Scadenze invertite

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — GET `/api/assegnazioni-corsi`. **Parametri** — scadenzaDa=2026-12-31 e scadenzaA=2026-12-01.

Nessun corpo JSON.

**Atteso · 422** — Il limite iniziale supera il finale.

```json
{
  "detail": "Intervallo di date non valido"
}
```


#### N40 · Mese inesistente

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — GET `/api/statistiche/academy`. **Parametri** — mese=2026-13.

Nessun corpo JSON.

**Atteso · 422** — La regex accetta solo mesi da 01 a 12.

```json
{
  "detail": "Valore mancante o non valido per mese"
}
```


#### N41 · Anno zero

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — GET `/api/statistiche/academy`. **Parametri** — mese=0000-01.

Nessun corpo JSON.

**Atteso · 422** — Il controllo del servizio esclude l’anno zero.

```json
{
  "detail": "Anno non valido"
}
```


#### N42 · Periodo statistico invertito

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — GET `/api/statistiche/academy`. **Parametri** — dataDa=2026-12-31 e dataA=2026-12-01.

Nessun corpo JSON.

**Atteso · 422** — Il servizio rifiuta l’intervallo invertito.

```json
{
  "detail": "Intervallo di date non valido"
}
```


#### N43 · Filtro booleano non valido

**Prima della prova.** Usa il database di prova inizializzato. **Sessione** — Elena, referente.

**Richiesta** — GET `/api/corsi`. **Parametri** — attivo=forse.

Nessun corpo JSON.

**Atteso · 422** — Il valore non è interpretabile come booleano.

```json
{
  "detail": "Valore mancante o non valido per attivo"
}
```

<a id="cap-21"></a>

## 21. Dimostrazione davanti alla commissione

**Durata prevista 11 minuti e 35 secondi.** Prima dell'esame prepara un'istanza dimostrativa isolata con entrambe le applicazioni sullo stesso host, account funzionanti e categoria nuova. Tieni aperti l'editor, la SPA e il diagramma ER. Prepara Swagger in una scheda e controlla che i suoi asset siano caricati. Scegli un solo corso e seguilo fino al report.

| N. e durata | Azione da mostrare | Frase da dire |
|---|---|---|
| 1 · 35 s | Apri il diagramma del capitolo 3. | «La SPA invia richieste HTTP. FastAPI verifica identità e regole, poi SQLAlchemy accede a PostgreSQL.» |
| 2 · 35 s | Mostra App, AppRoutes e un servizio. | «Una pagina compone i componenti. Il servizio conosce l'endpoint e un solo client gestisce Bearer ed errori.» |
| 3 · 35 s | Apri routes/assignment.py e services.assignment.transition. | «Il router riceve la richiesta. La transizione stabilisce se può avvenire, il repository salva.» |
| 4 · 45 s | Mostra le tre entità di dominio, il registro dei refresh e la tabella Alembic. | «Lo stesso corso ha più destinatari. Stato e date appartengono alla singola assegnazione.» |
| 5 · 30 s | Accedi come Elena con le credenziali del capitolo 18. | «Il profilo restituito determina la dashboard. Il client aggiunge l'access in memoria alle richieste protette.» |
| 6 · 55 s | Catalogo corsi → Nuovo corso. Titolo “Esposizione ITS”, categoria “Orale” seguita dall'ora corrente, 2 ore, attivo. Salva e annota C dal dettaglio. | «La durata è positiva e il titolo è obbligatorio. La categoria nuova mi permette di isolare il report.» |
| 7 · 55 s | Assegnazioni → Nuova assegnazione. Seleziona Mario e C, inizio oggi e scadenza fra 14 giorni. Annota A dal dettaglio. | «Il backend verifica ruolo del destinatario e attività del corso. Lo stato iniziale dipende dalla scadenza.» |
| 8 · 15 s | Logout di Elena. | «Il server revoca il refresh, React cancella i token e la rotta torna pubblica.» |
| 9 · 25 s | Entra come Mario. | «Ora il server ricava il proprietario dal profilo autenticato.» |
| 10 · 35 s | I miei corsi → filtra la categoria usata. Apri A. | «La risposta contiene solo gli incarichi di Mario. Il filtro restringe ulteriormente la lista.» |
| 11 · 45 s | Segna come completato e conferma. Controlla data e stato. | «Invio solo l'ID dell'assegnazione. Il server imposta la data e impedisce un secondo completamento.» |
| 12 · 15 s | Logout. | «La sessione personale termina.» |
| 13 · 25 s | Rientra come Elena. | «Solo il referente può consultare gli aggregati aziendali.» |
| 14 · 55 s | Statistiche → mese corrente, categoria nuova e Mario. Mostra una riga e il grafico. | «Una assegnazione e un completamento danno il 100%. L'aggregazione usa il mese di assegnazione ed esclude gli annullati.» |
| 15 · 30 s | Apri /docs sullo stesso host. Login referente, Authorize, GET me. | «La specifica deriva dalle route e dagli schemi. Swagger gestisce il Bearer indipendentemente da React.» |
| 16 · 45 s | Esegui GET corsi con ricerca Esposizione e GET assegnazioni-corsi/{id} con A. | «Ecco la differenza tra la risorsa corso e la registrazione personale.» |
| 17 · 50 s | In POST corsi incolla il corpo N23 con durata zero. Mostra detail e 422. | «Una richiesta che aggira il modulo incontra comunque la validazione del server.» |
| 18 · 65 s | Logout API e Authorize → Logout. Login Mario, Authorize, GET statistiche/academy. Mostra 403, poi logout. | «401 significa identità assente o non valida. Qui Mario è autenticato, ma non autorizzato. Il controllo è sul server.» |

Se manca tempo riduci la lettura del codice. Conserva il passaggio fra ruoli, un completamento, un report e almeno una risposta di errore. Se Swagger UI non carica gli asset, mostra la specifica locale e le richieste della SPA nella scheda Rete del browser, senza esporre token.

<a id="cap-22"></a>

## 22. Installazione e avvio su Windows

### Prerequisiti e controlli

Ambiente rilevato con Python 3.14.3, Node.js 26.13.1, npm 11.20.0 e PostgreSQL 19.0. Sono versioni osservate, non una dichiarazione di requisiti minimi. Per i test browser è configurato Microsoft Edge. PowerShell 5.1 può eseguire i comandi seguenti. Serve accesso a PyPI e al registro npm per la prima installazione. Docker non è necessario.

```powershell
Set-Location 'C:\Users\dolzan_m\Desktop\Simulazione_Esame'
python --version
node --version
npm.cmd --version
Get-Service -Name 'postgresql*'
Test-NetConnection localhost -Port 5432
```

### Primo avvio automatico

Su una copia nuova prepara il file senza sovrascriverne uno già esistente.

```powershell
if (!(Test-Path .\backend\.env)) {
    Copy-Item .\backend\.env.example .\backend\.env
}
notepad.exe .\backend\.env
```

Inserisci localmente POSTGRES_PASSWORD solo per la preparazione amministrativa del server locale con ruolo postgres. Per una nuova installazione lascia DATABASE_URL vuoto e i segnaposto JWT invariati. Salva e chiudi l'editor. Su una copia già configurata conserva i valori esistenti. Non proiettare il contenuto del file.

| Variabile | Dove e perché |
|---|---|
| POSTGRES_PASSWORD | Letta da setup_db per la connessione amministrativa locale a localhost, 5432, database postgres. Può essere tolta dopo l'inizializzazione se DATABASE_URL è presente. |
| DATABASE_URL | Stringa del tipo `postgresql+psycopg://academy_user:<password-codificata>@localhost:5432/academy`. È un formato con segnaposto. Usare codifica URL per i caratteri riservati della password applicativa. |
| JWT_ACCESS_SECRET, JWT_REFRESH_SECRET | Due segreti distinti casuali di almeno 32 caratteri. setup_db genera quelli mancanti o segnaposto. |
| JWT_ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES | HS256 e 15 minuti per impostazione iniziale. Il codice accetta da 1 a 525600 minuti interi. |
| REFRESH_TOKEN_EXPIRE_DAYS | Durata scorrevole da 1 a 3650 giorni, predefinita 7. |
| FRONTEND_URL | Origine consentita, normalmente http://localhost:5173. |
| APP_ENV | development per l'uso dimostrativo, test per selezionare academy_test, production per usare le variabili del processo cloud e richiedere FRONTEND_URL HTTPS. |
| VITE_API_URL | In frontend/.env.development.local per cambiare http://localhost:8000/api in sviluppo. Su Render impostare la base HTTPS con /api prima della build. |
| SEED_DEMO_DATA | true nella Blueprint iniziale, false in locale. |
| DEMO_ACADEMY_PASSWORD | Password privata dei due referenti al primo seed online (16–512 caratteri, maiuscola e numero o simbolo). |
| PORT, RENDER_EXTERNAL_URL | Porta del processo e origine pubblica del backend fornite da Render. |

In sviluppo il backend usa un percorso assoluto relativo ad app/config.py, legge UTF-8 anche con BOM e disattiva l'interpolazione dotenv. Le variabili non vuote del processo prevalgono sui valori del file nell'applicazione. Lo script amministrativo legge direttamente il file locale.

Dalla radice esegui il setup una volta su un ambiente destinato al progetto.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

Lo script controlla strumenti e servizio PostgreSQL, prepara backend/.venv, installa le dipendenze Python e usa pip check. setup_db crea academy_user e i database academy e academy_test se necessari. Il ruolo e i dati esistenti vengono conservati. check_db verifica l'accesso, Alembic aggiorna lo schema, il seed inizializza la demo e npm installa e compila il frontend.

**Alternativa pgAdmin.** Se il ruolo esiste già, lo script non può ricostruirne la password. In pgAdmin apri il server, verifica Login/Group Roles e crea academy_user con accesso e senza privilegi amministrativi solo se manca. Crea i database academy e academy_test con questo proprietario se assenti. Imposta DATABASE_URL con le credenziali del ruolo dedicato. Lascia vuota la variabile amministrativa per usare la configurazione manuale. Un database creato non contiene ancora le tabelle finché non viene applicata la migrazione.

### Avvii successivi

Fai doppio clic su `start.bat` o, dalla radice, esegui il primo comando. Il secondo serve per arrestare successivamente i processi gestiti.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
# Solo al termine della sessione
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\stop.ps1
```

start.ps1 controlla il database e le porte, riconosce le istanze già attive tramite le risposte HTTP, usa scripts.serve e il file JavaScript di Vite e apre il browser. L'opzione `-NoBrowser` evita l'apertura. Log e metadati dei processi si trovano in `.run`. stop.ps1 controlla PID, nome, percorso e istante di avvio. Non ferma il servizio PostgreSQL né un server riutilizzato avviato manualmente. Il criterio Bypass è limitato al processo.

### Procedura manuale equivalente

Nel primo terminale, partendo dalla radice, esegui la configurazione solo se necessaria. Prima di applicare migrazioni verifica sempre la destinazione.

```powershell
Set-Location .\backend
if (!(Test-Path .\.venv\Scripts\python.exe)) { python -m venv .venv }
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
& $py -m pip check
& $py -m scripts.setup_db
& $py -m scripts.check_db
& $py -m alembic upgrade head
& $py -m alembic current
& $py -m scripts.seed
& $py -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Nel secondo terminale, sempre dalla radice, installa i pacchetti alla prima esecuzione e avvia Vite.

```powershell
Set-Location .\frontend
npm.cmd install
npm.cmd run dev
```

Gli avvii manuali si fermano con Ctrl+C nei rispettivi terminali. `installa.ps1` è un'alternativa per le sole dipendenze. `verifica.ps1` include preparazione del database principale e seed, oltre alla build e ai test. Non è un controllo di sola lettura.

| Risorsa | URL |
|---|---|
| SPA e registrazione | [Login](http://localhost:5173/login) · [Registrazione](http://localhost:5173/register) |
| Backend | http://localhost:8000 con prefisso /api. La radice può rispondere 404. |
| Guida interattiva | [Swagger](http://localhost:8000/docs) |
| Contratto | [OpenAPI](http://localhost:8000/openapi.json) |
| Vista alternativa | [ReDoc](http://localhost:8000/redoc) |

Per la prova usa gli account del [capitolo 18](#cap-18). Il seed prevede 2 referenti, 6 dipendenti, 12 corsi in 6 categorie e 42 assegnazioni. L'archivio locale ispezionato conta 10 utenti, 13 corsi e 43 assegnazioni. Questa differenza è compatibile con dati aggiunti successivamente. Il seed non completa archivi parzialmente popolati.

<a id="cap-23"></a>

## 23. Diagnosi dei problemi frequenti

Esegui i comandi dalla radice del progetto. Ogni riga parte da un sintomo osservabile. Non stampare il file .env per verificare la configurazione.

| Sintomo e possibile causa | Diagnosi PowerShell | Soluzione |
|---|---|---|
| Connessione rifiutata, servizio fermo | `Get-Service -Name 'postgresql*'` e `Test-NetConnection localhost -Port 5432` | Se il servizio corretto è fermo, avvialo da Servizi o con `Start-Service -Name postgresql-x64-19` con i privilegi richiesti. |
| Database mancante | `Test-Path .\backend\.env` e controllo dell'elenco Databases in pgAdmin. Se psql è nel PATH usa `psql -h localhost -U postgres -d postgres -l`. | Crea solo il database assente con proprietario academy_user oppure esegui il setup configurato. |
| Credenziali o permessi errati | `psql -h localhost -U academy_user -d academy -c "SELECT current_user"` se disponibile. La password va inserita al prompt. | Controlla ruolo LOGIN, credenziali, codifica URL, proprietario e permessi dello schema public. |
| DATABASE_URL mancante | `Select-String -Quiet -Path .\backend\.env -Pattern '^DATABASE_URL=.+'` | Se manca, esegui la preparazione del ruolo o inserisci la URL applicativa. La sola password amministrativa non basta a Uvicorn. |
| File ignorato o valore inatteso | `Get-ChildItem .\backend -Force -Name -Filter '.env*'` e `Test-Path Env:DATABASE_URL` | Verifica che il nome non termini in .txt, che il file sia UTF-8 e che una variabile del processo non prevalga. Riavvia il servizio. |
| Migrazioni non applicate | `.\backend\.venv\Scripts\python.exe -m alembic -c backend/alembic.ini current` | Verifica la destinazione e applica upgrade head dal backend. |
| Relazione inesistente | `psql -h localhost -U academy_user -d academy -c "SELECT tablename FROM pg_tables WHERE schemaname='public'"` | Confronta con il capitolo 11. Controlla schema e APP_ENV. Se la revisione dichiara head ma mancano tabelle, indaga la divergenza prima di scrivere. |
| Tabelle vuote o demo assente | `psql -h localhost -U academy_user -d academy -c "SELECT count(*) FROM utenti"` | Esegui scripts.seed solo sull'archivio demo previsto. Se già popolato, verifica i dati esistenti senza cancellarli. |
| Modulo Python mancante | `.\backend\.venv\Scripts\python.exe -m pip check` e `.\backend\.venv\Scripts\python.exe -m pip show fastapi` | Installa backend/requirements.txt con lo stesso interprete di avvio. |
| Ambiente virtuale errato | `Test-Path .\backend\.venv\Scripts\python.exe` | Se manca esegui `python -m venv backend\.venv` e installa i pacchetti. Evita di confonderlo con la cartella nella radice. |
| Vite o tsc non riconosciuto | `npm.cmd --prefix frontend ls vite typescript` | Esegui `npm.cmd --prefix frontend install`. Con errori di accesso del caricatore Vite usa lo script npm che specifica runner. |
| Porta occupata | `Get-NetTCPConnection -State Listen -LocalPort 8000,5173` | Identifica il proprietario con Get-Process -Id e il numero riportato. Riutilizza il servizio o chiudi soltanto la tua istanza. |
| Pre-richiesta CORS respinta | `Invoke-WebRequest -UseBasicParsing -Method Options -Uri http://localhost:8000/api/utenti/login -Headers @{Origin='http://localhost:5173'; 'Access-Control-Request-Method'='POST'}` | Allinea protocollo, host e porta con FRONTEND_URL. Verifica Authorization, riavvia API e Vite. |
| 401 o 403 inatteso | GET me da Swagger dopo Authorize | Controlla scadenza e Bearer, poi verifica ruolo, proprietà e origine. Un altro client deve autenticarsi separatamente. |
| Backend irraggiungibile | `Invoke-RestMethod http://localhost:8000/openapi.json` e `Get-Content .\.run\backend.err.log -Tail 15` | Controlla venv, variabili, database e processo. La risposta di /docs da sola non prova una query sul DB. |
| Frontend irraggiungibile | `Test-NetConnection localhost -Port 5173` e `Get-Content .\.run\frontend.err.log -Tail 15` | Controlla node_modules, versione di Node e log. Avvia npm run dev nella cartella frontend. |
| Swagger vuoto con risposta 200 | `Invoke-RestMethod http://localhost:8000/openapi.json` | Se il JSON risponde, controlla la scheda Rete del browser per gli script e gli stili esterni della UI. |

Se psql non è nel PATH, usa il Query Tool di pgAdmin con il solo SQL fra virgolette, selezionando prima il database interessato. I log sotto .run sono disponibili per gli avvii gestiti dagli script.

<a id="cap-24"></a>

## 24. Test automatici e prove disponibili

### Che cosa viene verificato

| File | Livello e casi coperti |
|---|---|
| `backend/tests/test_domain.py` | Sei test unittest delle funzioni pure. Scadenza odierna, cambio anno, proroga, stati finali, arrotondamento e totale nullo. Non richiedono un server HTTP. |
| `backend/tests/conftest.py` | Imposta test prima di importare il motore. Controlla il nome academy_test, applica upgrade head, invoca due volte il seed e fornisce sessione, TestClient, accesso referente e accesso Mario. |
| `backend/tests/test_structure.py` | Verifica le 21 operazioni dei sei router, i metadati ORM rispetto a PostgreSQL e la visibilità diretta di Mario nei servizi. |
| `backend/tests/test_api.py` | Test di integrazione su credenziali, origine, logout, dati altrui, permessi, utenti, ciclo dei corsi, scadenze, transizioni, filtri, gruppi e vincoli con rollback. |
| `backend/tests/test_signup.py` | Verifica hash Argon2 e normalizzazione, duplicati, login dopo registrazione, divieto di inviare ruolo e autorizzazione alla creazione amministrativa. |
| `backend/tests/test_password_policy.py` | Casi parametrizzati per entrambe le creazioni. Verifica spazio, maiuscola accentata, limiti e accesso con un vecchio verificatore di password breve. |
| `frontend/e2e/academy.spec.ts` | Quattro prove Edge, incluso rinnovo condiviso e scadenza. Accesso e navigazione su schermo stretto, ciclo di corso e incarichi fra ruoli con statistiche, cancellazione senza storico. |
| `frontend/e2e/registration.spec.ts` | Quattro prove Edge, incluso rinnovo condiviso e scadenza. Indicatori delle password e conferma, registrazione pubblica con duplicato e accesso reale, creazione amministrativa e ricerca. |

Un **test unitario** fornisce una data alla funzione e osserva lo stato risultante. Un **test di integrazione** invia una richiesta all'app FastAPI attraverso TestClient e verifica anche i dati PostgreSQL. Un **test da un capo all'altro** usa il browser, apre una pagina e controlla il risultato visibile di azioni reali su più livelli.

### Esecuzione su un ambiente predisposto

Dalla radice del progetto, con i due database separati già creati, usa questi comandi. I test unitari possono essere eseguiti da soli. La suite Pytest include anche le sei prove di dominio.

```powershell
Push-Location .\backend
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_domain.py -v
.\.venv\Scripts\python.exe -m pytest -q
Pop-Location

Push-Location .\frontend
npm.cmd run build
npm.cmd test
Pop-Location
```

Il client Python sostituisce connection con una sessione associata a una transazione esterna e savepoint. Il rollback finale isola le modifiche della singola prova. La preparazione iniziale dello schema e del seed è invece persistente. Le sequenze degli ID possono avanzare.

Playwright usa un solo esecutore, Microsoft Edge, frontend su 5174 e backend su 8001. Il processo API riceve APP_ENV=test e FRONTEND_URL per quella porta. Vite riceve VITE_API_URL corrispondente. Eseguire prima la preparazione del database di test. Le prove browser possono aggiungere utenti e storico ad academy_test. Non riutilizzare dati personali o di produzione.

### Esiti e limiti delle verifiche

| Evidenza | Esito e perimetro |
|---|---|
| Collaudo Bearer | 21 operazioni, cinque tabelle, revisione 002. Confrontati file e specifica locale. Conteggi delle tre tabelle applicative invariati. |
| Automazione | 72 test Pytest e 7 Playwright superati. Build TypeScript e Vite riuscita. Avvisi su HTTPX e dimensione del pacchetto. Simulazione locale di 157 richieste su 159, escluse le due scadenze manuali. Nessun collaudo nel programma Postman. |
| Precedente confronto grafico del refactoring | Sette schermate private identiche al momento del confronto. È un riscontro storico precedente ai successivi cambi della registrazione. |
| Swagger | In precedenza sono state inviate 12 richieste HTTP dirette ai due percorsi di creazione, tre successi e tre errori password per ciascuno. I controlli interattivi di Swagger UI non si erano caricati. Non è documentata una prova manuale completa con Try it out. |
| Copertura non dimostrata | Non risultano prove dedicate di carico, ripristino di backup, distribuzione online o intera sessione dopo riavvio di tutti i processi. Non è disponibile un risultato di copertura percentuale del codice. |

I capitoli 19 e 20 sono procedure ripetibili con **risultati attesi**. I loro numeri non vanno sommati ai risultati delle suite automatiche.

<a id="cap-25"></a>

## 25. Architettura cloud e pubblicazione su Render

La [guida operativa](DEPLOY.md) contiene i comandi Git, le schermate da configurare e la procedura di verifica. [render.yaml](render.yaml) descrive i tre componenti. **Nessun servizio è stato pubblicato.** I nomi sono proposti, gli URL effettivi saranno assegnati dal provider.

```mermaid
flowchart TD
    G["GitHub · branch main"] -->|frontend| S["Render Static Site · dist"]
    G -->|backend| W["Render Web Service · Uvicorn"]
    B["Browser"] -->|HTTPS e rotte React| S
    S -->|HTML, JavaScript e CSS| B
    B -->|"HTTPS /api e Bearer"| W
    P["Postman e Swagger UI"] -->|HTTPS| W
    H["Monitor Render"] -->|"GET /health"| W
    subgraph Frankfurt
        W -->|"Internal Database URL"| D[("Render PostgreSQL")]
        W --> M["Alembic e seed facoltativo"]
        M --> D
    end
```

### Dalla build alla prima richiesta

1. **Sorgenti e build.** GitHub ospita il codice dei due servizi. Da frontend il sito statico esegue npm ci con il lockfile e npm run build con TypeScript e Vite. La CDN pubblica dist. La Rewrite da /* a /index.html conserva l'indirizzo quando si ricarica una pagina della SPA.
2. **Indirizzamento.** In sviluppo Vite usa il backend locale. Sul sito statico VITE_API_URL deve essere l'URL HTTPS assegnato al Web Service con suffisso /api. La build controlla il formato. Il browser chiama direttamente FastAPI. Se cambia l'URL occorre ricompilare. Un hosting alternativo sullo stesso dominio può usare il percorso relativo /api dietro un proxy.
3. **Servizio Python.** Con root backend si esegue `pip install -r requirements.txt`. Il comando `python -m scripts.start_render` verifica la configurazione, applica Alembic e avvia Uvicorn su 0.0.0.0 e PORT senza reload. L'entry point rimane app.main:app. Questa procedura funziona senza shell remota o comando pre-deploy.
4. **Persistenza.** Database e servizio Python sono a Francoforte. Il riferimento fromDatabase fornisce la stringa interna. config.database_url seleziona Psycopg preservando i parametri. Le revisioni 001 e 002 creano le tabelle mancanti su un archivio iniziale vuoto. L'esecuzione successiva di upgrade head non ripete le revisioni registrate. Non si carica il database del PC.
5. **Account.** La Blueprint imposta SEED_DEMO_DATA=true. Prima del deploy inserire DEMO_ACADEMY_PASSWORD su Render al posto della password locale. Verificare gli account e disattivare il flag anche nella Blueprint. Il seed non cambia le password esistenti. Il blocco transazionale evita inizializzazioni simultanee. Basta un utente o corso esistente per saltare il caricamento. Disattivare il flag lascia gli account attivi. Per dati reali serve un processo amministrativo riservato e nessuna credenziale dimostrativa.
6. **Autenticazione.** Il proxy termina HTTPS. FRONTEND_URL contiene la sola origine dello Static Site. CORS consente Authorization e Content-Type. Per le scritture da Swagger sul dominio Render, il controllo dell'origine usa RENDER_EXTERNAL_URL. L'access resta in memoria e il refresh in sessionStorage. Le chiavi sono distinte e persistenti nel Web Service. Un XSS potrebbe leggere il refresh. Valutare protezioni per script, limiti alle richieste e revoca delle sessioni prima di trattare dati reali.
7. **Osservabilità.** Il controllo pubblico GET /health restituisce 200 e un solo campo status. Indica che il processo risponde. Una prova di login e GET me verifica anche l'accesso a PostgreSQL. Controllare separatamente 403 per Mario sulle statistiche, rotazione, F5 e logout. Leggere i log evitando token o segreti.
8. **Limiti operativi.** Il [piano gratuito](https://render.com/docs/free) è adatto alla demo. Il database scade 30 giorni dopo la creazione, il Web Service va in sospensione dopo 15 minuti di inattività. Pianificare una copia dei dati prima della scadenza, verificare il ripristino e controllare i limiti del workspace. Il costo e gli URL possono essere confermati solo nella Dashboard prima della creazione.

### Verifiche svolte senza pubblicazione

La Blueprint è stata analizzata con un parser YAML e validata localmente con lo [schema JSON ufficiale](https://render.com/schema/render.yaml.json). L'avvio di produzione è stato simulato con variabili effimere su academy_test. Le prove hanno coperto /health, Swagger e OpenAPI, origini ammesse e vietate, login, profilo, autorizzazioni, rotazione e logout. Uno schema PostgreSQL vuoto isolato nella transazione di test ha ricevuto due volte migrazioni e seed senza duplicazioni. Le rotte React sono state verificate localmente con il server di anteprima Vite. Non sono state provate la rete privata di Render, la CDN pubblica, l'assegnazione DNS o l'installazione in un ambiente Linux remoto.

<a id="cap-26"></a>

## 26. Domande e risposte per il colloquio

Prova a coprire la risposta e a spiegare ogni concetto con il file o l'azione a cui si riferisce.

### Frontend e architettura

**1. Che cosa rende full stack questo progetto?**  
La stessa funzione attraversa una pagina React, una regola FastAPI e una transazione PostgreSQL.

**2. Chi è il client e chi è il server?**  
Il browser è il client HTTP. Uvicorn ospita il server FastAPI, che a sua volta è client del database.

**3. Che cosa significa CSR?**  
Il browser esegue JavaScript e costruisce l'interfaccia. Le pagine Academy vengono renderizzate da React.

**4. Perché è una SPA?**  
I collegamenti interni cambiano rotta e componenti senza ricaricare un documento HTML per ogni pagina.

**5. A cosa serve Vite?**  
Serve il progetto durante lo sviluppo e produce i file distribuibili in dist.

**6. Che problema risolve TypeScript?**  
Individua errori nei tipi durante lo sviluppo, per esempio una proprietà non presente in CourseInput.

**7. TypeScript garantisce i dati ricevuti dal server?**  
No. I tipi sono statici. La validazione a runtime dei dati API è gestita sul server da Pydantic.

**8. Che cos'è un componente?**  
Una funzione che descrive parte dell'interfaccia, come Badge o CourseTable.

**9. Qual è la differenza tra componente e pagina?**  
Una pagina è associata a una rotta e compone elementi più piccoli. Lo stesso CourseDetail viene usato in due contesti.

**10. Cosa sono le props?**  
Valori passati dal genitore. AssignmentTable riceve la lista filtrata e il flag per le scadenze.

**11. Come comunica un figlio con il genitore?**  
Invoca una callback ricevuta. PasswordInput passa il nuovo valore al gestore dell'hook.

**12. Quando uso useState?**  
Quando una modifica deve aggiornare l'interfaccia, per esempio all'apertura del modulo Nuovo utente.

**13. Perché serve useEffect?**  
Sincronizza React con dati esterni. AuthProvider interroga me al primo caricamento.

**14. Perché esiste il flag live?**  
Evita che una risposta arrivata in ritardo aggiorni una vista già cambiata.

**15. A cosa serve il Context?**  
Permette a componenti distanti di leggere profilo e liste senza passare ogni proprietà attraverso tutti i livelli.

**16. Che cos'è un hook personalizzato?**  
Una funzione che combina hook e regole riutilizzabili. useNewPassword coordina i due campi di creazione.

**17. Qual è la differenza tra Link e Navigate?**  
Link è un collegamento attivato dall'utente. Navigate reindirizza durante il rendering, per esempio quando manca una sessione.

**18. Cosa accade aggiornando la pagina?**  
F5 perde l'access in memoria. Se esiste il refresh nella scheda, il client rinnova e chiama GET me.

**19. Come proteggete le pagine?**  
ProtectedRoute richiede l'accesso e RoleRoute controlla l'area. Le API ripetono i controlli in modo indipendente.

### HTTP e backend

**20. Che cos'è una risorsa REST?**  
Un'entità identificabile da un URL. Il corso 1 e l'assegnazione 1 hanno percorsi diversi.

**21. Perché usate quattro metodi HTTP?**  
GET legge, POST crea o avvia operazioni di sessione, PUT aggiorna e DELETE rimuove un corso senza storico.

**22. Perché non c'è DELETE delle assegnazioni?**  
Il referente le annulla per mantenere lo storico e i collegamenti.

**23. Che cosa contiene il JSON di creazione incarico?**  
Due ID e due date. Il server determina stato e completamento.

**24. Che differenza c'è tra path e query?**  
L'id nel percorso identifica una risorsa. I parametri nella query selezionano una parte di una lista.

**25. Perché async e await?**  
Permettono di attendere la risposta di Fetch senza bloccare l'interazione con il resto della pagina.

**26. Cosa fa FastAPI?**  
Abbina metodo e percorso a una funzione, risolve dipendenze, valida i dati e genera OpenAPI.

**27. Cosa fa Depends?**  
Dichiara un requisito riusabile come la sessione del database o l'utente con ruolo corretto.

**28. Che cosa valida Pydantic?**  
Tipi, campi, limiti e regole tra valori, ad esempio l'ordine delle date.

**29. Perché distinguere User e Person?**  
User contiene la riga completa con hash. Person espone soltanto i campi del profilo.

### Persistenza e dati

**30. Che cos'è un ORM?**  
Una mappatura fra oggetti e relazioni. SQLAlchemy traduce le operazioni sulle classi in SQL.

**31. Che ruolo ha Psycopg?**  
È il driver che comunica con PostgreSQL e trasmette i parametri delle query.

**32. Perché un database relazionale?**  
Il problema contiene legami precisi e richiede vincoli, transazioni e report con join.

**33. Che differenza c'è tra PK e UNIQUE?**  
La PK identifica ogni riga. L'email è un'ulteriore chiave univoca obbligatoria.

**34. Cosa garantisce la foreign key?**  
Impedisce riferimenti a corsi o utenti inesistenti. La validità del ruolo richiede anche il servizio.

**35. Quali sono le cardinalità?**  
Utenti e corsi hanno ciascuno da zero a molte assegnazioni. Ogni assegnazione ha un utente e un corso.

**36. Perché serve una tabella intermedia?**  
La relazione molti-a-molti ha date, stato e un'identità propri.

**37. Si può riassegnare lo stesso corso?**  
Sì. La coppia dipendente e corso non ha un vincolo univoco.

**38. Come si preserva l'integrità referenziale?**  
Le FK con RESTRICT impediscono la rimozione dei riferimenti usati, anche dopo un annullamento.

**39. Cosa significa CRUD?**  
Creazione, lettura, aggiornamento ed eliminazione. Il catalogo permette tutte e quattro con vincoli.

**40. Che differenza c'è tra commit e rollback?**  
Il commit rende persistenti le modifiche. Il rollback annulla il lavoro ancora nella transazione.

**41. Perché bloccare una riga in modifica?**  
Per evitare che completamento e annullamento concorrenti decidano entrambi su uno stato ormai superato.

**42. A cosa serve Alembic?**  
Versiona lo schema. La revisione 001 crea tabelle, tipi e indici.

**43. Migrazione e seed sono equivalenti?**  
No. La prima costruisce lo schema. Il secondo inserisce contenuti dimostrativi solo in un archivio iniziale.

### Sicurezza e dominio

**44. Autenticazione e autorizzazione coincidono?**  
La prima identifica il chiamante. La seconda stabilisce quali azioni può eseguire su quale oggetto.

**45. Quali informazioni contiene il JWT?**  
sub identifica l'utente, type distingue lo scopo, iat ed exp fissano i tempi e jti identifica il JWT. Il ruolo viene riletto dal database.

**46. Perché usare Argon2?**  
Permette di verificare la password tramite un hash con sale e costo computazionale, senza conservarla in chiaro.

**47. Come viene impedita la creazione pubblica di un referente?**  
Signup vieta campi extra e il router assegna EMP. Il percorso che accetta il ruolo richiede Manager.

**48. Dove risiedono i token?**  
Access nella memoria del modulo e refresh in sessionStorage della scheda.

**49. Qual è il rischio XSS?**  
Uno script ostile nell'origine potrebbe leggere il refresh e agire per conto dell'utente.

**50. Cosa fa CORS?**  
Indica al browser quale origine può leggere le risposte delle API. Non sostituisce il controllo del ruolo.

**51. Perché validare due volte?**  
React offre riscontro immediato. FastAPI deve fermare anche richieste inviate senza interfaccia.

**52. Come vengono riconosciuti gli scaduti?**  
Si confronta la scadenza con oggi per le sole righe aperte. Oggi è incluso nei termini.

**53. Si può completare in ritardo?**  
Sì. Il dipendente può completare una propria assegnazione scaduta, salvo stati finali.

**54. In quale mese conta un completamento tardivo?**  
Nel mese della data di assegnazione. Si misura l'esito di quel gruppo di incarichi.

**55. Perché non fare la media delle percentuali?**  
Gruppi diversi hanno dimensioni diverse. La percentuale complessiva usa i conteggi totali.

### Errori, prove e produzione

**56. Qual è la differenza fra 401 e 403?**  
401 indica credenziali o sessione non valide. 403 indica permesso negato o origine rifiutata.

**57. Quando usate 409 e quando 422?**  
409 per conflitto con dati o stato esistenti, come email duplicata. 422 per dati non ammessi, come durata zero.

**58. Che differenza c'è tra OpenAPI e Swagger UI?**  
OpenAPI descrive il contratto. Swagger UI legge tale contratto e permette di inviare richieste.

**59. Cosa distingue un test unitario da uno di integrazione?**  
Il primo prova per esempio il calcolo percentuale senza DB. Il secondo attraversa schema, router e PostgreSQL.

**60. Perché usare Playwright?**  
Controlla ciò che vede e può fare l'utente, inclusi i cambi di ruolo e la navigazione mobile.

**61. Dove vanno le variabili d'ambiente?**  
I segreti restano sul server. VITE_API_URL è pubblica perché entra nel codice distribuito.

**62. Cosa cambia durante il deploy?**  
Occorrono build statica, servizio ASGI, database persistente, migrazioni, HTTPS e configurazione coerente delle origini.

**63. Quale limite miglioreresti per primo?**  
Con molti incarichi introdurrei paginazione e filtri lato server, perché il layout carica liste complete.

**64. Cosa significa Bearer?**  
Il possesso di un access valido basta a presentarsi come il suo titolare.

**65. Perché due chiavi HS256?**  
Ogni verifica usa la chiave del tipo previsto, oltre a controllare type. Una firma valida per il rinnovo non autorizza GET me.

**66. Il payload è cifrato?**  
No. La firma protegge l'integrità, HTTPS protegge il canale.

**67. Cosa succede dopo 15 minuti?**  
Il client rinnova alla prima richiesta che necessita di un access valido.

**68. Cosa rende atomica la rotazione?**  
Il blocco FOR UPDATE serializza i concorrenti. Revoca e successore entrano nello stesso commit.

**69. Come si riconosce il riuso?**  
Il jti identifica una riga con revoked_at già popolato. Il backend risponde 401.

**70. Perché logout funziona dopo la scadenza dell'access?**  
Si autentica con il refresh nel corpo. Il server revoca il diritto a ulteriori rinnovi.

**71. Che cosa significa single-flight?**  
Le liste parallele attendono la stessa promessa pending. Si evita di consumare più volte lo stesso refresh.

**72. Perché non ripetere una richiesta dopo un timeout?**  
La scrittura potrebbe essere riuscita. Il client ritenta solo una volta sul 401 di autenticazione.

**73. Come collaborano RBAC e proprietà?**  
Employee verifica il ruolo tramite dependency injection. Owned confronta dipendente_id con l'ID autenticato.

**74. Quale compito rimane a React Context?**  
Condivide profilo, stato di scadenza e uscita. I segreti di sessione sono gestiti dai servizi.

**75. Cosa cambia per CSRF?**  
Il browser non costruisce da solo il Bearer. Il middleware continua a controllare l'origine delle scritture.

**76. Cosa cambia tra Swagger e Postman?**  
In Swagger aggiorno Authorize a mano. In Postman gli script aggiornano le due variabili per la raccolta.

**77. Come persiste la revoca dopo un riavvio?**  
SQLAlchemy scrive revoked_at in PostgreSQL nella tabella introdotta da Alembic 002.

### Ripasso di architettura

**78. Cosa significa scaffolding?**  
È la struttura di partenza del progetto. In Academy l'entry point collega moduli di configurazione, router e gestione degli errori.

**79. Dove si vede la separazione delle responsabilità?**  
La lettura dei filtri avviene nella rotta, la decisione su quali righe mostrare nel servizio e la query nel repository.

**80. Che cosa significa responsabilità singola?**  
Un modulo dovrebbe cambiare per un motivo ben identificabile. Una modifica alla firma JWT interessa auth/tokens.py, una modifica alla query statistica interessa repositories/statistics.py.

**81. Dove si trova il controller?**  
È la funzione decorata nel router. Per esempio completa riceve l'incarico autorizzato e chiama il servizio.

**82. Perché usare un servizio?**  
La regola che impedisce di completare un corso futuro riguarda l'applicazione. Può essere esercitata senza avviare un server HTTP.

**83. Come si riconosce un repository?**  
Contiene il codice che recupera e persiste entità. Per esempio catalog compone filtri SQLAlchemy e ordina i corsi.

**84. Model e DTO coincidono?**  
User contiene password_hash. Person espone soltanto i campi del profilo che il client può leggere.

**85. Middleware e dipendenza hanno lo stesso scopo?**  
Il middleware verifica l'origine delle scritture. Una dipendenza come Manager si attiva quando è richiesta dalla rotta.

**86. Dove è implementata la dependency injection?**  
FastAPI risolve Depends. La stessa sessione DB viene condivisa dalle dipendenze della richiesta e dal controller. I test possono sostituirla.

**87. Come si traducono le strategie Passport nella soluzione Python?**  
La verifica locale avviene in authenticate. HTTPBearer estrae il JWT e current ricostruisce l'identità. È un'equivalenza di responsabilità, senza dipendenza da Passport.

**88. Perché non aggiungere una migrazione dopo lo spostamento dei modelli?**  
Alembic confronta lo schema con Base.metadata. I nomi dei file Python non cambiano colonne, vincoli e tabelle.

**89. Come dimostri che il refactoring conserva il contratto?**  
Confronto la specifica generata con quella precedente. Poi provo codici, permessi, dati e transizioni sul database isolato.

**90. Perché il repository dei refresh non conferma subito la scrittura?**  
La revoca e la creazione del successore devono riuscire insieme. Il servizio conferma la transazione solo dopo la firma della coppia.

<a id="cap-27"></a>

## 27. Conformità alla traccia e sviluppi successivi

Il riferimento è [PROMPT.md](PROMPT.md), la traccia di simulazione disponibile nella radice. Non è stato individuato un secondo testo ufficiale indipendente. La valutazione confronta il codice attuale con le sezioni della traccia. **Implementato** indica presenza nel codice, **Parzialmente implementato** una copertura incompleta, **Non implementato** un elemento assente e **Non verificato** un risultato che richiede una prova ulteriore.

| Requisito della traccia | Implementazione | File coinvolti | Stato |
|---|---|---|---|
| sez. 1–3 · applicazione locale a tre livelli | SPA React, API FastAPI e PostgreSQL con driver Psycopg. | frontend/package.json, backend/requirements.txt, app/database.py | Implementato |
| sez. 4–5 · progettazione e separazione | Documenti di lavoro, cartelle frontend e backend, livelli Python in moduli. | AGENTS.md, REQUIREMENTS.md, ROADMAP.md, CHECKLIST.md, README.md | Implementato |
| sez. 6–7 · due ruoli | Funzioni personali e gestionali, menu e controlli server. | RoleRoute.tsx, Sidebar.tsx, dependencies.py | Implementato |
| sez. 8 · tabelle e integrità | PK, FK, enum, UNIQUE, CHECK e indici con migrazione iniziale. | models/, alembic/versions/001.py | Implementato |
| sez. 9 · configurazione locale | Ruolo dedicato, database principale e separato, chiave JWT e file ignorato da Git. | setup_db.py, config.py, .gitignore | Implementato |
| sez. 10 · login e logout | Bearer, JWT con rotazione, Argon2 e recupero profilo. | dependencies.py, routes/, AuthContext.tsx | Implementato |
| sez. 10 · eventuale registrazione solo amministrativa | register resta protetto. La richiesta successiva ha introdotto signup pubblico limitato ai dipendenti. Il divieto generale di creazione autonoma non vale più. | schemas/, routes/, RegisterForm.tsx | Parzialmente implementato |
| sez. 10 · nessun referente creato da anonimo | Profilo pubblico senza ruolo, ruolo imposto dal router e rifiuto di campi extra. | Signup, create_user, test_signup.py | Implementato |
| sez. 11 · tutte le API applicative protette salvo login | La lettura aziendale resta privata. signup è pubblico. Refresh e logout richiedono il refresh nel corpo. | routes/, dependencies.py | Parzialmente implementato |
| sez. 11–12 · proprietà, CORS e scritture | Verifiche di ruolo, proprietario, origine e Bearer. | main.py, dependencies.py, repositories/ | Implementato |
| sez. 13 · quattro stati e scadenza automatica | Stato effettivo alla lettura, proroga, completamento tardivo e annullamento logico. | services/, domain.py, test_domain.py | Implementato |
| sez. 14 · validazione | Pydantic e controlli di servizio. In più criteri password e conferma sui due moduli. | schemas/, auth/password.py, passwordValidation.ts | Implementato |
| sez. 15–16 · REST ed errori | Percorsi previsti con prefisso /api e messaggi detail. Aggiunti signup e refresh. | routes/, main.py | Implementato |
| sez. 17–18 · interfaccia e login | Layout condiviso, navigazione mobile, errori e ritorno al profilo. | AuthLayout.tsx, LoginPage.tsx, style.css | Implementato |
| sez. 19–21 · dipendente | Dashboard, corsi personali, dettaglio, scadenze e completamento. | pages/employee, AssignmentDetailPage.tsx, AssignmentList.tsx | Implementato |
| sez. 22 · dashboard referente | Card, stato degli incarichi, ultime assegnazioni. | AcademyDashboardPage.tsx, DashboardSummary.tsx | Implementato |
| sez. 23 · corsi | CRUD, disattivazione, riattivazione con modifica, blocco con storico. | CoursesPage.tsx, CourseForm.tsx, CourseDetail.tsx | Implementato |
| sez. 24 · dipendenti | Ricerca e conteggi. Creazione possibile, CRUD completo non richiesto. | EmployeesPage.tsx, NewUserForm.tsx | Implementato |
| sez. 25 · assegnazioni | Filtri, creazione, modifica e annullamento con conferma. | AssignmentsPage.tsx, AssignmentForm.tsx, services/ | Implementato |
| sez. 26 · statistiche obbligatorie | JOIN, GROUP BY, date_trunc, COUNT con FILTER, tabella e filtri. | repositories/, StatisticsPage.tsx, StatisticsTable.tsx | Implementato |
| sez. 26 · grafico facoltativo a ciambella | Sono presenti barre e indicatori di avanzamento. La ciambella non è presente. | StatisticsChart.tsx, AcademyDashboardPage.tsx | Non implementato |
| sez. 27 · protezione rotte | Controllo sessione, area, 403 e 404. | AppRoutes.tsx, ProtectedRoute.tsx, RoleRoute.tsx, Missing.tsx | Implementato |
| sez. 28 · dataset dimostrativo | Minimi superati per assegnazioni e categorie. Seed ripetibile con controllo di archivio non vuoto. | scripts/seed.py | Implementato |
| sez. 29 · Swagger e OpenAPI | Specifica generata e file esportato identici, con esempi e codici. Le schede spiegano le varianti dei messaggi. | main.py, openapi.json, SWAGGER_TEST.md | Parzialmente implementato |
| sez. 29 · prova interattiva completa nella UI Swagger | Chiamate HTTP e schema controllati. Caricamento completo dei pulsanti non attestato. | /docs | Non verificato |
| sez. 30 · test automatici backend | Suite di dominio, autenticazione, CRUD, statistiche e vincoli. Mancano prove automatiche complete del riavvio e di tutti i casi del ciclo migrazioni. | backend/tests | Parzialmente implementato |
| sez. 31 · test frontend e build | Scenari Edge, navigazione mobile, ruoli e build riusciti in precedenza. Non ogni combinazione grafica ha una prova dedicata. | frontend/e2e, playwright.config.ts | Parzialmente implementato |
| sez. 32–33 · avvio e istruzioni | Setup e avvio PowerShell, arresto mirato e documentazione. | setup.ps1, start.ps1, stop.ps1, start.bat, README.md | Implementato |
| sez. 34 · leggibilità e manutenzione | Pagine e servizi estratti, tipi e componenti condivisi. La valutazione qualitativa finale spetta alla commissione. | frontend/src, backend/app | Implementato |
| sez. 35 · pubblicazione facoltativa | Blueprint e configurazione preparate. Nessun deploy effettivo. | render.yaml, DEPLOY.md e capitolo 25 | Parzialmente implementato |
| sez. 36–39 · pianificazione e consegna | Roadmap, checklist, materiali, guida e rapporto. Alcuni esiti storici precedono l'ultima versione. | ROADMAP.md, CHECKLIST.md, REPORT.md, docs/TESTING.md | Implementato |
| sez. 37 · valutazione della commissione | Il codice e i test forniscono evidenze tecniche. Il voto non si desume dai file. | PROMPT.md | Non verificato |

### Differenze da spiegare esplicitamente

Il sistema di accesso ora usa due JWT, Bearer e rotazione persistente. Le vecchie sessioni richiedono un nuovo login.

La traccia iniziale riservava la registrazione al referente. In seguito è stata richiesta esplicitamente l'autoregistrazione dei dipendenti. Per questo esistono due percorsi distinti. La funzione amministrativa mantiene i permessi originari. Le regole di complessità delle nuove password e la conferma in entrambi i moduli sono estensioni successive, senza modifica retroattiva degli account.

La struttura di cartelle è stata adattata alla dimensione del progetto. La SPA usa più file per pagina e componenti, il backend mantiene router e dipendenze in moduli. Le statistiche ufficiali provengono dal database. I riepiloghi di dashboard sono ricavati dalle liste autorizzate. Queste scelte sono visibili nel codice e possono essere motivate con l'esempio di completamento del capitolo 3.
