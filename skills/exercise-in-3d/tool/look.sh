#!/bin/sh
# sh look.sh <name> [poses] [px] [views]   -> the checks, then a picture strip in build/pre_<name>.png. The loop to repeat while posing.
# The top row is the move's own camera. views are turns from it, "turn:elevation,...": sh look.sh dead_bug 4 380 "40:35,18:14"
cd "$(dirname "$0")"; s=$(basename "$1" .py); P=venv/bin/python; mkdir -p build
$P -W ignore lint.py "$s" .25 >build/look.txt 2>&1; r=$?; grep -v CUEW build/look.txt
$P -W ignore preview.py "$s" "${2:-6}" "${3:-260}" "${4:-75:6,-60:20}" 2>&1 | grep -v CUEW; echo "build/pre_$s.png"; exit $r
