"""Find frames that blink: far darker or brighter than both neighbours a few frames away, repeated frames, and flash rate. Usage: blank_check.py film.mp4"""
import subprocess, sys, numpy as np
f = sys.argv[1]; w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")); sw = 64 if h > w else 112; sh = round(h * sw / w / 2) * 2
v = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vf", f"scale={sw}:{sh}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8)
n = len(v) // (sw * sh); v = v[: n * sw * sh].reshape(n, -1).astype(np.float32); m = v.mean(1); print(n, "frames, mean light", round(float(m.mean()), 1))
blink = [i for i in range(4, n - 4) for a, b in [(min(m[i - 4:i].max(), m[i + 1:i + 5].max()), max(m[i - 4:i].min(), m[i + 1:i + 5].min()))] if m[i] < a * .6 - 1 or m[i] > b * 1.6 + 2]
d = np.abs(np.diff(v, axis=0)).mean(1); same = [i + 1 for i in range(n - 1) if d[i] == 0 and m[i] > 1]
print("blinks:", [(i, round(i / 60, 2), round(float(m[i]), 1)) for i in blink][:20]); print("repeated lit frames:", len(same), same[:20])
L = (v / 255) ** 2.2; worst = 0
for s in range(0, n - 60, 6):
    c = L[s:s + 60]; c = c.reshape(60, sh, sw)[:, : sh // 8 * 8, : sw // 8 * 8].reshape(60, sh // 8, 8, sw // 8, 8).mean((2, 4)).reshape(60, -1); k = np.zeros(c.shape[1]); ref = c[0].copy(); dr = np.zeros(c.shape[1])
    for x in c[1:]:
        up = (x - ref > .1) & (dr <= 0); dn = (ref - x > .1) & (dr >= 0); k += up | dn; dr = np.where(up, 1, np.where(dn, -1, dr)); ref = np.where(up | dn, x, np.where(dr > 0, np.maximum(ref, x), np.where(dr < 0, np.minimum(ref, x), ref)))
    q = float((k >= 7).mean()); worst = max(worst, q)
print(f"flashing more than 3 times a second: at most {worst * 100:.0f}% of the picture (limit 25%)")
