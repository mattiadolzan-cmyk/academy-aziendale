# Persistenza
La revisione 001 in backend/alembic/versions definisce utenti, corsi_academy e assegnazioni_corsi. Il diagramma completo è nel README. Le email sono normalizzate in minuscolo e univoche. Il database controlla durata positiva, ordine delle date e presenza della data di completamento se e solo se lo stato è COMPLETATO. Le due chiavi esterne con RESTRICT proteggono lo storico. Ci sono indici su categoria, chiavi esterne, stato, assegnazione e scadenza.

La sessione SQLAlchemy esegue commit sulle scritture e rollback su errore. Le transizioni bloccano la riga in modifica. Il service verifica ruolo del destinatario e attività del corso. Un corso disattivato resta consultabile e completabile. Si può prorogare la sua assegnazione esistente, senza trasferirla a un altro dipendente.

|Stato|Modifiche consentite|
|---|---|
|ASSEGNATO|Modifica, scadenza, completamento dalla data iniziale, annullamento|
|SCADUTO|Modifica, proroga ad ASSEGNATO, completamento tardivo, annullamento|
|COMPLETATO|Nessuna|
|ANNULLATO|Nessuna|

Lo stato memorizzato delle righe aperte rappresenta l’ultima scrittura. Il service ricalcola SCADUTO solo quando la scadenza precede oggi. Filtri di stato e risposte usano il valore effettivo. Il report per mese di assegnazione e categoria corrente del corso conta i completamenti anche successivi e comprende gli scaduti. Esclude gli annullati prima del raggruppamento. La percentuale complessiva divide la somma dei completamenti per la somma delle assegnazioni valide. I filtri su mese e intervallo si intersecano.

academy_test è separato da academy. APP_ENV=test sostituisce il nome del database prima di creare il motore. Pytest usa transazioni esterne con rollback. Playwright aggiunge dati nel solo database di test.

La revisione 002 aggiunge refresh_tokens con FK utenti, jti univoco, date UTC, revoca e collegamento univoco al successore. Il rinnovo blocca la riga fino al commit. Il JWT non viene salvato. Vedi [schema](../DOCUMENTAZIONE_PROGETTO.md#cap-11).

## Metadati e modelli

app/models/base.py definisce Base. Importando app.models, Alembic registra User, Course, Assignment e RefreshToken dai rispettivi moduli. La revisione 002 resta la testa della catena. Il confronto con academy_test tramite alembic check non ha rilevato variazioni. repositories/common.py gestisce letture per chiave e scritture semplici. La rotazione usa repositories/refresh_token.py con conferma nel servizio auth.

Su Render usare il collegamento interno nella stessa regione e una base dedicata. Il seed è opzionale, protetto da un blocco transazionale e disattivato per impostazione iniziale. Vedi [procedura cloud](../DEPLOY.md).
