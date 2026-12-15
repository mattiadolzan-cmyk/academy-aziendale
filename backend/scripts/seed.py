import os
from datetime import date, timedelta
from sqlalchemy import select, text
from app import config
from app.database import Session
from app.models import User, Course, Assignment, EMP, ADMIN
from app.auth.password import hasher, validate_password
from app.services.assignment import state

names = ["Elena Villa","Paolo Serra","Mario Rossi","Lucia Bianchi","Anna Conti",
         "Marco Riva","Sara Costa","Luca Greco"]
courses = [
    ("Sicurezza sul lavoro","Sicurezza","Riconoscere i rischi negli ambienti di lavoro."),
    ("Microsoft Excel","Informatica","Creare tabelle pivot e report mensili."),
    ("Comunicazione efficace","Comunicazione","Praticare l’ascolto attivo nelle riunioni."),
    ("GDPR e protezione dei dati","Privacy","Gestire i dati personali dei clienti."),
    ("Gestione dei progetti","Organizzazione","Pianificare attività e responsabilità."),
    ("Primo soccorso","Sicurezza","Conoscere il piano aziendale di emergenza."),
    ("Lavoro di squadra","Comunicazione","Dare e ricevere feedback."),
    ("Gestione del tempo","Organizzazione","Stabilire priorità settimanali."),
    ("Sistemi informativi","Informatica","Orientarsi tra gli strumenti aziendali."),
    ("Formazione tecnica","Tecnologia","Leggere la documentazione tecnica."),
    ("Comunicazione scritta","Comunicazione","Scrivere email chiare."),
    ("Archivio digitale","Privacy","Organizzare i documenti interni.")]

def academy_password():
    if config.env != "production":
        return "Academy123!"
    secret = os.environ.get("DEMO_ACADEMY_PASSWORD", "")
    try:
        if not 16 <= len(secret.strip()) <= 512 or len(secret) > 512:
            raise ValueError
        return validate_password(secret)
    except ValueError:
        raise RuntimeError(
            "DEMO_ACADEMY_PASSWORD obbligatoria per il seed online. "
            "Usare 16–512 caratteri, una maiuscola e un numero o simbolo."
        ) from None


def seed(db):
    # Serializza due inizializzazioni simultanee fino alla fine della transazione.
    db.execute(text("SELECT pg_advisory_xact_lock(2527001)"))
    if any(db.scalar(select(model.id).limit(1)) is not None for model in (User,Course)):
        print("Archivio non vuoto, nessuna modifica")
        return
    admin_password = academy_password()
    people, catalog = [], []
    for i, full in enumerate(names):
        first,last = full.split()
        email = (full.lower().replace(" ",".") if i else "academy")+"@example.com"
        people.append(User(nome=first,cognome=last,email=email,ruolo=ADMIN if i<2 else EMP,
            password_hash=hasher.hash(admin_password if i<2 else "Dipendente123!")))
    for i,(title,category,description) in enumerate(courses):
        catalog.append(Course(titolo=title,categoria=category,descrizione=description,
                              durata_ore=1+i%5,attivo=i!=11,obbligatorio=i%3==0))
    db.add_all(people+catalog)
    today = date.today()
    for i,user in enumerate(people[2:]):
        for j,offset in enumerate([4,13,-8,-22,-48,-65,-92]):
            start = today-timedelta(days=[1,6,26,45,63,80,110][j]+i)
            row = Assignment(dipendente=user,corso=catalog[(i+j)%10],data_assegnazione=start,
                             data_scadenza=today+timedelta(days=offset+i))
            if j in (3,5,6):
                row.stato = "COMPLETATO"
                row.data_completamento = start+timedelta(days=8)
            elif j==4:
                row.stato = "ANNULLATO"
            else:
                row.stato = state(row)
            db.add(row)

if __name__ == "__main__":
    if config.env not in ("development","test") and not config.seed_demo:
        raise SystemExit("Seed riservato alla demo")
    with Session.begin() as session:
        seed(session)