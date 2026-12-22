"""The build, one unbroken take: a match flame, five breaths, each one feeds it, the last puts it out. python s_breath.py out_dir cues.json q=1 from=0 to=.. (q = grid scale)"""
from fire import *; import json
a = dict(x.split("=") for x in sys.argv[3:]); g_ = lambda k, d: float(a.get(k, d)); C = json.load(open(sys.argv[2])); q = g_("q", 1)
ny = int(288 * q); nx = int(512 * q); nz = int(112 * q); f = Fire(nx, ny, nz, buoy=C.get('buoy', 15), visc=.003, conf=0, cool=2.2, diff=.004, sponge=int(16 * q))
X, Y, Z_ = f.x.view(1, 1, -1), f.y.view(1, -1, 1), f.z.view(-1, 1, 1); Y0 = C["y0"]; f.burn = C.get('burn', .06); f.damp = f.ramp(ny, 6, int(32 * q)).view(1, -1, 1) * f.ramp(nz, int(10 * q), int(10 * q)).view(-1, 1, 1); f.dampZ = f.damp * f.ramp(nx, int(48 * q), int(48 * q)).view(1, 1, -1)
torch.manual_seed(5); nq = F.interpolate(torch.randn(1, 24, 7, 14, 24, device=D), size=f.n, mode="trilinear", align_corners=False)[0]
def key(tab, t):
    for (t0, v0), (t1, v1) in zip(tab, tab[1:]):
        if t < t1: p = max(0, (t - t0) / (t1 - t0)); p = p * p * (3 - 2 * p); return v0 + (v1 - v0) * p
    return tab[-1][1]
def gust(t): return sum(b["v"] * min(1, max(0, (t - b["t"]) / b["rise"])) * min(1, max(0, (b["t"] + b["len"] - t) / b["fall"])) for b in C["breaths"])
def nz_at(t, r, o=0): z = (t * r) % 12; i = int(z); w = z - i; w = w * w * (3 - 2 * w); return nq[o + i] * (1 - w) + nq[o + (i + 1) % 12] * w
def src(s, dt):
    R = key(C["R"], s.t); st = key(C["fuel"], s.t); s.diff = key(C["diff"], s.t); s.visc = key(C['visc'], s.t); s.conf = key(C["conf"], s.t)
    if st <= 0: return
    n = nz_at(s.t, 3.) * key(C["rough"], s.t); m = st * torch.exp(-(((X ** 2 + Z_ ** 2) / R ** 2 * (1 + .5 * n).clamp(.4) + ((Y - Y0) / (R * .9)) ** 2) ** 2)); s.Z = torch.maximum(s.Z, m); s.K = s.K * (1 - m.clamp(0, 1))
def force(s, u, dt):
    g = gust(s.t)
    if g > .01:
        e = torch.exp(-((X + .1) / .75) ** 4 - ((Y - Y0 - .05) / .24) ** 4); n = nz_at(s.t, 9., 12); k = e * min(1, dt * 26)
        u[0] = u[0] + (g * (1 + .3 * n) - u[0]) * k; u[1] = u[1] + (g * .12 * n - u[1] * .3) * k
    return u
W_, H_ = 1920, 1080; up = max(1, round(1080 / ny)); os.makedirs(sys.argv[1], exist_ok=True); LOG = []
from PIL import Image; from concurrent.futures import ThreadPoolExecutor; ex = ThreadPoolExecutor(6)
Lk, Lm = 50., 60.
def save(L, p): Image.fromarray(L).save(p, quality=91, subsampling=0)
f0, f1, st_ = int(g_("from", 0)), int(g_("to", C["dur"] * 60)), int(g_("every", 1)); t0 = time.time()
for i in range(f1):
    acc = 0; want = i >= f0 and (i - f0) % st_ == 0
    for k in range(2):
        f.step(1 / 120, src, force)
        if want: acc = acc + f.render(up, gain=C["gain"], Tk=key(C["Tk"], f.t), form=.12, blue=.006, absorb=.3, body=key(C['body'], f.t), ns=3) / 2
    if want:
        if acc.shape[1] != H_: acc = F.interpolate(acc[None], size=(H_, W_), mode="bicubic", antialias=True)[0].clamp(0)
        lum = acc[0] + acc[1] + acc[2]; T = lum.sum().item(); yy = torch.arange(H_, device=D).float().view(-1, 1); xx = torch.arange(W_, device=D).float().view(1, -1)
        LOG.append([i, T / 1e5, (lum * xx).sum().item() / max(T, 1e-3), (lum * yy).sum().item() / max(T, 1e-3)])
        e = torch.log1p(acc * Lk) / math.log1p(Lk * Lm); e = (e * 255 + torch.rand_like(e) * .98 * (e > .002)).clamp(0, 255).byte().permute(1, 2, 0).cpu().numpy(); ex.submit(save, e, f"{sys.argv[1]}/{i + 1:04d}.jpg")
    if i % 60 == 0: print(i, round(time.time() - t0), "s", flush=True)
ex.shutdown(); json.dump(LOG, open(f"{sys.argv[1]}/log.json", "w")); print("done", time.time() - t0)
