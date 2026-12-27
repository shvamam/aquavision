@echo off
cd /d "%~dp0"
if not exist backend\main.py (
  echo Taruh file ini di dalam folder aquavision.
  pause
  exit /b 1
)
if not exist backend\.venv\ready.txt (
  echo Instalasi backend, hanya sekali...
  python -m venv backend\.venv || goto gagal
  backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt || goto gagal
  echo ok> backend\.venv\ready.txt
)
if not exist frontend\node_modules\.bin\next.cmd (
  echo Instalasi frontend, hanya sekali...
  pushd frontend
  call npm install || goto gagal
  popd
)
start "AquaVision Backend" /d "%~dp0backend" cmd /k .venv\Scripts\python.exe -m uvicorn main:app
start "AquaVision Frontend" /d "%~dp0frontend" cmd /k npm run dev
timeout /t 15 /nobreak >nul
start http://localhost:3000
exit /b 0
:gagal
echo Instalasi gagal. Salin pesan error di atas.
pause
exit /b 1
