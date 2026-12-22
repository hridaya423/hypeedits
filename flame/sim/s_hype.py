"""The hype cut's shapes. s_hype.py out|name.jpg 0 s=<shape> [k=v ...]. Every shape is a set of moving points in frame heights, y up from the frame's foot, x and z centred."""
from shape import *
a_ = dict(x.split("=") for x in sys.argv[3:]); name = a_.pop("s"); sys.argv = sys.argv[:3] + [f"{k}={v}" for k, v in a_.items()]
torch.manual_seed(4); R_ = lambda *n: torch.rand(*n, device=D); N_ = lambda *n: torch.randn(*n, device=D); lin = lambda a, b, n: torch.linspace(a, b, n, device=D); st = lambda *v: torch.stack(v, -1); tau = 2 * math.pi
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0., min(1., x))); oc = lambda x: 1 - (1 - max(0., min(1., x))) ** 3
def rx(P, a): c, s = math.cos(a), math.sin(a); return st(P[..., 0], P[..., 1] * c - P[..., 2] * s, P[..., 1] * s + P[..., 2] * c)
def ry(P, a): c, s = math.cos(a), math.sin(a); return st(P[..., 0] * c + P[..., 2] * s, P[..., 1], -P[..., 0] * s + P[..., 2] * c)
def rz(P, a): c, s = math.cos(a), math.sin(a); return st(P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2])
def put(P, y=.52, z=.35): return st(P[..., 0], P[..., 1] + y, P[..., 2] * z)
def line(P, n):
    """points at even spacing along a polyline"""
    d = (P[1:] - P[:-1]).norm(dim=1); c = torch.cat([torch.zeros(1, device=D), d.cumsum(0)]); t = lin(0, c[-1].item(), n); i = torch.searchsorted(c, t).clamp(1, len(c) - 1); u = ((t - c[i - 1]) / (c[i] - c[i - 1]).clamp(1e-9))[:, None]; return P[i - 1] * (1 - u) + P[i] * u, t / c[-1]
BT = 60 / 130
base = dict(buoy=20, rad=.0052, fuel=.34, nz=96, cool=8, gain=2.6, core=.9, corer=2.3, ny=216)

def helix():
    n = 9000; u = lin(-1, 1, n); k = 26; ru = lin(-.96, .96, k).repeat_interleave(260); rs = lin(-1, 1, 260).repeat(k); J = N_(2 * n + len(ru), 3) * .0018
    def f(t):
        w = 1.9 * t + .3; ph = u * 1.02 * tau * 1.25 + w; s = [st(u * .80, .135 * torch.cos(ph + q), .135 * torch.sin(ph + q)) for q in (0, 2.5)]; pr = ru * 1.02 * tau * 1.25 + w
        a, b = st(ru * .80, .135 * torch.cos(pr), .135 * torch.sin(pr)), st(ru * .80, .135 * torch.cos(pr + 2.5), .135 * torch.sin(pr + 2.5)); m = (rs[:, None] + 1) / 2; P = torch.cat([*s, a * (1 - m) + b * m]) + J
        g = oc(t / .30) * 1.1; x = torch.cat([u, u, ru]).abs(); w_ = torch.cat([torch.full((2 * n,), .8, device=D), torch.full((len(ru),), .38, device=D)]) * ((g - x) / .06).clamp(0, 1)
        e = torch.cat([u, u, ru]); cut = sm((t - .16) / .10) * (1 - sm((t - BT + .03) / .10)); hot = math.exp(-max(t - BT, 0) * 5) * (t > BT - .03); w_ = w_ * (1 - cut * torch.exp(-((e - .16) / .085) ** 2)) * (1 + 2.5 * torch.exp(-((e - .16).abs() - .11).abs() / .02) * cut) * (1 + 3.5 * hot * torch.exp(-((e - .16) / (.09 + .5 * max(t - BT, 0))) ** 2))
        P = rx(P, .3); P = rz(P, .30 - .10 * t); return put(P), w_
    return f, dict(gain=2.4)

