"""Build the "strawhat" character without a Roblox install (2026-12-22).

A sunny kid hero: black messy hair under a straw hat with a red band, a red open vest (sleeveless), blue
denim shorts with a white cuff, bare arms and legs, brown sandals. The clothes are painted straight onto the
body atlas by rasterizing each body part's UV triangles and choosing the colour from the 3D point (so no
clothing templates or Roblox compositing meshes are needed), and the straw hat is a procedural accessory mesh.

    python tools/make_strawhat.py            -> assets/avatars_classic/strawhat/ + avatars_classic/strawhat.json
"""
import json
import math
import os
import shutil

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "strawhat"
BASE = "red"                                         # body shape + messy hair come from Max
HAIR_ID = 10376960504

SKIN = (240, 196, 152)
RED, RED_D = (204, 30, 38), (150, 18, 26)
DENIM, DENIM_D = (52, 92, 170), (38, 68, 130)
CUFF = (240, 240, 236)
SANDAL = (122, 74, 40)
YELLOW = (236, 190, 40)


def hexc(c):
    return "#%02X%02X%02X" % c


def color_at(part, x, y, z):
    """Colour of a point on a body part (part-local studs, Roblox axes: +y up, -z = front)."""
    front = z < -0.45
    if part == "Torso":
        if y < -0.72:                                            # shorts waistband + a yellow sash line
            return YELLOW if y > -0.84 else DENIM
        if front and abs(x) < 0.30 - 0.12 * (y + 0.7) / 1.7:     # open vest: bare chest, a V towards the top
            return SKIN
        if front and abs(x) < 0.36 - 0.12 * (y + 0.7) / 1.7:
            return RED_D                                         # vest edge
        if y > 0.98 and abs(x) < 0.45 and abs(z) < 0.3:
            return SKIN                                          # neck hole
        return RED
    if part in ("Left Arm", "Right Arm"):
        if y > 0.97 or (y > 0.72 and ((x > 0.45 and part == "Left Arm") or (x < -0.45 and part == "Right Arm"))):
            return RED                                           # vest shoulder (outer top only)
        return SKIN
    if part in ("Left Leg", "Right Leg"):
        if y > 0.02:
            return DENIM_D if (abs(x) > 0.47 or abs(z) > 0.47) and y > 0.9 else DENIM
        if y > -0.14:
            return CUFF
        if y < -0.84:
            return SANDAL
        if -0.70 < y < -0.62 and front:
            return SANDAL                                        # sandal strap
        return SKIN
    return SKIN


def paint_body(av, img):
    W, H = img.size
    px = np.array(img.convert("RGBA"))
    for pname, p in av["parts"].items():
        if p["texture"] != "body.png":
            continue
        V, UV = np.array(p["verts"]), np.array(p["uvs"])
        for f in p["faces"]:
            P = UV[f] * [W, H]
            x0, y0 = np.floor(P.min(0)).astype(int) - 1
            x1, y1 = np.ceil(P.max(0)).astype(int) + 1
            xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1, W)), np.arange(max(y0, 0), min(y1, H)))
            pts = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
            a, b, c = P
            m = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
            if abs(np.linalg.det(m)) < 1e-9:
                continue
            l = np.linalg.solve(m, (pts - a).T).T
            w = np.stack([1 - l[:, 0] - l[:, 1], l[:, 0], l[:, 1]], 1)
            ok = (w > -0.02).all(1)                              # a hair outside, so seams never show black
            for (gx, gy), ww in zip(pts[ok].astype(int), w[ok]):
                q = ww @ V[f]
                px[gy, gx, :3] = color_at(pname, *q)
                px[gy, gx, 3] = 255
    return Image.fromarray(px, "RGBA")


