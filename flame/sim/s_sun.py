"""The real sun along the film's camera path: 304 A (chromosphere, the eruption) with 171 A (coronal loops), log-coded like the fire. s_sun.py out 0 [w=1920 h=1080 at=f,f path=path.json]"""
import torch, sys, json, math, numpy as np, os; from shape import *
a = dict(x.split("=") for x in sys.argv[3:]); g_ = lambda k, d: float(a.get(k, d)); WW, HH = int(g_("w", 1920)), int(g_("h", 1080)); path = json.load(open(a.get("path", "path.json"))); at = [int(x) for x in a["at"].split(",")] if "at" in a else None
if at: path = [q for q in path if q[0] in at]
elif "every" in a: path = path[::int(a["every"])]
import hashlib
def seq(d, t0, st):
    o, last = [], None
    for f_ in sorted(os.listdir(f"out/{d}")):
        p = f"out/{d}/{f_}"; h = hashlib.md5(open(p, "rb").read()).digest()
        if h != last: o.append((t0 + int(f_[:4]) * st, p)); last = h
    return o
fine = seq("sunf", 5., .4); coarse = [q for q in seq("sun304", 0., 1.) if q[0] > fine[-1][0] + .5]; A = fine + coarse; C1 = seq("sun171", 0., 2.)
from functools import lru_cache
@lru_cache(8)
def img(p): x = torch.tensor(np.asarray(Image.open(p)), device=D).float()[None, None] / 255; P = [x]; [P.append(F.avg_pool2d(P[-1], 2)) for _ in range(3)]; return P
def pick(L, m):
    i = max(0, min(len(L) - 2, sum(q[0] <= m for q in L) - 1)); u = min(1, max(0, (m - L[i][0]) / (L[i + 1][0] - L[i][0]))); return L[i][1], L[i + 1][1], u
yy, xx = torch.meshgrid(torch.arange(HH, device=D).float() + .5, torch.arange(WW, device=D).float() + .5, indexing="ij")
def look(L, m, X, Y, lod):
    p, q, u = pick(L, m); l0 = min(3, max(0, lod)); k = int(l0); f = l0 - k
    def s(p):
        P = img(p); g = torch.stack([X / 2048 - 1, Y / 2048 - 1], -1)[None]; r = F.grid_sample(P[k], g, mode="bicubic", align_corners=False)[0, 0]
        return r if f < .02 or k == 3 else r * (1 - f) + F.grid_sample(P[k + 1], g, mode="bicubic", align_corners=False)[0, 0] * f
    return (s(p) * (1 - u) + s(q) * u).clamp(0, 1)
b = Bake("out/" + sys.argv[1], "out/" + sys.argv[1] if at else None); torch.manual_seed(0)
for f_, V, cx, cy, m in path:
    X = cx + (xx - WW / 2) * V / HH; Y = cy + (yy - HH / 2) * V / HH; lod = math.log2(max(1, V / HH)); e = look(A, m, X, Y, lod); c = look(C1, m, X, Y, lod)
    r = torch.sqrt((X - 2048.5) ** 2 + (Y - 2048.5) ** 2) / 1580; edge = ((1.30 - r) / .22).clamp(0, 1); edge = edge * edge * (3 - 2 * edge); edge = edge * (torch.minimum(torch.minimum(X, 4096 - X), torch.minimum(Y, 4096 - Y)) / 150).clamp(0, 1)
    disc = torch.sigmoid((1.0 - r) * 160); e = (e - .06).clamp(0) / .94; c = (c - .05).clamp(0) / .95
    h = .18 * e + .82 * e ** 1.9 * 1.25; H = h * 1.15 + .42 * c ** 2.2; H = H * (disc + (1 - disc) * 1.15) * edge
    T = g_("T0", 1150) + g_("dT", 900) * H.clamp(0, 1.3); q = bb(T); q = q / q[0]; I = g_("gain", 4.4) * H ** g_("gam", 2.1) * (1 + 2.2 * (H - .85).clamp(0) ** 1.5) * (1 + .5 * min(1, max(0, math.log(V / 2000) / 1.27))); L = q * I
    b.add(f_ - path[0][0] if not at else 0, L)
    if len(b.log) % 100 == 1: print(f_, round(time.time() - b.t0), "s", flush=True)
b.close()
