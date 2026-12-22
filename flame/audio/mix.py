"""Soundtrack for YOU CAN'T BLOW OUT THE SUN, the hype cut. Times come from cues.json, exported from the edit. mix.py out.wav"""
import json, sys, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, fftconvolve
from scipy.ndimage import minimum_filter1d, uniform_filter1d
SR = 48000; C = json.load(open("cues.json")); DUR = C["dur"]; N = int(DUR * SR) + SR; BAR = 60 / 130 * 4; bar = lambda n: n * BAR; db = lambda x: 10 ** (x / 20)
KIT = {k["file"].split("/")[-1][:-4]: k for k in json.load(open("tools/kit.json"))}; bus = {k: np.zeros((N, 2), np.float32) for k in ("mus", "sfx", "low", "wet", "hall")}; cache, log = {}, []
def rd(p): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "highpass", fs=SR, output="sos"), x, axis=0)
    if hi: x = sosfilt(butter(o, hi, "lowpass", fs=SR, output="sos"), x, axis=0)
    return x
def ramp(x, fi, fo):
    if fi: q = min(len(x), int(fi * SR)); x[:q] *= np.sin(np.linspace(0, np.pi / 2, q))[:, None] ** 2
    if fo: q = min(len(x), int(fo * SR)); x[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None] ** 2
    return x
