@echo off
cd /d "%~dp0"
py -u src\assembler.py tests\test_program.yaml output.bin --test
