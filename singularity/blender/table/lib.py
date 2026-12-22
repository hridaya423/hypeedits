import bpy, bmesh, math, random, sys, os, argparse
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(ROOT, "tex")
W, H, FPS, CIRCLE_PX = 1920, 1080, 60, 270.0
SENSOR = 36.0


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--frames", default="0")
    p.add_argument("--samples", type=int, default=160)
    p.add_argument("--scale", type=int, default=100)
    p.add_argument("--out", required=True)
    p.add_argument("--skip", action="store_true")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    fr = []
    for part in a.frames.split(","):
        if "-" in part:
            x, y = part.split("-")
            fr += list(range(int(x), int(y) + 1))
        else:
            fr.append(int(part))
    a.frames = fr
    a.out = os.path.abspath(a.out)
    return a


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    c = s.cycles
    c.device = "GPU"
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.008
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_use_gpu = True
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces = 8
    c.transparent_max_bounces = 32
    c.sample_clamp_indirect = 8
    c.blur_glossy = 0.3
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.fps = FPS
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "BW"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.002, 0.002, 0.002, 1)
    return s


def camera(radius, plane_z, focal=200.0, focus_z=None, aperture=0.4, push_from=0):
    """Top-down camera. A circle of `radius` at height plane_z spans CIRCLE_PX at frame push_from."""
    s = bpy.context.scene
    cam = bpy.data.cameras.new("cam")
    cam.lens, cam.sensor_width, cam.sensor_fit = focal, SENSOR, "HORIZONTAL"
    cam.clip_end = 2000
    ob = bpy.data.objects.new("cam", cam)
    s.collection.objects.link(ob)
    s.camera = ob
    d0 = radius * W * focal / (SENSOR * CIRCLE_PX)
    focus_z = plane_z if focus_z is None else focus_z
    cam.dof.use_dof = aperture > 0
    if aperture > 0:
        cam.dof.aperture_fstop = (focal / 1000.0) / (2 * aperture)
        cam.dof.aperture_blades = 0

    def state(f):
        d = d0 / (1 + 0.02 * (f - push_from) / FPS)
        ob.location = (0, 0, plane_z + d)
        cam.dof.focus_distance = plane_z + d - focus_z
        return [(ob, "location"), (cam.dof, "focus_distance")]

    return state


def animate(states, f):
    """Keyframe the neighbourhood of f so motion blur sees sub-frames. State is a pure function of frame."""
    for k in (f - 1, f, f + 1):
        for st in states:
            for owner, path in st(k):
                owner.keyframe_insert(path, frame=k)
    bpy.context.scene.frame_set(f)


def render(a, states, edge_blur=10, edge_in=420, exposure=0.0):
    s = bpy.context.scene
    s.render.resolution_percentage = a.scale
    s.cycles.samples = a.samples
    s.view_settings.exposure = exposure
    if edge_blur:
        field_blur(edge_blur * a.scale / 100.0, edge_in)
    os.makedirs(a.out, exist_ok=True)
    for f in a.frames:
        path = os.path.join(a.out, "%04d.png" % f)
        if a.skip and os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        animate(states, f)
        s.cycles.seed = f
        s.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("DONE", f, flush=True)


def field_blur(px, inner):
    """Macro-lens field curvature: sharp around the circle, soft toward the frame edges."""
    s = bpy.context.scene
    s.use_nodes = True
    t = s.node_tree
    t.nodes.clear()
    rl = t.nodes.new("CompositorNodeRLayers")
    out = t.nodes.new("CompositorNodeComposite")
    import numpy as np
    k = s.render.resolution_percentage / 100.0
    w, h = int(W * k), int(H * k)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((x - w / 2) / k, (y - h / 2) / k)
    u = np.clip((r - inner) / 420.0, 0, 1)
    keep = 1 - u * u * (3 - 2 * u)
    img = bpy.data.images.new("fieldmask", w, h, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.dstack([keep, keep, keep, np.ones_like(keep)]).astype(np.float32).ravel())
    soft = t.nodes.new("CompositorNodeImage")
    soft.image = img
    b = t.nodes.new("CompositorNodeBlur")
    b.filter_type = "GAUSS"
    b.size_x = b.size_y = max(1, int(px))
    t.links.new(rl.outputs["Image"], b.inputs[0])
    mix = t.nodes.new("CompositorNodeMixRGB")
    t.links.new(soft.outputs["Image"], mix.inputs[0])
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(rl.outputs["Image"], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs[0])


