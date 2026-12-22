#!/bin/bash
# usage: run.sh <shot> <outdir> <frames> [samples] [extra args]   — holds the GPU lock while Blender runs
cd /d/aivideo-singularity/table
B="/c/Program Files/Blender Foundation/Blender 4.2/blender.exe"
LOCK=/d/aivideo-singularity/gpu.lock
shot=$1; out=$2; frames=$3; samples=${4:-160}; shift 4 2>/dev/null || shift $#
until mkdir $LOCK 2>/dev/null; do sleep 10; done
trap 'rmdir $LOCK' EXIT
start=$(date +%s)
"$B" -b --factory-startup --python-exit-code 1 -P $shot.py -- --frames "$frames" --samples $samples --out "$out" "$@" > logs/$shot.log 2>&1
rc=$?
echo "$shot $frames rc=$rc secs=$(( $(date +%s) - start ))" | tee -a logs/times.txt
grep -E "Error|Traceback|line [0-9]+" logs/$shot.log | head -12
exit $rc
