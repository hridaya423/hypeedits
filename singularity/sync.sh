#!/bin/bash
# Send what changed in the film since the last sync to the PC. Usage: sync.sh [--all]
export COPYFILE_DISABLE=1
cd "$(dirname "$0")/film"; M=../.synced; N=$(mktemp); [ "$1" = --all ] && rm -f $M
if [ -f $M ]; then find . -type f -newer $M ! -name .DS_Store ! -path './node_modules/*' > $N; else find . -type f ! -name .DS_Store ! -path './node_modules/*' > $N; fi
[ -s $N ] || { echo "nothing to send"; exit 0; }
touch $M.new; tar --no-xattrs --no-mac-metadata -cf - -T $N | ssh -S none win-pc 'mkdir -p /d/aivideo-singularity/film && cd /d/aivideo-singularity/film && tar xf -' && mv $M.new $M && echo "sent $(wc -l < $N) files"
