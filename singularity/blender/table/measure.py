"""Fit the circle in a rendered still: strongest radial edge in [262,278] px per ray, trimmed least squares."""
import sys
import numpy as np
from PIL import Image


def fit(path, lo=262.0, hi=278.0):
    im = np.asarray(Image.open(path).convert("F"))
    cx, cy = 959.5, 539.5
    th = np.linspace(0, 2 * np.pi, 1440, endpoint=False)
    r = np.arange(lo - 1, hi + 1.25, 0.25)
    x = cx + np.outer(th * 0 + 1, r) * np.cos(th)[:, None]
    y = cy - np.outer(th * 0 + 1, r) * np.sin(th)[:, None]
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = x - x0, y - y0
    v = (im[y0, x0] * (1 - fx) * (1 - fy) + im[y0, x0 + 1] * fx * (1 - fy) + im[y0 + 1, x0] * (1 - fx) * fy + im[y0 + 1, x0 + 1] * fx * fy)
    g = np.abs(v[:, 8:] - v[:, :-8])
    rg = (r[8:] + r[:-8]) / 2
    i = g.argmax(1)
    strength = g[np.arange(len(th)), i]
    keep = (i > 0) & (i < g.shape[1] - 1) & (strength > max(6.0, np.percentile(strength, 30)))
    rad = rg[i]
    px, py = rad * np.cos(th), rad * np.sin(th)
    for _ in range(8):
        A = np.c_[2 * px[keep], 2 * py[keep], np.ones(keep.sum())]
        a, b, c = np.linalg.lstsq(A, px[keep] ** 2 + py[keep] ** 2, rcond=None)[0]
        R = np.sqrt(c + a * a + b * b)
        res = np.abs(np.hypot(px - a, py - b) - R)
        keep = (res < max(0.7, 2 * np.median(res[keep]))) & (strength > 6)
    return R, cx + a + 0.5, cy - b + 0.5, keep.sum() / len(th)


for p in sys.argv[1:]:
    R, x, y, frac = fit(p)
    print("%s radius=%.2f centre=(%.2f,%.2f) edge_coverage=%.0f%%" % (p.split("/")[-1], R, x, y, frac * 100))
