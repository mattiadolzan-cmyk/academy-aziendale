# API REST
Base locale http://localhost:8000/api. In [Swagger](http://localhost:8000/docs) eseguire il login e copiare il solo access_token in Authorize. Le richieste protette usano Authorization Bearer. Aggiornare Authorize dopo ogni rinnovo e svuotarlo dopo il logout. Vedi [guida](../SWAGGER_TEST.md).

|Metodo e percorso relativo|Accesso|Corpo, filtri e risultato|
|---|---|---|
|POST /utenti/login|Pubblico|email, password → user e coppia JWT|
|POST /utenti/signup|Pubblico|nome, cognome, email, password → profilo DIPENDENTE 201 senza sessione. Ruolo vietato (422), email duplicata (409)|
|POST /utenti/register|Referente|nome, cognome, email, password, ruolo → profilo 201|
|GET /utenti/me|Autenticato|Profilo corrente|
|POST /utenti/refresh|Refresh nel corpo|refresh_token → nuova coppia, 200|
|POST /utenti/logout|Refresh nel corpo|refresh_token → revoca, 204|
|GET /dipendenti e /dipendenti/{id}|Referente|Lista profili o singolo profilo|
|GET /corsi e /corsi/{id}|Entrambi, solo corsi associati per il dipendente|Lista filtrabile per categoria, attivo, ricerca o singolo corso|
|POST /corsi, PUT /corsi/{id}|Referente|Corso senza id → corso con id, 201 o 200|
|PUT /corsi/{id}/disattiva|Referente|Corso aggiornato|
|DELETE /corsi/{id}|Referente|204 solo se senza storico|
|GET /assegnazioni-corsi e /assegnazioni-corsi/{id}|Entrambi, solo proprie per dipendente|stato, corsoId, categoria, scadenzaDa, scadenzaA e dipendenteId solo per referente. Restituisce corso, profilo, date, stato e giorni residui|
|POST /assegnazioni-corsi, PUT /assegnazioni-corsi/{id}|Referente|corso_id, dipendente_id, data_assegnazione, data_scadenza → assegnazione, 201 o 200|
|PUT /assegnazioni-corsi/{id}/annulla|Referente|Assegnazione annullata|
|PUT /assegnazioni-corsi/{id}/completa|Dipendente proprietario|Assegnazione completata|
|GET /statistiche/academy|Referente|mese YYYY-MM, categoria, dipendenteId, dataDa, dataA → lista gruppi|

Esempio di login demo

```json
{"email":"academy@example.com","password":"Academy123!"}
```

Esempio di risposta con ID indicativo

```json
{"access_token":"JWT_ACCESS_TOKEN","refresh_token":"JWT_REFRESH_TOKEN","token_type":"bearer","expires_in":900,"user":{"id":1,"nome":"Elena","cognome":"Villa","ruolo":"REFERENTE_ACADEMY","email":"academy@example.com"}}
```

Esempio di creazione corso

```json
{"titolo":"Fogli di calcolo","descrizione":"Esercitazione","categoria":"Informatica","durata_ore":2.5,"obbligatorio":true,"attivo":true}
```

Esempio di risposta aggregata

```json
[{"mese":"2026-03","categoria":"Informatica","numeroAssegnazioni":2,"numeroCompletamenti":1,"percentualeCompletamento":50.0}]
```

Gli errori applicativi restituiscono detail in italiano. 401 indica credenziali o sessione invalide, 403 permesso negato, 404 risorsa non trovata, 409 conflitto o transizione vietata, 422 input non valido, 500 errore interno.
## Password dei nuovi utenti

Per signup e register servono da 8 a 512 caratteri, almeno una maiuscola e un numero oppure un simbolo o segno di punteggiatura. Gli spazi non soddisfano quest’ultimo requisito. La conferma è locale ai moduli. Il server restituisce 422 con il motivo in detail. Il login resta invariato.

## Dal percorso al codice

main.py registra i moduli auth, user, employee, course, assignment e statistics in app/routes. Le funzioni decorate gestiscono il contratto HTTP. I servizi applicano le regole e i repository interrogano il database. Il profilo me usa direttamente Current. I dettagli dei 21 percorsi e metodi, con funzioni e moduli coinvolti, sono nel [capitolo 17](../DOCUMENTAZIONE_PROGETTO.md#cap-17).

GET /health è pubblico e distinto dalle 21 operazioni applicative. Risponde 200 con status ok senza leggere il database. Per gli URL locali e cloud vedi [DEPLOY.md](../DEPLOY.md).
