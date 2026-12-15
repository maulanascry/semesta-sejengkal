"""The island kampung for the parody stories: two neighbours' houses, the villagers, the weather.

Importing this module adds to adegan:
  latar  kampung, kampung.badai, kampung.banjir, kampung.kemarau, kampung.angin, kampung.malam
  aktor  warga_a (caping, orange shirt), warga_b (peci, blue shirt), warga_c (woman, kebaya),
         warga_d (woman, kerudung), mbah (Mbah Wowo, sitting)
  fx     banjir (water rising over the yard), angin (gusts and leaves), panas (heat haze)

The same "tempat" number gives the same two houses in every weather, so a story keeps its place.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import adegan as A
from adegan import SW, SH, W, H, ball, chain, eye, shade, mix, lighten, rgba, gradient, glow

SKIN = [(240, 200, 160), (226, 178, 136), (204, 152, 110), (186, 132, 96)]
LOOK = {
    "warga_a": {"shirt": (240, 128, 40), "pants": (70, 80, 110), "hat": "caping"},
    "warga_b": {"shirt": (50, 120, 220), "pants": (60, 56, 60), "hat": "peci"},
    "warga_c": {"shirt": (236, 110, 150), "pants": (120, 60, 90), "hat": "sanggul", "woman": True},
    "warga_d": {"shirt": (120, 190, 110), "pants": (80, 70, 120), "hat": "kerudung", "woman": True},
}


# ----------------------------------------------------------------------------
# People
# ----------------------------------------------------------------------------
def a_warga(z, ph, r, kind="warga_a"):
    lk = LOOK[kind]
    rr = random.Random(r)
    skin = SKIN[rr.randrange(len(SKIN))]
    w, h = int(z * 0.78), int(z * 1.04)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w / 2
    sw = math.sin(ph * math.tau)
    foot = h - z * 0.04
    # legs (a long skirt for the women)
    if lk.get("woman"):
        d.polygon([(cx - z * 0.15, z * 0.66), (cx + z * 0.15, z * 0.66), (cx + z * 0.2, foot - z * 0.03),
                   (cx - z * 0.2, foot - z * 0.03)], fill=shade(lk["pants"], 0.45))
        d.polygon([(cx - z * 0.13, z * 0.66), (cx + z * 0.13, z * 0.66), (cx + z * 0.17, foot - z * 0.05),
                   (cx - z * 0.17, foot - z * 0.05)], fill=lk["pants"])
        for k in range(3):                                         # batik dots
            for j in range(3):
                x, y = cx - z * 0.09 + j * z * 0.09, z * 0.74 + k * z * 0.07
                d.ellipse((x - z * 0.012, y - z * 0.012, x + z * 0.012, y + z * 0.012), fill=lighten(lk["pants"], 0.4))
    else:
        for s, lift in ((-1, max(0, sw)), (1, max(0, -sw))):
            x = cx + s * z * 0.075
            d.rounded_rectangle((x - z * 0.06, z * 0.68, x + z * 0.06, foot - lift * z * 0.03),
                                radius=int(z * 0.04), fill=shade(lk["pants"], 0.8), outline=shade(lk["pants"], 0.45),
                                width=max(1, int(z * 0.008)))
    for s in (-1, 1):                                               # sandals
        x = cx + s * z * 0.08
        d.ellipse((x - z * 0.075, foot - z * 0.035, x + z * 0.075, foot + z * 0.02), fill=(60, 44, 36))
    # body
    ball(d, cx, z * 0.56, z * 0.19, z * 0.18, lk["shirt"], hi=False)
    d.line((cx, z * 0.42, cx, z * 0.7), fill=shade(lk["shirt"], 0.7), width=max(1, int(z * 0.01)))
    for k in range(3):                                              # buttons
        y = z * (0.48 + k * 0.07)
        d.ellipse((cx + z * 0.02, y, cx + z * 0.04, y + z * 0.02), fill=lighten(lk["shirt"], 0.5))
    # arms: one rests, one waves as they talk
    sx = cx - z * 0.17
    chain(d, [(sx, z * 0.47), (sx - z * 0.06, z * 0.56), (sx - z * 0.05, z * 0.66)], z * 0.045, z * 0.04, lk["shirt"])
    d.ellipse((sx - z * 0.09, z * 0.64, sx - z * 0.01, z * 0.71), fill=skin, outline=shade(skin, 0.6))
    a = -0.9 + 0.35 * sw
    ex, ey = cx + z * 0.17, z * 0.47
    mx, my = ex + math.cos(a + 0.6) * z * 0.12, ey + math.sin(a + 0.6) * z * 0.12 + z * 0.04
    hx, hy = mx + math.cos(a) * z * 0.11, my + math.sin(a) * z * 0.11
    chain(d, [(ex, ey), (mx, my), (hx, hy)], z * 0.045, z * 0.04, lk["shirt"])
    d.ellipse((hx - z * 0.045, hy - z * 0.045, hx + z * 0.045, hy + z * 0.045), fill=skin, outline=shade(skin, 0.6))
    # head
    hcx, hcy = cx, z * 0.27
    hr = z * 0.165
    if lk["hat"] == "sanggul":                                      # hair bun behind
        ball(d, hcx + hr * 0.75, hcy - hr * 0.55, hr * 0.42, hr * 0.42, (40, 30, 30), hi=False)
    if lk["hat"] == "kerudung":
        ball(d, hcx, hcy + hr * 0.15, hr * 1.22, hr * 1.25, lk["shirt"], hi=False)
        d.polygon([(hcx - hr * 1.1, hcy + hr * 0.5), (hcx + hr * 1.1, hcy + hr * 0.5), (hcx + hr * 1.3, hcy + hr * 1.6),
                   (hcx - hr * 1.3, hcy + hr * 1.6)], fill=shade(lk["shirt"], 0.9))
    ball(d, hcx, hcy, hr, hr * 1.02, skin)
    if lk["hat"] in ("peci", "caping"):                             # short hair
        d.chord((hcx - hr, hcy - hr * 1.02, hcx + hr, hcy + hr), 180, 360, fill=(36, 28, 26))
    if lk["hat"] == "sanggul":
        d.chord((hcx - hr * 1.02, hcy - hr * 1.05, hcx + hr * 1.02, hcy + hr * 0.9), 160, 380, fill=(40, 30, 30))
        d.ellipse((hcx + hr * 0.45, hcy - hr * 0.95, hcx + hr * 0.85, hcy - hr * 0.55), fill=(255, 220, 90))
    if lk["hat"] == "kerudung":
        d.chord((hcx - hr * 1.05, hcy - hr * 1.12, hcx + hr * 1.05, hcy + hr * 0.6), 180, 360, fill=lk["shirt"])
    # face
    look = (0.3 * math.sin(ph * math.tau * 0.5), 0.1)
    for s in (-1, 1):
        eye(d, hcx + s * hr * 0.36, hcy + hr * 0.12, hr * 0.2, look)
    if lk.get("woman"):
        for s in (-1, 1):
            d.ellipse((hcx + s * hr * 0.62 - hr * 0.12, hcy + hr * 0.4, hcx + s * hr * 0.62 + hr * 0.12, hcy + hr * 0.55),
                      fill=(240, 140, 140))
    else:
        d.arc((hcx - hr * 0.5, hcy - hr * 0.25, hcx - hr * 0.15, hcy - hr * 0.05), 200, 340, fill=(40, 30, 26),
              width=max(1, int(hr * 0.07)))
        d.arc((hcx + hr * 0.15, hcy - hr * 0.25, hcx + hr * 0.5, hcy - hr * 0.05), 200, 340, fill=(40, 30, 26),
              width=max(1, int(hr * 0.07)))
    mo = 0.12 + 0.1 * max(0, sw)
    d.chord((hcx - hr * 0.28, hcy + hr * 0.42, hcx + hr * 0.28, hcy + hr * (0.42 + mo * 2)), 0, 180, fill=(120, 40, 40))
    # hats
    if lk["hat"] == "caping":
        top = hcy - hr * 1.65
        d.polygon([(hcx - hr * 1.75, hcy - hr * 0.55), (hcx, top), (hcx + hr * 1.75, hcy - hr * 0.55)], fill=(150, 112, 60))
        d.polygon([(hcx - hr * 1.65, hcy - hr * 0.62), (hcx, top + hr * 0.08), (hcx + hr * 0.2, hcy - hr * 0.64)],
                  fill=(222, 186, 116))
        for k in range(1, 4):
            u = k / 4
            d.line([(hcx - hr * 1.75 * u, top + (hcy - hr * 0.55 - top) * u), (hcx + hr * 1.75 * u, top + (hcy - hr * 0.55 - top) * u)],
                   fill=(176, 138, 80), width=max(1, int(hr * 0.05)))
    if lk["hat"] == "peci":
        d.rounded_rectangle((hcx - hr * 0.82, hcy - hr * 1.38, hcx + hr * 0.82, hcy - hr * 0.62), radius=int(hr * 0.2),
                            fill=(30, 30, 34))
        d.rectangle((hcx - hr * 0.6, hcy - hr * 1.3, hcx - hr * 0.2, hcy - hr * 1.15), fill=(70, 70, 80))
    return im


def a_mbah(z, ph, r):
    """Mbah Wowo, sitting on the ground, as a figure in the scene."""
    import mbahwowo
    m = mbahwowo.mbah(0.3 if (ph * 4) % 1 < 0.5 else 0.0, "open", 0.25 * math.sin(ph * math.tau))
    m = m.crop(m.getbbox())
    return m.resize((int(z * m.width / m.height), z), Image.LANCZOS)


for _k in LOOK:
    A.DRAW[_k] = (lambda k: lambda z, ph, r: a_warga(z, ph, r, k))(_k)
    A.MOVE[_k] = "diam"
    A.MAIN[_k] = 1.15
    A.TALL[_k] = 700
A.DRAW["mbah"] = a_mbah
A.MOVE["mbah"] = "diam"
A.MAIN["mbah"] = 1.25
A.TALL["mbah"] = 640


# ----------------------------------------------------------------------------
# The kampung
# ----------------------------------------------------------------------------
def house(d, x, y, s, wall, roof, lit=False, tilt=0.0):
    """A wooden house on stilts. (x, y) = middle of the ground line; tilt leans it (after a storm)."""
    w, hh, st = 330 * s, 190 * s, 70 * s
    dx, dy = 70 * s, -46 * s
    P = lambda px, py: (px + (y - py) * tilt, py)                    # noqa: E731
    base = y - st
    for k in (-0.42, -0.1, 0.22, 0.46):                             # stilts
        d.rectangle((x + k * w - 9 * s, base, x + k * w + 9 * s, y), fill=(92, 62, 40))
    d.polygon([P(x - w / 2, base), P(x + w / 2, base), P(x + w / 2 + dx, base + dy), P(x - w / 2 + dx, base + dy)],
              fill=shade(wall, 0.55))
    front = [P(x - w / 2, base - hh), P(x + w / 2, base - hh), P(x + w / 2, base), P(x - w / 2, base)]
    side = [P(x + w / 2, base - hh), P(x + w / 2 + dx, base - hh + dy), P(x + w / 2 + dx, base + dy), P(x + w / 2, base)]
    d.polygon(side, fill=shade(wall, 0.7))
    d.polygon(front, fill=wall)
    for k in range(1, 7):                                           # planks
        yy = base - hh * k / 7
        d.line([P(x - w / 2, yy), P(x + w / 2, yy)], fill=shade(wall, 0.86), width=max(1, int(3 * s)))
    # gable and roof
    top = base - hh
    apex = (x, top - 120 * s)
    d.polygon([P(x - w / 2, top), P(*apex), P(x + w / 2, top)], fill=shade(wall, 0.92))
    d.polygon([P(*apex), P(apex[0] + dx, apex[1] + dy), P(x + w / 2 + dx + 26 * s, top + dy + 12 * s),
               P(x + w / 2 + 26 * s, top + 12 * s)], fill=shade(roof, 0.82))
    d.line([P(x - w / 2 - 26 * s, top + 12 * s), P(*apex), P(x + w / 2 + 26 * s, top + 12 * s)], fill=roof,
           width=int(22 * s))
    d.line([P(*apex), P(apex[0] + dx, apex[1] + dy)], fill=shade(roof, 1.15), width=int(12 * s))
    # door, window, ladder
    win = (255, 214, 120) if lit else (70, 56, 50)
    d.rectangle([P(x - w * 0.36, base - hh * 0.72), P(x - w * 0.1, base - hh * 0.3)], fill=win)
    d.rectangle([P(x - w * 0.36, base - hh * 0.72), P(x - w * 0.1, base - hh * 0.3)], outline=shade(wall, 0.5),
                width=int(5 * s))
    d.rectangle([P(x + w * 0.08, base - hh * 0.82), P(x + w * 0.32, base)], fill=shade(wall, 0.45))
    for k in range(4):
        yy = base + st * (k + 0.5) / 4
        d.line((x + w * 0.1, yy, x + w * 0.3, yy), fill=(120, 84, 50), width=int(6 * s))
    d.line((x + w * 0.1, base, x + w * 0.06, y), fill=(120, 84, 50), width=int(7 * s))
    d.line((x + w * 0.3, base, x + w * 0.34, y), fill=(120, 84, 50), width=int(7 * s))


def L_kampung(r, v):
    # the place itself comes first from r, so every weather of one story shows the same kampung
    time = r.choice(("pagi", "siang", "siang", "senja"))
    walls = r.sample([(214, 168, 116), (226, 196, 150), (196, 150, 104), (232, 214, 176)], 2)
    roofs = r.sample([(186, 72, 50), (60, 120, 110), (150, 64, 40), (90, 90, 120), (200, 110, 50)], 2)
    palms = [(r.uniform(0, SW), r.uniform(SH * 0.57, SH * 0.62), r.uniform(380, 560)) for _ in range(4)]
    bush = [(r.uniform(0, SW), r.uniform(SH * 0.7, SH * 0.98), r.uniform(70, 130)) for _ in range(7)]
    deco = random.Random(r.random())
    if v in ("badai", "malam"):
        time = "malam"
    if v == "badai" or v == "banjir":
        far = gradient(SW, SH, [(0, (36, 40, 56)), (0.5, (86, 92, 108)), (1, (70, 76, 90))]).convert("RGBA")
        A.clouds(far, deco, 14, 0, SH * 0.45, col=(96, 100, 116), alpha=255)
    elif v == "kemarau":
        far = gradient(SW, SH, [(0, (250, 190, 110)), (0.5, (255, 226, 160)), (1, (250, 236, 200))]).convert("RGBA")
        glow(far, (SW * 0.62 - 330, SH * 0.16 - 330, SW * 0.62 + 330, SH * 0.16 + 330), (255, 240, 200), 90, 230)
        ImageDraw.Draw(far).ellipse((SW * 0.62 - 110, SH * 0.16 - 110, SW * 0.62 + 110, SH * 0.16 + 110), fill=(255, 250, 225))
    else:
        far = A.sky(deco, time).convert("RGBA")
        A.clouds(far, deco, 5, SH * 0.06, SH * 0.32, alpha=200 if time != "malam" else 40)
    d = ImageDraw.Draw(far)
    sea = {"pagi": (70, 160, 210), "siang": (40, 150, 215), "senja": (80, 100, 160), "malam": (24, 34, 70)}[time]
    if v in ("badai", "banjir"):
        sea = (60, 78, 96)
    if v == "kemarau":
        sea = (110, 170, 190)
    d.rectangle((0, SH * 0.47, SW, SH), fill=sea)
    for k in range(3):
        x, w = deco.uniform(0, SW), deco.uniform(160, 340)
        d.ellipse((x - w, SH * 0.47 - w * 0.22, x + w, SH * 0.47 + w * 0.04), fill=mix(sea, (40, 100, 70), 0.55))
    for y in range(int(SH * 0.49), int(SH * 0.56), 20):
        x = deco.uniform(0, SW)
        d.line((x, y, x + deco.uniform(40, 140), y), fill=lighten(sea, 0.25), width=3)

    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    grass = {"kemarau": (206, 176, 112)}.get(v, (112, 168, 84) if time != "malam" else (40, 66, 50))
    if v in ("badai", "banjir"):
        grass = (78, 112, 74)
    sand = (236, 214, 162) if time != "malam" else (120, 112, 96)
    d.polygon([(0, SH * 0.585), (SW, SH * 0.56), (SW, SH), (0, SH)], fill=sand)
    A.hills(d, random.Random(3), SH * 0.62, 12, grass)
    lean = {"badai": 0.45, "angin": 0.6}.get(v, 0.12)
    for x, y, s in palms:
        A.palm(d, x, y, s, lean if x < SW / 2 or v in ("badai", "angin") else -lean)
    if v == "kemarau":                                             # cracked dry ground
        for _ in range(40):
            x, y = deco.uniform(0, SW), deco.uniform(SH * 0.66, SH)
            pts = [(x, y)]
            for _ in range(4):
                x, y = x + deco.uniform(-40, 40), y + deco.uniform(-12, 12)
                pts.append((x, y))
            d.line(pts, fill=(150, 116, 70), width=3)
    d.polygon([(SW * 0.47, SH * 0.63), (SW * 0.53, SH * 0.63), (SW * 0.62, SH), (SW * 0.38, SH)],
              fill=shade(sand, 0.94))                               # the path between the two houses
    lit = time == "malam"
    tilt = 0.0
    house(d, SW * 0.27, SH * 0.69, 1.0, walls[0], roofs[0], lit, tilt)
    house(d, SW * 0.73, SH * 0.69, 1.0, walls[1], roofs[1], lit, tilt)
    for k in range(9):                                              # bamboo fence between the yards
        x = SW * 0.5 + (k - 4) * 12
        d.rectangle((x - 4, SH * 0.66 - 40, x + 4, SH * 0.66 + 30), fill=(196, 170, 100))
    d.line((SW * 0.5 - 54, SH * 0.66 - 20, SW * 0.5 + 54, SH * 0.66 - 20), fill=(170, 140, 80), width=6)
    for x, y, s in bush:
        A.ball(d, x, y, s, s * 0.6, shade(grass, 0.85), outline=False, hi=False)
    fx = {"badai": ["hujan", "kilat", "angin"], "banjir": ["hujan", "banjir"], "kemarau": ["panas"],
          "angin": ["angin"], "malam": ["bintang", "kunang"]}.get(v, ["debu_cahaya"])
    info = {"floor": SH * 0.8, "fx": fx}
    if v == "banjir":
        info["banjir"] = (SH * 0.86, SH * 0.66)
    return far.convert("RGB"), ground, None, info


A.LATAR["kampung"] = L_kampung


# ----------------------------------------------------------------------------
# Weather effects
# ----------------------------------------------------------------------------
def _world_to_screen_y(scene, cam, wy):
    cx, cy, z = cam
    vh = SH / z
    ly = min(max(cy, vh / 2), SH - vh / 2)
    return (wy - (ly - vh / 2)) * W / (SW / z)


def fx_banjir(scene, img, t, cam):
    lo, hi = scene.info.get("banjir", (SH * 0.86, SH * 0.7))
    u = min(1.0, t / max(1.0, scene.dur * 0.85))
    wy = lo + (hi - lo) * (u * u * (3 - 2 * u))
    y = _world_to_screen_y(scene, cam, wy)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = [(x, y + 10 * math.sin(x / 70 + t * 3)) for x in range(0, W + 30, 30)]
    d.polygon(pts + [(W, H), (0, H)], fill=(92, 124, 140, 196))
    d.line(pts, fill=(220, 236, 240, 220), width=6)
    r = random.Random(11)
    for k in range(30):
        x = (r.uniform(0, W) + t * r.uniform(-40, 40)) % W
        yy = y + r.uniform(20, H - y if H > y else 40)
        if yy < H:
            d.line((x - 22, yy, x + 22, yy), fill=(200, 220, 230, 120), width=3)
    img.alpha_composite(lay)


def fx_angin(scene, img, t, cam):
    d = ImageDraw.Draw(img)
    r = random.Random(5)
    for k in range(26):
        y = r.uniform(0, H)
        x = (r.uniform(0, W * 1.5) + t * r.uniform(900, 1500)) % (W * 1.5) - W * 0.25
        L = r.uniform(120, 300)
        d.line((x, y, x - L, y + math.sin(t * 4 + k) * 10), fill=(255, 255, 255, 110), width=3)
    for k in range(14):
        x = (r.uniform(0, W) + t * r.uniform(500, 900)) % (W + 100) - 50
        y = r.uniform(H * 0.2, H * 0.8) + math.sin(t * 5 + k) * 60
        a = t * 8 + k
        s = 16
        pts = [(x + math.cos(a) * s, y + math.sin(a) * s * 0.4), (x - math.cos(a) * s, y - math.sin(a) * s * 0.4),
               (x - math.sin(a) * 5, y + math.cos(a) * 5)]
        d.polygon(pts, fill=(80, 160, 70, 220))


def fx_panas(scene, img, t, cam):
    arr = np.array(img)
    h = arr.shape[0]
    out = arr.copy()
    for y in range(int(h * 0.55), h, 3):
        sh = int(3 * math.sin(y / 18 + t * 6))
        if sh:
            out[y:y + 3] = np.roll(arr[y:y + 3], sh, axis=1)
    img.paste(Image.fromarray(out))
    lay = Image.new("RGBA", img.size, (255, 200, 120, 26))
    img.alpha_composite(lay)


A.FX_EXTRA.update({"banjir": fx_banjir, "angin": fx_angin, "panas": fx_panas})
