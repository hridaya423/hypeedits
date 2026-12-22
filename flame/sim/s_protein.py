from shape import *
C = torch.tensor(np.loadtxt("1mbn_ca.txt"), device=D).float(); C = C - C.mean(0); C = C / C.norm(dim=1).max() * .36; S = spline(C, 90)
n = len(S); torch.manual_seed(1); J = torch.randn(n, 3, device=D) * .0022
def pts(t, grow=.55):
    a = .9 * t + .4 + .5 * math.exp(-max(t, 0) * 3); c, s = math.cos(a), math.sin(a); x = S[:, 0] * c + S[:, 2] * s; z = -S[:, 0] * s + S[:, 2] * c; u = torch.arange(n, device=D) / n
    return torch.stack([x, S[:, 1] + .47, z], 1) + J, ((t / grow - u) / .05).clamp(0, 1) * .5
if __name__ == "__main__": run(pts, 3.6, sys.argv, ny=216, nz=160, rad=.005, buoy=14, cool=9, fuel=.4, diff=5e-4, core=.6, corer=2.6, gain=9)
