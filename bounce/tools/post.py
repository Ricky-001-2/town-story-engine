"""After the Blender render: burn flashes + captions, contact sheets, MP4.

Caption look measured on the references (groceries f150, shower f60, at 540x960):
  title  white semibold (Builder Sans-like; we use Segoe UI Variable Semibold Display, tracked -3.5 %), black
         stroke 3 px, faint soft shadow; cap height 22.5 px (4.17 % of width), first baseline at 20 % of height,
         line pitch 39 px, wrapped at 72 % of width. Never animates.
  sub    speaker line "Name: two words": same style at 0.7x cap height, baseline 33.5 px under the title's last
         baseline (or at the single-line position when there is no title). Hard cuts.
  voice  spoken-word caption (slap video): bold grotesk (Arial Bold), white, pop-in 0.78 -> 1.0 in 3 frames
  scream same, red #e8303a
  big    large centre-low text (legacy)
Flash effects (S.effect(t, "flash", color="#ffffff", half=3, peak=1.0)): one full frame at t, then an exponential
fade with a half-life of `half` 30-fps frames (slap f278: 170 -> 157 -> 147 -> 131 ...).
"""
import glob
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WINF = os.environ.get("WINDIR", r"C:\Windows") + r"\Fonts"
TITLE_FONTS = [(os.path.join(WINF, "SegUIVar.ttf"), "Semibold Display"), (os.path.join(WINF, "seguisb.ttf"), None),
               (os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf"), None)]
VOICE_FONTS = [(os.path.join(WINF, "arialbd.ttf"), None)] + TITLE_FONTS
# sizes relative to frame width (W) / height (H), from the 540x960 measurements
STYLES = {
    "title": dict(fonts=TITLE_FONTS, cap=22.5 / 540, base=192.5 / 960, pitch=39 / 960, stroke=3 / 540,
                  track=-0.035, wrap=0.72, color=(255, 255, 255)),
    "sub": dict(fonts=TITLE_FONTS, cap=16.0 / 540, base=226.0 / 960, below=33.5 / 960, pitch=30 / 960,
                stroke=2.6 / 540, track=-0.03, wrap=0.8, color=(255, 255, 255)),
    "voice": dict(fonts=VOICE_FONTS, cap=30.0 / 540, base=228 / 960, pitch=50 / 960, stroke=2.5 / 540, track=0.0,
                  wrap=0.8, color=(255, 255, 255), pop=True),
    "scream": dict(fonts=VOICE_FONTS, cap=34.0 / 540, base=230 / 960, pitch=54 / 960, stroke=2.5 / 540,
                   track=0.0, wrap=0.8, color=(232, 48, 58), pop=True),
    "big": dict(fonts=TITLE_FONTS, cap=30.0 / 540, base=0.64, pitch=56 / 960, stroke=4 / 540, track=-0.02,
                wrap=0.85, color=(255, 255, 255)),
}
# "word": one spoken word at a time, lowercase, rounded heavy (user reference "nobody", 2026-11-18):
# Fredoka Bold, white, thick black stroke, soft drop shadow, pops in.
WORD_FONTS = [(os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf"), (700, 100))] + TITLE_FONTS
STYLES["word"] = dict(fonts=WORD_FONTS, cap=34.0 / 540, base=0.61, pitch=56 / 960, stroke=5.0 / 540, track=0.0,
                      wrap=0.9, color=(255, 255, 255), pop=True)
# "word_hl": the same, in yellow, for the words a clip lists in highlight.json (the key words of the story)
STYLES["word_hl"] = dict(STYLES["word"], color=(255, 214, 10))
_font_cache = {}


def _setvar(f, var):
    if isinstance(var, (list, tuple)):
        f.set_variation_by_axes(list(var))
    elif var:
        f.set_variation_by_name(var)


def _font(style, cap_px):
    """Font whose capital H is cap_px tall."""
    key = (style, cap_px)
    if key in _font_cache:
        return _font_cache[key]
    for path, var in STYLES[style]["fonts"]:
        if not os.path.exists(path):
            continue
        try:
            f = ImageFont.truetype(path, 100)
            _setvar(f, var)
            b = f.getbbox("H")
            size = max(6, int(round(100 * cap_px / (b[3] - b[1]))))
            f = ImageFont.truetype(path, size)
            _setvar(f, var)
            _font_cache[key] = f
            return f
        except Exception:
            continue
    raise RuntimeError("no caption font found")


def _advances(font, text, track_px):
    """x offset of every character (kerning from prefix lengths) plus tracking."""
    xs = []
    for i in range(len(text)):
        xs.append(font.getlength(text[:i]) + i * track_px)
    width = font.getlength(text) + max(0, len(text) - 1) * track_px
    return xs, width


def _wrap(font, text, track_px, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            t = (cur + " " + w).strip()
            if cur and _advances(font, t, track_px)[1] > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
    return lines


def _layout(img, text, style, baseline_px=None, scale=1.0):
    """-> list of (line, x, baseline_y, font, track_px, stroke) and the last baseline."""
    W, H = img.size
    st = STYLES[style]
    cap = st["cap"] * W * scale
    font = _font(style, round(cap * 4) / 4)
    track = st["track"] * font.size
    sw = max(1, int(round(st["stroke"] * W * scale)))
    lines = _wrap(font, text, track, st["wrap"] * W)
    y = baseline_px if baseline_px is not None else st["base"] * H
    out = []
    for i, ln in enumerate(lines):
        w = _advances(font, ln, track)[1]
        out.append((ln, (W - w) / 2, y + i * st["pitch"] * H, font, track, sw))
    return out, out[-1][2] if out else y


def _render(img, items, color, shadow=True):
    W, H = img.size
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        for ln, x, y, font, track, sw in items:
            xs, _ = _advances(font, ln, track)
            for ch, cx in zip(ln, xs):
                d.text((x + cx + sw * 0.5, y + sw * 1.2), ch, font=font, anchor="ls", fill=(0, 0, 0, 110),
                       stroke_width=sw, stroke_fill=(0, 0, 0, 110))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(1.0, sw * 1.1))))
    d = ImageDraw.Draw(img)
    for pass_ in ("stroke", "fill"):           # all strokes first so neighbouring letters' strokes never cover fills
        for ln, x, y, font, track, sw in items:
            xs, _ = _advances(font, ln, track)
            for ch, cx in zip(ln, xs):
                if pass_ == "stroke":
                    d.text((x + cx, y), ch, font=font, anchor="ls", fill=(0, 0, 0, 255), stroke_width=sw,
                           stroke_fill=(0, 0, 0, 255))
                else:
                    d.text((x + cx, y), ch, font=font, anchor="ls", fill=color + (255,))


def _draw_caps(img, live, t, fps):
    """live: [(t0, t1, text, style)] -> draws title(s) first, then subs under the last title line."""
    last_title_base = None
    order = {"title": 0, "big": 1, "voice": 2, "scream": 2, "sub": 3}
    for t0, t1, text, style in sorted(live, key=lambda c: order.get(c[3], 9)):
        style = style if style in STYLES else "title"
        st = STYLES[style]
        scale = 1.0
        if st.get("pop"):
            k = (t - t0) * 30.0                    # 30-fps frames since the caption appeared
            if k < 3:
                u = min(1.0, max(0.0, k / 3.0))
                scale = 0.78 + 0.22 * (1 - (1 - u) ** 2)
        base = None
        if style == "sub" and last_title_base is not None:
            base = last_title_base + st["below"] * img.size[1]
        items, lb = _layout(img, text, style, base, scale)
        if style == "title":
            last_title_base = lb
        _render(img, items, st["color"])


def _flash_alpha(effects, t):
    a, col = 0.0, (255, 255, 255)
    for e in effects:
        if e.get("kind") != "flash":
            continue
        dt = (t - e["t"]) * 30.0
        if dt < -1e-6:
            continue
        v = e.get("peak", 1.0) * 0.5 ** (dt / max(0.1, e.get("half", 3.0)))
        if dt > e.get("frames", 30):
            v = 0.0
        if v > a:
            a, c = v, e.get("color", "#ffffff").lstrip("#")
            col = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return (a if a >= 0.02 else 0.0), col


def captions(fdir, data):
    """Burn flash effects and captions into the rendered frames (in place)."""
    caps = data.get("captions") or []
    flashes = [e for e in (data.get("effects") or []) if e.get("kind") == "flash"]
    if not caps and not flashes:
        return
    fps = data["fps"]
    for f in sorted(glob.glob(os.path.join(fdir, "*.png"))):
        t = (int(os.path.basename(f)[:-4]) - 1) / fps
        live = [c for c in caps if c[0] <= t + 1e-6 < c[1]]
        fa, fcol = _flash_alpha(flashes, t)
        if not live and fa <= 0:
            continue
        img = Image.open(f).convert("RGBA")
        if fa > 0:
            img = Image.blend(img, Image.new("RGBA", img.size, fcol + (255,)), min(1.0, fa))
        if live:
            _draw_caps(img, live, t, fps)
        img.convert("RGB").save(f)


def sheet(fdir, out, fps, per=None, cols=6, w=180):
    files = sorted(glob.glob(os.path.join(fdir, "*.png")))
    per = per or fps
    for s in range(0, len(files), per):
        chunk = files[s:s + per]
        tiles = []
        for f in chunk:
            im = cv2.imread(f)
            h = int(im.shape[0] * w / im.shape[1])
            im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
            n = int(os.path.basename(f)[:-4])
            bar = np.zeros((14, w, 3), np.uint8)
            cv2.putText(bar, "%d %.2fs" % (n, (n - 1) / fps), (2, 11), cv2.FONT_HERSHEY_PLAIN, 0.8, (80, 255, 255), 1)
            tiles.append(np.vstack([bar, im]))
        while len(tiles) % cols:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
        cv2.imwrite(os.path.join(out, "sheet_%02d.jpg" % (s // per + 1)), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])


def encode(fdir, mp4, fps):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(fdir, "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", mp4], check=True)


# ------------------------------------------------------------------ overlays (overlays.json in a clip folder)
# [{"kind": "watch", "t0", "t1", "text": "82 YEARS", "color": "#4ade80"}   big glowing watch display, top middle
#  {"kind": "sepia", "t0", "t1"}                                          old-film flashback look
#  {"kind": "photo", "t0", "t1"}                                          the picture becomes an old photograph
#  {"kind": "remote", "t0", "t1", "press": "up"}]                         a big gold remote with a red and an UP button
def _watch_display(img, text, color, k, flicker=False):
    W, H = img.size
    s = min(1.0, 0.7 + 0.3 * (1 - (1 - min(1.0, k / 4.0)) ** 2))          # pop-in over 4 frames
    cw, ch = int(W * 0.62 * s), int(W * 0.30 * s)
    cx, cy = W // 2, int(H * 0.165)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sw = int(cw * 0.5)
    d.rounded_rectangle([cx - sw // 2, cy - int(ch * 0.85), cx + sw // 2, cy + int(ch * 0.72)], radius=int(W * 0.03),
                        fill=(31, 41, 55, 255))
    r = int(W * 0.045)
    d.rounded_rectangle([cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2], radius=r, fill=(209, 213, 219, 255),
                        outline=(17, 24, 39, 255), width=max(3, W // 160))
    m = int(W * 0.022)
    d.rounded_rectangle([cx - cw // 2 + m, cy - ch // 2 + m, cx + cw // 2 - m, cy + ch // 2 - m], radius=r - m // 2,
                        fill=(8, 12, 22, 255))
    rgb = tuple(int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    if flicker and (k // 2) % 2:
        rgb = tuple(int(v * 0.55) for v in rgb)
    path = os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf")
    size = int(ch * 0.46)
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([700, 100])
    except Exception:
        pass
    while d.textlength(text, font=f) > cw - 4 * m and size > 10:
        size -= 2
        f = ImageFont.truetype(path, size)
        try:
            f.set_variation_by_axes([700, 100])
        except Exception:
            pass
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).text((cx, cy), text, font=f, fill=rgb + (255,), anchor="mm")
    lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(W * 0.012)))
    lay.alpha_composite(glow)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([cx - cw // 2, cy - ch // 2 + W // 90, cx + cw // 2, cy + ch // 2 + W // 90],
                                             radius=r, fill=(0, 0, 0, 110))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(W * 0.015)))
    img.alpha_composite(lay)


def _sepia(img, strength=1.0):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    g = a @ np.array([0.299, 0.587, 0.114], np.float32)
    sep = np.stack([g * 1.07 + 18, g * 0.92 + 8, g * 0.72 - 6], -1)
    out = a * (1 - strength) + sep * strength
    H, W = g.shape
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2 * 0.5
    out *= v[..., None]
    rng = np.random.default_rng(int(g.sum()) % 99991)
    out += rng.normal(0, 6, out.shape[:2])[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def _photo(img):
    W, H = img.size
    pic = _sepia(img, 0.8)
    bg = Image.new("RGBA", (W, H), (58, 38, 24, 255))                      # a dark wooden table
    a = np.asarray(bg).astype(np.int16)
    rng = np.random.default_rng(7)
    a[..., :3] += (rng.normal(0, 7, (H, 1)) + rng.normal(0, 3, (H, W)))[..., None].astype(np.int16)
    bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    pw, ph = int(W * 0.80), int(H * 0.62)
    inner = pic.resize((pw, ph)).crop((0, 0, pw, ph))
    card = Image.new("RGBA", (pw + W // 18, ph + W // 7), (240, 230, 210, 255))
    card.paste(inner, (W // 36, W // 36))
    card = card.rotate(-3, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x, y = (W - card.size[0]) // 2, (H - card.size[1]) // 2 - H // 40
    sh.paste((0, 0, 0, 140), (x + 14, y + 18, x + card.size[0] + 14, y + card.size[1] + 18))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    bg.alpha_composite(card, (x, y))
    return bg


def _rfont(size, wght=700):
    f = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf"), size)
    try:
        f.set_variation_by_axes([wght, 100])
    except Exception:
        pass
    return f


def _remote_display(img, k, press=None):
    """Mr. Gold's remote, big, top middle: a gold body, one big red button, a green UP button.
    press: "up" or "red" = that button is pushed in and glows."""
    W, H = img.size
    s = min(1.0, 0.7 + 0.3 * (1 - (1 - min(1.0, k / 4.0)) ** 2))
    rw, rh = int(W * 0.30 * s), int(W * 0.50 * s)
    cx, cy = W // 2, int(H * 0.19)
    x0, y0, x1, y1 = cx - rw // 2, cy - rh // 2, cx + rw // 2, cy + rh // 2
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + W // 70, x1, y1 + W // 70], radius=rw // 4, fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(W * 0.015)))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0, y0, x1, y1], radius=rw // 4, fill=(242, 194, 48, 255), outline=(150, 105, 20, 255),
                        width=max(3, W // 150))
    d.rounded_rectangle([x0 + rw // 10, y0 + rh // 30, x0 + rw // 4, y1 - rh // 30], radius=rw // 12,
                        fill=(255, 226, 120, 255))                           # shine
    r = int(rw * 0.30)
    ry = y0 + int(rh * 0.30)
    pushed = press == "red"
    d.ellipse([cx - r, ry - r + (W // 200 if pushed else 0), cx + r, ry + r], fill=(120, 20, 20, 255))
    d.ellipse([cx - r, ry - r - (0 if pushed else W // 120), cx + r, ry + r - (0 if pushed else W // 120)],
              fill=(239, 68, 68, 255) if not pushed else (255, 110, 110, 255))
    bw, bh = int(rw * 0.62), int(rh * 0.20)
    by = y0 + int(rh * 0.72)
    up = press == "up"
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    if up:
        ImageDraw.Draw(glow).rounded_rectangle([cx - bw // 2, by - bh // 2, cx + bw // 2, by + bh // 2],
                                               radius=bh // 3, fill=(74, 222, 128, 255))
        lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(W * 0.02)))
    d.rounded_rectangle([cx - bw // 2, by - bh // 2 + W // 160, cx + bw // 2, by + bh // 2 + W // 160],
                        radius=bh // 3, fill=(21, 128, 61, 255))
    off = W // 160 if up else 0
    d.rounded_rectangle([cx - bw // 2, by - bh // 2 + off, cx + bw // 2, by + bh // 2 + off - (0 if up else W // 160)],
                        radius=bh // 3, fill=(134, 239, 172, 255) if up else (34, 197, 94, 255))
    d.text((cx, by + off - W // 320), "UP", font=_rfont(int(bh * 0.62)), fill=(255, 255, 255, 255), anchor="mm",
           stroke_width=max(2, W // 400), stroke_fill=(20, 83, 45, 255))
    img.alpha_composite(lay)


def _dim(img, level):
    """Darken the whole frame (a lamp flicker or blackout), keeping a little blue so it reads as night."""
    a = int(round(255 * (1.0 - level)))
    img.alpha_composite(Image.new("RGBA", img.size, (4, 6, 18, a)))


def _hook_text(img, text, color, k):
    """Big bold hook text near the top (first 2 s of a video): pops in over 4 frames, black outline."""
    W, H = img.size
    s = min(1.0, 0.6 + 0.4 * min(1.0, k / 4.0))
    path = os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf")
    lines = text.split("\n")
    size = int(W * 0.125 * s)
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([700, 100])
    except Exception:
        pass
    d = ImageDraw.Draw(img)
    y = int(H * 0.11)
    for ln in lines:
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y), ln, font=f, fill=color, stroke_width=max(4, size // 9), stroke_fill=(0, 0, 0))
        y += int(size * 1.15)


def overlays(fdir, items, fps):
    if not items:
        return
    for f in sorted(glob.glob(os.path.join(fdir, "*.png"))):
        t = (int(os.path.basename(f)[:-4]) - 1) / fps
        live = [o for o in items if o["t0"] <= t + 1e-6 < o["t1"]]
        if not live:
            continue
        img = Image.open(f).convert("RGBA")
        for o in sorted(live, key=lambda o: o["kind"] in ("watch", "remote")):          # looks first, the display on top
            if o["kind"] == "sepia":
                img = _sepia(img)
            elif o["kind"] == "photo":
                img = _photo(img)
            elif o["kind"] == "watch":
                _watch_display(img, o["text"], o.get("color", "#22d3ee"), (t - o["t0"]) * fps, o.get("flicker", False))
            elif o["kind"] == "remote":             # {"kind": "remote", "t0", "t1", "press": "up"|"red"|null}
                _remote_display(img, (t - o["t0"]) * fps, o.get("press"))
            elif o["kind"] == "hook":              # big hook banner, top: {"kind": "hook", "t0", "t1", "text", "color"}
                _hook_text(img, o["text"], o.get("color", "#facc15"), (t - o["t0"]) * fps)
            elif o["kind"] == "dim":                # lights flicker / blackout: {"kind": "dim", "t0", "t1", "level": 0.3}
                _dim(img, o.get("level", 0.3))
        img.convert("RGB").save(f)
