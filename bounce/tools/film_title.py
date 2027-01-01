"""Adds the film's end title to a finished FILM=1 clip: black, a slow purple rune circle, a Cinzel title with a
small subtitle, and one continuous sound mix (voice, music, effects) over the whole length.

    python bounce/tools/film_title.py <clip_dir> "THE EIGHTH GOD" "The Boy With Nothing" --total 12 --music-db 10 --out film.mp4
"""
import argparse
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import film_post as FP  # noqa: E402


def text_layer(W, H, text, size, y, color, glow, spacing=0, weight=b"Black"):
    font = FP._cinzel(size, weight)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = sum(d.textlength(c, font=font) + spacing for c in text) - spacing
    x = (W - w) / 2
    for c in text:
        d.text((x, y), c, font=font, fill=color + (255,))
        x += d.textlength(c, font=font) + spacing
    g = Image.new("RGBA", (W, H), glow + (0,))
    g.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(H / 45)))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in (g, g, im):
        out.alpha_composite(layer)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("title")
    ap.add_argument("subtitle")
    ap.add_argument("--total", type=float, default=12.0)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--music-db", default="10")
    ap.add_argument("--color", default="#a855f7")
    ap.add_argument("--out", default="film.mp4")
    a = ap.parse_args()
    clip = os.path.abspath(a.clip)
    fdir = os.path.join(clip, "frames")
    start = int(round(json.load(open(os.path.join(clip, "timings.json")))["duration"] * a.fps))
    end = int(round(a.total * a.fps))
    W, H = Image.open(os.path.join(fdir, "0001.png")).size
    col = FP._hex(a.color)
    circle = FP._glow(FP.rune_circle(int(H * 0.40), a.color, seed=8), H / 80, 2)
    title = text_layer(W, H, a.title, int(H * 0.125), H * 0.395, (250, 244, 255), col, spacing=H * 0.006)
    sub = text_layer(W, H, a.subtitle.upper(), int(H * 0.034), H * 0.575, (245, 210, 122), (90, 50, 10), H * 0.012, b"Bold")
    for f in range(start, end):
        t = (f - start) / a.fps
        left = (end - 1 - f) / a.fps
        im = Image.new("RGBA", (W, H), (4, 2, 8, 255))
        c = circle.rotate(-8 * t, resample=Image.BICUBIC)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.paste(c, ((W - c.width) // 2, (H - c.height) // 2))
        im.alpha_composite(FP._fade(lay, 0.42 * FP._ease(t / 0.8)))
        z = 1.0 + 0.012 * t                                     # a very slow push in
        ti = title.resize((int(W * z), int(H * z)), Image.BICUBIC)
        ti = ti.crop(((ti.width - W) // 2, (ti.height - H) // 2, (ti.width - W) // 2 + W, (ti.height - H) // 2 + H))
        im.alpha_composite(FP._fade(ti, FP._ease(t / 0.25)))
        im.alpha_composite(FP._fade(sub, FP._ease((t - 0.55) / 0.5)))
        flash = max(0.0, 1 - t / 0.2) * 0.8                     # the hit
        if flash:
            im.alpha_composite(Image.new("RGBA", (W, H), (236, 220, 255, int(255 * flash))))
        if left < 0.4:
            im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - left / 0.4)))))
        im.convert("RGB").save(os.path.join(fdir, "%04d.png" % (f + 1)))
    subprocess.run([sys.executable, os.path.join(ROOT, "audio_tools", "mix.py"), "%.3f" % a.total], cwd=clip, check=True,
                   env=dict(os.environ, MUSIC_DB=a.music_db))
    out = os.path.join(clip, a.out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(fdir, "%04d.png"),
                    "-i", os.path.join(clip, "audio", "final_audio.wav"), "-frames:v", str(end), "-c:v", "libx264", "-crf", "16",
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", "%.3f" % a.total,
                    "-movflags", "+faststart", out], check=True)
    print("done ->", out)


if __name__ == "__main__":
    main()
