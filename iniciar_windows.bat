@echo off
REM Burocracia Cero - creado por el Dr. Mateo Cano
REM Doble clic para abrir la ventana. La primera vez instala lo necesario.
cd /d "%~dp0"
where python >nul 2>nul || (echo Falta Python. Bajalo gratis de python.org y marca "Add to PATH". & pause & exit /b)
if not exist .venv (
  python -m venv .venv
  .venv\Scripts\python -m pip install -r requirements.txt
)
.venv\Scripts\python -m burocracia_cero ventana
