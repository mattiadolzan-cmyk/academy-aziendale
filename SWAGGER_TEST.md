# Academy aziendale · Prove API con Swagger

> Su Render sostituisci la password locale dei referenti con il valore privato di DEMO_ACADEMY_PASSWORD scelto al primo seed.

[Apri Swagger](http://localhost:8000/docs) · [Autenticazione](#1-autenticazione-e-utenti) · [Dipendenti](#2-dipendenti) · [Corsi](#3-catalogo-corsi) · [Assegnazioni](#4-assegnazioni) · [Statistiche](#5-statistiche) · [Errori](#6-test-negativi) · [Dimostrazione in 17 passi](#dimostrazione-pratica-durante-lesame)

## Controllo infrastrutturale e scelta del server

In locale apri [Swagger UI](http://localhost:8000/docs). Per Render apri `/docs` sull'URL HTTPS reale del **Web Service**, non sullo Static Site. La UI di produzione usa l'origine corrente. Il file [openapi.json](openapi.json) include anche un server parametrico. Sostituisci `host` con il solo dominio assegnato, senza protocollo o /api. Per le operazioni protette esegui sempre il login sul server scelto. Prima di cambiarlo revoca il refresh e rimuovi il Bearer da Authorize.

**GET /health** · Infrastruttura, nessun ruolo, parametro, header di autenticazione o corpo. Seleziona Try it out → Execute. Risposta attesa HTTP 200.

```json
{"status":"ok"}
```

La risposta dimostra che il processo è disponibile. Verifica PostgreSQL con login e GET /api/utenti/me. Su un'istanza gratuita la prima richiesta può essere lenta. I test che scrivono dati vanno eseguiti solo su un archivio dimostrativo autorizzato. Vedi [DEPLOY.md](DEPLOY.md).

## Come usare la guida

I sei router conservano i 21 metodi e percorsi già documentati. Per seguire un'operazione nel codice apri [le schede API](DOCUMENTAZIONE_PROGETTO.md#cap-17). Il login è in routes/auth.py, signup e register in routes/user.py, i dipendenti in routes/employee.py, il catalogo in routes/course.py, gli incarichi in routes/assignment.py e il report in routes/statistics.py. Tutti i percorsi dei file sono relativi a backend/app.

Per il collaudo usa academy_test come descritto nel [capitolo 18](DOCUMENTAZIONE_PROGETTO.md#cap-18). Dopo l'avvio controlla che /openapi.json dichiari BearerAuth. In caso di pagina vuota verifica la raggiungibilità della CDN di Swagger UI. La disponibilità del JSON è verificabile anche con PowerShell.

```powershell
$spec = Invoke-RestMethod 'http://localhost:8000/openapi.json'
$spec.components.securitySchemes.BearerAuth
$spec.paths.'/api/utenti/me'.get.security
```


1. Apri **http://localhost:8000/docs**. Cerca l'operazione per metodo e percorso. Per esempio, `GET /api/corsi` corrisponde a `http://localhost:8000/api/corsi`.
2. Espandi la riga, premi **Try it out** e sostituisci tutto il contenuto di **Request body** con il JSON della richiesta. Per i GET compila solo i campi indicati. Un campo vuoto va lasciato vuoto, senza scrivere `null`.
3. Premi **Execute**. Leggi **Server response → Code** e **Response body**. Gli esempi statici nella sezione **Responses** possono differire dai dati restituiti.
4. Per le prove con `{id}` digita il numero senza parentesi. Distingui sempre ID utente, ID corso e ID assegnazione. Le risposte di esempio riportano gli ID della prova su database separato. Per le nuove risorse usa sempre gli ID che ricevi tu.

**Effetti sui dati.** Le operazioni eseguite da Swagger sul server locale sono persistenti. Per una prova breve passa direttamente alla dimostrazione finale. Per provare l'eliminazione crea un corso apposito. Non modificare o cancellare i corsi del catalogo iniziale. La registrazione crea un utente permanente e non esiste un'API di eliminazione utenti.

**Verifiche** · I risultati sotto sono attesi. Verificati contratto OpenAPI, richieste dirette e suite su academy_test. La pagina /docs ha risposto 200 ma la rete di verifica ha impedito di caricare Swagger UI dalla CDN. I clic restano da verificare. Per l'avvio isolato vedi [capitolo 18](DOCUMENTAZIONE_PROGETTO.md#cap-18).

**Riferimenti locali.** Il catalogo iniziale ha 12 corsi. Il referente vede 6 dipendenti e 42 assegnazioni, Mario vede 7 corsi e 7 assegnazioni. L'assegnazione 1 riguarda Mario (utente 3) e il corso 1. La 4 è completata, la 5 annullata. La 8 appartiene a Lucia (utente 4). Il corso 12 è inattivo. Se il database cambia, ricontrolla gli ID prima delle prove.

**Date.** Gli esempi usano il calendario del server al 15 dicembre 2026. Per ripetere la dimostrazione più avanti scegli oggi come data iniziale, una scadenza fra 14 giorni e aggiorna mese e periodo nei filtri. I valori di `giorni`, le date, gli ID e i conteggi possono variare. Una scadenza odierna è ancora valida.

**Risposte comuni.** Login e registrazione autonoma sono pubblici. Refresh e logout usano il refresh nel corpo. Le altre operazioni richiedono il Bearer. Un **401** segnala una sessione mancante, scaduta o non valida. Un **403** segnala ruolo o proprietà errati, oppure un'origine non consentita nelle scritture. Un **404** indica una risorsa non trovata. Un **409** segnala un conflitto. Un **422** segnala un campo non valido, un campo aggiuntivo nel corpo o un ID non positivo. Un **500** indica un errore interno. Il campo `detail` contiene il messaggio.

**Altre pagine FastAPI.** GET [/docs](http://localhost:8000/docs) apre Swagger, GET [/redoc](http://localhost:8000/redoc) la documentazione alternativa, GET [/openapi.json](http://localhost:8000/openapi.json) lo schema JSON e GET [/docs/oauth2-redirect](http://localhost:8000/docs/oauth2-redirect) la pagina tecnica di reindirizzamento. Tutte hanno risposto 200 senza parametri, corpo o autenticazione. La pagina di reindirizzamento non serve per il login dell'Academy.

## 1. Autenticazione e utenti

| ID | Ruolo | Email demo | Password demo |
|---:|---|---|---|
| 1 | Referente | academy@example.com | `Academy123!` |
| 2 | Referente | paolo.serra@example.com | `Academy123!` |
| 3 | Dipendente | mario.rossi@example.com | `Dipendente123!` |
| 4 | Dipendente | lucia.bianchi@example.com | `Dipendente123!` |
| 5 | Dipendente | anna.conti@example.com | `Dipendente123!` |
| 6 | Dipendente | marco.riva@example.com | `Dipendente123!` |
| 7 | Dipendente | sara.costa@example.com | `Dipendente123!` |
| 8 | Dipendente | luca.greco@example.com | `Dipendente123!` |

Dopo ogni login copia solo il valore di `access_token`, senza virgolette. Apri **Authorize → BearerAuth**, incollalo senza il prefisso Bearer, conferma con **Authorize** e chiudi. Swagger invia `Authorization: Bearer ACCESS_TOKEN`. Verifica con GET `/api/utenti/me`. Conserva separatamente l'ultimo `refresh_token` per il rinnovo o l'uscita. I segnaposto negli esempi non sono credenziali valide.

### 1.1 · Login del referente

**POST `/api/utenti/login`** · Pubblico

Accedi come Elena Villa per gestire l’Academy.

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "email": "academy@example.com",
  "password": "Academy123!"
}
```

**200** · Risposta.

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

**Errori** · 401 per credenziali errate. 422 per email non valida o password vuota.

### 1.2 · Login del dipendente

**POST `/api/utenti/login`** · Pubblico

Accedi come Mario Rossi per consultare i tuoi corsi.

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "email": "mario.rossi@example.com",
  "password": "Dipendente123!"
}
```

**200** · Risposta.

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

**Errori** · 401 per credenziali errate. 422 per email non valida o password vuota.

### 1.3 · Verificare chi è collegato

**GET `/api/utenti/me`** · Referente e dipendente

Qui la sessione è quella di Mario. Dopo il login del referente vedrai il profilo di Elena.

Nessun parametro. Nessun corpo.

**200** · Risposta.

```json
{
  "id": 3,
  "nome": "Mario",
  "cognome": "Rossi",
  "email": "mario.rossi@example.com",
  "ruolo": "DIPENDENTE"
}
```

**Errori** · 401 se il Bearer manca, è scaduto o non è valido.

### 1.3 bis · Rinnovo

**POST `/api/utenti/refresh`** · Entrambi i ruoli. Usa il refresh ottenuto dal login o dall'ultimo rinnovo. Nessun Bearer, parametro path o query. Sostituisci il segnaposto e invia come application/json.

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

### 1.4 · Uscire

**POST `/api/utenti/logout`** · Entrambi i ruoli, senza Bearer. Nessun parametro di percorso o query. Invia come application/json l'ultimo refresh valido anche se l'access è scaduto.

```json
{
  "refresh_token": "INCOLLA_IL_REFRESH_CORRENTE"
}
```

**204** senza corpo. Il server revoca il rinnovo. Un access già emesso rimane utilizzabile fino a scadenza. In Swagger usa anche **Authorize → Logout** per rimuoverlo dal client. Solo allora GET me deve dare 401. Per cambiare persona ripeti login e Authorize.

**Errori** · 401 refresh invalido, già utilizzato, scaduto o revocato, 422 corpo mancante o errato, 403 origine respinta, 500 errore interno.

**Regole per le nuove password.** Sia per la registrazione autonoma sia per la creazione amministrativa servono da 8 a 512 caratteri, almeno una lettera maiuscola e un numero oppure un carattere speciale. Sono ammessi simboli e punteggiatura. Lo spazio non vale come carattere speciale. Il controllo di conferma si svolge nel modulo React. In Swagger invia solo il campo `password`. Il login mantiene i requisiti precedenti.

### 1.5 · Creare un utente come referente

**POST `/api/utenti/register`** · Solo referente

Ripeti il login 1.1. Esegui questa prova una sola volta su un archivio di test. Ruoli ammessi `DIPENDENTE` (predefinito) e `REFERENTE_ACADEMY`. Email normalizzata in minuscolo, nome e cognome da 1 a 100 caratteri, password da 8 a 512 caratteri.

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "nome": "Giulia",
  "cognome": "Prova",
  "email": "giulia.swagger@example.com",
  "password": "DemoSwagger123!",
  "ruolo": "DIPENDENTE"
}
```

**201** · Risposta.

```json
{
  "id": 10,
  "nome": "Giulia",
  "cognome": "Prova",
  "email": "giulia.swagger@example.com",
  "ruolo": "DIPENDENTE"
}
```

**Errori** · 403 per un dipendente. 409 per email già presente. 422 per ruolo o dati non validi.

### 1.6 · Registrarsi come dipendente

**POST `/api/utenti/signup`** · Pubblico

Esci dall’eventuale sessione, premi **Try it out** e usa un indirizzo di prova libero. Nessun parametro. La conferma password viene controllata nel modulo React e non va inviata a Swagger.

```json
{
  "nome": "Sara",
  "cognome": "Prova",
  "email": "sara.signup@example.com",
  "password": "SoloTest123!"
}
```

**201** · La risposta contiene il profilo con ID generato, nome, cognome, email normalizzata e ruolo `DIPENDENTE`. Nessun token viene emesso. Per entrare esegui **POST `/api/utenti/login`** con il seguente corpo.

```json
{
  "email": "sara.signup@example.com",
  "password": "SoloTest123!"
}
```

Verifica **200** e usa Authorize, poi controlla il profilo con **GET `/api/utenti/me`**. Ripetendo la registrazione con la stessa email ottieni **409**. Aggiungendo il campo `ruolo`, anche con valore `DIPENDENTE`, ottieni **422**. Per creare un referente serve l’operazione amministrativa del punto 1.5.

## 2. Dipendenti

### 2.1 · Elencare i dipendenti

**GET `/api/dipendenti`** · Solo referente

Elenco ordinato per cognome. Nessun filtro API per nome o email. Se hai registrato Giulia troverai un dipendente in più.

Nessun parametro. Nessun corpo.

**200** · Risposta (primo elemento della lista).

```json
[
  {
    "id": 4,
    "nome": "Lucia",
    "cognome": "Bianchi",
    "email": "lucia.bianchi@example.com",
    "ruolo": "DIPENDENTE"
  }
]
```

**Errori** · 403 per il dipendente.

### 2.2 · Leggere un profilo

**GET `/api/dipendenti/{id}`** · Solo referente

Verifica che il destinatario sia Mario Rossi.

Compila `id = 3`. Nessun corpo.

**200** · Risposta.

```json
{
  "id": 3,
  "nome": "Mario",
  "cognome": "Rossi",
  "email": "mario.rossi@example.com",
  "ruolo": "DIPENDENTE"
}
```

**Errori** · 404 per ID assente. 422 se scegli un referente, per esempio 1.

## 3. Catalogo corsi

### 3.1 · Consultare il catalogo

**GET `/api/corsi`** · Referente e dipendente

Il referente vede tutti i corsi ordinati per titolo. Il dipendente vede solo i corsi associati alle proprie assegnazioni.

Nessun parametro. Nessun corpo.

**200** · Risposta (primo elemento della lista).

```json
[
  {
    "titolo": "Archivio digitale",
    "descrizione": "Organizzare i documenti interni.",
    "categoria": "Privacy",
    "durata_ore": "2.00",
    "obbligatorio": false,
    "attivo": false,
    "id": 12
  }
]
```

**Errori** · 422 per un valore booleano non valido.

| Prova | Valori da inserire insieme | Risultati nella prova |
|---|---|---:|
| Categoria | `categoria = Sicurezza` | 2 |
| Attivi | `attivo = true` | 11 |
| Inattivi | `attivo = false` | 1 |
| Parte del titolo | `ricerca = excel` | 1 |
| Combinazione | `categoria = Informatica`, `attivo = true`, `ricerca = Excel` | 1 |

Ogni riga è una nuova richiesta GET come referente. Azzera prima i campi della prova precedente. La categoria richiede corrispondenza esatta, la ricerca per titolo ignora maiuscole e minuscole.

### 3.2 · Consultare un corso

**GET `/api/corsi/{id}`** · Referente e dipendente

Mostra il corso Sicurezza sul lavoro.

Compila `id = 1`. Nessun corpo.

**200** · Risposta.

```json
{
  "titolo": "Sicurezza sul lavoro",
  "descrizione": "Riconoscere i rischi negli ambienti di lavoro.",
  "categoria": "Sicurezza",
  "durata_ore": "1.00",
  "obbligatorio": true,
  "attivo": true,
  "id": 1
}
```

**Errori** · 404 per corso inesistente o non assegnato al dipendente.

### 3.3 · Creare un corso di prova

**POST `/api/corsi`** · Solo referente

Usa una durata con al massimo due decimali, fino a 9999,99 ore. Titolo fino a 255 caratteri, categoria fino a 100. Annota il campo `id` della risposta per i punti 3.4–3.7.

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "titolo": "Laboratorio Swagger",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

**201** · Risposta.

```json
{
  "titolo": "Laboratorio Swagger",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": "2",
  "obbligatorio": false,
  "attivo": true,
  "id": 14
}
```

**Errori** · 422 se titolo o categoria sono vuoti, la durata non è positiva o i booleani non sono validi.

### 3.4 · Modificare il corso

**PUT `/api/corsi/{id}`** · Solo referente

Sostituisci il numero con l’ID di 3.3. Invia il corso completo, compresi entrambi i booleani. La durata può essere restituita come stringa decimale.

Compila `id = 14`. Incolla nel corpo della richiesta.

```json
{
  "titolo": "Laboratorio Swagger aggiornato",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": 3.5,
  "obbligatorio": true,
  "attivo": true
}
```

**200** · Risposta.

```json
{
  "titolo": "Laboratorio Swagger aggiornato",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": "3.5",
  "obbligatorio": true,
  "attivo": true,
  "id": 14
}
```

**Errori** · 422 se titolo o categoria sono vuoti, la durata non è positiva o i booleani non sono validi. 404 per ID assente.

### 3.5 · Disattivare

**PUT `/api/corsi/{id}/disattiva`** · Solo referente

Usa il corso di 3.3. Le assegnazioni esistenti restano consultabili. Il corso non può essere assegnato di nuovo.

Compila `id = 14`. Nessun corpo.

**200** · Risposta.

```json
{
  "titolo": "Laboratorio Swagger aggiornato",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": "3.50",
  "obbligatorio": true,
  "attivo": false,
  "id": 14
}
```

**Errori** · 404 per ID assente.

### 3.6 · Riattivare con la modifica

**PUT `/api/corsi/{id}`** · Solo referente

Usa ancora lo stesso ID. Riporta `attivo` a true tramite la modifica completa. Non esiste un percorso separato per la riattivazione.

Compila `id = 14`. Incolla nel corpo della richiesta.

```json
{
  "titolo": "Laboratorio Swagger aggiornato",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": 3.5,
  "obbligatorio": true,
  "attivo": true
}
```

**200** · Risposta.

```json
{
  "titolo": "Laboratorio Swagger aggiornato",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": "3.5",
  "obbligatorio": true,
  "attivo": true,
  "id": 14
}
```

**Errori** · 404 per ID assente. 422 per corpo incompleto.

### 3.7 · Eliminare il corso di prova

**DELETE `/api/corsi/{id}`** · Solo referente

Procedi solo sul corso appena creato al punto 3.3 e mai assegnato. Controlla prima il titolo con il GET di dettaglio.

Compila `id = 14`. Nessun corpo.

**204** · Operazione riuscita. La risposta è vuota.

**Errori** · 409 se esiste anche una sola assegnazione, incluse quelle annullate. 404 se il corso manca.

## 4. Assegnazioni

### 4.1 · Elencare tutte le assegnazioni

**GET `/api/assegnazioni-corsi`** · Solo referente

Ordine decrescente per data di assegnazione e poi per ID. Il campo `giorni` è la differenza tra scadenza e oggi. Un valore negativo indica una data passata. Per sapere se il corso è concluso controlla `stato`.

Nessun parametro. Nessun corpo.

**200** · Risposta (primo elemento della lista).

```json
[
  {
    "corso_id": 1,
    "dipendente_id": 3,
    "data_assegnazione": "2026-12-14",
    "data_scadenza": "2026-12-19",
    "id": 1,
    "stato": "ASSEGNATO",
    "data_completamento": null,
    "corso": {
      "titolo": "Sicurezza sul lavoro",
      "descrizione": "Riconoscere i rischi negli ambienti di lavoro.",
      "categoria": "Sicurezza",
      "durata_ore": "1.00",
      "obbligatorio": true,
      "attivo": true,
      "id": 1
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

**Errori** · 422 per stato sconosciuto o intervallo invertito.

| Prova | Valori da inserire insieme | Risultati nella prova |
|---|---|---:|
| Dipendente | `dipendenteId = 3` | 7 |
| Corso | `corsoId = 1` | 3 |
| Categoria | `categoria = Sicurezza` | 9 |
| ASSEGNATO | `stato = ASSEGNATO` | 12 |
| SCADUTO | `stato = SCADUTO` | 6 |
| ANNULLATO | `stato = ANNULLATO` | 6 |
| COMPLETATO | `stato = COMPLETATO` | 18 |
| Scadenze incluse nel periodo | `scadenzaDa = 2026-12-01`, `scadenzaA = 2026-12-31` | 16 |
| Tutti i campi | `dipendenteId = 3`, `corsoId = 1`, `categoria = Sicurezza`, `stato = ASSEGNATO`, `scadenzaDa = 2026-12-01`, `scadenzaA = 2026-12-31` | 1 |

### 4.2 · Elencare le proprie assegnazioni

**GET `/api/assegnazioni-corsi`** · Dipendente

Esci e accedi come Mario. Usa gli stessi filtri del punto 4.1 tranne `dipendenteId`. Controlla che ogni elemento riporti `dipendente_id` uguale a 3.

Nessun parametro. Nessun corpo.

**200** · Risposta (primo elemento della lista).

```json
[
  {
    "corso_id": 1,
    "dipendente_id": 3,
    "data_assegnazione": "2026-12-14",
    "data_scadenza": "2026-12-19",
    "id": 1,
    "stato": "ASSEGNATO",
    "data_completamento": null,
    "corso": {
      "titolo": "Sicurezza sul lavoro",
      "descrizione": "Riconoscere i rischi negli ambienti di lavoro.",
      "categoria": "Sicurezza",
      "durata_ore": "1.00",
      "obbligatorio": true,
      "attivo": true,
      "id": 1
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

**Errori** · 403 anche se indichi il tuo ID in dipendenteId.

### 4.3 · Consultare un’assegnazione

**GET `/api/assegnazioni-corsi/{id}`** · Referente e dipendente

Come Mario puoi leggere questa assegnazione. Il referente può leggere qualsiasi assegnazione.

Compila `id = 1`. Nessun corpo.

**200** · Risposta.

```json
{
  "corso_id": 1,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-14",
  "data_scadenza": "2026-12-19",
  "id": 1,
  "stato": "ASSEGNATO",
  "data_completamento": null,
  "corso": {
    "titolo": "Sicurezza sul lavoro",
    "descrizione": "Riconoscere i rischi negli ambienti di lavoro.",
    "categoria": "Sicurezza",
    "durata_ore": "1.00",
    "obbligatorio": true,
    "attivo": true,
    "id": 1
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

**Errori** · 403 per un altro proprietario. 404 per ID assente.

### 4.4 · Assegnare un corso

**POST `/api/assegnazioni-corsi`** · Solo referente

Torna al referente. Assegna Comunicazione scritta a Mario. Annota l’ID esterno della risposta, diverso da `corso.id` e `dipendente.id`. Lo stato è automatico. Non inviare stato, giorni o data di completamento.

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**201** · Risposta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29",
  "id": 45,
  "stato": "ASSEGNATO",
  "data_completamento": null,
  "corso": {
    "titolo": "Comunicazione scritta",
    "descrizione": "Scrivere email chiare.",
    "categoria": "Comunicazione",
    "durata_ore": "1.00",
    "obbligatorio": false,
    "attivo": true,
    "id": 11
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

**Errori** · 404 per corso o utente assente. 422 per destinatario non dipendente o date invertite. 409 per corso inattivo.

### 4.5 · Prorogare la scadenza

**PUT `/api/assegnazioni-corsi/{id}`** · Solo referente

Usa l’ID restituito in 4.4. Invia tutti e quattro i campi. Un corso scaduto torna assegnato se prorogato a oggi o oltre. Per cambiare corso scegli un corso attivo.

Compila `id = 45`. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2027-01-05"
}
```

**200** · Risposta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2027-01-05",
  "id": 45,
  "stato": "ASSEGNATO",
  "data_completamento": null,
  "corso": {
    "titolo": "Comunicazione scritta",
    "descrizione": "Scrivere email chiare.",
    "categoria": "Comunicazione",
    "durata_ore": "1.00",
    "obbligatorio": false,
    "attivo": true,
    "id": 11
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

**Errori** · 404 per corso o utente assente. 422 per destinatario non dipendente o date invertite. 409 per corso inattivo. 409 anche per assegnazioni finali.

### 4.6 · Annullare

**PUT `/api/assegnazioni-corsi/{id}/annulla`** · Solo referente

Usa la stessa assegnazione di 4.4. Rimane nello storico e viene esclusa dai conteggi statistici.

Compila `id = 45`. Nessun corpo.

**200** · Risposta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2027-01-05",
  "id": 45,
  "stato": "ANNULLATO",
  "data_completamento": null,
  "corso": {
    "titolo": "Comunicazione scritta",
    "descrizione": "Scrivere email chiare.",
    "categoria": "Comunicazione",
    "durata_ore": "1.00",
    "obbligatorio": false,
    "attivo": true,
    "id": 11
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

**Errori** · 404 per ID assente. 409 se già annullata o completata.

### 4.7 · Preparare un’altra assegnazione

**POST `/api/assegnazioni-corsi`** · Solo referente

Crea una seconda assegnazione per il completamento. Salva il nuovo `id`. Non usare quello annullato.

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**201** · Risposta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29",
  "id": 46,
  "stato": "ASSEGNATO",
  "data_completamento": null,
  "corso": {
    "titolo": "Comunicazione scritta",
    "descrizione": "Scrivere email chiare.",
    "categoria": "Comunicazione",
    "durata_ore": "1.00",
    "obbligatorio": false,
    "attivo": true,
    "id": 11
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

**Errori** · 404 per corso o utente assente. 422 per destinatario non dipendente o date invertite. 409 per corso inattivo.

### 4.8 · Completare il corso

**PUT `/api/assegnazioni-corsi/{id}/completa`** · Dipendente proprietario

Esci e accedi come Mario. Usa l’ID di 4.7. Il server imposta la data odierna. Anche uno scaduto è completabile.

Compila `id = 46`. Nessun corpo.

**200** · Risposta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29",
  "id": 46,
  "stato": "COMPLETATO",
  "data_completamento": "2026-12-15",
  "corso": {
    "titolo": "Comunicazione scritta",
    "descrizione": "Scrivere email chiare.",
    "categoria": "Comunicazione",
    "durata_ore": "1.00",
    "obbligatorio": false,
    "attivo": true,
    "id": 11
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

**Errori** · 403 per referente o altro dipendente. 404 per ID assente. 409 per corso non ancora iniziato, completato o annullato.

## 5. Statistiche

### 5.1 · Consultare il riepilogo

**GET `/api/statistiche/academy`** · Solo referente

Accedi di nuovo come referente. Il raggruppamento usa mese della data di assegnazione e categoria corrente del corso. Sono inclusi i completamenti successivi e gli scaduti. Gli annullati sono esclusi.

Nessun parametro. Nessun corpo.

**200** · Risposta (primo elemento della lista).

```json
[
  {
    "mese": "2026-12",
    "categoria": "Comunicazione",
    "numeroAssegnazioni": 4,
    "numeroCompletamenti": 1,
    "percentualeCompletamento": 25.0
  }
]
```

**Errori** · 403 per dipendenti. 422 per mese non valido, data non valida o periodo invertito.

| Prova | Valori da inserire insieme | Risultati nella prova |
|---|---|---:|
| Mese | `mese = 2026-12` | 5 |
| Categoria | `categoria = Sicurezza` | 5 |
| Dipendente | `dipendenteId = 3` | 7 |
| Periodo inclusivo | `dataDa = 2026-12-01`, `dataA = 2026-12-31` | 5 |
| Combinazione | `mese = 2026-12`, `categoria = Comunicazione`, `dipendenteId = 3`, `dataDa = 2026-12-01`, `dataA = 2026-12-31` | 1 |

### 5.2 · Controllare il calcolo

Ripeti la combinazione dell’ultima riga dopo i punti 4.4–4.8. I filtri si applicano contemporaneamente. Il periodo riguarda la data di assegnazione, non la scadenza.

```json
[
  {
    "mese": "2026-12",
    "categoria": "Comunicazione",
    "numeroAssegnazioni": 1,
    "numeroCompletamenti": 1,
    "percentualeCompletamento": 100.0
  }
]
```

Il gruppo contiene un completamento su una sola assegnazione valida. Calcola 1 ÷ 1 × 100 = **100,00%**. La prima assegnazione annullata non aumenta il denominatore. Arrotonda a due decimali. Per il totale dividi la somma dei completamenti per la somma delle assegnazioni valide. Se non ci sono gruppi il server restituisce 200 con `[]`.

Prova il caso vuoto con il solo campo `mese = 1900-01`.

## 6. Test negativi

**Prova delle password.** Usa il corpo del punto 1.6 senza sessione per `POST /api/utenti/signup`, oppure quello di 1.5 come referente per `POST /api/utenti/register`. Sostituisci solo la password e scegli una nuova email per ogni prova di creazione riuscita. Ogni 201 crea un utente.

| Password di prova | HTTP atteso | Motivo |
|---|---|---|
| `Mario123` | 201 | Maiuscola e numero |
| `Marioabc!` | 201 | Maiuscola e simbolo |
| `Mario123!` | 201 | Maiuscola, numero e simbolo |
| `mario123` | 422 | Manca una maiuscola |
| `Marioabc` | 422 | Manca un numero o un carattere speciale |
| `Mario1` | 422 | Meno di 8 caratteri |

Prima di provare gli errori di stato, verifica come Mario con GET /api/assegnazioni-corsi/{id} che la 4 sia COMPLETATO e la 5 ANNULLATO. Se i dati sono cambiati, scegli due tue assegnazioni negli stessi stati.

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

Ogni prova riporta il messaggio effettivo del campo `detail`. Controlla il profilo con `GET /api/utenti/me` prima di cambiare gruppo. Le richieste di modifica vietate usano dati altrimenti validi per isolare il controllo dei permessi.

### 6.1 · Password errata

**POST `/api/utenti/login`** · Senza sessione

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "email": "academy@example.com",
  "password": "Errata123!"
}
```

**401** · `Credenziali non valide`

La password non corrisponde al profilo.

### 6.2 · Accesso anonimo

**GET `/api/utenti/me`** · Senza sessione

Nessun parametro. Nessun corpo.

**401** · `Sessione scaduta o non valida`

Il login fallito non emette token. In Authorize verifica di non avere un Bearer precedente.

### 6.3 · Email duplicata

**POST `/api/utenti/register`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "nome": "Giulia",
  "cognome": "Prova",
  "email": "mario.rossi@example.com",
  "password": "DemoSwagger123!",
  "ruolo": "DIPENDENTE"
}
```

**409** · `Email già registrata`

L’indirizzo è già associato a Mario Rossi.

### 6.4 · Corso senza titolo

**POST `/api/corsi`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

**422** · `Valore mancante o non valido per titolo`

Il campo è obbligatorio.

### 6.5 · Corso senza categoria

**POST `/api/corsi`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "titolo": "Laboratorio Swagger",
  "descrizione": "Prova delle API aziendali.",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

**422** · `Valore mancante o non valido per categoria`

Il campo è obbligatorio.

### 6.6 · Durata negativa

**POST `/api/corsi`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "titolo": "Laboratorio Swagger",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": -1,
  "obbligatorio": false,
  "attivo": true
}
```

**422** · `Valore mancante o non valido per durata_ore`

La durata deve essere maggiore di zero.

### 6.7 · Durata pari a zero

**POST `/api/corsi`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "titolo": "Laboratorio Swagger",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": 0,
  "obbligatorio": false,
  "attivo": true
}
```

**422** · `Valore mancante o non valido per durata_ore`

La durata deve essere maggiore di zero.

### 6.8 · Corso disattivato

**POST `/api/assegnazioni-corsi`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 12,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**409** · `Il corso selezionato non è attivo`

Archivio digitale, ID 12, non accetta nuove assegnazioni.

### 6.9 · Dipendente inesistente

**POST `/api/assegnazioni-corsi`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 11,
  "dipendente_id": 2147483647,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**404** · `Risorsa non trovata`

Il destinatario indicato non esiste.

### 6.10 · Corso inesistente

**POST `/api/assegnazioni-corsi`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 2147483647,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**404** · `Risorsa non trovata`

Il corso indicato non esiste.

### 6.11 · Scadenza anticipata

**POST `/api/assegnazioni-corsi`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-14"
}
```

**422** · `La data di scadenza non può precedere la data di assegnazione`

La scadenza precede la data iniziale.

**Preparazione per 6.11.** Come referente crea un corso dedicato con POST /api/corsi e questo corpo.

```json
{
  "titolo": "Laboratorio Swagger",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

Prendi il suo id e sostituiscilo a corso_id qui sotto. Esegui POST /api/assegnazioni-corsi e verifica il 201 prima di procedere.

```json
{
  "corso_id": 15,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

### 6.12 · Eliminazione con storico

**DELETE `/api/corsi/15`** · Referente · accedi con 1.1

Compila `id = 15`. Nessun corpo.

**409** · `Dati in conflitto con un record esistente`

Usa esclusivamente l’ID del corso di prova appena assegnato. Il vincolo di chiave esterna protegge lo storico.

### 6.13 · Destinatario referente

**POST `/api/assegnazioni-corsi`** · Referente · accedi con 1.1

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 11,
  "dipendente_id": 1,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**422** · `Seleziona un dipendente`

Elena è un referente, non un dipendente.

### 6.14 · Mese non valido

**GET `/api/statistiche/academy`** · Referente · accedi con 1.1

Compila `mese = 2026-13`. Lascia vuoti gli altri filtri. Nessun corpo.

**422** · `Valore mancante o non valido per mese`

Il mese deve essere compreso fra 01 e 12.

### 6.15 · Intervallo invertito

**GET `/api/statistiche/academy`** · Referente · accedi con 1.1

Compila `dataDa = 2026-12-31`, `dataA = 2026-12-01`. Lascia vuoti gli altri filtri. Nessun corpo.

**422** · `Intervallo di date non valido`

La data iniziale supera la data finale.

### 6.16 · Completamento ripetuto

**PUT `/api/assegnazioni-corsi/4/completa`** · Mario · esci dal referente e accedi con 1.2

Compila `id = 4`. Nessun corpo.

**409** · `Assegnazione già completata o annullata`

L’assegnazione di Mario è già completata.

### 6.17 · Completamento dopo annullamento

**PUT `/api/assegnazioni-corsi/5/completa`** · Mario · esci dal referente e accedi con 1.2

Compila `id = 5`. Nessun corpo.

**409** · `Assegnazione già completata o annullata`

ANNULLATO è uno stato finale.

### 6.18 · Lettura di dati altrui

**GET `/api/assegnazioni-corsi/8`** · Mario · esci dal referente e accedi con 1.2

Compila `id = 8`. Nessun corpo.

**403** · `Operazione non autorizzata`

L’assegnazione appartiene a Lucia.

### 6.19 · Completamento per conto di altri

**PUT `/api/assegnazioni-corsi/8/completa`** · Mario · esci dal referente e accedi con 1.2

Compila `id = 8`. Nessun corpo.

**403** · `Operazione non autorizzata`

Solo Lucia può completare questa assegnazione.

### 6.20 · Creazione corso da dipendente

**POST `/api/corsi`** · Mario · esci dal referente e accedi con 1.2

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "titolo": "Laboratorio Swagger",
  "descrizione": "Prova delle API aziendali.",
  "categoria": "Laboratorio API",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

**403** · `Operazione non autorizzata`

Il catalogo è gestito dai referenti.

### 6.21 · Creazione assegnazione da dipendente

**POST `/api/assegnazioni-corsi`** · Mario · esci dal referente e accedi con 1.2

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 11,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**403** · `Operazione non autorizzata`

Anche l’autoassegnazione è vietata.

### 6.22 · Accesso alle statistiche

**GET `/api/statistiche/academy`** · Mario · esci dal referente e accedi con 1.2

Nessun parametro. Nessun corpo.

**403** · `Operazione non autorizzata`

Il riepilogo aziendale è riservato ai referenti.

### 6.23 · Filtro dipendente riservato

**GET `/api/assegnazioni-corsi`** · Mario · esci dal referente e accedi con 1.2

Compila `dipendenteId = 3`. Lascia vuoti gli altri filtri. Nessun corpo.

**403** · `Operazione non autorizzata`

Il server ricava autonomamente il proprietario dalla sessione.

## Dimostrazione pratica durante l'esame

Parti senza Bearer in Authorize. Ogni passo indica cosa compilare dopo **Try it out**. Premi **Execute** una sola volta e controlla il codice prima di proseguire. Conserva due numeri su un foglio.

- **C** è il campo `id` della risposta al passo 4, cioè il corso.
- **A** è il campo `id` al livello principale della risposta al passo 6, cioè l'assegnazione.

I numeri mostrati sotto sono quelli ricevuti durante il collaudo. Sostituiscili con i tuoi nei punti indicati. Mario ha ID **3**. Se ripeti la dimostrazione cambia la categoria in entrambi i corpi del corso e nel filtro finale per isolare la nuova prova.

### 1. Accedi come referente

**POST `/api/utenti/login`**

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "email": "academy@example.com",
  "password": "Academy123!"
}
```

**200** · Verifica user.ruolo REFERENTE_ACADEMY. Salva il refresh e inserisci access_token in Authorize.

### 2. Individua Mario

**GET `/api/dipendenti`**

Nessun parametro. Nessun corpo.

**200** · Cerca mario.rossi@example.com e controlla che il suo ID sia 3.

### 3. Visualizza il catalogo

**GET `/api/corsi`**

Nessun parametro. Nessun corpo.

**200** · Controlla i corsi già presenti.

### 4. Crea un corso

**POST `/api/corsi`**

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "titolo": "Presentare un progetto",
  "descrizione": "Preparare una presentazione per la commissione.",
  "categoria": "Esame ITS 15 dicembre",
  "durata_ore": 2,
  "obbligatorio": false,
  "attivo": true
}
```

**201** · Annota il nuovo campo id come **C**.

### 5. Modifica il corso · usa C nel percorso

**PUT `/api/corsi/{id}`**

Compila `id = 16`. Incolla nel corpo della richiesta.

```json
{
  "titolo": "Presentare un progetto con esempi",
  "descrizione": "Preparare una presentazione per la commissione.",
  "categoria": "Esame ITS 15 dicembre",
  "durata_ore": 3,
  "obbligatorio": true,
  "attivo": true
}
```

**200** · Controlla la durata di 3 ore e l’obbligatorietà.

### 6. Assegna a Mario · usa C in corso_id

**POST `/api/assegnazioni-corsi`**

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "corso_id": 16,
  "dipendente_id": 3,
  "data_assegnazione": "2026-12-15",
  "data_scadenza": "2026-12-29"
}
```

**201** · Annota come **A** il campo id esterno. Controlla dipendente_id = 3 e stato ASSEGNATO.

### 7. Controlla l’assegnazione · usa C in corsoId

**GET `/api/assegnazioni-corsi`**

Compila `corsoId = 16`, `dipendenteId = 3`. Lascia vuoti gli altri filtri. Nessun corpo.

**200** · Cerca la riga con id uguale ad A.

### 8. Verifica il blocco · usa C nel percorso

**DELETE `/api/corsi/{id}`**

Compila `id = 16`. Nessun corpo.

**409** · Esegui solo dopo avere trovato la riga al passo 7. Il server rifiuta l’eliminazione per le assegnazioni collegate.

### 9. Esci dal profilo referente

**POST `/api/utenti/logout`**

Nessun parametro. Sostituisci il segnaposto, esegui e rimuovi anche il Bearer da Authorize.

```json
{
  "refresh_token": "INCOLLA_IL_REFRESH_CORRENTE"
}
```

**204** · Risposta vuota.

### 10. Accedi come Mario

**POST `/api/utenti/login`**

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "email": "mario.rossi@example.com",
  "password": "Dipendente123!"
}
```

**200** · Verifica user.ruolo DIPENDENTE e user.id 3. Salva il refresh e inserisci access_token in Authorize.

### 11. Trova il nuovo corso · usa C in corsoId

**GET `/api/assegnazioni-corsi`**

Compila `corsoId = 16`. Lascia vuoti gli altri filtri. Nessun corpo.

**200** · Lascia vuoto dipendenteId. Verifica che il campo id esterno sia A.

### 12. Completa il corso · usa A nel percorso

**PUT `/api/assegnazioni-corsi/{id}/completa`**

Compila `id = 48`. Nessun corpo.

**200** · Controlla stato COMPLETATO e data_completamento uguale a oggi.

### 13. Prova una risorsa riservata

**GET `/api/statistiche/academy`**

Nessun parametro. Nessun corpo.

**403** · Mario non può consultare le statistiche aziendali.

### 14. Esci dal profilo dipendente

**POST `/api/utenti/logout`**

Nessun parametro. Sostituisci il segnaposto, esegui e rimuovi anche il Bearer da Authorize.

```json
{
  "refresh_token": "INCOLLA_IL_REFRESH_CORRENTE"
}
```

**204** · Risposta vuota.

### 15. Rientra come referente

**POST `/api/utenti/login`**

Nessun parametro. Incolla nel corpo della richiesta.

```json
{
  "email": "academy@example.com",
  "password": "Academy123!"
}
```

**200** · Controlla il profilo di Elena Villa. Salva il refresh e inserisci access_token in Authorize.

### 16. Controlla le statistiche aggiornate

**GET `/api/statistiche/academy`**

Compila `mese = 2026-12`, `categoria = Esame ITS 15 dicembre`, `dipendenteId = 3`. Lascia vuoti gli altri filtri. Nessun corpo.

**200** · Con una sola prova nella categoria trovi un completamento su un’assegnazione valida, pari al 100%.

```json
[
  {
    "mese": "2026-12",
    "categoria": "Esame ITS 15 dicembre",
    "numeroAssegnazioni": 1,
    "numeroCompletamenti": 1,
    "percentualeCompletamento": 100.0
  }
]
```

### 17. Disattiva il corso · usa C nel percorso

**PUT `/api/corsi/{id}/disattiva`**

Compila `id = 16`. Nessun corpo.

**200** · Controlla che attivo sia false. Il completamento rimane nello storico.
