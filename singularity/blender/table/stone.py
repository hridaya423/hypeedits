"""2016: move 37. The white stone lands at frame 12, settles by 24 and is then the circle."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

a = args()
s = reset()
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.5

GRID = 2.09
HIT, SETTLED = 12, 24

n = N("board")
g = n.math("MULTIPLY", n.vmath("LENGTH", n.image("ash_veneer_diff.jpg", n.coords((0.16,) * 3, rot=(0, 0, math.pi / 2)), True)), 0.577)
grain = n.noise(n.coords((0.35, 11, 1)), 2.0, 7, 0.72)
tone = n.math("MULTIPLY", n.mapr(g, 0.15, 0.65, 0.06, 0.25), n.mapr(grain, 0.34, 0.66, 0.62, 1.3))


def line_mask(axis):
    sep = n.node("ShaderNodeSeparateXYZ")
    n.link(n.coords(), sep.inputs[0])
    wob = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(n.coords((9,) * 3), 1.0, 3), 0.5), 0.012)
    u = n.math("ADD", n.math("DIVIDE", sep.outputs[axis], GRID), 0.5)
    d = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", u), 0.5))
    d = n.math("ADD", n.math("MULTIPLY", d, GRID), wob)
    return n.mapr(d, 0.017, 0.026, 1.0, 0.0, smooth=True)


ink = n.math("MAXIMUM", line_mask("X"), line_mask("Y"))
v = n.mapr(ink, 0, 1, 0, 1)
col = n.node("ShaderNodeMix", data_type="RGBA")
combine = n.node("ShaderNodeCombineColor")
for i in range(3):
    n.link(tone, combine.inputs[i])
n.link(v, col.inputs[0])
n.link(combine.outputs[0], col.inputs[6])
col.inputs[7].default_value = (0.004, 0.004, 0.004, 1)
sc = n.vmath("LENGTH", n.image("Scratches004/Scratches004_2K-JPG_Color.jpg", n.coords((0.2,) * 3, rot=(0, 0, 0.7))))
smudge = n.vmath("LENGTH", n.image("SurfaceImperfections003/SurfaceImperfections003_2K-JPG_Color.jpg", n.coords((0.13,) * 3, rot=(0, 0, 2.0))))
rough = n.math("ADD", 0.3, n.math("ADD", n.math("MULTIPLY", sc, 0.35), n.math("MULTIPLY", smudge, 0.2)))
normal = n.bump(sc, 0.3, 0.006)
normal = n.bump(grain, 0.25, 0.008, normal)
normal = n.bump(ink, 0.7, -0.012, normal)
b = n.bsdf(Base_Color=col.outputs[2], Roughness=rough, Normal=normal)
b.inputs["Coat Weight"].default_value = 0.25
b.inputs["Coat Roughness"].default_value = 0.2
box("board", (40, 30, 0.4), (0, 0, -0.2), n.m, bevel=0)


def shell(seed):
    def col(n):
        rng = random.Random(seed)
        centre = n.coords((1, 1, 1), (2.3 + rng.random(), -1.4, 0))
        warp = n.math("MULTIPLY", n.noise(n.coords(loc=(seed, 0, 0)), 1.3, 3), 0.35)
        rad = n.math("ADD", n.vmath("LENGTH", centre), warp)
        cv = n.node("ShaderNodeCombineXYZ")
        n.link(rad, cv.inputs[0])
        bands = n.noise(cv.outputs[0], 8.0, 5, 0.8)
        val = n.math("MULTIPLY", n.mapr(bands, 0.38, 0.62, 0.32, 0.68), n.mapr(n.noise(n.coords(), 1.6, 4), 0.3, 0.7, 0.92, 1.05))
        c = n.node("ShaderNodeCombineColor")
        for i in range(3):
            n.link(val, c.inputs[i])
        return c.outputs[0]
    return surface("shell%d" % seed, 0, 0.22, coat=0.6, scratch=0.25, prints=0.14, color_socket=col, grain=0.05,
                   grain_scale=30, seed=seed, Specular_IOR_Level=0.55)


def slate(seed):
    return surface("slate%d" % seed, 0.0075, 0.3, coat=0.15, scratch=0.3, prints=0.16, grain=0.35, grain_scale=38,
                   seed=seed, Specular_IOR_Level=0.45)


T = 0.43
PROFILE = []
for k in range(65):
    q = -math.pi / 2 + math.pi * k / 64
    c, sn = math.cos(q), math.sin(q)
    PROFILE.append((abs(c) ** 0.82 if k not in (0, 64) else 0.0, math.copysign(abs(sn) ** 1.12, sn) * T))


def stone(name, mat, loc):
    return lathe(name, PROFILE, mat, 256, loc=loc)


hero = stone("hero", shell(1), (0, 0, T))
rng = random.Random(37)
near = []
whites, blacks = [shell(2), shell(3), shell(4)], [slate(1), slate(2), slate(3)]
for k, (i, j, white) in enumerate([(-1, -1, 0), (-2, 0, 1), (-2, -1, 0), (1, 1, 0), (2, 1, 1), (2, 0, 0), (1, -1, 1), (-1, 1, 1), (-2, 1, 0)]):
    loc = Vector((i * GRID + rng.uniform(-.04, .04), j * GRID + rng.uniform(-.04, .04), T))
    o = stone("n%d" % k, (whites if white else blacks)[k % 3], loc)
    o.scale = (1, 1, 1) if white else (1.01, 1.01, 1.06)
    o.rotation_euler = (0, 0, rng.random() * 6)
    near.append((o, loc.copy()))

dm = dust_material(0.45)
dust(900, lambda r: (r.uniform(-4.5, 4.5), r.uniform(-2.6, 2.6), 0.002), 11, (0.0015, 0.007), dm)


def hero_state(f):
    if f <= HIT:
        u = max(-0.2, f / HIT)
        fall = 1 - math.copysign(abs(u) ** 1.6, u)
        h, tilt = 13.0 * fall, math.radians(5 + 24 * fall)
        off, yaw = (0.55 * fall, 0.35 * fall), 0.9 * fall
    else:
        t = f - HIT
        if t < 7:
            h = 0.16 * math.sin(math.pi * t / 7)
        elif t < 11:
            h = 0.03 * math.sin(math.pi * (t - 7) / 4)
        else:
            h = 0.0
        k = max(0.0, 1 - t / (SETTLED - HIT)) ** 2
        tilt = math.radians(5) * k * math.cos(t * 1.15)
        off, yaw = (0, 0), -0.07 * math.sin(t * 0.9) * k
    hero.location = (off[0], off[1], T + h + abs(math.sin(tilt)) * 0.75)
    hero.rotation_euler = (tilt * 0.5, -tilt * 0.87, yaw)
    return [(hero, "location"), (hero, "rotation_euler")]


def shiver(f):
    out = []
    t = f - HIT
    for k, (o, home) in enumerate(near):
        e = 0.0 if t <= 0 or f >= SETTLED + 6 else math.exp(-t / 4.0) * math.sin(t * 2.3 + (k % 3))
        d = home.copy()
        d.z = 0
        dist = d.length
        d.normalize()
        amp = 0.05 / max(1.0, dist / GRID)
        o.location = home + d * e * amp
        o.rotation_euler[0] = e * math.radians(1.6) * d.y
        o.rotation_euler[1] = -e * math.radians(1.6) * d.x
        out += [(o, "location"), (o, "rotation_euler")]
    return out


puff_mat = dust_material(0.45)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
me = bpy.data.meshes.new("puff")
bm.to_mesh(me)
bm.free()
me.materials.append(puff_mat)
pr = random.Random(5)
puff = []
for i in range(2600):
    o = bpy.data.objects.new("pf%d" % i, me)
    s.collection.objects.link(o)
    q = pr.random() * 6.283
    lobe = 1 + 0.45 * math.sin(q * 3 + 1) + 0.25 * math.sin(q * 7)
    o.visible_shadow = False
    puff.append((o, q, pr.uniform(0.7, 0.98), 0.15 + pr.expovariate(1 / 0.42) * lobe, pr.random() ** 2 * 0.5,
                 0.0014 + 0.0085 * pr.random() ** 4))


def puff_state(f):
    out = []
    t = f - HIT
    for o, q, r0, v, vz, size in puff:
        if t <= 0:
            o.scale = (0, 0, 0)
            r, z = r0, 0.0
        else:
            run = 1 - math.exp(-t / 4.5)
            r = r0 + v * run * 1.1 + 0.0015 * t
            z = max(0.004, 0.03 + vz * run - 0.00006 * t * t)
            k = size * (1 - 0.45 * smooth01((t - 8) / 60.0))
            o.scale = (k, k, k)
        o.location = (r * math.cos(q), r * math.sin(q), z)
        out += [(o, "location"), (o, "scale")]
    return out


cam = camera(1.0, T, focal=200, focus_z=0.7, aperture=0.22, push_from=SETTLED)

fall_light = area("fall", (0, 0, 20), 0, 2.0)
glare_light = area("fallrim", (0, 0, 20), 0, 1.0)

pn = N("puffvol")
radius_v = pn.node("ShaderNodeValue")
amount_v = pn.node("ShaderNodeValue")
sep = pn.node("ShaderNodeSeparateXYZ")
pn.link(pn.coords(), sep.inputs[0])
rr = pn.math("SQRT", pn.math("ADD", pn.math("POWER", sep.outputs["X"], 2), pn.math("POWER", sep.outputs["Y"], 2)))
billow = pn.noise(pn.coords(), 3.2, 6, 0.7)
rr = pn.math("ADD", rr, pn.math("MULTIPLY", pn.math("SUBTRACT", billow, 0.5), 1.1))
rr = pn.math("ADD", rr, pn.math("MULTIPLY", pn.math("SUBTRACT", pn.noise(pn.coords(), 0.9, 2), 0.5), 1.6))
shell_d = pn.math("ABSOLUTE", pn.math("SUBTRACT", rr, radius_v.outputs[0]))
dens = pn.mapr(shell_d, 0.0, 0.38, 1.0, 0.0, smooth=True)
dens = pn.math("MULTIPLY", dens, pn.mapr(sep.outputs["Z"], 0.02, 0.3, 1.0, 0.0, smooth=True))
dens = pn.math("MULTIPLY", dens, pn.mapr(pn.noise(pn.coords(), 9.0, 4, 0.7), 0.42, 0.68, 0.0, 1.0))
dens = pn.math("MULTIPLY", dens, amount_v.outputs[0])
vol = pn.node("ShaderNodeVolumePrincipled")
vol.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1)
pn.link(dens, vol.inputs["Density"])
pn.link(vol.outputs[0], pn.out.inputs["Volume"])
cloud = box("cloud", (8, 8, 0.4), (0, 0, 0.21), pn.m, bevel=0)


def fall_state(f):
    u = max(-0.2, min(1.0, f / HIT))
    fall = 1 - math.copysign(abs(u) ** 1.6, u)
    p = Vector((0.55 * fall, 0.35 * fall, T + 13.0 * fall))
    aim(fall_light, p + Vector((-3.0, 2.6, 2.2)), p)
    aim(glare_light, p + Vector((3.5, -1.5, -0.4)), p)
    on = smooth01(fall * 4)
    fall_light.data.energy = 480 * on
    glare_light.data.energy = 150 * on
    cam_ob = s.camera.data
    cam_ob.dof.aperture_fstop = 0.2 / (2 * (0.22 + 0.45 * smooth01(fall * 3)))
    t = f - HIT
    radius_v.outputs[0].default_value = 0.85 + 1.5 * (1 - math.exp(-max(0, t) / 9.0))
    amount_v.outputs[0].default_value = 0.0 if t <= 0 else 4.5 * math.exp(-t / 9.0) * min(1.0, t / 2.0)
    cloud.hide_render = t <= 0
    cloud.keyframe_insert("hide_render", frame=f)
    return [(fall_light, "location"), (fall_light, "rotation_euler"), (fall_light.data, "energy"),
            (glare_light, "location"), (glare_light, "rotation_euler"), (glare_light.data, "energy"),
            (cam_ob.dof, "aperture_fstop"), (radius_v.outputs[0], "default_value"), (amount_v.outputs[0], "default_value")]


area("key", polar(132, 34, 14), 850, 0.8, spread=44)
area("strip", polar(5, 30, 9), 220, 0.5, 9)
area("top", polar(95, 62, 16), 90, 4, 3)
area("rim", polar(-95, 16, 10), 260, 4, 0.25)

render(a, [cam, hero_state, shiver, puff_state, fall_state], edge_blur=10, edge_in=420, exposure=-0.85)
