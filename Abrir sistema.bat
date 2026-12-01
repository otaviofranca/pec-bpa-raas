@echo off
rem Abre a tela do sistema (o mesmo que: python -m pec_bpa_raas tela).
rem Primeira vez neste computador: de dois cliques em "Instalar sistema.bat".
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" goto falta
".venv\Scripts\python.exe" -c "import pec_bpa_raas, yaml, psycopg" 2>nul
if errorlevel 1 goto falta
start "" ".venv\Scripts\pythonw.exe" -m pec_bpa_raas tela
exit /b 0

:falta
echo Falta instalar o sistema: de dois cliques em "Instalar sistema.bat".
pause
exit /b 1
