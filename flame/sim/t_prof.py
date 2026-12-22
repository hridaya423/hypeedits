from fire import *
f = Fire(416, 240, 64, buoy=24, visc=1e-5, conf=1.1, cool=8, diff=8e-4, sponge=12); f.Z[20:40, 50:100, 100:300] = .3; f.u += torch.randn_like(f.u) * .1
def tm(n, fn, k=4):
    fn(); torch.cuda.synchronize(); t = time.time(); [fn() for _ in range(k)]; torch.cuda.synchronize(); print(f"{n:12s} {(time.time() - t) / k * 1000:7.1f} ms", flush=True)
u = f.u; g = f.grid(u, 1 / 120)
tm("step", lambda: f.step(1 / 120)); tm("grid", lambda: f.grid(u, 1 / 120)); tm("samp3", lambda: f.samp(u, g)); tm("pool27", lambda: F.max_pool3d(u[None], 3, 1, 1))
def sep(q): q = F.max_pool3d(q[None], (3, 1, 1), 1, (1, 0, 0)); q = F.max_pool3d(q, (1, 3, 1), 1, (0, 1, 0)); return F.max_pool3d(q, (1, 1, 3), 1, (0, 0, 1))[0]
tm("poolsep", lambda: sep(u)); tm("same", lambda: (sep(u) - F.max_pool3d(u[None], 3, 1, 1)[0]).abs().max().item()); tm("rfft3", lambda: torch.fft.rfftn(u, dim=(1, 2, 3))); U = torch.fft.rfftn(u, dim=(1, 2, 3)); tm("irfft3", lambda: torch.fft.irfftn(U, s=f.n, dim=(1, 2, 3)))
def conf():
    def d(q, ax): return (torch.roll(q, -1, ax) - torch.roll(q, 1, ax)) * .5
    w = torch.stack([d(u[2], 1) - d(u[1], 0), d(u[0], 0) - d(u[2], 2), d(u[1], 2) - d(u[0], 1)]); return w.norm(dim=0)
tm("curl", conf); tm("flame", lambda: f.flame()); tm("mul", lambda: u * 1.01)
