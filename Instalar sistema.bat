@echo off
rem Instala o sistema neste computador: cria o ambiente .venv e instala as dependencias
rem com as versoes fixas de requirements.txt. Requer Python 3.11 ou superior e internet.
rem Pode rodar de novo a qualquer momento (por exemplo, depois de atualizar o projeto).
cd /d "%~dp0"
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" 2>nul
if errorlevel 1 goto sem_python
if not exist ".venv\Scripts\python.exe" %PY% -m venv .venv
if errorlevel 1 goto erro
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto erro
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --no-deps -e .
if errorlevel 1 goto erro
git config core.hooksPath .githooks >nul 2>nul
echo.
echo Sistema instalado. Para abrir: dois cliques em "Abrir sistema.bat".
if not exist ".env" echo Antes do primeiro uso: copie .env.example para .env e preencha com o acesso SOMENTE LEITURA.
pause
exit /b 0

:sem_python
echo Python 3.11 ou superior nao encontrado. Instale pelo site python.org e rode de novo.
pause
exit /b 1

:erro
echo Nao foi possivel instalar. Confira a internet e tente de novo.
pause
exit /b 1