def whale():
    S = [(0, .070, .052), (.012, .098, .072), (.05, .112, .084), (.18, .118, .090), (.32, .120, .096), (.45, .104, .088), (.58, .078, .064), (.72, .048, .036), (.84, .028, .018), (.93, .020, .010), (1., .010, .006)]
    q = torch.tensor(S, device=D).float(); s1 = lin(0, 1, 400); hh, ww = [torch.tensor(np.interp(s1.cpu().numpy(), q[:, 0].cpu().numpy(), q[:, i].cpu().numpy()), device=D).float() for i in (1, 2)]
    def surf(s, a): i = (s * 399).long().clamp(0, 399); return st(.62 - 1.24 * s, hh[i] * torch.sin(a) * torch.where(torch.sin(a) < 0, 1 - .22 * (s < .36).float(), torch.ones_like(s)) - .0 * s, ww[i] * torch.cos(a))
    rs = torch.tensor([.004, .02, .07, .14, .21, .28, .35, .42, .49, .56, .63, .70, .77, .84, .90], device=D); a = lin(0, tau, 420); rings = surf(rs.repeat_interleave(420), a.repeat(len(rs))); la = lin(0, tau, 13)[:-1]; ls = lin(0, .97, 1300); long = surf(ls.repeat(12), la.repeat_interleave(1300))
    def fan(P0, P1, P2, m=9, k=260): e = lin(0, 1, m).repeat_interleave(k)[:, None]; v = lin(0, 1, k).repeat(m)[:, None]; A, B, C_ = [torch.tensor(p, device=D).float() for p in (P0, P1, P2)]; return (A * (1 - v) + (B * (1 - e) + C_ * e) * v)
    fl = torch.cat([fan((-.575, 0, .0), (-.66, .012, z * .27), (-.76, .012, z * .19)) for z in (1, -1)] + [fan((-.575, 0, 0), (-.76, .012, z * .19), (-.675, 0, z * .01)) for z in (1, -1)]); fp = torch.cat([fan((.16, -.075, z * .08), (.10, -.16, z * .15), (.05, -.15, z * .14)) for z in (1, -1)])
    jaw = torch.cat([st(lin(.50, .22, 900), torch.full((900,), -.108, device=D) + .018 * lin(0, 1, 900) ** 2 - .012, z * lin(.006, .05, 900)) for z in (1, -1)]); eye = torch.tensor([[.20, -.045, .088]], device=D) + N_(260, 3) * .004
    P0 = torch.cat([rings, long, fl, fp, jaw, eye]); P0 = P0 + N_(*P0.shape) * .0014; W0 = torch.cat([torch.full((len(rings),), .42), torch.full((len(long),), .50), torch.full((len(fl),), .8), torch.full((len(fp),), .6), torch.full((len(jaw),), 1.), torch.full((260,), 1.)]).to(D); s0 = (.62 - P0[:, 0]) / 1.24
    ra = lin(-.62, .62, 700); 
    def f(t):
        P = P0.clone(); A = .008 + .062 * s0.clamp(0, 1.1) ** 2; P[:, 1] = P[:, 1] + A * torch.sin(tau * (s0 * .85 - t * 1.05) + .6); P = rz(rx(ry(P, -.50 + .16 * t), .38), .07 + .02 * math.sin(3 * t)); P = P * .98
        w = W0 * ((oc(t / .30) * 1.12 - s0) / .06).clamp(0, 1); Q, V = [], []
        for c in (.10, .26, .34, .42, .74, .90, .98):
            d = t - c
            if 0 < d < .7: r = .10 + .75 * d; Q.append(st(.56 + r * torch.cos(ra), .03 + r * torch.sin(ra), 0 * ra) + N_(700, 3) * .001); V.append(torch.full((700,), .5 * (1 - d / .7) ** 1.5, device=D))
        if Q: P = torch.cat([P - torch.tensor([.09, 0, 0], device=D), torch.cat(Q)]); w = torch.cat([w, torch.cat(V)])
        else: P = P - torch.tensor([.09, 0, 0], device=D)
        return put(P, .50, .6), w
    return f, dict(gain=2.2, cool=9, buoy=16)

def hole():
    n = 26000; a = R_(n) * tau; g = N_(n); v = R_(n); z = N_(n) * .004
    def f(t):
        k = sm((t - BT + .05) / .13); sg = .046 * (1 - k) + .011 * k; r = .245 + g * sg + .012 * math.exp(-max(t - BT, 0) * 9) * (t > BT); an = a - t * 2.6 * (.245 / r.clamp(.12)) ** 1.5; P = st(r * torch.cos(an), r * torch.sin(an) * .97, z)
        w = (.30 + .70 * (.5 - .5 * torch.sin(an + .5)) ** 1.3) * (.34 + .30 * k) * min(1, t / .06) * (.7 + .6 * v) * torch.exp(-(g / 1.9) ** 4); return put(P, .52, 1), w
    return f, dict(gain=2.4, buoy=5, cool=12, rad=.0045, nz=48, core=.55, corer=2.6)

