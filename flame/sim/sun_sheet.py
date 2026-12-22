import sys, numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
ks = [int(k) for k in sys.argv[4:]]; d, o, s = sys.argv[1], sys.argv[2], int(sys.argv[3])
I = list(ThreadPoolExecutor(6).map(lambda k: np.asarray(Image.open(f"out/{d}/{k:04d}.jp2").resize((s, s), Image.BOX)), ks))
while len(I) % 4: I.append(I[0] * 0)
Image.fromarray(np.concatenate([np.concatenate(I[i:i + 4], 1) for i in range(0, len(I), 4)], 0)).save(o, quality=88)
