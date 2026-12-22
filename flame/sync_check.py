"""Frame-level sync: at each hit, when does the picture's light change most and when does the sound jump? Usage: sync_check.py film.mp4"""
import json, subprocess, sys, numpy as np
f = sys.argv[1]; C = json.load(open("audio/cues.json")); S = C["S"]
w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")); sw = 96; sh = round(h * sw / w / 2) * 2
v = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vf", f"scale={sw}:{sh},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8)
n = len(v) // (sw * sh); v = v[: n * sw * sh].reshape(n, -1).astype(np.float32); d = np.r_[0, np.abs(np.diff(v, axis=0)).mean(1)]; print(n, "frames, expected", round(C["dur"] * 60))
a = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
e = np.sqrt(np.add.reduceat(a[: len(a) // 240 * 240] ** 2, np.arange(0, len(a) // 240 * 240, 240)) / 240); le = 20 * np.log10(e + 1e-5); bad = 0
for k, t in [("strike", .40), ("drop", C["drop"])] + [(w["id"], w["t0"]) for w in C["wins"]] + [(w["id"] + " v", w["tv"]) for w in C["wins"]] + [("rewind", S["rewind"]), ("go", C["go"]), ("land", C["land"]), ("black", C["end"])]:
    i = round(t * 60); p = i - 4 + int(np.argmax(d[max(0, i - 4): i + 6])); j = round(t * 200); r = np.array([le[q:q + 4].max() - le[max(0, q - 8):q].mean() for q in range(j - 14, j + 16)]); r = -r if k == "black" else r; s = (j - 14 + int(np.argmax(r))) / 200
    off, so = p / 60 - t, s - t; flag = "" if -.034 <= off <= .05 and -.04 <= so <= .05 else "  <--"; bad += bool(flag); print(f"{k:9s} {t:7.3f}  picture {off * 1000:+5.0f} ms (change {d[p]:4.1f})  sound {so * 1000:+5.0f} ms ({r.max():4.1f} dB){flag}")
print("outside the window:", bad)
