#!/bin/bash
# stills.sh pcdir out.jpg cols scale f1 f2 ... : contact sheet of baked frames, decoded and tone mapped, made on the PC
ssh win-pc "cd /d/aivideo-flame/sim && /c/Python314/python sheet.py $1 out/_sheet.jpg ${*:3}" && ssh win-pc 'cat /d/aivideo-flame/sim/out/_sheet.jpg' > "$(dirname "$0")/../out/sim/$2"
