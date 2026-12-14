# BetWise AI — Stop common ports (best-effort)
Write-Host "Stopping processes on ports 8000 and 3000..." -ForegroundColor Yellow
foreach ($port in 8000, 3000) {
    $conns = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    foreach ($c in $conns) {
        if ($c.OwningProcess) {
            Stop-Process -Id $c.OwningProcess -Force -ErrorAction SilentlyContinue
            Write-Host "  Stopped PID $($c.OwningProcess) on port $port"
        }
    }
}
Write-Host "Done."
