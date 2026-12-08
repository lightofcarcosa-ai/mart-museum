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
if (-not $env:POSTGRES_DB -and (Test-Path ".local-admin.hash")) {
    @'
import os
from pathlib import Path
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "museum.settings")
django.setup()
from django.contrib.auth import get_user_model

users = get_user_model().objects
if not users.filter(is_superuser=True).exists():
    users.get_or_create(username="admin", defaults={
        "password": Path(".local-admin.hash").read_text(encoding="ascii").strip(),
        "is_superuser": True,
        "is_staff": True,
    })
'@ | .\.venv\Scripts\python.exe -
    if ($LASTEXITCODE -ne 0) { throw "Local administrator setup failed" }
}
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
