"""The Eighth God: the seven god statues, detailed versions (used by proplib.BUILDERS as god_<name>).

Each statue stands on a stepped pedestal, base at z = 0, facing +y, raised hand on -x. Shapes of one material are
merged into one mesh, so a statue is about ten objects however many feathers it has.
"""
import math
import random

import bmesh
from mathutils import Matrix, Vector

GODS = {
    "pyros":  dict(robe="#a31515", trim="#f59e0b", glow="#ff7a1a"),
    "maris":  dict(robe="#1747b8", trim="#67e8f9", glow="#38bdf8"),
    "terran": dict(robe="#6b3410", trim="#a16207", glow="#f59e0b"),
    "zephra": dict(robe="#cfd8e3", trim="#94a3b8", glow="#bfe9ff"),
    "voltus": dict(robe="#41168a", trim="#facc15", glow="#fde047"),
    "sylva":  dict(robe="#14532d", trim="#86efac", glow="#4ade80"),
    "solarn": dict(robe="#9a5b06", trim="#fde68a", glow="#ffe27a"),
}
STONE, DARK, GOLD = "#c9c3b6", "#4a443c", "#d4a017"
Z0 = 2.4                                  # top of the pedestal


class Sculpt:
    """Collects shapes per material; finish() turns each pile into one object on the prop's Kit."""

    def __init__(self, k, s=1.0):
        self.k, self.s, self.piles = k, s, {}

    def bm(self, color, rough=0.55, emit=0.0, smooth=False):
        return self.piles.setdefault((color, rough, emit, smooth), bmesh.new())

    def _p(self, p):                      # body space -> prop space (scaled, standing on the pedestal)
        return Vector((p[0] * self.s, p[1] * self.s, Z0 + p[2] * self.s))

    def box(self, size, loc, color, rot=(0, 0, 0), taper=1.0, **kw):
        b = self.bm(color, **kw)
        R = (Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[1]), 3, "Y")
             @ Matrix.Rotation(math.radians(rot[0]), 3, "X"))
        vs = []
        for z in (-0.5, 0.5):
            f = taper if z > 0 else 1.0
            for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
                q = R @ Vector((x * size[0] * f, y * size[1] * f, z * size[2]))
                vs.append(b.verts.new(self._p(q + Vector(loc))))
        for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            b.faces.new([vs[i] for i in f])

    def tube(self, pts, radii, color, sides=10, flat=1.0, **kw):
        """A swept tube through pts with a radius per point (horns, arms, water, roots, flames)."""
        kw.setdefault("smooth", True)
        b = self.bm(color, **kw)
        pts = [Vector(p) for p in pts]
        rows, nrm = [], None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if nrm is None:
                nrm = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
            else:
                nrm = (nrm - d * nrm.dot(d)).normalized()
            bi = d.cross(nrm)
            r = max(radii[i], 0.004)
            rows.append([b.verts.new(self._p(p + nrm * math.cos(a) * r + bi * math.sin(a) * r * flat))
                         for a in (2 * math.pi * j / sides for j in range(sides))])
        for r0, r1 in zip(rows, rows[1:]):
            for j in range(sides):
                b.faces.new((r0[j], r0[(j + 1) % sides], r1[(j + 1) % sides], r1[j]))
        b.faces.new(rows[0][::-1])
        b.faces.new(rows[-1])

    def ring(self, R, r, loc, color, rot=(0, 0, 0), seg=48, **kw):
        kw.setdefault("smooth", True)
        b = self.bm(color, **kw)
        M = (Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[0]), 3, "X"))
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rows.append([b.verts.new(self._p(M @ Vector(((R + r * math.cos(c)) * math.cos(a),
                                                          (R + r * math.cos(c)) * math.sin(a), r * math.sin(c)))
                                             + Vector(loc))) for c in (2 * math.pi * j / 8 for j in range(8))])
        for i in range(seg):
            r0, r1 = rows[i], rows[(i + 1) % seg]
            for j in range(8):
                b.faces.new((r0[j], r1[j], r1[(j + 1) % 8], r0[(j + 1) % 8]))

    def ball(self, r, loc, color, scale=(1, 1, 1), sub=2, **kw):
        kw.setdefault("smooth", True)
        b = self.bm(color, **kw)
        g = bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r)
        for v in g["verts"]:
            v.co = self._p(Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) + Vector(loc))

    def rock(self, r, loc, color, rng, squash=0.85):
        b = self.bm(color, rough=0.95)
        g = bmesh.ops.create_icosphere(b, subdivisions=1, radius=r)
        for v in g["verts"]:
            f = rng.uniform(0.8, 1.15)
            v.co = self._p(Vector((v.co.x * f, v.co.y * f, v.co.z * f * squash)) + Vector(loc))

    def lathe(self, prof, color, folds=0, depth=0.0, oval=0.7, seg=72, twist=0.0, **kw):
        """A turned shape [(z, r)]; folds/depth press cloth pleats into it, strongest at the hem."""
        kw.setdefault("smooth", True)
        b = self.bm(color, **kw)
        rows = []
        for n, (z, r) in enumerate(prof):
            dz = depth * (1 - n / (len(prof) - 1))
            row = []
            for j in range(seg):
                a = 2 * math.pi * j / seg
                rr = r * (1 + dz * math.cos(folds * a + twist * n))
                row.append(b.verts.new(self._p((math.cos(a) * rr, math.sin(a) * rr * oval, z))))
            rows.append(row)
        for r0, r1 in zip(rows, rows[1:]):
            for j in range(seg):
                b.faces.new((r0[j], r0[(j + 1) % seg], r1[(j + 1) % seg], r1[j]))
        b.faces.new(rows[0][::-1])
        b.faces.new(rows[-1])

    def blade(self, a, d, length, width, color, up=(0, 1, 0), thick=0.07, **kw):
        """A feather / leaf / flame tongue: pointed flat blade from a along direction d."""
        b = self.bm(color, **kw)
        a, d = Vector(a), Vector(d).normalized()
        up = Vector(up)
        side = d.cross(up).normalized()
        nn = side.cross(d).normalized()
        out = [(0.0, 0.25), (0.25, 0.9), (0.6, 1.0), (0.85, 0.65), (1.0, 0.0)]
        L = [b.verts.new(self._p(a + d * u * length - side * w * width / 2)) for u, w in out[:-1]]
        Rr = [b.verts.new(self._p(a + d * u * length + side * w * width / 2)) for u, w in out[:-1]]
        F = [b.verts.new(self._p(a + d * u * length + nn * thick)) for u, _ in out[:-1]]
        B = [b.verts.new(self._p(a + d * u * length - nn * thick)) for u, _ in out[:-1]]
        tip = b.verts.new(self._p(a + d * length))
        for i in range(3):
            for p, q in ((L, F), (F, Rr), (Rr, B), (B, L)):
                b.faces.new((p[i], q[i], q[i + 1], p[i + 1]))
        for p, q in ((L, F), (F, Rr), (Rr, B), (B, L)):
            b.faces.new((p[3], q[3], tip))
        b.faces.new((L[0], B[0], Rr[0], F[0]))

    def finish(self):
        for (color, rough, emit, smooth), b in self.piles.items():
            bmesh.ops.recalc_face_normals(b, faces=b.faces)
            self.k._ob(b, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0 if smooth or emit else 0.05, smooth)


