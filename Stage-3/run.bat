@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
py -u -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
