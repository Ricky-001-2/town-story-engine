"""pizza_shop: inside Big Sal's pizza shop (saved set; metadata in pizza_shop.json).

Built for "the last slice" (2026-12-22). Warm yellow walls with a green-white-red stripe, red-and-white checker
floor. Behind the actors (-y): the counter (x -7..7, front face at y -4.2, top z 3.6) with a pizza on it, the
back wall (y -11) with three long shelves and a BIG SAL'S sign. Screen-right: the brick pizza oven with its glowing
mouth (x 11, y -7). Screen-left: the front door on the left wall (x -15, y 2) and more shelves.

Look overrides:
  "pigeons": true|false   grey pigeons sitting on every shelf (default true). false = the shelves are empty.
Indoor: every wall and the ceiling are cutaways.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway


def build(rng, lk):
    import bpy
    X0, X1, Y0, Y1, H = -15.0, 15.0, -11.0, 10.0, 11.0
    pigeons = lk.get("pigeons", True)
    red, white = mat("ps_red", "#d23b33", 0.5), mat("ps_white", "#f4efe6", 0.5)
    F = Batch("ps_floor")
    for i in range(-14, 14):
        for j in range(-10, 9):
            F.box((i * 2.0 + 1.0, j * 2.0 + 1.0, -0.05), (2.0, 2.0, 0.1), red if (i + j) % 2 else white)
    F.build()
    plane("ps_outer", -200, -200, 200, 200, -0.12, mat("ps_out", "#8a8f99", 0.9))

    wall, low = mat("ps_wall", "#f6d98b", 0.8), mat("ps_low", "#7a4a2a", 0.6)
    grn, wht2, red2 = mat("ps_g", "#2f9e4f", 0.5), mat("ps_w", "#ffffff", 0.5), mat("ps_r", "#d23b33", 0.5)
    shelf = mat("ps_shelf", "#8b5a2b", 0.6)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.8), (size[0], size[1], 3.6), low)
        B.box((cx, cy, 3.6 + (H - 3.6) / 2), (size[0], size[1], H - 3.6), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        for k, m in enumerate((grn, wht2, red2)):
            B.box((0, Y0 + 0.3, 3.75 + k * 0.4), (X1 - X0, 0.12, 0.4), m)
        for z in (5.6, 7.6, 9.6):                                            # three long shelves
            B.box((-1.0, Y0 + 0.9, z), (24.0, 1.4, 0.25), shelf)

    def left(B):
        for k, m in enumerate((grn, wht2, red2)):
            B.box((X0 + 0.3, (Y0 + Y1) / 2, 3.75 + k * 0.4), (0.12, Y1 - Y0, 0.4), m)
        B.box((X0 + 0.1, 2.0, 3.6), (0.4, 4.4, 7.4), mat("ps_doorframe", "#5b3a1e", 0.6))     # front door
        B.box((X0 + 0.3, 2.0, 3.5), (0.2, 3.6, 7.0), mat("ps_door", "#2f9e4f", 0.55))
        B.box((X0 + 0.42, 2.0, 4.8), (0.06, 2.2, 2.6), emit_mat("ps_doorglass", "#cfeaff", 1.2))
        B.box((X0 + 0.5, 0.7, 3.4), (0.3, 0.3, 0.3), mat("ps_knob", "#f2c230", 0.3))
        for z in (5.6, 7.6, 9.6):
            B.box((X0 + 0.9, -6.5, z), (1.4, 7.0, 0.25), shelf)

    def right(B):
        for k, m in enumerate((grn, wht2, red2)):
            B.box((X1 - 0.3, (Y0 + Y1) / 2, 3.75 + k * 0.4), (0.12, Y1 - Y0, 0.4), m)
        for z in (5.6, 7.6, 9.6):
            B.box((X1 - 0.9, 2.5, z), (1.4, 7.0, 0.25), shelf)

    wall_group("ps_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("ps_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("ps_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0 + 2.6, 0, 0), (1, 0, 0), left)
    wall_group("ps_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1 - 2.6, 0, 0), (-1, 0, 0), right)
    K.text("BIG SAL'S", (-1.0, Y0 + 0.5, 10.55), 1.3, "#d23b33", emit=0.2)

    # the counter
    C = Batch("ps_counter")
    C.box((0.0, -6.0, 1.7), (14.0, 3.6, 3.4), mat("ps_ctr", "#2f9e4f", 0.5))
    C.box((0.0, -6.0, 3.5), (14.6, 4.0, 0.3), mat("ps_ctrtop", "#efe9dc", 0.3))
    C.box((0.0, -4.15, 1.7), (14.0, 0.1, 0.5), mat("ps_ctrband", "#f4efe6", 0.5))
    C.box((-4.5, -6.0, 4.15), (1.6, 1.2, 1.0), mat("ps_reg", "#374151", 0.4))                # register
    C.box((-4.5, -6.6, 4.9), (1.4, 0.2, 0.7), emit_mat("ps_regscr", "#86efac", 0.8))
    crust, cheese, pep = mat("ps_crust", "#d99145", 0.6), mat("ps_cheese", "#fcd34d", 0.5), mat("ps_pep", "#b91c1c", 0.5)
    C.cone((3.0, -6.0, 3.65), 1.6, 1.6, 0.15, crust, sides=24)                                # pizza on the counter
    C.cone((3.0, -6.0, 3.72), 1.4, 1.4, 0.12, cheese, sides=24)
    for (dx, dy) in ((0.6, 0.3), (-0.5, 0.5), (0.1, -0.7), (-0.7, -0.3), (0.8, -0.5)):
        C.cone((3.0 + dx, -6.0 + dy, 3.8), 0.25, 0.25, 0.06, pep, sides=10)
    C.build()

    # the brick oven (screen-right)
    brick = S._brick_mat("ps_brick", "#b4553f", "#9e4a36", "#e8d9cf", scale=1.3)
    O = Batch("ps_oven")
    O.box((11.0, -7.0, 2.0), (7.0, 6.0, 4.0), brick)
    O.cone((11.0, -7.0, 4.0), 3.4, 1.2, 4.0, brick, sides=12)
    O.box((11.0, -7.0, 9.0), (1.2, 1.2, 6.0), brick)                                          # chimney
    O.box((11.0, -3.95, 2.6), (3.2, 0.12, 2.0), emit_mat("ps_fire", "#ff8a1e", 4.0))
    O.box((11.0, -3.9, 3.8), (3.8, 0.2, 0.4), mat("ps_arch", "#5b3a1e", 0.6))
    O.build()
    L = bpy.data.lights.new("ps_ovenglow", "POINT")
    L.energy = 260.0
    L.color = (1.0, 0.55, 0.2)
    ob = bpy.data.objects.new("ps_ovenglow", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (11.0, -2.5, 2.8)

    # pigeons on every shelf
    if pigeons:
        spots = []
        for z in (5.6, 7.6, 9.6):
            for k in range(14):
                spots.append((-12.0 + k * 1.7 + rng.uniform(-0.2, 0.2), Y0 + 0.9, z + 0.13, rng.uniform(-25, 25)))
            for k in range(4):
                spots.append((X0 + 0.9, -9.3 + k * 1.75, z + 0.13, 90 + rng.uniform(-25, 25)))
                spots.append((X1 - 0.9, -0.3 + k * 1.75, z + 0.13, -90 + rng.uniform(-25, 25)))
        for (x, y, z, yaw) in spots:
            K.turkey((x, y, z), yaw=yaw, scale=0.33, style="pigeon")

    Cl = Batch("ps_ceiling")
    Cl.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("ps_ceil", "#efe2c4", 0.8))
    cutaway(Cl.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -2.0, H - 0.4), (10.0, 10.0), 700.0, "#fff4e0", shadow=True, square=True)
    S.point((0, 5.0, 7.0), "#ffffff", 140.0, 1.0)