def area(name, loc, energy, size, size_y=None, target=(0, 0, 0), spread=None, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, "AREA")
    L.energy, L.size, L.color = energy, size, color
    if size_y:
        L.shape = "RECTANGLE"
        L.size_y = size_y
    if spread:
        L.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(ob)
    aim(ob, loc, target)
    return ob


def aim(ob, loc, target=(0, 0, 0)):
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def polar(az, el, dist):
    az, el = math.radians(az), math.radians(el)
    return (dist * math.cos(el) * math.cos(az), dist * math.cos(el) * math.sin(az), dist * math.sin(el))


def obj(name, mesh_or_bm, mat=None, smooth=True, loc=(0, 0, 0)):
    if isinstance(mesh_or_bm, bmesh.types.BMesh):
        me = bpy.data.meshes.new(name)
        mesh_or_bm.to_mesh(me)
        mesh_or_bm.free()
    else:
        me = mesh_or_bm
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(40))
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if mat:
        me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def lathe(name, profile, mat, segs=192, loc=(0, 0, 0)):
    """profile: [(r, z), ...] from bottom to top."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-5:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.normal_update()
    return obj(name, bm, mat, loc=loc)


def spline(pts, n=6):
    """Catmull-Rom through (r,z) points; a repeated point makes a crisp corner."""
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (Vector(P[i - 1]), Vector(P[i]), Vector(P[i + 1]), Vector(P[i + 2]))
        if (p2 - p1).length < 1e-6:
            continue
        for k in range(n):
            t = k / n
            v = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
            out.append((max(0.0, v.x), v.y))
    out.append(pts[-1])
    return out


def prism(name, pts, z0, z1, mat, bevel=0.02, segs=3, loc=(0, 0, 0)):
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in pts]
    hi = [bm.verts.new((x, y, z1)) for x, y in pts]
    n = len(pts)
    bm.faces.new(hi)
    bm.faces.new(lo[::-1])
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=segs, affect="EDGES", profile=0.5, clamp_overlap=True)
    return obj(name, bm, mat, loc=loc)


def box(name, size, loc, mat, bevel=0.02, segs=3, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=segs, affect="EDGES", profile=0.5)
    ob = obj(name, bm, mat, loc=loc)
    ob.rotation_euler = rot
    return ob


class N:
    """Small node-tree builder."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.out = self.t.nodes.new("ShaderNodeOutputMaterial")

    def node(self, kind, **kw):
        n = self.t.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.t.links.new(a, b)

    def val(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.link(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.val(n.inputs[i], v)
        return n.outputs[0]

    def vmath(self, op, a, b=None, out=0):
        n = self.node("ShaderNodeVectorMath", operation=op)
        self.val(n.inputs[0], a)
        if b is not None:
            self.val(n.inputs["Scale"] if op == "SCALE" else n.inputs[1], b)
        return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else n.outputs[0]

    def mapr(self, v, a, b, c, d, smooth=False):
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP" if smooth else "LINEAR")
        n.clamp = True
        for i, x in zip((0, 1, 2, 3, 4), (v, a, b, c, d)):
            self.val(n.inputs[i], x)
        return n.outputs[0]

    def coords(self, scale=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0), space="Object"):
        tc = self.node("ShaderNodeTexCoord")
        mp = self.node("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale
        mp.inputs["Location"].default_value = loc
        mp.inputs["Rotation"].default_value = rot
        self.link(tc.outputs[space], mp.inputs[0])
        return mp.outputs[0]

    def image(self, path, vec, color=False):
        n = self.node("ShaderNodeTexImage", projection="BOX" , projection_blend=0.25)
        n.image = bpy.data.images.load(os.path.join(TEX, path), check_existing=True)
        if not color:
            n.image.colorspace_settings.name = "Non-Color"
        self.link(vec, n.inputs[0])
        return n.outputs[0]

    def noise(self, vec, scale, detail=4.0, rough=0.55):
        n = self.node("ShaderNodeTexNoise")
        self.link(vec, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        return n.outputs["Fac"]

    def bump(self, height, strength, distance, normal=None):
        n = self.node("ShaderNodeBump")
        n.inputs["Strength"].default_value = strength
        n.inputs["Distance"].default_value = distance
        self.link(height, n.inputs["Height"])
        if normal is not None:
            self.link(normal, n.inputs["Normal"])
        return n.outputs[0]

    def bsdf(self, **kw):
        n = self.node("ShaderNodeBsdfPrincipled")
        for k, v in kw.items():
            self.val(n.inputs[k.replace("_", " ")], v)
        self.link(n.outputs[0], self.out.inputs[0])
        return n


def surface(name, color, rough, metal=0.0, coat=0.0, scratch=0.15, prints=0.1, grain=0.0, grain_scale=60,
            tex_scale=0.35, color_socket=None, seed=0, **extra):
    """Principled with scratches, fingerprints and material grain."""
    n = N(name)
    v = n.coords((tex_scale,) * 3, (seed * 0.37, seed * 0.61, seed * 0.13))
    v2 = n.coords((tex_scale * 0.9,) * 3, (seed * 0.21, 0.5, seed * 0.4), (0, 0, 1.1 + seed))
    sc = n.image("Scratches004/Scratches004_2K-JPG_Color.jpg", v)
    sm = n.mapr(n.vmath("LENGTH", sc), 0.1, 1.0, 0.0, 1.0)
    fp = n.vmath("LENGTH", n.image("Fingerprints001/Fingerprints001_2K-JPG_Color.jpg", v2))
    r = n.math("ADD", rough, n.math("MULTIPLY", sm, scratch))
    r = n.math("ADD", r, n.math("MULTIPLY", n.math("MULTIPLY", fp, n.mapr(mottle_in := n.noise(n.coords(loc=(seed, 3, 0)), 0.9, 3), 0.45, 0.65, 0, 1)), prints))
    mottle = n.noise(n.coords(), 2.3, 5)
    r = n.math("ADD", r, n.mapr(mottle, 0.3, 0.7, -0.03, 0.04))
    normal = n.bump(sm, 0.25, 0.006)
    if grain:
        normal = n.bump(n.noise(n.coords(), grain_scale, 3), grain, 0.01, normal)
    col = color_socket(n) if color_socket else (color, color, color, 1)
    kw = dict(Base_Color=col, Roughness=r, Metallic=metal, Normal=normal)
    b = n.bsdf(**kw)
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        n.val(b.inputs["Coat Roughness"], n.math("ADD", 0.05, n.math("MULTIPLY", n.math("ADD", sm, fp), 0.12)))
        n.link(n.bump(sm, 0.1, 0.004), b.inputs["Coat Normal"])
    for k, val in extra.items():
        b.inputs[k.replace("_", " ")].default_value = val
    return n.m


def dust_material(bright=0.5):
    n = N("dust")
    n.bsdf(Base_Color=(bright, bright, bright, 1), Roughness=0.6)
    return n.m


def dust(count, place, seed=1, size=(0.0025, 0.008), mat=None, fibres=0.08):
    """Instanced flecks and short fibres. place(rng) -> (x, y, z)."""
    rng = random.Random(seed)
    mat = mat or dust_material()
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    fleck = bpy.data.meshes.new("fleck")
    bm.to_mesh(fleck)
    bm.free()
    fleck.materials.append(mat)
    for i in range(count):
        o = bpy.data.objects.new("d%d" % i, fleck)
        o.location = place(rng)
        k = size[0] + (size[1] - size[0]) * rng.random() ** 3
        if rng.random() < fibres:
            o.scale = (k * rng.uniform(5, 14), k * 0.28, k * 0.28)
        else:
            o.scale = (k, k * rng.uniform(0.5, 1), k * 0.4)
        o.rotation_euler = (0, 0, rng.random() * 6.3)
        bpy.context.scene.collection.objects.link(o)


def smooth01(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)
