#!/bin/sh
# pdl.sh URL OUT : parallel ranged download
url=$(curl -sIL -A Mozilla/5.0 "$1" | grep -i '^location' | tail -1 | tr -d '\r' | cut -d' ' -f2); url=${url:-$1}
size=$(curl -sIL -A Mozilla/5.0 "$url" | grep -i '^content-length' | tail -1 | tr -dc 0-9)
n=8; c=$((size/n+1)); i=0
while [ $i -lt $n ]; do curl -sSf --retry 4 -A Mozilla/5.0 -r $((i*c))-$(((i+1)*c-1)) -o "$2.p$i" "$url" & i=$((i+1)); done; wait
i=0; : > "$2"; while [ $i -lt $n ]; do cat "$2.p$i" >> "$2"; rm "$2.p$i"; i=$((i+1)); done
[ $(stat -f %z "$2") -eq $size ] && echo ok "$2" || echo BAD "$2" $(stat -f %z "$2") $size