def _curve(f, n=16):
    return [f(i / (n - 1)) for i in range(n)]


def _pedestal(k, g, e, rng):
    k.cyl(3.1, 0.6, (0, 0, 0.3), DARK, rough=0.85, sides=8, bevel=0.08)
    k.cyl(2.8, 0.5, (0, 0, 0.85), STONE, rough=0.75, sides=8, bevel=0.06)
    k.cyl(2.35, 1.0, (0, 0, 1.55), DARK, rough=0.8, sides=8, bevel=0.05)
    k.cyl(2.65, 0.35, (0, 0, 2.22), STONE, rough=0.7, sides=8, bevel=0.06)
    for i in range(8):                                   # a glowing rune on each of the eight faces
        a = math.radians(22.5 + 45 * i)
        ap = 2.35 * math.cos(math.pi / 8) + 0.02
        c, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        deg = math.degrees(a) + 90
        for off in (-0.3, 0.3):
            p = c * ap + t * off
            k.box((0.09, 0.06, 0.62), (p.x, p.y, 1.55), g["glow"], rot=(0, 0, deg), emit=e, bevel=0.0)
        p = c * ap
        k.box((0.62, 0.06, 0.09), (p.x, p.y, 1.55 + rng.choice((-0.16, 0.0, 0.16))), g["glow"],
              rot=(0, rng.choice((-35, 0, 35)), deg), emit=e, bevel=0.0)


