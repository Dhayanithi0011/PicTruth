# Start the PicTruth backend on Windows PowerShell.
# Usage (from the backend folder):  .\start.ps1
# Override the defaults with $env:HOST and $env:PORT.
# The frontend expects port 8000 unless VITE_API_BASE is set.
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$BindHost = if ($env:HOST) { $env:HOST } else { "127.0.0.1" }
$BindPort = if ($env:PORT) { [int]$env:PORT } else { 8000 }

# Fail early with a clear message if another process already holds the port.
$listener = Get-NetTCPConnection -LocalPort $BindPort -State Listen -ErrorAction SilentlyContinue |
    Select-Object -First 1
if ($listener) {
    $owner = Get-Process -Id $listener.OwningProcess -ErrorAction SilentlyContinue
    $ownerName = if ($owner) { $owner.ProcessName } else { "unknown" }
    Write-Host "Port $BindPort is already in use by process $($listener.OwningProcess) ($ownerName)." -ForegroundColor Red
    Write-Host "Close the window running the old server, or stop it with:"
    Write-Host "  Stop-Process -Id $($listener.OwningProcess) -Force"
    Write-Host "Or start on another port with:  `$env:PORT = 8001; .\start.ps1  (then set VITE_API_BASE)"
    exit 1
}

python -m uvicorn main:app --host $BindHost --port $BindPort
