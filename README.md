# Academy aziendale

[Guida pratica ai test API con Swagger e dimostrazione per l'esame](SWAGGER_TEST.md)

Gestione di percorsi formativi interni per la simulazione ITS. L’obiettivo è consentire a un dipendente di seguire scadenze e completamenti e a un referente di gestire la formazione aziendale.

## Primo avvio con Windows PowerShell 5.1

Servono Python 3.14, Node.js recente (consigliato 22.12 o successivo), npm, PostgreSQL 19 locale avviato sulla porta 5432 e Microsoft Edge per i test. Non serve Docker. Eseguire i comandi nella cartella che contiene start.bat.

Se backend/.env manca, copiare il modello. Nel file locale compilare POSTGRES_PASSWORD con la password di postgres. Se il file contiene già DATABASE_URL, conservarlo insieme alle chiavi valide.

```powershell
if (!(Test-Path backend/.env)) { Copy-Item backend/.env.example backend/.env }
notepad.exe backend/.env
```

Per una nuova installazione lasciare DATABASE_URL vuoto e i segnaposto delle due chiavi JWT invariati. Lo script genera i valori mancanti, prepara il ruolo academy_user e i database academy e academy_test, verifica la connessione, applica Alembic e carica il seed se il database e vuoto. Installa le dipendenze in backend/.venv e frontend/node_modules e compila React.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

## Avvii successivi

Fare doppio clic su **start.bat** oppure usare il comando seguente. Il criterio di esecuzione vale solo per questo processo.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
```

Lo script controlla PostgreSQL, connessione, porte e risposte HTTP, poi apre [Academy](http://localhost:5173). Per evitare di aprire il browser aggiungere -NoBrowser. Il [backend](http://localhost:8000/openapi.json) espone [Swagger](http://localhost:8000/docs) e [ReDoc](http://localhost:8000/redoc). La radice del backend non ha una pagina web. Usare localhost per entrambi i servizi per rispettare l’origine CORS configurata.

## Arresto

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\stop.ps1
```

Lo script verifica PID, percorso e ora di avvio dei processi registrati in .run. I servizi Academy gia presenti vengono riutilizzati e non arrestati. Per un server avviato manualmente usare Ctrl+C nel suo terminale. PostgreSQL resta attivo.

## Configurazione e risoluzione dei problemi

- **DATABASE_URL mancante**. Eseguire setup.ps1 prima di Uvicorn. Il percorso assoluto di backend/.env viene risolto a partire dal modulo Python. Le variabili di processo esplicite prevalgono sul file. APP_ENV=test seleziona academy_test.
- **Password con caratteri speciali**. Usare apici singoli per POSTGRES_PASSWORD secondo la sintassi dotenv. Psycopg riceve questo valore separatamente. La password applicativa viene generata separatamente e codificata da SQLAlchemy. Non inserire segreti in .env.example o nelle variabili VITE. Dopo il setup si puo svuotare POSTGRES_PASSWORD mantenendo DATABASE_URL. Lo script preserva la password amministrativa inserita.
- **Ruolo gia esistente**. In pgAdmin verificare che academy_user sia proprietario di academy e academy_test. Se necessario creare i database mancanti con questo proprietario. Impostare DATABASE_URL nel formato postgresql+psycopg://academy_user:PASSWORD_CODIFICATA@localhost:5432/academy con la password applicativa codificata per URL. Lasciare POSTGRES_PASSWORD vuota in caso di configurazione manuale. Non modificare la password di un ruolo usato da altri progetti.
- **Sessione o CORS**. JWT_ACCESS_SECRET e JWT_REFRESH_SECRET devono essere distinti e avere almeno 32 caratteri casuali ciascuno. Valori predefiniti HS256, access 15 minuti e refresh 7 giorni, FRONTEND_URL=http://localhost:5173 e VITE_API_URL=http://localhost:8000/api. Non alternare localhost e 127.0.0.1 nel browser.
- **Porta occupata**. Controllare 8000 e 5173 con netstat -ano. Verificare i file .run/*.log. Non terminare processi sconosciuti.
- **Vite, tsc o Playwright assenti**. Da PowerShell con accesso al registro npm eseguire `npm.cmd --prefix frontend install` e poi `npm.cmd --prefix frontend run build`. Non occorrono installazioni globali.
- **Verifiche complete**. Eseguire `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\verifica.ps1`. I test usano academy_test. Playwright richiede libere le porte 5174 e 8001.

## Demo locale
|Ruolo|Email|Password demo|
|---|---|---|
|Referente|academy@example.com|Academy123!|
|Referente|paolo.serra@example.com|Academy123!|
|Dipendente|mario.rossi@example.com|Dipendente123!|
|Dipendente|lucia.bianchi@example.com|Dipendente123!|
|Dipendente|anna.conti@example.com|Dipendente123!|
|Dipendente|marco.riva@example.com|Dipendente123!|
|Dipendente|sara.costa@example.com|Dipendente123!|
|Dipendente|luca.greco@example.com|Dipendente123!|

Il seed usa date relative, 12 corsi e 42 assegnazioni. Se trova già utenti o corsi lascia intatto tutto l’archivio. Usare questi account solo in locale. Per dimostrare l’applicazione, assegnare un corso a Mario dal menu Assegnazioni, accedere come Mario e completarlo da I miei corsi. Rientrare come referente e filtrare Statistiche per Mario e mese di assegnazione.

## Architettura e ruoli
- `frontend/src/main.tsx` avvia React. `App.tsx` collega React Router e il provider della sessione. In `routes/` sono definiti i percorsi, la protezione delle pagine private e i controlli per ruolo.
- `pages/auth`, `pages/academy` e `pages/employee` contengono le schermate. I dettagli condivisi sono in `pages/`. I layout in `layouts/` compongono i componenti di `components/`, raggruppati per funzione. Il foglio globale resta `style.css`.
- `services/api.ts` usa Fetch con Bearer e rinnovo condiviso tramite tokenService.ts. I servizi per autenticazione, corsi, dipendenti, assegnazioni e statistiche gestiscono le richieste. `context/` condivide sessione e dati, `hooks/` contiene la logica delle statistiche, `types/` i tipi TypeScript e `utils/` le funzioni di formattazione.
- Da `/login` il collegamento **Registrati qui** apre `/register`. Il modulo pubblico usa `POST /api/utenti/signup` e crea solo dipendenti. Dopo la conferma si accede con le nuove credenziali su `/login`. Il modulo amministrativo in **Dipendenti → Nuovo utente** conserva la scelta del ruolo.
- In backend/app, main.py registra sei APIRouter. Le funzioni di routes/ ricevono i DTO di schemas/ e delegano a services/. Le query di repositories/ usano i modelli SQLAlchemy di models/. auth/ gestisce JWT e password, dependencies.py verifica identità, ruoli e proprietà. Psycopg 3 collega PostgreSQL. Le migrazioni sono in backend/alembic e gli strumenti in backend/scripts.
- Il dipendente accede solo ai propri corsi, alle scadenze e al completamento. Il referente gestisce utenti, corsi, assegnazioni e statistiche. Le autorizzazioni vengono controllate anche sul server.
- backend/tests contiene i test Python. frontend/e2e contiene gli scenari browser. Vedere [verifiche](docs/TESTING.md), [API](docs/API.md), [database](docs/DATABASE.md) e [checklist](CHECKLIST.md).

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
    string email UK
    string ruolo
    string password_hash
    string nome
    string cognome
  }
  corsi_academy {
    int id PK
    string titolo
    string categoria
    string descrizione
    decimal durata_ore
    boolean obbligatorio
    boolean attivo
  }
  assegnazioni_corsi {
    int id PK
    int corso_id FK
    int dipendente_id FK
    date data_assegnazione
    date data_scadenza
    date data_completamento
    string stato
  }
```

## Decisioni e limiti
Le liste vengono caricate per intero per il ruolo corrente e filtrate nella SPA. Le statistiche usano aggregazioni PostgreSQL. Per volumi maggiori conviene introdurre paginazione. La data di riferimento è quella del server locale. Una pagina già aperta a mezzanotte va aggiornata. Sono ammesse più edizioni dello stesso corso. Il logout revoca il refresh e un access eventualmente copiato resta valido fino alla scadenza. Nessun deployment effettuato. Prima di pubblicare servono HTTPS, APP_ENV=production, origine esatta, segreti nuovi, assenza di utenti demo e un server statico con fallback su index.html per frontend/dist.
## Autenticazione e strumenti

Dopo un aggiornamento dal sistema precedente esegui setup.ps1 una volta e accedi di nuovo. La migrazione 002 aggiunge refresh_tokens. Il setup genera i segreti locali mancanti. Configura JWT_ALGORITHM=HS256, ACCESS_TOKEN_EXPIRE_MINUTES=15 e REFRESH_TOKEN_EXPIRE_DAYS=7. Ogni rinnovo fa ripartire i sette giorni.

- POST /api/utenti/login restituisce user, access_token, refresh_token, token_type ed expires_in. Il client conserva l'access in memoria e il refresh in sessionStorage. F5 rinnova e carica GET /api/utenti/me. Uno script XSS potrebbe leggere il refresh.
- Le API protette richiedono `Authorization: Bearer ACCESS_TOKEN`. POST /api/utenti/refresh e POST /api/utenti/logout usano solo il corpo `{"refresh_token":"VALORE_CORRENTE"}`. Il primo sostituisce entrambi i token, il secondo restituisce 204. Signup resta pubblico e crea solo dipendenti.
- [Swagger Editor](https://editor.swagger.io/) con supporto OpenAPI 3.1 può importare [openapi.json](openapi.json) da File → Import file. In [Swagger UI](http://localhost:8000/docs) copia il solo access in Authorize dopo ogni login o rinnovo. Vedi [test](SWAGGER_TEST.md).
- In Postman importa [la raccolta](Academy.postman_collection.json), configura baseUrl su un server di prova ed esegui la cartella DEMO ESAME in ordine. Il Runner salva token e ID. Le scritture persistono.
- [Manuale ITS](DOCUMENTAZIONE_PROGETTO.md) · [Guida Postman](DOCUMENTAZIONE_PROGETTO.md#postman) · [Produzione](DEPLOY.md)

## Orientarsi nel backend

Parti dalla [struttura dei sorgenti](DOCUMENTAZIONE_PROGETTO.md#cap-9) e segui [il completamento di un corso](DOCUMENTAZIONE_PROGETTO.md#percorso). Il [confronto didattico](DOCUMENTAZIONE_PROGETTO.md#its) distingue le informazioni verificate sul riferimento ITS dalle scelte implementate in Python.

Il refactoring conserva `app.main:app`, gli script Windows, tutti i contratti HTTP e la revisione 002. In un ambiente già configurato riavvia l'applicazione con start.bat dopo avere chiuso le tue istanze precedenti. Non occorre ripetere il seed. Per eseguire le prove di struttura dalla cartella backend usa `.\.venv\Scripts\python.exe -m pytest -q tests/test_structure.py`.

## Demo su Render

Leggi la [procedura completa di pubblicazione](DEPLOY.md) o il [capitolo cloud del manuale](DOCUMENTAZIONE_PROGETTO.md#cap-25). La [Blueprint](render.yaml) prepara uno Static Site, un Web Service Python Free e PostgreSQL Free. Non è stato eseguito alcun deploy. **Il database gratuito scade dopo 30 giorni** secondo i [limiti ufficiali](https://render.com/docs/free).

| Componente | Configurazione |
|---|---|
| Web Service | backend · `pip install -r requirements.txt` · `python -m scripts.start_render` · /health |
| Static Site | frontend · `npm ci && npm run build` · dist · Rewrite /* verso /index.html |
| PostgreSQL | Frankfurt come il backend, Internal Database URL in DATABASE_URL |
| API → sito | FRONTEND_URL con la sola origine HTTPS dello Static Site |
| Sito → API | VITE_API_URL con origine HTTPS del Web Service e suffisso /api |

Il processo cloud usa APP_ENV=production e due chiavi JWT distinte. Le migrazioni precedono l'avvio. Per l'archivio fittizio vuoto la Blueprint abilita SEED_DEMO_DATA=true. Configura DEMO_ACADEMY_PASSWORD in Render per i due referenti e riporta il flag a false in render.yaml dopo il primo controllo. Gli account demo restano attivi. Non utilizzare dati reali. Lo sviluppo Windows usa gli script consueti e, se serve, frontend/.env.development.local per personalizzare la base API.

[Health locale](http://localhost:8000/health) è pubblico e verifica solo il processo. La raccolta Postman usa baseUrl senza /api. I due indirizzi cloud dovranno essere confermati dopo l'assegnazione da parte di Render.
