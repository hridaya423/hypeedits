"""light log of a bake that is still running, from its frames. plog.py dir"""
import sys, os, json, numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
d = "out/" + sys.argv[1]; fs = sorted(f for f in os.listdir(d) if f.endswith(".jpg"))[:-8]
def one(f):
    im = Image.open(f"{d}/{f}"); im.draft("RGB", (480, 270)); L = ((np.exp(np.asarray(im).astype(np.float32) / 255 * 8.0067) - 1) / 50).sum(2); k = 1920 / L.shape[1]; T = L.sum(); return [int(f[:4]) - 1, float(T * k * k / 1e5), float((L.sum(0) * (np.arange(L.shape[1]) + .5)).sum() / max(T, 1e-3) * k), float((L.sum(1) * (np.arange(L.shape[0]) + .5)).sum() / max(T, 1e-3) * k)]
json.dump(list(ThreadPoolExecutor(12).map(one, fs)), open(d + "/plog.json", "w")); print(len(fs))
