$ErrorActionPreference = 'Stop'
foreach ($name in 'frontend','backend') {
    $file = Join-Path $PSScriptRoot ".run\$name.json"
    if (!(Test-Path -LiteralPath $file)) {continue}
    $saved = Get-Content -LiteralPath $file -Raw | ConvertFrom-Json
    $process = Get-Process -Id $saved.id -ErrorAction SilentlyContinue
    $expected = if ($name -eq 'backend') {'python'} else {'node'}
    if ($process -and $process.ProcessName -eq $expected -and
        $process.StartTime.ToUniversalTime().Ticks.ToString() -eq $saved.ticks -and
        $process.Path -eq $saved.path) {
        Stop-Process -InputObject $process -Force
        Write-Host "Arrestato $name"
    }
    Remove-Item -LiteralPath $file
}