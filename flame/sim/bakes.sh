#!/bin/bash
# bakes.sh shape:seconds ... : bake s_hype.py shapes one after another on the PC (start two of these at most)
C="cd /d/aivideo-flame/sim;"; for v in "$@"; do n=${v%%:*}; C="$C rm -rf out/x_$n; echo $n; /c/Python314/python s_hype.py x_$n 0 s=$n dur=${v##*:} 2>&1 | tail -1;"; done; ssh win-pc "$C" < /dev/null
