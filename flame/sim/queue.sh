#!/bin/bash
# queue.sh "script.py out args" ... : bakes on the PC one after another, so they never share video memory
cd "$(dirname "$0")"; COPYFILE_DISABLE=1 tar cf - --no-xattrs *.py *.json *.txt | ssh win-pc 'cd /d/aivideo-flame/sim && tar xf -'
C="cd /d/aivideo-flame/sim;"; for v in "$@"; do C="$C echo '== $v'; /c/Python314/python $v 2>&1 | tail -2;"; done; ssh win-pc "$C" < /dev/null
