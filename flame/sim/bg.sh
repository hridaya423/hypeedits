#!/bin/bash
# bg.sh "script.py out args" : one bake on the PC; run it in the background, it ends when the bake ends
cd "$(dirname "$0")"; COPYFILE_DISABLE=1 tar cf - --no-xattrs *.py *.json *.txt | ssh win-pc 'cd /d/aivideo-flame/sim && tar xf -'
ssh win-pc "cd /d/aivideo-flame/sim; /c/Python314/python $1 2>&1 | tail -3" < /dev/null