def snake():
    u = lin(0, 1, 1200); c = u < .62; th = u / .62 * tau * 1.75; r = .29 - .15 * (u / .62) ** 1.3; coil = st(r * torch.cos(th), .225 + .085 * u / .62 - .115 * r / .30 * torch.sin(th), r * torch.sin(th)); v = ((u - .62) / .38).clamp(0, 1)
    i = int(.62 * 1199); p0 = coil[i]; K = torch.stack([coil[i - 60], p0] + [torch.tensor(q, device=D).float() for q in ((.05, .335, .10), (.035, .43, -.02), (-.02, .53, -.07), (.0, .65, -.05), (.0, .745, .02), (.0, .785, .09), (.0, .775, .16), (.0, .75, .21))]); neck, _ = line(spline(K, 80)[80:], 700); body = torch.cat([coil[:i], neck]); m = len(body); s = lin(0, 1, m); e = i / m
    rad_ = .006 + .036 * torch.minimum(s / .45, torch.ones_like(s)); hv = ((s - e) / (1 - e)).clamp(0, 1); hood = torch.exp(-((hv - .60) / torch.where(hv < .60, .15, .11)) ** 2) * .092 * (hv > 0) + torch.exp(-((hv - .93) / .05) ** 2) * .016; head = torch.exp(-((hv - .93) / .055) ** 2) * .010; rad_ = rad_ * (1 - .25 * hv) * (1 - sm(0)) + head; rad_ = torch.where(hv > .985, rad_ * .6, rad_)
    k = 16; an = lin(0, tau, k + 1)[:-1]; tg = torch.cat([body[1:] - body[:-1], body[-1:] - body[-2:-1]]); tg = tg / tg.norm(dim=1, keepdim=True); up = torch.where((s < e)[:, None], torch.tensor([0, 1., 0], device=D), torch.tensor([1., 0, 0], device=D)).expand_as(tg); s1 = torch.cross(tg, up, dim=1); s1 = s1 / s1.norm(dim=1, keepdim=True).clamp(1e-4); s2 = torch.cross(tg, s1, dim=1)
    ln = torch.cat([body + s1 * (rad_ * math.cos(q))[:, None] + s2 * ((rad_ + hood) * math.sin(q))[:, None] for q in an.tolist()]); ri = torch.arange(10, m, 34, device=D); ra = lin(0, tau, 130); rg = torch.cat([body[j] + s1[j] * (rad_[j] * torch.cos(ra))[:, None] + s2[j] * ((rad_[j] + hood[j]) * torch.sin(ra))[:, None] for j in ri.tolist()])
    tg_ = torch.cat([st(torch.full((160,), 0., device=D) + q * lin(0, 1, 160) ** 2 * .018, .742 - .012 * lin(0, 1, 160), .215 + .075 * lin(0, 1, 160)) for q in (-1, 1)]); ey = torch.cat([st(torch.full((130,), q, device=D), torch.full((130,), .782, device=D), torch.full((130,), .150, device=D)) + N_(130, 3) * .003 for q in (-.036, .036)]); P0 = torch.cat([ln, rg, tg_, ey]); P0 = P0 + N_(*P0.shape) * .0012; S0 = torch.cat([s.repeat(k), s[ri].repeat_interleave(130), torch.ones(580, device=D)]); W0 = torch.cat([torch.full((len(ln),), .22, device=D), torch.full((len(rg),), .26, device=D), torch.full((320,), .7, device=D), torch.full((260,), 1.4, device=D)]); E0 = ((S0 - e) / (1 - e)).clamp(0, 1); DR = N_(*P0.shape)
    def f(t):
        P = P0.clone(); lunge = math.exp(-((t - BT) / .08) ** 2) if t < BT else math.exp(-(t - BT) * 2.2); sw = .025 * math.sin(t * 5); P[:, 0] += E0 ** 2 * sw; P[:, 2] += E0 ** 2 * .20 * lunge; P[:, 1] -= E0 ** 2 * .05 * lunge
        P = ry(P - torch.tensor([0, .5, 0], device=D), -1.0 + .40 * t); w = W0 * ((oc(t / .28) * 1.1 - S0) / .05).clamp(0, 1); return put(P * 1.02, .49, .6), w
    return f, dict(gain=2.2, cool=9, buoy=16)

def storm():
    m, q = 520, 90; r0 = .06 + .70 * R_(m) ** .85; arm = torch.randint(0, 4, (m,), device=D).float(); on = (R_(m) < .86).float(); a0 = on * (arm * tau / 4 - 2.5 * torch.log(r0 / .05) + N_(m) * (.10 + .22 * R_(m))) + (1 - on) * R_(m) * tau; ln = (.25 + .85 * R_(m)) * (.10 / r0.clamp(.10)) ** .35; v = lin(0, 1, q); A = (a0[:, None] + ln[:, None] * (v - .5)[None]).reshape(-1); r = (r0[:, None] * torch.exp(-(ln[:, None] * (v - .5)[None]) / 2.5)).reshape(-1); W = (torch.sin(v * math.pi)[None] * (.25 + .75 * R_(m) ** 2)[:, None]).reshape(-1); j = N_(m * q, 2) * .0022
    def f(t):
        an = A + 2.4 / (r / .12) ** .55 * t * 1.25; k = .80 + .20 * oc(t / .5); x, y = r * k * torch.cos(an), r * k * torch.sin(an); P = st(x + j[:, 0], y * .60 + .035 * torch.exp(-((r - .07) / .05) ** 2) + j[:, 1], y * .2); P = rz(P, -.14)
        return put(P, .50, 1), W * (.22 + .75 * torch.exp(-((r - .085) / .05) ** 2) + .25 * (1 - r / .76).clamp(0, 1)) * ((oc(t / .3) * 1.1 - r / .76) / .1).clamp(0, 1) * 1.3
    return f, dict(gain=2.2, buoy=6, cool=10, nz=64, core=.7, corer=2.)

