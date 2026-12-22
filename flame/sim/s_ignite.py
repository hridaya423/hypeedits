from shape import *
a = dict(x.split("=") for x in sys.argv[3:]); g_ = lambda k, d: float(a.get(k, d)); ny = int(g_("ny", 288)); nx = ny * 16 // 9 // 16 * 16; nz = int(ny * .62) // 8 * 8
f = Fire(nx, ny, nz, buoy=g_("buoy", 4), visc=1e-5, conf=g_("conf", .9), cool=g_("cool", 1.2), diff=g_("diff", 1.5e-4), sponge=6); up = max(1, round(1080 / ny))
X, Y, Z_ = f.x.view(1, 1, -1), f.y.view(1, -1, 1) - .40, f.z.view(-1, 1, 1); r = (X ** 2 + Y ** 2 + Z_ ** 2).sqrt(); torch.manual_seed(int(g_("seed", 4)))
def no(c, k): return F.interpolate(torch.randn(1, k, c, c, int(c * 1.6), device=D), size=f.n, mode="trilinear", align_corners=False)[0]
n1, n2, n3 = no(6, 1)[0], no(14, 1)[0], no(34, 1)[0]; w = n1 * .5 + n2 * .45 + n3 * .35; V = no(26, 3)
R0 = g_("r", .05); f.Z = .9 * torch.sigmoid((R0 * (1 + .6 * w) - r) / .006); v = g_("v", 6) * (1 + .9 * w).clamp(.05) * torch.exp(-(r / (R0 * 2)) ** 2); f.u = torch.stack([X * v, Y * v, Z_ * v]) / (r + .01) + V * torch.exp(-(r / (R0 * 2)) ** 2)
f.rich = g_('rich', .1); f.K = (g_('k0', .5) * (n2 * .7 + n3 * .9)).clamp(0, 3)
def src(s, dt):
    k = math.exp(-s.t * g_("fk", 6)); m = torch.sigmoid((R0 * (1.3 + .7 * w) - r) / .01) * k; s.Z = torch.maximum(s.Z, m * .9); s.K = s.K * (1 - m * g_('hot', .3)) + dt * g_('kn', 0) * (nn(s.t)).clamp(0) 
nq = no(22, 8)
def nn(t): q = (t * 6) % 8; i = int(q); w_ = q - i; return nq[i] * (1 - w_) + nq[(i + 1) % 8] * w_
def force(s, u, dt):
    s.expand = g_("ex", 26) * s.Z.clamp(0, .6) * (s.flame() > .3) * math.exp(-s.t * g_("ek", 4)); return u
at = [int(x) for x in a["at"].split(",")] if "at" in a else None; N = max(at) + 1 if at else int(g_("n", 200)); b = Bake("out/" + sys.argv[1], "out/" + sys.argv[1] if at else None)
view = g_("view", 1.); up = max(1, round(1080 * view / ny)); s1, t1 = g_("s1", .07), g_("t1", .14)
def speed(i): return s1 + (1 - s1) * math.exp(-(i / 60 / t1) ** 2)
def frame(im):
    H, W = im.shape[1:]; h, w = round(H / view), round(W / view); y, x = round((H - h) * g_("cy", .5)), round((W - w) * g_("cx", .5)); im = im[:, y:y + h, x:x + w]
    return im if im.shape[1:] == (H_, W_) else F.interpolate(im[None], size=(H_, W_), mode="bicubic", antialias=True)[0].clamp(0)
for i in range(N):
    acc = 0; want = at is None or i in at; m = 2 if speed(i) > .3 else 1
    for k in range(m):
        f.step(speed(i) / 60 / m, src, force)
        if want: acc = acc + frame(f.render(up, gain=g_("gain", 5), Tk=g_("Tk", 2250), form=0, absorb=g_("ab", 1.6), body=g_("body", .05), ns=int(g_("ns", 3)))) / m
    if want: b.add(i, acc)
    if i % 30 == 0 and not at: print(i, round(time.time() - b.t0), "s", flush=True)
b.close()
