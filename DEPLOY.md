# Academy aziendale su Render

Guida per una **demo ITS con dati fittizi**. Il progetto è predisposto, nessuna risorsa è stata creata. Segui i passi di pubblicazione soltanto dopo aver deciso di procedere. Scegli la procedura manuale oppure la Blueprint, evitando di creare due volte gli stessi servizi.

## 1. Pianificare la prova gratuita

- Controlla [i limiti Free](https://render.com/docs/free) prima di applicare qualsiasi configurazione. Il database Free ha 1 GB, scade dopo **30 giorni dalla creazione** e dopo la scadenza diventa inaccessibile. Dopo altri 14 giorni Render lo elimina se non è stato aggiornato. Un solo database Free attivo per workspace. Pianifica la creazione in funzione dell'esame. Conserva una copia locale e un piano di ripristino prima della scadenza.
- Il Web Service Free si sospende dopo 15 minuti di inattività. Il primo accesso può richiedere circa un minuto. Apri /health prima della dimostrazione. Le 750 ore mensili sono condivise nel workspace.
- Controlla anche le quote di banda e minuti di build e le impostazioni di fatturazione. Con un metodo di pagamento gli sforamenti possono costare. Se il riepilogo richiede un piano a pagamento o il piano gratuito non è disponibile, interrompi la procedura. Evita dischi, repliche, anteprime e servizi aggiuntivi.
- Le password pubbliche dei referenti valgono solo in locale. Su Render imposta DEMO_ACADEMY_PASSWORD nel Web Service con un gestore di password (consigliati 32 caratteri casuali). La stessa password iniziale protegge entrambi i referenti demo. Le credenziali dei dipendenti restano pubbliche. Usa solo dati fittizi.

## 2. Preparare GitHub

Dalla radice del progetto verifica Git e l'archivio locale. Alla preparazione la cartella non aveva una directory .git. Se esiste già un repository, rispetta branch, remote e cronologia esistenti.

```powershell
Set-Location 'C:\Users\dolzan_m\Desktop\Simulazione_Esame'
git --version
git init -b main
git check-ignore -v backend/.env frontend/.env backend/.venv frontend/node_modules frontend/dist
git add .
git status --short
git diff --cached --stat
git ls-files backend/.env frontend/.env
```

L'ultimo comando deve essere vuoto. Controlla anche configurazioni personali, backup e allegati. I due .env.example, il lockfile, la Blueprint, le migrazioni e la documentazione devono essere inclusi. Se un file segreto è già tracciato, fermati, escludilo dall'indice e sostituisci i segreti eventualmente esposti. Non usare push forzati.

Dopo il controllo crea su GitHub un repository privato vuoto chiamato academy-aziendale, senza generare README, licenza o .gitignore. I comandi seguenti eseguono il primo caricamento. Se origin esiste già verifica la destinazione prima di proseguire.

```powershell
git commit -m "Prepara Academy aziendale per Render"
$utenteGitHub = Read-Host "Nome utente GitHub"
git remote add origin "https://github.com/$utenteGitHub/academy-aziendale.git"
git remote -v
git push -u origin main
```

Usa la finestra di autenticazione GitHub, senza inserire token nell'URL. Vedi [guida GitHub](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github).

## 3. Collegare Render

Accedi alla Dashboard Render con il workspace scelto. Collega l'account GitHub quando richiesto e autorizza l'app Render solo sul repository Academy. Se non appare nell'elenco controlla i permessi dell'integrazione e il branch main. Per il percorso automatico passa alla [Blueprint](#blueprint).

## 4. Procedura manuale

### 4.1 PostgreSQL

1. Scegli New → Postgres. Imposta nome risorsa academy-db, database academy e utente academy_user. In produzione sono supportati anche i nomi dedicati generati da Render.
2. Scegli **Frankfurt**, piano **Free** e nessuna replica. Controlla i costi prima di creare. Attendi lo stato disponibile.
3. In Networking limita l'accesso esterno. La Blueprint lo disattiva con ipAllowList vuota. Per un eventuale backup esterno autorizza solo l'indirizzo strettamente necessario e rimuovilo subito dopo.
4. Copia l'**Internal Database URL** direttamente nel campo riservato DATABASE_URL del Web Service. Non inserirlo in Git, nella SPA o in una schermata condivisa. Backend e database devono appartenere allo stesso account e alla stessa regione. [Connessioni Render Postgres](https://render.com/docs/postgresql-creating-connecting).

config.database_url accetta postgres://, postgresql:// e postgresql+psycopg://. SQLAlchemy interpreta la stringa con make_url e sostituisce il driver con postgresql+psycopg tramite URL.set. Host, utente, password codificata, porta, database e parametri come sslmode restano associati all'URL. Mantieni i parametri TLS indicati dal fornitore. Il ruolo postgres è rifiutato. Il server locale conserva il vincolo academy e i test usano academy_test.

### 4.2 Web Service

Crea New → Web Service dal repository GitHub selezionato. Imposta i campi della tabella.

| Campo | Valore |
|---|---|
| Name | academy-api-mattia-dolzan |
| Branch | main |
| Region | Frankfurt |
| Instance | Free |
| Runtime | Python |
| Root Directory | backend |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python -m scripts.start_render` |
| Health Check Path | `/health` |

Lascia vuoto Pre-Deploy Command, disponibile per servizi a pagamento. Non eseguire setup_db, setup.ps1 o gli script di avvio Windows su Render. Il comando Python avvia direttamente Uvicorn senza reload. [Fasi del deploy](https://render.com/docs/deploys).

### 4.3 Variabili del backend

In Environment imposta i valori prima del primo avvio. Non caricare il file .env del PC.

| Variabile | Valore o provenienza |
|---|---|
| PYTHON_VERSION | `3.14.10` nella Blueprint |
| APP_ENV | `production` |
| DATABASE_URL | Internal Database URL di academy-db |
| JWT_ACCESS_SECRET | Segreto generato per il solo access, almeno 32 caratteri casuali |
| JWT_REFRESH_SECRET | Altro segreto indipendente, almeno 32 caratteri casuali |
| JWT_ALGORITHM | `HS256` |
| ACCESS_TOKEN_EXPIRE_MINUTES | `15` |
| REFRESH_TOKEN_EXPIRE_DAYS | `7` |
| FRONTEND_URL | Origine HTTPS dello Static Site, senza percorso. Se non esiste ancora, usa temporaneamente `https://frontend.example.invalid` |
| SEED_DEMO_DATA | La Blueprint abilita il primo caricamento con `true`. Dopo la verifica configura `false` anche nel file versionato. |
| DEMO_ACADEMY_PASSWORD | Segreto del backend richiesto su archivio vuoto con seed attivo. Da 16 a 512 caratteri, una maiuscola e un numero o simbolo. Senza un valore valido il primo avvio si interrompe. |

Crea i due segreti con un generatore crittografico, ad esempio un gestore di password con almeno 48 caratteri casuali. Conservali fra deploy. Una rotazione invalida i JWT firmati con la chiave sostituita. Render fornisce PORT e RENDER_EXTERNAL_URL. Non configurare POSTGRES_PASSWORD. [Variabili Render](https://render.com/docs/environment-variables) e [runtime Python](https://render.com/docs/python-version).

### 4.4 Migrazioni e dati dimostrativi

Il processo scripts.start_render importa la configurazione, verifica PORT, applica Alembic upgrade head e poi avvia app.main:app su 0.0.0.0 e sulla porta assegnata. Fra migrazioni e avvio, soltanto se SEED_DEMO_DATA=true, esegue seed in una transazione. Non richiede una shell del server.

- La revisione 001 crea utenti, corsi_academy e assegnazioni_corsi. La 002 aggiunge refresh_tokens. alembic_version registra la revisione. Gli avvii successivi applicano solo revisioni mancanti.
- Il seed usa un blocco PostgreSQL transazionale. Se esiste già almeno un utente o corso, lascia intatto tutto l'archivio. Non integra un archivio parzialmente popolato. Attivalo **prima di consentire registrazioni**. A database vuoto inserisce due referenti, sei dipendenti, dodici corsi e quarantadue assegnazioni, comprese righe completate e annullate.
- Verifica il login del referente e le liste, poi imposta SEED_DEMO_DATA=false e salva con riavvio. La disattivazione evita ulteriori tentativi di inizializzazione. Non esistono endpoint per caricare il seed. Se manca un referente in un archivio già popolato, serve un intervento amministrativo controllato. Non azzerare tabelle per far ripartire il seed.
- Su un sistema reale tieni il flag disattivato e predisponi separatamente il primo referente con hash Argon2. Per applicazioni reali servono anche controllo delle registrazioni, backup, protezioni contro tentativi ripetuti e gestione operativa dei segreti.

Attendi lo stato Live e annota l'URL HTTPS assegnato al backend dalla Dashboard. Apri /health, /docs e /openapi.json sullo stesso host. GET /health restituisce HTTP 200 con `{"status":"ok"}`. È pubblico, senza prefisso /api, e misura la disponibilità del processo. Per verificare il database esegui il login. [Health check HTTP](https://render.com/docs/health-checks).

### 4.5 Static Site

Scegli New → Static Site e lo stesso repository.

| Campo | Valore |
|---|---|
| Name | academy-mattia-dolzan |
| Branch | main |
| Root Directory | frontend |
| Build Command | `npm ci && npm run build` |
| Publish Directory | `dist` |
| NODE_VERSION | `24` |
| VITE_API_URL | URL HTTPS reale del Web Service seguito da `/api` una sola volta |

Il lockfile è presente. npm run build esegue tsc e Vite. Non omettere le devDependencies. Imposta VITE_API_URL prima della build. Un esempio puramente illustrativo è `https://api.example.invalid/api`. Non inserire mai JWT o credenziali in VITE_ perché il pacchetto è pubblico. Lo Static Site usa la CDN ed è gratuito, senza regione o istanza da selezionare. [Static Sites](https://render.com/docs/static-sites) e [Node.js](https://render.com/docs/node-version).

In Redirects/Rewrites aggiungi **Source** `/*`, **Destination** `/index.html`, **Action** Rewrite. Salva. La riscrittura interna permette a React Router di interpretare l'URL originale. Una risposta di redirect cambierebbe l'indirizzo. [Regole Render](https://render.com/docs/redirects-rewrites).

### 4.6 Collegare le origini

1. Annota l'URL HTTPS effettivo dello Static Site. Nel Web Service sostituisci FRONTEND_URL con questa origine, senza /api o /login. Usa Save and deploy.
2. Controlla che VITE_API_URL punti al backend e termini in /api. Se la modifichi, esegui **Save, rebuild, and deploy** sul sito. Il valore viene incorporato dal compilatore.
3. FastAPI consente soltanto l'origine configurata e gli header Content-Type e Authorization. Il middleware accetta anche l'origine del servizio per Swagger usando RENDER_EXTERNAL_URL dietro il proxy TLS. Non sono necessarie credenziali automatiche del browser. Un dominio personalizzato richiede di riallineare le origini. Per Swagger usa l'host Render assegnato.

<a id="blueprint"></a>

## 5. Alternativa tramite Blueprint

1. Usa il [render.yaml](render.yaml) nella radice di main. Da Dashboard scegli New → Blueprint e collega il repository. Per una verifica opzionale con Render CLI compatibile usa `render blueprints validate render.yaml`.
2. Esamina il piano delle tre risorse. Database e API devono risultare Free a Francoforte, il sito statico deve usare runtime static. Il campo staticPublishPath è relativo a frontend. Se il database Free del workspace è già occupato interrompi l'operazione.
3. Il riferimento fromDatabase usa connectionString, i due generateValue creano segreti distinti. I campi sync: false vengono richiesti durante la creazione. Se gli URL non sono ancora noti inserisci gli indirizzi provvisori riservati `https://frontend.example.invalid` e `https://api.example.invalid/api`. Non sono servizi reali. I nomi delle risorse non garantiscono gli URL definitivi.
4. Inserisci DEMO_ACADEMY_PASSWORD fra i valori richiesti e applica la Blueprint solo dopo aver verificato i piani. Il seed è già attivo. Dopo la verifica imposta SEED_DEMO_DATA=false anche in render.yaml per le sincronizzazioni successive. Cambiare il segreto dopo il primo seed non aggiorna le password degli account esistenti.
5. Inserisci i due URL reali come al punto 4.6. I valori sync: false si aggiornano dal Dashboard dei rispettivi servizi. Ricompila il sito e verifica il login. Non lasciare i segnaposto.

La convalida dello schema verifica la struttura del file. Disponibilità dei nomi, quote, costi e autorizzazioni si verificano nella Dashboard al momento della creazione. [Specifica ufficiale Blueprint](https://render.com/docs/blueprint-spec) e [schema JSON](https://render.com/schema/render.yaml.json).

## 6. Collaudo dopo il deploy

1. Visita /login e /register e aggiorna la pagina. Con un utente autenticato aggiorna /academy/dashboard o /dipendente/dashboard. Non deve apparire il 404 del sito statico. Per un utente anonimo è corretto tornare a /login.
2. Prova solo con dati fittizi. Il referente demo è `academy@example.com` con la password iniziale impostata in DEMO_ACADEMY_PASSWORD. Mario usa `mario.rossi@example.com` con `Dipendente123!`. Il referente vede le statistiche, il dipendente solo i propri dati. Verifica gli URL nella scheda Rete senza condividere header o token.
3. In [Swagger](SWAGGER_TEST.md) apri /docs sul Web Service. Login, Authorize con il solo access, GET me, refresh col refresh corrente, sostituzione di entrambi i token, logout. Il refresh revocato deve restituire 401. L'access già emesso può funzionare sino alla scadenza.
4. In Postman importa [la Collection](Academy.postman_collection.json). Dopo il logout dal server precedente cambia baseUrl con la sola origine dell'API senza /api. Imposta academyPassword in un ambiente Postman privato, senza sincronizzare o esportare il segreto. Prima esegui Infrastruttura, poi Autenticazione. Gli script salvano i nuovi token. Esegui la demo in ordine solo su un archivio di prova. Il Runner effettua scritture persistenti.
5. Il refresh rimane in sessionStorage. Un attacco XSS può esporlo. Non inserire HTML non fidato. HTTPS tutela la connessione, mentre il backend verifica firma, scadenza, ruolo e proprietà.

## 7. Aggiornamenti e log

Con Auto-Deploy attivo, Render ricostruisce i servizi interessati dal push sul branch collegato. Controlla separatamente le modifiche a render.yaml nella schermata Blueprint. Se Auto-Deploy è spento, scegli Manual Deploy → Deploy latest commit. Per modifiche a VITE_API_URL è sempre necessaria una nuova build.

```powershell
git status --short
git add -p
git diff --cached --stat
git commit -m "Aggiorna Academy"
git push origin main
```

Per nuovi file aggiungili esplicitamente con git add dopo la verifica. In Events controlla commit e fase del deploy. In Logs controlla installazione, migrazioni, eventuale inizializzazione e avvio. Non incollare stringhe di connessione, header o corpi di autenticazione nei ticket.

| Problema | Controllo e rimedio |
|---|---|
| Import app fallito o alembic.ini mancante | Verifica root backend, pacchetti e comando python -m scripts.start_render. |
| Connessione PostgreSQL fallita | Verifica stato e scadenza del DB, regione, account, URL interno completo e ruolo dedicato. |
| Migrazione fallita | Leggi il primo errore Alembic. Controlla permessi e revisioni, evita downgrade o cancellazioni. |
| Login demo 401 | Verifica di avere inizializzato il database corretto prima di altre registrazioni. |
| Interfaccia vuota o risposta HTML al posto di JSON | Controlla che VITE_API_URL punti al Web Service con un solo /api e ricompila. |
| Errore CORS o 403 origine | Confronta Origin e FRONTEND_URL, inclusi schema e host. Controlla il preflight OPTIONS. |
| F5 restituisce 404 | Ricontrolla Rewrite verso /index.html sullo Static Site. |
| Health check fallito | Controlla /health, PORT, avvio delle migrazioni, segreti distinti e log del processo. |
| Prima richiesta lenta | Attendi il risveglio del servizio. Non ripetere una scrittura senza verificarne l'esito. |
| Swagger vuoto | Controlla /openapi.json e raggiungibilità della CDN dal browser. |
| API 401 dopo un deploy | Controlla scadenza e stabilità delle chiavi. Accedi nuovamente senza riutilizzare i token locali. |

Per i comandi Windows esistenti vedi [README](README.md). Il flusso locale non richiede un account Render.

