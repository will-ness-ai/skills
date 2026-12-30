#!/bin/sh
# sh <this folder>/setup.sh [work folder, default ~/moves-work]   -> a working copy with its own Python and the figure built (a few minutes, once)
# The scripts come from this folder. Your own moves come from the library, $EXERCISE_LIBRARY or ~/exercise-library, which starts empty.
# Needs Python 3.13, because Blender's bpy 5.1 runs on no other version. PYTHON=<path> picks one; without one, uv fetches it.
set -e
TOOL=$(cd "$(dirname "$0")" && pwd -P); D=${1:-$HOME/moves-work}; LIB=${EXERCISE_LIBRARY:-$HOME/exercise-library}
[ -e "$D/build/body.npz" ] && { echo "$D is already set up: use it, or give another folder"; exit 1; }
mkdir -p "$D" "$LIB"; D=$(cd "$D" && pwd -P); LIB=$(cd "$LIB" && pwd -P)
P=; for p in "$PYTHON" python3.13 python3; do [ -n "$p" ] && "$p" -c 'import sys; sys.exit(sys.version_info[:2]!=(3,13))' 2>/dev/null && { P=$p; break; }; done
[ -n "$P" ] || command -v uv >/dev/null || { echo "no Python 3.13 here: install it, or uv, then run this again (PYTHON=<path> points at one)"; exit 1; }
(cd "$TOOL" && tar -cf - .) | (cd "$D" && tar -xf -); cd "$D"
if [ -n "$P" ]; then "$P" -m venv venv; else uv venv -q --seed -p 3.13 venv; fi
venv/bin/python -m pip -q install bpy==5.1.2 numpy pillow
mkdir -p build; venv/bin/python -W ignore figure.py >build/setup.log 2>&1 && venv/bin/python -W ignore move.py connect "$TOOL" "$LIB" && venv/bin/python -W ignore body.py >>build/setup.log 2>&1 || { tail -5 build/setup.log; echo "the figure was not built, see $D/build/setup.log"; exit 1; }
echo "ready: cd $D    library: $LIB"
