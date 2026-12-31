"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


def watch(k):
    """Wrist watch around the arm (1 x 1 stud cross-section), face toward +y. Worn: grip at the wrist, no rotation."""
    band = "#1f2937"
    for (sx, sy, x, y) in ((1.14, 0.07, 0, 0.535), (1.14, 0.07, 0, -0.535), (0.07, 1.14, 0.535, 0), (0.07, 1.14, -0.535, 0)):
        k.box((sx, sy, 0.3), (x, y, 0), band, bevel=0.01)
    k.box((0.62, 0.1, 0.56), (0, 0.6, 0), "#d1d5db", rough=0.25, bevel=0.03)          # case
    k.box((0.5, 0.04, 0.44), (0, 0.66, 0), "#22d3ee", emit=1.2, bevel=0.0)           # glowing screen
    k.box((0.3, 0.02, 0.12), (0, 0.69, 0), "#0f172a", bevel=0.0)                     # the number


def birthday_cake(k):
    k.cyl(1.0, 0.12, (0, 0, 0.06), "#e5e7eb", bevel=0.03)                            # plate
    k.cyl(0.85, 0.6, (0, 0, 0.42), "#fbcfe8", bevel=0.05)                            # cake
    k.cyl(0.88, 0.12, (0, 0, 0.74), "#f472b6", bevel=0.04)                           # icing
    k.cyl(0.6, 0.4, (0, 0, 0.98), "#fef3c7", bevel=0.05)                             # top tier
    k.cyl(0.62, 0.1, (0, 0, 1.2), "#60a5fa", bevel=0.03)
    for i, a in enumerate(range(0, 360, 60)):
        x, y = 0.38 * math.cos(math.radians(a)), 0.38 * math.sin(math.radians(a))
        k.cyl(0.04, 0.35, (x, y, 1.42), ("#facc15", "#34d399", "#f87171")[i % 3], bevel=0.0)
        k.sphere(0.06, (x, y, 1.65), "#fde047", scale=(1, 1, 1.6), emit=3.0)        # flames


def balloons(k):
    cols = ("#ef4444", "#3b82f6", "#facc15", "#22c55e", "#a855f7")
    for i, (x, y, z) in enumerate(((0, 0, 6.2), (-0.9, 0.2, 5.6), (0.9, -0.1, 5.8), (-0.4, -0.5, 6.9), (0.5, 0.4, 7.0))):
        k.sphere(0.75, (x, y, z), cols[i % 5], scale=(1, 1, 1.2), rough=0.25)
        k.box((0.03, 0.03, z - 0.9), (x * 0.5, y * 0.5, (z - 0.9) / 2), "#f8fafc", bevel=0.0)
    k.box((0.5, 0.5, 0.3), (0, 0, 0.15), "#9ca3af", bevel=0.05)                      # weight


def baby(k):
    """A baby wrapped in a blue blanket, lying ACROSS the arm (length along x, head at +x), face up toward +y."""
    k.box((1.7, 0.9, 0.85), (0, 0, 0.42), "#93c5fd", rough=0.9, bevel=0.3)              # blanket
    k.box((0.75, 0.8, 0.75), (0.95, 0.1, 0.55), "#bfdbfe", rough=0.9, bevel=0.25)       # hood
    k.box((0.6, 0.62, 0.6), (1.05, 0.3, 0.6), "#c68a5e", bevel=0.18)                    # head
    for dx in (-0.13, 0.13):
        k.box((0.09, 0.04, 0.09), (1.05 + dx, 0.62, 0.68), "#111827", bevel=0.0)          # eyes
    k.box((0.16, 0.04, 0.05), (1.05, 0.62, 0.48), "#9f1239", bevel=0.0)                  # smile


def photo(k):
    """An old photo in a wooden frame, picture toward +y."""
    k.box((1.3, 0.12, 1.6), (0, 0, 0.8), "#78350f", bevel=0.04)
    k.box((1.05, 0.04, 1.35), (0, 0.07, 0.8), "#e7d3b0", bevel=0.0)                   # sepia paper
    k.box((0.5, 0.03, 0.55), (0, 0.1, 0.95), "#c68a5e", bevel=0.0)                    # a face
    k.box((0.6, 0.03, 0.4), (0, 0.1, 0.5), "#2563eb", bevel=0.0)                      # blue jacket


def giant_watch(k):
    """A wrist watch standing upright on its strap (the town's rule, giant): face toward +y, 2.4 x 0.7 x 8."""
    k.box((1.3, 0.35, 2.6), (0, 0, 1.3), "#1f2937", bevel=0.08)                       # lower strap
    k.box((1.3, 0.35, 2.6), (0, 0, 6.7), "#1f2937", bevel=0.08)                       # upper strap
    for z in (0.7, 1.6):
        k.box((1.0, 0.05, 0.12), (0, 0.19, z), "#9ca3af", bevel=0.0)                  # strap holes
    k.box((2.4, 0.7, 2.8), (0, 0, 4.0), "#d1d5db", rough=0.25, bevel=0.2)             # case
    k.box((2.0, 0.1, 2.3), (0, 0.33, 4.0), "#22d3ee", emit=1.6, bevel=0.0)            # glowing screen
    k.box((0.25, 0.3, 0.45), (1.3, 0, 4.4), "#9ca3af", rough=0.3, bevel=0.05)          # crown
    for (x, z, w, h) in ((-0.45, 4.0, 0.14, 1.2), (0.45, 4.0, 0.14, 1.2), (0, 4.55, 0.8, 0.14), (0, 3.45, 0.8, 0.14)):
        k.box((w, 0.05, h), (x, 0.4, z), "#0f172a", bevel=0.0)                        # a big "0" on the screen


