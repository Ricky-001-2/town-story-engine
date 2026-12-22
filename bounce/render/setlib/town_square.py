"""town_square: snowy town square with the giant NAUGHTY LIST board (saved set; metadata in town_square.json).

The board stands behind the actors (y -11, face toward +y, names from z 4 to 12), a big Christmas tree on screen-left,
a snowman on screen-right, a row of shops with lit windows behind (y -32), lamps and snowy pines all around.

Look overrides (per beat, "look": {...}):
    names: list of names on the board, top first (default MAX, JAX, KAI, DEX, BEN, IVY). The first one is drawn
           bigger and red when it is "MAX" (the narrator), so a close shot reads "my name at the very top".
    header: the board's title (default "NAUGHTY LIST"); numbered: false drops the "1." numbers;
    big: true draws the first line big and red whatever it says.
    base: "night" (sets.look_for) lights the square at night: lamps glow, warm fills keep faces readable.
    party: true hangs extra light strings and coloured spotlights over the square (a winter party).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane

NAMES = ["MAX", "JAX", "KAI", "DEX", "BEN", "IVY"]


def board(names, Y=-11.0, X=0.0, header="NAUGHTY LIST", numbered=True, big_first=False):
    wood, dark = mat("nb_wood", "#7a4a2c", 0.6), mat("nb_post", "#5b3520", 0.6)
    paper = mat("nb_paper", "#fbf3dc", 0.8)
    red, green = mat("nb_red", "#c81e1e", 0.5), mat("nb_green", "#1f6b45", 0.5)
    snow = mat("snowcap", "#f7fbff", 0.5)
    B = Batch("naughty_board")
    W, Z0, Z1 = 13.0, 2.6, 14.6
    for sx in (-1, 1):
        B.box((X + sx * (W / 2 + 0.4), Y, Z1 / 2 + 0.3), (0.9, 0.9, Z1 + 0.6), dark)
    B.box((X, Y - 0.25, (Z0 + Z1) / 2), (W + 0.4, 0.4, Z1 - Z0 + 0.4), wood)
    B.box((X, Y, (Z0 + Z1) / 2), (W - 0.4, 0.15, Z1 - Z0 - 0.4), paper)
    B.box((X, Y + 0.02, Z1 - 1.25), (W - 0.4, 0.15, 2.1), red)                       # header band
    B.box((X, Y - 0.1, Z1 + 0.55), (W + 2.4, 1.2, 0.7), wood)                        # little roof
    B.box((X, Y - 0.1, Z1 + 1.0), (W + 2.6, 1.4, 0.4), snow)
    for k in range(14):                                                               # holly trim along the base
        B.box((X - W / 2 + 0.5 + k * (W - 1) / 13, Y + 0.12, Z0 + 0.25), (0.7, 0.2, 0.45), green if k % 3 else red)
    B.build()
    K.text(header, (X, Y + 0.2, Z1 - 1.25), 1.45 if len(header) <= 14 else 1.45 * 14 / len(header), "#ffffff", emit=0.4)
    z = Z1 - 3.4
    for i, n in enumerate(names[:6]):
        big = i == 0 and (n == "MAX" or big_first)
        sz = 1.55 if big else 1.0
        K.text("%d. %s" % (i + 1, n) if numbered else n, (X, Y + 0.2, z), sz, "#c81e1e" if big else "#1f2937", emit=0.3 if big else 0.0)
        z -= 2.0 if big else 1.45


def build(rng, lk):
    snow = _noise_mat("snow", "#eef4ff", "#ffffff", scale=10.0, rough=0.55, bump=0.25, detail=5)
    plane("snow", -900, -900, 900, 900, 0.0, snow)
    path = _noise_mat("snow_path", "#c9d6ea", "#dbe5f3", scale=30.0, rough=0.7, bump=0.15)
    stone = _noise_mat("sq_stone", "#b9c3d1", "#a7b2c2", scale=8.0, rough=0.8, bump=0.2)
    G = Batch("sq_ground")
    G.box((0, -2.0, 0.04), (60.0, 26.0, 0.08), stone)
    G.box((0, 14.0, 0.04), (200.0, 8.0, 0.08), path)
    G.build()
    board(lk.get("names", NAMES), header=lk.get("header", "NAUGHTY LIST"), numbered=lk.get("numbered", True),
          big_first=bool(lk.get("big")))
    night = lk.get("name") == "night"
    if lk.get("party"):                                                              # extra party light strings
        P = Batch("sq_party")
        for row, (y, zt, sag) in enumerate(((-6.0, 13.0, 3.0), (2.0, 12.0, 2.5))):
            for k in range(44):
                t = k / 43.0
                P.box((-24 + 48 * t, y, zt - sag * math.sin(math.pi * t)), (0.4, 0.4, 0.5),
                      emit_mat("pbulb%d" % ((k + row) % 5), ("#ff4d4d", "#4dff88", "#ffd84d", "#4db8ff", "#ff6bf0")[(k + row) % 5], 6.0))
        P.build()
    try:
        import bpy
        lights = []
        if night:                                                                    # warm lamp pools + front fill
            lights += [(x, y, 7.5, 700.0, (1.0, 0.85, 0.6), 1.5, True) for x, y in ((-11.0, -13.0), (11.0, -13.0))]
            lights += [(x, y, z, e, (0.9, 0.88, 1.0), 6.0, False) for (x, y, z, e) in
                       ((-7.0, 12.0, 7.0, 1500.0), (7.0, 12.0, 7.0, 1500.0), (0.0, 4.0, 9.0, 800.0), (0.0, -6.0, 8.0, 900.0))]
        if lk.get("party"):
            lights += [(x, -2.0, 12.0, 900.0, c, 2.0, False) for x, c in
                       ((-12.0, (1.0, 0.3, 0.6)), (0.0, (0.3, 0.6, 1.0)), (12.0, (0.5, 1.0, 0.4)))]
        for (x, y, z, e, c, soft, shadow) in lights:
            L = bpy.data.lights.new("sq_light", "POINT")
            L.energy, L.color, L.shadow_soft_size, L.use_shadow = e, c, soft, shadow
            ob = bpy.data.objects.new("sq_light", L)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = (x, y, z)
    except ImportError:
        pass
    # shops behind the square
    glow = emit_mat("sq_window", "#ffd27a", 2.2)
    snowcap = mat("snowcap", "#f7fbff", 0.5)
    cols = ("#c0392b", "#2e86de", "#27ae60", "#f39c12", "#8e44ad", "#16a085", "#d35400")
    B = Batch("sq_shops")
    x = -64.0
    i = 0
    while x < 64.0:
        w = rng.uniform(10, 15)
        h = rng.uniform(10, 17)
        c = mat("sq_shop%d" % (i % len(cols)), cols[i % len(cols)], 0.7)
        B.box((x + w / 2, -38.0, h / 2), (w - 0.6, 10, h), c)
        B.box((x + w / 2, -38.0, h + 0.4), (w, 10.6, 0.8), snowcap)
        for wx in (x + w * 0.3, x + w * 0.7):
            B.box((wx, -32.9, h * 0.62), (2.2, 0.2, 2.4), glow)
        B.box((x + w / 2, -32.9, 2.2), (2.6, 0.2, 4.4), mat("sq_door", "#5b3520", 0.6))
        x += w
        i += 1
    for k in range(60):                                                              # string lights over the square
        t = k / 59.0
        lx = -30 + 60 * t
        B.box((lx, -20.0, 15.0 - 2.5 * math.sin(math.pi * t)), (0.35, 0.35, 0.45),
              emit_mat("bulb%d" % (k % 4), ("#ff4d4d", "#4dff88", "#ffd84d", "#4db8ff")[k % 4], 5.0))
    B.build()
    K.place("16638069675", (-19.0, -12.0, 0.0), yaw=0, scale=0.8)                    # big decorated tree
    K.place("112611696733811", (-15.0, -7.0, 0.0), yaw=20, scale=0.55, occ=True)     # presents
    K.place("11901972106", (17.0, -8.0, 0.0), yaw=-20, scale=0.8, occ=True)          # snowman
    for x in (-26.0, 26.0):
        K.place("lamp", (x, 5.5, 0.05), yaw=180, scale=0.9, occ=True)
    for x in (-11.0, 11.0):
        K.place("lamp", (x, -14.0, 0.05), yaw=0, scale=0.9, occ=True)
    for i in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(50, 150)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y > 0 and abs(x) < 26 + 0.3 * y:
            continue
        if -48 < y < -28:
            continue
        K.place("2620742046", (x, y, 0.0), yaw=rng.uniform(0, 360), scale=rng.uniform(0.35, 0.6), shadows=r < 70,
                occ=r < 80)
