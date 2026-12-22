#!/bin/bash
# STEP=6 bring.sh pcname:id ... : every 6th frame only, for looking; without STEP, all of them. Uses fetch baked fire frames from the PC into the film and refresh fire.js (frame counts and light logs)
cd "$(dirname "$0")/../film/assets/fire"; for x in "$@"; do pc=${x%%:*}; id=${x##*:}; rm -rf "$id.new"; mkdir "$id.new"; ssh win-pc "cd /d/aivideo-flame/sim/out/$pc && ls *.jpg | awk '(NR-1)%${STEP:-1}==0' > ../list.txt && echo log.json >> ../list.txt && tar cf - -T ../list.txt" | tar xf - -C "$id.new" && { rm -rf "$id"; mv "$id.new" "$id"; }; done
python3 - <<'P'
import json, os
N, L = {}, {}
for d in sorted(os.listdir('.')):
    if os.path.exists(f'{d}/log.json'):
        g = json.load(open(f'{d}/log.json')); n = max(q[0] for q in g) + 1; N[d] = n; k = {q[0]: q[1:] for q in g}; o = []; ks = sorted(k)
        for i in range(n):
            a = max([q for q in ks if q <= i], default=ks[0]); b = min([q for q in ks if q >= i], default=ks[-1]); f = (i - a) / (b - a) if b > a else 0; o.append([round(u + (v - u) * f, 3) for u, v in zip(k[a], k[b])])
        L[d] = o
open('fire.js', 'w').write(f"G.fireN = {json.dumps(N)}; G.fireLogs = {json.dumps(L, separators=(',', ':'))};\n"); print(N)
P
du -sh .
