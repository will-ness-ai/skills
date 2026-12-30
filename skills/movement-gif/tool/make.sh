#!/bin/sh
# sh make.sh <file stem> [px, default 640]   -> the finished loop, start to end:
#   out/<stem>.webp .gif .jpg (320 px)   out/big/<stem>.webp .jpg (tight crop at full size)   out/big/<stem>_strip.png (look at this)
# Refuses a move that fails lint. Safe to stop and run again: it carries on, unless the move changed, and then it starts over.
cd "$(dirname "$0")"; P=venv/bin/python; [ -x $P ] || P=${PY:-python3}; s=$(basename "$1" .py); px=${2:-640}; J=${JOBS:-4}; mkdir -p build/frames out/big out/old
[ -f out/$s.webp ] && cp out/$s.webp out/old/$s.webp
$P -W ignore lint.py $s .25 >build/make_$s.log 2>&1 || { grep -v CUEW build/make_$s.log; echo "fix these first"; exit 1; }
k=$($P -W ignore posekey.py $s)_$px; [ "$(cat build/frames/$s.key 2>/dev/null)" = "$k" ] || { rm -rf "build/frames/${s:?}"; echo $k >build/frames/$s.key; }
echo "$($P -W ignore twins.py $s) frames to render, usually 2 to 8 minutes on 4 cores. Progress: ls build/frames/$s | grep -vc tmp"
i=0; while [ $i -lt $J ]; do $P -W ignore render.py $s --px $px --part $i/$J >>build/make_$s.log 2>&1 & i=$((i+1)); done; wait
$P -W ignore render.py $s --px $px --encode-only 2>&1 | grep -v CUEW && $P tight.py build/frames out/big $s $s && $P strip.py out/big/$s.webp
