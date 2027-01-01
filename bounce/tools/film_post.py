"""Film finishing for 16:9 story films (FILM=1 in story_render): letterbox bars (2.39:1) and sentence
subtitles in the lower bar, instead of the one-word Shorts captions.

    film(frame_dir, timings_dict, fps)
"""
import glob
import os
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf")
CINZEL = os.path.join(ROOT, "assets", "fonts", "Cinzel-var.ttf")
RATIO = 2.39


def sentences(tm):
    """Sentence cues [(t0, t1, text)] from word timings, split after . ! ? and kept under ~60 characters."""
    words, times = tm["words"], tm["times"]
    cues, cur, t0 = [], [], None
    for k, w in enumerate(words):
        if t0 is None:
            t0 = times[k][0]
        cur.append(w)
        end = re.search(r'[.!?]["”]?$', w) or (len(" ".join(cur)) > 48 and re.search(r'[,;:]$', w))
        if end or k == len(words) - 1:
            t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
            cues.append((t0, t1, " ".join(cur)))
            cur, t0 = [], None
    return cues


def _cinzel(size, weight=b"Black"):
    f = ImageFont.truetype(CINZEL, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def rune_circle(R, color, seed=7):
    """A magic circle (RGBA, 2R+pad square): double rings, a ring of rune marks, a seven-point star, ticks."""
    import math
    import random
    rng = random.Random(seed)
    pad = int(R * 0.15)
    N = 2 * R + 2 * pad
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = N / 2
    col = _hex(color) + (255,)
    w = max(2, R // 90)

    def ring(r, wd=w):
        d.ellipse([c - r, c - r, c + r, c + r], outline=col, width=wd)
    ring(R, w * 2)
    ring(R * 0.93)
    ring(R * 0.74, w * 2)
    ring(R * 0.70)
    ring(R * 0.30)
    # rune marks between 0.74 and 0.93
    n = 28
    fnt = _cinzel(int(R * 0.12), b"Bold")
    glyphs = "ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ"
    for k in range(n):
        a = 2 * math.pi * k / n
        r = R * 0.835
        x, y = c + math.cos(a) * r, c + math.sin(a) * r
        g = Image.new("RGBA", (int(R * 0.2), int(R * 0.2)), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        # geometric rune: 2-4 strokes
        L = R * 0.07
        cx = cy = R * 0.1
        for _ in range(rng.randint(2, 4)):
            p = [(cx + rng.uniform(-L, L), cy + rng.uniform(-L, L)) for _ in range(2)]
            gd.line(p, fill=col, width=w)
        g = g.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC)
        im.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2)))
    # seven-point star {7/3}
    pts = [(c + math.cos(2 * math.pi * k / 7 - math.pi / 2) * R * 0.70,
            c + math.sin(2 * math.pi * k / 7 - math.pi / 2) * R * 0.70) for k in range(7)]
    for k in range(7):
        d.line([pts[k], pts[(k + 3) % 7]], fill=col, width=w)
    for k in range(72):                                          # ticks on the outer band
        a = 2 * math.pi * k / 72
        r0, r1 = R * (0.955 if k % 2 else 0.935), R * 0.985
        d.line([(c + math.cos(a) * r0, c + math.sin(a) * r0), (c + math.cos(a) * r1, c + math.sin(a) * r1)],
               fill=col, width=max(1, w // 2 + 1))
    return im


def _glow(im, radius, strength=2):
    g = im.filter(ImageFilter.GaussianBlur(radius))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for _ in range(strength):
        out.alpha_composite(g)
    out.alpha_composite(im)
    return out


def _ease(u):
    u = max(0.0, min(1.0, u))
    return 1 - (1 - u) ** 3


def card_layer(W, H, card, t, cache):
    """A god's name card at time t: rune circle (spins, scales in) behind a Cinzel name + small title."""
    import math
    t0, t1 = card["t0"], card["t1"]
    if not (t0 <= t < t1):
        return None
    u_in, u_out = (t - t0) / 0.45, (t1 - t) / 0.3
    a = _ease(min(u_in, 1.0)) * min(1.0, max(0.0, u_out))
    R = int(card.get("r", 0.36) * H)
    key = ("circle", card["name"], R)
    if key not in cache:
        cache[key] = _glow(rune_circle(R, card.get("color", "#ffd35a"), seed=len(card["name"])), R / 30, 2)
    circ = cache[key]
    sc = 0.82 + 0.18 * _ease(min(u_in, 1.0))
    ang = card.get("spin", 14.0) * (t - t0)
    cimg = circ.rotate(ang, resample=Image.BICUBIC)
    if abs(sc - 1) > 1e-3:
        cimg = cimg.resize((max(1, int(cimg.width * sc)), max(1, int(cimg.height * sc))), Image.BICUBIC)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx, cy = card.get("x", 0.5) * W, card.get("y", 0.42) * H
    lay.alpha_composite(cimg, (int(cx - cimg.width / 2), int(cy - cimg.height / 2)))
    # name + title
    tkey = ("text", card["name"], card.get("title", ""), H)
    if tkey not in cache:
        tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(tl)
        big, small = _cinzel(int(H * 0.115)), _cinzel(int(H * 0.03), b"Bold")
        name = card["name"]
        tw = d.textlength(name, font=big)
        ty = card.get("ty", 0.66) * H
        d.text(((W - tw) / 2 + (card.get("x", 0.5) - 0.5) * W, ty), name, font=big, fill=(255, 248, 232, 255))
        title = "  ".join(card.get("title", "").upper())
        sw = d.textlength(title, font=small)
        d.text(((W - sw) / 2 + (card.get("x", 0.5) - 0.5) * W, ty + H * 0.13), title, font=small,
               fill=_hex(card.get("title_color", "#f5d27a")) + (255,))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 255), (0, 0), tl)
        sh = sh.filter(ImageFilter.GaussianBlur(H / 160))
        glow = Image.new("RGBA", (W, H), _hex(card.get("color", "#ffd35a")) + (0,))
        glow.putalpha(tl.split()[3].filter(ImageFilter.GaussianBlur(H / 60)))
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.alpha_composite(sh)
        out.alpha_composite(glow)
        out.alpha_composite(tl)
        cache[tkey] = out
    txt = cache[tkey]
    ta = _ease((t - t0 - 0.15) / 0.4) * min(1.0, max(0.0, u_out))
    lay.alpha_composite(txt.point(lambda v: v) if ta >= 1 else _fade(txt, ta))
    return lay if a >= 0.999 else _fade(lay, a)


