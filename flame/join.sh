#!/bin/bash
# join.sh name out.mp4 [patch] : join name-A-B.mp4 parts on the PC, swap in patch-A-B.mp4 frames, add audio/mix.wav, fetch the MP4
N=$1; O=$2; P=$3; cd "$(dirname "$0")"
ssh -S none win-pc 'cat > /d/aivideo-flame/mix.wav' < audio/mix.wav
LS=$(ssh -S none win-pc "cd /d/aivideo-flame/out && ls $N-*-*.mp4 ${P:+$P-*-*.mp4}") || { echo "a part is missing, nothing joined"; exit 1; }
read -r IN FC <<< "$(python3 - "$N" "$P" $LS <<'P'
import re, sys
n, p, fs = sys.argv[1], sys.argv[2], sys.argv[3:]
r = lambda f: tuple(map(int, re.search(r"-(\d+)-(\d+)\.mp4$", f).groups()))
base = sorted((r(f) + (f,) for f in fs if f.startswith(n + "-")), key=lambda q: q[0]); pat = sorted(r(f) + (f,) for f in fs if p and f.startswith(p + "-"))
seg = []
for a, b, f in base:
    s = a
    for x, y, g in pat:
        if y < s or x > b: continue
        if x > s: seg.append((f, s - a, x - a))
        if x >= a: seg.append((g, 0, y - x + 1))
        s = max(s, y + 1)
    if s <= b: seg.append((f, s - a, b - a + 1))
print("".join(f"-i~{f}~" for f, _, _ in seg) + " " + "".join(f"[{i}:v]trim=start_frame={u}:end_frame={v},setpts=PTS-STARTPTS[v{i}];" for i, (_, u, v) in enumerate(seg)) + "".join(f"[v{i}]" for i in range(len(seg))) + f"concat=n={len(seg)}:v=1:a=0,format=yuv420p[v]")
P
)"
K=$(grep -o -- '-i~' <<< "$IN" | wc -l | tr -d ' '); echo "${IN//\~/ }"
ssh -S none win-pc "cd /d/aivideo-flame/out && ffmpeg -nostdin -v error -y ${IN//\~/ } -i ../mix.wav -filter_complex '$FC' -map '[v]' -map $K:a -c:v libx264 -preset slow -crf 18 -maxrate 34M -bufsize 60M -g 60 -r 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -movflags +faststart $N-full.mp4 && ls -la $N-full.mp4"
ssh -S none win-pc "cat /d/aivideo-flame/out/$N-full.mp4" > "$O"; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,color_space -of compact "$O"
