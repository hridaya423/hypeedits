#!/bin/bash
# try.sh script.py "name.jpg k=v ..." ... : run stills variants side by side on the PC and fetch them
cd "$(dirname "$0")"; mkdir -p ../out/sim; S=$1; shift
COPYFILE_DISABLE=1 tar cf - --no-xattrs *.py *.json *.txt | ssh win-pc 'mkdir -p /d/aivideo-flame/sim/out && cd /d/aivideo-flame/sim && tar xf -'
C="cd /d/aivideo-flame/sim;"; for v in "$@"; do n=${v%% *}; r=${v#"$n"}; C="$C /c/Python314/python $S $n 0 $r & "; done; ssh win-pc "$C wait"
for v in "$@"; do n=${v%% *}; ssh win-pc "cat /d/aivideo-flame/sim/out/$n" > ../out/sim/$n; done
