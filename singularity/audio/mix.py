"""Soundtrack for ONE LEFT. Every placement comes from cues.json, exported from the edit. Usage: mix.py out.wav"""
import json, re, sys, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
from scipy.ndimage import minimum_filter1d, uniform_filter1d
SR = 48000; C = json.load(open("cues.json")); KIT = {k["file"]: k for k in json.load(open("sfx/kit.json"))}; B = 60 / C["bpm"]; D0 = C["d0"]; K0, K3, S3 = C["K0"], C["K3"], C["s3"]; DUR = C["dur"]
b = lambda n: D0 + n * B; db = lambda x: 10 ** (x / 20); N = int(DUR * SR) + SR; bus = {k: np.zeros((N, 2), np.float32) for k in ("mus", "sfx", "low", "wet")}; log = []
def rd(p, sr=SR):
    x, s = sf.read(p, dtype="float32", always_2d=True); x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
    return x if s == sr else resample_poly(x, sr, s).astype(np.float32)
def flt(x, lo=None, hi=None):
    if lo: x = sosfilt(butter(2, lo, "highpass", fs=SR, output="sos"), x, axis=0)
    if hi: x = sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x, axis=0)
    return x
cache = {}
def put(f, t, g=0, pan=0, pitch=0, at="onset", lo=None, hi=None, bus_="sfx", wet=0, dur=None, fi=0, fo=0, head=0, stop=False):
    """t is when the sound is heard: its onset or its peak."""
    k = f + ".wav"; m = KIT[k]; x = cache.setdefault(k, rd("sfx/" + k))
    r = 2 ** (pitch / 12)
    if pitch: n = int(len(x) / r); x = np.stack([np.interp(np.arange(n) * r, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)
    if stop: x = x[: int(m["peak_ms"] / 1000 / r * SR)]; fo = fo or .012
    x = x[int(head * SR):]
    if dur: x = x[: int(dur * SR)]
    x = flt(x, lo, hi).astype(np.float32) * db(g); n = len(x)
    if fi: q = min(n, int(fi * SR)); x[:q] *= np.linspace(0, 1, q)[:, None] ** 2
    if fo or dur: q = min(n, int((fo or .02) * SR)); x[-q:] *= np.linspace(1, 0, q)[:, None] ** 2
    x = x * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414
    off = (m["peak_ms"] if at == "peak" else (0 if m["soft_head"] else m["onset_ms"])) / 1000 / r - head; i = int(round((t - off) * SR)); a = max(0, -i); i = max(0, i); e = min(N, i + n - a)
    bus[bus_][i:e] += x[a: a + e - i]
    if wet: bus["wet"][i:e] += x[a: a + e - i] * db(wet)
    log.append((round(t, 3), f, g))

# music: one continuous take from the top of the track to beat 58, then the track's own last bar and ring-out
mus = rd("scout-a/src/3-sandbreaker-379630.mp3"); DROP = 14.095
def lay(src, film, dur, fi=.004, fo=.004):
    a, n = int(src * SR), int(dur * SR); x = mus[a:a + n].copy(); q = int(fi * SR); x[:q] *= np.linspace(0, 1, q)[:, None]; q = int(fo * SR); x[-q:] *= np.linspace(1, 0, q)[:, None]; i = int(round(film * SR)); bus["mus"][i:i + len(x)] += x[: N - i]
lay(0.0, D0 - DROP, DROP - B, .6, .012); lay(DROP - .002, D0 - .002, 58 * B + .002, .001, .004); lay(119.095, b(58), 7.78, .004, 2.2)
# cold open: two beats of the drop, chopped, then the power goes
lay(DROP, 0, 2 * B, .001, .006)
def chop(n0, n1, steps, up=0, src=None):
    """Repeat the music at n0 in ever shorter pieces until n1 (steps in beats; the last one repeats)."""
    a0 = int(round(b(n0 if src is None else src) * SR)); end = int(round(b(n1) * SR)); base = bus["mus"][a0:a0 + int(2 * B * SR)].copy(); i = int(round(b(n0) * SR)); k = 0
    while i < end:
        L = int(round(steps[min(k, len(steps) - 1)] * B * SR)); r = 2 ** (up * k / 12); x = base if r == 1 else np.stack([np.interp(np.arange(L) * r, np.arange(len(base)), base[:, c]) for c in (0, 1)], 1); x = x[:L].copy(); q = 120; x[-q:] *= np.linspace(1, 0, q)[:, None]; e = min(end, i + L); bus["mus"][i:e] = x[: e - i]; i = e; k += 1
def hole(n0, n1):
    a, z = int(b(n0) * SR), int(b(n1) * SR); q = 200; g = np.zeros(z - a); g[:q] = np.linspace(1, 0, q); bus["mus"][a:z] *= g[:, None].astype(np.float32)
def power(n0, n1, depth=.92):
    """Tape stop."""
    a, z = int(b(n0) * SR), int(b(n1) * SR); n = z - a; x = bus["mus"][a:a + n + 10].copy(); sp = 1 - depth * np.linspace(0, 1, n) ** 1.3; ph = np.cumsum(sp); bus["mus"][a:z] = np.stack([np.interp(ph, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1) * np.linspace(1, .5, n)[:, None]
chop(-39, -38.5, [.25]); power(-38.5, -38)
for n0, n1, st, up in ((7, 8, [.25, .25, .125], 0), (15.5, 15.75, [.125], 0), (23, 24, [.25, .25, .125, .125, .0625], 0), (26, 27, [1 / 6], 0), (31.5, 31.75, [.125], 0), (35, 36, [.25], 0), (41, 42, [.25], 0), (47.5, 47.75, [.125], 0), (55, 56, [.125], 1), (58.6, 60, [.14222, .14222, .0711], .5)): chop(n0, n1, st, up)
for n0, n1 in ((15.75, 16), (31.75, 32), (47.75, 48), (27.75, 28)): hole(n0, n1)
T = np.arange(N) / SR; env = np.interp(T, [0, b(-38), b(-38) + .01, b(-24), b(-1), D0 - .01, D0, S3, S3 + .02, S3 + 5], [db(-6), db(-6), db(-2), db(-3.5), db(-.5), db(-.5), db(-5.4), db(-5.4), db(3.5), db(-1.5)]); bus["mus"] *= env[:, None].astype(np.float32)

# a recorded sound for every flash, chosen by what is on screen
SND = [("walk|boots|march|runner|sprinter|muybridge|horse|ape$", "stomp-l-3 stomp-r-3 march-1", -11), ("talk|lips|mic|speaker|roar|crowd", "breath-1 cut-paper-1 sand-1", -12), ("eye|iris|lens|hand-light", "cut-shutter-1 cut-shutter-3 eye-3", -11), ("type|key|press|write|code|cards|board", "key-1 key-4 key-5 key-7 cut-paper-2", -10), ("nuke|ignite|rocket|storm|sun|eclipse|weld|spark|turbine", "drop-3 cut-metal-2 stone-1", -12), ("cell|embryo|bacteria|seed|heart|brain|ink", "cell1-3 cell2-3 cell3-1 cell4-3", -10), ("clock|dial|gear|tape|lamp|radar|make|pick|chip|server", "servo-2 tick-3 cut-metal-3 tock-3", -11), ("", "cut-stone-3 cut-wood-3 cut-glass-3 cut-stone-2 cut-metal-1", -13)]
R0 = np.random.default_rng(7)
for i, f in enumerate(C["flash"]):
    for rx, names, g in SND:
        if re.search(rx, f["id"]): break
    names = names.split(); d = max(.05, min(.32, f["d"] * 1.6)); inact = D0 <= f["t"] < S3; g += (6.5 if inact else 2) - (3 if f["d"] < .06 else 0)
    put(names[i % len(names)], f["t"], g, pan=float(R0.uniform(-.5, .5)), pitch=int(R0.integers(-3, 4)), lo=110, dur=d, fo=d * .5, wet=-15)
for t in C["looks"]:
    if D0 - .01 <= t < S3 and abs((t - D0) / B - round((t - D0) / B * 2) / 2) < .01: put("cut-glass-3", t, -17, pitch=5, lo=1800, dur=.06)
put("drop-3", 0, -7, bus_="low", dur=.9, fo=.4); put("cut-metal-1", 0, -9, wet=-6); put("suck-2", b(-38), -13, at="peak", stop=True); put("stone-1", b(-38), -9, wet=-3, lo=60)
for n, g in ((-31.5, -7), (-31, -8), (-30.5, -8), (-30, -7), (-29, -5)): put("stomp-r-3", b(n), g, hi=420, pitch=-4, bus_="low", wet=-10, dur=.4, fo=.25)

# act 0
put("lamp-1", K0["on"], -8, wet=-10); put("room-1", K0["on"], -25, fi=.6, dur=K0["end"] - K0["on"], fo=.25, lo=60)
put("tick-1", K0["left"], -5, pan=-.65, wet=-9); put("tock-1", K0["right"], -5, pan=.65, wet=-9)
put("stone-1", K0["l3"] + K0["d3"] + .13, -13, pan=.35, wet=-6); put("whoosh-1", K0["end"], -11, at="peak", bus_="sfx", dur=.62)
# act 1: the cuts are the drum roll
MAT = ["cut-metal-1", "cut-wood-1", "cut-shutter-1", "cut-stone-1", "cut-glass-1", "cut-paper-1", "cut-metal-2", "cut-wood-2", "cut-shutter-2", "cut-stone-2", "cut-glass-2", "cut-paper-2", "cut-metal-3", "cut-wood-3", "cut-shutter-3", "cut-stone-3"]
cl = [c for c in C["cuts"] if K0["end"] - .01 <= c["t"] < b(-1) - .01]; big = [c for c in cl if not c["id"].startswith("plate")]; roll = [c for c in cl if c["id"].startswith("plate")]
for i, c in enumerate(big):
    put(["cut-metal-1", "cut-wood-1", "cut-shutter-1", "cut-metal-2", "cut-glass-1", "cut-paper-1", "cell1-1", "cut-metal-3"][i % 8], c["t"], -9.5 + i * .3, wet=-9); put("stomp-l-1", c["t"], -15 + i * .5, hi=190, pitch=-3, bus_="low", dur=.5, fo=.3)
if len(big) > 3: put("stone-1", big[3]["t"] + 6 / 60, -4, wet=-8)
for i, c in enumerate(roll):
    u = i / max(1, len(roll) - 1); put(MAT[(i * 7) % 16], c["t"], -16 + 6.5 * u, pan=(-1) ** i * .35 * u, pitch=round(5 * u), lo=180 + 500 * u, wet=-14 + 6 * u); 
    if i < 12: put("stomp-r-2" if i % 2 else "stomp-l-2", c["t"], -17, hi=170, bus_="low", dur=.16, fo=.1)
put("shimmer-1", b(-1), -13, at="peak", stop=True, lo=300); put("storm-1", b(-1), -11, at="peak", head=2.2, lo=400)
put("suck-1", D0 - .02, -9, at="peak", head=.75, fi=.2)
# act 2
put("drop-1", D0, -4, bus_="low"); put("cut-metal-1", D0, -8, wet=-4)
for n, g in ((3, -13), (6, -13)): put("whoosh-2", b(n), g, at="peak"); put("cut-stone-2", b(n), -14)
for n, s in ((8, "tick-1"), (9, "tock-1"), (10, "tick-1")): put(s, b(n), -5, pan=-.4 if s[1] == "i" else .4, wet=-12)
for i, n in enumerate((11, 12, 13)): put(f"stomp-{'lr'[i % 2]}-1", b(n), -5, pan=(-.15, .15)[i % 2], lo=45, wet=-14); put("servo-1", b(n) + B * .52, -13, pan=(.2, -.2)[i % 2], pitch=i % 2)
for i, n in enumerate((14, 15)): put(f"stomp-{'rl'[i % 2]}-1", b(n), -2.5, lo=40, wet=-14); put("servo-2", b(n) + B * .5, -13)
for i, n in enumerate((16, 17, 18, 19)): put("march-1", b(n), -3 - (i % 2), lo=70, wet=-12); put(f"stomp-{'lr'[i % 2]}-2", b(n), -10, lo=45)
SL = [(20, "slash-1", -.2), (28, "slash-2", .2), (40, "slash-3", -.2), (48, "slash-1", .2), (60, "slash-2", 0)]
for n, s, p in SL:
    put(s, b(n) - 13 / 60, -7, pan=p, wet=-12)
    if n < 60: put("cut-metal-2", b(n), -11, wet=-10)
for n in (12, 24.5, 33, 45.4, 56): put("tick-1", b(n), -11, wet=-10)
for n, g in ((20, -9), (22, -9), (24, -7)): put("sand-1", b(n) + .02, g, dur=.75, fo=.5, pan=(n - 22) * .15); 
put("eye-1", b(28) + .05, -3); put("eye-2", b(30), -5); put("whoosh-1", b(32), -5, at="peak", dur=.9); put("whoosh-3", b(33.2), -14, at="peak"); put("shimmer-2", b(37.4), -14, at="peak", lo=500, stop=True, fo=.05); put("cut-glass-1", b(37.4), -13, wet=-6)
W0, WL = b(40), 8 * B
for i in range(4): put(f"key-{i + 1}", W0 + .17 * WL * (i + .2) / 5.99 * 1.5, -5, pan=-.2 + .13 * i)
put("storm-1", b(40) + .72 * WL, -7, at="peak", head=1.75, fi=.25, lo=250); put("cut-glass-2", b(40) + .70 * WL, -11, wet=-4)
for i, n in enumerate((48, 49, 50, 51, 52, 53, 54)): put(f"cell{min(5, i + 1)}-1", b(n) + .03, -5 - (i > 3) * 2, pan=(-1) ** i * .25, pitch=max(0, i - 4) * 2, wet=-14)
put("whoosh-2", b(56.4), -9, at="peak"); put("cell5-2", b(58), -8, pitch=3); put("cut-glass-3", b(58), -12, wet=-6)
# act 3
put("drop-1", S3, -13, bus_="low", dur=2.6, fo=2.0); put("room-1", S3 + .5, -27, fi=2.5, dur=K3["cut"] - .5, fo=.004, lo=60)
for i in range(5): put("tick-1", S3 + K3["st"] + i * K3["sd"] + .03, -9, pan=-.5 + .25 * i, pitch=-1, wet=-8)
put("stone-1", S3 + K3["one"] + .5, -13, wet=-5, pan=.12); put("tick-1", S3 + K3["left"], -4, pan=-.55, wet=-8); put("tock-1", S3 + K3["right"], -4, pan=.55, wet=-8)
for f, g, bs in (("drop-3", 2, "low"), ("drop-2", -6, "low"), ("cut-metal-1", -.5, "sfx"), ("stone-1", 1, "sfx")): put(f, S3 + K3["cut"], g, at="peak" if f == "drop-2" else "onset", bus_=bs, wet=-3 if bs == "sfx" else 0, dur=1.05, fo=.7)
put("tick-1", S3 + K3["blink"], -12, pitch=-5, wet=-8); put("shimmer-3", S3 + K3["cut"], -13, at="peak", stop=True, lo=350); put("suck-1", S3 + K3["cut"], -15, at="peak", stop=True, bus_="low")

# room for the wet sends
R = np.random.default_rng(4); n = int(1.9 * SR); ir = R.standard_normal((n, 2)).astype(np.float32) * np.exp(-np.arange(n) / SR * 4.2)[:, None]; ir = flt(ir, 220, 5200); ir[: int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(bus["wet"][:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32)
bus["low"] = flt(bus["low"], 28, None).astype(np.float32); m = bus["mus"] + bus["sfx"] * db(-2.5) + bus["low"] * db(-3) + wet * db(-3); m = m[: int(DUR * SR)]
q = int(.35 * SR); m[-q:] *= np.linspace(1, 0, q)[:, None] ** 2
meter = pyln.Meter(SR); TGT = -13.0
def limit(x, ceil=db(-1.3)):
    up = resample_poly(x, 4, 1, axis=0); pk = np.abs(up).max(1).reshape(-1, 4).max(1); g = np.minimum(1, ceil / np.maximum(pk, 1e-6)); w = int(.004 * SR); g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1), w + 1)
    rel = np.empty_like(g); a = np.exp(-1 / (.09 * SR)); s = 1.0
    for j in range(len(g)):
        s = g[j] if g[j] < s else 1 - (1 - s) * a if g[j] > 1 - (1 - s) * a else g[j]; rel[j] = s
    return x * rel[:, None]
gain = db(TGT - meter.integrated_loudness(m)); out = limit(m * gain); l1 = meter.integrated_loudness(out); out = limit(out * db(TGT - l1)); 
sf.write(sys.argv[1], out, SR, subtype="PCM_24"); tp = 20 * np.log10(np.abs(resample_poly(out, 4, 1, axis=0)).max())
print(f"{len(out) / SR:.3f} s  {meter.integrated_loudness(out):.1f} LUFS  {tp:.2f} dBTP  {len(log)} effects")
st = lambda a, z: 20 * np.log10(np.sqrt((out[int(a * SR):int(z * SR)] ** 2).mean()) + 1e-9)
for nm, a, z in (("act 0", 0, K0["end"]), ("climb", K0["end"], b(-6)), ("roll", b(-5), b(-1)), ("gap", b(-1) + .1, D0 - .25), ("drop", D0, b(8)), ("verbs", b(8), b(58)), ("stop", S3 + .8, S3 + 3), ("end", S3 + K3["cut"], S3 + K3["cut"] + .4)): print(f"  {nm:6s} {st(a, z):6.1f} dB")