def _fade(im, a):
    r, g, b, al = im.split()
    al = al.point(lambda v: int(v * a))
    return Image.merge("RGBA", (r, g, b, al))


def film(fdir, tm, fps, subs=True, cards=None):
    files = sorted(glob.glob(os.path.join(fdir, "*.png")))
    if not files:
        return
    W, H = Image.open(files[0]).size
    bar = int(round((H - W / RATIO) / 2))
    cues = sentences(tm) if subs else []
    fs = max(18, int(H * 0.036))
    font = ImageFont.truetype(FONT, fs)
    cache = {}

    def sub_layer(text):
        if text in cache:
            return cache[text]
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        tw = d.textlength(text, font=font)
        x, y = (W - tw) / 2, H - bar / 2 - fs * 0.62
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x, y + 2), text, font=font, fill=(0, 0, 0, 200))
        sh = sh.filter(ImageFilter.GaussianBlur(3))
        lay.alpha_composite(sh)
        d.text((x, y), text, font=font, fill=(255, 255, 255, 255))
        cache[text] = lay
        return lay

    for i, f in enumerate(files):
        t = i / fps
        im = Image.open(f).convert("RGBA")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, bar], fill=(0, 0, 0, 255))
        d.rectangle([0, H - bar, W, H], fill=(0, 0, 0, 255))
        for card in cards or []:
            cl = card_layer(W, H, card, t, cache)
            if cl is not None:
                im.alpha_composite(cl)
        for (c0, c1, text) in cues:
            if c0 <= t < c1 + 0.15:
                im.alpha_composite(sub_layer(text))
                break
        im.convert("RGB").save(f)
