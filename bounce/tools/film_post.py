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


def film(fdir, tm, fps, subs=True):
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
        for (c0, c1, text) in cues:
            if c0 <= t < c1 + 0.15:
                im.alpha_composite(sub_layer(text))
                break
        im.convert("RGB").save(f)
