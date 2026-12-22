"""mocap.py file.bvh out.json first last : bone end points at 60 fps, y up, feet near 0, body 1 unit tall, walking on the spot"""
import sys, json, numpy as np
L = open(sys.argv[1]).read().split("\n"); J, st, i = [], [], 0
while not L[i].startswith("MOTION"):
    q = L[i].split()
    if q and q[0] in ("ROOT", "JOINT", "End"): J.append(dict(n=" ".join(q[1:]), p=st[-1] if st else -1, o=None, c=[])); st.append(len(J) - 1)
    elif q and q[0] == "OFFSET": J[st[-1]]["o"] = np.array(q[1:4], float)
    elif q and q[0] == "CHANNELS": J[st[-1]]["c"] = q[2:]
    elif q and q[0] == "}": st.pop()
    i += 1
ft = float(L[i + 2].split()[-1]); X = np.array([[float(v) for v in l.split()] for l in L[i + 3:] if l.strip()])[1:]
def rot(a, d): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); return {"X": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "Y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), "Z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[a]
def pose(x):
    P, R, k = [], [], 0
    for j in J:
        o, r = j["o"].copy(), np.eye(3)
        for c in j["c"]:
            if c.endswith("position"): o[{"X": 0, "Y": 1, "Z": 2}[c[0]]] += x[k]
            else: r = r @ rot(c[0], x[k])
            k += 1
        P.append(o if j["p"] < 0 else P[j["p"]] + R[j["p"]] @ o); R.append(r if j["p"] < 0 else R[j["p"]] @ r)
    return np.array(P)
a, b = (int(v) for v in sys.argv[3:5]) if len(sys.argv) > 4 else (0, len(X)); step = 1 / 60 / ft; F = [pose(X[int(round(a + n * step))]) for n in range(int((min(b, len(X)) - 1 - a) / step))]; F = np.array(F)
hip = F[:, 0].copy(); t = np.arange(len(F)); d = np.polyfit(t, hip[:, [0, 2]], 1)
for m, c in ((0, 0), (1, 2)): F[:, :, c] -= np.polyval(d[:, m], t)[:, None]
yaw = np.arctan2(d[0, 0], d[0, 1]) if np.hypot(*d[0]) * 60 > 5 else 0.; c, s = np.cos(yaw), np.sin(yaw); x, z = F[..., 0].copy(), F[..., 2].copy(); F[..., 2] = z * c + x * s; F[..., 0] = x * c - z * s
F[..., 1] -= F[..., 1].min(); h = np.percentile(F[..., 1].max(1), 50); F /= h; B = [(j["p"], k) for k, j in enumerate(J) if j["p"] >= 0 and np.linalg.norm(j["o"]) > .3]
json.dump(dict(bones=[(p, k, J[k]["n"], J[p]["n"]) for p, k in B], frames=F.round(4).tolist()), open(sys.argv[2], "w")); print(len(X), "source frames,", len(F), "at 60; speed", np.hypot(*d[0]) * 60, "| bones", [(J[p]["n"], J[k]["n"]) for p, k in B])
