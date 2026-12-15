Usare PowerShell e UTF-8. Separare router, service e repository. Test solo su academy_test. Mai registrare segreti. Aggiornare checklist e documentazione dopo le verifiche.

Autenticazione tramite HTTPBearer, chiavi distinte e refresh monouso. Mantenere la rotazione atomica e il ruolo letto da PostgreSQL. Rigenerare openapi.json da app.openapi() e allineare la raccolta Postman dopo modifiche al contratto.

In backend/app le funzioni dei sei APIRouter in routes/ fungono da controller. Registrarle in main.py sotto /api. Tenere DTO in schemas/, regole in services/ e query in repositories/. Registrare i modelli in models/__init__.py per Alembic. Centralizzare identità, ruoli e proprietà in dependencies.py. Conservare il punto di ingresso app.main:app. Verificare anche tests/test_structure.py.
