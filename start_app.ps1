# Start both Makkal Voice 2.0 FastAPI backend and React Vite frontend
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = Join-Path $root "backend\.venv\Scripts\python.exe"

Write-Host "Starting Makkal Voice 2.0 Backend (http://127.0.0.1:8000)..."
Start-Process -FilePath $py -ArgumentList "-m","uvicorn","app.main:app","--reload","--host","127.0.0.1","--port","8000" -WorkingDirectory (Join-Path $root "backend")

Write-Host "Starting Makkal Voice 2.0 Frontend (http://127.0.0.1:5173)..."
Start-Process -FilePath "cmd.exe" -ArgumentList "/c","npm.cmd run dev -- --host 127.0.0.1 --port 5173" -WorkingDirectory (Join-Path $root "frontend")