def _body(q, g, e, robe=True, arms=None):
    """Robe with pleats, breastplate, shoulder armour, arms and a carved face. Returns the raised hand point."""
    c = arms or g["robe"]
    if robe:
        q.lathe([(0, 1.75), (0.15, 1.72), (1.0, 1.45), (2.0, 1.25), (3.0, 1.15), (3.5, 1.12)], g["robe"],
                folds=14, depth=0.1, rough=0.6)
        q.lathe([(0.0, 1.8), (0.28, 1.76)], GOLD, folds=14, depth=0.1, rough=0.3)
        q.box((0.95, 0.14, 2.9), (0, 0.98, 1.85), g["trim"], rot=(7, 0, 0), rough=0.5)              # tabard
        q.box((0.55, 0.16, 0.55), (0, 1.1, 0.95), g["glow"], rot=(7, 45, 0), emit=e * 0.7)
    q.lathe([(3.35, 1.2), (3.75, 1.22)], GOLD, rough=0.3)                                          # belt
    q.box((0.7, 0.3, 0.6), (0, 0.85, 3.55), GOLD, rough=0.3)
    q.box((2.3, 1.35, 2.5), (0, 0, 4.9), g["robe"], taper=1.2, rough=0.5)                          # chest
    for x in (-0.62, 0.62):                                                                         # breastplate
        q.box((1.15, 0.3, 1.1), (x, 0.78, 5.45), GOLD, rot=(0, 0, -8 if x > 0 else 8), rough=0.3)
    for j in range(3):
        q.box((1.7 - j * 0.2, 0.2, 0.26), (0, 0.76, 4.65 - j * 0.33), GOLD, rough=0.35)
    q.box((0.6, 0.3, 0.6), (0, 0.95, 5.45), g["glow"], rot=(0, 45, 0), emit=e)                      # chest gem
    for side in (-1, 1):                                                                            # shoulders
        for j in range(3):
            q.box((1.5 - j * 0.12, 1.55 - j * 0.1, 0.34), (side * (1.72 + j * 0.16), 0, 6.3 - j * 0.33),
                  GOLD if j % 2 == 0 else g["trim"], rot=(0, side * (16 + j * 9), 0), rough=0.35)
    # arms: right raised, left forward and down
    hand = Vector((-2.75, 0.35, 8.1))
    q.tube([(-1.7, 0, 6.0), (-2.5, 0.1, 6.3), (-2.85, 0.25, 7.0), hand], [0.5, 0.48, 0.42, 0.34], c, sides=8, rough=0.55)
    q.tube([(1.7, 0, 6.0), (2.2, 0.1, 5.1), (2.25, 0.45, 4.3), (2.1, 0.85, 3.7)], [0.5, 0.48, 0.42, 0.34], c, sides=8, rough=0.55)
    q.ring(0.45, 0.1, (-2.8, 0.3, 7.5), GOLD, rot=(8, 0, 0), seg=20, rough=0.3)
    q.ring(0.45, 0.1, (2.17, 0.65, 4.0), GOLD, rot=(35, 0, 0), seg=20, rough=0.3)
    for p in (hand, Vector((2.05, 0.95, 3.5))):
        q.box((0.72, 0.62, 0.62), p, STONE, rough=0.65)
        for j in range(4):
            q.box((0.15, 0.2, 0.34), p + Vector((-0.27 + j * 0.18, 0.34, 0.06)), STONE, rough=0.65)
    # head: square stone head with brow, nose, cheeks, mouth and glowing eyes
    q.tube([(0, 0, 6.0), (0, 0, 6.8)], [0.5, 0.48], STONE, sides=10, rough=0.65)
    q.box((1.55, 1.4, 1.65), (0, 0, 7.5), STONE, rough=0.65)
    q.box((1.15, 0.3, 0.4), (0, 0.65, 6.85), STONE, rough=0.65)                                     # chin
    for side in (-1, 1):
        q.box((0.68, 0.28, 0.2), (side * 0.37, 0.72, 7.92), STONE, rot=(0, side * -14, 0), rough=0.65)  # brow
        q.box((0.42, 0.06, 0.17), (side * 0.37, 0.72, 7.68), g["glow"], rot=(0, side * -10, 0), emit=e * 1.8)
        q.box((0.32, 0.18, 0.3), (side * 0.48, 0.7, 7.3), STONE, rot=(0, side * 12, 0), rough=0.65)
    q.box((0.24, 0.34, 0.55), (0, 0.78, 7.5), STONE, rot=(-10, 0, 0), taper=0.7, rough=0.65)
    q.box((0.55, 0.06, 0.07), (0, 0.72, 7.1), DARK, rough=0.9)
    return hand


