#!/bin/bash
# review.sh name A-B every : small copy, contact sheet and blink scan of one rendered part, into out/qa/
N=$1-$2; E=${3:-25}; cd "$(dirname "$0")"; rm -f out/qa/$N.*
ssh -S none win-pc "cd /d/aivideo-flame/out && rm -f q.$N.*; W=\$(ffprobe -v error -select_streams v -show_entries stream=width -of csv=p=0 $N.mp4 | tr -d '\r'); [ \$W = 1080 ] && T=300 C=10 || { T=480; C=6; }; (ffmpeg -nostdin -v error -y -i $N.mp4 -vf scale=\$((W/3)):-2 -c:v libx264 -preset veryfast -crf 20 q.$N.mp4 & ffmpeg -nostdin -v error -y -i $N.mp4 -vf \"select=not(mod(n\\,$E)),scale=\$T:-2,tile=\${C}x\$(( (${2#*-}-${2%-*}+$E)/$E/C+1 ))\" -fps_mode passthrough -frames:v 1 -q:v 3 q.$N.jpg & wait)" < /dev/null
for x in mp4 jpg; do ssh -S none win-pc "cat /d/aivideo-flame/out/q.$N.$x" < /dev/null > out/qa/$N.$x & done; wait; python3 blank_check.py out/qa/$N.mp4