def ribbon():
    K = [(-.21, .13), (-.10, .33), (.035, .56), (.135, .76), (.10, .875), (0, .905), (-.10, .875), (-.135, .76), (-.035, .56), (.10, .33), (.21, .13)]; P = torch.tensor([(x, y - .52, (.06 if i < 5 else -.06) * math.cos(i / 10 * math.pi)) for i, (x, y) in enumerate(K)], device=D).float(); C, s = line(spline(P, 90), 2600); g = torch.cat([C[1:] - C[:-1], C[-1:] - C[-2:-1]]); g = g / g.norm(dim=1, keepdim=True)
    nr = st(g[:, 1], -g[:, 0], 0 * g[:, 0]); nr = nr / nr.norm(dim=1, keepdim=True); m = 11; o = lin(-1, 1, m); wd = .046; L = torch.cat([C + nr * (q * wd) + torch.tensor([0, 0, .02], device=D) * q for q in o.tolist()]); e = o.repeat_interleave(2600).abs(); S = s.repeat(m); L = L + N_(*L.shape) * .0013
    def f(t): P = ry(L * 1.04, .55 * math.cos(t * 2.4) * (1 if t < 9 else 0)); return put(P, .50, .6), ((oc(t / .42) * 1.05 - S) / .03).clamp(0, 1) * torch.where(e > .95, .95, .24)
    return f, dict(gain=2.4, buoy=20)

RAD = dict(UpLeg=(.052, .036), Leg=(.036, .021), Foot=(.024, .018), ToeBase=(.018, .008), HipJoint=(.05, .052), Spine=(.072, .084), Spine1=(.084, .092), Neck=(.030, .028), Neck1=(.028, .03), Head=(.03, .03), Shoulder=(.04, .040), Arm=(.034, .026), ForeArm=(.026, .015), Hand=(.017, .010))
def body(file, rate, t0, yaw, turn=0., h=.70, lit=.30, tilt=0.):
    M_ = json.load(open(file)); F_ = torch.tensor(M_["frames"], device=D).float(); J_ = F_[0]; nm = {}
    for p, k, a, b in M_["bones"]: nm[a if a != "Site" else b + "End"] = k; nm.setdefault(b, p)
    ix = lambda s: nm[s]; bones = []
    for s in ("Left", "Right"): bones += [(s + "UpLeg", s + "Leg", .050, .034), (s + "Leg", s + "Foot", .036, .020), (s + "Foot", s + "ToeBase", .022, .016), (s + "Arm", s + "ForeArm", .030, .024), (s + "ForeArm", s + "Hand", .024, .014), (s + "Hand", s + "HandIndex1", .016, .010), (s + "Shoulder", s + "Arm", .034, .036)]
    k = 7; seg = []; W = []
    for a, b, r0, r1 in bones:
        v = lin(0, 1, 420); 
        for q in range(k): seg.append((ix(a), ix(b), v, r0 + (r1 - r0) * v, q / k * tau, 0)); W.append(torch.full((420,), .26, device=D))
        for e in (.02, .5, .98): an = lin(0, tau, 160); seg.append((ix(a), ix(b), torch.full((160,), e, device=D), torch.full((160,), r0 + (r1 - r0) * e, device=D), None, an)); W.append(torch.full((160,), .30, device=D))
    W = torch.cat(W); tv = lin(0, 1, 500); T_ = [(0, .085, .055), (.22, .072, .05), (.5, .090, .062), (.8, .115, .066), (.95, .10, .055), (1.0, .045, .04)]; tq = np.array(T_); tw, td = [torch.tensor(np.interp(tv.cpu().numpy(), tq[:, 0], tq[:, i]), device=D).float() for i in (1, 2)]
    ta = lin(0, tau, 13)[:-1]; ra = lin(0, tau, 420); rs = [0, 95, 190, 285, 380, 470]; ha, hb = lin(0, tau, 300), lin(0, math.pi, 8)[1:-1]; W = torch.cat([W, torch.full((12 * 500,), .24, device=D), torch.full((len(rs) * 420,), .28, device=D), torch.full((6 * 300 + 7 * 200 + 6 * 120,), .30, device=D)]); jit = None
    nose = 0
    def at(t):
        nonlocal jit; i = max(0., min(len(F_) - 1.001, t0 + t * 60 * rate)); a = int(i); X = F_[a] * (1 - (i - a)) + F_[a + 1] * (i - a); O = []
        lat = X[ix("RightUpLeg")] - X[ix("LeftUpLeg")]; lat = lat / lat.norm()
        for (p, q, v, r, an, ra_) in seg:
            A, B = X[p], X[q]; d = B - A; d = d / d.norm().clamp(1e-5); e1 = torch.linalg.cross(d, lat); e1 = e1 / e1.norm().clamp(1e-3); e2 = torch.linalg.cross(d, e1); c = A + (B - A) * v[:, None]; O.append(c + e1 * (r * (math.cos(an) if an is not None else torch.cos(ra_)))[:, None] + e2 * (r * (math.sin(an) if an is not None else torch.sin(ra_)))[:, None])
        H0 = (X[ix("LeftUpLeg")] + X[ix("RightUpLeg")]) / 2; H1 = (X[ix("LeftArm")] + X[ix("RightArm")]) / 2; sl = X[ix("RightArm")] - X[ix("LeftArm")]; sl = sl / sl.norm(); up = H1 - H0; hd = X[ix("HeadEnd")] if "HeadEnd" in nm else H1 + up * .45; nk = H1 + (hd - H1) * .18; upn = up / up.norm()
        def tor(v, a_, w_, d_): s_ = lat * (1 - v)[:, None] + sl * v[:, None]; s_ = s_ / s_.norm(dim=1, keepdim=True); f_ = torch.linalg.cross(upn.expand_as(s_), s_); return H0 + (H1 + upn * .02 - H0) * v[:, None] + s_ * (w_ * torch.cos(a_))[:, None] + f_ * (d_ * torch.sin(a_))[:, None]
        O += [tor(tv, torch.full_like(tv, q), tw, td) for q in ta.tolist()] + [tor(torch.full_like(ra, tv[j].item()), ra, torch.full_like(ra, tw[j].item()), torch.full_like(ra, td[j].item())) for j in rs]
        dn = (hd - H1); dn = dn / dn.norm(); c = H1 + dn * .175; s_ = sl; f_ = torch.linalg.cross(dn, s_); f_ = f_ / f_.norm()
        O += [c + dn * (.070 * math.cos(q)) + (s_ * torch.cos(ha)[:, None] * .050 + f_ * torch.sin(ha)[:, None] * .060) * math.sin(q) for q in hb.tolist()] + [c + dn * (.070 * torch.cos(lin(0, math.pi, 200)))[:, None] + (s_ * .050 * math.cos(q) + f_ * .060 * math.sin(q)) * torch.sin(lin(0, math.pi, 200))[:, None] for q in lin(0, tau, 8)[:-1].tolist()]
        O += [H1 + dn * lin(.0, .115, 120)[:, None] + s_ * .030 * math.cos(q) + f_ * .032 * math.sin(q) for q in lin(0, tau, 7)[:-1].tolist()]
        P = torch.cat(O)
        if jit is None: jit = N_(*P.shape) * .0016
        return P + jit
    def f(t): P = at(t); hy = P[:, 1]; w = W * lit / .30 * ((oc(t / .28) * 1.12 - hy) / .05).clamp(0, 1); P = ry(P, yaw + turn * t) * h; return st(P[:, 0], P[:, 1] + .17, P[:, 2] * .6), w
    return f
