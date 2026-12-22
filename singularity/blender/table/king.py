"""1997: ebony king from directly above. The base ring (r=1) is the circle."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

a = args()
reset()

ebony = surface("ebony", 0.006, 0.22, coat=0.5, scratch=0.25, prints=0.14, grain=0.12, grain_scale=45,
                Specular_IOR_Level=0.4, Coat_IOR=1.45)
felt = surface("felt", 0.004, 0.9)

SQ = 2.7


def wood(name, tex, lo, hi, rough, seed):
    def col(n):
        g = n.math("MULTIPLY", n.vmath("LENGTH", n.image(tex + "_diff.jpg", n.coords((0.14,) * 3, (seed * .3, seed * .7, 0)), True)), 0.577)
        c = n.node("ShaderNodeCombineColor")
        fine = n.noise(n.coords((14, 0.6, 1), (seed, 0, 0)), 3.0, 6, 0.7)
        v = n.math("MULTIPLY", n.mapr(g, 0.12, 0.62, lo, hi), n.mapr(fine, 0.3, 0.7, 0.55, 1.35))
        for i in range(3):
            n.link(v, c.inputs[i])
        return c.outputs[0]
    return surface(name, 0, rough, coat=0.6, scratch=0.2, prints=0.18, color_socket=col, grain=0.08, seed=seed, tex_scale=0.22)


light = [wood("maple%d" % i, "ash_veneer", 0.035, 0.32, 0.3, i) for i in range(3)]
dark = [wood("dk%d" % i, "black_oak_veneer", 0.001, 0.04, 0.27, i + 3) for i in range(3)]
rng = random.Random(7)
for i in range(-3, 4):
    for j in range(-2, 3):
        m = (dark if (i + j) % 2 else light)[rng.randrange(3)]
        o = box("sq", (SQ - 0.012, SQ - 0.012, 0.3), (i * SQ, j * SQ, -0.15), m, bevel=0.012)
box("under", (30, 20, 0.2), (0, 0, -0.32), felt, bevel=0)

BASE = [(0, 0), (0.93, 0), (0.93, 0), (0.985, 0.05), (1.0, 0.14), (0.975, 0.24), (0.90, 0.30), (0.84, 0.31), (0.84, 0.31),
        (0.865, 0.37), (0.85, 0.45), (0.78, 0.50), (0.70, 0.52), (0.70, 0.52)]
KING = BASE + [(0.56, 0.66), (0.43, 0.95), (0.34, 1.5), (0.29, 2.1), (0.30, 2.4), (0.30, 2.4),
               (0.60, 2.46), (0.64, 2.54), (0.59, 2.62), (0.42, 2.66), (0.42, 2.66), (0.46, 2.74), (0.42, 2.82), (0.30, 2.85), (0.30, 2.85),
               (0.33, 3.0), (0.42, 3.35), (0.52, 3.68), (0.55, 3.76), (0.52, 3.80), (0.52, 3.80), (0.44, 3.79), (0.36, 3.84),
               (0.22, 3.93), (0.14, 3.95), (0.14, 3.95), (0.16, 4.02), (0.12, 4.08), (0.0, 4.09)]
lathe("king", spline(KING), ebony, 256)


def cross(z, m):
    box("post", (0.15, 0.15, 0.55), (0, 0, z + 0.25), m, bevel=0.03)
    for i in range(4):
        an = i * math.pi / 2 + math.radians(18)
        c, s = math.cos(an), math.sin(an)
        pts = [(x * c - y * s, x * s + y * c) for x, y in [(0.02, -0.055), (0.3, -0.07), (0.43, -0.125), (0.43, 0.125), (0.3, 0.07), (0.02, 0.055)]]
        prism("arm", pts, z + 0.34, z + 0.48, m, bevel=0.04, segs=4)
    lathe("boss", spline([(0.11, z + 0.46), (0.105, z + 0.52), (0.07, z + 0.58), (0, z + 0.6)]), m, 64)


cross(4.05, surface("finial", 0.42, 0.18, metal=0.95, scratch=0.25, prints=0.15, grain=0.1))

PAWN = [(0, 0), (0.72, 0), (0.72, 0), (0.78, 0.1), (0.74, 0.22), (0.62, 0.27), (0.62, 0.27), (0.5, 0.45), (0.3, 0.9),
        (0.24, 1.3), (0.24, 1.3), (0.46, 1.36), (0.46, 1.44), (0.24, 1.52), (0.24, 1.52), (0.38, 1.7), (0.43, 1.95),
        (0.34, 2.22), (0.18, 2.34), (0, 2.37)]
maplep = surface("boxwood", 0.28, 0.25, coat=0.4, scratch=0.2, prints=0.18, grain=0.1)
ROOK = BASE[:-2] + [(0.66, 0.6), (0.5, 1.0), (0.46, 1.9), (0.66, 2.05), (0.68, 2.55), (0.68, 2.55), (0.48, 2.55), (0.48, 2.55), (0.46, 2.3), (0, 2.3)]
for (i, j, prof, m, sc) in [(-1, 1, PAWN, ebony, 1), (1, -1, PAWN, maplep, 1), (1, 1, ROOK, ebony, 0.95),
                            (-1, -1, ROOK, maplep, 0.9), (2, 0, PAWN, ebony, 1)]:
    o = lathe("p", spline(prof), m, 128, loc=(i * SQ * 1.04, j * SQ * 0.93, 0))
    o.scale = (sc, sc, sc)

dm = dust_material(0.35)


def on_base(r):
    q = r.random() * 6.283
    rr = r.uniform(0.86, 0.99)
    return (rr * math.cos(q), rr * math.sin(q), 0.31 if rr < 0.93 else 0.17 + (0.99 - rr) * 2)


dust(700, lambda r: (r.uniform(-4.5, 4.5), r.uniform(-2.6, 2.6), 0.002), 3, (0.0018, 0.008), dm)
dust(90, on_base, 4, (0.0015, 0.005), dm)
dust(60, lambda r: (r.uniform(-.5, .5), r.uniform(-.5, .5), 3.83), 5, (0.001, 0.004), dm, fibres=0.02)


cam = camera(1.0, 0.14, focal=200, focus_z=1.3, aperture=0.11)

key = area("key", polar(125, 40, 14), 900, 0.8, spread=55)
strip = area("strip", polar(-15, 28, 9), 260, 0.6, 9)
top = area("top", polar(100, 60, 16), 110, 4, 3)
rim = area("rim", polar(-105, 18, 10), 250, 4, 0.25)


def lights(f):
    aim(key, polar(150 - 46 * smooth01(f / 89.0) - 4 * f / 89.0, 38, 14), (0, 0, 0.8))
    aim(strip, polar(-25 + 30 * f / 89.0, 26, 9), (0, 0, 1))
    return [(key, "location"), (key, "rotation_euler"), (strip, "location"), (strip, "rotation_euler")]


render(a, [cam, lights], edge_blur=14, edge_in=430, exposure=-0.25)
