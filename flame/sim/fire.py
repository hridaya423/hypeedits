"""3D diffusion-flame solver on the GPU. Mixture fraction Z burns on its stoichiometric surface; K carries heat loss, so old fire reddens and goes to smoke."""
import math, sys, os, subprocess, time
import numpy as np, torch
import torch.nn.functional as F
torch.set_grad_enabled(False)
D = "cuda"
ZST = .12

def bb(T):
    """blackbody RGB (linear), normalised so 1900 K is about 1 in red; T in kelvin"""
    T = T.clamp(400, 40000)
    lam = torch.tensor([610., 545., 460.], device=T.device).view(3, *([1] * T.dim())) * 1e-9
    c2 = 1.4388e-2
    r = torch.exp(-(c2 / lam) * (1 / T - 1 / 1900.))
    k = torch.tensor([1., .26, .030], device=T.device).view_as(lam)
    return r * k

class Fire:
    def __init__(s, nx, ny, nz, buoy=9., visc=0., conf=.25, cool=.6, diff=0., sponge=14, height=1.):
        s.rich = .55; s.n = (nz, ny, nx); s.h = height / ny; s.buoy, s.visc, s.conf, s.cool, s.diff = buoy, visc, conf, cool, diff
        s.u = torch.zeros(3, *s.n, device=D); s.Z = torch.zeros(s.n, device=D); s.K = torch.zeros(s.n, device=D); s.S = torch.zeros(s.n, device=D)
        z, y, x = [torch.arange(k, device=D, dtype=torch.float32) for k in s.n]
        s.x = ((x + .5) - nx / 2) * s.h; s.y = (y + .5) * s.h; s.z = ((z + .5) - nz / 2) * s.h
        s.gz, s.gy, s.gx = torch.meshgrid(z, y, x, indexing="ij")
        kz = torch.fft.fftfreq(nz, device=D).view(-1, 1, 1) * 2 * math.pi; ky = torch.fft.fftfreq(ny, device=D).view(1, -1, 1) * 2 * math.pi; kx = torch.fft.rfftfreq(nx, device=D).view(1, 1, -1) * 2 * math.pi
        s.k = (kx, ky, kz); s.k2 = kx * kx + ky * ky + kz * kz; s.k2[0, 0, 0] = 1
        cut = (kx.abs() < 3.0) & (ky.abs() < 3.0) & (kz.abs() < 3.0); s.cut = cut
        def ramp(n, a, b):
            i = torch.arange(n, device=D, dtype=torch.float32); w = torch.ones(n, device=D)
            if a: w = torch.minimum(w, (i / a).clamp(0, 1))
            if b: w = torch.minimum(w, ((n - 1 - i) / b).clamp(0, 1))
            return w * w * (3 - 2 * w)
        s.ramp = ramp; s.damp = ramp(nz, sponge, sponge).view(-1, 1, 1) * ramp(ny, 6, sponge * 2).view(1, -1, 1) * ramp(nx, sponge, sponge).view(1, 1, -1); s.dampZ = s.damp; s.burn = 0.
        s.t = 0.; s.soot = False
    def grid(s, u, dt):
        nz, ny, nx = s.n; c = dt / s.h
        return torch.stack([(s.gx - c * u[0] + .5) * 2 / nx - 1, (s.gy - c * u[1] + .5) * 2 / ny - 1, (s.gz - c * u[2] + .5) * 2 / nz - 1], -1)[None]
    def samp(s, q, g): return F.grid_sample(q[None], g, mode="bilinear", padding_mode="border", align_corners=False)[0]
    def advect(s, q, u, dt, mac=True):
        g = s.grid(u, dt); a = s.samp(q, g)
        if not mac: return a
        b = s.samp(a, s.grid(u, -dt)); r = a + .5 * (q - b)
        lo = -F.max_pool3d(-q[None], 3, 1, 1)[0]; hi = F.max_pool3d(q[None], 3, 1, 1)[0]
        lo = s.samp(lo, g); hi = s.samp(hi, g)
        return torch.minimum(torch.maximum(r, lo), hi)
    def flame(s, Z=None, K=None):
        """0..1 reaction temperature of the flamelet, less heat loss"""
        Z = s.Z if Z is None else Z; K = s.K if K is None else K
        T = torch.where(Z < ZST, Z / ZST, 1 - s.rich * ((Z - ZST) / (1 - ZST)).clamp(0, 1) ** .6)
        return T * torch.exp(-K)
    def step(s, dt, src=None, force=None):
        u = s.u
        if src: src(s, dt)
        T = s.flame()
        f = torch.zeros_like(u); f[1] = s.buoy * T
        if s.conf:
            def d(q, ax): return (torch.roll(q, -1, ax) - torch.roll(q, 1, ax)) * .5
            w = torch.stack([d(u[2], 1) - d(u[1], 0), d(u[0], 0) - d(u[2], 2), d(u[1], 2) - d(u[0], 1)]); m = w.norm(dim=0)
            g = torch.stack([d(m, 2), d(m, 1), d(m, 0)]); g = g / (g.norm(dim=0) + 1e-3)
            f += s.conf * torch.stack([g[1] * w[2] - g[2] * w[1], g[2] * w[0] - g[0] * w[2], g[0] * w[1] - g[1] * w[0]]) / s.h * .06
            del w, m, g
        u = u + dt * f
        if force: u = force(s, u, dt)
        u = s.advect(u, u, dt)
        exp = getattr(s, "expand", None)
        U = torch.fft.rfftn(u, dim=(1, 2, 3)); kx, ky, kz = s.k
        dv = U[0] * kx + U[1] * ky + U[2] * kz
        if exp is not None: dv = dv + 1j * torch.fft.rfftn(exp, dim=(0, 1, 2)) * s.h
        P = dv / s.k2; U[0] -= P * kx; U[1] -= P * ky; U[2] -= P * kz
        U *= s.cut
        if s.visc: U *= torch.exp(-s.visc * dt / s.h ** 2 * s.k2)
        u = torch.fft.irfftn(U, s=s.n, dim=(1, 2, 3)); del U, P, dv
        s.u = u * (1 - (1 - s.damp) * min(1, dt * 12))
        q = s.advect(torch.stack([s.Z, s.K, s.S] if s.soot else [s.Z, s.K]), s.u, dt)
        if s.diff:
            Q = torch.fft.rfftn(q, dim=(1, 2, 3)); Q *= torch.exp(-s.diff * dt / s.h ** 2 * s.k2); q = torch.fft.irfftn(Q, s=s.n, dim=(1, 2, 3))
        s.Z = (q[0] - s.burn * dt).clamp(0, 1) * (1 - (1 - s.dampZ) * min(1, dt * 90)); s.K = q[1].clamp(0, 8)
        if s.soot: s.S = q[2].clamp(0, 9) * (1 - (1 - s.damp) * min(1, dt * 20))
        hot = s.flame()
        s.K += dt * s.cool * (.25 + hot ** 3) * (s.Z > .004)
        s.K *= (1 - dt * .5 * (s.Z < .004).float())
        if s.soot: s.S += dt * .8 * s.Z * (hot < .35)
        s.t += dt
    def render(s, up=3, Tk=2100., gain=1., absorb=.3, smoke=0., light=None, form=.12, blue=0., ns=3, wide=1., body=.06):
        """emission integral along z, front to back, on a grid `up` times finer; returns 3 x H x W linear light, top row first"""
        nz, ny, nx = s.n; H, W = ny * up, nx * up; full = torch.zeros(3, H, W, device=D)
        A = (s.Z > .012) | (s.S > .012) if smoke else s.Z > .012
        if not A.any(): return full
        ys = A.any(2).any(0).nonzero()[:, 0]; xs = A.any(1).any(0).nonzero()[:, 0]; zs = A.any(2).any(1).nonzero()[:, 0]
        y0, y1 = max(0, ys[0].item() - 3), min(ny, ys[-1].item() + 4); x0, x1 = max(0, xs[0].item() - 3), min(nx, xs[-1].item() + 4); z0, z1 = max(0, zs[0].item() - 1), min(nz - 1, zs[-1].item() + 1)
        h, w = (y1 - y0) * up, (x1 - x0) * up; out = torch.zeros(3, h, w, device=D); tau = torch.zeros(h, w, device=D); dz = s.h * 60 / ns; F3 = [s.Z, s.K] + ([s.S] if smoke else [])
        if not smoke: return s.fast(out, tau, full, (y0, y1, x0, x1, z0, z1, h, w, up, dz), Tk, gain, absorb, form, blue, ns, wide, body)
        get = lambda i: F.interpolate(torch.stack([q[i, y0:y1, x0:x1] for q in F3])[None], size=(h, w), mode="bicubic", align_corners=False)[0]
        q0 = get(z0); bl = torch.tensor([.10, .24, 1.], device=D).view(3, 1, 1) * blue
        for i in range(z0, z1):
            q1 = get(i + 1)
            for u_ in range(ns):
                v = (u_ + torch.rand(h, w, device=D)) / ns; q = q0 + (q1 - q0) * v
                z = q[0].clamp(0, 1); k = q[1].clamp(0); t = s.flame(z, k)
                soot = torch.exp(-((z / ZST - 1.35) / (.42 * wide)) ** 2) + body * ((z / ZST - 1.2) / .8).clamp(0, 1)
                if form: f = ((k - form * .15) / form).clamp(0, 1); soot = soot * f * f * (3 - 2 * f)
                j = bb(500 + t * (Tk - 500)) * (soot * ((t - .2) / .25).clamp(0, 1))
                if blue: j = j + bl * (torch.exp(-((z / ZST - .95) / .3) ** 2) * (z > .02) * torch.exp(-k * 18))
                a = soot * absorb * dz
                if smoke: sm = q[2].clamp(0) * smoke; a = a + sm * dz; j = j + (light(sm) if light is not None else 0)
                out += j * (torch.exp(-tau) * dz); tau += a
            q0 = q1
        full[:, y0 * up:y1 * up, x0 * up:x1 * up] = out * (gain * 3.26 / bb(torch.tensor(float(Tk), device=D))[0].item())
        return full.flip(1)

