#!/bin/bash
# join.sh name out.mp4 : join the rendered parts with audio/mix.wav on the PC and fetch the MP4
N=$1; O=$2; cd "$(dirname "$0")"
ssh -S none win-pc 'cat > /d/aivideo-singularity/mix.wav' < audio/mix.wav
ssh -S none win-pc "cd /d/aivideo-singularity/out && L=\$(ls $N-*.mp4 | sort -t- -k2 -n) && I=; F=; i=0; for f in \$L; do I=\"\$I -i \$f\"; F=\"\$F[\$i:v]\"; i=\$((i+1)); done; echo \$L; ffmpeg -nostdin -v error -y \$I -i ../mix.wav -filter_complex \"\${F}concat=n=\$i:v=1:a=0,format=yuv420p[v]\" -map '[v]' -map \$i:a -c:v libx264 -preset slow -crf 18 -maxrate 34M -bufsize 60M -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -movflags +faststart $N-full.mp4 && ls -la $N-full.mp4"
ssh -S none win-pc "cat /d/aivideo-singularity/out/$N-full.mp4" > "$O"; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,color_space -of compact "$O"
