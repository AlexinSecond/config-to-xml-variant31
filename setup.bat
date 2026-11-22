@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
if defined PYTHON_EXE (
  "%PYTHON_EXE%" -m venv .venv
) else (
  py -3 -m venv .venv
)
if errorlevel 1 exit /b 1
:install
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 exit /b 1
echo Ready. Use run.bat to translate a configuration.
exit /b 0
