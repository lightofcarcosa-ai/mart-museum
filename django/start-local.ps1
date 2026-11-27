$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}

.\.venv\Scripts\python.exe manage.py migrate
if ($LASTEXITCODE -ne 0) { throw "Migration failed" }
.\.venv\Scripts\python.exe manage.py setup_roles
if ($LASTEXITCODE -ne 0) { throw "Role setup failed" }
.\.venv\Scripts\python.exe manage.py collectstatic --noinput
if ($LASTEXITCODE -ne 0) { throw "Static collection failed" }
Write-Host "Сайт: http://127.0.0.1:8000/"
Write-Host "Админка: http://127.0.0.1:8000/admin/"
$worker = Start-Process -FilePath "$ProjectRoot\.venv\Scripts\python.exe" -ArgumentList 'manage.py','purge_expired_events','--watch' -WindowStyle Hidden -PassThru
try {
    .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000 --noreload
} finally {
    if (-not $worker.HasExited) { Stop-Process -Id $worker.Id }
}