def _flame(q, base, h, color, e, rng, n=7, spread=0.45):
    """Licking tongues of fire around base, with a pale hot core."""
    base = Vector(base)
    for i in range(n):
        a = 2 * math.pi * i / n
        hh = h * rng.uniform(0.7, 1.05)
        ph = rng.uniform(0, 6.28)

        def f(u, a=a, hh=hh, ph=ph):
            r = spread * math.sin(math.pi * min(1, u * 0.85 + 0.15)) * 0.9
            return base + Vector((math.cos(a + u * 1.3) * r + 0.1 * math.sin(ph + u * 5), math.sin(a + u * 1.3) * r, hh * u))
        q.tube(_curve(f, 9), [h * 0.13 * (1 - u) ** 0.8 * (0.6 + 1.2 * u) for u in (j / 8 for j in range(9))],
               color, sides=6, emit=e * 1.3)
    q.ball(h * 0.24, base + Vector((0, 0, h * 0.28)), "#fff0b0", scale=(1, 1, 1.5), emit=e * 2.2)


def _halo(q, g, e, c, R, orbs):
    q.ring(R, 0.1, c, GOLD, rot=(90, 0, 0), rough=0.25)
    q.ring(R * 0.86, 0.05, c, g["glow"], rot=(90, 0, 0), emit=e * 1.3)
    for i in range(orbs):
        a = 2 * math.pi * i / orbs + math.pi / 2
        p = Vector(c) + Vector((math.cos(a) * R, 0, math.sin(a) * R))
        q.ball(0.25, p, g["glow"], emit=e * 1.6)
        q.ring(0.31, 0.05, p, GOLD, rot=(90, 0, 0), seg=16, rough=0.25)


