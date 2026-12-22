"""64 frames of one small flame as an 8 x 8 log-coded atlas, 144 x 256 cells, looped where it best meets itself. atlas.py dir first last out.jpg"""
import sys, numpy as np; from PIL import Image
d, a0, a1, o = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
A = {k: np.asarray(Image.open(f"out/{d}/{k:04d}.jpg").crop((888, 648 - 230, 888 + 144, 648 + 26))).astype(np.float32) for k in range(a0, a1 + 1)}
s = {k: v[::4, ::4, 0] for k, v in A.items()}; best = min(((sum(np.abs(s[a + i] - s[b + i]).mean() for i in (0, 4, 8)), a, b) for a in range(a0, a1 - 90) for b in range(a + 80, min(a + 150, a1 - 9))))
e, a, b = best; p = b - a; print("loop", a, b, "frames", p, "gap", round(e / 3, 2), "cells/s", round(64 * 60 / p, 3))
f = lambda x: (lambda i, u: A[i] * (1 - u) + A[min(i + 1, a1)] * u)(int(x), x % 1); n = 5; C = [f(a + i * p / 64) for i in range(64)]; C = [C[i] * (i + .5) / n + f(min(a1, b + i * p / 64)) * (1 - (i + .5) / n) if i < n else C[i] for i in range(64)]
Image.fromarray(np.concatenate([np.concatenate(C[r * 8:r * 8 + 8], 1) for r in range(8)], 0).round().clip(0, 255).astype(np.uint8)).save(o, quality=94, subsampling=0)
