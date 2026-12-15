from alembic import op

revision = "001"
down_revision = None

def upgrade():
    op.execute("CREATE TYPE ruolo AS ENUM ('DIPENDENTE','REFERENTE_ACADEMY')")
    op.execute("CREATE TYPE stato AS ENUM ('ASSEGNATO','COMPLETATO','SCADUTO','ANNULLATO')")
    op.execute("""CREATE TABLE utenti (
        id SERIAL PRIMARY KEY, nome VARCHAR(100) NOT NULL, cognome VARCHAR(100) NOT NULL,
        email VARCHAR(255) UNIQUE NOT NULL CHECK(email=lower(trim(email))),
        password_hash VARCHAR(255) NOT NULL, ruolo ruolo NOT NULL)""")
    op.execute("""CREATE TABLE corsi_academy (
        id SERIAL PRIMARY KEY, titolo VARCHAR(255) NOT NULL, descrizione TEXT,
        categoria VARCHAR(100) NOT NULL, durata_ore NUMERIC(6,2) NOT NULL CHECK(durata_ore>0),
        obbligatorio BOOLEAN NOT NULL DEFAULT false, attivo BOOLEAN NOT NULL DEFAULT true)""")
    op.execute("""CREATE TABLE assegnazioni_corsi (
        id SERIAL PRIMARY KEY, corso_id INTEGER NOT NULL REFERENCES corsi_academy ON DELETE RESTRICT,
        dipendente_id INTEGER NOT NULL REFERENCES utenti ON DELETE RESTRICT,
        data_assegnazione DATE NOT NULL, data_scadenza DATE NOT NULL, stato stato NOT NULL,
        data_completamento DATE, CHECK(data_scadenza>=data_assegnazione),
        CHECK(data_completamento>=data_assegnazione),
        CHECK((stato='COMPLETATO')=(data_completamento IS NOT NULL)))""")
    op.create_index("ix_corsi_academy_categoria","corsi_academy",["categoria"])
    for key in ("corso_id","dipendente_id","data_assegnazione","data_scadenza","stato"):
        op.create_index("ix_assegnazioni_corsi_"+key,"assegnazioni_corsi",[key])

def downgrade():
    for table in ("assegnazioni_corsi","corsi_academy","utenti"):
        op.drop_table(table)
    op.execute("DROP TYPE stato")
    op.execute("DROP TYPE ruolo")