def _pyros(q, g, e, rng):
    h = _body(q, g, e)
    for s in (-1, 1):                                                       # tall curved horns, ringed with gold
        f = lambda u, s=s: (s * (0.65 + 1.25 * math.sin(u * 2.3)), -0.15 - 0.3 * u, 8.05 + 2.5 * u ** 1.15)
        q.tube(_curve(f), [0.36 * (1 - u) ** 0.75 for u in (i / 15 for i in range(16))], "#2a1712", rough=0.35)
        for u in (0.12, 0.28, 0.44):
            p = f(u)
            q.ball(0.36 * (1 - u) ** 0.75 + 0.05, p, GOLD, scale=(1, 1, 0.35), rough=0.3)
        _flame(q, (s * 1.9, -0.1, 6.5), 1.1, g["glow"], e, rng, n=5, spread=0.35)
    for i in range(5):
        x = -0.6 + i * 0.3
        q.blade((x, 0.55, 8.2), (x * 0.5, 0, 1), 0.9 - abs(x) * 0.5, 0.3, GOLD, rough=0.3)
    _flame(q, h + Vector((0, 0, 0.3)), 2.4, g["glow"], e, rng, n=9, spread=0.6)


def _maris(q, g, e, rng):
    h = _body(q, g, e, robe=False)
    q.lathe([(0, 1.3), (1.2, 1.0), (2.4, 0.95), (3.4, 1.1)], g["robe"], folds=8, depth=0.12, twist=1.1, rough=0.25)
    for i in range(3):                                                      # water spiralling up the whole body
        a0 = 2 * math.pi * i / 3
        f = lambda u, a0=a0: (math.cos(a0 + u * 7.5) * (2.5 - 1.15 * u), math.sin(a0 + u * 7.5) * (2.1 - 0.9 * u), 0.15 + 4.6 * u)
        rad = [0.36 * math.sin(math.pi * (0.12 + 0.86 * u)) for u in (j / 47 for j in range(48))]
        q.tube(_curve(f, 48), rad, "#2f8fe0", flat=0.55, rough=0.12)
        f2 = lambda u, f=f: (f(u)[0] * 1.07, f(u)[1] * 1.07, f(u)[2] + 0.3)
        q.tube(_curve(f2, 48), [r * 0.3 for r in rad], "#d8f6ff", sides=6, emit=e * 0.5)
    for i in range(12):                                                     # splash crown at the feet
        a = 2 * math.pi * i / 12
        q.tube([(math.cos(a) * 2.1, math.sin(a) * 1.9, 0), (math.cos(a) * 2.5, math.sin(a) * 2.3, 0.5),
                (math.cos(a + 0.2) * 2.6, math.sin(a + 0.2) * 2.4, 0.95)], [0.28, 0.17, 0.02], "#67c8f5", sides=6, rough=0.1)
    for i in range(7):                                                      # coral-fin crown
        x = -0.72 + i * 0.24
        q.blade((x, 0.1, 8.2), (x * 0.9, -0.1, 1), 1.35 - abs(x) * 0.8, 0.3, g["trim"], emit=e * 0.35)
    q.tube([(h.x, h.y + 0.1, 0.4), (h.x, h.y + 0.1, 10.0)], [0.11, 0.11], GOLD, sides=8, rough=0.25)   # trident
    q.ball(0.26, (h.x, h.y + 0.1, 9.9), g["glow"], emit=e * 1.4)
    for s in (-1, 0, 1):
        q.tube([(h.x, h.y + 0.1, 9.9), (h.x + s * 0.7, h.y + 0.1, 10.1), (h.x + s * 0.75, h.y + 0.1, 11.0)],
               [0.11, 0.12, 0.1], GOLD, sides=8, rough=0.25)
        q.blade((h.x + s * 0.75, h.y + 0.1, 10.9), (0, 0, 1), 1.0, 0.45, g["trim"], emit=e * 0.8)