def _fast(s, out, tau, full, box, Tk, gain, absorb, form, blue, ns, wide, body, NZ=2048, NK=768, KM=6.):
    """the same integral through a table of colour and opacity over mixture (as its root) and heat loss (as its root)"""
    y0, y1, x0, x1, z0, z1, h, w, up, dz = box; key = (Tk, absorb, form, blue, wide, body)
    if getattr(s, "lk", None) != key:
        z = (torch.linspace(0, 1, NZ, device=D) ** 2)[None]; k = ((torch.linspace(0, 1, NK, device=D) ** 2) * KM)[:, None]; t = s.flame(z, k); soot = torch.exp(-((z / ZST - 1.35) / (.42 * wide)) ** 2) + body * ((z / ZST - 1.2) / .8).clamp(0, 1); soot = soot.expand(NK, NZ)
        if form: f = ((k - form * .15) / form).clamp(0, 1); soot = soot * f * f * (3 - 2 * f)
        j = bb(500 + t * (Tk - 500)) * (soot * ((t - .2) / .25).clamp(0, 1))
        if blue: j = j + torch.tensor([.10, .24, 1.], device=D).view(3, 1, 1) * blue * (torch.exp(-((z / ZST - .95) / .3) ** 2) * (z > .02) * torch.exp(-k * 18))
        s.lut = torch.cat([j, (soot * absorb)[None]])[None]; s.lk = key
    A = torch.stack([s.Z, s.K]); get = lambda i: F.interpolate(A[None, :, i, y0:y1, x0:x1], size=(h, w), mode="bicubic", align_corners=False)[0]; S = [get(max(0, z0 - 1)), get(z0), get(min(z1, z0 + 1))]
    for i in range(z0, z1):
        S.append(get(min(z1, i + 2)))
        for u_ in range(ns):
            v = (u_ + torch.rand(h, w, device=D)) / ns; v2 = v * v; v3 = v2 * v; q = (S[0] * (1 - v) ** 3 + S[1] * (3 * v3 - 6 * v2 + 4) + S[2] * (3 * v + 3 * v2 - 3 * v3 + 1) + S[3] * v3) / 6; q[0].clamp_(0, 1); q[1].clamp_(0, KM).div_(KM); c = F.grid_sample(s.lut, q.sqrt_().mul_(2).sub_(1).permute(1, 2, 0)[None], mode="bilinear", padding_mode="border", align_corners=True)[0]
            out.addcmul_(c[:3], torch.exp(-tau)[None], value=dz); tau.add_(c[3], alpha=dz)
        S.pop(0)
    full[:, y0 * up:y1 * up, x0 * up:x1 * up] = out * (gain * 3.26 / bb(torch.tensor(float(Tk), device=D))[0].item())
    return full.flip(1)
