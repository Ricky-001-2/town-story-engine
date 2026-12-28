"""Style sample: one 4.6 s scene (kid between a gold door and an old door) drawn in several looks.
blender -b -P sample.py -- <style> <outdir>   style: cartoon3d | anime | flat2d | cinematic
"""
import bpy, sys, math, os
from mathutils import Vector

style, out = sys.argv[sys.argv.index("--") + 1:][:2]
FPS, SEC = 24, 4.6
N = int(FPS * SEC)
sc = bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 50
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, N
sc.render.image_settings.file_format = "PNG"
sc.render.use_overwrite = False
sc.render.filepath = os.path.join(out, "f_")
ee = sc.eevee
ee.taa_render_samples = 8 if style != "cinematic" else 12
for attr, val in (("use_shadows", True), ("use_raytracing", False), ("shadow_ray_count", 1),
                  ("shadow_step_count", 4), ("use_fast_gi", False), ("shadow_resolution_scale", 0.5),
                  ("volumetric_tile_size", "4"), ("volumetric_samples", 32), ("volumetric_shadow_samples", 8)):
    try:
        setattr(ee, attr, val)
    except Exception as ex:
        print("skip", attr, ex)
try:
    sc.view_settings.view_transform = "AgX" if style in ("cartoon3d", "cinematic") else "Standard"
    if style == "cinematic":
        sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass

TOON = style in ("anime", "flat2d")
FLAT = style == "flat2d"
REAL = style == "cinematic"


def hexc(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x ** 2.2 for x in c] + [a]


RAMP_DARK = 0.55 if style == "anime" else 1.0


