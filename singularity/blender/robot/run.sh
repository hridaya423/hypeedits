#!/bin/bash
# GPU-locked wrapper: run.sh <log-name> <walk.py args...>
cd /d/aivideo-singularity/robot || exit 1
log="logs/$1.log"; shift
mkdir -p logs
until mkdir /d/aivideo-singularity/gpu.lock 2>/dev/null; do sleep 15; done
trap 'rmdir /d/aivideo-singularity/gpu.lock 2>/dev/null' EXIT
trap 'exit 1' INT TERM HUP
"/c/Program Files/Blender Foundation/Blender 4.2/blender.exe" -b --factory-startup --python-exit-code 1 -P walk.py -- "$@" > "$log" 2>&1
echo "EXIT $?" >> "$log"
