"""draw joints.json on rendered frames: overlay.py joints.json frame.png out.png frame_number"""
import json, sys
from PIL import Image, ImageDraw
j, src, dst, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
pts = next(f for f in json.load(open(j))["frames"] if f["frame"] == n)["joints"]
im = Image.open(src).convert("RGB")
d = ImageDraw.Draw(im)
for name, (x, y) in pts.items():
    d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(255, 255, 255), width=2)
im.save(dst)
