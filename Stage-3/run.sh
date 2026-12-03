#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
py -u -m unittest discover -s tests -v