def walker():
    g = body("walk.json", 1.25, 14, 1.28, 0., h=.73)
    def f(t): u = max(0., t - BT + .04); q = u - .12 * (1 - math.exp(-u / .12)); P, w = g(q); P2, w2 = g(9.) if t > 9 else (P, w); on = sm(u / .10); return P, torch.full_like(w, 0).add(W_(P, t)) * (.16 + .84 * on * (1 + 1.2 * math.exp(-u * 5)))
    def W_(P, t): return g(9.)[1] * ((oc(t / .22) * 1.12 - (P[:, 1] - .17) / .70) / .05).clamp(0, 1)
    return f, dict(gain=2.3, buoy=18, nz=120)
def runner(): return body("run.json", .62, 2, 1.05, .2), dict(gain=2.3, buoy=18, nz=120)
def flip(): return body("flip.json", 1.0, 8, 1.15, .1, h=.56), dict(gain=2.3, buoy=18, nz=120)

def zeta():
    Z = json.load(open("zeta.json")); T_ = torch.tensor(Z["t"], device=D).float(); X = torch.tensor(Z["re"], device=D).float(); Y = torch.tensor(Z["im"], device=D).float(); L = st(X, Y, (T_ - 31) / 31 * 4.6); C, _ = line(L, 30000); C = C + N_(*C.shape) * .008; al = (C[:, 2] / 4.6 + 1) / 2; ax = st(0 * lin(0, 1, 5000), 0 * lin(0, 1, 5000), lin(-4.75, 4.75, 5000)) + N_(5000, 3) * .008; aa = (ax[:, 2] / 4.6 + 1) / 2
    zz = torch.tensor([(z - 31) / 31 * 4.6 for z in Z["zeros"]], device=D); B_ = torch.cat([st(0 * R_(260), 0 * R_(260), torch.full((260,), q.item(), device=D)) + N_(260, 3) * .045 for q in zz]); ba = (B_[:, 2] / 4.6 + 1) / 2
    def f(t):
        k = sm((t - .62) / .62); k = k * k * (3 - 2 * k); an = -.10 * math.sin(t * 2) + (math.pi / 2 - .22) * k; hit = max(0., t - .92); P = torch.cat([C, ax, B_]); P = P - torch.tensor([1., 0, 0], device=D) * (1 - k); P = ry(P, an); P = rx(P, .20 * k); s = .150 + .020 * k; P = P * torch.tensor([s, s, .15 * s * 1.0], device=D)
        g = oc(t / .75) * 1.05; pr = ((hit / .30) * 1.1 - (aa - .5).abs() * 2) if t > .92 else torch.full_like(aa, -1.); pb = ((hit / .30) * 1.1 - (ba - .5).abs() * 2) if t > .92 else torch.full_like(ba, -1.)
        w = torch.cat([((g - al) / .02).clamp(0, 1) * (.50 - .24 * sm(hit / .3)), (pr / .05).clamp(0, 1) * .9, (pb / .05).clamp(0, 1) * (1.0 + 1.5 * math.exp(-hit * 5))]); return st(P[:, 0], P[:, 1] + .51, P[:, 2]), w
    return f, dict(gain=2.2, buoy=16, nz=96, cool=9, rad=.0046)

