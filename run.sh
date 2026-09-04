#!/bin/bash
# Rehace la guía entera: descarga las fuentes, las cruza y genera el HTML.
set -euo pipefail
cd "$(dirname "$0")"
[ "${1:-}" = "--sin-descarga" ] || bash scripts/fetch.sh
python3 scripts/build_imdb.py
python3 scripts/parse_reddit.py
python3 scripts/build.py
python3 scripts/build_web.py
