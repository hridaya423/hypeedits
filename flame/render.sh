#!/bin/bash
# render.sh name [range ...] : render frame ranges side by side on the PC, then join. Default: the whole film in 3 parts.
N=$1; shift; D=$(sed -n 's/.*data-duration="\([0-9.]*\)" data-fps.*/\1/p' "$(dirname "$0")/film/index.html"); F=$(python3 -c "print(round($D*60))"); [ $# = 0 ] && set -- $(python3 -c "f=$F;print(*[f'{i*f//3}-{(i+1)*f//3-1}' for i in range(3)])")
ssh -S none win-pc "cd /d/aivideo-flame && mkdir -p out && for r in $*; do rm -f out/$N-\$r.mp4; (strobe render ${FILM:-film} --hyperframes D:/aivideo-singularity/hf8/node_modules/hyperframes -o out/$N-\$r.mp4 --fps 60 --frames \$r --views 2 --run 15 --no-skip --offline --no-audio > out/$N-\$r.log 2>&1; tail -1 out/$N-\$r.log) & sleep 6; done; wait"
