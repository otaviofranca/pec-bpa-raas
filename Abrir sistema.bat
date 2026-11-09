@echo off
cd /d "%~dp0"
set PY=python
set PYW=pythonw
if exist ".venv\Scripts\python.exe" (
    set PY=.venv\Scripts\python.exe
    set PYW=.venv\Scripts\pythonw.exe
)
"%PY%" -c "import tkinter, yaml, psycopg" 2>nul
if errorlevel 1 (
    echo Falta instalar o sistema. Veja a secao Instalacao do README.md.
    pause
    exit /b 1
)
start "" "%PYW%" -m interface
