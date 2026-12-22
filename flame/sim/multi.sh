#!/bin/bash
# multi.sh script.py frames "name k=v k=v" ... : run variants side by side on the PC (up to 3), bring back one contact sheet per variant
cd "$(dirname "$0")"; mkdir -p ../out/sim; S=$1; N=$2; shift 2; E=${EVERY:-10}; C=${COLS:-9}; WD=${WD:-230}
COPYFILE_DISABLE=1 tar cf - --no-xattrs *.py | ssh win-pc 'mkdir -p /d/aivideo-flame/sim/out && cd /d/aivideo-flame/sim && tar xf -'
CMD="cd /d/aivideo-flame/sim;"; for v in "$@"; do set -- $v; n=$1; shift; CMD="$CMD /c/Python314/python $S out/$n.mp4 $N $* & "; done
ssh win-pc "$CMD wait"
for v in "$@"; do :; done
