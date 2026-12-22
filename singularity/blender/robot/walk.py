"""Unitree G1 'walk' scene for ONE LEFT.

blender -b -P walk.py -- --shot front|foot|army|pose [--step 26] [--frames a-b|a,b,c]
    [--engine cycles|eevee] [--spp 96] [--scale 100] [--out DIR] [--json-only]

Model: google-deepmind/mujoco_menagerie unitree_g1 (BSD-3-Clause, see menagerie/unitree_g1/LICENSE).
"""
import argparse
import json
import math
import os
import random
import sys
import time
import xml.etree.ElementTree as ET

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(ROOT, "menagerie", "unitree_g1")
W, H = 1920, 1080

ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True)
ap.add_argument("--step", type=int, default=28)
ap.add_argument("--frames", default=None)
ap.add_argument("--engine", default="cycles")
ap.add_argument("--spp", type=int, default=48)
ap.add_argument("--scale", type=int, default=100)
ap.add_argument("--out", default=None)
ap.add_argument("--json-only", action="store_true")
ap.add_argument("--save", default=None)
ap.add_argument("--matte", action="store_true", help="army only: alpha of the front row")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
STEP = A.step


def quat_m(q):
    w, x, y, z = np.array(q, float) / np.linalg.norm(q)
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def axis_m(a, t):
    x, y, z = a
    c, s = math.cos(t), math.sin(t)
    C = 1 - c
    return np.array([
        [c + x * x * C, x * y * C - z * s, x * z * C + y * s],
        [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
        [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def T(R=None, p=(0, 0, 0)):
    M = np.eye(4)
    if R is not None:
        M[:3, :3] = R
    M[:3, 3] = p
    return M


def vec(s, d):
    return [float(v) for v in s.split()] if s else d


BODIES = []
tree = ET.parse(os.path.join(MODEL, "g1.xml")).getroot()
MESHFILES = {}
for m in tree.find("asset").findall("mesh"):
    MESHFILES[m.get("name") or os.path.splitext(m.get("file"))[0]] = m.get("file")


def walk_tree(el, parent):
    name = el.get("name")
    j = el.find("joint")
    geoms = []
    for g in el.findall("geom"):
        if g.get("class") == "visual" and g.get("mesh") != "logo_link":
            geoms.append((g.get("mesh"), T(quat_m(vec(g.get("quat"), [1, 0, 0, 0])), vec(g.get("pos"), [0, 0, 0]))))
    BODIES.append(dict(
        name=name, parent=parent, geoms=geoms,
        rest=T(quat_m(vec(el.get("quat"), [1, 0, 0, 0])), vec(el.get("pos"), [0, 0, 0])),
        joint=None if j is None else j.get("name"),
        axis=None if j is None else vec(j.get("axis"), [0, 0, 1])))
    for c in el.findall("body"):
        walk_tree(c, name)


walk_tree(tree.find("worldbody").find("body"), None)
BY = {b["name"]: b for b in BODIES}


def fk(root_T, q):
    out = {"pelvis": root_T}
    for b in BODIES[1:]:
        M = out[b["parent"]] @ b["rest"]
        if b["joint"] in q:
            M = M @ T(axis_m(b["axis"], q[b["joint"]]))
        out[b["name"]] = M
    return out


LEG = ["hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll"]


def leg_ik(side, root_T, target_p, target_R):
    chain = [BY["%s_%s_link" % (side, n)] for n in LEG]

    def end(x):
        M = root_T
        for b, a in zip(chain, x):
            M = M @ b["rest"] @ T(axis_m(b["axis"], a))
        return M

    def err(x):
        M = end(x)
        Re = target_R @ M[:3, :3].T
        rv = 0.5 * np.array([Re[2, 1] - Re[1, 2], Re[0, 2] - Re[2, 0], Re[1, 0] - Re[0, 1]])
        return np.concatenate([target_p - M[:3, 3], rv * 0.25])

    x = np.array([-0.35, 0.0, 0.0, 0.7, -0.35, 0.0])
    for _ in range(40):
        e = err(x)
        if np.linalg.norm(e) < 1e-5:
            break
        J = np.zeros((6, 6))
        for i in range(6):
            d = x.copy()
            d[i] += 1e-5
            J[:, i] = (e - err(d)) / 1e-5
        x = x + J.T @ np.linalg.solve(J @ J.T + 1e-5 * np.eye(6), e)
        x[3] = min(max(x[3], 0.04), 2.6)
    return {"%s_%s_joint" % (side, n): float(v) for n, v in zip(LEG, x)}, end(x)

STRIDE = 0.36          # metres per step
HEEL = np.array([-0.052, 0.0, -0.035])
TOE = np.array([0.128, 0.0, -0.035])
SOLE = 0.035
FOOT_Y = 0.102
STANCE = 0.60


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def Ry(t):
    return axis_m((0, 1, 0), t)


def Rz(t):
    return axis_m((0, 0, 1), t)


def stance_pose(u, sx):
    """ankle position and foot pitch while planted; sx = flat-foot ankle x."""
    if u < 0.09:
        th = -0.30 * (1 - (u / 0.09) ** 1.6)
        piv = HEEL
    elif u < 0.40:
        th, piv = 0.0, HEEL
    else:
        th = 0.62 * ((u - 0.40) / (STANCE - 0.40)) ** 2
        piv = TOE
    world = np.array([sx + piv[0], 0.0, 0.0])
    p = world - Ry(th) @ piv
    return p, th


def foot(f, phase):
    C = 2.0 * STEP
    cyc = f / C + phase
    k = math.floor(cyc)
    u = cyc - k
    strike_f = (k - phase) * C
    sx = STRIDE * strike_f / STEP + 0.20
    if u < STANCE:
        p, th = stance_pose(u, sx)
    else:
        s = (u - STANCE) / (1 - STANCE)
        p0, th0 = stance_pose(STANCE - 1e-9, sx)
        p1, th1 = stance_pose(0.0, sx + 2 * STRIDE)
        a = smooth(s)
        p = p0 + (p1 - p0) * a
        p[2] = p0[2] + (p1[2] - p0[2]) * a + 0.085 * math.sin(math.pi * min(s, 1) ** 0.8) ** 1.3
        th = th0 + (th1 - th0) * smooth(s / 0.72)
        low = min((p + Ry(th) @ TOE)[2], (p + Ry(th) @ HEEL)[2])
        if low < 0:
            p[2] -= low
    return p, th, u


def settle(f):
    tau = f % STEP
    return (tau / 2.6) * math.exp(1 - tau / 2.6)


_cache = {}


def walk_x(f):
    """mean forward position of the pelvis at output frame f (footfalls on 1, 1+STEP, ...)."""
    return STRIDE * (f - 1) / STEP


def pose(f, in_place=False):
    """world matrices for every body at (float) frame f. Pure function of f and STEP."""
    key = (round(float(f), 4), in_place)
    if key in _cache:
        return _cache[key]
    C = 2.0 * STEP
    g = f - 1
    uR = (g / C + 0.5) % 1.0
    w = 2 * math.pi
    st = settle(g)
    px = STRIDE * g / STEP + 0.008 * math.sin(2 * w * uR)
    py = -0.028 * math.sin(w * (uR - 0.02))
    pz = 0.772 + 0.017 * math.cos(2 * w * (uR - 0.32)) - 0.016 * st
    yaw = 0.085 * math.cos(w * uR)
    roll = 0.030 * math.sin(w * (uR - 0.02))
    root = T(Rz(yaw) @ axis_m((1, 0, 0), roll) @ Ry(0.055 + 0.012 * st), (px, py, pz))
    q = {}
    feet = {}
    for side, ph, ys in (("right", 0.5, -1), ("left", 0.0, 1)):
        p, th, u = foot(g, ph)
        p = p + np.array([0, ys * FOOT_Y, 0])
        sol, M = leg_ik(side, root, p, Ry(th))
        q.update(sol)
        feet[side] = dict(p=M[:3, 3], th=th, u=u, err=float(np.linalg.norm(M[:3, 3] - p)))
    swing = math.cos(w * (uR - 0.03))
    q["waist_yaw_joint"] = -1.9 * yaw
    q["waist_roll_joint"] = -0.8 * roll
    q["waist_pitch_joint"] = 0.035 + 0.035 * st
    for side, sg, ys in (("right", 1, -1), ("left", -1, 1)):
        s = sg * swing
        q[side + "_shoulder_pitch_joint"] = 0.06 + 0.36 * s + 0.02 * st
        q[side + "_shoulder_roll_joint"] = ys * (0.17 + 0.025 * st)
        q[side + "_shoulder_yaw_joint"] = 0.0
        q[side + "_elbow_joint"] = 1.12 + 0.22 * s
        q[side + "_wrist_roll_joint"] = 0.0
    out = fk(root, q)
    if in_place:
        back = T(None, (-walk_x(f), 0, 0))
        out = {k: back @ v for k, v in out.items()}
    _cache[key] = (out, feet)
    return out, feet

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = 60


def sock(node, *names):
    for n in names:
        if n in node.inputs:
            return node.inputs[n]
    raise KeyError(names)


def mat(name, base, metal, rough, emit=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if coat:
        sock(b, "Coat Weight").default_value = coat
        sock(b, "Coat Roughness").default_value = 0.06
    if emit:
        sock(b, "Emission Color").default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def brushed(m, lo, hi, scale):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.35
    mr.inputs["From Max"].default_value = 0.65
    mr.inputs["To Min"].default_value = lo
    mr.inputs["To Max"].default_value = hi
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])


M_ANOD = mat("anodised", (0.07, 0.07, 0.07), 1.0, 0.32)
M_POLY = mat("polymer", (0.022, 0.022, 0.022), 0.0, 0.42)
M_ALU = mat("aluminium", (0.56, 0.56, 0.56), 1.0, 0.30)
M_VISOR = mat("visor", (0.004, 0.004, 0.004), 0.0, 0.06, coat=1.0)
M_DOT = mat("dot", (0, 0, 0), 0.0, 0.5, emit=(1, 1, 1), strength=6.0)
M_SEAM = mat("rubber", (0.01, 0.01, 0.01), 0.0, 0.6)
brushed(M_ANOD, 0.24, 0.34, 38)
brushed(M_ALU, 0.24, 0.34, 60)
brushed(M_POLY, 0.30, 0.38, 25)

ALU_BODIES = ("hip_roll", "ankle_pitch", "waist_roll", "wrist_roll", "shoulder_roll", "waist_yaw")
POLY_BODIES = ("pelvis", "torso", "hip_yaw", "shoulder_yaw", "rubber_hand", "wrist_yaw", "hip_pitch")


def import_mesh(name):
    bpy.ops.wm.stl_import(filepath=os.path.join(MODEL, "assets", MESHFILES[name]))
    ob = bpy.context.selected_objects[0]
    me = ob.data
    bpy.data.objects.remove(ob)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bm.to_mesh(me)
    bm.free()
    return me


def finish_mesh(me, coll, name):
    """bevel hard edges and keep creases sharp, baked once so instances share it."""
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(38))
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width = 0.0011
    bv.segments = 2
    bv.limit_method = "ANGLE"
    bv.angle_limit = math.radians(38)
    bv.harden_normals = True
    bv.use_clamp_overlap = True
    dg = bpy.context.evaluated_depsgraph_get()
    baked = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = baked
    return ob


def disc(coll, name, radius, material):
    me = bpy.data.meshes.new(name)
    n = 40
    vs = [(0, radius * math.cos(2 * math.pi * i / n), radius * math.sin(2 * math.pi * i / n)) for i in range(n)]
    me.from_pydata(vs, [], [list(range(n))])
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


ROBOT = bpy.data.collections.new("robot")
S.collection.children.link(ROBOT)
EMPTY = {}
HEAD_LOCAL = None
for b in BODIES:
    e = bpy.data.objects.new(b["name"], None)
    e.rotation_mode = "QUATERNION"
    e.empty_display_size = 0.02
    ROBOT.objects.link(e)
    EMPTY[b["name"]] = e
    for mesh_name, gT in b["geoms"]:
        me = import_mesh(mesh_name)
        base = M_ANOD
        if any(k in mesh_name for k in POLY_BODIES):
            base = M_POLY
        if any(k in mesh_name for k in ALU_BODIES):
            base = M_ALU
        me.materials.clear()
        me.materials.append(base)
        ob = finish_mesh(me, ROBOT, mesh_name)
        ob.parent = e
        ob.matrix_basis = Matrix(gT.tolist())
        if mesh_name == "head_link":
            vs = np.array([v.co for v in ob.data.vertices])
            lo, hi = vs.min(0), vs.max(0)
            # menagerie omits the G1 face glass: close the open face with a hull of the frame
            import bmesh
            bm = bmesh.new()
            for v in vs:
                if v[0] > 0.028 and 0.376 < v[2] < 0.472:
                    bm.verts.new(v)
            bmesh.ops.convex_hull(bm, input=bm.verts)
            vme = bpy.data.meshes.new("visor")
            bm.to_mesh(vme)
            bm.free()
            hv = np.array([v.co for v in vme.vertices])
            mid = (hv.min(0) + hv.max(0)) / 2
            vme.transform(Matrix.Translation(mid + np.array([-0.003, 0, 0])) @ Matrix.Diagonal((0.97, 0.965, 0.975, 1))
                          @ Matrix.Translation(-mid))
            vme.materials.append(M_VISOR)
            visor = finish_mesh(vme, ROBOT, "visor_shield")
            visor.parent = ob
            zc = mid[2] + 0.014
            hit, loc, nor, _ = visor.ray_cast(Vector((hi[0] + 0.1, 0.0, zc)), Vector((-1, 0, 0)))
            assert hit, "visor ray missed"
            dot = disc(ROBOT, "visor_dot", 0.0075, M_DOT)
            dot.parent = ob
            dot.location = loc + Vector((0.0022, 0, 0))
            dot.rotation_mode = "QUATERNION"
            dot.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(nor.normalized())
            g = np.array(gT)
            HEAD_LOCAL = g[:3, :3] @ np.array(dot.location) + g[:3, 3]
            print("HEAD bounds", lo, hi, "torso-local centre", HEAD_LOCAL)


def animate(f0, f1, in_place=False, pad=2):
    frames = range(f0 - pad, f1 + pad + 1)
    prev = {}
    worst = 0.0
    for f in frames:
        mats, feet = pose(f, in_place)
        worst = max(worst, feet["left"]["err"], feet["right"]["err"])
        for name, e in EMPTY.items():
            M = Matrix(mats[name].tolist())
            q = M.to_quaternion()
            if name in prev:
                q.make_compatible(prev[name])
            prev[name] = q
            e.location = M.translation
            e.rotation_quaternion = q
            e.keyframe_insert("location", frame=f)
            e.keyframe_insert("rotation_quaternion", frame=f)
    for e in EMPTY.values():
        for fc in e.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    print("IK worst foot error (mm): %.2f" % (worst * 1000))


def key_obj(ob, f, loc=None, rot=None):
    if loc is not None:
        ob.location = loc
        ob.keyframe_insert("location", frame=f)
    if rot is not None:
        ob.rotation_euler = rot
        ob.keyframe_insert("rotation_euler", frame=f)


def look(pos, target):
    return (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()


def camera(lens):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.sensor_width = 36
    cd.clip_start = 0.01
    cd.clip_end = 1000
    c = bpy.data.objects.new("cam", cd)
    S.collection.objects.link(c)
    S.camera = c
    return c


def obj(name, me):
    ob = bpy.data.objects.new(name, me)
    S.collection.objects.link(ob)
    return ob


RED = (1.0, 0.0, 0.0)  # pure red in; the compositor turns it into #FF1A12


def area(name, pos, target, energy, sx, sy=None, spread=180, cam_vis=False, vol=1.0, spec=1.0):
    ld = bpy.data.lights.new(name, "AREA")
    ld.color = RED
    ld.energy = energy
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy or sx
    ld.spread = math.radians(spread)
    ld.volume_factor = vol
    ld.specular_factor = spec
    o = bpy.data.objects.new(name, ld)
    o.location = pos
    o.rotation_euler = look(pos, target)
    o.visible_camera = cam_vis
    S.collection.objects.link(o)
    return o


def soft_source(x, y, z, rx, rz, strength, floor_glow=True):
    """a huge soft red disc: emission with radial falloff, no visible edge."""
    me = bpy.data.meshes.new("sun")
    me.from_pydata([(0, -rx, -rz), (0, rx, -rz), (0, rx, rz), (0, -rx, rz)], [], [(0, 1, 2, 3)])
    me.uv_layers.new()
    for i, uv in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
        me.uv_layers[0].data[i].uv = uv
    m = bpy.data.materials.new("sunmat")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    uv = nt.nodes.new("ShaderNodeUVMap")
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHERSTEP"
    mr.inputs["From Min"].default_value = 1.0
    mr.inputs["From Max"].default_value = 0.0
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.7
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = strength
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*RED, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    L = nt.links.new
    L(uv.outputs["UV"], ln.inputs[0])
    L(ln.outputs["Value"], mr.inputs["Value"])
    L(mr.outputs["Result"], pw.inputs[0])
    L(pw.outputs[0], mu.inputs[0])
    L(mu.outputs[0], em.inputs["Strength"])
    L(em.outputs[0], add.inputs[0])
    L(tr.outputs[0], add.inputs[1])
    L(add.outputs[0], out.inputs["Surface"])
    me.materials.append(m)
    o = obj("softsource", me)
    o.location = (x, y, z)
    o.visible_shadow = False
    return o


def box(name, lo, hi, material):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(material)
    return obj(name, me)


def haze(lo, hi, density, aniso=0.55, noise=0.0, nscale=0.9, ground=None):
    m = bpy.data.materials.new("haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    sc = nt.nodes.new("ShaderNodeVolumeScatter")
    sc.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
    sc.inputs["Anisotropy"].default_value = aniso
    sc.inputs["Density"].default_value = density
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(sc.outputs[0], out.inputs["Volume"])
    if noise:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (nscale, nscale, nscale * 2.2)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 3
        nz.inputs["Roughness"].default_value = 0.6
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.38
        mr.inputs["From Max"].default_value = 0.68
        mr.inputs["To Min"].default_value = density * (1 - noise)
        mr.inputs["To Max"].default_value = density * (1 + 2 * noise)
        L = nt.links.new
        L(geo.outputs["Position"], mp.inputs["Vector"])
        L(mp.outputs[0], nz.inputs["Vector"])
        L(nz.outputs["Fac"], mr.inputs["Value"])
        L(mr.outputs[0], sc.inputs["Density"])
        fps_drift = mp.inputs["Location"]
        for f in (-10, 400):
            fps_drift.default_value = (-f / 60 * 0.12, f / 60 * 0.05, -f / 60 * 0.02)
            fps_drift.keyframe_insert("default_value", frame=f)
    return box("haze", lo, hi, m)


def wet_floor(size, puddle_scale=0.9, bump=0.012, rough_dry=0.32):
    me = bpy.data.meshes.new("floor")
    me.from_pydata([(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("wet")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.006, 0.006, 0.006, 1)
    b.inputs["IOR"].default_value = 1.45
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = puddle_scale
    nz.inputs["Detail"].default_value = 5
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.40
    mr.inputs["From Max"].default_value = 0.66
    mr.inputs["To Min"].default_value = 0.04
    mr.inputs["To Max"].default_value = rough_dry
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 14.0
    fine.inputs["Detail"].default_value = 4
    hm = nt.nodes.new("ShaderNodeMath")
    hm.operation = "MULTIPLY"
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Distance"].default_value = bump
    bp.inputs["Strength"].default_value = 0.5
    L = nt.links.new
    L(geo.outputs["Position"], nz.inputs["Vector"])
    L(geo.outputs["Position"], fine.inputs["Vector"])
    L(nz.outputs["Fac"], mr.inputs["Value"])
    L(mr.outputs[0], b.inputs["Roughness"])
    L(mr.outputs[0], hm.inputs[0])
    L(fine.outputs["Fac"], hm.inputs[1])
    L(hm.outputs[0], bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    me.materials.append(m)
    return obj("floor", me)


def edge_image(floor, w=480, h=270):
    """multiplier that is 1 across the middle 80 % of the width and falls to `floor` at the left, right and top."""
    u = np.abs(np.linspace(-1, 1, w))[None, :]
    v = np.linspace(0, 1, h)[:, None]
    side = np.clip((u - 0.60) / 0.40, 0, 1)
    top = np.clip((v - 0.78) / 0.22, 0, 1)
    fall = 1 - (1 - side * side * (3 - 2 * side)) * (1 - 0.6 * top * top)
    val = (1 - (1 - floor) * fall).astype(np.float32)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = val[..., None]
    img = bpy.data.images.new("edge", w, h, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def grade(gain=1.0, glow=0.25, black=0.0025, threshold=0.6, edge=None):
    S.view_settings.view_transform = "Standard"
    S.view_settings.look = "None"
    S.render.dither_intensity = 1.0
    S.use_nodes = True
    nt = S.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.quality = "MEDIUM"
    gl.size = 8
    gl.threshold = threshold
    gl.mix = -1 + glow
    sep = nt.nodes.new("CompositorNodeSeparateColor")
    comb = nt.nodes.new("CompositorNodeCombineColor")
    comp = nt.nodes.new("CompositorNodeComposite")
    L = nt.links.new
    L(rl.outputs["Image"], gl.inputs["Image"])
    L(gl.outputs["Image"], sep.inputs["Image"])

    def m(op, a, b=None):
        n = nt.nodes.new("CompositorNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    r = m("MAXIMUM", m("SUBTRACT", m("MULTIPLY", sep.outputs["Red"], gain), black), 0.0)
    if edge is not None:
        mn = nt.nodes.new("CompositorNodeImage")
        mn.image = edge_image(edge)
        sc = nt.nodes.new("CompositorNodeScale")
        sc.space = "RENDER_SIZE"
        L(mn.outputs["Image"], sc.inputs["Image"])
        r = m("MULTIPLY", r, sc.outputs["Image"])
    over = m("MAXIMUM", m("SUBTRACT", r, 0.55), 0.0)
    roll = m("MULTIPLY", m("SUBTRACT", 1.0, m("POWER", math.e, m("MULTIPLY", over, -1 / 0.45))), 0.45)
    r = m("ADD", m("MINIMUM", r, 0.55), roll)
    g_raw = m("MAXIMUM", m("SUBTRACT", sep.outputs["Green"], black), 0.0)
    L(m("MAXIMUM", r, g_raw), comb.inputs["Red"])
    L(m("MAXIMUM", m("MULTIPLY", r, 0.01033), g_raw), comb.inputs["Green"])
    L(m("MAXIMUM", m("MULTIPLY", r, 0.00605), g_raw), comb.inputs["Blue"])
    L(comb.outputs["Image"], comp.inputs["Image"])


def setup_engine():
    S.render.resolution_x, S.render.resolution_y = W, H
    S.render.resolution_percentage = A.scale
    S.render.use_motion_blur = True
    S.render.motion_blur_shutter = 0.5
    S.render.image_settings.file_format = "PNG"
    S.render.image_settings.color_mode = "RGB"
    S.render.use_persistent_data = True
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    S.world = w
    if A.engine == "eevee":
        S.render.engine = "BLENDER_EEVEE_NEXT"
        e = S.eevee
        e.taa_render_samples = max(32, A.spp)
        e.use_raytracing = True
        e.use_volumetric_shadows = True
        e.volumetric_tile_size = "2"
        e.volumetric_samples = 128
        e.volumetric_start = 0.05
        e.volumetric_end = 80
        e.use_shadows = True
        S.render.motion_blur_position = "CENTER"
        e.motion_blur_steps = 4
        return
    S.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    c = S.cycles
    c.device = "GPU"
    c.samples = A.spp
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_use_gpu = True
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces = 6
    c.diffuse_bounces = 2
    c.glossy_bounces = 4
    c.volume_bounces = 1
    c.transparent_max_bounces = 16
    c.sample_clamp_indirect = 6.0
    c.volume_step_rate = 4.0
    c.volume_max_steps = 96
    S.render.motion_blur_position = "CENTER"


FRONT_N, FRONT_LEAD, FOOT_N, ARMY_N, POSE_N = 90, 90, 62, 118, 112


def shot_front():
    n = FRONT_N
    first = 1 - FRONT_LEAD
    animate(first, n)
    cam = camera(45)
    for f in range(first - 2, n + 3):
        # during the lead-in the camera holds its frame-1 position while the robot walks up to it
        t = max(f - 1, 0) / (n - 1)
        rx = walk_x(max(f, 1))
        d = 5.0 - 1.22 * t
        cx = rx + d
        frac = 0.55 + 0.39 * t
        lens = frac * d * (36 * H / W) / 1.32
        tau = (f - 1) % STEP
        shake = 0.006 * math.exp(-tau / 3.0) * math.sin(tau * 2.2) if f >= 1 else 0.0
        pos = (cx, 0.0, 0.46 + shake)
        key_obj(cam, f, pos, (math.radians(90), 0, math.radians(90)))
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        # keep the feet just above the bottom edge: horizon stays level (lens shift)
        frame_h = d * (36 * H / W) / lens
        foot_line = 0.20 - 0.152 * t
        cz = (0.5 - foot_line) * frame_h
        cam.data.shift_y = (cz - 0.46) / (d * 36 / lens)
        cam.data.keyframe_insert("shift_y", frame=f)
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 2.0
    foc = obj("focus", None)
    cam.data.dof.focus_object = foc
    for f in range(-1, n + 3):
        key_obj(foc, f, (walk_x(f) + 0.1, 0, 0.8))

    wet_floor(60)
    soft_source(-9.0, 0.0, 0.85, 3.4, 2.2, 1.25)
    soft_source(-8.9, 0.0, 0.95, 1.2, 1.1, 0.7)
    haze((-8.5, -5, 0.0), (-0.9, 5, 4.0), 0.034, aniso=0.6, noise=0.7, nscale=0.8)
    haze((-0.89, -5, 0.0), (9, 5, 4.0), 0.004, aniso=0.6)
    lights = [
        (area("rimL", (0, 0, 0), (1, 0, 0), 330, 0.06, 2.0, vol=0.0), (-0.55, 0.95, 1.25), (0.0, 0.0, 0.75)),
        (area("rimR", (0, 0, 0), (1, 0, 0), 330, 0.06, 2.0, vol=0.0), (-0.55, -0.95, 1.25), (0.0, 0.0, 0.75)),
        (area("top", (0, 0, 0), (1, 0, 0), 220, 1.1, 0.06, spread=100, vol=0.0), (-0.65, 0.0, 1.9), (0.0, 0.0, 1.0)),
        (area("shaft", (0, 0, 0), (1, 0, 0), 60, 0.3, spread=50, vol=1.0), (-4.0, 0.0, 2.3), (0.0, 0.0, 0.5)),
        (area("kick", (0, 0, 0), (1, 0, 0), 1.2, 0.15, 1.2, vol=0.0), (0.6, 2.2, 0.35), (0.0, 0.0, 0.6)),
        (area("face", (0, 0, 0), (1, 0, 0), 1.4, 0.5, spread=120, vol=0.0), (1.3, -0.5, 2.1), (0.0, 0.0, 0.8)),
    ]
    for o, _, _ in lights:
        if o.name != "shaft":
            o.light_linking.receiver_collection = ROBOT
    for f in range(-1, n + 3):
        rx = walk_x(f)
        for o, p, t in lights:
            pos = (rx + p[0], p[1], p[2])
            key_obj(o, f, pos, look(pos, (rx + t[0], t[1], t[2])))
    grade()
    return 1, n


def droplets(strike_f, at, seed, count, speed, life=70, size=(0.0012, 0.0045), up=(0.5, 2.4)):
    """ballistic water and grit thrown from a footfall; a pure function of frame."""
    rng = random.Random(seed)
    import bmesh
    me = bpy.data.meshes.new("drop")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    m = mat("water", (0.8, 0.8, 0.8), 1.0, 0.08, emit=RED, strength=0.7)
    me.materials.append(m)
    parts = []
    for i in range(count):
        a = rng.uniform(0, 2 * math.pi)
        ex = math.cos(a) * 0.09 + 0.035
        ey = math.sin(a) * 0.055
        v = speed * rng.uniform(0.25, 1.0) ** 1.4
        vz = rng.uniform(*up) * rng.random() ** 0.8
        o = obj("p%d" % i, me)
        r = size[0] + (size[1] - size[0]) * rng.random() ** 3
        o.scale = (r, r, r)
        parts.append((o, (at[0] + ex, at[1] + ey, 0.004), (math.cos(a) * v, math.sin(a) * v, vz), rng.uniform(0, 1.6)))
    def place(f):
        for o, p0, v, delay in parts:
            t = (f - strike_f - delay) / 60.0
            if t < 0:
                key_obj(o, f, (p0[0], p0[1], -0.02))
                continue
            drag = (1 - math.exp(-2.2 * t)) / 2.2
            z = p0[2] + v[2] * drag - 0.5 * 9.81 * t * t * 0.75
            key_obj(o, f, (p0[0] + v[0] * drag, p0[1] + v[1] * drag, max(z, 0.002)))
    return place


def puff(strike_f, at, name):
    """low expanding dust/mist at the footfall."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    fall = nt.nodes.new("ShaderNodeMapRange")
    fall.inputs["From Min"].default_value = 1.0
    fall.inputs["From Max"].default_value = 0.35
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.2
    nz.inputs["Detail"].default_value = 5
    nzr = nt.nodes.new("ShaderNodeMapRange")
    nzr.inputs["From Min"].default_value = 0.46
    nzr.inputs["From Max"].default_value = 0.68
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu2 = nt.nodes.new("ShaderNodeMath")
    mu2.operation = "MULTIPLY"
    mu2.inputs[1].default_value = 0.0
    sc = nt.nodes.new("ShaderNodeVolumeScatter")
    sc.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
    sc.inputs["Anisotropy"].default_value = 0.45
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    L = nt.links.new
    L(tc.outputs["Object"], ln.inputs[0])
    L(ln.outputs["Value"], fall.inputs["Value"])
    L(tc.outputs["Object"], nz.inputs["Vector"])
    L(nz.outputs["Fac"], nzr.inputs["Value"])
    L(fall.outputs[0], mu.inputs[0])
    L(nzr.outputs[0], mu.inputs[1])
    L(mu.outputs[0], mu2.inputs[0])
    L(mu2.outputs[0], sc.inputs["Density"])
    L(sc.outputs[0], out.inputs["Volume"])
    o = box(name, (-1, -1, -1), (1, 1, 1), m)

    def place(f):
        t = max(f - strike_f, 0) / 60.0
        grow = 1 - math.exp(-t * 7)
        rad = 0.07 + 0.34 * grow
        o.scale = (rad, rad * 0.85, 0.025 + 0.085 * grow)
        o.location = (at[0] + 0.03, at[1], 0.0)
        o.keyframe_insert("scale", frame=f)
        o.keyframe_insert("location", frame=f)
        mu2.inputs[1].default_value = 0.0 if f <= strike_f else 11.0 * math.exp(-t * 3.2)
        mu2.inputs[1].keyframe_insert("default_value", frame=f)
    return place


def shot_foot():
    n = FOOT_N
    animate(1, n)
    strikes = []
    for k in range((n - 1) // STEP + 1):
        f = 1 + k * STEP
        _, feet = pose(f)
        p = feet["left" if k % 2 == 0 else "right"]["p"]
        strikes.append((f, (float(p[0]), float(p[1]), 0.0)))
    x0 = strikes[0][1][0] - walk_x(1)
    cam = camera(92)
    emit = []
    for k, (f, at) in enumerate(strikes):
        emit += [droplets(f, at, 7 + 3 * k, 420, 1.35), droplets(f, at, 8 + 3 * k, 160, 0.6, size=(0.0006, 0.0022), up=(0.3, 1.2)),
                 puff(f, at, "puff%d" % k)]
    foc = obj("focus", None)
    for f in range(-1, n + 3):
        tau = (f - 1) % STEP
        shake = math.exp(-tau / 4.0)
        jitter = Vector((0, 0.004 * shake * math.sin(tau * 2.3), 0.006 * shake * math.sin(tau * 3.1 + 1.4)))
        a = (f - 1) / STEP
        k = math.floor(a)
        w = smooth((a - k - 0.45) / 0.45)
        far = w if k % 2 == 0 else 1 - w
        x = x0 + walk_x(f) + 0.10 * far
        look_at = Vector((x + 0.01, 0.03, 0.086))
        pos = Vector((x + 0.54, 0.84, 0.040))
        key_obj(cam, f, pos + jitter, look(pos, look_at + jitter * 0.4))
        w = smooth((a - k - 0.6) / 0.35)
        fy = (0.102 if k % 2 == 0 else -0.102) * (1 - 2 * w)
        key_obj(foc, f, (x0 + walk_x(f) + 0.03, fy, 0.04))
        for e in emit:
            e(f)
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 2.4
    cam.data.dof.focus_object = foc

    wet_floor(30, puddle_scale=3.5, bump=0.004, rough_dry=0.24)
    mid = x0 + walk_x((1 + n) / 2)
    at = (mid, 0.05, 0.0)
    look_at = Vector((mid, 0.05, 0.08))
    d = Vector((-0.50, -0.75, 0.0)).normalized()
    src = soft_source(at[0] + d.x * 10, at[1] + d.y * 10, 0.25, 2.6, 0.95, 1.1)
    src.rotation_euler = (0, 0, math.atan2(-d.y, -d.x))
    haze((at[0] - 4.5, at[1] - 5, 0.0), (at[0] + 2.0, at[1] + 1.8, 1.6), 0.028, aniso=0.6, noise=0.7, nscale=2.0)
    lights = [
        (area("back", (0, 0, 0), (1, 0, 0), 16, 0.9, 0.05, vol=0.3), (-0.7, -0.95, 0.34)),
        (area("rimA", (0, 0, 0), (1, 0, 0), 30, 0.04, 0.7, vol=0.05), (-0.85, 0.05, 0.45)),
        (area("rimB", (0, 0, 0), (1, 0, 0), 24, 0.04, 0.7, vol=0.05), (0.55, -0.75, 0.40)),
        (area("top", (0, 0, 0), (1, 0, 0), 4.0, 0.5, 0.12, spread=80, vol=0.4), (-0.15, -0.2, 0.85)),
    ]
    for f in range(-1, n + 3):
        x = x0 + walk_x(f)
        for o, p in lights:
            pos = (x + p[0], p[1], p[2])
            key_obj(o, f, pos, look(pos, (x, 0.05, 0.08)))
    grade(gain=0.30, glow=0.35, black=0.001, threshold=0.25, edge=0.3)
    return 1, n


def instance_grid(nx_back, nx_front, ny, dx, dy):
    for i in range(-nx_back, nx_front + 1):
        for j in range(-ny, ny + 1):
            if i == 0 and j == 0:
                continue
            e = bpy.data.objects.new("i%d_%d" % (i, j), None)
            e.instance_type = "COLLECTION"
            e.instance_collection = ROBOT
            e.location = (i * dx, j * dy, 0)
            S.collection.objects.link(e)


def shot_army():
    n = ARMY_N
    animate(1, n)
    instance_grid(75, 0, 24, 1.15, 0.92)
    cam = camera(38)
    for f in range(-1, n + 3):
        a = min(max((f - 1) / (n - 1), 0.0), 1.0)
        t = smooth(a) * 0.85 + 0.15 * a
        rx = walk_x(f)
        pos = Vector((rx + 2.6 + 4.6 * t, 0.0, 0.55 + 2.5 * t ** 1.2))
        tgt = Vector((rx - 2.0 - 9.0 * t, 0.0, 0.95 - 0.45 * t))
        key_obj(cam, f, pos, look(pos, tgt))
    cam.data.dof.use_dof = False
    wet_floor(400, puddle_scale=0.55)
    soft_source(-96, 0, 2.0, 75, 24, 1.1)
    soft_source(-95.5, 0, 2.0, 28, 8, 0.9)
    haze((-95, -50, 0.0), (14, 50, 7.0), 0.028, aniso=0.65, noise=0.5, nscale=0.22)
    sd = bpy.data.lights.new("sun", "SUN")
    sd.color = RED
    sd.energy = 1.6
    sd.angle = math.radians(2)
    so = obj("sunl", sd)
    so.rotation_euler = look((0, 0, 0), (math.cos(math.radians(24)), 0.18, -math.sin(math.radians(24))))
    for k in range(5):
        x = -5.0 - 14.0 * k
        for yy in (-9.0, 0.0, 9.0):
            area("bank%d" % k, (x, yy, 3.6), (x + 3.0, yy, 0.6), 120, 3.0, 0.25, spread=110, vol=0.7)
    rim = area("front_rim", (-0.7, 0.0, 2.1), (0, 0, 0.9), 260, 9.0, 0.04, spread=120, vol=0.0)
    for f in range(-1, n + 3):
        key_obj(rim, f, (walk_x(f) - 0.62, 0.0, 2.0))
    grade(gain=0.74, black=0.005, edge=0.12)
    return 1, n


JOINTS13 = [
    ("head", "torso_link"),
    ("shoulder_l", "left_shoulder_roll_link"), ("shoulder_r", "right_shoulder_roll_link"),
    ("elbow_l", "left_elbow_link"), ("elbow_r", "right_elbow_link"),
    ("wrist_l", "left_wrist_pitch_link"), ("wrist_r", "right_wrist_pitch_link"),
    ("hip_l", "left_hip_roll_link"), ("hip_r", "right_hip_roll_link"),
    ("knee_l", "left_knee_link"), ("knee_r", "right_knee_link"),
    ("ankle_l", "left_ankle_pitch_link"), ("ankle_r", "right_ankle_pitch_link"),
]


def shot_pose():
    n = POSE_N
    animate(1, n, in_place=True)
    cam = camera(135)
    frame_h = 1.32 / 0.60
    d = frame_h * 135 / (36 * H / W)
    cz = 0.655
    key_obj(cam, 0, (0.0, -d, cz), (math.radians(90), 0, 0))
    z = 0.72
    area("back_l", (-1.3, 0.75, 1.25), (0, 0, z), 130, 0.08, 1.9)
    area("back_r", (1.3, 0.75, 1.25), (0, 0, z), 130, 0.08, 1.9)
    area("back_top", (0.0, 0.8, 2.2), (0, 0, 0.9), 60, 1.6, 0.08)
    area("under", (0.0, 0.9, -0.15), (0, 0, 0.5), 22, 1.4, 0.06)
    area("fill", (0.5, -3.0, 1.4), (0, 0, 0.8), 5.0, 1.5, 1.5, vol=0.0)
    grade(glow=0.2, black=0.002)
    return 1, n


def joints_json(frames, out, in_place):
    cam = S.camera
    data = {"width": W, "height": H, "fps": 60, "step": STEP, "origin": "top-left, pixels",
            "joints": [j for j, _ in JOINTS13], "frames": []}
    for f in frames:
        S.frame_set(f)
        mats, _ = pose(f, in_place=in_place)
        pts = {}
        for jn, body in JOINTS13:
            M = mats[body]
            p = M[:3, :3] @ HEAD_LOCAL + M[:3, 3] if jn == "head" else M[:3, 3]
            co = world_to_camera_view(S, cam, Vector(p))
            pts[jn] = [round(co.x * W, 2), round((1 - co.y) * H, 2)]
        data["frames"].append({"frame": f, "joints": pts})
    with open(out, "w") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print("wrote", out)


def front_row_matte():
    """alpha-only pass of the front row, for compositing a word behind it."""
    for o in list(S.collection.objects):
        front = o.instance_type == "COLLECTION" and abs(o.location.x) < 0.01
        if o.type != "CAMERA" and not front:
            bpy.data.objects.remove(o)
    S.render.film_transparent = True
    S.render.image_settings.color_mode = "RGBA"
    S.use_nodes = False
    S.cycles.samples = 8
    S.cycles.use_denoising = False


SHOTS = {"front": shot_front, "foot": shot_foot, "army": shot_army, "pose": shot_pose}
setup_engine()
f0, f1 = SHOTS[A.shot]()
S.frame_start, S.frame_end = f0, f1
if A.frames is None:
    FR = list(range(f0, f1 + 1))
elif "-" in A.frames:
    a, b = A.frames.split("-")
    FR = list(range(int(a), int(b) + 1))
else:
    FR = [int(v) for v in A.frames.split(",")]
if A.matte:
    assert A.shot == "army"
    front_row_matte()
OUT = os.path.join(ROOT, A.out or os.path.join("frames", A.shot + ("_matte" if A.matte else "")))
os.makedirs(OUT, exist_ok=True)
if A.shot == "pose":
    joints_json(list(range(f0, f1 + 1)), os.path.join(OUT, "joints.json"), True)
elif A.shot == "front":
    joints_json(list(range(f0 - FRONT_LEAD, f1 + 1)), os.path.join(OUT, "joints.json"), False)
if A.save:
    bpy.ops.wm.save_as_mainfile(filepath=A.save)
if not A.json_only:
    for f in FR:
        t = time.time()
        S.frame_set(f)
        S.render.filepath = os.path.join(OUT, "%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("FRAME %d %.2fs" % (f, time.time() - t), flush=True)
