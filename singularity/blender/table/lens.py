"""2012: front-on cine lens. The bright rim of the front element (r=1) is the circle; the iris snaps 20-44."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

a = args()
s = reset()
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.5
s.cycles.max_bounces = 10

anod = surface("anodised", 0.009, 0.34, metal=0.6, scratch=0.25, prints=0.14, grain=0.35, grain_scale=55)
satin = surface("satin", 0.035, 0.3, metal=0.85, scratch=0.3, prints=0.16, grain=0.2, grain_scale=70, seed=2)
chrome = surface("chrome", 0.55, 0.14, metal=1.0, scratch=0.25, prints=0.1, grain=0.08, seed=3)
flock = surface("flock", 0.004, 0.55, grain=0.5, grain_scale=80, scratch=0.05)
paint = surface("paint", 0.62, 0.45, scratch=0.2, prints=0.1, grain=0.3, grain_scale=60)
blade_m = surface("blade", 0.11, 0.3, metal=0.9, scratch=0.12, prints=0.14, grain=0.15, grain_scale=90, seed=4)


def rim_material():
    """Chrome chamfer with a painted-in travelling arc so the circle always reads."""
    n = N("rim")
    sep = n.node("ShaderNodeSeparateXYZ")
    n.link(n.coords(), sep.inputs[0])
    ang = n.math("ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
    phase = n.node("ShaderNodeValue")
    c = n.math("COSINE", n.math("SUBTRACT", ang, phase.outputs[0]))
    main = n.math("POWER", n.math("MAXIMUM", c, 0.0), 6.0)
    back = n.math("POWER", n.math("MAXIMUM", n.math("MULTIPLY", c, -1.0), 0.0), 14.0)
    grit = n.mapr(n.noise(n.coords(), 40.0, 4, 0.7), 0.3, 0.7, 0.6, 1.3)
    glow = n.math("MULTIPLY", n.math("ADD", n.math("ADD", 0.07, n.math("MULTIPLY", main, 1.1)), n.math("MULTIPLY", back, 0.45)), grit)
    b = n.bsdf(Base_Color=(0.55, 0.55, 0.55, 1), Metallic=1.0, Roughness=0.18, Emission_Color=(1, 1, 1, 1), Emission_Strength=glow)
    return n.m, phase.outputs[0]


rim_mat, rim_phase = rim_material()


def ring(name, profile, mat, segs=360):
    return lathe(name, spline(profile, 5), mat, segs)


ring("bezel", [(0.943, -0.12), (0.95, -0.02), (0.963, 0.0), (0.963, 0.0), (0.989, 0.0), (0.989, 0.0), (1.0, -0.03), (1.0, -0.1)], rim_mat)
ring("well", [(1.0, -0.1), (1.035, -0.12), (1.06, -0.06), (1.06, -0.06), (1.08, -0.045), (1.08, -0.045),
              (1.34, -0.045), (1.34, -0.045), (1.355, 0.02), (1.375, 0.04)], anod)
ring("lip", [(1.375, 0.04), (1.40, 0.075), (1.44, 0.07), (1.455, 0.03), (1.455, 0.03), (1.47, -0.02)], satin)
ring("barrel", [(1.47, -0.02), (1.50, 0.01), (1.62, 0.0), (1.64, -0.05), (1.64, -0.05), (1.66, -0.3), (1.72, -0.33),
                (1.72, -1.6)], anod)
for k, rr in enumerate((1.515, 1.545, 1.575, 1.605)):
    ring("groove%d" % k, [(rr - 0.012, 0.0), (rr, 0.022), (rr + 0.012, 0.0)], satin)
for i in range(150):
    q = i / 150 * 2 * math.pi
    box("knurl", (0.17, 0.042, 0.1), (1.74 * math.cos(q), 1.74 * math.sin(q), -0.42), satin, bevel=0.016, segs=2, rot=(0, 0, q))
ring("outer", [(1.70, -0.52), (1.86, -0.55), (1.88, -0.62), (1.88, -0.62), (2.02, -0.66), (2.06, -0.75), (2.06, -2.0)], anod)


def glyph(ch, angle, radius, size, mat):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = ch
    cu.size = size
    cu.align_x = cu.align_y = "CENTER"
    cu.extrude = 0.002
    font = "C:/Windows/Fonts/bahnschrift.ttf"
    if os.path.exists(font):
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new("t", cu)
    o.data.materials.append(mat)
    o.location = (radius * math.cos(angle), radius * math.sin(angle), -0.043)
    o.rotation_euler = (0, 0, angle - math.pi / 2)
    s.collection.objects.link(o)


def engrave(text, centre_deg, radius=1.21, size=0.135):
    step = size * 0.66 / radius
    start = math.radians(centre_deg) + step * (len(text) - 1) / 2
    for i, ch in enumerate(text):
        if ch != " ":
            glyph(ch, start - step * i, radius, size, paint)


engrave("50 1:1.4", 90)
engrave("\u00d8 58", 210)
engrave("\u221e 0.45m", 330)
for deg in list(range(248, 293, 5)) + list(range(20, 46, 5)) + list(range(135, 166, 5)):
    q = math.radians(deg)
    long = deg % 15 == 0
    box("tick", (0.09 if long else 0.05, 0.008, 0.004), (1.20 * math.cos(q), 1.20 * math.sin(q), -0.044), paint, bevel=0, rot=(0, 0, q))
box("dot", (0.05, 0.05, 0.006), (0, -1.14, -0.043), paint, bevel=0.022)

ring("tube", [(0.955, -0.12), (0.93, -0.2), (0.90, -0.22), (0.90, -0.30), (0.86, -0.32), (0.82, -0.34), (0.82, -0.34), (0.82, -0.5)], flock)
for k, (r, z) in enumerate([(0.94, -0.16), (0.90, -0.26), (0.84, -0.33)]):
    ring("edge%d" % k, [(r - 0.02, z - 0.012), (r - 0.008, z), (r + 0.004, z - 0.012)], satin)
ring("irisframe", [(0.62, -0.60), (0.64, -0.55), (0.70, -0.52), (0.82, -0.5)], anod)
ring("irislip", [(0.615, -0.6), (0.63, -0.575), (0.645, -0.585)], satin)
ring("rear", [(0.82, -0.5), (0.84, -0.75), (0.84, -1.5), (0.0, -1.55)], flock)
ring("rearmount", [(0.30, -1.18), (0.33, -1.12), (0.37, -1.15), (0.45, -1.3)], satin)
ring("rearmount2", [(0.55, -1.3), (0.57, -1.22), (0.61, -1.26), (0.66, -1.42)], anod)

BLADES = 9
blades = []


def blade_mesh():
    """Crescent whose curved inner edge lies on the local +x side of the origin."""
    pts = []
    for i in range(33):
        t = -0.92 + 1.84 * i / 32
        pts.append((0.55 * t * t * 0.42 - 0.0 + 0.16 * max(0.0, t) ** 2, t * 0.62))
    pts += [(0.95, 0.62), (0.95, -0.62)]
    return pts


for i in range(BLADES):
    o = prism("blade%d" % i, blade_mesh(), -0.003, 0.003, blade_m, bevel=0.0022, segs=1)
    blades.append(o)


def aperture(f):
    wide, shut = 0.50, 0.075
    if f <= 20:
        return wide
    if f < 28:
        u = (f - 20) / 8
        return wide + (shut - wide) * (u * u * (3 - 2 * u))
    if f < 34:
        return shut + 0.014 * math.exp(-(f - 28) / 2.0) * math.sin((f - 28) * 2.4)
    if f < 44:
        u = (f - 34) / 10
        return shut + (wide - shut) * (1 - (1 - u) ** 3)
    return wide


def iris(f):
    ap = aperture(f)
    twist = (0.50 - ap) * 1.3
    out = []
    for i, o in enumerate(blades):
        q = 2 * math.pi * i / BLADES + twist + 0.2
        o.location = (ap * math.cos(q), ap * math.sin(q), -0.66 + 0.004 * i)
        o.rotation_euler = (math.radians(2.2), 0, q)
        out += [(o, "location"), (o, "rotation_euler")]
    return out


def glass(name, gain, rough, seed):
    """Transparent with a fresnel-like coated reflection: stable ghosts of the softboxes, no refraction noise."""
    n = N(name)
    tr = n.node("ShaderNodeBsdfTransparent")
    gl = n.node("ShaderNodeBsdfGlossy")
    smudge = n.vmath("LENGTH", n.image("Fingerprints001/Fingerprints001_2K-JPG_Color.jpg", n.coords((0.45,) * 3, (seed, 0.3, 0))))
    patch = n.mapr(n.noise(n.coords(loc=(seed * 2, 0, 0)), 1.4, 3), 0.5, 0.68, 0.0, 1.0)
    dirt = n.math("MULTIPLY", smudge, patch)
    n.val(gl.inputs["Roughness"], n.math("ADD", rough, n.math("MULTIPLY", dirt, 0.25)))
    lw = n.node("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.3
    fac = n.math("ADD", gain, n.math("MULTIPLY", lw.outputs["Fresnel"], gain * 2.0))
    gl.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
    mix = n.node("ShaderNodeMixShader")
    n.val(mix.inputs[0], fac)
    n.link(tr.outputs[0], mix.inputs[1])
    n.link(gl.outputs[0], mix.inputs[2])
    haze = n.node("ShaderNodeBsdfDiffuse")
    haze.inputs["Color"].default_value = (0.6, 0.6, 0.6, 1)
    mix2 = n.node("ShaderNodeMixShader")
    n.val(mix2.inputs[0], n.math("MULTIPLY", dirt, 0.012))
    n.link(mix.outputs[0], mix2.inputs[1])
    n.link(haze.outputs[0], mix2.inputs[2])
    n.link(mix2.outputs[0], n.out.inputs[0])
    return n.m


def cap(name, radius, rim_z, sag, mat):
    R = (radius * radius + sag * sag) / (2 * abs(sag))
    prof = []
    for k in range(48, -1, -1):
        r = radius * k / 48
        h = math.sqrt(R * R - r * r) - math.sqrt(R * R - radius * radius)
        prof.append((r, rim_z + math.copysign(h, sag)))
    o = lathe(name, prof, mat, 256)
    o.visible_shadow = False
    return o


cap("front", 0.958, -0.1, 0.24, glass("g1", 0.05, 0.015, 1))
cap("second", 0.86, -0.36, -0.13, glass("g2", 0.035, 0.02, 2))
cap("third", 0.7, -0.5, 0.09, glass("g3", 0.035, 0.012, 3))
cap("behind", 0.6, -0.9, 0.2, glass("g4", 0.06, 0.03, 4))
cap("deep", 0.5, -1.3, -0.16, glass("g5", 0.12, 0.05, 5))

dm = dust_material(0.4)


def on_front(r):
    q, rr = r.random() * 6.283, 0.93 * math.sqrt(r.random())
    R = (0.958 ** 2 + 0.24 ** 2) / 0.48
    return (rr * math.cos(q), rr * math.sin(q), -0.1 + math.sqrt(R * R - rr * rr) - math.sqrt(R * R - 0.958 ** 2) + 0.002)


dust(130, on_front, 8, (0.0008, 0.0045), dm, fibres=0.05)
dust(220, lambda r: (lambda q, rr: (rr * math.cos(q), rr * math.sin(q), -0.04))(r.random() * 6.283, r.uniform(1.09, 1.33)), 9, (0.0007, 0.0038), dm)

cam = camera(1.0, 0.0, focal=200, focus_z=-0.12, aperture=0.11)


def emitter(name, loc, size, strength, target=(0, 0, 0), round_=False):
    """Softbox seen only in reflections."""
    n = N(name)
    e = n.node("ShaderNodeEmission")
    uv = n.coords(space="Generated")
    d = n.vmath("SUBTRACT", uv, (0.5, 0.5, 0.0))
    sep = n.node("ShaderNodeSeparateXYZ")
    n.link(d, sep.inputs[0])
    ax = n.math("ABSOLUTE", sep.outputs["X"])
    ay = n.math("ABSOLUTE", sep.outputs["Y"])
    edge = n.vmath("LENGTH", n.vmath("MULTIPLY", d, (1.0, 1.0, 0.0))) if round_ else n.math("MAXIMUM", ax, ay)
    n.val(e.inputs["Strength"], n.math("MULTIPLY", n.mapr(edge, 0.08, 0.5, 1.0, 0.0, smooth=True), strength))
    n.link(e.outputs[0], n.out.inputs[0])
    bm = bmesh.new()
    sx, sy = size
    vs = [bm.verts.new((x * sx / 2, y * sy / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(vs)
    o = obj(name, bm, n.m, smooth=False)
    aim(o, loc, target)
    o.visible_camera = False
    o.visible_shadow = False
    return o


box_a = emitter("boxA", polar(128, 62, 10), (3.0, 3.0), 1.6, round_=True)
def arc_emitter(name, z, r0, r1, a0, a1, strength):
    n = N(name)
    sep = n.node("ShaderNodeSeparateXYZ")
    n.link(n.coords(), sep.inputs[0])
    rad = n.math("SQRT", n.math("ADD", n.math("POWER", sep.outputs["X"], 2), n.math("POWER", sep.outputs["Y"], 2)))
    mid = math.radians((a0 + a1) / 2)
    along = n.math("ADD", n.math("MULTIPLY", sep.outputs["X"], math.cos(mid)), n.math("MULTIPLY", sep.outputs["Y"], math.sin(mid)))
    along = n.math("DIVIDE", along, rad)
    fade = n.mapr(along, math.cos(math.radians((a1 - a0) / 2)), 1.0, 0.0, 1.0, smooth=True)
    across = n.mapr(n.math("ABSOLUTE", n.math("SUBTRACT", rad, (r0 + r1) / 2)), 0.0, (r1 - r0) / 2, 1.0, 0.0, smooth=True)
    e = n.node("ShaderNodeEmission")
    n.val(e.inputs["Strength"], n.math("MULTIPLY", n.math("MULTIPLY", fade, across), strength))
    n.link(e.outputs[0], n.out.inputs[0])
    bm = bmesh.new()
    vs = [bm.verts.new((x * r1, y * r1, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(vs)
    o = obj(name, bm, n.m, smooth=False, loc=(-0.7, 0.55, z))
    o.visible_camera = o.visible_shadow = o.visible_diffuse = False
    return o


box_b = arc_emitter("arc", 9.0, 2.2, 3.5, 275, 385, 3.2)
dot_c = emitter("boxC", polar(55, 78, 12), (0.8, 0.8), 2.0, round_=True)
inner = area("inner", (-0.55, 0.55, -0.38), 2.2, 0.35, target=(0.15, -0.15, -0.66))
inner.visible_glossy = inner.visible_camera = False
inner2 = area("inner2", (0.6, -0.45, -0.45), 0.7, 0.2, target=(-0.1, 0.1, -0.66))
inner2.visible_camera = False

key = area("key", polar(135, 38, 9), 420, 0.6, spread=70)
strip = area("strip", polar(-30, 24, 7), 90, 0.4, 6)
area("rim", polar(-60, 14, 8), 300, 3, 0.2)


noglass = bpy.data.collections.new("noglass")
for o in s.collection.objects:
    if o.type in ("MESH", "FONT") and o.data.materials and not o.data.materials[0].name.startswith("g"):
        noglass.objects.link(o)
for o in s.collection.objects:
    if o.type == "LIGHT":
        o.light_linking.receiver_collection = noglass


def lights(f):
    u = f / 89.0
    aim(key, polar(142 - 30 * u, 38, 9))
    aim(box_a, polar(132 - 14 * u, 62, 10))
    box_b.rotation_euler = (0, 0, math.radians(-25 + 50 * u))
    rim_phase.default_value = math.radians(140 - 50 * u)
    return [(o, p) for o in (key, box_a, box_b) for p in ("location", "rotation_euler")] + [(rim_phase, "default_value")]


render(a, [cam, iris, lights], edge_blur=9, edge_in=520, exposure=0.0)
