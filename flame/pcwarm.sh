#!/bin/bash
# pcwarm.sh [frames]: sync, render a few frames on the PC, print what went wrong. Finishes within a minute.
cd "$(dirname "$0")"; ./sync.sh; ssh -S none win-pc "cd /d/aivideo-flame; rm -f out/warm.*; timeout ${T:-50} strobe render film --hyperframes D:/aivideo-singularity/hf8/node_modules/hyperframes -o out/warm.mp4 --fps 60 --frames ${1:-0-3} --views 1 --run 4 --no-skip --offline --no-audio 2>&1 | grep -v 'external_registry\|direct_composition\|on_device' | cut -c1-1200; ls -la out | grep warm"
