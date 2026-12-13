param(
    [switch]$Seed
)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$frontend = Join-Path $root 'frontend'
$venvPython = Join-Path $root '.venv\Scripts\python.exe'
$pythonPath = if (Test-Path -LiteralPath $venvPython) { $venvPython } else { (Get-Command python -ErrorAction Stop).Source }
$npmCommand = Get-Command npm.cmd -ErrorAction Stop

if (-not (Test-Path (Join-Path $frontend 'node_modules'))) {
    throw "No se encontraron las dependencias del frontend. Ejecute 'npm ci' desde '$frontend' y vuelva a intentarlo."
}

if (-not $env:TRAZACLARA_TOKEN) {
    $generatedToken = & $pythonPath -c "import secrets; print(secrets.token_urlsafe(32))"
    if ($LASTEXITCODE -ne 0 -or -not $generatedToken) {
        throw 'No fue posible generar el token local con Python.'
    }
    $env:TRAZACLARA_TOKEN = $generatedToken.Trim()
}

if ($env:TRAZACLARA_TOKEN.Length -lt 32) {
    throw 'TRAZACLARA_TOKEN debe tener al menos 32 caracteres.'
}

$seedArgument = if ($Seed) { ' --seed' } else { '' }
$backendCommand = "/k `"$pythonPath`" -B server.py$seedArgument"
$frontendCommand = '/k npm run dev -- --strictPort'

Start-Process -FilePath $env:ComSpec -ArgumentList $backendCommand -WorkingDirectory $root
Start-Process -FilePath $env:ComSpec -ArgumentList $frontendCommand -WorkingDirectory $frontend

Write-Host 'TrazaClara Research está iniciando:'
Write-Host '  Frontend: http://127.0.0.1:5173'
Write-Host '  Backend:  http://127.0.0.1:8765'
Write-Host '  Usuario:  investigador'
Write-Host "  Token:    $env:TRAZACLARA_TOKEN"
Write-Host 'Cierre las ventanas de consola del backend y frontend para detenerlos.'
