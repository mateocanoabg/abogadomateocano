@echo off
REM abogadomateocano - creado por el Dr. Mateo Cano
REM Doble clic para abrir la app. La primera vez instala todo solo (tarda unos minutos).
cd /d "%~dp0"
title abogadomateocano - creado por el Dr. Mateo Cano (cerrar esta ventana apaga la app)
where python >nul 2>nul
if errorlevel 1 (
  echo Instalando Python, esperá unos minutos...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  echo Listo. Cerrá esta ventana y volvé a hacer doble clic en iniciar_windows.bat
  pause
  exit /b
)
if not exist .venv (
  echo Primera vez: preparando el programa...
  python -m venv .venv
  .venv\Scripts\python -m pip install -q -r requirements.txt
  powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\abogadomateocano.lnk');$s.TargetPath='%~dp0iniciar_windows.bat';$s.WorkingDirectory='%~dp0';$s.Save()"
  echo Se creó un acceso directo "abogadomateocano" en el Escritorio.
)
.venv\Scripts\python -m abogadomateocano panel
