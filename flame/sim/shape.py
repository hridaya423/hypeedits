"""Fire that burns on moving points. shape(name) returns points(t) -> (P [n,3] in frame heights, y up from the frame's foot, x and z centred; w [n] fuel 0..1)."""
from fire import *; import json
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
W_, H_ = 1920, 1080; Lk, Lm = 50., 60.

def splat3(f, P, w, r):
    nz, ny, nx = f.n; c = torch.stack([P[:, 0] / f.h + nx / 2 - .5, P[:, 1] / f.h - .5, P[:, 2] / f.h + nz / 2 - .5], 1); b = c.floor().long(); g = torch.zeros(nz * ny * nx, device=D)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                q = b + torch.tensor([dx, dy, dz], device=D); k = 1 - (c - q).abs(); ok = ((q >= 1) & (q < torch.tensor([nx - 1, ny - 1, nz - 1], device=D))).all(1)
                g.index_add_(0, (q[:, 2] * ny * nx + q[:, 1] * nx + q[:, 0])[ok], (k.prod(1) * w)[ok])
    g = g.view(1, 1, nz, ny, nx); k = max(1, int(round(r / f.h))); x = torch.arange(-2 * k, 2 * k + 1, device=D).float(); e = torch.exp(-(x / k) ** 2)
    for s in ((-1, 1, 1), (1, -1, 1), (1, 1, -1)): kk = e.view(1, 1, *s); g = F.conv3d(g, kk, padding=[(n - 1) // 2 for n in kk.shape[2:]])
    return g[0, 0]

def core2(P, w, r, col, depth=.35, zoom=1.):
    """hot points seen directly: 3 x H x W light"""
    x = P[:, 0] * H_ + W_ / 2; y = H_ - P[:, 1] * H_; g = torch.zeros(H_ * W_, device=D); a = w * torch.exp(P[:, 2] / depth)
    b0 = torch.stack([x, y], 1) - .5; b = b0.floor().long()
    for dx in (0, 1):
        for dy in (0, 1):
            q = b + torch.tensor([dx, dy], device=D); k = (1 - (b0 - q).abs()).prod(1); ok = (q[:, 0] >= 0) & (q[:, 0] < W_) & (q[:, 1] >= 0) & (q[:, 1] < H_); g.index_add_(0, (q[:, 1] * W_ + q[:, 0])[ok], (k * a)[ok])
    g = g.view(1, 1, H_, W_); k = max(1, int(r * 2.5)); t = torch.arange(-k, k + 1, device=D).float(); e = torch.exp(-(t / r) ** 2); e = e / e.sum(); g = F.conv2d(F.conv2d(g, e.view(1, 1, 1, -1), padding=(0, k)), e.view(1, 1, -1, 1), padding=(k, 0))[0, 0]
    return g[None] * torch.tensor(col, device=D).view(3, 1, 1)

def encode(acc):
    e = torch.log1p(acc.clamp(0) * Lk) / math.log1p(Lk * Lm); return (e * 255 + torch.rand_like(e) * .98 * (e > .002)).clamp(0, 255).byte().permute(1, 2, 0).cpu().numpy()

class Bake:
    def __init__(s, out, still=None):
        s.out, s.log, s.still, s.im = out, [], still, []; os.makedirs(out if not still else "out", exist_ok=True); s.ex = ThreadPoolExecutor(6); s.t0 = time.time()
    def add(s, i, acc):
        if s.still: s.im.append(F.interpolate(tone(acc)[None], scale_factor=.5, mode="area")[0]); return
        l = acc.sum(0); T = l.sum().item(); yy = torch.arange(acc.shape[1], device=D).float().view(-1, 1); xx = torch.arange(acc.shape[2], device=D).float().view(1, -1)
        s.log.append([i, T / 1e5, (l * xx).sum().item() / max(T, 1e-3), (l * yy).sum().item() / max(T, 1e-3)]); s.ex.submit(lambda e, p: Image.fromarray(e).save(p, quality=91, subsampling=0), encode(acc), f"{s.out}/{i + 1:04d}.jpg")
    def close(s, cols=2):
        s.ex.shutdown()
        if s.still:
            while len(s.im) % cols: s.im.append(torch.zeros_like(s.im[0]))
            Image.fromarray((torch.cat([torch.cat(s.im[i:i + cols], 2) for i in range(0, len(s.im), cols)], 1) * 255).byte().permute(1, 2, 0).cpu().numpy()).save(s.still, quality=92)
        else: json.dump(s.log, open(f"{s.out}/log.json", "w"))
        print("done", round(time.time() - s.t0), "s", round(torch.cuda.max_memory_allocated() / 1e9, 1), "GB")

def run(pts, dur, args, buoy=30, diff=8e-4, cool=6, fuel=.35, conf=1.1, gain=14, Tk=2100, ab=.25, body=.03, wide=1, rad=.009, ny=234, nz=96, warm=0., sp=1., core=None, corer=2.2, kick=None, swirl=10., floor=None, jet=None, coreT=2300):
    """args: name.jpg|dir 0 k=v ... ; at=10,40 keeps stills"""
    a = dict(x.split("=") for x in args[3:]); g_ = lambda k, d: type(d)(float(a[k])) if k in a else d
    buoy, diff, cool, fuel, conf, gain, Tk, ab, body, wide, rad, ny, nz, sp = [g_(k, v) for k, v in dict(buoy=buoy, diff=diff, cool=cool, fuel=fuel, conf=conf, gain=gain, Tk=Tk, ab=ab, body=body, wide=wide, rad=rad, ny=ny, nz=nz, sp=sp).items()]; coreT = g_('coreT', coreT); dur = g_('dur', float(dur)); corer = g_('corer', corer)
    corek = g_("core", core or 0.); nx = ny * 16 // 9; assert nx * 9 == ny * 16, 'the grid must be 16:9'; f = Fire(nx, ny, nz, buoy=buoy, visc=1e-5, conf=conf, cool=cool, diff=diff, sponge=12); up = max(1, round(1080 / ny))
    if "end" in a:
        p0, E = pts, float(a["end"]); pts = lambda t: (lambda q: (q[0], q[1] * max(0., min(1., (E - t) / .07 + 1))))(p0(t))
    torch.manual_seed(7); nq = F.interpolate(torch.randn(1, 14, 9, 18, 32, device=D), size=f.n, mode="trilinear", align_corners=False)[0]; T = [0.]
    def src(s, dt):
        P, w = pts(s.t - warm); m = (splat3(s, P, w, rad)).clamp(0, 1); q = (s.t * 10) % 14; i = int(q); k = q - i; n = nq[i] * (1 - k) + nq[(i + 1) % 14] * k; kk = kick(s.t - warm) if kick else 1.
        m = m * (.6 + .5 * n).clamp(0, 1) * kk; s.Z = torch.maximum(s.Z, m * fuel); s.K = s.K * (1 - m); s.u[0] += n * m * dt * swirl; s.u[2] += nq[(i + 5) % 14] * m * dt * swirl
        if jet: s.u[1] += m * dt * jet
    at = [int(x) for x in a["at"].split(",")] if "at" in a else None; N = max(at) + 1 if at else round(dur * 60); b = Bake("out/" + args[1], "out/" + args[1] if at else None)
    for _ in range(round(warm * 60)): f.step(1 / 60, src)
    for i in range(N):
        acc = 0; want = at is None or i in at
        for k in range(2):
            f.step(sp / 120, src)
            if want:
                im = f.render(up, gain=gain, Tk=Tk, form=0, absorb=ab, wide=wide, body=body, ns=3)
                if im.shape[1] != H_ or im.shape[2] != W_: im = F.interpolate(im[None], size=(H_, W_), mode="bicubic", antialias=True)[0].clamp(0)
                if corek: P, w = pts(f.t - warm); im = im + core2(P, w, corer, (bb(torch.tensor(float(coreT), device=D)) / bb(torch.tensor(float(coreT), device=D))[0] * corek * 10).tolist())
                acc = acc + im / 2
        if want: b.add(i, acc)
        if i % 60 == 0 and not at: print(i, round(time.time() - b.t0), "s", flush=True)
    b.close()

def spline(P, k):
    n = len(P); t = torch.linspace(0, n - 1.001, (n - 1) * k, device=D); i = t.long().clamp(0, n - 2); u = (t - i)[:, None]; g = lambda j: P[j.clamp(0, n - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
def text_points(s, width, cy, n, font="C:/Windows/Fonts/arialbd.ttf", depth=.02, seed=1):
    ft = ImageFont.truetype(font, 400); d = ImageDraw.Draw(Image.new("L", (8, 8))); b = d.textbbox((0, 0), s, font=ft); w, h = b[2] - b[0], b[3] - b[1]; im = Image.new("L", (w + 8, h + 8)); ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), s, font=ft, fill=255)
    m = torch.tensor(np.array(im), device=D).float().flatten(); torch.manual_seed(seed); i = torch.multinomial(m + 1e-9, n, replacement=True); y, x = i // im.width, i % im.width; k = width / im.width; r = lambda: torch.rand(n, device=D) - .5
    return torch.stack([(x + r() + .5 - im.width / 2) * k, cy + (im.height / 2 - y - r() - .5) * k, r() * depth], 1), x.float() / im.width

def strokes(L, step=.0009):
    """polylines [[(x, y), ...], ...] -> evenly spaced points and how far along the writing each lies"""
    P = []
    for l in L:
        q = torch.tensor(l, device=D).float(); q = torch.cat([q, torch.zeros(len(q), 1, device=D)], 1)
        s = spline(q, 60) if len(q) > 2 else q; d = (s[1:] - s[:-1]).norm(dim=1); c = torch.cat([torch.zeros(1, device=D), d.cumsum(0)]); n = max(2, int(c[-1].item() / step)); t = torch.linspace(0, c[-1].item(), n, device=D); i = torch.searchsorted(c, t).clamp(1, len(c) - 1); u = ((t - c[i - 1]) / (c[i] - c[i - 1]).clamp(1e-9))[:, None]; P.append(s[i - 1] * (1 - u) + s[i] * u)
    n = sum(map(len, P)); return torch.cat(P), torch.arange(n, device=D) / n
