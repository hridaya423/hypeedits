from shape import *
# a voice as bars of fire: the loudness of one spoken line runs outward from the middle
n = 41; k = 900; x = torch.linspace(-.76, .76, n, device=D); torch.manual_seed(2); v = torch.rand(n * k, device=D) * 2 - 1; J = torch.randn(n * k, 2, device=D) * .0016; X = x.repeat_interleave(k); R = torch.rand(n, device=D)
SYL = [(.05, .20, .8), (.30, .16, .55), (.52, .26, 1.), (.92, .15, .6), (1.12, .3, .9), (1.62, .16, .5), (1.84, .2, .95), (2.12, .34, 1.), (2.62, .16, .6), (2.84, .28, .85), (3.22, .4, .7)]
def loud(t): return sum(a * torch.exp(-((t - c - d / 2) / (d * .42)) ** 2) for c, d, a in SYL)
def pts(t):
    q = t - x.abs() * .55; e = loud(q) * (q > 0); w = .55 + .45 * torch.sin(x * 31 + t * 9 + R * 6) * torch.sin(x * 13 - t * 6); h = (.012 + .30 * e * w * (1 - .55 * (x / .8) ** 2)).repeat_interleave(k)
    return torch.stack([X + J[:, 0], .47 + v * h, J[:, 1]], 1), (h / .30).clamp(.10, 1) ** .5 * min(1, max(0, t) / .1)
if __name__ == "__main__": run(pts, 3.6, sys.argv, buoy=24, rad=.0055, fuel=.34, nz=64, cool=7, gain=2.6, core=.9, corer=2.4)
