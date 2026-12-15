"""Registro dei rinnovi JWT."""
from alembic import op

revision = "002"
down_revision = "001"


def upgrade():
    op.execute("""CREATE TABLE refresh_tokens (
        id SERIAL PRIMARY KEY,
        utente_id INTEGER NOT NULL REFERENCES utenti(id) ON DELETE RESTRICT,
        jti VARCHAR(32) NOT NULL UNIQUE,
        created_at TIMESTAMPTZ NOT NULL,
        expires_at TIMESTAMPTZ NOT NULL,
        revoked_at TIMESTAMPTZ,
        replaced_by INTEGER UNIQUE REFERENCES refresh_tokens(id))""")
    for key in ("utente_id", "expires_at"):
        op.create_index("ix_refresh_tokens_" + key, "refresh_tokens", [key])


def downgrade():
    op.drop_table("refresh_tokens")
