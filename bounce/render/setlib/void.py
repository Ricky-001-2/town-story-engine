"""void: the empty world after the old door took everything (saved set; metadata in void.json). Night by default.

A flat, endless, pale-violet ground under a dark sky. Faint dark outlines on the ground mark where the houses and
the street used to be (foundations, a kerb line, a few lonely lamp-post stumps). Nothing else: no people, no props.
Actors stand around the origin; the camera comes from +y. Built for "the two doors" path B (2026-12-27).
"""
import maze_kit as M
from sets import Batch, plane, mat


def build(rng, lk):
    ground = mat("vd_ground", lk.get("ground", "#8d86a8"), 0.95)
    line = mat("vd_line", "#46405f", 0.95)
    stump = mat("vd_stump", "#4b4763", 0.8)
    plane("vd_floor", -900, -900, 900, 900, 0.0, ground)
    B = Batch("vd_marks")
    for x0 in (-44, -22, 0, 22, 44):                      # house foundations behind the stage, in a row
        y0 = -24.0 + rng.uniform(-1.5, 1.5)
        w, d = rng.uniform(11, 14), rng.uniform(9, 12)
        for (cx, cy, sx, sy) in ((x0, y0 - d / 2, w, 0.7), (x0, y0 + d / 2, w, 0.7),
                                 (x0 - w / 2, y0, 0.7, d), (x0 + w / 2, y0, 0.7, d)):
            B.box((cx, cy, 0.03), (sx, sy, 0.06), line)
    for y in (-12.0, 12.0):                               # where the kerbs were
        B.box((0, y, 0.03), (300, 0.3, 0.06), line)
    for x in (-30, -10, 10, 30):                          # lamp-post stumps
        B.box((x, -11.0, 0.3), (0.5, 0.5, 0.6), stump)
    B.build()
    if lk.get("name") in ("night", "hall_night") or lk.get("night"):
        M.fill_lights([(-7, 10, 9, 1800), (7, 10, 9, 1800), (0, 3, 11, 600), (0, 16, 6, 2200), (-10, 0, 7, 700), (10, 0, 7, 700)],
                      color=(0.85, 0.8, 1.0))