def put(f, t, g=0, pan=0, pitch=0, at="onset", lo=None, hi=None, bus_="sfx", wet=0, hall=0, dur=None, fi=0, fo=0, head=0, rev=False, stop=None):
    """t is when the sound is heard: its onset or its attack ("peak"), or the end of a reversed sound; stop cuts it dead at a film time"""
    m = KIT[f]; x = cache.setdefault(f, rd(m["file"])); r = 2 ** (pitch / 12); on, pk = (m.get("onset_ms") or 0) / 1000 / r, (m.get("attack_ms") or m.get("peak_ms") or 0) / 1000 / r
    if pitch: q = int(len(x) / r); x = np.stack([np.interp(np.arange(q) * r, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    x = x[int(head * SR):]
    if dur: x = x[: int(dur * SR)]
    x = ramp(flt(x, lo, hi).astype(np.float32) * db(g), fi, fo or (.02 if dur else 0)); off = (pk if at == "peak" else on) - head
    if rev: x = x[::-1]; off = len(x) / SR
    if stop is not None: q = int((stop - t + off) * SR); x = x[: max(q, 0)].copy(); x[-240:] *= np.linspace(1, 0, len(x[-240:]))[:, None]
    x = x * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414; i = int(round((t - off) * SR)); a = max(0, -i); i = max(0, i); e = min(N, i + len(x) - a)
    if e <= i: return
    s = x[a: a + e - i]; bus[bus_][i:e] += s
    if wet: bus["wet"][i:e] += s * db(wet)
    if hall: bus["hall"][i:e] += s * db(hall)
    log.append((round(t, 2), f, g))
def bed(f, a, z, g, fi=.3, fo=.3, **k): L = KIT[f]["length"]; t = a; put(f, a, g, dur=min(z - a, L), fi=fi, fo=fo, at="onset", **k) if z - a <= L else [put(f, a + i * (L - 1), g, dur=L, fi=max(fi if not i else 1, .02), fo=1, **k) for i in range(int(np.ceil((z - a) / (L - 1))))]
R0 = np.random.default_rng(7); U = R0.uniform
D, S, BR, GO, LAND, END, OUT, DRAW = C["drop"], C["S"], C["breaths"], C["go"], C["land"], C["end"], C["out"], C["draw"]

# music: the choir pad for the match, then a harder track in the same key, both on one 130 BPM grid
mus, hyp = rd("src/1-choir-dark-trap-288546.mp3"), rd("hype/A-130.wav"); z = lambda f, k: sosfiltfilt(butter(1, f, k, fs=SR, output="sos"), hyp, axis=0).astype(np.float32); hyp = (hyp - .42 * z(55, "lowpass") + .45 * z(500, "highpass") + .35 * z(2500, "highpass")); PAD, HYPE = (mus, lambda n: .054 + n * BAR), (hyp, lambda n: n * BAR)
SEG = [(PAD, 0, 2, 1, 7, None, 0), (PAD, 2, 9.4, 1, 7, None, 0), (HYPE, 11, 12.25, 0, 0, None, 0), (HYPE, 12.25, 13, 1.25, -5, 260, 0), (HYPE, 13, 21.375, 3, 0, None, 0), (HYPE, 21.5, 22.875, 16, -.5, None, 0), (HYPE, 23, 24.5, 17.5, -.5, None, 0),
  (PAD, 25, 26, 32, 1, None, 0), (HYPE, 26, 29.875, 16, -.5, None, 0), (HYPE, 30, 30.62, 20, -1, None, 1)]
for (x0, src), a, z, s, g, lp, ring in SEG:
    i, n, j = int(round((bar(a) - .004) * SR)), int(round((bar(z - a) + .004) * SR)), int(round((src(s) - .004) * SR)); x = x0[max(j, 0): j + n].copy(); x = np.r_[np.zeros((max(0, -j), 2), np.float32), x]; i0 = max(0, -i); x = x[i0:]; i = max(0, i)
    if lp: x = flt(x, None, lp, 4).astype(np.float32)
    soft = x0 is mus and s == 1; q = int((.5 if soft and a else .004) * SR); x[:q] *= np.linspace(0, 1, q)[:, None]; qe = int((.35 if ring else .5 if soft and z == 2 else .004) * SR); x[-qe:] *= np.linspace(1, 0, qe)[:, None]; bus["mus"][i: i + len(x)] += x[: N - i] * db(g)
    if ring: bus["hall"][i: i + len(x)] += x[: N - i] * db(-3)
# the rewind is the track itself, dragged backwards faster and faster
n = int(bar(.5) * SR); pos = bar(19) * SR - np.cumsum(np.linspace(1.2, 7, n)); x = np.stack([np.interp(pos, np.arange(len(hyp)), hyp[:, c]) for c in (0, 1)], 1); x *= np.linspace(1, .45, n)[:, None]; i = int(bar(24.5) * SR); bus["mus"][i: i + n] += x * db(-1)
# the pad goes with the flame: it dulls in every breath and dies with the last one
T = np.arange(N) / SR; k = .30 + .70 * np.clip(T / 2.6, 0, 1) ** 1.2
for b in BR[:3]: k *= 1 - .72 * np.clip((T - b["t"]) / .16, 0, 1) * np.clip((b["t"] + b["len"] + .22 - T) / .22, 0, 1)
k *= np.where(T < D - .3, np.clip((OUT + .05 - T) / 1.5, 0, 1) ** 1.3, 1); bus["mus"] *= k[:, None].astype(np.float32)

# strike
put("match-strike-a", .40, 7, at="peak", wet=-14); put("match-strike-d", .39, 1, at="peak", pan=-.1); put("fireball-b", .42, -8, at="peak", dur=.9, fo=.6, hi=5000); put("sub-impact-b", .40, -8, bus_="low", dur=1.0, fo=.7)
bed("flame-flutter-d", .7, BR[3]["t"] + .6, 1, fi=.6, fo=.3, lo=90); bed("embers-c", .5, OUT, -9, fi=.4, fo=.4, lo=200)
# four breaths; the fire answers each one louder, the last one kills it
IN = [(-15, -1), (-14, -2), (-12, -3), (-9, -4)]; BL = ["blow-1-soft-b", "blow-2-medium-a", "blow-3-hard-b"]
for i, b in enumerate(BR):
    g, p = IN[i]; put("suck-reverse-c", b["t"] - .30, g, at="peak", pitch=p, lo=180, dur=1.2, fo=.2, pan=-.35)
    if i < 3:
        put(BL[i], b["t"] + .03, 1 + i, at="peak", pan=-.30, lo=120, wet=-20); put("blow-4-long-b", b["t"] + .06, -8 + 2 * i, at="peak", pan=-.2, dur=b["len"] + .5, fo=.3, lo=150)
        put("flame-buffet-b", b["t"] + .10, -9 + 2 * i, at="peak", dur=1.4, fo=.5, pan=.15); u = b["t"] + b["len"] + .16
        put("gas-whoomph-c", u, -5 + 2 * i, at="peak", dur=1.4, fo=.8, pitch=-3 - 2 * i, wet=-14); put("fireball-c", u + .08, -17 + 4 * i, at="peak", dur=1.6, fo=1.1, hi=1800 + 900 * i, pitch=-2); put("sub-impact-b", u, -14 + 4 * i, bus_="low", dur=1.2, fo=.8, pitch=-2)
        bed("fire-roar-a", u, BR[i + 1]["t"] + .15, (-34, -27, -21)[i], fi=.25, fo=.2, hi=3500)
b = BR[3]; put("blow-4-long-a", b["t"] + .55, 1, at="peak", pan=-.3, lo=110, dur=4.2, fo=.5, wet=-18, stop=OUT + .10); put("blow-3-hard-b", b["t"] + .03, 1, at="peak", pan=-.3, lo=120); put("flame-buffet-a", b["t"], -8, dur=1.5, fi=.1, fo=.35); put("flame-buffet-c", b["t"] + .25, -11, at="peak", dur=1.7, fo=.5, hi=6000)
put("extinguish-hiss-a", OUT - .06, -3, at="peak", dur=1.6, fo=1.2, wet=-12)
# dark: one ember, a slow heart, and then it breathes in
bed("embers-c", OUT + .3, DRAW + .4, -22, fi=.5, fo=.3, lo=600)
for t, g in ((17.35, -13), (18.45, -11), (19.40, -9)): put("sub-impact-c", t, g, bus_="low", pitch=-7, dur=.4, fo=.3, hi=120); put("sub-impact-c", t + .27, g - 5, bus_="low", pitch=-9, dur=.4, fo=.3, hi=110)
X = D - .13; put("suck-reverse-c", X - .30, -7, at="peak", pitch=-5, stop=X, hall=-14); put("fireball-a", X, -9, rev=True, dur=1.3, head=1.45, fo=.05, stop=X); put("suck-reverse-a", X - .02, -8, at="peak", pitch=-6, stop=X)
# DROP
for f, g, bs, k_ in (("fireball-a", 0, "sfx", dict(dur=3.2, fo=1.4, hall=-12)), ("fireball-d", 0, "sfx", dict(hall=-10)), ("rocket-a", -9, "sfx", dict(dur=2.0, fo=1.4)), ("sub-impact-d", 1, "sfx", dict(hall=-9)), ("sub-impact-b", 0, "low", dict(dur=2, fo=1.4)), ("hype-drop-3", -4, "sfx", dict(hall=-10)), ("impact-tail-c", -9, "sfx", dict(hall=-8, pitch=-5))): put(f, D, g, bus_=bs, at="peak", **k_)
bed("fire-roar-a", D + .2, S["h0"] + .1, -14, fi=.3, fo=.35); put("fireball-c", S["h0"] - .12, -5, at="peak", dur=1.6, fo=1.1, wet=-12, pitch=-2); put("hype-suck-2", S["scroll"] - .02, -5, at="peak", stop=S["scroll"] - .02); put("hype-shimmer-1", S["scroll"] - .03, -10, at="peak", stop=S["scroll"] - .02, hall=-14)
# what they'd have blown out: a whoosh through the cut, an ignition on the setup, something sharper on the verdict
for i in range(3): t = S["h0"] + i * BAR / 4; put("sub-impact-d", t, -8 + 2 * i, at="peak", dur=.7, fo=.5, wet=-12); put("sub-impact-c", t, -4, bus_="low", pitch=-3); put("hype-slash-2", t, -14 + 2 * i, at="peak", pitch=2 * i, wet=-8, pan=.3 * (i - 1), lo=200)
W = C["wins"]; KEY = ("scroll", "protein", "storm", "runner", "maths", "zeta")
bed("embers-a", S["scroll"], S["rewind"], -13, fi=.1, fo=.1)
for i, w in enumerate(W):
    t, v, big, sd = w["t0"], w["tv"], w["id"] in KEY, 1 if i % 2 else -1
    if i: put(("hype-whoosh-2", "hype-whoosh-1", "hype-whoosh-3")[i % 3], t - .015, -2, at="peak", pan=.45 * sd, dur=1.1, fo=.35, lo=140, pitch=(0, 2, 4)[i % 3])
    put("fireball-b", t, 6 + big, at="peak", dur=.9, fo=.6, pitch=i % 4 - 1, wet=-14, pan=-.2 * sd); put("gas-whoomph-d", t, 1, at="peak", dur=.8, fo=.5, wet=-14); put("sub-impact-d", t, -8 + 3 * big, at="peak", dur=.9, fo=.7)
    put(("hype-slash-3", "hype-slash-2", "impact-tail-a", "hype-slash-3", "impact-tail-d")[i % 5], v, 0 if i % 5 in (0, 3) else 2, at="peak", pan=.25 * sd, pitch=(0, 0, 0, 3, 2)[i % 5], dur=.7, fo=.45, wet=-10, hall=-16, lo=180); put("match-strike-d", v, -1, at="peak", dur=.5, fo=.3, pan=.4 * sd, lo=300)
put("paper-d", S["scroll"] + .05, 0, dur=1.6, fo=.5, pan=-.2); put("fire-roar-b", S["storm"], -2, dur=.95, fi=.05, fo=.15, pitch=3, lo=120)
for t in (.02, .40, .78): put("hype-stomp-l-2" if t != .40 else "hype-stomp-r-3", S["runner"] + t, 1, at="peak", pan=.3 if t == .40 else -.3, wet=-16)
bed("arc-a", S["plasma"], S["go"], -6, fi=.02, fo=.05, lo=70, hi=7000); put("hype-cut-stone-2", S["go"] + .005, 9, wet=-8, hall=-14); put("hype-cut-stone-3", S["go"] + BAR / 4, 9, wet=-8, hall=-12)
for w in W:
    if w["id"] in ("maths", "zeta"): put("hype-drop-3", w["tv"], 0, at="peak", dur=1.4, fo=1, hall=-10); put("impact-tail-c", w["tv"], -7, at="peak", dur=1.6, fo=1.2, hall=-10); put("sub-impact-b", w["tv"], -7, bus_="low", dur=.9, fo=.7)
# all of it backwards, into one point
RW, Q = S["rewind"], S["quiet"]; put("fireball-a", Q - .05, -5, rev=True, dur=1.0, head=1.5, fo=.05, stop=Q - .02); put("hype-suck-1", Q - .03, -4, at="peak", stop=Q - .02, hall=-14); put("hype-suck-3", Q - .03, -6, at="peak", stop=Q - .02, pitch=3)
for i in range(12): u = ((i + .5) / 12) ** 1.25; put(("hype-tick-1", "hype-tock-1")[i % 2], RW + (Q - RW) * u, 0 - .2 * i, at="onset", pan=.3 * (-1) ** i, pitch=i * .5, wet=-12)
# one small flame, then all of them, a year on every beat
bed("flame-flutter-d", Q + .05, GO + .4, 8, fi=.12, fo=.3, lo=90); put("match-strike-b", Q + .02, -6, at="peak", dur=.6, fo=.4, wet=-14)
for i in range(13): put(("hype-tick-1", "hype-tock-1")[i % 2], GO + i * BAR / 4, -1, at="onset", pan=.12 * (-1) ** i, wet=-10, hall=-18)
for f, g, bs, k_ in (("sub-impact-d", 0, "sfx", dict(hall=-9)), ("sub-impact-b", 0, "low", dict(dur=2, fo=1.5)), ("fireball-d", -4, "sfx", {}), ("hype-drop-3", -6, "sfx", dict(hall=-10)), ("impact-tail-c", -10, "sfx", dict(hall=-8, pitch=-7))): put(f, GO, g, bus_=bs, at="peak", **k_)
n = 90
for i in range(n): u = (i / n) ** .62; put(("match-strike-b", "match-strike-c", "gas-whoomph-d", "fireball-b")[i % 4], GO + .10 + 1.75 * u, -14 - 8 * u, at="peak", pan=U(-.9, .9) * min(1, .3 + u), pitch=U(-3, 7), dur=.35, fo=.25, lo=200, wet=-14)
put("fireball-c", GO + 1.35, -8, at="peak", pitch=-3, dur=3, fo=1.8, hall=-12); bed("rocket-b", GO + .8, GO + 6.2, -15, fi=1.2, fo=2.5); bed("fire-roar-a", GO + .5, LAND - .1, -16, fi=1.0, fo=.6); bed("sun-rumble-a", GO + 1.6, END + .3, -9, fi=1.2, fo=.02)
put("fireball-a", GO + 3.0, -5, at="peak", pitch=-9, hall=-9); put("rocket-a", GO + 2.7, -13, pitch=-5, dur=4, fo=2.6, hi=4000); put("hype-shimmer-1", GO - .03, -8, at="peak", stop=GO - .02, hall=-14); put("hype-suck-2", LAND - .03, -7, at="peak", stop=LAND - .02)
for f, g, bs, k_ in (("sub-impact-d", 0, "sfx", dict(hall=-6)), ("sub-impact-b", 0, "low", dict(dur=3.0, fo=2.4)), ("hype-drop-3", -4, "sfx", dict(hall=-8)), ("impact-tail-c", -6, "sfx", dict(hall=-6, pitch=-5))): put(f, LAND, g, bus_=bs, at="peak", **k_)
# the same breath as the first one. nothing.
put("suck-reverse-c", C["last"] - .30, -12, at="peak", pitch=-1, lo=180, dur=1.2, fo=.2, pan=-.35); put("blow-1-soft-b", C["last"] + .03, 4, at="peak", pan=-.3, lo=120, wet=-20); put("blow-4-long-b", C["last"] + .06, -3, at="peak", pan=-.2, dur=1.1, fo=.4, lo=150)

def room(d, lo, hi, seed, pre):
    n = int(d * SR); ir = np.random.default_rng(seed).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 6.9 / d)[:, None]; ir = flt(ir, lo, hi); ir[: int(pre * SR)] = 0; return ir / np.sqrt((ir ** 2).sum(0))
wet = sum(np.stack([fftconvolve(bus[k][:, c], ir[:, c])[:N] for c in (0, 1)], 1) for k, ir in (("wet", room(1.4, 220, 5200, 4, .012)), ("hall", room(4.6, 110, 3000, 5, .03))))
cutx = np.ones(N, np.float32); q = 200
for a, z in ((X, D - .002), (S["quiet"] - .02, S["quiet"] + .05), (END, DUR + 2)): i, j = int(a * SR), min(N, int(z * SR)); cutx[i:j] = 0; cutx[max(0, i - q): i] *= np.linspace(1, 0, q)
m = (bus["mus"] * db(-1) + flt(bus["sfx"], 32) * db(-3) + flt(bus["low"], 36) * db(-4) + wet * db(-3)) * cutx[:, None]; m = m[: int(DUR * SR)].astype(np.float32)
meter = pyln.Meter(SR); TGT = -13.
def limit(x, ceil=db(-1.3)):
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); g = np.minimum(1, ceil / np.maximum(pk, 1e-6)); w = int(.004 * SR); g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1), w + 1); rel = np.empty_like(g); a = np.exp(-1 / (.09 * SR)); s = 1.0
    for j in range(len(g)): s = min(g[j], 1 - (1 - s) * a); rel[j] = s
    return x * rel[:, None]
