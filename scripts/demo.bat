@echo off
setlocal
cd /d "%~dp0.."
call run.bat --input examples/server.cfg --output output/server.xml
if errorlevel 1 exit /b 1
call run.bat --input examples/course.cfg --output output/course.xml
exit /b %errorlevel%
