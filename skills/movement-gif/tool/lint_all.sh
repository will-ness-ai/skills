#!/bin/sh
# check every move (or the ones starting with $1), four at a time; exit 1 if any fails
cd "$(dirname "$0")"; [ -x venv/bin/python ] && PY=${PY:-venv/bin/python}; mkdir -p build; rm -f build/lint_*.txt
ls moves/${1:-}*.py | xargs -n1 basename | sed 's/\.py$//' | xargs -P "${JOBS:-4}" -I{} sh -c "${PY:-python3} -W ignore lint.py {} .25 2>&1 | grep -v CUEW > build/lint_{}.txt"; cat build/lint_*.txt; ! grep -q problems build/lint_*.txt
