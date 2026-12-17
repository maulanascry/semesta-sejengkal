"""Finish a 3D test clip: upscale the Blender frames to 1080x1920, add the title, word-by-word captions and
the channel badge, synthesise the frying sound, and encode an mp4.

    python tigad/tempel.py FRAMEDIR OUT.mp4
"""
import glob
import math
import os
import shutil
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



# --- the full video, driven by the narrator's timings ------------------------------------------------
def _chunks(words, n=5):
    """Caption groups: up to n words, broken after a full stop or comma."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or w[0][-1:] in ".!?" or (w[0][-1:] == "," and len(cur) >= 3):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def caption_words(img, t, groups, keys):
    d = ImageDraw.Draw(img)
    for g in groups:
        if not (g[0][1] - 0.05 <= t < g[-1][2] + 0.25):
            continue
        f = font(70)
        lines = wrap(d, [w for w, _, _ in g], f, W - 150)
        y = H - 560
        k = 0
        for ln in lines:
            tw = d.textlength(" ".join(ln), font=f)
            x = W / 2 - tw / 2
            for w in ln:
                s0 = g[k][1]
                if t >= s0 - 0.03:
                    pop = t - s0 < 0.12
                    clean = "".join(ch for ch in w.lower() if ch.isalnum())
                    hot = clean in keys or w.endswith("!") or w.isupper() and len(w) > 2
                    stroke_text(d, (x, y - (7 if pop else 0)), w, f, YEL if hot else (255, 255, 255), 9)
                x += d.textlength(w + " ", font=f)
                k += 1
            y += 86
        break


def header(img, lines, t, big):
    """The question: big while the first line plays, then a small pill at the top."""
    d = ImageDraw.Draw(img)
    f2 = font(34)
    lab = "KENAPA YA?"
    tw = d.textlength(lab, font=f2)
    d.rounded_rectangle((W / 2 - tw / 2 - 26, 92, W / 2 + tw / 2 + 26, 146), radius=27, fill=(30, 170, 150))
    d.text((W / 2 - tw / 2, 98), lab, font=f2, fill=(255, 255, 255))
    if big:
        s = min(1.0, t / 0.35)
        s = 1 - (1 - s) ** 3
        f = font(int(92 * (0.7 + 0.3 * s)))
        y = 170
    else:
        f = font(50)
        y = 162
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        stroke_text(d, (W / 2 - tw / 2, y), ln, f, YEL if i else (255, 255, 255), 12 if big else 8)
        y += 108 if big else 60


def bubble(img, who, text, u):
    """A guess in a speech bubble; it gets a red BUKAN stamp near the end of the line."""
    d = ImageDraw.Draw(img)
    f = font(56)
    lines = [" ".join(l) for l in wrap(d, text.split(), f, W - 260)]
    bw = max(d.textlength(l, font=f) for l in lines) + 80
    bh = 70 * len(lines) + 60
    x0, y0 = W / 2 - bw / 2, 430
    pop = min(1.0, u * 8)
    if pop < 1:
        return
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=36, fill=(255, 255, 255), outline=(20, 14, 16), width=6)
    d.polygon([(W / 2 - 30, y0 + bh - 3), (W / 2 + 10, y0 + bh - 3), (W / 2 - 40, y0 + bh + 50)],
              fill=(255, 255, 255), outline=(20, 14, 16))
    d.line((W / 2 - 27, y0 + bh - 3, W / 2 + 7, y0 + bh - 3), fill=(255, 255, 255), width=7)
    fn = font(32)
    d.rounded_rectangle((x0 + 30, y0 - 26, x0 + 40 + d.textlength(who, font=fn) + 24, y0 + 22), radius=22,
                        fill=(240, 128, 40))
    d.text((x0 + 52, y0 - 22), who, font=fn, fill=(255, 255, 255))
    y = y0 + 32
    for l in lines:
        d.text((W / 2 - d.textlength(l, font=f) / 2, y), l, font=f, fill=(30, 24, 28))
        y += 70
    if u > 0.72:
        k = min(1.0, (u - 0.72) / 0.06)
        fs = font(int(120 * (1.6 - 0.6 * k)))
        st = Image.new("RGBA", (520, 220), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((10, 10, 510, 210), radius=24, outline=(230, 40, 40, 235), width=14)
        tw = sd.textlength("BUKAN", font=fs)
        sd.text((260 - tw / 2, 110 - fs.size * 0.62), "BUKAN", font=fs, fill=(230, 40, 40, 235))
        st = st.rotate(-12, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(st, (int(W / 2 - st.width / 2 + 120), int(y0 + bh - 60)))


def sizzle_track(dur, spans, sr=44100):
    """Frying oil under the wok shots (spans in seconds), with crackles."""
    n = int(dur * sr)
    r = np.random.default_rng(3)
    t = np.arange(n) / sr
    noise = r.normal(0, 1, n)
    hiss = np.convolve(np.diff(noise, prepend=0), np.ones(6) / 6, mode="same")
    env = np.zeros(n)
    for a, b in spans:
        env = np.maximum(env, np.clip((t - a) / 0.1, 0, 1) * np.clip((b - t) / 0.4, 0, 1))
    crack = np.zeros(n)
    for _ in range(int(160 * sum(b - a for a, b in spans)) + 1):
        a, b = spans[r.integers(len(spans))]
        i = int(r.uniform(a, b) * sr)
        L = int(sr * r.uniform(0.002, 0.008))
        if i + L < n:
            crack[i:i + L] += r.normal(0, 1, L) * np.exp(-np.linspace(0, 6, L)) * r.uniform(0.3, 1.2)
    return np.clip(0.11 * hiss * env + 0.16 * crack, -1, 1)


def chop_track(dur, spans, sr=44100):
    """Knife knocks on a wooden board: a short thump with a click, once per chop."""
    out = np.zeros(int(dur * sr) + sr)
    rng = np.random.default_rng(7)
    n = int(0.09 * sr)
    t = np.arange(n) / sr
    for t0, t1, every in spans:
        k = t0 + every / 2
        while k < t1:
            env = np.exp(-t * 55)
            hit = 0.5 * np.sin(2 * np.pi * (170 + 40 * rng.random()) * t) * env
            hit += 0.25 * rng.standard_normal(n) * np.exp(-t * 160)
            i = int(k * sr)
            out[i:i + n] += hit * 0.55
            k += every
    return np.clip(out[:int(dur * sr)], -1, 1)


def compose(frames, story, timing, words, voice_wav, out):
    segs = {str(s["seg"]): s for s in timing["segs"]}
    judul = story["judul"].upper().rstrip("?") + "?"
    ws = judul.split()
    cut = max(1, len(ws) // 2)
    title_lines = [" ".join(ws[:cut]), " ".join(ws[cut:])]
    keys = {k.lower() for k in story["mbah"]["kunci"]}
    groups = _chunks(words)
    names = {"tebak": story["b"].get("nama", "Tarno"), "tebak2": story["a"].get("nama", "Wati")}
    s0 = segs["0"]
    tmp = out + ".frames"
    os.makedirs(tmp, exist_ok=True)
    for i, fp in enumerate(frames):
        t = (int(os.path.splitext(os.path.basename(fp))[0]) - 1) / FPS     # Blender numbers frames from 1
        img = Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS)
        img = vignette_top(img).convert("RGBA")
        header(img, title_lines, t, t < s0["end"])
        for s in timing["segs"]:
            if s["jenis"] in ("tebak", "tebak2") and s.get("pesan") and s["start"] <= t < s["end"]:
                bubble(img, names[s["jenis"]], s["pesan"], (t - s["start"]) / max(0.1, s["end"] - s["start"]))
        caption_words(img, t, groups, keys)
        badge(img)
        img.convert("RGB").save(os.path.join(tmp, f"{i:05d}.jpg"), quality=92)
    dur = len(frames) / FPS
    if story["id"] == "kerupuk-mengembang":
        wok = [(s0["start"] + (s0["end"] - s0["start"]) * 0.36, segs["2"]["end"])]
        a = sizzle_track(dur, wok)
    elif story["id"] == "bawang-nangis":
        s5 = segs["5"]
        a = chop_track(dur, [(s0["start"] - 0.25 + 10 / FPS, s0["start"] + (s0["end"] - s0["start"]) * 0.62, 7 / FPS),
                             (s5["start"] + (s5["end"] - s5["start"]) * 0.72,
                              s5["start"] + (s5["end"] - s5["start"]) * 0.98, 6 / FPS)])
    else:
        a = np.zeros(int(dur * 44100))
    wav = out + ".sizzle.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes((a * 32000).astype(np.int16).tobytes())
    sfx = os.path.join(ROOT, "assets", "sfx")
    inputs = ["-i", voice_wav, "-i", wav]
    filt, mixin = [], ["[1:a]", "[2:a]"]
    k = 3
    cues = [(segs[x]["start"], "whoosh.wav", 0.45) for x in ("3", "4", "5", "mbah")]
    cues += [(s["start"] + (s["end"] - s["start"]) * 0.72, "sting.wav", 0.6) for s in timing["segs"]
             if s["jenis"] in ("tebak", "tebak2")]
    for at, name, vol in cues:
        inputs += ["-i", os.path.join(sfx, name)]
        ms = int(at * 1000)
        filt.append(f"[{k}:a]adelay={ms}|{ms},volume={vol}[c{k}]")
        mixin.append(f"[c{k}]")
        k += 1
    fc = ";".join(filt + ["".join(mixin) + f"amix=inputs={len(mixin)}:duration=first:normalize=0[a]"])
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.jpg"),
           *inputs, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "19", "-c:a", "aac", "-b:a", "160k", "-shortest", out]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    os.remove(wav)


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
