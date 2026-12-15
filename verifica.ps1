$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    npm.cmd --prefix frontend run build
    if ($LASTEXITCODE) {throw 'Build frontend non riuscita'}
    Set-Location backend
    $python='.\.venv\Scripts\python.exe'
    if (!(Test-Path .env)) {throw 'Configurare backend/.env come indicato nel README'}
    if (Select-String -Path .env -Pattern '^POSTGRES_PASSWORD=.+' -Quiet) {
        & $python -m scripts.setup_db
        if ($LASTEXITCODE) {throw 'Creazione database fallita'}
    }
    & $python -m alembic upgrade head
    if ($LASTEXITCODE) {throw 'Migrazione non riuscita'}
    & $python -m scripts.seed
    if ($LASTEXITCODE) {throw 'Seed non riuscito'}
    & $python -m pytest -q
    if ($LASTEXITCODE) {throw 'Test backend non riusciti'}
    Set-Location ../frontend
    npm.cmd test
    if ($LASTEXITCODE) {throw 'Test Playwright non riusciti'}
} finally {Pop-Location}