param([switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$back = Join-Path $PSScriptRoot 'backend'
$front = Join-Path $PSScriptRoot 'frontend'
$python = Join-Path $back '.venv\Scripts\python.exe'
$run = Join-Path $PSScriptRoot '.run'
$web = 'http://localhost:5173'
$api = 'http://127.0.0.1:8000'
New-Item -Path $run -ItemType Directory -Force | Out-Null

function Test-AcademyPort([int]$port) {
    return [bool]([Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners() |
        Where-Object Port -eq $port)
}
function Test-AcademyResponse($name) {
    try {
        if ($name -eq 'backend') {
            $spec = Invoke-RestMethod "$api/openapi.json" -TimeoutSec 2
            return ($spec.info.title -eq 'Academy aziendale' -and $null -ne $spec.paths.'/api/utenti/login')
        }
        $r = Invoke-WebRequest $web -UseBasicParsing -TimeoutSec 2
        return ($r.Content -match '<title>Academy aziendale</title>')
    } catch {return $false}
}
function Save-AcademyProcess($name,$process) {
    @{id=$process.Id; ticks=$process.StartTime.ToUniversalTime().Ticks.ToString(); path=$process.Path} |
        ConvertTo-Json | Set-Content -Encoding UTF8 -LiteralPath "$run\$name.json"
}
function Start-AcademyService($name,$port,$exe,$arguments,$dir) {
    if (Test-AcademyPort $port) {
        if (Test-AcademyResponse $name) {
            Write-Host "$name gia disponibile sulla porta $port"
            return
        }
        throw "Porta $port occupata da un altro servizio."
    }
    $pidFile = "$run\backend.pid"
    if ($name -eq 'backend' -and (Test-Path $pidFile)) {Remove-Item -LiteralPath $pidFile}
    $process = Start-Process -FilePath $exe -WorkingDirectory $dir -ArgumentList $arguments -WindowStyle Hidden -PassThru -RedirectStandardOutput "$run\$name.log" -RedirectStandardError "$run\$name.err.log"
    $recorded = $false
    for ($i=0; $i -lt 100; $i++) {
        Start-Sleep -Milliseconds 300
        if ($process.HasExited) {break}
        if (!$recorded) {
            $actual = $process
            if ($name -eq 'backend') {
                if (!(Test-Path $pidFile)) {continue}
                $number = Get-Content -LiteralPath $pidFile -Raw
                if (!$number) {continue}
                $actual = Get-Process -Id ([int]$number)
            }
            Save-AcademyProcess $name $actual
            $recorded = $true
        }
        if (Test-AcademyResponse $name) {Write-Host "$name pronto"; return}
    }
    throw "Avvio $name fallito. Controllare $run\$name.err.log e $run\$name.log"
}

if (!(Get-Service -Name 'postgresql*' | Where-Object Status -eq Running)) {throw 'Avviare PostgreSQL'}
if (!(Test-Path $python)) {throw 'Ambiente Python mancante. Eseguire setup.ps1'}
Push-Location $back
try {
    & $python -m scripts.check_db
    if ($LASTEXITCODE) {throw 'Controllare backend/.env ed eseguire setup.ps1'}
} finally {Pop-Location}
if (!(Test-Path "$front\node_modules\vite\bin\vite.js")) {throw 'Vite mancante. Eseguire setup.ps1'}
$node = (Get-Command node.exe).Source
Start-AcademyService 'backend' 8000 $python '-m scripts.serve' $back
Start-AcademyService 'frontend' 5173 $node 'node_modules/vite/bin/vite.js --port 5173 --strictPort' $front
Write-Host "Academy $web - Swagger http://localhost:8000/docs"
if (!$NoBrowser) {Start-Process -FilePath $web}
