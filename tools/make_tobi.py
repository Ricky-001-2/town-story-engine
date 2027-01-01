"""Build "tobi" (The Eighth God: the boy with nothing) without a Roblox install.

Kai's body, face and yellow hoodie, with big anime-style spiky hair built from code.

    python tools/make_tobi.py            -> assets/avatars_classic/tobi/ + avatars_classic/tobi.json
"""
import json
import math
import os
import random
import shutil

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME, BASE = "tobi", "kai"
ROOTS, TIPS = (20, 17, 24), (78, 62, 84)              # near-black at the scalp, lighter plum-brown tips
SIDES = 6


def hair_mesh():
    """Head-local studs (head centre 0, top +0.6, -z = front): a scalp cap plus curved, tapering spikes."""
    rng = random.Random(8)
    V, UV, F = [], [], []

    def grid(rows, us):
        """Skin consecutive rings of points; us = texture position (0 root .. 1 tip) per ring."""
        o, n = len(V), len(rows[0])
        for r, u in zip(rows, us):
            V.extend([tuple(p) for p in r])
            UV.extend([(0.02 + 0.96 * u, 0.5)] * n)
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b = o + i * n + j, o + i * n + (j + 1) % n
                F.append([a, b, b + n])
                F.append([a, b + n, a + n])

    def scalp(az, el, k=1.0):                          # az 0 = front, 180 = back; el 90 = crown
        a, e = math.radians(az), math.radians(el)
        return np.array([math.sin(a) * math.cos(e) * 0.70, 0.04 + math.sin(e) * 0.68, -math.cos(a) * math.cos(e) * 0.70]) * k

    rows = []                                          # cap: hairline high at the front, low at the back
    for i in range(9):
        row = []
        for j in range(28):
            az = 360 * j / 28
            low = -32 + 76 * (0.5 + 0.5 * math.cos(math.radians(az))) ** 1.5
            row.append(scalp(az, low + (90 - low) * i / 8))
        rows.append(row)
    grid(rows, [0.0] * 9)

    def spike(az, el, length, width, lift, sweep):
        """Grows out of the scalp, then bends up (lift) and sideways (sweep)."""
        p = scalp(az, el, 0.93)
        d = scalp(az, el)
        d = d / np.linalg.norm(d)
        side = np.array([math.cos(math.radians(az)), 0, math.sin(math.radians(az))])
        pts, rad, n = [], [], 7
        for i in range(n):
            u = i / (n - 1)
            pts.append(p + d * length * u + np.array([0, 1, 0]) * lift * u * u + side * sweep * u * u)
            rad.append(width * (1 - u) ** 0.85 * (1 + 0.5 * u))
        rings = []
        for i in range(n):
            t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
            t = t / np.linalg.norm(t)
            a = np.cross(t, [0.13, 0.21, 0.97])
            a = a / np.linalg.norm(a)
            b = np.cross(t, a)
            rings.append([pts[i] + (a * math.cos(q) + b * math.sin(q)) * max(rad[i], 0.003)
                          for q in (2 * math.pi * k / SIDES for k in range(SIDES))])
        grid(rings, [i / (n - 1) for i in range(n)])

    j = lambda x: rng.uniform(-x, x)
    for el, count, L, W, lift in ((-12, 9, 0.50, 0.17, 0.02), (12, 13, 0.68, 0.20, 0.16), (36, 12, 0.88, 0.22, 0.34),
                                  (60, 8, 1.02, 0.23, 0.36), (82, 4, 1.08, 0.24, 0.25)):
        for i in range(count):
            az = 360 * (i + 0.5 * (int(el) % 24 == 12)) / count + j(8)
            front = math.cos(math.radians(az))
            if front > 0.55 and el < 40 or front > 0.2 and el < 0:      # keep the face clear
                continue
            spike(az, el + j(5), L * (1 + j(0.16)), W, lift + j(0.06), j(0.18))
    for az, sw in ((-34, -0.10), (-17, 0.06), (0, 0.12), (17, -0.08), (34, 0.10)):      # short fringe, above the eyes
        spike(az, 56, 0.40 + j(0.04), 0.15, -0.02, sw)

    V, N = np.array(V, float), np.zeros((len(V), 3))
    F = np.array(F)
    nr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for k in range(3):
        np.add.at(N, F[:, k], nr)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return V, N, UV, F


def main():
    src = os.path.join(ROOT, "assets", "avatars_classic", BASE)
    out = os.path.join(ROOT, "assets", "avatars_classic", NAME)
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(src, out)
    av = json.load(open(os.path.join(out, "avatar.json")))
    av["name"] = NAME
    for f in os.listdir(out):
        if f.startswith("acc_"):
            os.remove(os.path.join(out, f))
    V, N, UV, F = hair_mesh()
    ramp = np.linspace(0, 1, 128)[None, :, None] ** 1.4
    tex = np.array(ROOTS) + (np.array(TIPS) - np.array(ROOTS)) * ramp
    Image.fromarray(np.repeat(tex, 8, 0).astype(np.uint8)).save(os.path.join(out, "acc_tobi_hair.png"))
    av["accessories"] = [dict(id=8, name="Spiky Hair", part="Head", texture="acc_tobi_hair.png", tint=[1.0, 1.0, 1.0],
                              verts=np.round(V, 5).tolist(), normals=np.round(N, 4).tolist(), uvs=UV, faces=F.tolist())]
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    spec = json.load(open(os.path.join(ROOT, "avatars_classic", BASE + ".json"), encoding="utf8"))
    spec.update(name=NAME, role="Tobi, the boy with nothing (The Eighth God; built by tools/make_tobi.py)",
                accessories=[], built_by="tools/make_tobi.py")
    json.dump(spec, open(os.path.join(ROOT, "avatars_classic", NAME + ".json"), "w"), indent=2)
    print("built", out, len(F), "hair faces")


if __name__ == "__main__":
    main()
