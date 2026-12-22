#!/bin/bash
# usage: batch.sh   renders the delivery ranges; shares the GPU without taking gpu.lock (owner's instruction for this batch)
cd /d/aivideo-singularity/table
B="/c/Program Files/Blender Foundation/Blender 4.2/blender.exe"
for job in king:1:60 stone:6:64 lens:12:70 wafer:20:52; do
  IFS=: read shot a b <<< "$job"
  mkdir -p frames/$shot jpg/$shot
  t0=$(date +%s)
  for try in 1 2 3; do
    "$B" -b --factory-startup --python-exit-code 1 -P $shot.py -- --frames $a-$b --samples 32 --out frames/$shot --skip > logs/$shot.log 2>&1 && break
    echo "$shot attempt $try failed" >> logs/batch.log
  done
  ffmpeg -y -loglevel error -start_number $a -i frames/$shot/%04d.png -q:v 2 -start_number $a jpg/$shot/%04d.jpg
  echo "$shot $a-$b png=$(ls frames/$shot | wc -l) jpg=$(ls jpg/$shot | wc -l) secs=$(( $(date +%s) - t0 ))" >> logs/batch.log
done
echo ALLDONE >> logs/batch.log