Fire.fast = _fast

def tone(c, ex=1.):
    """film response per channel: red fills first, then green, then blue, as a real camera sees fire"""
    return (1 - torch.exp(-c * ex)).clamp(0, 1) ** (1 / 2.2)

class Out:
    """log-coded frames for the film, or a tone-mapped preview mp4"""
    def __init__(s, path, w, h, fps=60, crf=14): s.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", str(crf), "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    def add(s, img): s.p.stdin.write((img * 255 + torch.rand_like(img) * .999).clamp(0, 255).byte().permute(1, 2, 0).contiguous().cpu().numpy().tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()

class Stills:
    """keeps chosen frames only, for looking"""
    def __init__(s, path, at, scale=1): s.path, s.at, s.im, s.sc = path, at, [], scale
    def want(s, i): return i in s.at
    def add(s, img): s.im.append(F.interpolate(img[None], scale_factor=s.sc, mode="area")[0] if s.sc != 1 else img)
    def close(s, cols=2):
        from PIL import Image
        while len(s.im) % cols: s.im.append(torch.zeros_like(s.im[0]))
        rows = [torch.cat(s.im[i:i + cols], 2) for i in range(0, len(s.im), cols)]
        Image.fromarray((torch.cat(rows, 1) * 255).byte().permute(1, 2, 0).cpu().numpy()).save(s.path, quality=92)