def _dino(k, on):
    """A little dinosaur night light (Pip's), standing on z = 0, facing +y. on: glows green and lights the ground
    around it (a point light), the 'tiny circle of light' the Lamp Man can't step into."""
    body = "#86efac" if on else "#6fbf8a"
    em = 6.0 if on else 0.0
    k.box((0.9, 0.5, 0.18), (0, 0, 0.09), "#f8fafc", bevel=0.05)                       # base
    k.sphere(0.36, (0, 0, 0.5), body, scale=(1.0, 0.8, 0.85), emit=em)                  # body
    k.sphere(0.22, (0.05, 0.28, 0.88), body, scale=(0.9, 1.1, 0.9), emit=em)            # head
    k.box((0.12, 0.42, 0.12), (0, -0.42, 0.38), body, rot=(-25, 0, 0), emit=em, bevel=0.03)   # tail
    for j, z in enumerate((0.78, 0.66, 0.52)):
        k.box((0.08, 0.14, 0.16), (0, -0.12 - 0.13 * j, z + 0.08), "#facc15" if on else "#d9b84a",
              emit=em * 0.8, bevel=0.02)                                                 # back spikes
    for sx in (-1, 1):
        k.box((0.06, 0.03, 0.06), (sx * 0.09, 0.5, 0.95), "#111827", bevel=0.0)          # eyes
    if on:
        L = bpy.data.lights.new("dino_glow", "POINT")
        L.energy = 2500.0
        L.color = (0.55, 1.0, 0.6)
        L.shadow_soft_size = 0.4
        ob = bpy.data.objects.new("dino_glow", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
        ob.location = (0, 0.3, 0.9)


def gold_remote(k):
    """Mr. Gold's remote: a fat gold remote with one big red button and, below it, a small green UP button."""
    k.box((0.5, 1.5, 0.22), (0, 0, 0.11), "#f2c230", bevel=0.08, rough=0.25)
    k.cyl(0.15, 0.08, (0, 0.38, 0.24), "#ef4444", bevel=0.02, emit=1.5)
    k.box((0.26, 0.2, 0.05), (0, -0.25, 0.24), "#22c55e", bevel=0.02, emit=1.0)
    k.box((0.04, 0.04, 0.12), (0, 0.78, 0.11), "#111827", bevel=0.0)


def coins(k):
    """A little stack of gold coins in the hand."""
    for i in range(5):
        k.cyl(0.24, 0.07, (0.02 * (i % 2), 0, 0.04 + i * 0.075), "#fbbf24", bevel=0.01, emit=0.4)


def dino_light(k):
    _dino(k, False)


def dino_light_on(k):
    _dino(k, True)


# ------------------------------------------------------------------ the naughty list (2026-12-22)

def _ptext(k, body, loc, size, color, emit=0.0):
    import sets_school as K
    ob = K.text(body, loc, size, color, emit=emit, extrude=0.01)
    ob.parent = k.root
    return ob


def present(k):
    """A wrapped Christmas present: red box, gold ribbon both ways, a bow on top."""
    k.box((1.2, 1.2, 1.0), (0, 0, 0.5), "#dc2626", bevel=0.05)
    k.box((1.24, 0.22, 1.04), (0, 0, 0.5), "#facc15", bevel=0.0)
    k.box((0.22, 1.24, 1.04), (0, 0, 0.5), "#facc15", bevel=0.0)
    for r in (35, -35):
        k.box((0.5, 0.18, 0.32), (0.18 if r > 0 else -0.18, 0, 1.12), "#facc15", rot=(0, r, 0), bevel=0.04)


def present_green(k):
    k.box((1.5, 1.3, 0.9), (0, 0, 0.45), "#16a34a", bevel=0.05)
    k.box((1.54, 0.22, 0.94), (0, 0, 0.45), "#f8fafc", bevel=0.0)
    k.box((0.22, 1.34, 0.94), (0, 0, 0.45), "#f8fafc", bevel=0.0)
    k.sphere(0.2, (0, 0, 0.98), "#f8fafc")


def cookie_plate(k):
    """A plate of cookies and a glass of milk left out for Santa."""
    k.cyl(0.9, 0.08, (0, 0, 0.04), "#f8fafc", rough=0.3)
    for (x, y, z) in ((-0.3, 0.1, 0.13), (0.3, 0.15, 0.13), (0.0, -0.25, 0.13), (0.05, 0.05, 0.24)):
        k.cyl(0.33, 0.09, (x, y, z), "#c08443", bevel=0.03)
        for dx, dy in ((-0.1, 0.05), (0.12, -0.04), (0.0, 0.14)):
            k.box((0.07, 0.07, 0.04), (x + dx, y + dy, z + 0.06), "#3f2a1a", bevel=0.0)
    k.cyl(0.25, 0.9, (1.15, -0.1, 0.45), "#e0f2fe", rough=0.1)
    k.cyl(0.22, 0.75, (1.15, -0.1, 0.4), "#fefefe", rough=0.4)


def cookie_note(k):
    """Santa's plate: ONE cookie and a folded note card standing behind it (text toward +y)."""
    k.cyl(0.9, 0.08, (0, 0, 0.04), "#f8fafc", rough=0.3)
    k.cyl(0.33, 0.09, (-0.3, 0.3, 0.13), "#c08443", bevel=0.03)
    for dx, dy in ((-0.1, 0.05), (0.12, -0.04), (0.0, 0.14)):
        k.box((0.07, 0.07, 0.04), (-0.3 + dx, 0.3 + dy, 0.19), "#3f2a1a", bevel=0.0)
    k.box((1.7, 0.05, 1.4), (0.25, -0.35, 0.78), "#fffdf5", bevel=0.0)
    _ptext(k, "DON'T EVEN\nTHINK\nABOUT IT", (0.25, -0.30, 0.86), 0.22, "#b91c1c")
    _ptext(k, "- S.", (0.7, -0.29, 0.25), 0.15, "#1f2937")


def quill(k):
    """A long feather pen (points along +y like the toothbrush)."""
    k.cyl(0.04, 1.6, (0, 0.2, 0), "#f5f5f4", rot=(90, 0, 0), sides=10, bevel=0.0)
    k.box((0.36, 1.0, 0.05), (0.1, 0.55, 0.0), "#ef4444", rot=(0, 0, -6), bevel=0.02)
    k.box((0.04, 0.25, 0.04), (0, -0.62, 0), "#111827", bevel=0.0)


def list_scroll(k):
    """The naughty list page: a tall scroll on a wooden stand, header + names (text toward +y). 3 x 1 x 6.5."""
    k.box((0.3, 0.3, 5.2), (-1.25, -0.2, 2.6), "#7a4a2c")
    k.box((0.3, 0.3, 5.2), (1.25, -0.2, 2.6), "#7a4a2c")
    k.cyl(0.22, 3.0, (0, 0, 5.8), "#e7d3b0", rot=(0, 90, 0), bevel=0.0)          # top roll
    k.box((2.6, 0.05, 5.3), (0, 0.05, 3.15), "#fbf3dc", rough=0.9, bevel=0.0)    # the paper
    k.cyl(0.22, 3.0, (0, 0.1, 0.5), "#e7d3b0", rot=(0, 90, 0), bevel=0.0)        # bottom roll
    k.box((2.4, 0.03, 0.6), (0, 0.09, 5.2), "#c81e1e", bevel=0.0)
    _ptext(k, "NAUGHTY", (0, 0.12, 5.2), 0.42, "#ffffff")
    _ptext(k, "1. MAX", (0, 0.1, 4.3), 0.5, "#c81e1e")
    _ptext(k, "stole Santa's\ncookies", (0, 0.1, 3.55), 0.26, "#1f2937")
    for i in range(5):
        k.box((1.9, 0.02, 0.06), (0, 0.09, 2.7 - i * 0.4), "#9ca3af", bevel=0.0)


def elf_desk(k):
    """A little wooden elf desk with an inkpot and a stack of pages (3.6 x 2 x 2.6)."""
    k.box((3.6, 2.0, 0.25), (0, 0, 2.4), "#8b5a2b", bevel=0.05)
    for x in (-1.6, 1.6):
        for y in (-0.8, 0.8):
            k.box((0.25, 0.25, 2.3), (x, y, 1.15), "#6b4423", bevel=0.03)
    k.cyl(0.22, 0.35, (1.2, -0.4, 2.7), "#1e3a8a")
    for i in range(4):
        k.box((1.3, 1.6, 0.04), (-0.5 + 0.05 * i, 0, 2.55 + i * 0.04), "#fbf3dc", rot=(0, 0, 4 * i - 6), bevel=0.0)


def _cookie_at(k, x, y, z, r=0.33):
    k.cyl(r, 0.09, (x, y, z), "#c08443", bevel=0.03)
    for dx, dy in ((-0.1, 0.05), (0.12, -0.04), (0.0, 0.14)):
        k.box((0.07, 0.07, 0.04), (x + dx * r / 0.33, y + dy * r / 0.33, z + 0.06), "#3f2a1a", bevel=0.0)


def cookie_stack(k):
    """A plate with a neat stack of five cookies."""
    k.cyl(0.9, 0.08, (0, 0, 0.04), "#f8fafc", rough=0.3)
    for i in range(5):
        _cookie_at(k, 0.03 * (i % 2), 0.02 * (i % 3), 0.13 + i * 0.1)


def cookie_tower(k):
    """A plate with a wobbly tower of ten cookies (taller than it is wide)."""
    k.cyl(0.9, 0.08, (0, 0, 0.04), "#f8fafc", rough=0.3)
    for i in range(10):
        _cookie_at(k, 0.06 * math.sin(i * 1.7), 0.05 * math.cos(i * 1.3), 0.13 + i * 0.1)


def contest_table(k):
    """The Great Cookie Contest table: 12 long, red cloth, a mountain of cookies on a plate at x -3 and x +3."""
    k.box((12.0, 2.6, 0.2), (0, 0, 2.9), "#8b5a2b", bevel=0.04)
    k.box((12.1, 2.7, 0.06), (0, 0, 3.02), "#b91c1c", bevel=0.0)
    k.box((12.1, 0.06, 2.6), (0, 1.35, 1.75), "#b91c1c", bevel=0.0)                  # cloth hanging at the front
    k.box((12.1, 0.07, 0.3), (0, 1.37, 2.85), "#f8fafc", bevel=0.0)
    for x in (-5.7, 5.7):
        for y in (-1.1, 1.1):
            k.box((0.3, 0.3, 2.8), (x, y, 1.4), "#6b4423", bevel=0.03)
    _ptext(k, "GREAT COOKIE CONTEST", (0, 1.42, 1.9), 0.6, "#ffffff")
    rng = random.Random(7)
    for px in (-3.0, 3.0):
        k.cyl(1.4, 0.08, (px, 0, 3.09), "#f8fafc", rough=0.3)
        for i in range(70):                                                           # a cookie mountain
            lay = int(i ** 0.5 * 1.15)
            a = rng.uniform(0, 2 * math.pi)
            r = max(0.0, 1.05 - lay * 0.11) * rng.uniform(0.2, 1.0)
            _cookie_at(k, px + math.cos(a) * r, math.sin(a) * r * 0.75, 3.18 + lay * 0.12, r=0.36)



def _battery(k, pct):
    """A floating phone-style battery icon (video 009): dark case with a white rim, a glowing fill bar coloured by
    level (green > 50, yellow > 15, red below) and the percentage written above it. Faces +y, centred on x 0,
    base at z 0 (hang it ~1 stud above a kid's head). 0 % shows an empty case and a red 0%."""
    col = "#22c55e" if pct > 50 else ("#facc15" if pct > 15 else "#ef4444")
    W, H = 2.0, 0.95
    k.box((W + 0.16, 0.18, H + 0.16), (0, 0, H / 2 + 0.08), "#f8fafc", emit=0.6, bevel=0.06)          # rim
    k.box((W, 0.24, H), (0, 0, H / 2 + 0.08), "#111827", bevel=0.04)                                   # case
    k.box((0.16, 0.16, 0.42), (W / 2 + 0.16, 0, H / 2 + 0.08), "#f8fafc", emit=0.6, bevel=0.03)       # tip
    f = max(0.0, min(1.0, pct / 100.0))
    if f > 0:
        fw = max(0.12, (W - 0.2) * f)
        k.box((fw, 0.28, H - 0.2), (-(W - 0.2) / 2 + fw / 2, 0, H / 2 + 0.08), col, emit=2.2, bevel=0.02)
    _ptext(k, "%d%%" % pct, (0, 0.05, H + 0.75), 0.8, col if pct <= 15 else "#ffffff", emit=1.5)


def battery_100(k): _battery(k, 100)
def battery_80(k): _battery(k, 80)
def battery_40(k): _battery(k, 40)
def battery_12(k): _battery(k, 12)
def battery_3(k): _battery(k, 3)
def battery_0(k): _battery(k, 0)


def power_cable(k):
    """A big orange extension cable (video 009): a coil on the shoulder side and a chunky plug in front (+y)."""
    k.torus(0.55, 0.12, (0, 0, 0), "#f97316", rot=(90, 0, 0))
    k.torus(0.48, 0.12, (0, 0.1, 0.05), "#f97316", rot=(90, 0, 0))
    k.box((0.14, 0.9, 0.14), (0.5, 0.5, -0.3), "#f97316", bevel=0.04)
    k.box((0.42, 0.42, 0.34), (0.5, 1.05, -0.3), "#1f2937", bevel=0.05)
    for dx in (-0.09, 0.09):
        k.box((0.05, 0.25, 0.12), (0.5 + dx, 1.34, -0.3), "#d4d4d8", rough=0.3, bevel=0.0)


def _friends(k, n):
    """A floating friend counter (video 010): white rounded badge, a pink heart on the left and the number on the
    right. Faces +y, centred on x 0, base at z 0 (hang it ~1 stud over a head). 0 is shown in grey."""
    txt = "%d" % n
    W = 1.9 + 0.42 * len(txt)
    col = "#9ca3af" if n == 0 else "#ec4899"
    k.box((W + 0.16, 0.18, 1.36), (0, 0, 0.72), "#fdf2f8" if n else "#e5e7eb", emit=0.5, bevel=0.3)
    k.box((W, 0.24, 1.2), (0, 0, 0.72), "#ffffff", bevel=0.28)
    hx = -W / 2 + 0.75
    for dx in (-0.2, 0.2):
        k.sphere(0.27, (hx + dx, 0.12, 0.86), col, emit=0.8)
    k.box((0.5, 0.2, 0.5), (hx, 0.12, 0.6), col, rot=(0, 45, 0), emit=0.8, bevel=0.04)
    _ptext(k, txt, (hx + 0.55 + 0.21 * len(txt), 0.2, 0.42), 0.9, col if n == 0 else "#111827", emit=0.3)


def friends_0(k): _friends(k, 0)
def friends_1(k): _friends(k, 1)
def friends_2(k): _friends(k, 2)
def friends_50(k): _friends(k, 50)
def friends_100(k): _friends(k, 100)
def friends_1000(k): _friends(k, 1000)


def moving_box(k):
    """A cardboard moving box carried in both hands (video 010), tape across the top."""
    k.box((1.6, 1.3, 1.2), (0, 0, 0), "#c8a06a", bevel=0.04)
    k.box((1.64, 0.3, 0.02), (0, 0, 0.61), "#e8d7b0", bevel=0.0)
    _ptext(k, "TOYS", (0, 0.66, -0.1), 0.35, "#7c4a1e")


LIES = (0, 2, 4, 5, 9, 11, 12, 47, 48)


def _lies(k, n):
    """A floating lie counter (video 011): red badge with "LIES" written small on top and the count big below.
    Faces +y, centred on x 0, base at z 0 (hang it ~1 stud over a head). 0 is shown in calm green."""
    txt = "%d" % n
    col = "#16a34a" if n == 0 else "#dc2626"
    W = 1.5 + 0.45 * len(txt)
    k.box((W + 0.16, 0.18, 1.86), (0, 0, 0.95), "#ffffff", emit=0.6, bevel=0.25)
    k.box((W, 0.24, 1.7), (0, 0, 0.95), col, emit=0.9, bevel=0.22)
    _ptext(k, "LIES", (0, 0.2, 1.42), 0.38, "#ffffff", emit=0.8)
    _ptext(k, txt, (0, 0.2, 0.42), 0.82, "#ffffff", emit=1.0)


for _n in LIES:
    globals()["lies_%d" % _n] = (lambda n: (lambda k: _lies(k, n)))(_n)


def thought_cloud(k):
    """A white thought cloud (video 012): puffy cluster centred at z 0 with two small bubbles trailing down-left.
    Put a small prop in front of it (+y 0.6) to show what someone is thinking about."""
    for (x, z, r) in ((0, 0, 1.1), (-1.0, -0.2, 0.85), (1.0, -0.2, 0.85), (-0.55, 0.6, 0.8), (0.55, 0.65, 0.8),
                      (0, -0.5, 0.9)):
        k.sphere(r, (x, 0, z), "#ffffff", emit=0.35)
    k.sphere(0.32, (-1.1, 0, -1.45), "#ffffff", emit=0.35)
    k.sphere(0.2, (-1.4, 0, -1.95), "#ffffff", emit=0.35)


def paper_mountain(k):
    """A tall messy stack of paperwork (video 012), about 4.5 studs high, sitting on z 0."""
    import random
    rr = random.Random(5)
    z = 0.0
    for i in range(22):
        h = rr.uniform(0.12, 0.25)
        k.box((2.0 - i * 0.03, 1.5 - i * 0.02, h), (rr.uniform(-0.12, 0.12), rr.uniform(-0.1, 0.1), z + h / 2),
              "#f8fafc" if i % 3 else "#e5e7eb", rot=(0, 0, rr.uniform(-12, 12)), bevel=0.0)
        z += h
    k.box((0.5, 0.05, 0.3), (0.3, 0.8, z * 0.6), "#fde047", bevel=0.0)

def purple_shake(k):
    """The purple shake (Gloop video, 2026-12-25): white cup, purple dome top, pink straw. ~1.4 studs tall."""
    k.cyl(0.32, 0.95, (0, 0, 0.47), "#f8fafc", r2=0.24, rough=0.4)
    k.cyl(0.33, 0.14, (0, 0, 0.78), "#a855f7", rough=0.3)
    k.sphere(0.33, (0, 0, 0.98), "#9333ea", scale=(1, 1, 0.55), rough=0.25)
    k.cyl(0.05, 0.9, (0.1, 0, 1.3), "#f43f5e", rot=(0, 12, 0), rough=0.4)


def _clock(k, broken, three=False):
    """The town clock on a post (face toward +y, centre at z 8.5, 4.6 wide). Hands at 11:59 (one minute to
    midnight); broken: tilted face, a crack, the hands hanging down, a spring popping out."""
    k.box((0.6, 0.6, 6.4), (0, -0.3, 3.2), "#374151", bevel=0.05)                      # post
    k.box((1.6, 1.6, 0.4), (0, -0.3, 0.2), "#1f2937", bevel=0.05)                      # foot
    tilt = (90, 0, 12) if broken else (90, 0, 0)
    k.cyl(2.3, 0.7, (0, 0, 8.5), "#b8860b", rot=tilt, sides=40, rough=0.3)              # gold case
    k.cyl(2.0, 0.1, (0, 0.38, 8.5), "#fff8e1", rot=tilt, sides=40, emit=0.8 if not broken else 0.2)   # face
    import math as _m
    for h in range(12):
        a = _m.radians(h * 30)
        big = h % 3 == 0
        k.box((0.16 if big else 0.1, 0.06, 0.45 if big else 0.28), (1.7 * _m.sin(a), 0.44, 8.5 + 1.7 * _m.cos(a)),
              "#111827", rot=(0, _m.degrees(a), 0), bevel=0.0)
    if three:                                                                            # frozen at 3:00
        k.box((0.16, 0.06, 1.1), (-0.55, 0.5, 8.5), "#111827", rot=(0, 90, 0), bevel=0.0)          # hour hand
        k.box((0.1, 0.06, 1.6), (0.0, 0.54, 8.5 + 0.8), "#111827", bevel=0.0)       # minute hand
    elif not broken:
        k.box((0.16, 0.06, 1.1), (0.08, 0.5, 8.5 + 0.55), "#111827", rot=(0, -8, 0), bevel=0.0)        # hour hand
        k.box((0.1, 0.06, 1.6), (0.0, 0.54, 8.5 + 0.8), "#111827", bevel=0.0)       # minute hand
    else:
        k.box((0.16, 0.06, 1.1), (0.2, 0.5, 8.5 - 0.55), "#111827", rot=(0, 20, 0), bevel=0.0)        # hands hang down
        k.box((0.1, 0.06, 1.6), (-0.25, 0.54, 8.5 - 0.8), "#111827", rot=(0, -15, 0), bevel=0.0)
        for (x, z, r) in ((-0.9, 9.6, 35), (-0.5, 9.0, -30), (-0.1, 8.5, 40), (0.4, 7.9, -25), (0.9, 7.3, 30)):
            k.box((0.09, 0.07, 0.75), (x, 0.47, z), "#1f2937", rot=(0, r, 0), bevel=0.0)              # crack
        for j in range(7):                                                                       # spring
            k.torus(0.28, 0.05, (1.9 + 0.12 * j, 0.6 + 0.1 * j, 10.1 + 0.18 * j), "#9ca3af", rot=(0, 70, 0))
    k.sphere(0.18, (0, 0.5, 8.5), "#b8860b")                                             # centre pin
    k.box((3.2, 0.3, 0.9), (0, 0.0, 11.3), "#b8860b", rot=(0, 12 if broken else 0, 0), bevel=0.08)   # top plate


def town_clock(k):
    _clock(k, False)


def town_clock_broken(k):
    _clock(k, True)


def town_clock_three(k):
    """The town clock stopped at three o'clock (video 023)."""
    _clock(k, False, three=True)


def backpack(k):
    """A school backpack held out in one hand: body, front pocket, flap, top handle."""
    k.box((1.1, 0.55, 1.35), (0, 0, 0), "#2563eb", bevel=0.18, rough=0.6)
    k.box((0.85, 0.2, 0.6), (0, 0.33, -0.28), "#1d4ed8", bevel=0.08, rough=0.6)
    k.box((1.12, 0.6, 0.35), (0, 0.02, 0.55), "#1e40af", bevel=0.1, rough=0.6)
    k.box((0.5, 0.08, 0.08), (0, 0, 0.78), "#111827", bevel=0.02)
    k.box((0.12, 0.05, 0.12), (0, 0.45, -0.05), "#facc15", bevel=0.01)

def tower_top(k):
    """The back wall of the town clock tower top (video 025): brick wall with a big clock face stopped at 3:00.
    Origin at the wall's foot; face toward +y (seen from the front, -x is screen right). Pair with tower_floor."""
    import math as _m
    k.box((16, 0.8, 10), (0, 0, 5), "#9a3b2e", bevel=0.05, rough=0.9)                          # back wall
    k.box((16.4, 1.0, 0.4), (0, 0, 10.2), "#d6d3d1", bevel=0.05)                                # wall cap
    k.cyl(3.6, 0.5, (0, 0.6, 6.2), "#b8860b", rot=(90, 0, 0), sides=48, rough=0.3)             # gold rim
    k.cyl(3.2, 0.1, (0, 0.9, 6.2), "#fff8e1", rot=(90, 0, 0), sides=48, emit=0.6)              # face
    for h in range(12):
        a = _m.radians(h * 30)
        big = h % 3 == 0
        k.box((0.26 if big else 0.16, 0.06, 0.7 if big else 0.42), (2.7 * _m.sin(a), 1.0, 6.2 + 2.7 * _m.cos(a)),
              "#111827", rot=(0, _m.degrees(a), 0), bevel=0.0)
    k.box((0.26, 0.06, 1.8), (-0.9, 1.05, 6.2), "#111827", rot=(0, 90, 0), bevel=0.0)           # hour hand -> 3
    k.box((0.16, 0.06, 2.6), (0, 1.08, 6.2 + 1.3), "#111827", bevel=0.0)                        # minute hand -> 12
    k.sphere(0.28, (0, 1.1, 6.2), "#b8860b")


def tower_floor(k):
    """The stone floor of the clock tower top with low brick side parapets (16 x 10, top at z 0.4)."""
    k.box((16, 10, 0.4), (0, 0, 0.2), "#6b7280", bevel=0.05, rough=0.8)
    for x in (-7.6, 7.6):
        k.box((0.8, 10, 1.6), (x, 0, 1.2), "#9a3b2e", bevel=0.05, rough=0.9)
        k.box((1.0, 10.2, 0.25), (x, 0, 2.1), "#d6d3d1", bevel=0.03)


def coin_pile(k):
    """A mountain of gold coins: a 6-wide heap, 3.6 tall, with loose coins around and a few glints."""
    rng = random.Random(7)
    for i, (r, z) in enumerate(((3.0, 0.5), (2.5, 1.2), (1.9, 1.9), (1.3, 2.6), (0.7, 3.2))):
        k.cyl(r, 0.8, (0, 0, z), "#e0a91b" if i % 2 else "#f2c230", r2=r * 0.8, sides=20, rough=0.3, emit=0.25, bevel=0.0)
    for _ in range(26):
        a, d = rng.uniform(0, 6.283), rng.uniform(0.6, 3.4)
        z = max(0.05, 3.4 * (1 - d / 3.4)) + 0.1
        k.cyl(0.32, 0.08, (d * math.cos(a), d * math.sin(a), z), "#fbbf24",
              rot=(rng.uniform(-35, 35), rng.uniform(-35, 35), 0), rough=0.25, emit=0.5, bevel=0.01)



# ------------------------------------------------------------------ the two doors (choice series, 2026-12-27)

def _glow(k, name, energy, color, loc, size=1.5):
    L = bpy.data.lights.new(name, "POINT")
    L.energy = energy
    L.color = color
    L.shadow_soft_size = size
    ob = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = loc


def _magic_door(k, gold, open_, knob_=True):
    """A free-standing magic door in its frame, facing +y: 5.6 wide, 10 tall, hinge on the left (x -2.2).
    gold: shining gold leaf, gems and a sun on top. old: grey cracked planks, rusty bands, a purple glow at
    the cracks. open_: the leaf swings back 100 degrees and the doorway is full of light."""
    if gold:
        fr, leaf, band, knob = "#d4a017", "#f2c230", "#b8860b", "#fff3b0"
        inner, lc = "#fff6c8", (1.0, 0.85, 0.4)
    else:
        fr, leaf, band, knob = "#4a4038", "#6b6259", "#5b3a29", "#8a6d3b"
        inner, lc = "#c4a5ff", (0.7, 0.5, 1.0)
    k.box((1.0, 1.4, 10.6), (-2.8, 0, 5.3), fr, rough=0.3 if gold else 0.95, bevel=0.1)          # frame sides
    k.box((1.0, 1.4, 10.6), (2.8, 0, 5.3), fr, rough=0.3 if gold else 0.95, bevel=0.1)
    k.box((6.6, 1.4, 1.0), (0, 0, 10.6), fr, rough=0.3 if gold else 0.95, bevel=0.1)             # lintel
    k.box((6.8, 2.0, 0.3), (0, 0, 0.15), fr, rough=0.6, bevel=0.06)                              # step
    if gold:
        k.sphere(0.8, (0, 0.3, 12.0), "#fde047", emit=3.0)                                         # sun on top
        for i in range(8):
            a = math.radians(i * 45)
            k.box((0.22, 0.2, 0.9), (1.3 * math.sin(a), 0.3, 12.0 + 1.3 * math.cos(a)), "#fde047",
                  rot=(0, math.degrees(a), 0), emit=3.0, bevel=0.0)
        for x in (-2.8, 2.8):
            for z in (3.0, 6.0, 9.0):
                k.sphere(0.25, (x, 0.75, z), "#ef4444" if z == 6.0 else "#22d3ee", emit=1.5)       # gems
    else:
        for (x, z, r) in ((-2.8, 8.4, 20), (2.9, 3.0, -15)):
            k.box((0.9, 1.5, 0.12), (x, 0.0, z), "#2e2924", rot=(0, r, 0), bevel=0.0)              # chipped frame
    k.box((4.6, 0.2, 9.6), (0, -0.5, 5.0), inner if open_ else "#111111", emit=4.0 if open_ else 0.0, bevel=0.0)
    # the leaf, hinged at x -2.3
    pivot = (-2.3, 0.1)
    ang = -100 if open_ else 0
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def part(size, lx, ly, lz, col, rough=0.5, emit=0.0, bevel=0.05, sph=None):
        x, y = pivot[0] + lx * c - ly * s, pivot[1] + lx * s + ly * c
        if sph:
            k.sphere(sph, (x, y, lz), col, emit=emit)
        else:
            k.box(size, (x, y, lz), col, rot=(0, 0, ang), rough=rough, emit=emit, bevel=bevel)

    if gold:
        part((4.6, 0.35, 9.6), 2.3, 0, 5.0, leaf, rough=0.2, emit=0.12)
        for z in (2.4, 5.0, 7.6):
            part((3.6, 0.45, 1.8), 2.3, 0.05, z, band, rough=0.25, bevel=0.08)                     # panels
        if knob_:
            part(None, 4.0, 0.3, 4.8, knob, emit=2.0, sph=0.32)
    else:
        for i in range(4):                                                                     # planks
            part((1.1, 0.35, 9.6 - 0.4 * (i % 2)), 0.6 + 1.15 * i, 0, 4.8 - 0.2 * (i % 2), "#6b6259" if i % 2 else "#5f574f",
                 rough=0.95, bevel=0.03)
        for z in (2.0, 7.8):
            part((4.7, 0.45, 0.45), 2.3, 0.05, z, band, rough=0.8, bevel=0.03)                     # rusty bands
        for (lx, lz, r) in ((1.3, 6.0, 25), (3.2, 4.0, -30)):
            part((0.12, 0.42, 1.4), lx, 0.02, lz, "#c4a5ff", emit=5.0, bevel=0.0)                  # glowing cracks
        part(None, 4.0, 0.3, 4.8, knob, emit=0.0, sph=0.3)
    if open_:
        _glow(k, "door_light", 9000.0, lc, (0, 2.5, 5.0), 2.5)
    elif gold:
        _glow(k, "door_shine", 1200.0, lc, (0, 3.0, 8.0), 2.0)
    else:
        _glow(k, "door_whisper", 900.0, lc, (0, 2.0, 5.0), 1.5)


def gold_door(k):
    _magic_door(k, True, False)


def gold_door_nohandle(k):
    """The gold door seen from inside: no handle on this side."""
    _magic_door(k, True, False, knob_=False)


def gold_door_open(k):
    _magic_door(k, True, True)


def old_door(k):
    _magic_door(k, False, False)


def old_door_open(k):
    _magic_door(k, False, True)



# ---------------------------------------------------------------- The Eighth God: seven god statues (face +y)
GODS = {
    "pyros":  dict(robe="#b91c1c", trim="#f59e0b", glow="#ff7a1a"),
    "maris":  dict(robe="#1d4ed8", trim="#67e8f9", glow="#38bdf8"),
    "terran": dict(robe="#78350f", trim="#a16207", glow="#f59e0b"),
    "zephra": dict(robe="#e2e8f0", trim="#94a3b8", glow="#e0f2fe"),
    "voltus": dict(robe="#4c1d95", trim="#facc15", glow="#fde047"),
    "sylva":  dict(robe="#166534", trim="#86efac", glow="#4ade80"),
    "solarn": dict(robe="#a16207", trim="#fde68a", glow="#fff1a8"),
}
GSTONE, GDARK, GGOLD = "#c9c3b6", "#3f3a33", "#d4a017"


def _god(k, name, lit=1.0):
    g = GODS[name]
    big = 1.25 if name == "solarn" else 1.0
    e = 1.6 * lit
    # round two-step pedestal with a glowing rune band
    k.cyl(3.0, 1.2, (0, 0, 0.6), GDARK, rough=0.8, sides=32)
    k.cyl(2.6, 0.8, (0, 0, 1.6), GSTONE, rough=0.7, sides=32)
    k.torus(2.62, 0.08, (0, 0, 1.6), g["glow"], emit=e)
    z0 = 2.0
    s = big
    # legs and robe
    for x in (-0.75, 0.75):
        k.box((1.3 * s, 1.3 * s, 3.2 * s), (x * s, 0, z0 + 1.6 * s), GSTONE, rough=0.6, bevel=0.08)
    k.box((3.4 * s, 1.9 * s, 2.6 * s), (0, 0, z0 + 2.2 * s), g["robe"], rough=0.55, bevel=0.1)     # robe skirt
    # torso, belt
    k.box((3.0 * s, 1.6 * s, 3.2 * s), (0, 0, z0 + 4.8 * s), g["robe"], rough=0.5, bevel=0.1)
    k.box((3.1 * s, 1.7 * s, 0.35 * s), (0, 0, z0 + 3.4 * s), GGOLD, rough=0.3, bevel=0.04)
    k.box((1.0 * s, 0.1, 1.0 * s), (0, 0.85 * s, z0 + 5.2 * s), g["trim"], emit=e * 0.6, bevel=0.02)  # chest gem
    # head (stone, glowing eyes)
    k.box((1.6 * s, 1.5 * s, 1.6 * s), (0, 0, z0 + 7.3 * s), GSTONE, rough=0.6, bevel=0.15)
    for x in (-0.35, 0.35):
        k.box((0.3 * s, 0.06, 0.16 * s), (x * s, 0.76 * s, z0 + 7.45 * s), g["glow"], emit=e * 1.5, bevel=0.0)
    # arms: right arm raised holding the symbol, left arm down
    k.box((1.0 * s, 1.0 * s, 3.0 * s), (-2.0 * s, 0, z0 + 6.6 * s), g["robe"], rot=(0, -25, 0), rough=0.5)
    k.box((1.0 * s, 1.0 * s, 3.0 * s), (2.0 * s, 0, z0 + 4.6 * s), g["robe"], rough=0.5)
    hx, hz = -2.65 * s, z0 + 8.2 * s          # raised hand (screen right, -x)
    k.box((0.9 * s, 0.9 * s, 0.9 * s), (hx, 0, hz), GSTONE, rough=0.6)
    sym = name
    if sym == "pyros":
        k.box((1.9 * s, 1.4 * s, 0.4 * s), (0, 0, z0 + 8.3 * s), GGOLD, bevel=0.05)                  # flame crown
        for i, x in enumerate((-0.6, 0, 0.6)):
            k.cyl(0.25 * s, 0.9 * s, (x * s, 0, z0 + 8.9 * s), g["glow"], r2=0.02, emit=e * 1.4)
        k.sphere(0.75 * s, (hx, 0, hz + 1.0 * s), g["glow"], scale=(1, 1, 1.5), emit=e * 1.6)
        k.sphere(0.45 * s, (hx, 0, hz + 1.1 * s), "#fff3b0", scale=(1, 1, 1.4), emit=e * 2.0)
    elif sym == "maris":
        k.box((0.18, 0.18, 6.0 * s), (hx, 0, hz + 0.3 * s), GGOLD, bevel=0.02)                       # trident
        for x in (-0.5, 0, 0.5):
            k.box((0.16, 0.16, 1.1 * s), (hx + x * s, 0, hz + 3.5 * s), g["trim"], emit=e, bevel=0.02)
        k.box((1.2 * s, 0.16, 0.16), (hx, 0, hz + 3.0 * s), g["trim"], emit=e, bevel=0.02)
        k.torus(1.5 * s, 0.12, (0, 0, z0 + 1.0 * s), g["glow"], emit=e)                              # wave ring
    elif sym == "terran":
        for x in (-0.8, 0.8):                                                                          # horns
            k.cyl(0.25 * s, 1.4 * s, (x * s, 0, z0 + 8.6 * s), "#e7e5e4", rot=(0, 30 if x < 0 else -30, 0), r2=0.04)
        k.box((1.8 * s, 1.8 * s, 1.6 * s), (hx, 0, hz + 1.2 * s), "#57534e", rot=(15, 20, 10), rough=0.95)   # boulder
        for (x, y) in ((1.9, 1.2), (-1.6, 1.4)):
            k.box((0.9, 0.9, 0.7), (x, y, 2.3), "#57534e", rot=(0, 0, 30), rough=0.95)
    elif sym == "zephra":
        for side in (-1, 1):                                                                          # wings
            for j in range(3):
                k.box((0.25, 3.2 - j * 0.6, 1.0), (side * (1.9 + j * 0.9) * s, -0.9 * s, z0 + (6.6 - j * 0.5) * s),
                      "#f8fafc", rot=(0, 0, side * (20 + j * 12)), emit=0.25 * lit, bevel=0.05)
        k.torus(0.8 * s, 0.12, (hx, 0, hz + 1.0 * s), g["glow"], rot=(90, 0, 0), emit=e)
    elif sym == "voltus":
        pts = [(0, 0.0), (0.5, 0.8), (-0.2, 1.4), (0.4, 2.3)]                                          # bolt
        for a, b in zip(pts, pts[1:]):
            mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx, dz = b[0] - a[0], b[1] - a[1]
            L = (dx * dx + dz * dz) ** 0.5
            ang = math.degrees(math.atan2(dx, dz))
            k.box((0.3 * s, 0.3, L * s * 1.15), (hx + mx * s, 0, hz + 0.5 * s + mz * s), g["glow"], rot=(0, ang, 0),
                  emit=e * 1.8, bevel=0.0)
        k.box((1.8 * s, 1.4 * s, 0.35 * s), (0, 0, z0 + 8.25 * s), GGOLD, bevel=0.05)
    elif sym == "sylva":
        for j, (x, z) in enumerate(((-0.7, 8.4), (0, 8.7), (0.7, 8.4))):                              # leaf crown
            k.sphere(0.45 * s, (x * s, 0, z0 + z * s), g["glow"], scale=(1, 0.5, 1.4), emit=e * 0.8)
        k.box((0.2, 0.2, 2.2 * s), (hx, 0, hz + 0.9 * s), "#713f12")
        for (x, z) in ((0, 2.2), (-0.5, 1.8), (0.5, 1.9)):
            k.sphere(0.55 * s, (hx + x * s, 0, hz + z * s), g["glow"], emit=e * 0.7)
    elif sym == "solarn":
        k.torus(2.2 * s, 0.22, (0, -0.9 * s, z0 + 7.4 * s), g["glow"], rot=(90, 0, 0), emit=e * 1.3)  # sun halo
        for i in range(12):
            a = math.radians(i * 30)
            k.box((0.18, 0.12, 0.9), (math.cos(a) * 2.9 * s, -0.95 * s, z0 + 7.4 * s + math.sin(a) * 2.9 * s),
                  GGOLD, rot=(0, -math.degrees(a) + 90, 0), emit=e * 0.8, bevel=0.0)
        k.box((1.9 * s, 1.6 * s, 0.6 * s), (0, 0, z0 + 8.4 * s), GGOLD, bevel=0.05)                   # crown
        for x in (-0.6, 0, 0.6):
            k.box((0.3 * s, 0.3 * s, 0.6 * s), (x * s, 0, z0 + 9.0 * s), GGOLD, bevel=0.03)
        k.box((0.2, 0.2, 5.5 * s), (hx, 0, hz - 1.0 * s), GGOLD, bevel=0.02)                          # staff
        k.sphere(0.5 * s, (hx, 0, hz + 1.9 * s), g["glow"], emit=e * 2.0)


def god_pyros(k): _god(k, "pyros")
def god_maris(k): _god(k, "maris")
def god_terran(k): _god(k, "terran")
def god_zephra(k): _god(k, "zephra")
def god_voltus(k): _god(k, "voltus")
def god_sylva(k): _god(k, "sylva")
def god_solarn(k): _god(k, "solarn")


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon "
    "watch birthday_cake balloons baby photo giant_watch dino_light dino_light_on gold_remote coins present present_green cookie_plate cookie_note quill list_scroll "
    "elf_desk cookie_stack cookie_tower contest_table battery_100 battery_80 battery_40 battery_12 battery_3 battery_0 power_cable friends_0 friends_1 friends_2 friends_50 friends_100 friends_1000 moving_box").split() + ["lies_%d" % n for n in LIES] + ["thought_cloud", "paper_mountain", "purple_shake", "town_clock", "town_clock_broken", "town_clock_three", "tower_top", "tower_floor", "backpack", "gold_door", "gold_door_open", "old_door", "old_door_open", "coin_pile", "gold_door_nohandle"] + ["god_" + g for g in GODS]}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
