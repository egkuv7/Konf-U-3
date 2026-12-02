@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "PROGRAM=%~1"
set "OUTPUT=%~2"
if "%PROGRAM%"=="" set "PROGRAM=tests\test_program.yaml"
if "%OUTPUT%"=="" set "OUTPUT=program.bin"

if not exist "%PROGRAM%" (
  echo Ошибка: файл программы не найден: "%PROGRAM%"
  exit /b 1
)

py -u src\cli.py "%PROGRAM%" "%OUTPUT%" --test
if errorlevel 1 exit /b 1

if not "%~1"=="" exit /b 0
py -u -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
