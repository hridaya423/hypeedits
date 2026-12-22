#!/bin/sh
out=$1; shift
for i in "$@"; do (for n in 360-0 720-0 360-1 720-1 720-2 720-3 360-3 360-2 720-4 360-4 360-5 720-5; do [ -s raw/thumbs/$i.jpg ] && break; curl -sf -m 20 -A footage-research -o raw/thumbs/$i.jpg https://assets.mixkit.co/videos/$i/$i-thumb-$n.jpg; done) done
python3 -E -P tools/tile.py $out $(for i in "$@"; do [ -s raw/thumbs/$i.jpg ] && echo raw/thumbs/$i.jpg; done)
