#!/bin/bash
# Send what changed in the film since the last sync to the PC, whose own bakes are copied in beside it. Usage: sync.sh [--all]
ssh -S none win-pc 'cd /d/aivideo-flame && mkdir -p film/assets/fire && for p in act1:act1 boom4:boom protein:protein maths:maths sun:sun sunv:sunv $(cd sim/out; for d in x_*/; do d=${d%/}; echo $d:${d#x_}; done); do a=${p%%:*}; b=${p##*:}; [ -f sim/out/$a/log.json ] && mkdir -p film/assets/fire/$b && cp -ru sim/out/$a/. film/assets/fire/$b/; done; ls film/assets/fire' < /dev/null
export COPYFILE_DISABLE=1
cd "$(dirname "$0")/film"; M=../.synced; N=$(mktemp); [ "$1" = --all ] && rm -f $M
X=(! -name .DS_Store ! -path './node_modules/*' ! -path './.hyperframes/*' ! -path './assets/fire/*/*')
if [ -f $M ]; then find . -type f -newer $M "${X[@]}" > $N; else find . -type f "${X[@]}" > $N; fi
[ -s $N ] || { echo "nothing to send"; exit 0; }
touch $M.new; tar --no-xattrs --no-mac-metadata -cf - -T $N | ssh -S none win-pc 'mkdir -p /d/aivideo-flame/film && cd /d/aivideo-flame/film && tar xf -' && mv $M.new $M && echo "sent $(wc -l < $N) files"
