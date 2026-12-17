"""Kata Mbah Wowo: fakta unik Shorts for Semesta Sejengkal.

Mbah Wowo, a solemn old sage in a blangkon, says each fact in his own made-up "ancient language" (a silly-talk
format that is trending, but with our own character and our own words), then a cheerful translator says what
it means.
Three facts per video from data/fakta.json, a hand-checked bank; nothing is made up by an AI at run time.

    python mbahwowo.py --no-upload --silent        # sample without voice
    python mbahwowo.py                             # render + upload (needs YOUTUBE_TOKEN_JSON_SEMESTA)
"""
import argparse
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import adegan
import jadwal
import pembuka
import promosi
import pulau_render as pr

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "mbahwowo_work")
STATE = os.path.join(HERE, "fakta_state.json")
FACTS = os.path.join(HERE, "data", "fakta.json")
PRIVACY = os.environ.get("SEMESTA_PRIVACY") or "public"
W, H = 1080, 1920
FREDOKA = os.path.join(HERE, "assets", "fonts", "FredokaOne-Regular.ttf")
ORANGE = (240, 128, 40)
INK = (40, 30, 34)


def log(*a):
    print(*a, flush=True)


_ff = {}


def fred(size):
    if size not in _ff:
        _ff[size] = ImageFont.truetype(FREDOKA, size)
    return _ff[size]


# ----------------------------------------------------------------------------
# Script
# ----------------------------------------------------------------------------
SYL = ["wo", "wa", "klo", "bre", "jeb", "ngo", "pi", "ta", "gom", "bli", "ra", "ki", "mbe", "plo", "ce", "gu",
       "ndo", "ji", "tre", "kum", "po", "le"]
OPEN = ["Wowo!", "Ehem... wowo.", "Wowo, wowo!", "Hmm, wowowo!"]
CLOSE = ["jebrot!", "klowor!", "gendhang-gendhang!", "pletok!", "wowowo!"]
ARTI = ["Artinya:", "Kata Mbah, dengar baik-baik:", "Terjemahannya, siap-siap kaget:"]


def gib_word(r):
    if r.random() < 0.25:                          # a doubled word, like kolo-kolo
        w = "".join(r.choice(SYL) for _ in range(2))
        return f"{w}-{w}"
    return "".join(r.choice(SYL) for _ in range(r.choice((2, 2, 3))))


