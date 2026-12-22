#!/bin/bash
# go.sh script.py out.mp4 [args] : copy the solver to the PC, run one script there, bring the video back
cd "$(dirname "$0")"; mkdir -p ../out/sim
tar cf - *.py | ssh win-pc 'mkdir -p /d/aivideo-flame/sim/out && cd /d/aivideo-flame/sim && tar xf -'
ssh win-pc "cd /d/aivideo-flame/sim && /c/Python314/python $1 out/$2 ${*:3}" && ssh win-pc "cat /d/aivideo-flame/sim/out/$2" > ../out/sim/$2