def _terran(q, g, e, rng):
    h = _body(q, g, e, arms="#57534e")
    for s in (-1, 1):                                                       # ram horns: a full outward spiral
        f = lambda u, s=s: (s * (0.95 + 0.5 * u + math.cos(1.9 - u * 5.6) * (0.85 - 0.4 * u) + 0.2), -0.05 + 0.45 * u,
                            7.85 + math.sin(1.9 - u * 5.6) * (0.95 - 0.45 * u))
        q.tube(_curve(f, 26), [0.42 * (1 - u) ** 0.6 * (1 + 0.1 * (j % 2)) for j, u in enumerate(i / 25 for i in range(26))],
               "#d8cbb0", rough=0.7)
        for _ in range(7):
            q.rock(rng.uniform(0.4, 0.7), (s * rng.uniform(1.5, 2.3), rng.uniform(-0.5, 0.5), rng.uniform(6.2, 6.9)), "#6b6259", rng)
        for j in range(3):                                                  # amber crystals growing from the shoulders
            q.blade((s * (1.6 + j * 0.3), -0.1, 6.7), (s * (0.2 + j * 0.25), -0.15, 1), 1.3 - j * 0.25, 0.4, g["glow"], thick=0.18, emit=e * 0.7)
    for i in range(14):
        a = 2 * math.pi * i / 14
        q.rock(rng.uniform(0.3, 0.6), (math.cos(a) * 2.1, math.sin(a) * 1.8, 0.2), "#6b6259", rng)
    c = h + Vector((0, 0, 1.35))
    q.rock(1.15, c, "#5b534b", rng, 1.0)
    for i in range(6):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 1))).normalized()
        q.blade(c + d * 0.75, d, 0.75, 0.35, g["glow"], thick=0.14, emit=e, up=(0.3, 1, 0.2))


def _wing(q, s, e, rng):
    """One raised wing: an arm bone with three overlapping layers of feathers fanning from up to down."""
    bone = lambda u: Vector((s * (0.9 + 4.0 * u), -0.95 - 0.35 * math.sin(u * 3.1), 6.0 + 3.0 * math.sin(u * 1.75)))
    q.tube(_curve(bone, 12), [0.34 * (1 - 0.6 * i / 11) for i in range(12)], "#eef3f8", rough=0.5)
    for layer, (n, L, w, col) in enumerate(((15, 4.3, 0.62, "#f4f8fc"), (13, 2.7, 0.55, "#dbe7f2"), (11, 1.5, 0.48, "#f4f8fc"))):
        for i in range(n):
            u = (i + 0.5) / n
            ang = math.radians(-82 + 112 * u ** 1.4)                       # hanging near the body, sweeping up at the tip
            d = Vector((s * math.cos(ang), -0.05, math.sin(ang)))
            q.blade(bone(u) + Vector((0, 0.1 * layer, 0)), d, L * (0.62 + 0.5 * u) * rng.uniform(0.95, 1.05), w, col, rough=0.5, thick=0.05)


def _zephra(q, g, e, rng):
    h = _body(q, g, e)
    for s in (-1, 1):
        _wing(q, s, e, rng)
    _halo(q, g, e, (0, -0.55, 7.9), 1.75, 8)
    for i in range(3):                                                      # a little whirlwind in the raised hand
        q.ring(0.35 + i * 0.28, 0.06, h + Vector((0.05 * i, 0, 0.7 + i * 0.45)), g["glow"], rot=(10 - i * 8, 0, 0), seg=28, emit=e)
    f = lambda u: h + Vector((math.cos(u * 14) * (0.15 + 0.85 * u), math.sin(u * 14) * (0.15 + 0.85 * u), 0.35 + 1.7 * u))
    q.tube(_curve(f, 50), [0.09] * 50, "#f4fbff", sides=6, emit=e * 0.8)
    for s in (-1, 1):
        q.blade((s * 0.75, 0.2, 7.7), (s * 0.55, -0.7, 0.7), 1.3, 0.45, "#f4f8fc", rough=0.5)


def _bolt(q, p, d, n, step, r, col, e, rng):
    p, d, pts = Vector(p), Vector(d).normalized(), []
    side = d.cross(Vector((0, 1, 0))).normalized()
    for i in range(n + 1):
        pts.append(p + d * step * i + side * (0 if i in (0, n) else (1 if i % 2 else -1) * step * rng.uniform(0.3, 0.5)))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        f = 1 - i / n
        q.tube([a, b], [r * (0.3 + 0.7 * f), r * (0.3 + 0.7 * (f - 1 / n))], col, sides=4, smooth=False, emit=e)


