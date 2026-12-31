"""god_plaza: The Eighth God's town. A big round stone plaza on grass (radius 30, centre 0,0) where the seven god
statues stand (place them as props, e.g. on a ring of radius 22 facing the centre), colourful blocky houses on a
ring around it and pine hills beyond. A golden ring marks the naming circle in the middle (radius 3.5).

Look overrides: "circle": "purple" | "gold" | "off" (the naming circle's glow).
"""
import math

import sets as S
from sets import Batch, mat, emit_mat


def build(rng, lk):
    grass = mat("gp_grass", "#6fb64a", 0.9)
    S.plane("gp_base", -900, -900, 900, 900, -0.02, grass)
    stone = mat("gp_stone", "#d6d0c4", 0.75)
    stone2 = mat("gp_stone2", "#bfb8aa", 0.8)
    edge = mat("gp_edge", "#8c8577", 0.85)
    B = Batch("gp_plaza")
    # paving: concentric rings of slabs
    for ring, (r0, r1) in enumerate(((0.0, 6.0), (6.0, 12.0), (12.0, 18.0), (18.0, 24.0), (24.0, 30.0))):
        n = max(1, int(2 * math.pi * (r0 + r1) / 2 / 4.5))
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (ring % 2)) / n
            r = (r0 + r1) / 2
            w = 2 * math.pi * r / n - 0.25 if r0 > 0 else 0
            if r0 == 0:
                continue
            m = stone if (k + ring) % 3 else stone2
            S_box_rot(B, (math.cos(a) * r, math.sin(a) * r, 0.05), (r1 - r0 - 0.25, w, 0.14), a, m)
    B.box((0, 0, 0.05), (8.2, 8.2, 0.14), stone)
    grout = mat("gp_grout", "#6f685d", 0.9)
    for k in range(72):                                    # grout disc under the slabs (no grass in the gaps)
        a = 2 * math.pi * k / 72
        S_box_rot(B, (math.cos(a) * 15.5, math.sin(a) * 15.5, 0.0), (31.0, 2 * math.pi * 31.0 / 72 + 0.3, 0.06), a, grout)
    for k in range(48):                                    # curb around the plaza
        a = 2 * math.pi * k / 48
        S_box_rot(B, (math.cos(a) * 30.6, math.sin(a) * 30.6, 0.25), (1.2, 4.1, 0.5), a, edge)
    B.build()
    c = lk.get("circle", "gold")
    if c != "off":
        col = {"gold": "#ffcf4a", "purple": "#a855f7"}.get(c, "#ffcf4a")
        R = Batch("gp_circle")
        g = emit_mat("gp_circle_" + c, col, 2.5)
        for k in range(64):
            a = 2 * math.pi * k / 64
            S_box_rot(R, (math.cos(a) * 3.5, math.sin(a) * 3.5, 0.14), (0.35, 0.42, 0.06), a, g)
        R.build()
    _town(rng)


def S_box_rot(Bt, center, size, ang, material):
    """A box turned by ang (radians) about z."""
    cx, cy, cz = center
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    c, s = math.cos(ang), math.sin(ang)
    vs, fs = Bt.parts.setdefault(material, ([], []))
    o = len(vs)
    for (x, y, z) in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
                      (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
        vs.append((cx + x * c - y * s, cy + x * s + y * c, cz + z))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        fs.append(tuple(o + i for i in f))


def _town(rng):
    """Small blocky houses (bright walls, steep coloured roofs) on rings around the plaza, then pines."""
    walls = [mat("gp_w%d" % i, c, 0.7) for i, c in enumerate(
        ["#f4efe4", "#f3d9b1", "#dfe9f3", "#f6e3e8", "#e8f1dc", "#efe6d2"])]
    roofs = [mat("gp_r%d" % i, c, 0.6) for i, c in enumerate(
        ["#c0392b", "#2e6fbd", "#2f8f5b", "#7b4bb5", "#d9822b", "#2aa3a3"])]
    door = mat("gp_door", "#6b4226", 0.6)
    win = emit_mat("gp_win", "#ffe2a0", 0.6)
    H = Batch("gp_houses")
    for ring, (r, n) in enumerate(((44.0, 22), (58.0, 28), (74.0, 34), (92.0, 40))):
        for k in range(n):
            a = 2 * math.pi * (k + rng.uniform(-0.2, 0.2) + 0.5 * (ring % 2)) / n
            rr = r + rng.uniform(-3, 3)
            x, y = math.cos(a) * rr, math.sin(a) * rr
            w, d, h = rng.uniform(6, 9), rng.uniform(6, 8), rng.uniform(5, 8)
            face = a + math.pi                         # front faces the plaza
            wm, rm = walls[rng.randrange(len(walls))], roofs[rng.randrange(len(roofs))]
            S_box_rot(H, (x, y, h / 2), (d, w, h), face, wm)
            # roof: a stack of shrinking slabs (blocky pyramid)
            for j in range(4):
                f = 1.0 - j * 0.24
                S_box_rot(H, (x, y, h + 0.6 + j * 1.0), (d * f + 0.8, w * f + 0.8, 1.0), face, rm)
            fx, fy = math.cos(face), math.sin(face)
            S_box_rot(H, (x + fx * d / 2, y + fy * d / 2, 1.5), (0.3, 1.6, 3.0), face, door)
            for side in (-1, 1):
                px, py = -fy * side * w * 0.3, fx * side * w * 0.3
                S_box_rot(H, (x + fx * d / 2 + px, y + fy * d / 2 + py, h * 0.6), (0.3, 1.3, 1.3), face, win)
    H.build()
    T = Batch("gp_pines")
    leaf, trunk = mat("gp_pine", "#2f6b48", 0.85), mat("gp_pine_trunk", "#5a3a28", 0.9)
    for _ in range(160):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(105, 320)
        S.lowpoly_pine(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.0, 4.0), leaf, trunk, rot=rng.uniform(0, 1))
    T.build()
