@echo off
cd /d "%~dp0"
python src\assembler.py tests\test_program.yaml output.bin --test