def twist():
    n = 26000; s = R_(n); arm = torch.randint(0, 6, (n,), device=D).float(); j = N_(n, 3) * .0035
    def f(t):
        k = sm((t - .02) / .46); y = (s - .5) * .74; w0 = .055 + .30 * (y.abs() / .37) ** 1.35; r = w0 * (1 - .92 * k * torch.exp(-(y / .20) ** 2)); a = arm * tau / 6 + y * 11 * (1 + .8 * k) - (t * 7 + 9 * k * t * torch.exp(-(y / .16) ** 2)); P = st(r * torch.cos(a), y + .13 * r * torch.sin(a), r * torch.sin(a)) + j
        b = torch.exp(-(y / .035) ** 2) * 3.0 * sm((t - .36) / .10) * (1 + 2 * math.exp(-max(t - BT, 0) * 6)); return put(P, .52, .8), (.30 + .55 * (1 - (y.abs() / .37)) + b) * min(1, t / .07) * (.45 + .55 * (torch.sin(a) > -.2).float())
    return f, dict(gain=2.2, buoy=6, nz=120, cool=11, core=.7)

def pnp():
    P, u = text_points("P = NP?", .98, .52, 42000, depth=.03); ft_ = u > .815
    def f(t): return P, (((t / .22) * 1.1 - u) / .05).clamp(0, 1) * torch.where(ft_, .55 + .45 * abs(math.sin(t * 9)), .32)
    return f, dict(gain=2.0, nz=48, core=.6, buoy=24)

def pill():
    r, l = .135, .30; an = lin(0, tau, 23)[:-1]; v = lin(-1, 1, 1500)
    def prof(q): x = q * (l + r); e = (x.abs() - l).clamp(0); return x, torch.sqrt((r * r - e * e).clamp(0))
    x, rr = prof(v); L = torch.cat([st(x, rr * math.cos(q), rr * math.sin(q)) for q in an.tolist()]); ra = lin(0, tau, 620); R = []
    for q in (-.97, -.9, -.8, -.69, -.55, -.4, -.25, -.12, .12, .25, .4, .55, .69, .8, .9, .97): a, b = prof(torch.tensor([q], device=D)); R.append(st(torch.full_like(ra, a.item()), b.item() * torch.cos(ra), b.item() * torch.sin(ra)))
    bd = torch.cat([st(torch.full_like(ra, q), 1.05 * r * torch.cos(ra), 1.05 * r * torch.sin(ra)) for q in lin(-.012, .012, 7).tolist()]); P0 = torch.cat([L, torch.cat(R), bd]); P0 = P0 + N_(*P0.shape) * .0014; right = P0[:, 0] > 0; W = torch.cat([torch.full((len(L),), .26, device=D), torch.full((len(R) * 620,), .30, device=D), torch.full((len(bd),), .9, device=D)]) * torch.where(right, 1., .45)
    def f(t): P = rx(P0, t * 2.2); P = ry(P, .5 - .5 * t); P = rz(P, .52 + .28 * t); return put(P * 1.22, .52, .8), W * ((oc(t / .30) * 1.1 - (P0[:, 0].abs() / (l + r))) / .06).clamp(0, 1)
    return f, dict(gain=2.3, buoy=18, nz=120)