def _voltus(q, g, e, rng):
    h = _body(q, g, e)
    _halo(q, g, e, (0, -0.6, 7.9), 2.0, 6)
    for i in range(9):                                                      # swept-back lightning crown
        x = -0.72 + i * 0.18
        q.blade((x, 0.35 - abs(x) * 0.5, 8.2), (x * 1.3, -0.35, 1), 1.5 - abs(x) * 0.9, 0.28, GOLD if i % 2 else g["glow"],
                rough=0.3, emit=0.0 if i % 2 else e * 0.9)
    _bolt(q, h + Vector((0, 0, -2.2)), (-0.06, 0, 1), 6, 0.95, 0.34, g["glow"], e * 1.8, rng)
    for s in (-1, 1):
        for j in range(3):
            _bolt(q, (s * 1.9, 0, 6.6), (s * (0.3 + j * 0.6), -0.3, 1.1 - j * 0.45), 4, 0.42, 0.08, g["glow"], e * 1.6, rng)
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.6
        _bolt(q, (math.cos(a) * 1.5, math.sin(a) * 1.2, 1.6), (math.cos(a), math.sin(a), -0.8), 4, 0.5, 0.08, g["glow"], e * 1.4, rng)


def _sylva(q, g, e, rng):
    bark, bark2 = "#5b3b22", "#744d2c"
    h = _body(q, g, e, robe=False, arms=bark)
    for i in range(9):                                                      # twisted trunks make the lower body
        a0 = 2 * math.pi * i / 9
        f = lambda u, a0=a0: (math.cos(a0 + u * 2.6) * (2.25 * (1 - u) ** 2.2 + 0.78), math.sin(a0 + u * 2.6) * (2.0 * (1 - u) ** 2.2 + 0.62), 0.05 + 4.2 * u)
        q.tube(_curve(f, 18), [0.2 + 0.24 * math.sin(math.pi * (0.1 + 0.85 * u)) for u in (j / 17 for j in range(18))],
               bark if i % 2 else bark2, sides=8, rough=0.9)
    for s in (-1, 1):                                                       # antler branches with leaf clusters
        main = lambda u, s=s: Vector((s * (0.5 + 1.7 * u ** 0.8), -0.15 - 0.2 * u, 8.1 + 2.5 * u))
        q.tube(_curve(main, 10), [0.24 * (1 - 0.8 * i / 9) for i in range(10)], bark2, sides=7, rough=0.9)
        for u, dx, dz in ((0.35, 1.0, 0.5), (0.6, -0.35, 1.2), (0.75, 1.0, 0.6), (1.0, 0.1, 0.5)):
            p = main(u)
            tip = p + Vector((s * dx, 0.1, dz))
            q.tube([p, (p + tip) / 2 + Vector((0, 0, -0.08)), tip], [0.13, 0.09, 0.04], bark2, sides=6, rough=0.9)
            for j in range(12):
                d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 1))).normalized()
                q.blade(tip, d, rng.uniform(0.45, 0.75), 0.34, "#3f9b4f" if j % 3 else g["trim"], up=(0.2, 1, 0.3), rough=0.6, thick=0.03)
    for s in (-1, 1):                                                       # leaf mantle over the shoulders
        for i in range(16):
            a = math.pi * i / 15
            q.blade((s * (1.3 + 0.5 * math.sin(a)), math.cos(a) * 0.75, 6.65), (s * 0.9, math.cos(a) * 0.8, -0.8), 1.15, 0.5,
                    "#2f7d3f" if i % 2 else "#57b866", up=(0, 0, 1), rough=0.6)
    for i in range(3):
        f = lambda u, i=i: h + Vector((math.cos(u * 6 + i * 2.1) * 0.28, math.sin(u * 6 + i * 2.1) * 0.28, -1.0 + 2.9 * u))
        q.tube(_curve(f, 18), [0.12] * 18, bark2, sides=6, rough=0.9)
    q.ball(0.5, h + Vector((0, 0, 2.3)), g["glow"], emit=e * 1.5)
    for i in range(10):
        a = 2 * math.pi * i / 10
        q.blade(h + Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 1.75)), (math.cos(a), math.sin(a), 0.8), 0.95, 0.4, "#57b866", up=(0, 0, 1), rough=0.6)


