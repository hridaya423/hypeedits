from shape import *
# every line is exactly one unit long: first the square grid Erdos trusted, then a hypercube laid flat, which packs in more
U = .172; g = [(i, j) for i in range(-4, 5) for j in range(-2, 3)]; A = [(i * U, j * U, (i + 1) * U, j * U) for i, j in g if i < 4] + [(i * U, j * U, i * U, (j + 1) * U) for i, j in g if j < 2]
k = 7; an = [math.pi * i / k + .11 for i in range(k)]; v = [(math.cos(q) * U, math.sin(q) * U) for q in an]; B = []
for m in range(2 ** k):
    p = [sum(((m >> i & 1) - .5) * v[i][c] for i in range(k)) for c in (0, 1)]
    B += [(p[0], p[1], p[0] + v[i][0], p[1] + v[i][1]) for i in range(k) if not m >> i & 1]
n = 60; s = torch.linspace(0, 1, n, device=D)
def seg(E): e = torch.tensor(E, device=D).float(); q = e[:, None, :2] * (1 - s[None, :, None]) + e[:, None, 2:] * s[None, :, None]; return torch.cat([q.reshape(-1, 2), torch.zeros(len(E) * n, 1, device=D)], 1)
A, B = seg(A), seg(B); T1 = .923; torch.manual_seed(3); O = A[torch.randint(len(A), (len(B),), device=D)]
def rot3(P, a, b): c, d = math.cos(a), math.sin(a); x, y = P[:, 0] * c - P[:, 1] * d, P[:, 0] * d + P[:, 1] * c; c, d = math.cos(b), math.sin(b); return torch.stack([x, y * c + .5, y * d + P[:, 2]], 1)
def pts(t):
    if t < T1: r = A.norm(dim=1); return rot3(A, .05 * t, .25), ((t * 1.6 - r) / .05).clamp(0, 1) * .8
    p = min(1, (t - T1) / .5); p = 1 - (1 - p) ** 4; return rot3(O * (1 - p) + B * p, .05 * t + (1 - p) * -.6 + (t - T1) * .22, .25 * (1 - p)), torch.full((len(B),), .55 * (.35 + .65 * p), device=D)
if __name__ == "__main__": run(pts, 3.6, sys.argv, rad=.0045, gain=.6, core=1.1, corer=1.9, fuel=.24, cool=9, buoy=20, Tk=4200, coreT=5200)