def planet():
    an = lin(0, tau, 700); S = [st(math.cos(q) * torch.cos(an), torch.full_like(an, math.sin(q)), math.cos(q) * torch.sin(an)) for q in lin(-1.4, 1.4, 13).tolist()]; S += [ry(st(torch.cos(an), torch.sin(an), 0 * an), q) for q in lin(0, math.pi, 10)[:-1].tolist()]; S = torch.cat(S) * .20; g = torch.cat([st(q * torch.cos(an), 0 * an, q * torch.sin(an)) for q in lin(.285, .43, 9).tolist()]); torch.manual_seed(9); n = 46; O = st(R_(n) * 1.7 - .85, R_(n) * .84 - .42, 0 * R_(n)); O = O[(O[:, 0].abs() > .42) | (O[:, 1].abs() > .27)]; k = len(O); sz = .008 + .022 * R_(k) ** 2; bn = lin(0, tau, 160); m = (O[:, None] + st(torch.cos(bn), torch.sin(bn), 0 * bn)[None] * sz[:, None, None]).reshape(-1, 3); od = R_(k).repeat_interleave(160)
    def f(t):
        a = rx(ry(S, t * 1.1), .42); b = rx(g, .42); front = (b[:, 2] > 0) | ((b[:, 0] ** 2 + b[:, 1] ** 2) > .201 ** 2); P = torch.cat([rz(a, -.32), rz(b, -.32), m * (1 + .10 * t)]) ; P = P + N_(1, 3) * 0
        w = torch.cat([torch.where(a[:, 2] > -.02, .42, .06) * min(1, t / .08), torch.where(front, .5, 0.) * sm(t / .15), .5 * ((t / .55 - od) / .05).clamp(0, 1)]); return put(P, .53, .8), w
    return f, dict(gain=2.3, buoy=14, nz=120, cool=9)

def voice():
    n = 45; k = 900; x = lin(-.80, .80, n); v = R_(n * k) * 2 - 1; J = N_(n * k, 2) * .0016; X = x.repeat_interleave(k); R = R_(n); SYL = [(.02, .20, .95), (.24, .15, .6), (.42, .24, 1.), (.74, .15, .7), (.92, .30, 1.), (1.3, .3, .8)]
    def f(t):
        q = t - BT - x.abs() * .22; e = sum(a * torch.exp(-((q - c - d / 2) / (d * .42)) ** 2) for c, d, a in SYL) * (q > 0); w = .55 + .45 * torch.sin(x * 31 + t * 9 + R * 6) * torch.sin(x * 13 - t * 6); h = (.0035 + .33 * e * w * (1 - .55 * (x / .84) ** 2)).repeat_interleave(k); on = ((oc(t / .25) * 1.05 - X.abs() / .8) / .05).clamp(0, 1)
        return st(X + J[:, 0], .50 + v * h, J[:, 1]), (h / .30).clamp(.05, 1) ** .5 * on
    return f, dict(gain=2.6, buoy=24, rad=.0055, nz=64, cool=7, corer=2.4)

def scroll():
    from s_word import pts as wp
    return lambda t: wp(t, .72), dict(rad=.005, gain=2.4, core=.32, corer=2.4, fuel=.32, cool=7, buoy=26, ny=234)

def go():
    U = .0445; G9 = "ABCDEFGHJKLMNOPQRST"; M_ = json.load(open("go37.json")); XY = [((G9.index(p[0]) - 9) * U, (int(p[1:]) - 10) * U) for _, p in M_]; g = lin(-9 * U, 9 * U, 700); L = torch.cat([st(g, torch.full_like(g, i * U), 0 * g) for i in range(-9, 10)] + [st(torch.full_like(g, i * U), g, 0 * g) for i in range(-9, 10)]); L = L + N_(*L.shape) * .0009
    q = 420; S, W, O, B = [], [], [], []
    for i, ((c, _), (x, y)) in enumerate(zip(M_, XY)):
        a = R_(q) * tau; r = U * .46 * (torch.sqrt(R_(q)) if c == "W" else (.86 + .14 * R_(q))); S.append(st(x + r * torch.cos(a), y + r * torch.sin(a), 0 * a + .012)); W.append(torch.full((q,), .34 if c == "W" else .30, device=D)); O.append(torch.full((q,), i / 36 * .34, device=D))
    n = 5200; a = R_(n) * tau; r = U * .50 * torch.sqrt(R_(n)); x, y = XY[-1]; H_s = st(x + r * torch.cos(a), y + r * torch.sin(a), 0 * a); S36, W36, O36 = torch.cat(S[:-1]), torch.cat(W[:-1]), torch.cat(O[:-1]); ra = R_(6000) * tau; rj = N_(6000) * .003; c37 = torch.tensor([x, y, 0.], device=D)
    def f(t):
        d = max(0., t - BT + .02); on = float(t > BT - .02); R = .03 + 1.1 * d; ring = st(x + (R + rj) * torch.cos(ra), y + (R + rj) * torch.sin(ra), 0 * ra); P = torch.cat([L, S36, H_s, ring]); rl = L[:, :2].norm(dim=1); dm = 1 - .45 * on * math.exp(-d * 2)
        w = torch.cat([.085 * ((oc(t / .22) * 1.1 - rl / .58) / .06).clamp(0, 1) * dm + .5 * on * torch.exp(-((((L - c37).norm(dim=1)) - R) / .02) ** 2) * math.exp(-d * 5), W36 * ((t - O36) / .03).clamp(0, 1) * dm, torch.full((n,), on * (.9 + 2.2 * math.exp(-d * 6)), device=D), torch.full((6000,), on * .8 * math.exp(-d * 6.5), device=D)])
        P = rz(P, .16 + .10 * t); P = rx(P, -.92 + .10 * t); return put(P * 1.12, .50, .55), w
    return f, dict(gain=2.3, buoy=22, nz=120)

