$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
 if (!(Test-Path backend\.venv\Scripts\python.exe)) { python -m venv backend\.venv }
 & .\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
 if ($LASTEXITCODE) {throw 'Installazione Python fallita'}
 npm.cmd --prefix frontend install
 if ($LASTEXITCODE) {throw 'Installazione npm fallita'}
} finally {Pop-Location}