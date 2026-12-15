# Copertura della traccia
Il numero identifica la sezione di PROMPT.md. La presenza dei sorgenti non implica il superamento dei test.

|Requisiti|Implementazione|Verifica ed esito|
|---|---|---|
|1–6, 34, 36–38 · ambiente e struttura|AGENTS, REQUIREMENTS, ROADMAP, README, backend e frontend|File e versioni controllati. Dipendenze npm presenti|
|7, 10–12 · ruoli, login, proprietà|dependencies.py, routes/, main.py, routes/, context/|test_auth, test_roles e test_register riusciti. Test mobile superato|
|8–9 · vincoli, transazioni, database|models/, database.py, 001.py, setup_db.py|SQL diretto provato. Alembic e test_constraints riusciti|
|13 · transizioni e scadenze|domain.py e services/|Quattro test di stato riusciti. test_assignment riuscito|
|14–16 · validazione, API ed errori|schemas/, routes/, main.py|test_bad_course, test_assignment e test_groups riusciti|
|17–18, 27 · login, menu, protezioni e responsive|pages/auth/, routes/, services/api.ts, style.css|TypeScript e Playwright mobile superati|
|19–21 · dashboard personale, corsi e scadenze|pages/, components/|Playwright superato e schermate confrontate|
|22–25 · dashboard, catalogo, dipendenti, assegnazioni|pages/, components/, repositories/, services/|test_catalog e test_assignment riusciti. Playwright superato|
|26 · statistiche|repository.report, services.statistics, StatisticsPage.tsx|Due test percentuali e SQL diretto riusciti. test_groups riuscito. Filtro e percentuale verificati con Playwright|
|28 · dataset|scripts/seed.py|Seed ripetuto senza duplicati|
|29 · Swagger|app/main.py e docs/API.md|HTTP 200 su /docs e OpenAPI. Interazione browser da verificare|
|30–32 · test, build e avvio|backend/tests, frontend/e2e, installa.ps1, verifica.ps1|Dettagli in docs/TESTING.md. Build riuscita e sei scenari Playwright superati|
|33, 39–40 · documentazione e consegna|README, docs, CHECKLIST, REPORT|Documenti predisposti|
|35 · deployment facoltativo|Nessuna pubblicazione|Escluso dalla consegna locale|
## Registrazione autonoma

- [x] POST /api/utenti/signup crea solo dipendenti. Controllati Argon2, email duplicate, campi vietati, login e permessi amministrativi in backend/tests/test_signup.py.
- [x] Form pubblico, conferma su /login e accesso alla dashboard verificati in frontend/e2e/registration.spec.ts.

- [x] Validazione password sui due moduli e sulle due API, conferma e login preesistente verificati in backend/tests/test_password_policy.py e frontend/e2e/registration.spec.ts.

- [x] Bearer e refresh rotante, migrazione 002, 57 test Python, 7 test Edge, build e confronto OpenAPI.
- [ ] Verifica interattiva di Authorize, Swagger Editor e Runner Postman nei programmi originali.

- [x] Sei router, modelli registrati e contratto invariato. Tre prove aggiuntive in test_structure.py, 60 test backend superati in totale.

- [x] Preparazione Render, convalida locale Blueprint, health, migrazioni e seed ripetuti su schema vuoto isolato, 72 test Python e 7 browser.
- [ ] Pubblicazione GitHub e deploy Render in attesa di autorizzazione.

- [x] Seed Render su schema isolato, doppio avvio, password privata referenti e porta configurabile. 78 test backend superati.