def rover():
    def seg(a, b, n=200): v = lin(0, 1, n)[:, None]; return torch.tensor(a, device=D).float() * (1 - v) + torch.tensor(b, device=D).float() * v
    def box(c, h, n=200):
        c, h = np.array(c), np.array(h); V = [c + h * np.array([i, j, k]) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; return torch.cat([seg(V[i].tolist(), V[j].tolist(), n) for i in range(8) for j in range(i + 1, 8) if bin(i ^ j).count("1") == 1])
    F_ = [box((0, .02, 0), (.185, .050, .105), 260), box((0, .075, 0), (.20, .006, .115), 220), seg((.125, .08, .05), (.125, .30, .05), 300), seg((.135, .08, .05), (.135, .30, .05), 300), box((.14, .325, .05), (.040, .024, .055), 160), seg((-.19, .06, 0), (-.29, .13, 0), 200)] + [seg((-.20 - .012 * i, .075 + .008 * i, z), (-.27 - .008 * i, .135 + .006 * i, z), 160) for i in range(-1, 5) for z in (-.03, .03)]
    F_ += [seg((.19, .02, -.05), (.31, .10, -.05), 220), seg((.31, .10, -.05), (.39, -.02, -.05), 220), box((.395, -.035, -.05), (.018, .02, .02), 90), torch.cat([st(-.06 + .055 * torch.cos(lin(0, tau, 260)), torch.full((260,), .15, device=D), .055 * torch.sin(lin(0, tau, 260))), seg((-.06, .08, 0), (-.06, .15, 0), 90)])]
    wh = [(-.215, -.115), (-.02, -.115), (.215, -.115)]
    for z in (-.15, .15): F_ += [seg((.215, -.115, z), (.06, .0, z), 220), seg((.06, .0, z), (-.10, -.045, z), 180), seg((-.10, -.045, z), (-.02, -.115, z), 140), seg((-.10, -.045, z), (-.215, -.115, z), 150)]
    B0 = torch.cat(F_); an = lin(0, tau, 300); cr = lin(-1.2, 1.2, 3600); torch.manual_seed(5); gx = R_(1500) * 2.4 - 1.2; gz = R_(1500) * .5 - .25; J = None
    def f(t):
        d = .30 * t; bump = .006 * math.sin(d * 40); P = [B0 + torch.tensor([0, bump, 0], device=D)]; W = [torch.full((len(B0),), .42, device=D)]
        for z in (-.15, .15):
            for x, y in wh:
                for r, zz in ((.062, z - .028), (.062, z + .028), (.020, z)): P.append(st(x + r * torch.cos(an), y + r * torch.sin(an), 0 * an + zz)); W.append(torch.full((300,), .50, device=D))
                for q in range(6): a = q / 6 * tau - d / .062; P.append(seg((x + .02 * math.cos(a), y + .02 * math.sin(a), z), (x + .062 * math.cos(a), y + .062 * math.sin(a), z), 60)); W.append(torch.full((60,), .40, device=D))
                for q in range(14): a = q / 14 * tau - d / .062; P.append(seg((x + .062 * math.cos(a), y + .062 * math.sin(a), z - .028), (x + .062 * math.cos(a), y + .062 * math.sin(a), z + .028), 24)); W.append(torch.full((24,), .4, device=D))
        for z in (-.18, -.12, .12, .18): P.append(st(cr, torch.full_like(cr, -.178), 0 * cr + z)); W.append(.30 * (cr < .2).float() * (torch.sin((cr + d) * 90) > -.2).float() * (1 - (cr.abs() / 1.15) ** 2).clamp(0))
        g = (gx - d + 1.2) % 2.4 - 1.2; P.append(st(g, torch.full_like(g, -.18), gz * 1.6)); W.append(torch.full_like(g, .35))
        P = torch.cat(P); W = torch.cat(W); P = ry(P, -.50 + .22 * t); P = rx(P, .20); return st(P[:, 0] * 1.35, P[:, 1] * 1.35 + .46, P[:, 2] * .5), W * ((oc(t / .25) * 1.3 - P[:, 0].abs()) / .08).clamp(0, 1)
    return f, dict(gain=2.3, buoy=16, nz=120, cool=9)

fn, kw = globals()[name](); run(fn, float(a_.get("dur", 1.5)), sys.argv, **{**base, **kw})
