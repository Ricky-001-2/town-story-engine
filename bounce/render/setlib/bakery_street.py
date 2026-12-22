"""bakery_street: a sunny town shopping street with the bakery (saved set; metadata in bakery_street.json).

Behind the actors (-y) a row of shop fronts stands right at the back of a wide sidewalk (facades at y = -7):
red-brick shops left and right, and in the middle (x -9..9) the cream-coloured BAKERY with a pink-and-white
striped awning, a big BAKERY sign and a warm-lit display window full of bread and cakes. A wooden bench stands in
front of the bakery window (seat "bench": (0, -4.4), facing the camera). Toward the camera (+y): the curb, a road
with a yellow centre line, a far sidewalk, lawns, trees and houses (reverse shots look this way).
Built for "everyone gets a watch" (2026-12-20). Also works as "the town" for street scenes.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, plane, mat, emit_mat


def _shop(B, x0, x1, h, wall, trim, glass, awning, awning2, rng, door_left=True):
    """One shop front between x0 and x1, facade plane at y = -7 (front face), body behind it."""
    yf = -7.0
    w = x1 - x0
    B.box(((x0 + x1) / 2, yf - 6.0, h / 2), (w, 12.0, h), wall)
    B.box(((x0 + x1) / 2, yf + 0.15, h + 0.3), (w + 0.2, 0.9, 0.6), trim)            # cornice
    B.box(((x0 + x1) / 2, yf + 0.1, 8.2), (w, 0.4, 0.4), trim)                       # floor line
    # shop window + door on the ground floor
    dx = x0 + 2.2 if door_left else x1 - 2.2
    wx0, wx1 = (x0 + 4.0, x1 - 1.2) if door_left else (x0 + 1.2, x1 - 4.0)
    B.box(((wx0 + wx1) / 2, yf + 0.06, 3.6), (wx1 - wx0 + 0.5, 0.2, 4.8), trim)
    B.box(((wx0 + wx1) / 2, yf + 0.18, 3.6), (wx1 - wx0, 0.1, 4.2), glass)
    B.box((dx, yf + 0.06, 3.1), (2.6, 0.2, 6.2), trim)
    B.box((dx, yf + 0.16, 3.0), (2.0, 0.12, 5.8), mat("bs_door_%d" % int(x0), "#6b3f22", 0.6))
    # awning stripes over the window
    n = max(2, int((wx1 - wx0) / 1.0))
    sw = (wx1 - wx0 + 1.0) / n
    for k in range(n):
        B.box((wx0 - 0.5 + sw * (k + 0.5), yf + 1.1, 6.6), (sw, 2.2, 0.22), awning if k % 2 else awning2)
    # upstairs windows
    for k in range(max(1, int(w / 4.5))):
        x = x0 + (k + 0.5) * w / max(1, int(w / 4.5))
        B.box((x, yf + 0.06, 11.0), (2.6, 0.2, 3.2), trim)
        B.box((x, yf + 0.16, 11.0), (2.1, 0.1, 2.7), glass)


def build(rng, lk):
    lawn = S.grass_mat("bs_lawn")
    concrete = S.concrete_mat("bs_concrete")
    asphalt = S.asphalt_mat("bs_asphalt")
    plane("bs_lawn", -900, -900, 900, 900, 0.0, lawn)
    yellow, white = mat("bs_yline", "#f2c230", 0.6), mat("bs_white", "#f6f6f4", 0.55)
    G = Batch("bs_ground")
    G.box((0, -1.0, 0.08), (900.0, 13.0, 0.16), concrete)                     # sidewalk y -7.5 .. 5.5
    for k in range(-60, 61):
        G.box((k * 6.0, -1.0, 0.165), (0.12, 13.0, 0.01), mat("bs_joint", "#a9a5b0", 0.9))
    G.box((0, 5.7, 0.12), (900.0, 0.5, 0.24), mat("bs_curb", "#e2dfe6", 0.8))
    G.box((0, 14.0, 0.03), (900.0, 16.0, 0.06), asphalt)                      # road y 6 .. 22
    for k in range(-40, 41):
        G.box((k * 9.0, 14.0, 0.07), (4.0, 0.3, 0.02), yellow)
    G.box((0, 24.0, 0.08), (900.0, 4.0, 0.16), concrete)                      # far sidewalk
    G.build()

    brick = S._brick_mat("bs_brick", "#c4523f", "#b14634", "#efe2da", scale=1.4)
    brick2 = S._brick_mat("bs_brick2", "#9a5b45", "#8a4f3b", "#e8ddd4", scale=1.4)
    trim = mat("bs_trim", "#ffffff", 0.5)
    glass = emit_mat("bs_glass", "#bfe3ff", 0.9)
    B = Batch("bs_shops")
    awn = (("#16a34a", "#f6f6f4"), ("#2563eb", "#f6f6f4"), ("#f59e0b", "#f6f6f4"), ("#7c3aed", "#f6f6f4"))
    xs = [(-75, -57), (-57, -41), (-41, -25), (-25, -9), (9, 25), (25, 41), (41, 57), (57, 75)]
    for i, (x0, x1) in enumerate(xs):
        a, b = awn[i % 4]
        _shop(B, x0, x1, 15.0 + (i % 3) * 2.0, brick if i % 2 else brick2, trim, glass,
              mat("bs_awn_%d" % i, a, 0.6), mat("bs_awnw_%d" % i, b, 0.6), rng, door_left=bool(i % 2))
    B.build()

    # the bakery (x -9 .. 9)
    P = Batch("bs_bakery")
    cream, choc = mat("bs_cream", "#fff1d6", 0.8), mat("bs_choc", "#7c4a24", 0.6)
    pizza = bool(lk.get("pizza"))                     # Big Sal's pizza shop instead of the bakery
    pink, pwhite = mat("bs_pink", "#dc2626" if pizza else "#f472b6", 0.6), mat("bs_pwhite", "#ffffff", 0.6)
    yf, h = -7.0, 16.0
    P.box((0, yf - 6.0, h / 2), (18.0, 12.0, h), cream)
    P.box((0, yf + 0.15, h + 0.3), (18.4, 0.9, 0.6), choc)
    P.box((0, yf + 0.1, 8.6), (18.0, 0.4, 0.4), choc)
    # big display window (x -7.5 .. 3.5) with a warm-lit inside; door at x 6
    P.box((-2.0, yf + 0.05, 3.7), (11.6, 0.2, 5.4), choc)
    P.box((-2.0, yf + 0.16, 3.7), (11.0, 0.08, 4.8), emit_mat("bs_bake_glass", "#ffe7b8", 0.55, alpha=0.35))
    P.box((-2.0, yf - 0.9, 1.35), (11.0, 1.6, 0.25), choc)                        # display shelf
    P.box((-2.0, yf - 1.4, 3.7), (11.0, 0.2, 4.8), emit_mat("bs_bake_back", "#fff4dc", 0.6))
    loaf, crust = mat("bs_loaf", "#d99145", 0.6), mat("bs_crust", "#b8732f", 0.7)
    for k in range(5):                                                              # bread loaves
        P.box((-6.6 + k * 1.6, yf - 0.9, 1.75), (1.2, 0.8, 0.55), loaf if k % 2 else crust)
    cake_c = (("#fbcfe8", "#f472b6"), ("#fef3c7", "#f59e0b"), ("#e0f2fe", "#60a5fa"))
    for k, (c1, c2) in enumerate(cake_c):                                          # cakes on stands
        x = -5.5 + k * 3.6
        P.box((x, yf - 0.9, 2.2), (0.25, 0.25, 0.9), choc)
        P.box((x, yf - 0.9, 2.95), (1.7, 1.2, 0.8), mat("bs_cake%d" % k, c1, 0.6))
        P.box((x, yf - 0.9, 3.45), (1.75, 1.25, 0.2), mat("bs_icing%d" % k, c2, 0.5))
    P.box((6.0, yf + 0.06, 3.1), (2.8, 0.2, 6.2), choc)                             # door
    P.box((6.0, yf + 0.16, 3.0), (2.2, 0.12, 5.8), mat("bs_bdoor", "#f9a8d4", 0.6))
    P.box((6.0, yf + 0.25, 4.2), (1.4, 0.06, 1.6), emit_mat("bs_bdoor_glass", "#ffe7b8", 0.5))
    for k in range(12):                                                              # striped awning
        P.box((-8.25 + k * 1.5, yf + 1.4, 7.0), (1.5, 2.8, 0.25), pink if k % 2 else pwhite)
    P.box((0, yf + 0.3, 11.6), (14.0, 0.5, 3.4), choc)                              # sign board
    for k in range(2):                                                               # upstairs windows
        x = -4.5 + k * 9.0
        P.box((x, yf + 0.06, 14.2), (3.0, 0.2, 2.2), pwhite)
        P.box((x, yf + 0.16, 14.2), (2.5, 0.1, 1.8), glass)
    P.build()
    K.text("BIG SAL'S PIZZA" if pizza else "BAKERY", (0, yf + 0.6, 11.0), 1.5 if pizza else 2.4, "#fde68a", emit=0.6)
    # bakery light spill
    try:
        import bpy
        L = bpy.data.lights.new("bs_bakery_light", "POINT")
        L.energy = 300.0
        L.color = (1.0, 0.85, 0.6)
        ob = bpy.data.objects.new("bs_bakery_light", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (-2.0, yf - 0.6, 5.5)
    except Exception:
        pass

    # street furniture: the bench in front of the bakery, lamps, bins, planters
    # a simple wooden bench, built here so the seat is exactly where "bench" sits people (seat top z 1.6,
    # centre (0, -4.4)); the backrest is behind them (-y), so it never covers anyone
    Bn = Batch("bs_bench")
    wood, iron = mat("bs_bench_wood", "#8b5a2b", 0.7), mat("bs_bench_iron", "#1f2937", 0.4)
    for k in range(3):                                                         # seat slats
        Bn.box((0.0, -4.0 - k * 0.45, 1.45), (6.4, 0.38, 0.2), wood)
    for k in range(2):                                                         # backrest slats
        Bn.box((0.0, -5.35, 2.3 + k * 0.6), (6.4, 0.18, 0.42), wood)
    for x in (-2.9, 2.9):
        Bn.box((x, -4.45, 0.75), (0.25, 1.3, 1.5), iron)                       # legs / arm ends
        Bn.box((x, -5.35, 2.0), (0.22, 0.22, 2.0), iron)
    Bn.build()
    for x in (-30.0, 30.0, -62.0, 62.0):
        K.place("lamp", (x, 5.0, 0.18), yaw=180, scale=0.9, occ=True)
    K.place("bin", (12.0, -5.6, 0.16), occ=True)
    F = Batch("bs_planters")
    pl, fl = mat("bs_planter", "#6b4a2f", 0.8), mat("bs_flower", "#f472b6", 0.6)
    fl2 = mat("bs_flower2", "#facc15", 0.6)
    for x in (-11.0, 9.8, -26.0, 26.0):
        F.box((x, -6.2, 0.6), (2.4, 1.0, 1.0), pl)
        for j in range(4):
            F.box((x - 0.9 + j * 0.6, -6.2, 1.3), (0.45, 0.45, 0.45), fl if j % 2 else fl2)
    F.build()

    # near side (+y): trees and houses (reverse shots)
    T = Batch("bs_trees")
    leaf, leaf2 = K.mat("bs_leaf", "#3fa548", 0.8), K.mat("bs_leaf2", "#5cc24a", 0.8)
    trunk = K.mat("bs_trunk", "#7a4a2c", 0.9)
    for x in (-100.0, -78.0, -56.0, -36.0, -14.0, 14.0, 38.0, 58.0, 80.0, 102.0):
        K._round_tree(T, x + rng.uniform(-3, 3), 30.0 + rng.uniform(-1, 2), rng.uniform(1.1, 1.5),
                      rng.choice((leaf, leaf2)), trunk, rng)
    for i in range(120):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(130, 320)
        K._round_tree(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(1.8, 3.0), rng.choice((leaf, leaf2)), trunk,
                      rng)
    T.build()
    for i, x in enumerate((-130.0, -75.0, -20.0, 35.0, 90.0, 145.0)):
        K.place(K.M["houses"][i % 3], (x, 82.0, 0), yaw=180, scale=1.0)
