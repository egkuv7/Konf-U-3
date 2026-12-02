#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 src/assembler.py tests/test_program.yaml output.bin --test
