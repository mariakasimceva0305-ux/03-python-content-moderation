$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$baseUrl = "http://localhost:8000"

Write-Host "=== START PROJECT 03 ==="
Write-Host "Starting server in a separate window..."

$startCommand = @"
cd '$PSScriptRoot'
if (-not (Test-Path '.venv\Scripts\python.exe')) { py -m venv .venv }
& '.\.venv\Scripts\python.exe' -m pip install --upgrade pip >`$null
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
& '.\.venv\Scripts\python.exe' -m uvicorn app.main:app --host 0.0.0.0 --port 8000
"@

Start-Process powershell -ArgumentList @("-NoExit", "-Command", $startCommand)

Write-Host "Waiting for server (up to 90 seconds)..."
$isUp = $false
for ($i = 1; $i -le 45; $i++) {
    try {
        $null = Invoke-RestMethod -Method Get -Uri "$baseUrl/health" -TimeoutSec 2
        $isUp = $true
        break
    } catch {
        Start-Sleep -Seconds 2
    }
}
if (-not $isUp) {
    throw "Server did not start in time. Check the second PowerShell window for errors."
}

function Show-Step($title) {
    Write-Host ""
    Write-Host "=== $title ===" -ForegroundColor Cyan
}

try {
    Show-Step "1) GET /health"
    $health = Invoke-RestMethod -Method Get -Uri "$baseUrl/health"
    $health | ConvertTo-Json -Depth 10
    Start-Sleep -Seconds 2

    Show-Step "2) Open docs in browser (/docs)"
    Start-Process "$baseUrl/docs"
    Write-Host "Opened: $baseUrl/docs"
    Start-Sleep -Seconds 2

    Show-Step "3) GET /api/v1/moderation/engines"
    $engines = Invoke-RestMethod -Method Get -Uri "$baseUrl/api/v1/moderation/engines"
    $engines | ConvertTo-Json -Depth 10
    Start-Sleep -Seconds 2

    Show-Step "4) GET /api/v1/moderation/rules"
    $rules = Invoke-RestMethod -Method Get -Uri "$baseUrl/api/v1/moderation/rules"
    $rules | ConvertTo-Json -Depth 10
    Start-Sleep -Seconds 2

    Show-Step "5) POST /api/v1/moderation/check (procedural)"
    $checkBodyProcedural = @{
        text        = "This message includes www.example.com and repeated repeated repeated repeated words"
        engine_type = "procedural"
    } | ConvertTo-Json
    $checkProcedural = Invoke-RestMethod -Method Post -Uri "$baseUrl/api/v1/moderation/check" -ContentType "application/json" -Body $checkBodyProcedural
    $checkProcedural | ConvertTo-Json -Depth 10
    $idProcedural = $checkProcedural.id
    Write-Host "Saved procedural check id: $idProcedural"
    Start-Sleep -Seconds 2

    Show-Step "6) POST /api/v1/moderation/check (oop)"
    $checkBodyOop = @{
        text        = "This looks like a scam offer."
        engine_type = "oop"
    } | ConvertTo-Json
    $checkOop = Invoke-RestMethod -Method Post -Uri "$baseUrl/api/v1/moderation/check" -ContentType "application/json" -Body $checkBodyOop
    $checkOop | ConvertTo-Json -Depth 10
    $idOop = $checkOop.id
    Write-Host "Saved oop check id: $idOop"
    Start-Sleep -Seconds 2

    Show-Step "7) GET /api/v1/moderation/checks"
    $checks = Invoke-RestMethod -Method Get -Uri "$baseUrl/api/v1/moderation/checks"
    $checks | ConvertTo-Json -Depth 10
    Start-Sleep -Seconds 2

    Show-Step "8) GET /api/v1/moderation/checks/{id} (oop id)"
    $checkDetails = Invoke-RestMethod -Method Get -Uri "$baseUrl/api/v1/moderation/checks/$idOop"
    $checkDetails | ConvertTo-Json -Depth 10
    Start-Sleep -Seconds 2

    Show-Step "9) Optional not-found check"
    Write-Host "Run manually if needed:"
    Write-Host "Invoke-RestMethod -Method Get -Uri '$baseUrl/api/v1/moderation/checks/999999'"

    Write-Host ""
    Write-Host "Demo flow finished."
    Write-Host "Server is still running in the second PowerShell window."
} catch {
    Write-Host ""
    Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Open the second PowerShell window and check startup/runtime errors."
}

Read-Host "Press Enter to close this demo window"
