#!/bin/bash
# get.sh name ... : fetch previews and make contact sheets
cd "$(dirname "$0")/../out/sim"; for n in "$@"; do ( ssh win-pc "cat /d/aivideo-flame/sim/out/$n.mp4" > $n.mp4; ffmpeg -nostdin -v error -y -i $n.mp4 -vf "select='not(mod(n,${EVERY:-10}))',scale=${WD:-230}:-1,tile=${COLS:-9}x${ROWS:-2}" -frames:v 1 -fps_mode vfr $n.jpg ) & done; wait
