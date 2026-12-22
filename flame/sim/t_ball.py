from fire import *
a = dict(x.split("=") for x in sys.argv[3:]); g_ = lambda k, d: float(a.get(k, d))
n = int(g_("n", 208)); f = Fire(n, n, n, buoy=g_("buoy", 5), visc=g_("visc", 1e-5), conf=g_("conf", .5), cool=g_("cool", 1.6), diff=g_("diff", 6e-5), sponge=10)
X, Y, Z_ = f.x.view(1, 1, -1), f.y.view(1, -1, 1) - .42, f.z.view(-1, 1, 1); r = (X ** 2 + Y ** 2 + Z_ ** 2).sqrt()
torch.manual_seed(int(g_("seed", 3)))
def noise(c, k):
    q = torch.randn(1, k, c, c, c, device=D); return F.interpolate(q, size=f.n, mode="trilinear", align_corners=False)[0]
w = noise(7, 1)[0] * .55 + noise(15, 1)[0] * .4 + noise(31, 1)[0] * .25
ball = torch.sigmoid((g_("r", .085) * (1 + .5 * w) - r) / .008); f.Z = ball.clone()
v = g_("v", 3.2) * (1 + .7 * w) * torch.exp(-(r / .13) ** 2); f.u = torch.stack([X * v, Y * v, Z_ * v]) / (r + .02) + noise(20, 3) * .5 * torch.exp(-(r / .12) ** 2)
def force(s, u, dt):
    s.expand = g_("ex", 9) * s.Z * s.flame() * math.exp(-s.t * 5); return u
o = Out("out/" + sys.argv[1], n * 3, n * 3); t0 = time.time()
for i in range(int(sys.argv[2])):
    for _ in range(2): f.step(1 / 120 * g_("sp", 1), None, force)
    o.add(tone(f.render(3, gain=g_("gain", 40), Tk=g_("Tk", 2100), form=0, smoke=g_("smoke", 6), absorb=g_("ab", 5))))
o.close(); print("done", time.time() - t0, torch.cuda.max_memory_allocated() / 1e9)
