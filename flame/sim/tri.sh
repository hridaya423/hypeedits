#!/bin/bash
# tri.sh "script.py name.jpg k=v ..." ... : different scripts side by side on the PC, stills back
cd "$(dirname "$0")"; COPYFILE_DISABLE=1 tar cf - --no-xattrs *.py *.json *.txt | ssh win-pc 'cd /d/aivideo-flame/sim && tar xf -'
C="cd /d/aivideo-flame/sim;"; for v in "$@"; do set -- "$@"; read -r s n r <<< "$v"; C="$C (/c/Python314/python $s $n 0 $r 2>&1 | tail -4) & "; done; ssh win-pc "$C wait"
for v in "$@"; do read -r s n r <<< "$v"; ssh win-pc "cat /d/aivideo-flame/sim/out/$n" > ../out/sim/$n; done