def gibberish(r, keys):
    """A made-up line with the fact's keywords dropped in, so the viewer can half-guess it."""
    words = [gib_word(r) for _ in range(r.randint(4, 6))]
    for k in keys:
        words.insert(r.randint(1, len(words)), k)
    line = " ".join(words)
    cut = r.randint(len(line) // 3, 2 * len(line) // 3)
    sp = line.find(" ", cut)
    if sp > 0:
        line = line[:sp] + "..." + line[sp:]
    return f"{r.choice(OPEN)} {line}, {r.choice(CLOSE)}"


def build_script(fset, seed):
    r = random.Random(seed)
    sc = [{"type": "hook", "who": "arti", "mood": "arti",
           "narration": f"Mbah Wowo mau ngoceh tiga fakta soal {fset['topik']}. Nggak ada yang ngerti bahasanya. Untung ada aku.",
           "emo": "📜", "card": fset["judul"]}]
    for i, f in enumerate(fset["fakta"]):
        sc.append({"type": "station", "who": "mbah", "mood": "mbah", "narration": gibberish(r, f["kunci"]),
                   "keys": f["kunci"], "n": i + 1, "fakta": i})
        sc.append({"type": "reveal", "who": "arti", "mood": "arti", "narration": f"{ARTI[i % 3]} {f['arti']}",
                   "keys": f["kunci"], "emo": f["emo"], "n": i + 1, "fakta": i})
    sc.append({"type": "station", "who": "mbah", "mood": "mbah", "narration": "Wowo... subsakrep, jebrot!",
               "keys": ["subsakrep"], "n": 4})
    sc.append({"type": "outro", "who": "arti", "mood": "arti", "emo": "🔔", "n": 4,
               "narration": "Artinya: fakta mana yang bikin kamu kaget? Tulis di komentar. Ikuti juga, kasihan "
                            "Mbah ngomong sendirian."})
    return sc


# ----------------------------------------------------------------------------
# Mbah Wowo
# ----------------------------------------------------------------------------
SS = 2
CW, CH = 720, 1000
SKIN = (238, 196, 158)
LURIK = (150, 108, 66)
SARUNG = (112, 64, 40)
BLANGKON = (74, 46, 30)
WHITE = (246, 244, 238)


def _sh(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def draw_mbah(mouth=0.0, eyes="open", arm=None):
    """Mbah Wowo sitting cross-legged. arm: None (hand on knee) or the wag angle in radians."""
    im = Image.new("RGBA", (CW * SS, CH * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    S = lambda *v: [x * SS for x in v]
    cx = CW / 2
    # sarung over crossed legs
    lay = Image.new("RGBA", im.size, SARUNG + (255,))
    ld = ImageDraw.Draw(lay)
    for k in range(-9, 10):                                          # batik parang stripes
        x = cx + k * 44
        ld.line(S(x - 60, 780, x + 60, 985), fill=_sh(SARUNG, 1.32), width=9 * SS)
        ld.line(S(x - 46, 780, x + 74, 985), fill=_sh(SARUNG, 0.8), width=4 * SS)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse(S(cx - 300, 790, cx + 300, 975), fill=255)
    d.ellipse(S(cx - 300, 790, cx + 300, 975), fill=_sh(SARUNG, 0.82))
    im.paste(lay, (0, 0), Image.composite(lay.split()[3], Image.new("L", im.size, 0), mask))
    d = ImageDraw.Draw(im)
    d.ellipse(S(cx - 300, 790, cx + 300, 975), outline=_sh(SARUNG, 0.65), width=4 * SS)
    # left arm resting on the knee (behind torso edge)
    d.line(S(cx - 135, 570, cx - 215, 835), fill=_sh(LURIK, 0.85), width=78 * SS)
    d.ellipse(S(cx - 250, 810, cx - 170, 885), fill=SKIN)
    # torso: lurik shirt
    d.rounded_rectangle(S(cx - 158, 515, cx + 158, 880), radius=95 * SS, fill=LURIK)
    for x in range(int(cx - 150), int(cx + 150), 20):
        d.line(S(x, 540, x, 870), fill=_sh(LURIK, 0.78), width=5 * SS)
    d.rectangle(S(cx + 100, 570, cx + 150, 850), fill=_sh(LURIK, 0.86))
    d.polygon(S(cx - 55, 520, cx + 55, 520, cx, 640), fill=(238, 232, 220))   # white undershirt V
    for y in (680, 740, 800):                                                  # buttons
        d.ellipse(S(cx - 9, y - 9, cx + 9, y + 9), fill=(214, 170, 70))
    # right arm
    sh = (cx + 135, 575)
    if arm is None:
        d.line(S(*sh, cx + 215, 835), fill=_sh(LURIK, 0.85), width=78 * SS)
        d.ellipse(S(cx + 170, 810, cx + 250, 885), fill=SKIN)
    else:
        el = (cx + 250, 690)
        hx, hy = el[0] + 150 * math.sin(arm), el[1] - 150 * math.cos(arm)
        d.line(S(*sh, *el), fill=_sh(LURIK, 0.85), width=78 * SS)
        d.line(S(*el, hx, hy), fill=_sh(LURIK, 0.9), width=70 * SS)
        d.ellipse(S(el[0] - 39, el[1] - 39, el[0] + 39, el[1] + 39), fill=_sh(LURIK, 0.88))
        d.ellipse(S(hx - 40, hy - 40, hx + 40, hy + 40), fill=SKIN)
        fx, fy = hx + 62 * math.sin(arm), hy - 62 * math.cos(arm)             # wagging index finger
        d.line(S(hx, hy, fx, fy), fill=SKIN, width=26 * SS)
        d.ellipse(S(fx - 13, fy - 13, fx + 13, fy + 13), fill=SKIN)
        d.ellipse(S(fx - 8, fy - 8, fx + 8, fy + 8), fill=(250, 222, 200))
    # head
    hy0 = 370
    for side in (-1, 1):
        d.ellipse(S(cx + side * 178 - 28, hy0 - 10, cx + side * 178 + 28, hy0 + 70), fill=_sh(SKIN, 0.92))
    d.ellipse(S(cx - 185, hy0 - 175, cx + 185, hy0 + 175), fill=SKIN)
    d.chord(S(cx - 185, hy0 - 175, cx + 185, hy0 + 175), 300, 60, fill=_sh(SKIN, 0.93))
    for side in (-1, 1):                                                       # rosy cheeks
        d.ellipse(S(cx + side * 105 - 36, hy0 + 55, cx + side * 105 + 36, hy0 + 95), fill=(236, 160, 140))
    # beard
    beard = [(cx - 160, hy0 + 40), (cx - 150, hy0 + 140), (cx - 105, hy0 + 230), (cx - 55, hy0 + 290),
             (cx, hy0 + 320), (cx + 55, hy0 + 290), (cx + 105, hy0 + 230), (cx + 150, hy0 + 140),
             (cx + 160, hy0 + 40), (cx + 90, hy0 + 110), (cx - 90, hy0 + 110)]
    d.polygon(S(*[v for p in beard for v in p]), fill=WHITE)
    for k in range(-3, 4):
        d.line(S(cx + k * 34, hy0 + 150, cx + k * 30, hy0 + 270 - abs(k) * 22), fill=(218, 216, 210), width=5 * SS)
    # mouth
    mo = max(0.0, min(1.0, mouth))
    mh = 12 + 50 * mo
    my0 = hy0 + 122
    d.ellipse(S(cx - 36 - 10 * mo, my0, cx + 36 + 10 * mo, my0 + mh), fill=(110, 36, 44))
    if mo > 0.3:
        d.ellipse(S(cx - 22, my0 + mh * 0.5, cx + 22, my0 + mh - 2), fill=(214, 96, 104))
    # moustache: two soft curls
    for side in (-1, 1):
        d.ellipse(S(cx + side * 58 - 66, hy0 + 76, cx + side * 58 + 66, hy0 + 124), fill=WHITE)
        d.ellipse(S(cx + side * 118 - 26, hy0 + 96, cx + side * 118 + 26, hy0 + 140), fill=WHITE)
        d.arc(S(cx + side * 58 - 66, hy0 + 76, cx + side * 58 + 66, hy0 + 124), 20, 160, fill=(222, 220, 214),
              width=4 * SS)
    # nose
    d.ellipse(S(cx - 32, hy0 + 20, cx + 32, hy0 + 82), fill=_sh(SKIN, 0.9))
    d.ellipse(S(cx - 14, hy0 + 30, cx + 6, hy0 + 48), fill=(250, 220, 196))
    # eyes
    ey = hy0 - 5
    for side in (-1, 1):
        ex = cx + side * 72
        if eyes == "closed":
            d.arc(S(ex - 24, ey - 16, ex + 24, ey + 18), 200, 340, fill=INK, width=7 * SS)
        elif eyes == "wide":
            d.ellipse(S(ex - 28, ey - 28, ex + 28, ey + 28), fill=(255, 255, 255))
            d.ellipse(S(ex - 13, ey - 13, ex + 13, ey + 13), fill=INK)
        else:
            d.ellipse(S(ex - 12, ey - 17, ex + 12, ey + 17), fill=INK)
            d.ellipse(S(ex - 6, ey - 12, ex + 2, ey - 4), fill=(255, 255, 255))
        # round spectacles
        d.ellipse(S(ex - 44, ey - 42, ex + 44, ey + 42), outline=(74, 56, 40), width=7 * SS)
    d.line(S(cx - 28, ey - 6, cx + 28, ey - 6), fill=(74, 56, 40), width=7 * SS)
    # blangkon
    band = hy0 - 66
    lay = Image.new("RGBA", im.size, BLANGKON + (255,))
    ld = ImageDraw.Draw(lay)
    for k in range(-12, 13):                                   # gold parang stripes
        x = cx + k * 36
        ld.line(S(x - 90, band, x + 40, hy0 - 230), fill=(176, 124, 64), width=6 * SS)
        ld.line(S(x - 76, band, x + 54, hy0 - 230), fill=_sh(BLANGKON, 1.4), width=3 * SS)
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    md.chord(S(cx - 190, hy0 - 196, cx + 190, band + (band - (hy0 - 196))), 180, 360, fill=255)
    im.paste(lay, (0, 0), mask)
    d = ImageDraw.Draw(im)
    d.chord(S(cx - 190, hy0 - 196, cx + 190, band + (band - (hy0 - 196))), 180, 360, outline=_sh(BLANGKON, 0.7),
            width=4 * SS)
    d.rounded_rectangle(S(cx - 194, band - 14, cx + 194, band + 10), radius=10 * SS, fill=_sh(BLANGKON, 0.75))
    d.ellipse(S(cx + 140, hy0 - 160, cx + 222, hy0 - 78), fill=BLANGKON)          # mondolan knot
    d.ellipse(S(cx + 156, hy0 - 148, cx + 196, hy0 - 112), fill=(176, 124, 64))
    # bushy white eyebrows
    lift = 12 if eyes == "wide" else 0
    for side in (-1, 1):
        ex = cx + side * 74
        d.polygon(S(ex - 56 * side, ey - 40 - lift, ex + 6 * side, ey - 56 - lift, ex + 66 * side, ey - 52 - lift,
                    ex + 72 * side, ey - 38 - lift, ex - 50 * side, ey - 28 - lift), fill=WHITE)
    return im.resize((CW, CH), Image.LANCZOS)


_mcache = {}


def mbah(mouth, eyes, arm):
    q = (round(mouth * 4) / 4, eyes, None if arm is None else round(arm / 0.06) * 0.06)
    if q not in _mcache:
        _mcache[q] = draw_mbah(*q)
    return _mcache[q]


# ----------------------------------------------------------------------------
# Background: a pendopo at night, lamps glowing
# ----------------------------------------------------------------------------
def background():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        c = tuple(int(a + (b - a) * t) for a, b in zip((38, 24, 46), (104, 64, 40)))
        d.line((0, y, W, y), fill=c)
    # back wall planks
    r = random.Random(3)
    for x in range(0, W, 90):
        c = (92 + r.randint(-8, 8), 58 + r.randint(-6, 6), 38 + r.randint(-5, 5))
        d.rectangle((x, 560, x + 88, 1300), fill=c)
        d.line((x + 88, 560, x + 88, 1300), fill=(60, 36, 24), width=3)
    d.rectangle((0, 540, W, 572), fill=(70, 42, 28))
    # carved halo behind Mbah
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W / 2 - 420, 520, W / 2 + 420, 1340), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    im = Image.composite(Image.new("RGB", (W, H), (255, 196, 110)), im, glow.point(lambda v: v * 0.55))
    d = ImageDraw.Draw(im)
    for k, rr in enumerate((360, 330, 300)):
        d.ellipse((W / 2 - rr, 930 - rr, W / 2 + rr, 930 + rr), outline=(222, 168, 84), width=6 - k * 2)
    for a in range(0, 360, 15):
        x1, y1 = W / 2 + 300 * math.cos(math.radians(a)), 930 + 300 * math.sin(math.radians(a))
        x2, y2 = W / 2 + 330 * math.cos(math.radians(a)), 930 + 330 * math.sin(math.radians(a))
        d.line((x1, y1, x2, y2), fill=(222, 168, 84), width=4)
    # floor in perspective
    d.rectangle((0, 1300, W, H), fill=(120, 78, 46))
    for k in range(-10, 11):
        d.line((W / 2 + k * 60, 1300, W / 2 + k * 190, H), fill=(98, 62, 36), width=4)
    for y in (1360, 1450, 1570, 1720, 1900):
        d.line((0, y, W, y), fill=(104, 66, 38), width=3)
    # tikar (woven mat) under Mbah
    d.polygon((W / 2 - 400, 1470, W / 2, 1360, W / 2 + 400, 1470, W / 2, 1590), fill=(214, 182, 120))
    for k in range(-8, 9):
        d.line((W / 2 - 400 + 50 * (k + 8) / 2, 1470 - 110 * (k + 8) / 16, W / 2 + 50 * (k + 8) / 2 - 0,
                1590 - 120 * (k + 8) / 16), fill=(190, 154, 96), width=3)
    d.polygon((W / 2 - 400, 1470, W / 2, 1360, W / 2 + 400, 1470, W / 2, 1590), outline=(160, 120, 70), width=6)
    # pillars
    for x0 in (30, W - 150):
        d.rectangle((x0, 520, x0 + 120, H), fill=(78, 46, 28))
        d.rectangle((x0 + 84, 520, x0 + 120, H), fill=(58, 34, 20))
        d.rectangle((x0 - 14, 500, x0 + 134, 548), fill=(96, 58, 34))
    # hanging oil lamps
    lamp = Image.new("L", (W, H), 0)
    ld = ImageDraw.Draw(lamp)
    for x in (230, W - 230):
        ld.ellipse((x - 150, 400, x + 150, 700), fill=255)
    lamp = lamp.filter(ImageFilter.GaussianBlur(70))
    im = Image.composite(Image.new("RGB", (W, H), (255, 210, 130)), im, lamp.point(lambda v: v * 0.45))
    d = ImageDraw.Draw(im)
    for x in (230, W - 230):
        d.line((x, 280, x, 500), fill=(40, 26, 20), width=4)
        d.polygon((x - 34, 500, x + 34, 500, x + 24, 590, x - 24, 590), fill=(150, 104, 50))
        d.ellipse((x - 18, 520, x + 18, 575), fill=(255, 224, 140))
        d.rectangle((x - 40, 588, x + 40, 600), fill=(110, 72, 36))
    # vignette
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse((-300, -200, W + 300, H + 200), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    im = Image.composite(im, Image.new("RGB", (W, H), (14, 8, 14)), v)
    return im.convert("RGBA")


# ----------------------------------------------------------------------------
# Overlays
# ----------------------------------------------------------------------------
def wrap(d, words, fnt, maxw):
    lines, cur = [], []
    for w in words:
        test = " ".join(x for x, _ in cur + [(w, 0)])
        if cur and d.textlength(test, font=fnt) > maxw:
            lines.append(cur)
            cur = []
        cur.append((w, 0))
    if cur:
        lines.append(cur)
    return [[w for w, _ in ln] for ln in lines]


def ease_pop(x):
    x = max(0.0, min(1.0, x))
    return 1 + 0.18 * math.sin(x * math.pi) if x < 1 else 1.0


def header(img, topik, n, t_in):
    d = ImageDraw.Draw(img)
    f1 = pr.font(30, "Bold", False)
    label = "FAKTA SEJENGKAL"
    w = d.textlength(label, font=f1) + 70
    d.rounded_rectangle((60, 70, 60 + w, 122), radius=26, fill=(255, 255, 255, 235))
    d.ellipse((80, 87, 98, 105), fill=ORANGE)
    d.text((110, 78), label, font=f1, fill=INK)
    d.text((60, 140), "Kata Mbah Wowo", font=fred(92), fill=(255, 246, 226))
    d.text((64, 248), f"soal {topik}", font=pr.font(44, "Bold"), fill=(255, 214, 150))
    for k in range(3):                                           # progress: three facts
        x = W - 210 + k * 52
        on = k < n
        d.ellipse((x, 88, x + 34, 122), fill=ORANGE if on else (255, 255, 255, 90))


def bubble(img, text, keys, shown, pop, mouth_xy, tail_len=10000):
    """Speech bubble with the made-up words appearing as they are spoken."""
    d = ImageDraw.Draw(img)
    fnt = fred(64)
    words = text.split()
    lines = wrap(d, words, fnt, 820)
    lh = 80
    bh = len(lines) * lh + 70
    x0, y0, x1 = 80, 330, W - 80
    y1 = y0 + bh
    cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2
    s = pop
    box = (cxm - (cxm - x0) * s, cym - (cym - y0) * s, cxm + (x1 - cxm) * s, cym + (y1 - cym) * s)
    tx, ty = mouth_xy                                             # tail points at the side of Mbah's head
    bx = W / 2 + 110 if tail_len > 1000 else min(max(tx - 20, box[0] + 70), box[2] - 160)
    ty = min(ty, box[3] + tail_len)
    d.polygon((bx, box[3] - 4, bx + 90, box[3] - 4, tx, ty), fill=(255, 252, 244))
    d.rounded_rectangle(box, radius=46, fill=(255, 252, 244), outline=(60, 40, 30), width=5)
    keyset = {k.lower() for k in keys}
    k = 0
    for i, ln in enumerate(lines):
        tw = d.textlength(" ".join(ln), font=fnt)
        x = W / 2 - tw / 2
        y = y0 + 35 + i * lh
        for w in ln:
            if k < shown:
                bare = w.strip(".,!?").lower()
                d.text((x, y), w, font=fnt, fill=ORANGE if bare in keyset else INK)
            x += d.textlength(w + " ", font=fnt)
            k += 1


def arti_card(img, text, keys, t_words, t, pop, label):
    d = ImageDraw.Draw(img)
    fnt = pr.font(56, "Bold")
    words = text.split()
    if words and words[0] in ("Artinya:", "Maksud", "Terjemahannya:"):
        cut = 2 if words[0] == "Maksud" else 1
        label, words = " ".join(words[:cut]).rstrip(":").upper(), words[cut:]
    lines = wrap(d, words, fnt, 860)
    lh = 72
    bh = len(lines) * lh + 130
    y1 = 1800
    y0 = y1 - bh
    off = (1 - min(1.0, pop)) * 80
    d.rounded_rectangle((50, y0 + off, W - 50, y1 + off), radius=44, fill=(255, 255, 255, 246))
    lf = pr.font(32, "Bold", False)
    lw = d.textlength(label, font=lf) + 48
    d.rounded_rectangle((90, y0 - 26 + off, 90 + lw, y0 + 28 + off), radius=27, fill=ORANGE)
    d.text((114, y0 - 17 + off), label, font=lf, fill=(255, 255, 255))
    spoken = sum(1 for _, s, _ in t_words if s <= t)
    skip = len(text.split()) - len(words)
    keyset = {k.lower() for k in keys}
    k = 0
    for i, ln in enumerate(lines):
        x = 95
        y = y0 + 60 + i * lh + off
        for w in ln:
            bare = w.strip(".,!?").lower()
            said = k + skip < spoken
            col = (ORANGE if bare in keyset else INK) if said else (190, 182, 176)
            d.text((x, y), w, font=fnt, fill=col)
            x += d.textlength(w + " ", font=fnt)
            k += 1


def big_emoji(img, ch, t_local, y=560):
    s = 260 * ease_pop(t_local / 0.45) * min(1.0, 0.4 + t_local / 0.3)
    im = pr.emoji(ch, s)
    if im is None:
        return
    fy = y + 12 * math.sin(t_local * 3)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((W / 2 - s * 0.75, fy - s * 0.75, W / 2 + s * 0.75, fy + s * 0.75),
                                 fill=(255, 236, 180, 120))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
    img.alpha_composite(im, (int(W / 2 - im.width / 2), int(fy - im.height / 2)))


def sparkles(img, t, strength):
    if strength <= 0:
        return
    d = ImageDraw.Draw(img)
    r = random.Random(9)
    for k in range(26):
        ang = r.uniform(0, 2 * math.pi)
        rad = r.uniform(260, 470)
        sp = r.uniform(0.3, 0.9)
        a = ang + t * sp * 0.5
        x = W / 2 + rad * math.cos(a)
        y = 1000 + rad * 0.8 * math.sin(a) - (t * 40 * sp) % 120
        tw = 0.5 + 0.5 * math.sin(t * 6 + k)
        sz = 4 + 7 * tw
        al = int(220 * strength * tw)
        d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=(255, 230, 150, al))


def brand(img):
    d = ImageDraw.Draw(img)
    f = pr.font(28, "Bold", False)
    txt = "Semesta Sejengkal"
    tw = d.textlength(txt, font=f)
    x = W / 2 - (tw + 56) / 2
    d.rounded_rectangle((x - 14, 1842, x + tw + 70, 1892), radius=25, fill=(0, 0, 0, 90))
    logo = Image.open(os.path.join(HERE, "assets", "brand", "logo-128.png")).convert("RGBA").resize((40, 40))
    img.alpha_composite(logo, (int(x), 1847))
    d.text((x + 52, 1850), txt, font=f, fill=(255, 255, 255, 230))


def shade_band(img, top=True):
    """Dark gradient behind the header (top) or the cards (bottom) so text stays readable on any scene."""
    g = Image.new("L", (1, 256))
    for y in range(256):
        g.putpixel((0, y), int(150 * (1 - y / 255) ** 1.6))
    g = g.resize((W, 520))
    if not top:
        g = g.transpose(Image.FLIP_TOP_BOTTOM)
    lay = Image.new("RGBA", (W, 520), (8, 6, 14, 255))
    lay.putalpha(g)
    img.alpha_composite(lay, (0, 0 if top else H - 520))


_ring = {}


def mbah_inset(img, mouth, eyes, arm, cx, cy, size, bob):
    """Mbah Wowo in a round frame in the corner, so the scene keeps the screen."""
    m = mbah(mouth, eyes, arm).crop((90, 140, 690, 740)).resize((size, size), Image.LANCZOS)
    key = size
    if key not in _ring:
        mask = Image.new("L", (size * 2, size * 2), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, size * 2 - 1, size * 2 - 1), fill=255)
        _ring[key] = mask.resize((size, size), Image.LANCZOS)
    mask = _ring[key]
    disc = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg = Image.new("RGBA", (size, size), (120, 74, 44, 255))
    ImageDraw.Draw(bg).ellipse((-size * 0.2, size * 0.1, size * 1.2, size * 1.6), fill=(255, 200, 120, 255))
    disc.paste(bg, (0, 0), mask)
    m2 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    m2.paste(m, (0, 0), Image.fromarray(__import__("numpy").minimum(
        __import__("numpy").array(m.getchannel("A")), __import__("numpy").array(mask))))
    disc.alpha_composite(m2)
    x0, y0 = int(cx - size / 2), int(cy - size / 2 + bob)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((x0 + 8, y0 + 14, x0 + size + 8, y0 + size + 14), fill=(0, 0, 0, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.ellipse((x0 - 10, y0 - 10, x0 + size + 10, y0 + size + 10), fill=(255, 252, 244))
    d.ellipse((x0 - 4, y0 - 4, x0 + size + 4, y0 + size + 4), fill=ORANGE)
    img.alpha_composite(disc, (x0, y0))
    f = pr.font(28, "Bold", False)
    tw = d.textlength("Mbah Wowo", font=f)
    d.rounded_rectangle((cx - tw / 2 - 18, y0 + size - 16, cx + tw / 2 + 18, y0 + size + 30), radius=23, fill=INK)
    d.text((cx - tw / 2, y0 + size - 10), "Mbah Wowo", font=f, fill=(255, 246, 226))


class Video:
    def __init__(self, fset, scenes, timeline, envelope, fps, seed=0):
        self.fset, self.sc, self.tl, self.env, self.fps = fset, scenes, timeline, envelope, fps
        self.bg = background()
        self.seed = seed
        self.shots = {}
        self.last, self.last_idx, self.prev = None, -1, None

    def shot(self, idx):
        """The 2.5D scene for a fact line: wide while Mbah speaks, close-up while it is translated."""
        if idx not in self.shots:
            sc, tl = self.sc[idx], self.tl[idx]
            fact = self.fset["fakta"][sc["fakta"]]
            base = (self.seed * 1009 + sc["fakta"] * 97 + len(self.fset["id"])) * 2
            kind = "lebar" if sc["type"] == "station" else "dekat"
            self.shots[idx] = adegan.Scene(adegan.spec_for(fact), base + (kind == "dekat"), kind, tl["dur"])
            for k in list(self.shots):
                if k < idx - 1:
                    del self.shots[k]
        return self.shots[idx]

    def frame(self, t, words):
        idx = 0
        for i, tl in enumerate(self.tl):
            if t >= tl["start"]:
                idx = i
        if idx != self.last_idx:
            self.prev, self.last_idx = self.last, idx
        sc, tl = self.sc[idx], self.tl[idx]
        lt = t - tl["start"]
        f = int(t * self.fps)
        amp = self.env[f] if f < len(self.env) else 0.0
        talking = sc["who"] == "mbah"
        if "fakta" in sc:
            img = self.fact_frame(idx, sc, tl, t, lt, amp, talking)
        else:
            img = self.pendopo_frame(sc, tl, t, lt, amp, talking)
        brand(img)
        out = img.convert("RGB")
        if self.prev is not None and lt < 0.28:            # quick cross-fade between shots
            out = Image.blend(self.prev, out, lt / 0.28)
        self.last = out
        return out

    def fact_frame(self, idx, sc, tl, t, lt, amp, talking):
        img = self.shot(idx).frame(lt)
        shade_band(img, top=True)
        header(img, self.fset["topik"], sc["n"] - 1 if talking else sc["n"], lt)
        tw = tl["words"]
        if talking:
            shade_band(img, top=False)
            eyes = "wide" if lt < 0.5 or "!" in sc["narration"][-3:] and lt > tl["dur"] - 0.6 else "open"
            arm = 0.32 * math.sin(t * 9) - 0.1
            size, cx, cy = 340, 250, 1590
            shown = sum(1 for _, s, _ in tw if s <= t) + 1
            bubble(img, sc["narration"], sc.get("keys", []), shown, ease_pop(lt / 0.35), (cx, cy - size / 2), 110)
            mbah_inset(img, amp, eyes, arm, cx, cy, size, 6 * math.sin(t * 7))
        else:
            shade_band(img, top=False)
            arti_card(img, sc["narration"], sc.get("keys", []), tw, t, min(1.0, lt / 0.3), "ARTINYA")
            mbah_inset(img, 0.0, "closed", None, W - 175, 420, 220, 6 * math.sin(t * 3))
        return img

    def pendopo_frame(self, sc, tl, t, lt, amp, talking):
        img = self.bg.copy()
        sparkles(img, t, 1.0 if talking else 0.25)
        mouth = amp if talking else 0.0
        if talking:
            eyes = "wide" if lt < 0.5 or "!" in sc["narration"][-3:] and lt > tl["dur"] - 0.6 else "open"
            arm = 0.32 * math.sin(t * 9) - 0.1
        else:
            eyes = "closed"                                  # smug nod while the translator talks
            arm = None
        bob = (8 * math.sin(t * 7) if talking else 6 * math.sin(t * 3))
        m = mbah(mouth, eyes, arm)
        mx, my = int(W / 2 - CW / 2), int(1540 - CH + bob)
        shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).ellipse((W / 2 - 300, 1480, W / 2 + 300, 1560), fill=(0, 0, 0, 90))
        img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)))
        img.alpha_composite(m, (mx, my))
        header(img, self.fset["topik"], min(3, sc.get("n", 0) if sc["type"] != "station" else sc["n"] - 1), lt)
        tw = tl["words"]
        if talking:
            shown = sum(1 for _, s, _ in tw if s <= t) + 1
            bubble(img, sc["narration"], sc.get("keys", []), shown, ease_pop(lt / 0.35),
                   (W / 2 + 215, my + 300))
        elif sc["type"] == "hook":
            d = ImageDraw.Draw(img)
            fnt = fred(78)
            lines = wrap(d, sc["card"].split(), fnt, 900)
            for i, ln in enumerate(lines):
                s = " ".join(ln)
                w2 = d.textlength(s, font=fnt)
                d.text((W / 2 - w2 / 2 + 4, 380 + i * 92 + 4), s, font=fnt, fill=(0, 0, 0, 120))
                d.text((W / 2 - w2 / 2, 380 + i * 92), s, font=fnt, fill=(255, 246, 226))
            arti_card(img, sc["narration"], [], tw, t, min(1.0, lt / 0.3), "TERJEMAHAN")
        else:
            big_emoji(img, sc.get("emo", "✨"), lt)
            arti_card(img, sc["narration"], sc.get("keys", []), tw, t, min(1.0, lt / 0.3), "ARTINYA")
        return img


