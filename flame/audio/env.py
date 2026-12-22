"""env.py mix.wav t ... : when the level really jumps around each time"""
import sys, numpy as np, soundfile as sf
x, sr = sf.read(sys.argv[1]); x = np.abs(x).max(1); h = int(.004 * sr)
for t in map(float, sys.argv[2:]):
    i = int((t - .25) * sr); e = np.array([np.sqrt((x[i + k * h: i + (k + 1) * h] ** 2).mean()) for k in range(int(.75 * sr / h))]); d = 20 * np.log10(e + 1e-5); r = np.array([d[k: k + 3].mean() - d[max(0, k - 8): k].mean() if k > 7 else 0 for k in range(len(d) - 3)]); k = r.argmax(); pk = e.argmax()
    print(f"{t:7.3f}  jump {(-.25 + k * .004) * 1000:+5.0f} ms by {r[k]:4.0f} dB   loudest {(-.25 + pk * .004) * 1000:+5.0f} ms   -40..0 ms {d[52:62].mean():5.1f} dB, 0..40 {d[63:73].mean():5.1f}, 100..200 {d[88:112].mean():5.1f}")
