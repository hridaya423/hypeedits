"""Pack a scanned plaster into one linear texture: R,G = slope of the surface, B = tone. wall.py normal_gl.jpg diffuse.jpg x y out.png"""
import subprocess, sys, numpy as np
nf, df, x, y, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; S = 2048
rd = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vf", "format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(4096, 4096, 3).astype(np.float32)
c = lambda a: np.roll(a, (-y, -x), (0, 1))[:S, :S]
n = c(rd(nf)) / 127.5 - 1; s = n[..., :2] / np.maximum(n[..., 2:], .2); s -= s.mean((0, 1)); d = c(rd(df)).mean(2); d /= d.mean(); print("slope spread", s.std((0, 1)), "tone", d.std())
o = np.dstack([np.clip(128 + s * 160, 0, 255), np.clip((d - 1) * 1.2 * 128 + 128, 0, 255)]); o = (o + np.random.default_rng(1).random(o.shape)).clip(0, 255).astype(np.uint8)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{S}x{S}", "-i", "-", "-frames:v", "1", out], input=o.tobytes())