def mat(name, color, rough=0.5, metal=0.0, emit=0.0, sss=0.0, emit_col=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    col = hexc(color)
    if FLAT:
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = col
        e.inputs["Strength"].default_value = 1.0
        nt.links.new(e.outputs[0], o.inputs[0])
        return m
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss and not TOON:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.08
    if emit:
        b.inputs["Emission Color"].default_value = hexc(emit_col or color)
        b.inputs["Emission Strength"].default_value = emit
    if REAL and rough > 0.4:
        # surface detail for a realistic look
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 40.0
        nz.inputs["Detail"].default_value = 12.0
        bm = nt.nodes.new("ShaderNodeBump")
        bm.inputs["Strength"].default_value = 0.25
        nt.links.new(nz.outputs[0], bm.inputs["Height"])
        nt.links.new(bm.outputs[0], b.inputs["Normal"])
    if not TOON:
        nt.links.new(b.outputs[0], o.inputs[0])
        return m
    # cel shading: light -> 2 hard bands, multiplied over the flat colour
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(b.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(s2r.outputs[0], bw.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (RAMP_DARK, RAMP_DARK * 0.92, RAMP_DARK * 1.08, 1)
    ramp.color_ramp.elements[1].position = 0.18
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(bw.outputs[0], ramp.inputs[0])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    mul.inputs[6].default_value = col
    nt.links.new(ramp.outputs[0], mul.inputs[7])
    e = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(mul.outputs[2], e.inputs["Color"])
    if emit:
        add = nt.nodes.new("ShaderNodeAddShader")
        e2 = nt.nodes.new("ShaderNodeEmission")
        e2.inputs["Color"].default_value = hexc(emit_col or color)
        e2.inputs["Strength"].default_value = emit * 0.6
        nt.links.new(e.outputs[0], add.inputs[0])
        nt.links.new(e2.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], o.inputs[0])
    else:
        nt.links.new(e.outputs[0], o.inputs[0])
    return m


INK = None


def setp(ob, parent):
    bpy.context.view_layer.update()
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()


def ink():
    global INK
    if INK is None:
        INK = bpy.data.materials.new("ink")
        INK.use_nodes = True
        nt = INK.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = hexc("#1d1430")
        nt.links.new(e.outputs[0], o.inputs[0])
        INK.use_backface_culling = True
    return INK


def outline(ob, w):
    if not TOON or w <= 0:
        return
    ob.data.materials.append(ink())
    sol = ob.modifiers.new("ol", "SOLIDIFY")
    sol.thickness = w * (1.8 if FLAT else 1.0)
    sol.offset = 1.0
    sol.use_flip_normals = True
    sol.material_offset = len(ob.data.materials) - 1


def finish(ob, m, sub=2, bevel=0.0, ol=0.03, smooth=True):
    ob.data.materials.append(m)
    if bevel:
        bv = ob.modifiers.new("bv", "BEVEL")
        bv.width = bevel
        bv.segments = 3
    if sub:
        sd = ob.modifiers.new("sd", "SUBSURF")
        sd.levels = sub
        sd.render_levels = sub
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    outline(ob, ol)
    return ob


def sphere(name, loc, scale, m, parent=None, ol=0.03, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    finish(ob, m, sub=1, ol=ol)
    if parent:
        setp(ob, parent)
    return ob


def box(name, loc, size, m, parent=None, bevel=0.05, ol=0.03, sub=0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = [s / 2 for s in size]
    bpy.ops.object.transform_apply(scale=True)
    finish(ob, m, sub=sub, bevel=bevel, ol=ol, smooth=bool(sub) or bevel > 0)
    if parent:
        setp(ob, parent)
    return ob


def capsule(name, a, b, r, m, parent=None, ol=0.03):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d.length, location=(a + b) / 2)
    ob = bpy.context.object
    ob.name = name
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    bpy.ops.object.transform_apply(rotation=True)
    finish(ob, m, sub=0, ol=ol)
    for cap in (a, b):
        sphere(name + "_cap", cap, (r, r, r), m, parent=ob, ol=ol, seg=24)
    if parent:
        setp(ob, parent)
    return ob


def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.location = loc
    if parent:
        setp(e, parent)
    return e


# ---------------- palette per style ----------------
P = dict(skin="#f2b48c", shirt="#e8503a", pants="#2f4a8a", shoe="#2b2330", hair="#3a2418",
         gold="#f2b630", wood="#5a4636", band="#6b4a3a", floor="#c7b9d9", sky="#ff9aa8", glow="#b46bff")
if style == "anime":
    P.update(skin="#ffd9c2", shirt="#3f7be0", hair="#2a2a4a", floor="#e9d8f2", sky="#ffb6c8")
if style == "flat2d":
    P.update(shirt="#ff6b4a", pants="#3657a8", floor="#a98fd6", sky="#ffc27a", wood="#6b5546")
if REAL:
    P.update(skin="#c99278", shirt="#6d2a22", pants="#20242c", shoe="#141414", hair="#1a1210",
             gold="#d4a032", wood="#3b2f26", band="#4a3a32", floor="#5a5560", sky="#24202e")

HEADS = {"cartoon3d": 1.0, "anime": 0.82, "flat2d": 1.05, "cinematic": 0.44}
head_r = HEADS[style]
OL = {"cartoon3d": 0, "anime": 0.025, "flat2d": 0.05, "cinematic": 0}[style]

# ---------------- world & light ----------------
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = hexc(P["sky"])
bg.inputs["Strength"].default_value = 0.35 if REAL else (1.0 if FLAT else 0.6)

floor_m = mat("floor", P["floor"], rough=0.35 if REAL else 0.8)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
fl = bpy.context.object
fl.data.materials.append(floor_m)
# back wall (gives the sky colour a horizon)
wall_m = mat("wall", P["sky"], rough=0.9, emit=(0.15 if REAL else 0.6))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, -14, 0), rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(wall_m)


def light(kind, loc, energy, color=(1, 1, 1), size=3.0, rot=None):
    ld = bpy.data.lights.new("l", kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    if kind == "SUN":
        ld.angle = math.radians(size)
    lo = bpy.data.objects.new("l", ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    if rot:
        lo.rotation_euler = rot
    else:
        d = Vector((0, 0, 1.5)) - Vector(loc)
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return lo


if not FLAT:
    if REAL:
        light("AREA", (4, 4, 5), 900, (1.0, 0.82, 0.6), 2.0)
        light("AREA", (-3, 5, 3), 250, (0.6, 0.7, 1.0), 3.0)
        light("AREA", (-3, -5, 4), 1500, (0.6, 0.4, 1.0), 2.0)  # rim
    else:
        light("SUN", (4, 6, 8), 3.5 if TOON else 2.6, (1.0, 0.93, 0.85), 3)
        light("AREA", (-6, 6, 5), 700, (0.8, 0.85, 1.0), 6)
        light("AREA", (0, -6, 6), 900, (1.0, 0.7, 0.9), 5)  # rim

# ---------------- doors ----------------
DX = 3.6 if not REAL else 2.6
DH = 5.4 if not REAL else 2.3
DW = 2.6 if not REAL else 1.0


def door(x, gold):
    root = empty("door", (x, -2.5, 0))
    fr = mat("frame", P["gold"] if gold else P["band"], rough=0.25 if gold else 0.8, metal=1.0 if gold else 0,
             emit=0.25 if (gold and not REAL) else 0)
    lf = mat("leaf", P["gold"] if gold else P["wood"], rough=0.2 if gold else 0.85, metal=1.0 if gold else 0,
             emit=0.15 if (gold and not REAL) else 0)
    t = 0.35 if not REAL else 0.14
    box("jl", (x - DW / 2 - t / 2, -2.5, DH / 2), (t, t * 1.4, DH + t), fr, root, ol=OL)
    box("jr", (x + DW / 2 + t / 2, -2.5, DH / 2), (t, t * 1.4, DH + t), fr, root, ol=OL)
    box("jt", (x, -2.5, DH + t / 2), (DW + 2 * t, t * 1.4, t), fr, root, ol=OL)
    box("leaf", (x, -2.5, DH / 2), (DW, t * 0.6, DH), lf, root, ol=OL)
    if gold:
        for zz in (0.25, 0.62):
            box("panel", (x, -2.5 + t * 0.35, DH * zz), (DW * 0.62, 0.06, DH * 0.26), fr, root, bevel=0.03, ol=OL * 0.6)
        sphere("knob", (x + DW * 0.36, -2.5 + t * 0.45, DH * 0.47), (DW * 0.06,) * 3, fr, root, ol=OL * 0.6)
        if not REAL:
            sphere("sun", (x, -2.5, DH + t + 0.55), (0.55, 0.15, 0.55), fr, root, ol=OL)
        light("POINT", (x, -1.0, DH * 0.6), 400 if not REAL else 250, (1.0, 0.8, 0.35))
    else:
        bandm = mat("band", "#3a3030", rough=0.6, metal=0.6)
        for zz in (0.2, 0.8):
            box("band", (x, -2.5 + t * 0.35, DH * zz), (DW, 0.07, DH * 0.06), bandm, root, ol=OL * 0.6)
        for i in range(-1, 2):
            box("plank", (x + i * DW / 3, -2.5 + t * 0.32, DH / 2), (0.04, 0.05, DH * 0.96), bandm, root, bevel=0, ol=0)
        crack = mat("crack", P["glow"], emit=6.0 if not REAL else 12.0)
        box("crack", (x + DW * 0.12, -2.5 + t * 0.36, DH * 0.5), (0.05, 0.05, DH * 0.45), crack, root, bevel=0, ol=0)
        box("crack2", (x - DW * 0.2, -2.5 + t * 0.36, DH * 0.32), (0.04, 0.05, DH * 0.2), crack, root, bevel=0, ol=0)
        sphere("knob", (x - DW * 0.36, -2.5 + t * 0.45, DH * 0.47), (DW * 0.06,) * 3, bandm, root, ol=OL * 0.6)
        lo = light("POINT", (x, -1.2, DH * 0.5), 350 if not REAL else 200, (0.7, 0.4, 1.0))
        # flicker
        for f in range(1, N + 1, 3):
            lo.data.energy = (350 if not REAL else 200) * (0.7 + 0.3 * math.sin(f * 1.7) ** 2)
            lo.data.keyframe_insert("energy", frame=f)
    return root


door(DX, True)   # gold: screen left (camera looks down -y from +y, so +x is left)
door(-DX, False)

# ---------------- the kid ----------------
skin = mat("skin", P["skin"], rough=0.45, sss=0.3)
shirt = mat("shirt", P["shirt"], rough=0.8)
pants = mat("pants", P["pants"], rough=0.8)
shoe = mat("shoe", P["shoe"], rough=0.5)
hair = mat("hair", P["hair"], rough=0.55)
white = mat("eyew", "#ffffff", rough=0.2)
dark = mat("pupil", "#1a1020", rough=0.15)
shine = mat("shine", "#ffffff", emit=4.0)
mouthm = mat("mouth", "#6a2030", rough=0.5)

kid = empty("kid", (0, 0.6, 0))
if REAL:
    LEG, BODY = 0.95, 0.75
else:
    LEG, BODY = 0.9, 1.25
hip = LEG + 0.05
chest_top = hip + BODY
body = empty("bodyroot", (0, 0, 0), kid)
capsule("legL", (0.2 if not REAL else 0.12, 0, 0.18), (0.2 if not REAL else 0.12, 0, hip), 0.2 if not REAL else 0.09, pants, body, OL)
capsule("legR", (-0.2 if not REAL else -0.12, 0, 0.18), (-0.2 if not REAL else -0.12, 0, hip), 0.2 if not REAL else 0.09, pants, body, OL)
for sx in (1, -1):
    sphere("shoe", (sx * (0.2 if not REAL else 0.12), 0.08, 0.1), (0.22, 0.3, 0.13) if not REAL else (0.09, 0.15, 0.06), shoe, body, OL)
tr = capsule("torso", (0, 0, hip + 0.25), (0, 0, chest_top - 0.2), 0.48 if not REAL else 0.2, shirt, body, OL)
tr.scale = (1.0, 0.75, 1.0)
sh = chest_top - 0.25
for sx in (1, -1):
    capsule("arm", (sx * (0.62 if not REAL else 0.27), 0, sh), (sx * (0.78 if not REAL else 0.32), 0.05, sh - (0.95 if not REAL else 0.65)),
            0.15 if not REAL else 0.06, shirt if not REAL else skin, body, OL)
    sphere("hand", (sx * (0.8 if not REAL else 0.33), 0.06, sh - (1.1 if not REAL else 0.72)), (0.17,) * 3 if not REAL else (0.055,) * 3, skin, body, OL)

neck = empty("neck", (0, 0, chest_top), body)
hz = head_r * 0.92
head = empty("head", (0, 0, chest_top), body)
sphere("skull", (0, 0, chest_top + hz), (head_r, head_r * 0.92, head_r * 0.95), skin, head, OL)
# hair cap
hcap = sphere("hair", (0, -0.08 * head_r, chest_top + hz + head_r * 0.22), (head_r * 1.05, head_r * 0.98, head_r * 0.85), hair, head, OL)
if not REAL:
    sphere("fringe", (0.25 * head_r, 0.55 * head_r, chest_top + hz + head_r * 0.62), (head_r * 0.55, head_r * 0.3, head_r * 0.22), hair, head, OL)
# eyes: big for cartoon/anime, small and realistic for cinematic
ER = {"cartoon3d": 0.2, "anime": 0.19, "flat2d": 0.17, "cinematic": 0.075}[style] * (head_r / max(head_r, 1e-6))
EX = head_r * 0.36
EY = head_r * 0.82
EZ = chest_top + hz + head_r * 0.05
eyes = []
for sx in (1, -1):
    eroot = empty("eye", (sx * EX, EY, EZ), head)
    ey_ = sphere("eyeW", (sx * EX, EY, EZ), (ER * head_r if REAL else ER * 1.0, ER * 0.6, ER * (1.35 if style == "anime" else 1.15)) if not REAL else (0.035, 0.02, 0.022), white, eroot, OL * 0.5)
    pr = (ER * 0.55, ER * 0.3, ER * (0.8 if style == "anime" else 0.62)) if not REAL else (0.017, 0.012, 0.017)
    pup = sphere("pupil", (sx * EX, EY + (ER * 0.42 if not REAL else 0.016), EZ), pr, dark, eroot, 0)
    if not REAL:
        sphere("shine", (sx * EX + ER * 0.2, EY + ER * 0.62, EZ + ER * 0.35), (ER * 0.17,) * 3, shine, eroot, 0)
    eyes.append(eroot)
    # brow
    br = box("brow", (sx * EX, EY + 0.02, EZ + (ER * 1.6 if not REAL else 0.05)), (ER * 1.5 if not REAL else 0.07, 0.05, ER * 0.28 if not REAL else 0.012), hair, head, bevel=0.02, ol=0)
if REAL:
    sphere("nose", (0, head_r * 0.92, EZ - 0.07), (0.035, 0.05, 0.05), skin, head, 0)
mouth = sphere("mouth", (0, head_r * 0.86, chest_top + hz - head_r * 0.42), (head_r * 0.16, head_r * 0.06, head_r * 0.07), mouthm, head, 0)

# ---------------- animation ----------------
def key(ob, path, frame, val):
    setattr(ob, path, val)
    ob.keyframe_insert(path, frame=frame)


T = lambda s: int(1 + s * FPS)
# head: look at gold door (screen left = +x), then at old door, then back to camera, worried
head.rotation_mode = "XYZ"
for s, zr in ((0.0, 0.0), (0.5, 0.0), (0.9, 0.75), (1.9, 0.75), (2.3, -0.75), (3.3, -0.75), (3.7, 0.0), (4.6, 0.0)):
    key(head, "rotation_euler", T(s), (0, 0, zr))
# body follows a bit
body.rotation_mode = "XYZ"
for s, zr in ((0.0, 0.0), (1.0, 0.25), (2.0, 0.25), (2.4, -0.25), (3.4, -0.25), (3.8, 0.0)):
    key(body, "rotation_euler", T(s), (0, 0, zr))
# idle bounce / breathing (squash and stretch for cartoon)
amp = 0.0 if REAL else 0.035
for f in range(1, N + 1, 6):
    ph = math.sin(f / FPS * math.pi * 2 * 1.2)
    key(kid, "scale", f, (1 - amp * ph, 1 - amp * ph, 1 + amp * ph * 1.4))
# entrance hop (hook motion in first second)
if not REAL:
    for s, z in ((0.0, 0.0), (0.18, 0.55), (0.36, 0.0), (0.44, -0.04), (0.5, 0.0)):
        key(kid, "location", T(s), (0, 0.6, z))
# blink
for e in eyes:
    for s, zs in ((0.0, 1), (1.45, 1), (1.52, 0.08), (1.6, 1), (3.9, 1), (3.97, 0.08), (4.05, 1)):
        key(e, "scale", T(s), (1, 1, zs))
# worried brows: raise at the end
# mouth: talk-ish open/close for cartoon, small for real
for f in range(1, N + 1, 3):
    o = 1.0 + (0.9 * abs(math.sin(f * 0.9)) if f < N - 20 else 0)
    mouth.scale = (head_r * 0.16, head_r * 0.06, head_r * 0.07 * o)
    mouth.keyframe_insert("scale", frame=f)
# hands up nervously at the end
for s, zr in ((0.0, 0.0), (3.6, 0.0), (4.1, -0.12)):
    key(body, "location", T(s), (0, 0, 0))

# ---------------- cameras: 3 shots, each moving ----------------
def make_cam(name, keys, lens=32, dof=None):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(cam)
    cd.lens = lens
    if FLAT:
        cd.type = "ORTHO"
    (t0, p0, g0, *o0), (t1, p1, g1, *o1) = keys
    for f in range(T(t0) - 1, T(t1) + 2):
        u = min(max((f - T(t0)) / max(T(t1) - T(t0), 1), 0), 1)
        u = u * u * (3 - 2 * u)
        p = Vector(p0).lerp(Vector(p1), u)
        g = Vector(g0).lerp(Vector(g1), u)
        if REAL:
            p += Vector((0.025 * math.sin(f * 0.21), 0, 0.02 * math.sin(f * 0.33 + 1)))
        cam.location = p
        cam.rotation_euler = (g - p).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        if FLAT:
            cd.ortho_scale = o0[0] + (o1[0] - o0[0]) * u
            cd.keyframe_insert("ortho_scale", frame=f)
    if dof and not TOON:
        cd.dof.use_dof = True
        cd.dof.focus_object = head
        cd.dof.aperture_fstop = dof
    return cam


hz_face = chest_top + head_r * 0.95  # face height
if FLAT:  # 2D: stay front-on, but cut between wide, door pan and face zoom
    shots = [
        ([(0.0, (0, 20, 3.6), (0, 0, 3.6), 14.0), (1.5, (0, 20, 3.4), (0, 0, 3.4), 12.5)], 50),
        ([(1.5, (3.0, 20, 3.0), (3.0, 0, 3.0), 7.5), (3.0, (-3.0, 20, 3.0), (-3.0, 0, 3.0), 7.5)], 50),
        ([(3.0, (0, 20, hz_face), (0, 0, hz_face), 4.6), (4.6, (0, 20, hz_face), (0, 0, hz_face), 3.8)], 50),
    ]
elif REAL:
    shots = [
        ([(0.0, (0.0, 8.0, 1.5), (0, -1, 1.2)), (1.5, (0.0, 6.2, 1.45), (0, -1, 1.2))], 35),
        ([(1.5, (DX - 1.1, 0.6, 0.7), (DX, -2.5, 1.4)), (3.0, (DX - 0.5, 0.1, 0.9), (DX, -2.5, 1.3))], 30),
        ([(3.0, (-DX + 1.2, 0.4, 1.4), (-DX, -2.5, 1.1)), (4.6, (-DX + 0.6, -0.5, 1.25), (-DX, -2.5, 1.15))], 30),
    ]
else:
    shots = [
        ([(0.0, (0, 14, 3.4), (0, -1, 3.0)), (1.5, (0, 11, 3.2), (0, -1, 3.0))], 32),
        ([(1.5, (-3.5, 4.5, 0.8), (3.6, -2.5, 3.2)), (3.0, (-1.5, 5.0, 1.0), (-3.6, -2.5, 3.0))], 24),
        ([(3.0, (1.8, 5.2, hz_face + 0.3), (0, 0.6, hz_face)), (4.6, (1.0, 4.0, hz_face + 0.2), (0, 0.6, hz_face))], 50),
    ]
cams = []
for i, (keys, lens) in enumerate(shots):
    cams.append(make_cam("cam%d" % i, keys, lens, dof=(2.8 if not REAL else 2.0) if i != 1 else None))
    mk = sc.timeline_markers.new("s%d" % i, frame=T(keys[0][0]))
    mk.camera = cams[-1]
sc.camera = cams[0]

# cinematic: volumetric haze
if REAL:
    vol = w.node_tree.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = 0.012
    w.node_tree.links.new(vol.outputs[0], w.node_tree.nodes["World Output"].inputs["Volume"])

_a = sys.argv[sys.argv.index("--") + 1:]
if len(_a) > 2:
    sc.frame_start = sc.frame_end = int(_a[2])
bpy.ops.render.render(animation=True)
print("RENDER DONE", style)