# ----------------------------------------------------------------------------
# Run
# ----------------------------------------------------------------------------
def pick_set(state, sets, rnd):
    used = set(state.get("used", []))
    left = [s for s in sets if s["id"] not in used]
    if not left:                                   # bank finished: start the round again
        state["used"], left = [], list(sets)
    # belajar.py scores each topic by how many people watched it; 4 times in 5 the topic is picked by that
    # score, the 5th time at random so new topics still get a try
    bobot = _bobot_topik()
    if bobot and rnd.random() < 0.8:
        return rnd.choices(left, weights=[bobot.get(s.get("topik"), 1.0) for s in left])[0]
    return rnd.choice(left)


def _bobot_topik():
    try:
        with open(os.path.join(HERE, "belajar.json"), encoding="utf-8") as f:
            return json.load(f).get("fakta_topik") or {}
    except (OSError, ValueError):
        return {}


def upload(yt, video, fset):
    from googleapiclient.http import MediaFileUpload
    title = promosi.judul_fakta(fset, len(fset["id"]) + int(os.environ.get("GITHUB_RUN_NUMBER", "0")))
    desc = ("Mbah Wowo kasih fakta pakai bahasa kuno karangannya sendiri, untung ada yang terjemahin.\n\n" +
            "\n".join(f"{i + 1}. {f['arti']}" for i, f in enumerate(fset["fakta"])) +
            "\n\nFakta mana yang paling bikin kaget? Tulis di komentar.\n\n#faktaunik #fakta #shorts #semestasejengkal")
    req = yt.videos().insert(
        part="snippet,status",
        body={"snippet": {"title": title, "description": desc[:4900],
                          "tags": ["fakta unik", "fakta menarik", "kata mbah wowo", "semesta sejengkal", fset["topik"]],
                          "categoryId": "27", "defaultLanguage": "id", "defaultAudioLanguage": "id"},
              "status": jadwal.status(PRIVACY)},
        media_body=MediaFileUpload(video, chunksize=-1, resumable=True, mimetype="video/mp4"))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp.get("id")
    log(f"Upload sukses: https://youtu.be/{vid} | {title}")
    return vid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--silent", action="store_true", help="no TTS voice (sample)")
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--set", default=None, help="fact set id")
    ap.add_argument("--fps", type=int, default=int(os.environ.get("SEMESTA_FPS", "30")))
    ap.add_argument("--out", default=None)
    ap.add_argument("--seed", type=int, default=0, help="change the look of the scenes (tests)")
    args = ap.parse_args()

    token = os.environ.get("YOUTUBE_TOKEN_JSON_SEMESTA", "").strip()
    if not args.no_upload and not token:
        log("(info) Secret YOUTUBE_TOKEN_JSON_SEMESTA belum diisi, upload dilewati.")
        return 0
    sets = json.load(open(FACTS, encoding="utf-8"))
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"used": [], "n": 0}
    rnd = random.Random(state.get("n", 0) * 7919 + 13)
    fset = next(s for s in sets if s["id"] == args.set) if args.set else pick_set(state, sets, rnd)
    log("set:", fset["id"], fset["judul"])
    scenes = build_script(fset, state.get("n", 0) * 31 + len(fset["id"]))
    for sc in scenes:
        log(f"[{sc['who']}] {sc['narration']}")

    import kokbeda
    import semesta_voice
    from audio_fx import wav_envelope, words_envelope
    os.makedirs(WORK, exist_ok=True)
    kokbeda.MOODS.update({"mbah": ("-12%", "-14Hz"), "arti": ("+8%", "+2Hz")})
    semesta_voice.install(kokbeda)
    data = {"object": "mbahwowo", "scenes": scenes}
    timeline, voice, mix, total = semesta_voice.build_audio(kokbeda, data, WORK, silent=args.silent)
    words = [w for tl in timeline for w in tl["words"]]
    n = int((total + 0.3) * args.fps) + 1
    if args.silent:
        env = words_envelope(words, args.fps, n)
    else:
        env = wav_envelope(voice, args.fps, n)
    # the mouth moves only on Mbah's lines; the translator is off screen
    out = args.out or os.path.join(WORK, f"mbahwowo_{fset['id']}.mp4")
    seed = state.get("n", 0) * 7 + args.seed
    vid = Video(fset, scenes, timeline, env, args.fps, seed=seed)
    peek_i = max(i for i, sc in enumerate(scenes) if sc["type"] == "reveal")      # the last fact, translated
    j = fset["judul"].strip()
    show = pembuka.Teaser(vid, Video(fset, scenes, timeline, env, args.fps, seed=seed), timeline[peek_i]["start"] + 1.2,
                          j + ("" if j.endswith(("?", "!")) else "?!") + " 😱")
    mix = pembuka.audio(mix, WORK)
    pr.render_video(show, words, total + pembuka.T0 + 0.3, out, fps=args.fps, audio=mix, log=log)
    log("video:", out)
    if args.no_upload:
        return 0
    from yt_auth import youtube_client
    yt = youtube_client(token, log=log)
    vid_id = upload(yt, out, fset)
    jadwal.tandai("fakta")
    promosi.fakta(yt, vid_id, fset, WORK)
    state.setdefault("used", []).append(fset["id"])
    state["n"] = state.get("n", 0) + 1
    state.setdefault("history", []).append({"set": fset["id"], "video_id": vid_id})
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
