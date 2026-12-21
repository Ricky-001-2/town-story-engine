"""tile_town: a town square whose whole ground is a grid of coloured floor tiles (saved set; metadata in tile_town.json).

Built for "click" (Mr. Gold owns every tile and has the remote). Tiles are 4 studs wide with their centres on
multiples of 4 (x = 4i, y = 4j), so stand people on those spots when a tile matters.

Look overrides (per beat, "look": {...}):
  "red":   [[x, y], ...]   tiles that glow red (the remote is pointing at them)
  "holes": [[x, y], ...]   tiles that have dropped away: a black square hole
  "gold":  [[x, y], ...]   shiny gold tiles (Mr. Gold's own)
  "flip":  true            every tile near the stage hinges open like a trapdoor (the UP button)
  "fence": false           (with mansion) no fence/gate: we are inside the yard
  "mansion": true          Mr. Gold's golden mansion behind the stage, with a gold gate (posts at x -7 and 7, y -5)
                           and gold-and-cream tiles; otherwise colourful houses around the square
"""
import math

import sets as S
from sets import Batch, mat, emit_mat

T = 4.0          # tile pitch
GAP = 0.22       # grout


def _snap(p):
    return (round(p[0] / T) * T, round(p[1] / T) * T)


def build(rng, lk):
    import bpy
    mansion = bool(lk.get("mansion"))
    red = {_snap(p) for p in lk.get("red") or []}
    holes = {_snap(p) for p in lk.get("holes") or []}
    gold = {_snap(p) for p in lk.get("gold") or []}
    flip = bool(lk.get("flip"))

    grout = mat("tt_grout", "#2a2a30", 0.9)
    S.plane("tt_base", -900, -900, 900, 900, -0.02, S.concrete_mat("tt_far", "#c9c5cf"))
    if mansion:
        cols = ["#e9c45a", "#f3ecd9"]
    else:
        cols = ["#f2d16b", "#7cb8e8", "#8fd18b", "#b9a0e0", "#efe9dc", "#f0a8c8"]
    tm = [mat("tt_tile%d" % i, c, 0.35) for i, c in enumerate(cols)]
    redm = emit_mat("tt_red", "#ff2a2a", 3.5)
    goldm = S.mat("tt_gold", "#ffcc33", 0.18, emit=0.25, spec=1.0)
    pitm = mat("tt_pit", "#050506", 1.0)
    B = Batch("tt_tiles")
    F = Batch("tt_flip")
    X0, X1, Y0, Y1 = -76, 76, -48, 56
    B.box((0.0, (Y0 + Y1) / 2, -0.21), (X1 - X0 + T, Y1 - Y0 + T, 0.26), grout)
    s = T - GAP
    for i in range(int(X0 / T), int(X1 / T) + 1):
        for j in range(int(Y0 / T), int(Y1 / T) + 1):
            x, y = i * T, j * T
            if (x, y) in holes:
                B.box((x, y, -0.07), (s, s, 0.02), pitm)
                continue
            if (x, y) in red:
                m = redm
            elif (x, y) in gold:
                m = goldm
            elif mansion:
                m = tm[(i + j) % 2]
            else:
                m = tm[(i * 7 + j * 3 + (i * j) % 5) % len(tm)]
            near = flip and abs(x) <= 40 and -28 <= y <= 12 and (x, y) not in gold
            if near:
                # a trapdoor hinged on its front edge (+y, camera side), tipped back 40 degrees: the black pit
                # shows in front of it
                B.box((x, y, -0.07), (s, s, 0.02), pitm)
                a = math.radians(40)
                hy = y + s / 2
                cy = hy - math.cos(a) * s / 2
                cz = math.sin(a) * s / 2 + 0.06
                _tilted(F, (x, cy, cz), (s, s, 0.24), -a, m)
            else:
                B.box((x, y, -0.1), (s, s, 0.24), m)
    B.build()
    F.build()
    for (x, y) in red:
        L = bpy.data.lights.new("tt_redglow", "POINT")
        L.energy = 220.0
        L.color = (1.0, 0.15, 0.12)
        L.shadow_soft_size = 1.5
        ob = bpy.data.objects.new("tt_redglow", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (x, y, 0.8)

    if mansion:
        _mansion(rng, lk.get("fence", True))
    else:
        _town(rng)


def _tilted(Bt, center, size, ang, material):
    """A box rotated by ang about the x axis (negative: its -y edge rises)."""
    cx, cy, cz = center
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    c, s = math.cos(ang), math.sin(ang)
    vs, fs = Bt.parts.setdefault(material, ([], []))
    o = len(vs)
    for (x, y, z) in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
                      (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
        vs.append((cx + x, cy + y * c - z * s, cz + y * s + z * c))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        fs.append(tuple(o + i for i in f))


def _pines(rng, r0=120, r1=320, n=110):
    Tb = Batch("tt_pines")
    leaf, trunk = mat("tt_pine", "#2f6b48", 0.85), mat("tt_pine_trunk", "#5a3a28", 0.9)
    for (x, y, sc) in ((-58.0, -40.0, 1.8), (60.0, -42.0, 1.9), (-70.0, 20.0, 1.6), (72.0, 26.0, 1.5)):
        S.lowpoly_pine(Tb, x, y, sc, leaf, trunk, rot=rng.uniform(0, 1))
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(r0, r1)
        S.lowpoly_pine(Tb, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.0, 3.6), leaf, trunk, rot=rng.uniform(0, 1))
    Tb.build()


def _town(rng):
    P = S._models()
    HOUSES = ["8881398029", "9870718323", "8990504731"]
    LAMP = "15077974482"
    for k, x in enumerate((-110.0, -62.0, -14.0, 34.0, 82.0)):
        P.place(HOUSES[k % 3], (x, -64.0, 0), yaw=0, scale=1.0)
    for k, x in enumerate((-90.0, -40.0, 10.0, 60.0, 110.0)):
        P.place(HOUSES[(k + 1) % 3], (x, 84.0, 0), yaw=180, scale=1.0)
    for k, y in enumerate((-20.0, 30.0)):
        P.place(HOUSES[(k + 2) % 3], (-96.0, y, 0), yaw=-90, scale=1.0)
        P.place(HOUSES[k % 3], (96.0, y, 0), yaw=90, scale=1.0)
    for x in (-40.0, -12.0, 16.0, 44.0):
        P.place(LAMP, (x, -42.0, 0.12), yaw=0, scale=0.9)
    _pines(rng)


def _mansion(rng, fence=True):
    """Mr. Gold's mansion behind the stage (front wall at y -24), a gold fence along y -5 with the gate posts at
    x -7 and 7 (the gap between them is the open gate)."""
    import bpy
    goldm = S.mat("tt_mgold", "#f2c230", 0.22, emit=0.12, spec=1.0)
    dgold = S.mat("tt_mgold2", "#c99a1e", 0.3, spec=0.9)
    cream = mat("tt_cream", "#f6efdc", 0.55)
    glass = mat("tt_glass", "#9cc8e8", 0.12, emit=0.2, spec=0.8)
    door = mat("tt_door", "#7a4a1a", 0.5)
    M = Batch("tt_mansion")
    y0 = -24.0
    M.box((0.0, y0 - 12.0, 9.0), (64.0, 24.0, 18.0), cream)              # main block
    M.box((0.0, y0 - 12.0, 18.6), (66.0, 26.0, 1.2), goldm)              # roof trim
    M.box((0.0, y0 - 12.0, 23.0), (40.0, 18.0, 8.0), cream)              # upper floor
    M.box((0.0, y0 - 12.0, 27.6), (42.0, 20.0, 1.2), goldm)
    M.box((0.0, y0 - 6.0, 30.5), (8.0, 4.0, 5.0), goldm)                 # gold crest block
    for x in (-24.0, -14.0, 14.0, 24.0):                                 # columns
        M.box((x, y0 + 2.5, 8.5), (2.2, 2.2, 17.0), goldm)
    M.box((0.0, y0 + 2.5, 17.6), (54.0, 6.0, 1.2), goldm)                # porch roof
    M.box((0.0, y0 + 0.3, 5.0), (7.0, 0.6, 10.0), door)                  # big door
    M.box((0.0, y0 + 0.6, 5.0), (0.3, 0.3, 9.6), goldm)
    for x in (-27.0, -19.0, 19.0, 27.0):
        M.box((x, y0 + 0.2, 6.0), (4.0, 0.4, 6.0), glass)
        M.box((x, y0 + 0.4, 9.4), (4.8, 0.6, 0.6), goldm)
    for x in (-14.0, -5.0, 5.0, 14.0):
        M.box((x, y0 + 0.2 - 3.0, 22.5), (3.6, 0.4, 4.5), glass)
    for k in range(3):                                                   # steps
        M.box((0.0, y0 + 4.0 + k * 1.2, 0.3 + 0.3 * (2 - k)), (20.0, 1.2, 0.6 + 0.6 * (2 - k)), cream)
    # the gold fence and gate
    for x in ((-7.0, 7.0) if fence else ()):
        M.box((x, -5.0, 2.6), (1.6, 1.6, 5.2), goldm)
        M.box((x, -5.0, 5.5), (2.0, 2.0, 0.6), dgold)
        M.box((x, -5.0, 6.3), (1.0, 1.0, 1.0), goldm)
    for side in ((-1, 1) if fence else ()):
        x0, x1 = 8.0, 60.0
        cx = side * (x0 + x1) / 2
        M.box((cx, -5.0, 3.6), (x1 - x0, 0.3, 0.3), dgold)
        M.box((cx, -5.0, 0.9), (x1 - x0, 0.3, 0.3), dgold)
        for k in range(int((x1 - x0) / 1.2)):
            M.box((side * (x0 + 0.6 + k * 1.2), -5.0, 2.1), (0.18, 0.18, 4.2), dgold)
    M.build()
    hedge = mat("tt_hedge", "#3f8a3c", 0.85)
    H = Batch("tt_hedge")
    for x in (-40.0, -34.0, 34.0, 40.0):
        H.box((x, y0 + 1.5, 1.6), (4.0, 3.0, 3.2), hedge)
    H.build()
    L = bpy.data.lights.new("tt_mfill", "AREA")
    L.energy = 2500.0
    L.size = 30.0
    L.color = (1.0, 0.92, 0.75)
    ob = bpy.data.objects.new("tt_mfill", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (0.0, y0 + 14.0, 26.0)
    ob.rotation_euler = (math.radians(40), 0, 0)
    _pines(rng, 90, 300, 100)
