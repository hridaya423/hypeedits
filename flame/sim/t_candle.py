from fire import *
a = dict(x.split("=") for x in sys.argv[3:]); g_ = lambda k, d: float(a.get(k, d))
nx, ny, nz = 160, 224, 80
f = Fire(nx, ny, nz, buoy=g_("buoy", 16), visc=g_("visc", .003), conf=0, cool=g_("cool", 2.), diff=g_("diff", .005))
R = g_("R", .032); X, Y, Z_ = f.x.view(1, 1, -1), f.y.view(1, -1, 1), f.z.view(-1, 1, 1)
def src(s, dt):
    m = torch.exp(-(((X ** 2 + Z_ ** 2) / R ** 2 + ((Y - .13) / (R * 1.1)) ** 2) ** 2)); s.Z = torch.maximum(s.Z, m); s.K = s.K * (1 - m)
def gust(t): return g_("g", 4.) * math.exp(-((t - 1.3) / .2) ** 2) if .8 < t < 2.2 else 0.
def force(s, u, dt):
    g = gust(s.t)
    if g > .01: jet = torch.exp(-((Y - .2) / .16) ** 2 - (Z_ / .2) ** 2) * ((X + .33) / .1).clamp(0, 1) * ((.33 - X) / .1).clamp(0, 1); u[0] = u[0] + (g - u[0]) * jet * min(1, dt * 22)
    return u
o = Out("out/" + sys.argv[1] if "/" not in sys.argv[1] else sys.argv[1], nx * 3, ny * 3); t0 = time.time(); N = int(sys.argv[2])
for i in range(N):
    f.step(1 / 120, src, force); f.step(1 / 120, src, force); o.add(tone(f.render(3, gain=g_("gain", 14), Tk=g_("Tk", 2100), form=g_("form", .12), blue=g_("blue", .02))))
o.close(); print("done", time.time() - t0)