def hat_mesh():
    """Straw hat in head-local studs (head centre at 0, its top at +0.6, the hair reaches +0.96)."""
    verts, uvs, faces = [], [], []

    def quad(a, b, c, d, uv):
        i = len(verts)
        verts.extend([a, b, c, d])
        uvs.extend([uv] * 4)
        faces.extend([[i, i + 1, i + 2], [i, i + 2, i + 3]])

    STRAW, STRAW2, BAND = (0.2, 0.25), (0.2, 0.75), (0.8, 0.5)
    n = 40
    rc, yb, yt, rt = 0.88, 0.60, 1.34, 0.80                      # crown: radius, base, top, top radius
    rb, yr = 1.62, 0.64                                          # brim
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        P = lambda r, y, c, s: (r * c, y, r * s)
        quad(P(rc, yb, c0, s0), P(rc, yb, c1, s1), P(rc, yb + 0.2, c1, s1), P(rc, yb + 0.2, c0, s0), BAND)
        quad(P(rc, yb + 0.2, c0, s0), P(rc, yb + 0.2, c1, s1), P(rt, yt, c1, s1), P(rt, yt, c0, s0), STRAW)
        quad(P(rt, yt, c0, s0), P(rt, yt, c1, s1), P(rt * 0.55, yt + 0.08, c1, s1), P(rt * 0.55, yt + 0.08, c0, s0), STRAW)
        quad(P(rt * 0.55, yt + 0.08, c0, s0), P(rt * 0.55, yt + 0.08, c1, s1), (0, yt + 0.1, 0), (0, yt + 0.1, 0), STRAW)
        droop = lambda r: yr - 0.10 * ((r - rc) / (rb - rc)) ** 2   # the brim curls down a little at the edge
        quad(P(rc - 0.02, yr + 0.04, c0, s0), P(rb, droop(rb) + 0.04, c0, s0), P(rb, droop(rb) + 0.04, c1, s1),
             P(rc - 0.02, yr + 0.04, c1, s1), STRAW2)                                     # brim top
        quad(P(rc - 0.02, yr - 0.03, c1, s1), P(rb, droop(rb) - 0.03, c1, s1), P(rb, droop(rb) - 0.03, c0, s0),
             P(rc - 0.02, yr - 0.03, c0, s0), STRAW)                                      # brim underside
        quad(P(rb, droop(rb) - 0.03, c0, s0), P(rb, droop(rb) - 0.03, c1, s1), P(rb, droop(rb) + 0.04, c1, s1),
             P(rb, droop(rb) + 0.04, c0, s0), STRAW)                                      # brim rim
    V = np.array(verts, float)
    # flat normals per vertex (each quad has its own verts)
    N = np.zeros_like(V)
    for f in faces:
        nrm = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        if np.linalg.norm(nrm) > 1e-9:
            N[f] += nrm / np.linalg.norm(nrm)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    # winding: make every face point outwards / up so it is lit from outside
    return dict(verts=np.round(V, 5).tolist(), normals=np.round(N, 4).tolist(), uvs=uvs, faces=faces)


def hat_texture(path):
    im = np.zeros((64, 64, 3), np.uint8)
    yy, xx = np.mgrid[0:64, 0:64]
    straw = np.array([232, 196, 104])
    weave = ((xx + yy) % 6 < 1) | ((xx - yy) % 6 < 1)
    im[:] = straw
    im[weave] = (straw * 0.82).astype(np.uint8)
    im[:, 40:] = (200, 28, 34)
    Image.fromarray(im).save(path)


def main():
    src = os.path.join(ROOT, "assets", "avatars_classic", BASE)
    out = os.path.join(ROOT, "assets", "avatars_classic", NAME)
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(src, out)
    av = json.load(open(os.path.join(out, "avatar.json")))
    av["name"] = NAME
    for p in av["parts"].values():
        if "color" in p:
            p["color"] = [c / 255 for c in SKIN]
    paint_body(av, Image.open(os.path.join(out, "body.png"))).save(os.path.join(out, "body.png"))
    hair = next(a for a in av["accessories"] if a["id"] == HAIR_ID)
    hp = os.path.join(out, hair["texture"])
    h = np.array(Image.open(hp).convert("RGBA")).astype(float)
    lum = h[:, :, :3].mean(2, keepdims=True) / 255.0
    h[:, :, :3] = 14 + lum * 70                                   # jet black hair, keeps the strand shading
    Image.fromarray(h.astype(np.uint8), "RGBA").save(hp)
    V, F = np.array(hair["verts"]), np.array(hair["faces"])
    cen = V[F].mean(1)
    keep = ~((cen[:, 1] < 0.36) & (cen[:, 2] < -0.25) & (np.abs(cen[:, 0]) < 0.55))  # no bangs over the eyes
    hair["faces"] = F[keep].tolist()
    print("hair: trimmed %d of %d faces off the forehead" % ((~keep).sum(), len(F)))
    hat = dict(id=1, name="Straw Hat", part="Head", texture="acc_strawhat.png", tint=[1.0, 1.0, 1.0], **hat_mesh())
    hat_texture(os.path.join(out, "acc_strawhat.png"))
    av["accessories"] = [hair, hat]
    for f in os.listdir(out):
        if f.startswith("acc_") and f not in (hair["texture"], "acc_strawhat.png"):
            os.remove(os.path.join(out, f))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    spec = dict(name=NAME, role="straw-hat hero kid (red open vest, blue shorts, sandals; built by tools/make_strawhat.py)",
                height=1.0, body_colors={k: hexc(SKIN) for k in
                                         ("head", "torso", "left_arm", "right_arm", "left_leg", "right_leg")},
                face="assets/generated/faces_classic/neutral.png", accessories=[HAIR_ID], shirt=None, pants=None,
                built_by="tools/make_strawhat.py")
    json.dump(spec, open(os.path.join(ROOT, "avatars_classic", NAME + ".json"), "w"), indent=2)
    print("built", out)


if __name__ == "__main__":
    main()
