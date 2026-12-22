#!/bin/sh
# usage: dl.sh name url
UA="Mozilla/5.0 (compatible; footage-fetch)"
curl -sfL -g -A "$UA" --max-time 300 -o "raw/$1.mp4" "$2" || { rm -f "raw/$1.mp4"; echo FAIL "$1"; }
