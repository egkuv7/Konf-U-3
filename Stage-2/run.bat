@echo off
cd /d "%~dp0"
py -u src\cli.py tests\test_program.yaml program.bin --test
py -u -m unittest discover -s tests -v
