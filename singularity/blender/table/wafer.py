"""2024: a 300 mm wafer on a chuck. The wafer edge (r=1, notch at the bottom) is the circle."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

a = args()
s = reset()

PX, PY, STREET = 0.118, 0.142, 0.0026


def silicon():
    n = N("silicon")
    sep = n.node("ShaderNodeSeparateXYZ")
    n.link(n.coords(), sep.inputs[0])
    x, y = sep.outputs["X"], sep.outputs["Y"]
    u = n.math("ADD", n.math("DIVIDE", x, PX), 0.5)
    v = n.math("ADD", n.math("DIVIDE", y, PY), 0.5)
    cu, cv = n.math("FLOOR", u), n.math("FLOOR", v)
    lu, lv = n.math("FRACT", u), n.math("FRACT", v)
    du = n.math("MULTIPLY", n.math("MINIMUM", lu, n.math("SUBTRACT", 1.0, lu)), PX)
    dv = n.math("MULTIPLY", n.math("MINIMUM", lv, n.math("SUBTRACT", 1.0, lv)), PY)
    edge = n.math("MINIMUM", du, dv)
    street = n.math("LESS_THAN", edge, STREET)
    seal = n.math("MULTIPLY", n.math("GREATER_THAN", edge, STREET + 0.0012), n.math("LESS_THAN", edge, STREET + 0.0022))

    def xyz(a_, b_, c_=0.0):
        c = n.node("ShaderNodeCombineXYZ")
        for i, q in enumerate((a_, b_, c_)):
            n.val(c.inputs[i], q)
        return c.outputs[0]

    def hashed(vec):
        w = n.node("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        n.link(vec, w.inputs["Vector"])
        return w.outputs["Value"]

    die = hashed(xyz(cu, cv, 3.0))

    def rect(x0, x1, y0, y1):
        m = n.math("MULTIPLY", n.math("GREATER_THAN", lu, x0), n.math("LESS_THAN", lu, x1))
        return n.math("MULTIPLY", m, n.math("MULTIPLY", n.math("GREATER_THAN", lv, y0), n.math("LESS_THAN", lv, y1)))

    def stripes(vec, count):
        return n.math("GREATER_THAN", n.math("FRACT", n.math("MULTIPLY", vec, count)), 0.5)

    tone = 0.2
    diffract = 0.22
    plan = [(0.09, 0.47, 0.56, 0.91, 0.36, lv, 24, 1.0), (0.53, 0.91, 0.56, 0.91, 0.36, lv, 24, 0.85),
            (0.09, 0.30, 0.09, 0.50, 0.14, lu, 20, 0.35), (0.34, 0.66, 0.09, 0.50, 0.46, lu, 30, 0.6),
            (0.70, 0.91, 0.30, 0.50, 0.27, lv, 9, 0.5), (0.70, 0.91, 0.09, 0.26, 0.1, lu, 8, 0.2)]
    for x0, x1, y0, y1, t, axis, count, d in plan:
        m = rect(x0, x1, y0, y1)
        level = n.math("ADD", t, n.math("MULTIPLY", stripes(axis, count), 0.06))
        tone = n.math("ADD", n.math("MULTIPLY", tone, n.math("SUBTRACT", 1.0, m)), n.math("MULTIPLY", level, m))
        diffract = n.math("ADD", n.math("MULTIPLY", diffract, n.math("SUBTRACT", 1.0, m)), n.math("MULTIPLY", d, m))
    pads = n.math("MULTIPLY", n.math("MULTIPLY", n.math("LESS_THAN", edge, STREET + 0.0062), n.math("GREATER_THAN", edge, STREET + 0.003)),
                  n.math("GREATER_THAN", n.math("FRACT", n.math("MULTIPLY", n.math("ADD", x, y), 150)), 0.45))
    tone = n.math("ADD", tone, n.math("MULTIPLY", pads, 0.45))
    tone = n.math("ADD", tone, n.math("MULTIPLY", seal, 0.3))
    tone = n.math("ADD", tone, n.math("MULTIPLY", n.math("SUBTRACT", die, 0.5), 0.05))
    tone = n.math("MULTIPLY", tone, n.math("SUBTRACT", 1.0, n.math("MULTIPLY", street, 0.7)))
    rad = n.vmath("LENGTH", n.coords((1, 1, 0)))
    bare = n.math("GREATER_THAN", rad, 0.972)
    tone = n.math("ADD", n.math("MULTIPLY", tone, n.math("SUBTRACT", 1.0, bare)), n.math("MULTIPLY", bare, 0.26))
    col = n.node("ShaderNodeCombineColor")
    for i in range(3):
        n.link(tone, col.inputs[i])

    sweep = n.node("ShaderNodeValue")
    along = n.vmath("LENGTH", n.vmath("SUBTRACT", n.coords((1, 1, 0)), (-3.4, 2.9, 0.0)))

    def band(offset, width):
        d = n.math("SUBTRACT", along, n.math("ADD", sweep.outputs[0], offset))
        return n.math("POWER", 2.718, n.math("MULTIPLY", n.math("POWER", n.math("DIVIDE", d, width), 2), -1.0))

    bands = n.math("ADD", band(0.0, 0.22), n.math("ADD", n.math("MULTIPLY", band(0.62, 0.06), 0.55), n.math("MULTIPLY", band(-0.72, 0.12), 0.3)))
    flash = n.math("ADD", 0.25, n.math("MULTIPLY", n.math("POWER", die, 3.0), 1.5))
    fringe = n.math("ADD", 0.7, n.math("MULTIPLY", n.math("SINE", n.math("ADD", n.math("MULTIPLY", along, 46), n.math("MULTIPLY", diffract, 5.0))), 0.3))
    glow = n.math("MULTIPLY", n.math("MULTIPLY", bands, flash), n.math("MULTIPLY", fringe, diffract))
    glow = n.math("MULTIPLY", glow, n.math("MULTIPLY", n.math("SUBTRACT", 1.0, street), n.math("SUBTRACT", 1.0, bare)))
    glow = n.math("MULTIPLY", glow, 2.3)

    smear = n.vmath("LENGTH", n.image("Fingerprints001/Fingerprints001_2K-JPG_Color.jpg", n.coords((0.8,) * 3, (0.4, 0.2, 0))))
    scr = n.vmath("LENGTH", n.image("Scratches004/Scratches004_2K-JPG_Color.jpg", n.coords((0.55,) * 3, rot=(0, 0, 0.9))))
    patch = n.mapr(n.noise(n.coords(), 1.7, 3), 0.55, 0.72, 0.0, 1.0)
    rough = n.math("ADD", 0.07, n.math("ADD", n.math("MULTIPLY", street, 0.25), n.math("MULTIPLY", n.math("MULTIPLY", smear, patch), 0.18)))
    rough = n.math("ADD", rough, n.math("MULTIPLY", scr, 0.1))
    height = n.math("ADD", n.math("MULTIPLY", street, -1.0), n.math("MULTIPLY", seal, 0.4))
    b = n.bsdf(Base_Color=col.outputs[0], Metallic=1.0, Roughness=rough, Normal=n.bump(height, 0.5, 0.0015),
               Emission_Color=(1, 1, 1, 1), Emission_Strength=glow)
    return n.m, sweep.outputs[0]


si, sweep = silicon()

outline = []
NOTCH = math.radians(270)
for i in range(1440):
    q = 2 * math.pi * i / 1440
    d = abs(math.atan2(math.sin(q - NOTCH), math.cos(q - NOTCH)))
    r = 1.0 - 0.034 * max(0.0, 1 - (d / 0.032) ** 2)
    outline.append((r * math.cos(q), r * math.sin(q)))
prism("wafer", outline, -0.014, 0.0, si, bevel=0).data.shade_flat()


def edge_material():
    n = N("edge")
    sep = n.node("ShaderNodeSeparateXYZ")
    n.link(n.coords(), sep.inputs[0])
    ang = n.math("ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
    phase = n.node("ShaderNodeValue")
    c = n.math("COSINE", n.math("SUBTRACT", ang, phase.outputs[0]))
    glow = n.math("ADD", 0.045, n.math("ADD", n.math("MULTIPLY", n.math("POWER", n.math("MAXIMUM", c, 0.0), 5.0), 0.9),
                                      n.math("MULTIPLY", n.math("POWER", n.math("MAXIMUM", n.math("MULTIPLY", c, -1), 0.0), 12.0), 0.35)))
    n.bsdf(Base_Color=(0.45, 0.45, 0.45, 1), Metallic=1.0, Roughness=0.15, Emission_Color=(1, 1, 1, 1), Emission_Strength=glow)
    return n.m, phase.outputs[0]


edge_m, phase = edge_material()
rim = [(x * 0.997, y * 0.997) for x, y in outline]
cu = bpy.data.curves.new("rim", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = 0.0032
sp = cu.splines.new("POLY")
sp.points.add(len(rim) - 1)
for i, (x, y) in enumerate(rim):
    sp.points[i].co = (x, y, -0.0005, 1)
sp.use_cyclic_u = True
ro = bpy.data.objects.new("rim", cu)
ro.data.materials.append(edge_m)
s.collection.objects.link(ro)

chuck = surface("chuck", 0.05, 0.3, metal=0.9, scratch=0.4, prints=0.15, grain=0.3, grain_scale=45, seed=5)
chuck_d = surface("chuckd", 0.006, 0.5, metal=0.6, grain=0.4, grain_scale=60, seed=6)
lathe("plate", [(0, -0.09), (1.3, -0.09), (1.31, -0.08), (2.3, -0.08), (2.32, -0.11), (4.5, -0.11)], chuck, 256)
for k, (r, w) in enumerate([(1.1, 0.022), (1.16, 0.006), (1.55, 0.022), (1.61, 0.006), (2.12, 0.03), (2.75, 0.008), (2.95, 0.008), (3.4, 0.03)]):
    z = -0.09 if r < 1.3 else (-0.08 if r < 2.3 else -0.11)
    lathe("g%d" % k, [(r - w, z - 0.001), (r - w * 0.6, z + 0.006), (r - w * 0.4, z - 0.001)], chuck, 256)
    lathe("t%d" % k, [(r - w * 0.4, z + 0.001), (r + w * 0.4, z + 0.001)], chuck_d, 256)
    lathe("h%d" % k, [(r + w * 0.4, z - 0.001), (r + w * 0.6, z + 0.006), (r + w, z - 0.001)], chuck, 256)
for k in range(4):
    q = math.radians(45 + 90 * k)
    box("slot", (1.1, 0.05, 0.006), (1.9 * math.cos(q), 1.9 * math.sin(q), -0.078), chuck_d, bevel=0.002, rot=(0, 0, q))
for k in range(8):
    q = math.radians(22.5 + 45 * k)
    for rr in (1.42, 1.72):
        lathe("hole", [(0.0, -0.07), (0.035, -0.072), (0.05, -0.085)], chuck_d, 32, loc=(rr * math.cos(q), rr * math.sin(q), 0))
        lathe("screw", [(0.05, -0.085), (0.058, -0.068), (0.068, -0.082)], chuck, 48, loc=(rr * math.cos(q), rr * math.sin(q), 0))

dm = dust_material(0.4)
dust(260, lambda r: (lambda q, rr: (rr * math.cos(q), rr * math.sin(q), 0.0015))(r.random() * 6.283, 0.99 * math.sqrt(r.random())), 21, (0.0006, 0.0032), dm, fibres=0.04)
dust(140, lambda r: (r.uniform(-3.6, 3.6), r.uniform(-2.1, 2.1), -0.07), 22, (0.001, 0.004), dm)

n = N("sky")
e = n.node("ShaderNodeEmission")
sep = n.node("ShaderNodeSeparateXYZ")
n.link(n.coords(), sep.inputs[0])
diag = n.math("ADD", n.math("MULTIPLY", sep.outputs["X"], -0.64), n.math("MULTIPLY", sep.outputs["Y"], 0.77))
g = n.mapr(diag, -1.2, 1.5, 0.025, 0.5, smooth=True)
soft = n.mapr(n.math("ABSOLUTE", n.math("ADD", diag, 0.75)), 0.0, 0.3, 0.16, 0.0, smooth=True)
n.val(e.inputs["Strength"], n.math("ADD", g, soft))
n.link(e.outputs[0], n.out.inputs[0])
bm = bmesh.new()
bm.faces.new([bm.verts.new((x * 3.2, y * 2.4, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
sky = obj("sky", bm, n.m, smooth=False, loc=(0, 0, 12))
sky.visible_camera = sky.visible_shadow = sky.visible_diffuse = False

cam = camera(1.0, 0.0, focal=200, focus_z=0.0, aperture=0.16)
area("key", polar(135, 30, 9), 380, 0.7, spread=70)
area("strip", polar(-25, 22, 7), 110, 0.4, 7)


def light(f):
    u = f / 89.0
    sweep.default_value = 3.75 + 1.65 * u
    phase.default_value = math.radians(135 - 70 * u)
    sky.location = (-0.5 + 1.0 * u, 0.35 - 0.7 * u, 12)
    return [(sweep, "default_value"), (phase, "default_value"), (sky, "location")]


render(a, [cam, light], edge_blur=10, edge_in=430, exposure=0.0)
