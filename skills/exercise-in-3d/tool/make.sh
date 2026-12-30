#!/bin/sh
# sh make.sh <name> [px, default 640]   -> the finished loop, start to end: out/<name>.gif and out/<name>.webp, and build/strip_<name>.png to look at
# Refuses a move that fails the checks. Safe to stop and run again: it carries on, unless the move changed, and then it starts over.
cd "$(dirname "$0")"; P=venv/bin/python; s=$(basename "$1" .py); px=${2:-640}; J=${JOBS:-4}; mkdir -p build/frames out/old
[ -f "out/$s.webp" ] && cp "out/$s.webp" "out/old/$s.webp"
$P -W ignore lint.py "$s" .25 >"build/make_$s.log" 2>&1 || { grep -v CUEW "build/make_$s.log"; echo "fix these first"; exit 1; }
k=$($P -W ignore posekey.py "$s")_$px; [ "$(cat "build/frames/$s.key" 2>/dev/null)" = "$k" ] || { rm -rf "build/frames/${s:?}"; echo "$k" >"build/frames/$s.key"; }
echo "$($P -W ignore twins.py "$s"), usually 2 to 8 minutes on 4 cores. Progress: ls build/frames/$s | grep -vc tmp"
i=0; while [ $i -lt "$J" ]; do $P -W ignore render.py "$s" --px "$px" --part $i/"$J" >>"build/make_$s.log" 2>&1 & i=$((i+1)); done; wait
$P -W ignore encode.py "$s" 2>"build/encode_$s.log" || { grep -v CUEW "build/encode_$s.log" | tail -3; echo "see build/make_$s.log"; exit 1; }
$P strip.py "$s"
