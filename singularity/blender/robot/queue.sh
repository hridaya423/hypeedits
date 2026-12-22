#!/bin/bash
# queue.sh [--step N]: final renders (replaces frames/ and previews/), one shot at a time, GPU lock taken and released per chunk
cd /d/aivideo-singularity/robot || exit 1
rm -rf frames previews; mkdir -p frames previews
bash run.sh front --shot front "$@"
bash run.sh foot --shot foot "$@"
bash run.sh army1 --shot army --spp 32 --frames 1-59 "$@"
bash run.sh army2 --shot army --spp 32 --frames 60-118 "$@"
bash run.sh matte --shot army --matte "$@"
bash run.sh pose --shot pose "$@"
for s in front foot army pose; do
  ffmpeg -v error -y -framerate 60 -start_number 1 -i frames/$s/%04d.png -vf scale=960:540:flags=lanczos -c:v libx264 -crf 17 -pix_fmt yuv420p previews/$s.mp4
done
echo QUEUE DONE
