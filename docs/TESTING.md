# Verifica
Da PowerShell nella radice, dopo la configurazione del README, usare `powershell -NoProfile -ExecutionPolicy Bypass -File .\verifica.ps1`. I test browser richiedono Edge, PostgreSQL e i pacchetti locali. Avviano autonomamente Vite e Uvicorn su 5174 e 8001. Evitare di avviare altre istanze su queste porte.

Per eseguire solo le regole indipendenti dai pacchetti, nella cartella backend usare `python -m unittest discover -s tests -p test_domain.py -v`. Per l’integrazione eseguire `.\.venv\Scripts\python.exe -m pytest -q`. Dalla cartella frontend eseguire `npm.cmd run build` e poi `npm.cmd test`.

## Esiti osservati durante lo sviluppo
- Python 3.14.3, Node 26.13.1, npm 11.20.0, Git 2.53.0 e PostgreSQL 19. Il servizio localhost sulla porta 5432 richiede la password.
- Sei test unittest riusciti. Compilazione sintattica Python riuscita. Transpilazione isolata dei sette file TypeScript e TSX tramite il compilatore di VS Code senza errori di sintassi.
- PostgreSQL 19 in modalità single-user in un cluster temporaneo separato, poi rimosso. Eseguite le istruzioni CREATE TYPE e CREATE TABLE estratte dalla revisione 001 e provati i sei indici con SQL diretto. Respinti email duplicata, cancellazione collegata, durata zero, date invertite, completamento senza data e riferimento inesistente. Dopo rollback e riapertura lo stato era ASSEGNATO. Verificata una query di aggregazione SQL equivalente con annullamento escluso e completamento tardivo.
- Aggiornamento del 15 dicembre 2026. Pip check senza conflitti. Migrazione 001 applicata e alembic check pulito. Seed eseguito due volte con 8 utenti, 12 corsi e 42 assegnazioni. Pytest ha superato 22 test su academy_test. Avviso di deprecazione Starlette per httpx.
- Test HTTP sulle porte 8000 e 8002 riusciti per Swagger, CORS, autenticazione e logout di tutti gli utenti, isolamento e statistiche. Avvio e arresto selettivo del backend verificati con PowerShell 5.1. Installazione npm bloccata dalla rete. Build e Playwright non eseguiti con successo.

## Prova manuale aggiuntiva
Creare un corso, assegnarlo a Mario e verificare che Lucia non lo veda. Completare come Mario, riavviare entrambi i servizi e controllare la data nel dettaglio. Con il referente verificare percentuale, impossibilità di cancellare il corso e stato dopo la disattivazione. Controllare da telefono menu e scorrimento delle tabelle.

## Collaudo Bearer

57 test Python e 7 Playwright superati su academy_test. test_tokens.py copre anche due rinnovi simultanei con connessioni indipendenti. La prova browser simula 401 concorrenti e 403, con rinnovo reale. Per le prove manuali e i limiti vedi [manuale](../DOCUMENTAZIONE_PROGETTO.md#cap-24).

## Separazione per dominio

Prima del refactoring sono stati eseguiti i 57 test preesistenti. Dopo il refactoring sono passati 60 test backend, 7 prove Edge e la build. tests/test_structure.py confronta registrazione, metadati e accesso ai dati nei servizi. La simulazione locale della raccolta ha eseguito 156 richieste con rollback sul database isolato. Restano da provare nel client Postman i due valori scaduti, coperti separatamente dai test Python.

## Preparazione Render

72 test backend e 7 prove browser superati. test_render.py verifica lo schema vuoto con rollback, il seed ripetuto e la configurazione. Il collaudo locale del comando di produzione usa academy_test. Nessun servizio cloud creato.
