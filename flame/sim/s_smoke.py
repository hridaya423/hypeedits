"""Smoke off a dead match: a thin laminar thread that starts to curl, then the draw pulls it back down and in. Density baked as grey frames."""
from shape import *
a = dict(x.split("=") for x in sys.argv[3:]); g_ = lambda k, d: float(a.get(k, d)); ny = int(g_("ny", 448)); nx, nz = ny // 2 // 16 * 16, ny // 7 // 8 * 8; Y0 = .40 + .012; up = 1080 / ny
f = Fire(nx, ny, nz, buoy=0, visc=g_("visc", 2e-5), conf=g_("conf", .35), cool=0, diff=g_("diff", 6e-6), sponge=10); X, Y, Z_ = f.x.view(1, 1, -1), f.y.view(1, -1, 1), f.z.view(-1, 1, 1)
torch.manual_seed(11); nq = F.interpolate(torch.randn(1, 24, 5, 24, 12, device=D), size=f.n, mode="trilinear", align_corners=False)[0]
def noise(t, r, o): q = (t * r) % 12; i = int(q); w = q - i; w = w * w * (3 - 2 * w); return nq[o + i] * (1 - w) + nq[o + (i + 1) % 12] * w
draw = g_("draw", 2.75); warm = g_("warm", .25)
def src(s, dt):
    t = s.t; k = math.exp(-max(0, t - .5) * g_("fade", .35)) * (1 if t < draw else 0); wob = .003 * math.sin(t * 5.1) + .002 * math.sin(t * 11.3); r2 = (X - wob) ** 2 + Z_ ** 2
    s.S = torch.maximum(s.S, k * torch.exp(-r2 / g_("r", .0055) ** 2 - ((Y - Y0) / .008) ** 2))
    p = max(0, t - draw); suck = min(1, p / .9) ** 2
    if suck > 0: d = torch.sqrt(X ** 2 + (Y - Y0) ** 2 + Z_ ** 2) + .02; v = suck * g_("suck", .9); s.u = s.u * (1 - dt * 6 * suck) - dt * 6 * suck * v * torch.stack([X / d + 0 * Y, (Y - Y0) / d + 0 * X, Z_ / d + 0 * X * Y]).clamp(-1, 1) * (.12 / d).clamp(0, 1.6)
def force(s, u, dt):
    if s.t < draw: u[1] += dt * s.S * g_("b", 7.) ; h = ((Y - Y0) / .5).clamp(0, 1); u[0] += dt * noise(s.t, 1.6, 0) * h * g_("turb", .5); u[2] += dt * noise(s.t, 1.6, 12) * h * g_("turb", .5)
    return u
def ren(s):
    d = s.S.sum(0)[None, None] * s.h; d = F.interpolate(d, size=(H_, round(nx * up)), mode="bicubic", align_corners=False)[0, 0].clamp(0).flip(0); o = torch.zeros(H_, W_, device=D); x0 = (W_ - d.shape[1]) // 2; o[:, x0:x0 + d.shape[1]] = d; return o[None].expand(3, -1, -1) * g_("gain", 60)
at = [int(x) for x in a["at"].split(",")] if "at" in a else None; N = max(at) + 1 if at else int(g_("n", 222)); b = Bake("out/" + sys.argv[1], "out/" + sys.argv[1] if at else None)
for i in range(N):
    for k in range(2): f.step(1 / 120, src, force); f.Z.zero_(); f.K.zero_()
    if at is None or i in at: b.add(i, ren(f))
b.close()
