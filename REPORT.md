# Report di configurazione e collaudo
Il caricamento originale di backend/.env precedeva gia la lettura delle variabili. Mancava DATABASE_URL. La sola POSTGRES_PASSWORD consente la preparazione amministrativa e non definisce la connessione applicativa. Non esistevano ancora il ruolo e i database richiesti.

## Interventi
- backend/app/config.py e backend/.env usano la configurazione locale risolta in modo assoluto. JWT e URL sono validati. La password amministrativa inserita e stata conservata. I valori riservati presenti in backend/.env.example sono stati rimossi. Valutare la rotazione delle credenziali precedentemente esposte.
- backend/scripts/setup_db.py crea il ruolo dedicato e i database mancanti. backend/scripts/check_db.py verifica la connessione. backend/alembic.ini risolve i percorsi rispetto al file di configurazione.
- backend/scripts/serve.py, setup.ps1, start.ps1, stop.ps1, start.bat e .gitignore gestiscono installazione, processi, log e avvio locale.
- README.md, docs/TESTING.md e CHECKLIST.md riportano istruzioni, credenziali demo, verifiche e limiti.

## Risultati
PostgreSQL 19 attivo su localhost porta 5432. SQLAlchemy e Psycopg con academy_user collegati ad academy. Migrazione 001 alla revisione corrente. Nessuna differenza rilevata da Alembic. Seed ripetuto senza duplicati, 8 utenti, 12 corsi e 42 assegnazioni.

22 test Pytest superati su academy_test. Un avviso di deprecazione Starlette sul client HTTP dei test. Swagger e CORS verificati via HTTP. Tutti gli utenti demo hanno effettuato login e logout. Controllati isolamento dei dati e accesso alle statistiche. Testata la gestione selettiva dei processi PowerShell su porta 8002, preservando il servizio esistente su 8000.

Npm ha restituito EACCES verso il registro e ENOTCACHED offline. Mancano Vite, tsc e Playwright. Avvio della SPA, build di produzione, apertura automatica del browser e collaudo end-to-end ancora da verificare. Eseguire setup.ps1 da PowerShell con accesso al registro npm e poi avviare start.bat. Vedere il [README](README.md).

## Aggiornamento Bearer

La revisione 002 aggiunge refresh_tokens. I conteggi prima e dopo sono 10 utenti, 13 corsi e 43 assegnazioni. Verifiche aggiornate in [TESTING](docs/TESTING.md). Le verifiche precedenti sono storiche.

## Separazione per dominio

Sei router, servizi e repository distinti, modelli e DTO modulari. Nessun cambiamento del contratto OpenAPI o delle tabelle. Dettagli e limiti del confronto esterno nel [manuale](DOCUMENTAZIONE_PROGETTO.md#its).

## Preparazione Render

Blueprint validata localmente. Avvio, CORS, health, autenticazione e seed verificati su academy_test. Nessun deploy eseguito. Per i limiti del piano e i passaggi successivi consultare [DEPLOY.md](DEPLOY.md).
