import sys, numpy as np; from PIL import Image
d, o, cols, sc = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); I = []
for k in sys.argv[5:]:
    e = np.asarray(Image.open(f"out/{d}/{int(k):04d}.jpg").resize((int(1920 * sc), int(1080 * sc)), Image.BOX)).astype(np.float32) / 255; L = (np.exp(e * 8.0067) - 1) / 50; I.append((1 - np.exp(-L)) ** (1 / 2.2))
while len(I) % cols: I.append(I[0] * 0)
Image.fromarray((np.concatenate([np.concatenate(I[i:i + cols], 1) for i in range(0, len(I), cols)], 0) * 255).astype(np.uint8)).save(o, quality=90)
