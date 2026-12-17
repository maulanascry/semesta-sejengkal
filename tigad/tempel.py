"""Finish a 3D test clip: upscale the Blender frames to 1080x1920, add the title, word-by-word captions and
the channel badge, synthesise the frying sound, and encode an mp4.

    python tigad/tempel.py FRAMEDIR OUT.mp4
"""
import glob
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = os.path.join(ROOT, "assets", "fonts", "FredokaOne-Regular.ttf")
W, H, FPS = 1080, 1920, 24
YEL = (255, 214, 40)

TITLE = ["KENAPA KERUPUK", "BISA MENGEMBANG?"]
LINES = [  # (start s, end s, text, highlighted words)
    (0.15, 3.3, "Wati menggoreng kerupuk kecil yang keras kayak koin.", {"keras", "koin."}),
    (3.4, 6.6, "Sedetik masuk minyak, kerupuknya mekar jadi besar!", {"mekar", "besar!"}),
    (6.75, 9.6, "Tarno curiga, ini sulap?", {"sulap?"}),
]


def font(n):
    return ImageFont.truetype(FONT, n)


def stroke_text(d, xy, text, f, fill, sw=10):
    d.text(xy, text, font=f, fill=fill, stroke_width=sw, stroke_fill=(20, 14, 16))


def title(img, t):
    d = ImageDraw.Draw(img)
    s = min(1.0, t / 0.35)
    s = 1 - (1 - s) ** 3
    f = font(int(96 * (0.7 + 0.3 * s)))
    y = 170
    for i, ln in enumerate(TITLE):
        tw = d.textlength(ln, font=f)
        stroke_text(d, (W / 2 - tw / 2, y), ln, f, YEL if i else (255, 255, 255), 12)
        y += 112
    # label
    f2 = font(34)
    lab = "KENAPA YA?"
    tw = d.textlength(lab, font=f2)
    d.rounded_rectangle((W / 2 - tw / 2 - 26, 92, W / 2 + tw / 2 + 26, 146), radius=27, fill=(30, 170, 150))
    d.text((W / 2 - tw / 2, 98), lab, font=f2, fill=(255, 255, 255))


def wrap(d, words, f, maxw):
    lines, cur = [], []
    for w in words:
        if cur and d.textlength(" ".join(cur + [w]), font=f) > maxw:
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def caption(img, t):
    d = ImageDraw.Draw(img)
    for t0, t1, text, keys in LINES:
        if not (t0 <= t < t1):
            continue
        words = text.split()
        per = (t1 - t0 - 0.4) / len(words)
        shown = min(len(words), int((t - t0) / per) + 1)
        f = font(68)
        lines = wrap(d, words, f, W - 160)
        y = H - 560
        k = 0
        for ln in lines:
            tw = d.textlength(" ".join(ln), font=f)
            x = W / 2 - tw / 2
            for w in ln:
                if k < shown:
                    pop = k == shown - 1 and (t - t0 - k * per) < 0.12
                    stroke_text(d, (x, y - (6 if pop else 0)), w, f, YEL if w in keys else (255, 255, 255), 9)
                x += d.textlength(w + " ", font=f)
                k += 1
            y += 84


def badge(img):
    d = ImageDraw.Draw(img)
    f = font(30)
    txt = "Semesta Sejengkal"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 24, H - 120, W / 2 + tw / 2 + 24, H - 70), radius=25,
                        fill=(20, 20, 24, 170))
    d.text((W / 2 - tw / 2, H - 116), txt, font=f, fill=(255, 255, 255))


def vignette_top(img):
    """Darken the top and bottom bands a little so white text reads on any background."""
    g = np.zeros((H, 1), np.float32)
    y = np.arange(H, dtype=np.float32)
    g[:, 0] = np.clip(1 - y / 620, 0, 1) * 0.55 + np.clip((y - (H - 700)) / 700, 0, 1) * 0.5
    a = np.asarray(img, np.float32)
    a *= (1 - g)[..., None]
    return Image.fromarray(np.uint8(a))


def sizzle(dur, sr=44100):
    """Hot oil: hiss from the drop onwards, crackle bursts, a soft pop as the chip blooms, a sting on Tarno."""
    n = int(dur * sr)
    r = np.random.default_rng(3)
    t = np.arange(n) / sr
    noise = r.normal(0, 1, n)
    # band-limit by differencing (high hiss) and a soft low-pass
    hiss = np.diff(noise, prepend=0)
    hiss = np.convolve(hiss, np.ones(6) / 6, mode="same")
    env = np.clip((t - 3.83) / 0.08, 0, 1) * (0.5 + 0.5 * np.clip((t - 4.2) / 1.2, 0, 1))
    env *= np.where(t > 6.65, 0.35, 1.0)
    crack = np.zeros(n)
    for _ in range(900):
        c = r.uniform(3.85, dur)
        i = int(c * sr)
        L = int(sr * r.uniform(0.002, 0.008))
        if i + L < n:
            crack[i:i + L] += r.normal(0, 1, L) * np.exp(-np.linspace(0, 6, L)) * r.uniform(0.3, 1.2)
    out = 0.16 * hiss * env + 0.22 * crack * (env > 0)
    # ambient room tone before the drop
    out += 0.02 * np.convolve(noise, np.ones(40) / 40, mode="same")
    # pop as it puffs (falling sine)
    for c, f0 in ((4.2, 520), (4.9, 380)):
        i = int(c * sr)
        L = int(0.18 * sr)
        tt = np.arange(L) / sr
        out[i:i + L] += 0.35 * np.sin(2 * math.pi * (f0 - 900 * tt) * tt) * np.exp(-tt * 18)
    return np.clip(out, -1, 1)


def main():
    fdir, out = sys.argv[1], sys.argv[2]
    frames = sorted(glob.glob(os.path.join(fdir, "*.png")))
    tmp = out + ".frames"
    os.makedirs(tmp, exist_ok=True)
    for i, fp in enumerate(frames):
        t = i / FPS
        img = Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS)
        img = vignette_top(img).convert("RGBA")
        title(img, t)
        caption(img, t)
        badge(img)
        img.convert("RGB").save(os.path.join(tmp, f"{i:04d}.jpg"), quality=93)
    dur = len(frames) / FPS
    wav = out + ".wav"
    a = sizzle(dur)
    sfx = os.path.join(ROOT, "assets", "sfx")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes((a * 32000).astype(np.int16).tobytes())
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "%04d.jpg"),
           "-i", wav, "-i", os.path.join(sfx, "whoosh.wav"), "-i", os.path.join(sfx, "sting.wav"),
           "-filter_complex",
           "[2:a]adelay=3250|3250,volume=0.5[w];[3:a]adelay=7000|7000,volume=0.7[s];"
           "[1:a][w][s]amix=inputs=3:normalize=0[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
           "-c:a", "aac", "-b:a", "160k", "-shortest", out]
    subprocess.run(cmd, check=True)
    print("video:", out)


if __name__ == "__main__":
    main()
