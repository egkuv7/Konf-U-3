#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

PROGRAM="${1:-tests/test_program.yaml}"
OUTPUT="${2:-program.bin}"

if [[ ! -f "$PROGRAM" ]]; then
  printf 'Ошибка: файл программы не найден: %s\n' "$PROGRAM" >&2
  exit 1
fi

py -u src/cli.py "$PROGRAM" "$OUTPUT" --test

if [[ $# -eq 0 ]]; then
  py -u -m unittest discover -s tests -v
fi