out = limit(m * db(TGT - meter.integrated_loudness(m))); out = limit(out * db(TGT - meter.integrated_loudness(out))); sf.write(sys.argv[1], out, SR, subtype="PCM_24")
print(f"{len(out) / SR:.3f} s  {meter.integrated_loudness(out):.1f} LUFS  {20 * np.log10(np.abs(resample_poly(out, 4, 1, axis=0)).max()):.2f} dBTP  {len(log)} effects")
lv = lambda x, a, z: 20 * np.log10(np.sqrt((x[int(a * SR):int(z * SR)] ** 2).mean()) + 1e-9)
SP = [("strike", .3, 1), ("line 1", 1.5, 3.3), ("breath 1", 3.7, 4.3), ("line 4", 13, 14.6), ("last breath", 14.8, 16.3), ("dark", 17.6, 18.3), ("draw", 19.3, 20.1), ("DROP", D, D + 1), ("title", S["h0"], S["scroll"] - .1), ("wins 1", S["scroll"], S["ribbon"]), ("wins 2", S["ribbon"], S["maths"] - .3), ("maths", S["maths"], S["rewind"]), ("stop", S["zeta"] + BAR * .39, S["zeta"] + BAR * .49), ("rewind", S["rewind"], S["quiet"]), ("one flame", S["quiet"] + .1, GO - .4), ("GO", GO, GO + 1), ("sun", GO + 2, LAND - .2), ("land", LAND, LAND + .5), ("breath", C["last"], C["last"] + .5), ("after", C["last"] + .8, END)]
print("  ".join(f"{n} {lv(out, a, z):.0f}" for n, a, z in SP)); print("music/sfx  " + "  ".join(f"{n} {lv(bus['mus'], a, z):.0f}/{lv(bus['sfx'], a, z):.0f}" for n, a, z in SP)); json.dump(sorted(cache), open("used.json", "w"))
hf = lambda x: flt(x, 500)
if "-v" in sys.argv:
    A, B_ = hf(bus["mus"] * db(-1)), hf(bus["sfx"] * db(-3)); pk = lambda x, t: 20 * np.log10(np.sqrt((x[int((t - .02) * SR):int((t + .12) * SR)] ** 2).mean()) + 1e-9)
    print("above 500 Hz at each hit, music/effects: " + "  ".join(f"{w['id']} {pk(A, w['t0']):.0f}/{pk(B_, w['t0']):.0f} {pk(A, w['tv']):.0f}/{pk(B_, w['tv']):.0f}" for w in W))
