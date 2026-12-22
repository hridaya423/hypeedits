from s_voice import *; import time
f = Fire(416, 240, 64, buoy=24, visc=1e-5, conf=1.1, cool=8, diff=8e-4, sponge=12)
def src(s, dt): P, w = pts(s.t); m = splat3(s, P, w, .0055).clamp(0, 1); s.Z = torch.maximum(s.Z, m * .34); s.K = s.K * (1 - m)
for _ in range(50): f.step(1 / 120, src)
torch.cuda.synchronize(); t = time.time(); [f.step(1 / 120, src) for _ in range(6)]; torch.cuda.synchronize(); print("step", round((time.time() - t) / 6, 3))
kw = dict(gain=1.6, Tk=2100, form=0, absorb=.25, wide=1, body=.03, ns=3); f.render(4, **kw); t = time.time(); a = sum(f.render(4, **kw) for _ in range(3)) / 3; torch.cuda.synchronize(); print("table", round((time.time() - t) / 3, 3))
F0 = Fire.fast; g = open("fire.py").read()
import types, re; src0 = g.replace("        if not smoke: return s.fast", "        if False: return s.fast"); m = types.ModuleType("fire0"); exec(src0, m.__dict__)
t = time.time(); b = sum(m.Fire.render(f, 4, **kw) for _ in range(3)) / 3; torch.cuda.synchronize(); print("exact", round((time.time() - t) / 3, 3)); T = lambda x: tone(x); print("mean", a.mean().item(), b.mean().item(), "tone diff mean", (T(a) - T(b)).abs().mean().item(), "p99.9", (T(a) - T(b)).abs().flatten()[::7].quantile(.999).item())
