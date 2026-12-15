$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    foreach ($tool in 'python.exe','node.exe','npm.cmd') {
        Get-Command $tool -ErrorAction Stop | Out-Null
        & $tool --version
        if ($LASTEXITCODE) {throw "Controllare $tool"}
    }
    if (!(Get-Service -Name 'postgresql*' | Where-Object Status -eq Running)) {
        throw 'Avviare il servizio PostgreSQL locale.'
    }
    $python = Join-Path $PSScriptRoot 'backend\.venv\Scripts\python.exe'
    if (!(Test-Path $python)) {
        python.exe -m venv backend\.venv
        if ($LASTEXITCODE) {throw 'Creazione ambiente Python fallita'}
    }
    & $python -m pip install --disable-pip-version-check -r backend/requirements.txt
    if ($LASTEXITCODE) {throw 'Installazione Python fallita'}
    & $python -m pip check
    if ($LASTEXITCODE) {throw 'Dipendenze Python incompatibili'}
    Set-Location backend
    & $python -m scripts.setup_db
    if ($LASTEXITCODE) {throw 'Configurazione PostgreSQL incompleta'}
    & $python -m scripts.check_db
    if ($LASTEXITCODE) {throw 'Database non raggiungibile'}
    & $python -m alembic upgrade head
    if ($LASTEXITCODE) {throw 'Migrazione fallita'}
    & $python -m scripts.seed
    if ($LASTEXITCODE) {throw 'Seed fallito'}
    Set-Location ../frontend
    npm.cmd install --no-audit --no-fund --fetch-retries=1
    if ($LASTEXITCODE) {throw 'Installazione npm fallita. Controllare la connessione.'}
    npm.cmd run build
    if ($LASTEXITCODE) {throw 'Build del frontend fallita'}
    Write-Host 'Configurazione completata. Avviare start.bat'
} finally {Pop-Location}