def _solarn(q, g, e, rng):
    h = _body(q, g, e)
    c = Vector((0, -0.95, 7.7))                                             # the sun disk behind the head
    q.ring(2.3, 0.2, c, GOLD, rot=(90, 0, 0), rough=0.22)
    q.ring(1.95, 0.08, c, g["glow"], rot=(90, 0, 0), emit=e * 1.4)
    q.ring(1.6, 0.1, c, GOLD, rot=(90, 0, 0), rough=0.22)
    for i in range(24):
        a = 2 * math.pi * i / 24
        d = Vector((math.cos(a), 0, math.sin(a)))
        long = i % 2 == 0
        q.blade(c + d * 2.35, d, 1.5 if long else 0.85, 0.42 if long else 0.34, GOLD if long else g["glow"], rough=0.25,
                thick=0.09, emit=0.0 if long else e * 0.9)
        q.tube([c + d * 1.62, c + d * 1.9], [0.05, 0.05], GOLD, sides=5, rough=0.25)
    b = q.bm("#7f1d1d", rough=0.65, smooth=True)                            # long pleated cape
    rows = []
    for i in range(14):
        u = i / 13
        row = []
        for j in range(49):
            v = j / 48 * 2 - 1
            row.append(b.verts.new(q._p((v * (1.6 + 1.3 * u), -0.85 - 0.95 * u - 0.16 * (0.3 + u) * math.cos(v * 22)
                                         + 0.45 * v * v, 6.4 - 6.3 * u))))
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(48):
            b.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
    for s in (-1, 1):
        q.ball(0.34, (s * 1.35, 0.55, 6.5), GOLD, rough=0.25)
    q.box((1.75, 1.6, 0.42), (0, 0, 8.35), GOLD, rough=0.22)                # crown
    for i in range(12):
        a = 2 * math.pi * i / 12
        x, y = max(-0.8, min(0.8, math.cos(a) * 1.1)), max(-0.72, min(0.72, math.sin(a) * 1.0))
        q.blade((x, y, 8.5), (x * 0.25, y * 0.25, 1), 1.05 if i % 3 == 0 else 0.7, 0.36, GOLD, up=(-y, x, 0.01), rough=0.22)
    q.ball(0.2, (0, 0.85, 8.38), g["glow"], emit=e * 1.5)
    q.tube([(h.x, h.y + 0.1, 0.3), (h.x, h.y + 0.1, 9.7)], [0.12, 0.12], GOLD, sides=8, rough=0.22)     # sun staff
    top = Vector((h.x, h.y + 0.1, 10.3))
    q.ball(0.42, top, g["glow"], emit=e * 1.8)
    q.ring(0.68, 0.08, top, GOLD, rot=(90, 0, 0), seg=28, rough=0.22)
    for i in range(8):
        a = 2 * math.pi * i / 8
        d = Vector((math.cos(a), 0, math.sin(a)))
        q.blade(top + d * 0.72, d, 0.5, 0.22, GOLD, rough=0.22)


_SHAPES = dict(pyros=_pyros, maris=_maris, terran=_terran, zephra=_zephra, voltus=_voltus, sylva=_sylva, solarn=_solarn)


def god(k, name, lit=1.0):
    g, e, rng = GODS[name], 1.6 * lit, random.Random(name)
    _pedestal(k, g, e, rng)
    q = Sculpt(k, 1.2 if name == "solarn" else 1.0)
    _SHAPES[name](q, g, e, rng)
    q.finish()
