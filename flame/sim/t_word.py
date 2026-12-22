from fire import *
from PIL import Image, ImageDraw, ImageFont
a = dict(x.split("=") for x in sys.argv[3:]); g_ = lambda k, d: float(a.get(k, d))
nx, ny, nz = 448, 224, 72
f = Fire(nx, ny, nz, buoy=g_("buoy", 9), visc=1e-5, conf=g_("conf", .5), cool=g_("cool", 3.), diff=g_("diff", 1.6e-4), sponge=10)
im = Image.new("L", (nx * 4, ny * 4)); d = ImageDraw.Draw(im); ft = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 300); s_ = a.get("w", "ΠΟΡΦΥΡΑϹ"); b = d.textbbox((0, 0), s_, font=ft)
ft = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(300 * nx * 4 * .82 / (b[2] - b[0]))); b = d.textbbox((0, 0), s_, font=ft); d.text((nx * 2 - (b[0] + b[2]) / 2, ny * 4 * .74 - (b[1] + b[3]) / 2), s_, font=ft, fill=255)
m2 = torch.tensor(np.array(im.resize((nx, ny), Image.LANCZOS)), device=D).float() / 255; m2 = m2.flip(0)
mask = m2[None] * torch.exp(-(f.z.view(-1, 1, 1) / .022) ** 4)
nq = F.interpolate(torch.randn(1, 12, 9, 20, 40, device=D), size=f.n, mode="trilinear")[0]
def src(s, dt):
    q = (s.t * 9) % 12; i = int(q); w = q - i; n = nq[i] * (1 - w) + nq[(i + 1) % 12] * w; m = mask * (.5 + .5 * n).clamp(0, 1) * min(1, s.t * 3)
    s.Z = torch.maximum(s.Z, m * g_("fuel", .7)); s.K = s.K * (1 - m); s.u[0] += n * mask * dt * 14; s.u[2] += nq[(i + 5) % 12] * mask * dt * 14
at = [int(x) for x in a.get("at", "50,90").split(",")]; o = Stills("out/" + sys.argv[1], at); t0 = time.time()
for i in range(max(at) + 1):
    for _ in range(2): f.step(1 / 120 * g_("sp", 1), src)
    if o.want(i): o.add(tone(f.render(3, gain=g_("gain", 26), Tk=g_("Tk", 2050), form=0, absorb=g_("ab", .3), wide=g_("wide", 1), body=g_("body", .06))))
o.close(1); print("done", time.time() - t0, torch.cuda.max_memory_allocated() / 1e9)
