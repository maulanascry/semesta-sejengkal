"""Adegan: 2.5D miniature scenes drawn fresh for every fact.

Each fact in data/fakta.json carries an "adegan" spec: a setting (latar) and the things in it (aktor).
The scene is built from code, never from stock pictures, and a seed changes the time of day, colours,
where things stand, which way they swim and which camera move is used. So the same fact never looks the
same twice, and a new fact only needs a new spec (or none: it falls back to a guess from its emoji).

Two shots per fact:
  lebar  - establishing shot while Mbah Wowo speaks (wide, slow pan, things moving around)
  dekat  - close-up while the translator speaks (the main subject big, background soft like a macro lens)
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
SW, SH = 1240, 2204                         # scene canvas; the camera looks at a part of it


# ----------------------------------------------------------------------------
# colour helpers
# ----------------------------------------------------------------------------
def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lighten(c, t):
    return mix(c, (255, 255, 255), t)


def rgba(c, a):
    return (c[0], c[1], c[2], int(a))


def gradient(w, h, stops):
    """Vertical gradient from [(pos, colour), ...]."""
    ys = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, 3))
    pos = [p for p, _ in stops]
    for ch in range(3):
        out[:, ch] = np.interp(ys[:, 0], pos, [c[ch] for _, c in stops])
    arr = np.repeat(out[:, None, :], w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def glow(img, box, col, blur, alpha):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse(box, fill=rgba(col, alpha))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))


def ball(d, cx, cy, rx, ry, col, outline=True, hi=True):
    """A shaded rounded shape: dark rim, body, soft highlight top-left. The 2.5D look."""
    if outline:
        o = max(2, int(min(rx, ry) * 0.08))
        d.ellipse((cx - rx - o, cy - ry - o, cx + rx + o, cy + ry + o), fill=shade(col, 0.45))
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=shade(col, 0.74))
    d.ellipse((cx - rx * 0.94, cy - ry * 0.96, cx + rx * 0.82, cy + ry * 0.78), fill=col)
    if hi:
        d.ellipse((cx - rx * 0.62, cy - ry * 0.7, cx - rx * 0.05, cy - ry * 0.18), fill=lighten(col, 0.35))
        d.ellipse((cx - rx * 0.5, cy - ry * 0.6, cx - rx * 0.28, cy - ry * 0.38), fill=lighten(col, 0.7))


def chain(d, pts, r0, r1, col, outline=True):
    """Thick tapering tube along points (tentacles, trunks, necks, worms)."""
    n = len(pts)
    if outline:
        for i, (x, y) in enumerate(pts):
            r = r0 + (r1 - r0) * i / max(1, n - 1) + max(2, r0 * 0.12)
            d.ellipse((x - r, y - r, x + r, y + r), fill=shade(col, 0.45))
    for i, (x, y) in enumerate(pts):
        r = r0 + (r1 - r0) * i / max(1, n - 1)
        d.ellipse((x - r, y - r, x + r, y + r), fill=shade(col, 0.8))
    for i, (x, y) in enumerate(pts):
        r = (r0 + (r1 - r0) * i / max(1, n - 1)) * 0.72
        d.ellipse((x - r - r * 0.25, y - r - r * 0.25, x + r - r * 0.25, y + r - r * 0.25), fill=col)


def eye(d, x, y, r, look=(0.25, 0.0), white=(250, 250, 250)):
    d.ellipse((x - r * 1.15, y - r * 1.15, x + r * 1.15, y + r * 1.15), fill=(30, 24, 26))
    d.ellipse((x - r, y - r, x + r, y + r), fill=white)
    px, py = x + look[0] * r, y + look[1] * r
    d.ellipse((px - r * 0.58, py - r * 0.58, px + r * 0.58, py + r * 0.58), fill=(24, 20, 22))
    d.ellipse((px - r * 0.42, py - r * 0.5, px - r * 0.1, py - r * 0.18), fill=(255, 255, 255))


# ----------------------------------------------------------------------------
# Actors. Each drawer gets a 2x canvas size and draws centred; returns the image.
# ----------------------------------------------------------------------------
PAL_FISH = [((255, 140, 40), (255, 255, 255)), ((60, 150, 255), (255, 220, 60)), ((255, 220, 60), (40, 40, 60)),
            ((240, 80, 120), (255, 200, 220)), ((80, 210, 170), (20, 90, 120)), ((170, 110, 255), (255, 230, 120))]


def a_ikan(z, ph, r):
    c, stripe = PAL_FISH[r % len(PAL_FISH)]
    im = Image.new("RGBA", (z * 2, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy, L, h = z * 1.08, z / 2, z * 0.62, z * 0.32
    wig = math.sin(ph * 2 * math.pi) * h * 0.55
    tail = [(cx - L * 0.8, cy), (cx - L * 1.45, cy - h * 0.95 + wig), (cx - L * 1.3, cy + wig * 0.2),
            (cx - L * 1.45, cy + h * 0.95 + wig)]
    d.polygon([(x, y) for x, y in tail], fill=shade(c, 0.45))
    d.polygon([(x + 4, y) for x, y in tail], fill=shade(c, 0.85))
    d.polygon([(cx - L * 0.2, cy - h * 0.8), (cx + L * 0.25, cy - h * 1.45), (cx + L * 0.45, cy - h * 0.7)],
              fill=shade(c, 0.6))
    ball(d, cx, cy, L, h, c)
    for k in (0.15, -0.35):
        x = cx + L * k
        d.chord((x - h * 0.16, cy - h * 0.92, x + h * 0.16, cy + h * 0.92), 0, 360, fill=rgba(stripe, 220))
    d.polygon([(cx - L * 0.05, cy + h * 0.2), (cx - L * 0.45, cy + h * 0.75 - wig * 0.3), (cx - L * 0.35, cy + h * 0.2)],
              fill=shade(c, 0.7))
    eye(d, cx + L * 0.58, cy - h * 0.18, h * 0.26)
    d.arc((cx + L * 0.7, cy + h * 0.05, cx + L * 0.95, cy + h * 0.35), 100, 220, fill=shade(c, 0.4), width=max(2, z // 60))
    return im


def a_gurita(z, ph, r):
    c = [(226, 92, 110), (190, 90, 200), (240, 130, 70)][r % 3]
    im = Image.new("RGBA", (z * 2, z * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z, z * 0.72
    for k in range(8):
        base = -0.9 + k * 1.8 / 7
        pts = []
        for i in range(22):
            u = i / 21
            ang = math.pi / 2 + base * 1.25 + 0.55 * math.sin(ph * 2 * math.pi + k * 0.8 + u * 4) * u
            rad = z * 0.18 + u * z * 0.78
            pts.append((cx + math.cos(ang) * rad * (1.15 if k in (0, 7) else 1), cy + z * 0.18 + math.sin(ang) * rad))
        chain(d, pts, z * 0.085, z * 0.025, shade(c, 0.95))
        for i in range(3, 20, 4):
            x, y = pts[i]
            s = z * 0.018
            d.ellipse((x - s, y - s, x + s, y + s), fill=lighten(c, 0.55))
    ball(d, cx, cy - z * 0.1, z * 0.36, z * 0.44, c)
    for x in (-0.16, 0.16):
        eye(d, cx + z * x, cy + z * 0.1, z * 0.085, (0.2, 0.15))
    for k in range(5):
        x, y = cx + z * (-0.18 + k * 0.09), cy - z * 0.35 + (k % 2) * z * 0.08
        d.ellipse((x - z * 0.03, y - z * 0.03, x + z * 0.03, y + z * 0.03), fill=shade(c, 0.7))
    return im


def a_kuda_laut(z, ph, r):
    c = [(255, 196, 60), (255, 130, 90), (120, 200, 210)][r % 3]
    im = Image.new("RGBA", (z, z * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = z * 0.5
    pts = []
    for i in range(40):
        u = i / 39
        x = cx + z * 0.16 * math.sin(u * 3.2 + 0.6) + (z * 0.18 * (u - 0.75) * 4 * math.sin(u * 9) if u > 0.75 else 0)
        y = z * 0.42 + u * z * 1.3
        pts.append((x, y))
    # curled tail
    for i in range(16):
        a = i / 15 * 4.2
        pts.append((pts[39][0] - z * 0.1 + z * 0.12 * math.cos(a) * (1 - i / 22),
                    pts[39][1] + z * 0.08 * math.sin(a) * (1 - i / 22)))
    fin = math.sin(ph * 2 * math.pi * 3) * z * 0.04
    bxp, byp = pts[14]
    d.polygon([(bxp - z * 0.1, byp - z * 0.12), (bxp - z * 0.3 + fin, byp), (bxp - z * 0.1, byp + z * 0.14)],
              fill=shade(c, 0.7))
    chain(d, pts, z * 0.2, z * 0.03, c)
    for i in range(4, 40, 4):
        x, y = pts[i]
        d.line((x - z * 0.12, y, x + z * 0.08, y + z * 0.02), fill=shade(c, 0.62), width=max(2, z // 50))
    # head and snout
    ball(d, cx + z * 0.05, z * 0.32, z * 0.17, z * 0.15, c)
    d.polygon([(cx + z * 0.14, z * 0.3), (cx + z * 0.45, z * 0.38), (cx + z * 0.45, z * 0.46), (cx + z * 0.14, z * 0.42)],
              fill=shade(c, 0.85))
    for k in range(3):
        d.polygon([(cx - z * 0.05 + k * z * 0.06, z * 0.2), (cx - z * 0.02 + k * z * 0.06, z * 0.08),
                   (cx + z * 0.02 + k * z * 0.06, z * 0.2)], fill=shade(c, 0.75))
    eye(d, cx + z * 0.08, z * 0.3, z * 0.055)
    return im


def a_bintang_laut(z, ph, r):
    c = [(255, 120, 70), (240, 70, 90), (255, 170, 60), (150, 90, 220)][r % 4]
    im = Image.new("RGBA", (z, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z / 2, z / 2
    rot = math.sin(ph * 2 * math.pi) * 0.05

    def star(rad, inner, col, dx=0, dy=0):
        pts = []
        for k in range(10):
            a = -math.pi / 2 + rot + k * math.pi / 5
            rr = rad if k % 2 == 0 else rad * inner
            pts.append((cx + dx + math.cos(a) * rr, cy + dy + math.sin(a) * rr))
        d.polygon(pts, fill=col)
        for k in range(0, 10, 2):
            x, y = pts[k]
            s = rad * 0.12
            d.ellipse((x - s, y - s, x + s, y + s), fill=col)
    star(z * 0.47, 0.45, shade(c, 0.45))
    star(z * 0.44, 0.45, shade(c, 0.78))
    star(z * 0.4, 0.45, c, -z * 0.015, -z * 0.02)
    rr = random.Random(r)
    for k in range(5):
        a = -math.pi / 2 + rot + k * 2 * math.pi / 5
        for j in range(1, 5):
            x, y = cx + math.cos(a) * z * 0.08 * j, cy + math.sin(a) * z * 0.08 * j
            s = z * 0.018
            d.ellipse((x - s, y - s, x + s, y + s), fill=lighten(c, 0.5))
    s = z * 0.05
    d.ellipse((cx - s, cy - s, cx + s, cy + s), fill=lighten(c, 0.3))
    return im


def _shark_like(z, ph, body, belly, nose, dorsal, length=1.0, mottles=False, thick=0.24):
    im = Image.new("RGBA", (int(z * 2.2 * length), z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    L, h = z * 0.95 * length, z * thick
    cx, cy = im.width / 2 + z * 0.05, z / 2
    wig = math.sin(ph * 2 * math.pi) * h * 0.6
    d.polygon([(cx - L * 0.85, cy), (cx - L * 1.12, cy - h * 1.5 + wig), (cx - L * 1.0, cy + wig * 0.3),
               (cx - L * 1.1, cy + h * 1.2 + wig)], fill=shade(body, 0.7))
    d.polygon([(cx - L * 0.1, cy - h * 0.8), (cx + dorsal[0] * L, cy - h * dorsal[1]), (cx + L * 0.2, cy - h * 0.7)],
              fill=shade(body, 0.62))
    ball(d, cx, cy, L, h, body)
    d.pieslice((cx - L * 0.92, cy - h * 0.6, cx + L * 0.92, cy + h * 0.95), 10, 170, fill=belly)
    d.polygon([(cx + L * 0.7, cy - h * 0.6), (cx + L * (1.0 + nose), cy + h * 0.05), (cx + L * 0.7, cy + h * 0.6)],
              fill=body)
    d.polygon([(cx + L * 0.1, cy + h * 0.3), (cx - L * 0.12, cy + h * 1.4), (cx - L * 0.15, cy + h * 0.4)],
              fill=shade(body, 0.66))
    if mottles:
        rr = random.Random(5)
        for _ in range(26):
            x, y = cx + rr.uniform(-L * 0.8, L * 0.6), cy + rr.uniform(-h * 0.7, h * 0.1)
            s = rr.uniform(0.02, 0.05) * z
            d.ellipse((x - s, y - s, x + s, y + s), fill=lighten(body, 0.25))
    eye(d, cx + L * 0.72, cy - h * 0.12, h * 0.16, (0.3, 0.0), white=(235, 235, 235))
    return im, d, cx, cy, L, h


def a_hiu(z, ph, r):
    im, d, cx, cy, L, h = _shark_like(z, ph, (112, 132, 150), (232, 236, 238), 0.16, (-0.05, 2.6))
    for k in range(4):
        x = cx + L * (0.45 - k * 0.06)
        d.line((x, cy - h * 0.2, x - L * 0.02, cy + h * 0.35), fill=(80, 94, 108), width=max(2, z // 60))
    d.arc((cx + L * 0.72, cy + h * 0.05, cx + L * 1.0, cy + h * 0.5), 20, 140, fill=(60, 60, 70), width=max(2, z // 55))
    return im


def a_lumba(z, ph, r):
    im, d, cx, cy, L, h = _shark_like(z, ph, (110, 150, 196), (226, 236, 246), 0.22, (-0.15, 2.0))
    d.arc((cx + L * 0.78, cy - h * 0.1, cx + L * 1.12, cy + h * 0.45), 20, 150, fill=(50, 60, 90), width=max(2, z // 50))
    return im


def a_paus(z, ph, r):
    im, d, cx, cy, L, h = _shark_like(z, ph, (70, 104, 150), (150, 176, 206), 0.05, (-0.62, 1.4), 1.6, True, 0.34)
    for k in range(6):
        y = cy + h * (0.35 + k * 0.08)
        d.line((cx + L * 0.25, y, cx + L * 0.85, y - h * 0.05), fill=(110, 134, 166), width=max(2, z // 70))
    return im


def a_pari(z, ph, r):
    im = Image.new("RGBA", (z * 2, z * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z, z
    flap = math.sin(ph * 2 * math.pi) * z * 0.28
    top = (52, 60, 78)
    d.line((cx - z * 0.1, cy + z * 0.1, cx - z * 0.95, cy + z * 0.35), fill=(40, 46, 60), width=max(3, z // 40))
    wing = [(cx + z * 0.45, cy), (cx + z * 0.05, cy - z * 0.95 - flap), (cx - z * 0.25, cy - z * 0.35),
            (cx - z * 0.4, cy), (cx - z * 0.25, cy + z * 0.35), (cx + z * 0.05, cy + z * 0.95 + flap)]
    d.polygon([(x + 6, y + 8) for x, y in wing], fill=(30, 34, 46))
    d.polygon(wing, fill=top)
    d.polygon([(cx + z * 0.3, cy), (cx + z * 0.03, cy - z * 0.7 - flap * 0.8), (cx - z * 0.15, cy - z * 0.2)],
              fill=lighten(top, 0.12))
    for s in (-1, 1):
        d.polygon([(cx + z * 0.42, cy + s * z * 0.08), (cx + z * 0.62, cy + s * z * 0.12),
                   (cx + z * 0.45, cy + s * z * 0.18)], fill=(40, 46, 60))
        d.ellipse((cx + z * 0.36 - z * 0.03, cy + s * z * 0.14 - z * 0.03, cx + z * 0.36 + z * 0.03,
                   cy + s * z * 0.14 + z * 0.03), fill=(240, 240, 240))
    d.polygon([(cx + z * 0.3, cy - z * 0.5 - flap * 0.6), (cx + z * 0.1, cy - z * 0.25), (cx + z * 0.25, cy - z * 0.3)],
              fill=(230, 234, 240))
    return im.rotate(90, resample=Image.BICUBIC)


def a_kupu(z, ph, r):
    c = [((255, 150, 40), (40, 30, 30)), ((70, 140, 255), (20, 30, 70)), ((240, 90, 170), (90, 20, 60)),
         ((255, 220, 70), (60, 50, 20))][r % 4]
    im = Image.new("RGBA", (z, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z / 2, z / 2
    k = 0.25 + 0.75 * abs(math.cos(ph * 2 * math.pi))
    for s in (-1, 1):
        for (ox, oy, rx, ry) in ((0.24, -0.14, 0.22, 0.2), (0.17, 0.15, 0.15, 0.14)):
            x = cx + s * z * ox * k
            ball(d, x, cy + z * oy, z * rx * k, z * ry, c[0], hi=False)
            d.ellipse((x - z * 0.05 * k, cy + z * oy - z * 0.05, x + z * 0.05 * k, cy + z * oy + z * 0.05),
                      fill=c[1])
            d.ellipse((x + s * z * 0.1 * k - z * 0.025, cy + z * oy - z * 0.1, x + s * z * 0.1 * k + z * 0.025,
                       cy + z * oy - z * 0.05), fill=(255, 255, 255))
    d.ellipse((cx - z * 0.035, cy - z * 0.24, cx + z * 0.035, cy + z * 0.24), fill=(40, 30, 30))
    for s in (-1, 1):
        d.line((cx, cy - z * 0.22, cx + s * z * 0.12, cy - z * 0.42), fill=(40, 30, 30), width=max(2, z // 70))
        d.ellipse((cx + s * z * 0.12 - 4, cy - z * 0.42 - 4, cx + s * z * 0.12 + 4, cy - z * 0.42 + 4), fill=(40, 30, 30))
    return im


def a_lebah(z, ph, r):
    im = Image.new("RGBA", (z, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z / 2, z * 0.55
    k = 0.3 + 0.7 * abs(math.cos(ph * 2 * math.pi * 3))
    for s in (-1, 1):
        d.ellipse((cx - z * 0.05 + s * z * 0.02 - z * 0.13, cy - z * 0.22 - z * 0.28 * k,
                   cx - z * 0.05 + s * z * 0.02 + z * 0.13, cy - z * 0.18), fill=(220, 240, 255, 170),
                  outline=(150, 170, 190, 200), width=2)
    ball(d, cx, cy, z * 0.3, z * 0.22, (255, 200, 40))
    for x in (-0.08, 0.08):
        d.chord((cx + z * x - z * 0.05, cy - z * 0.21, cx + z * x + z * 0.05, cy + z * 0.21), 0, 360, fill=(40, 30, 26))
    ball(d, cx + z * 0.3, cy - z * 0.04, z * 0.13, z * 0.12, (60, 46, 36))
    eye(d, cx + z * 0.34, cy - z * 0.07, z * 0.04)
    d.polygon([(cx - z * 0.29, cy - z * 0.03), (cx - z * 0.4, cy), (cx - z * 0.29, cy + z * 0.04)], fill=(40, 30, 26))
    return im


def a_semut(z, ph, r):
    im = Image.new("RGBA", (z * 2, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (120, 40, 30)
    cx, cy = z, z * 0.5
    for leg in range(3):
        for s in (-1, 1):
            sw = math.sin(ph * 2 * math.pi + leg * 2 + (s > 0) * math.pi) * z * 0.12
            x0 = cx + (leg - 1) * z * 0.12
            d.line((x0, cy, x0 + sw + (leg - 1) * z * 0.15, cy + z * 0.36), fill=(60, 20, 16), width=max(3, z // 40))
    ball(d, cx - z * 0.48, cy - z * 0.02, z * 0.3, z * 0.22, c)
    ball(d, cx, cy - z * 0.04, z * 0.17, z * 0.12, c)
    ball(d, cx + z * 0.36, cy - z * 0.1, z * 0.2, z * 0.18, c)
    for s in (0, 1):
        d.line((cx + z * 0.45, cy - z * 0.2, cx + z * (0.62 + s * 0.1), cy - z * (0.45 - s * 0.05)), fill=(60, 20, 16),
               width=max(3, z // 45))
    # breathing holes (spiracles) along the body: the fact
    for k in range(5):
        x = cx - z * 0.66 + k * z * 0.11
        d.ellipse((x - z * 0.018, cy - z * 0.02, x + z * 0.018, cy + z * 0.016), fill=(255, 220, 160))
    eye(d, cx + z * 0.45, cy - z * 0.13, z * 0.045)
    return im


def a_cacing(z, ph, r):
    im = Image.new("RGBA", (z * 2, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (226, 130, 140)
    pts = [(z * 0.2 + i * z * 0.04, z * 0.5 + math.sin(i * 0.32 - ph * 2 * math.pi) * z * 0.12) for i in range(40)]
    chain(d, pts, z * 0.09, z * 0.1, c)
    for i in range(3, 38, 3):
        x, y = pts[i]
        d.arc((x - z * 0.02, y - z * 0.09, x + z * 0.02, y + z * 0.09), 270, 90, fill=shade(c, 0.7), width=max(2, z // 70))
    x, y = pts[-8]
    d.rounded_rectangle((x - z * 0.07, y - z * 0.11, x + z * 0.07, y + z * 0.11), radius=z * 0.05, fill=lighten(c, 0.15))
    return im


def a_gajah(z, ph, r):
    im = Image.new("RGBA", (z * 2, int(z * 1.6)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (150, 150, 158)
    cx, cy = z * 0.9, z * 0.75
    step = math.sin(ph * 2 * math.pi)
    for k, (x, s) in enumerate(((-0.45, 1), (-0.15, -1), (0.2, 1), (0.48, -1))):
        lift = max(0, s * step) * z * 0.05
        col = shade(c, 0.82 if k % 2 else 0.95)
        d.rounded_rectangle((cx + z * x - z * 0.11, cy + z * 0.1, cx + z * x + z * 0.11, cy + z * 0.72 - lift),
                            radius=z * 0.06, fill=col, outline=shade(c, 0.5), width=max(2, z // 60))
    ball(d, cx, cy, z * 0.62, z * 0.4, c)
    d.line((cx - z * 0.6, cy - z * 0.05, cx - z * 0.75, cy + z * 0.3), fill=shade(c, 0.6), width=max(3, z // 40))
    hx, hy = cx + z * 0.62, cy - z * 0.12
    flap = math.sin(ph * 2 * math.pi * 2) * z * 0.04
    ball(d, hx - z * 0.12 - flap, hy + z * 0.02, z * 0.26, z * 0.3, shade(c, 0.95))
    ball(d, hx + z * 0.05, hy - z * 0.02, z * 0.26, z * 0.25, c)
    trunk = [(hx + z * 0.22 + math.sin(u * 2.6) * z * 0.1 + u * z * 0.12, hy + z * 0.05 + u * z * 0.6)
             for u in [i / 20 for i in range(21)]]
    chain(d, trunk, z * 0.08, z * 0.045, c)
    d.polygon([(hx + z * 0.14, hy + z * 0.14), (hx + z * 0.4, hy + z * 0.3), (hx + z * 0.16, hy + z * 0.22)],
              fill=(248, 242, 226))
    eye(d, hx + z * 0.12, hy - z * 0.07, z * 0.045)
    return im


def a_jerapah(z, ph, r):
    im = Image.new("RGBA", (int(z * 1.4), int(z * 2.2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (232, 178, 92)
    sp = (150, 92, 44)
    cx, cy = z * 0.55, z * 1.45
    step = math.sin(ph * 2 * math.pi)
    for k, x in enumerate((-0.28, -0.12, 0.18, 0.32)):
        d.rounded_rectangle((cx + z * x - z * 0.05, cy, cx + z * x + z * 0.05, cy + z * 0.68 - (k % 2) * max(0, step) * z * 0.04),
                            radius=z * 0.03, fill=shade(c, 0.9 if k % 2 else 1.0), outline=shade(c, 0.5), width=2)
    nod = math.sin(ph * 2 * math.pi) * z * 0.03
    neck = [(cx + z * 0.25 + u * z * 0.2, cy - z * 0.05 - u * z * 1.0) for u in [i / 16 for i in range(17)]]
    chain(d, neck, z * 0.1, z * 0.07, c)
    ball(d, cx, cy, z * 0.42, z * 0.24, c)
    rr = random.Random(2)
    for _ in range(14):
        x, y = cx + rr.uniform(-0.33, 0.33) * z, cy + rr.uniform(-0.15, 0.12) * z
        s = rr.uniform(0.04, 0.07) * z
        d.rounded_rectangle((x - s, y - s * 0.8, x + s, y + s * 0.8), radius=s * 0.4, fill=sp)
    for i in range(2, 16, 3):
        x, y = neck[i]
        d.rounded_rectangle((x - z * 0.04, y - z * 0.03, x + z * 0.04, y + z * 0.03), radius=6, fill=sp)
    hx, hy = neck[-1][0] + z * 0.06, neck[-1][1] - z * 0.02 + nod
    for s in (-1, 1):
        d.line((hx - z * 0.02 + s * z * 0.04, hy - z * 0.08, hx - z * 0.02 + s * z * 0.05, hy - z * 0.2), fill=sp, width=max(3, z // 40))
        d.ellipse((hx - z * 0.02 + s * z * 0.05 - 6, hy - z * 0.24, hx - z * 0.02 + s * z * 0.05 + 6, hy - z * 0.18), fill=sp)
    ball(d, hx, hy, z * 0.16, z * 0.1, c)
    # the long blue-black tongue: the fact
    tongue = [(hx + z * 0.15 + u * z * 0.25, hy + z * 0.04 + math.sin(u * 3 + ph * 6) * z * 0.04) for u in
              [i / 10 for i in range(11)]]
    chain(d, tongue, z * 0.025, z * 0.02, (52, 56, 96), outline=False)
    eye(d, hx + z * 0.03, hy - z * 0.03, z * 0.03)
    return im


def a_burung(z, ph, r, plume=False):
    body = (120, 70, 40) if plume else [(230, 70, 60), (60, 160, 230), (250, 200, 60)][r % 3]
    im = Image.new("RGBA", (z * 2, z * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z, z * 0.8
    if plume:                                               # cendrawasih: golden plumes fanning out
        spread = 0.6 + 0.4 * math.sin(ph * 2 * math.pi)
        for k in range(14):
            a = math.pi * (0.62 + 0.36 * (k / 13 - 0.5) * spread * 2)
            pts = [(cx - z * 0.1 + math.cos(a) * z * u * 0.9 - u * u * z * 0.2,
                    cy + z * 0.1 + math.sin(a) * z * u * 0.9 + u * u * z * 0.15) for u in [i / 18 for i in range(19)]]
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                d.line((x1, y1, x2, y2), fill=(255, 214, 90), width=max(3, z // 30))
                d.line((x1, y1 - 3, x2, y2 - 3), fill=(255, 240, 170), width=max(1, z // 70))
    flap = math.sin(ph * 2 * math.pi * (1 if plume else 3)) * z * 0.25
    ball(d, cx, cy, z * 0.3, z * 0.24, body)
    d.polygon([(cx - z * 0.1, cy - z * 0.05), (cx - z * 0.4, cy - z * 0.35 - flap), (cx + z * 0.15, cy - z * 0.1)],
              fill=shade(body, 0.75))
    head = (60, 140, 70) if plume else body
    ball(d, cx + z * 0.26, cy - z * 0.22, z * 0.15, z * 0.14, head)
    if plume:
        d.ellipse((cx + z * 0.14, cy - z * 0.27, cx + z * 0.32, cy - z * 0.14), fill=(250, 220, 80))
    d.polygon([(cx + z * 0.38, cy - z * 0.25), (cx + z * 0.55, cy - z * 0.2), (cx + z * 0.38, cy - z * 0.16)],
              fill=(250, 190, 60))
    eye(d, cx + z * 0.3, cy - z * 0.26, z * 0.04)
    return im


def a_cendrawasih(z, ph, r):
    return a_burung(z, ph, r, plume=True)


def a_bambu(z, ph, r, grow=1.0):
    im = Image.new("RGBA", (z, int(z * 2.4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    base = im.height - 4
    for k, (x, g) in enumerate(((0.3, 1.0), (0.55, 0.8), (0.75, 0.92))):
        top = base - (im.height - 20) * g * grow
        c = [(130, 180, 70), (110, 160, 60), (150, 196, 80)][k]
        X = z * x
        d.rectangle((X - z * 0.06, top, X + z * 0.06, base), fill=shade(c, 0.7))
        d.rectangle((X - z * 0.05, top, X + z * 0.03, base), fill=c)
        d.rectangle((X - z * 0.03, top, X - z * 0.01, base), fill=lighten(c, 0.3))
        y = base
        while y > top + 10:
            d.rectangle((X - z * 0.07, y - 6, X + z * 0.07, y + 2), fill=shade(c, 0.6))
            y -= z * 0.3
        for j in range(3):
            ly = top + j * z * 0.18 + 10
            sway = math.sin(ph * 2 * math.pi + j + k) * z * 0.03
            s = -1 if (j + k) % 2 else 1
            d.polygon([(X, ly), (X + s * z * 0.35 + sway, ly - z * 0.05), (X + s * z * 0.3 + sway, ly + z * 0.04)],
                      fill=(90, 160, 70))
    return im


def a_rafflesia(z, ph, r):
    im = Image.new("RGBA", (z * 2, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z, z * 0.55
    red = (196, 48, 40)
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        px, py = cx + math.cos(a) * z * 0.48, cy + math.sin(a) * z * 0.26
        ball(d, px, py, z * 0.34, z * 0.2, red)
        rr = random.Random(k)
        for _ in range(10):
            x, y = px + rr.uniform(-0.22, 0.22) * z, py + rr.uniform(-0.12, 0.1) * z
            s = rr.uniform(0.015, 0.03) * z
            d.ellipse((x - s, y - s * 0.7, x + s, y + s * 0.7), fill=(250, 226, 206))
    d.ellipse((cx - z * 0.32, cy - z * 0.2, cx + z * 0.32, cy + z * 0.18), fill=(120, 26, 24))
    d.ellipse((cx - z * 0.25, cy - z * 0.15, cx + z * 0.25, cy + z * 0.1), fill=(60, 14, 14))
    for k in range(9):
        a = k / 9 * 2 * math.pi
        x, y = cx + math.cos(a) * z * 0.15, cy + math.sin(a) * z * 0.06 - z * 0.03
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(200, 150, 140))
    return im


def a_bunga_bangkai(z, ph, r):
    im = Image.new("RGBA", (z, int(z * 2.2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = z / 2
    base = im.height - 10
    d.polygon([(cx - z * 0.45, base - z * 0.55), (cx, base), (cx + z * 0.45, base - z * 0.55), (cx + z * 0.3, base - z * 0.62),
               (cx, base - z * 0.5), (cx - z * 0.3, base - z * 0.62)], fill=(110, 30, 60))
    d.polygon([(cx - z * 0.4, base - z * 0.58), (cx, base - z * 0.06), (cx + z * 0.4, base - z * 0.58),
               (cx, base - z * 0.46)], fill=(150, 46, 80))
    d.polygon([(cx - z * 0.13, base - z * 0.5), (cx - z * 0.05, 30), (cx + z * 0.05, 30), (cx + z * 0.13, base - z * 0.5)],
              fill=(214, 186, 96))
    d.polygon([(cx - z * 0.08, base - z * 0.5), (cx - z * 0.02, 40), (cx + z * 0.0, 40), (cx - z * 0.02, base - z * 0.5)],
              fill=(240, 220, 140))
    d.rectangle((cx - z * 0.08, base - z * 0.1, cx + z * 0.08, base), fill=(80, 120, 60))
    return im


PLANET = {
    "venus": ((236, 200, 130), [(250, 226, 170), (214, 170, 100)]),
    "jupiter": ((214, 170, 120), [(240, 214, 176), (180, 120, 80), (230, 196, 150), (160, 100, 70)]),
    "bumi": ((50, 110, 210), None),
    "bulan": ((190, 188, 182), None),
    "matahari": ((255, 190, 60), None),
    "neutron": ((200, 230, 255), None),
    "mars": ((200, 100, 60), None),
}


def a_planet(z, ph, r, kind="bumi"):
    base, bands = PLANET[kind]
    im = Image.new("RGBA", (z, z), (0, 0, 0, 0))
    cx = cy = z / 2
    R = z * 0.4
    if kind in ("matahari", "neutron"):
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        dg = ImageDraw.Draw(g)
        dg.ellipse((cx - R * 1.25, cy - R * 1.25, cx + R * 1.25, cy + R * 1.25), fill=rgba(base, 160))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(z * 0.05)))
    tex = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tex)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=base)
    rr = random.Random(r)
    off = ph * R * 0.5
    if bands:
        y = cy - R
        k = 0
        while y < cy + R:
            hgt = R * rr.uniform(0.12, 0.3)
            d.rectangle((0, y, z, y + hgt), fill=bands[k % len(bands)])
            y += hgt
            k += 1
        if kind == "jupiter":
            d.ellipse((cx + R * 0.1 - off * 0.3, cy + R * 0.3, cx + R * 0.45 - off * 0.3, cy + R * 0.5), fill=(196, 90, 60))
        tex = tex.filter(ImageFilter.GaussianBlur(z * 0.006))
        d = ImageDraw.Draw(tex)
    if kind == "bumi":
        for _ in range(7):
            x, y = cx + rr.uniform(-R, R) - off, cy + rr.uniform(-R * 0.8, R * 0.8)
            s = rr.uniform(0.15, 0.35) * R
            d.ellipse((x - s, y - s * 0.7, x + s, y + s * 0.7), fill=(80, 160, 80))
        for _ in range(8):
            x, y = cx + rr.uniform(-R, R) - off * 1.4, cy + rr.uniform(-R, R)
            d.ellipse((x - R * 0.2, y - R * 0.04, x + R * 0.2, y + R * 0.04), fill=(255, 255, 255, 200))
    if kind in ("bulan", "mars"):
        for _ in range(12):
            x, y = cx + rr.uniform(-R, R), cy + rr.uniform(-R, R)
            s = rr.uniform(0.04, 0.14) * R
            d.ellipse((x - s, y - s, x + s, y + s), fill=shade(base, 0.8))
            d.ellipse((x - s * 0.8, y - s * 0.8, x + s * 0.6, y + s * 0.6), fill=shade(base, 0.92))
    if kind == "matahari":
        for _ in range(30):
            x, y = cx + rr.uniform(-R, R), cy + rr.uniform(-R, R)
            s = rr.uniform(0.03, 0.08) * R
            d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 230, 120))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
    if kind not in ("matahari", "neutron"):                   # night side
        sh = Image.new("L", im.size, 0)
        ImageDraw.Draw(sh).ellipse((cx - R * 0.6, cy - R * 0.75, cx + R * 1.6, cy + R * 1.5), fill=150)
        sh = sh.filter(ImageFilter.GaussianBlur(R * 0.25))
        dark = Image.new("RGBA", im.size, (6, 8, 22, 255))
        tex = Image.composite(dark, tex, Image.fromarray(np.minimum(np.array(sh), np.array(mask))))
        hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).ellipse((cx - R * 0.7, cy - R * 0.72, cx - R * 0.1, cy - R * 0.2), fill=(255, 255, 255, 70))
        tex.alpha_composite(hl.filter(ImageFilter.GaussianBlur(R * 0.12)))
    tex.putalpha(Image.fromarray(np.minimum(np.array(tex.getchannel("A")), np.array(mask))))
    im.alpha_composite(tex)
    if kind == "bumi":
        atm = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(atm).ellipse((cx - R * 1.04, cy - R * 1.04, cx + R * 1.04, cy + R * 1.04),
                                    outline=(120, 190, 255, 150), width=max(2, int(R * 0.05)))
        im.alpha_composite(atm.filter(ImageFilter.GaussianBlur(R * 0.03)))
    if kind == "neutron":                                      # pulsar beams
        b = Image.new("RGBA", im.size, (0, 0, 0, 0))
        db = ImageDraw.Draw(b)
        a = ph * 2 * math.pi
        for s in (0, math.pi):
            x, y = cx + math.cos(a + s) * z * 0.5, cy + math.sin(a + s) * z * 0.5
            db.line((cx, cy, x, y), fill=(190, 220, 255, 170), width=max(4, int(R * 0.25)))
        im.alpha_composite(b.filter(ImageFilter.GaussianBlur(R * 0.12)))
    return im


def a_kelapa(z, ph, r):
    im = Image.new("RGBA", (z, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z / 2, z * 0.6
    ball(d, cx, cy, z * 0.34, z * 0.28, (120, 150, 60))
    d.ellipse((cx - z * 0.22, cy - z * 0.18, cx + z * 0.08, cy + z * 0.02), fill=(150, 176, 80))
    sway = math.sin(ph * 2 * math.pi) * z * 0.03
    d.line((cx + z * 0.05, cy - z * 0.25, cx + z * 0.05 + sway, cy - z * 0.48), fill=(90, 150, 60), width=max(3, z // 30))
    for s in (-1, 1):
        d.polygon([(cx + z * 0.05 + sway, cy - z * 0.45), (cx + z * 0.05 + sway + s * z * 0.22, cy - z * 0.55),
                   (cx + z * 0.05 + sway + s * z * 0.15, cy - z * 0.42)], fill=(110, 180, 70))
    return im


def a_kepiting(z, ph, r):
    im = Image.new("RGBA", (z * 2, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (200, 70, 60) if r % 2 else (120, 70, 160)
    cx, cy = z, z * 0.6
    for k in range(4):
        for s in (-1, 1):
            sw = math.sin(ph * 2 * math.pi * 2 + k) * z * 0.04
            x0 = cx + s * z * 0.3
            d.line((x0, cy + k * z * 0.04, x0 + s * z * (0.45 - k * 0.04), cy + z * 0.3 + sw), fill=shade(c, 0.7),
                   width=max(4, z // 25))
    snap = abs(math.sin(ph * 2 * math.pi * 1.5)) * 0.4
    for s in (-1, 1):
        x = cx + s * z * 0.62
        d.line((cx + s * z * 0.3, cy - z * 0.05, x, cy - z * 0.25), fill=shade(c, 0.8), width=max(6, z // 16))
        ball(d, x, cy - z * 0.33, z * 0.18, z * 0.14, c)
        d.pieslice((x - z * 0.18, cy - z * 0.55, x + z * 0.18, cy - z * 0.2), 200 - snap * 40, 340 + snap * 40,
                   fill=shade(c, 0.4))
    ball(d, cx, cy, z * 0.42, z * 0.26, c)
    for s in (-1, 1):
        d.line((cx + s * z * 0.1, cy - z * 0.2, cx + s * z * 0.12, cy - z * 0.36), fill=shade(c, 0.5), width=max(3, z // 40))
        eye(d, cx + s * z * 0.12, cy - z * 0.38, z * 0.05)
    return im


def a_tarsius(z, ph, r):
    im = Image.new("RGBA", (z, int(z * 1.3)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (168, 128, 92)
    cx, cy = z / 2, z * 0.75
    ball(d, cx, cy + z * 0.15, z * 0.26, z * 0.3, c)
    for s in (-1, 1):
        ball(d, cx + s * z * 0.3, cy - z * 0.36, z * 0.12, z * 0.16, shade(c, 0.9))
    ball(d, cx, cy - z * 0.18, z * 0.36, z * 0.3, c)
    blink = 1 if (ph % 1) > 0.06 else 0.15
    for s in (-1, 1):
        x, y = cx + s * z * 0.17, cy - z * 0.18
        R = z * 0.15
        d.ellipse((x - R * 1.1, y - R * 1.1, x + R * 1.1, y + R * 1.1), fill=(60, 40, 30))
        d.ellipse((x - R, y - R * blink, x + R, y + R * blink), fill=(230, 170, 60))
        d.ellipse((x - R * 0.55, y - R * 0.55 * blink, x + R * 0.55, y + R * 0.55 * blink), fill=(20, 14, 12))
        d.ellipse((x - R * 0.45, y - R * 0.5 * blink, x - R * 0.1, y - R * 0.15 * blink), fill=(255, 255, 255))
    d.polygon([(cx - z * 0.03, cy - z * 0.04), (cx + z * 0.03, cy - z * 0.04), (cx, cy)], fill=(70, 40, 40))
    for s in (-1, 1):
        for k in range(3):
            x = cx + s * z * 0.18 + k * z * 0.04 * s
            d.line((x, cy + z * 0.3, x + s * z * 0.02, cy + z * 0.44), fill=shade(c, 0.7), width=max(3, z // 40))
            d.ellipse((x + s * z * 0.02 - 5, cy + z * 0.43 - 5, x + s * z * 0.02 + 5, cy + z * 0.43 + 5), fill=shade(c, 0.85))
    return im


def a_tugu(z, ph, r):
    im = Image.new("RGBA", (z, int(z * 1.8)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = z / 2
    base = im.height - 8
    c = (230, 230, 226)
    d.polygon([(cx - z * 0.4, base), (cx + z * 0.4, base), (cx + z * 0.3, base - z * 0.12), (cx - z * 0.3, base - z * 0.12)],
              fill=(180, 180, 176))
    for x in (-0.18, -0.06, 0.06, 0.18):
        d.rectangle((cx + z * x - z * 0.04, z * 0.6, cx + z * x + z * 0.04, base - z * 0.12), fill=shade(c, 0.85),
                    outline=shade(c, 0.5), width=2)
    ball(d, cx, z * 0.45, z * 0.2, z * 0.2, (200, 200, 196), hi=True)
    d.ellipse((cx - z * 0.2, z * 0.41, cx + z * 0.2, z * 0.49), outline=(90, 90, 96), width=max(3, z // 40))
    d.line((cx - z * 0.32, z * 0.45, cx + z * 0.36, z * 0.45), fill=(90, 90, 96), width=max(3, z // 40))
    d.polygon([(cx + z * 0.36, z * 0.42), (cx + z * 0.44, z * 0.45), (cx + z * 0.36, z * 0.48)], fill=(90, 90, 96))
    return im


def a_penyelam(z, ph, r):
    im = Image.new("RGBA", (z * 2, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z, z * 0.5
    kick = math.sin(ph * 2 * math.pi) * z * 0.12
    for s, k in ((1, kick), (-1, -kick)):
        d.line((cx - z * 0.3, cy + s * z * 0.04, cx - z * 0.75, cy + s * z * 0.06 + k), fill=(30, 36, 50), width=max(8, z // 10))
        d.polygon([(cx - z * 0.75, cy + s * z * 0.06 + k - z * 0.05), (cx - z * 1.0, cy + s * z * 0.06 + k * 1.4 - z * 0.1),
                   (cx - z * 1.0, cy + s * z * 0.06 + k * 1.4 + z * 0.1), (cx - z * 0.75, cy + s * z * 0.06 + k + z * 0.05)],
                  fill=(250, 200, 40))
    d.rounded_rectangle((cx - z * 0.25, cy - z * 0.24, cx + z * 0.2, cy - z * 0.1), radius=z * 0.07, fill=(250, 190, 40),
                        outline=(140, 100, 20), width=3)
    ball(d, cx, cy, z * 0.38, z * 0.13, (40, 46, 62))
    ball(d, cx + z * 0.42, cy - z * 0.04, z * 0.13, z * 0.12, (230, 180, 150))
    d.rounded_rectangle((cx + z * 0.44, cy - z * 0.11, cx + z * 0.58, cy - z * 0.0), radius=8, fill=(120, 200, 240),
                        outline=(30, 30, 40), width=3)
    d.line((cx + z * 0.2, cy + z * 0.05, cx + z * 0.48, cy + z * 0.2), fill=(40, 46, 62), width=max(6, z // 14))
    return im


def a_astronot(z, ph, r):
    im = Image.new("RGBA", (z, int(z * 1.4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = z / 2, z * 0.8
    wave = math.sin(ph * 2 * math.pi) * z * 0.08
    d.rounded_rectangle((cx - z * 0.3, cy - z * 0.25, cx + z * 0.3, cy + z * 0.2), radius=z * 0.08, fill=(200, 204, 214))
    for s in (-1, 1):
        d.line((cx + s * z * 0.12, cy + z * 0.2, cx + s * z * 0.2, cy + z * 0.5), fill=(236, 238, 242), width=max(8, z // 7))
        d.line((cx + s * z * 0.28, cy - z * 0.12, cx + s * z * 0.45, cy + (wave if s > 0 else -wave) - z * 0.05),
               fill=(236, 238, 242), width=max(8, z // 8))
    ball(d, cx, cy, z * 0.27, z * 0.3, (240, 242, 246))
    d.rectangle((cx - z * 0.1, cy - z * 0.05, cx + z * 0.1, cy + z * 0.08), fill=(60, 120, 220))
    d.ellipse((cx - z * 0.07, cy - z * 0.02, cx - z * 0.02, cy + z * 0.03), fill=(240, 60, 60))
    ball(d, cx, cy - z * 0.42, z * 0.24, z * 0.23, (240, 242, 246))
    d.ellipse((cx - z * 0.16, cy - z * 0.52, cx + z * 0.17, cy - z * 0.32), fill=(230, 170, 60))
    d.ellipse((cx - z * 0.12, cy - z * 0.5, cx + z * 0.02, cy - z * 0.42), fill=(255, 230, 160))
    return im


def a_udang(z, ph, r):
    im = Image.new("RGBA", (z * 2, z), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (250, 140, 110)
    cx, cy = z, z * 0.55
    pts = [(cx - z * 0.6 + i * z * 0.06, cy - math.sin(i / 19 * math.pi * 0.9) * z * 0.22 + i * 0.002 * z) for i in range(20)]
    for k in range(5):
        x = cx - z * 0.1 + k * z * 0.08
        sw = math.sin(ph * 2 * math.pi * 3 + k) * z * 0.04
        d.line((x, cy, x + sw, cy + z * 0.22), fill=shade(c, 0.7), width=max(3, z // 40))
    chain(d, pts, z * 0.08, z * 0.16, c)
    for i in range(2, 18, 3):
        x, y = pts[i]
        d.arc((x - z * 0.04, y - z * 0.14, x + z * 0.04, y + z * 0.14), 280, 80, fill=shade(c, 0.65), width=max(2, z // 60))
    hx, hy = pts[-1]
    # the heart sits in the head: a small glowing heart
    beat = 1 + 0.15 * max(0, math.sin(ph * 2 * math.pi * 4))
    s = z * 0.05 * beat
    d.ellipse((hx - s * 1.6, hy - s, hx - s * 0.1, hy + s * 0.5), fill=(230, 40, 70))
    d.ellipse((hx - s * 0.4, hy - s, hx + s * 1.1, hy + s * 0.5), fill=(230, 40, 70))
    d.polygon([(hx - s * 1.55, hy - s * 0.1), (hx + s * 1.05, hy - s * 0.1), (hx - s * 0.25, hy + s * 1.4)], fill=(230, 40, 70))
    d.line((hx + z * 0.12, hy - z * 0.05, hx + z * 0.6, hy - z * 0.3), fill=shade(c, 0.6), width=max(2, z // 70))
    d.line((hx + z * 0.12, hy, hx + z * 0.65, hy - z * 0.12), fill=shade(c, 0.6), width=max(2, z // 70))
    eye(d, hx + z * 0.1, hy - z * 0.1, z * 0.035)
    return im


_emoji_cache = {}


def a_emoji(z, ph, r, ch="✨"):
    """Fallback for subjects without a drawer: the emoji as a toy figurine on a small round base."""
    try:
        import journey_render as jr
        if ch not in _emoji_cache:
            _emoji_cache[ch] = jr.emoji_img(ch, 109)
        e = _emoji_cache[ch]
    except Exception:
        e = None
    im = Image.new("RGBA", (z, int(z * 1.15)), (0, 0, 0, 0))
    if e is None:
        return im
    s = int(z * 0.8)
    e = e.resize((s, int(s * e.height / e.width)), Image.LANCZOS)
    # outline: a white sticker edge makes the flat emoji read as a cut-out figure
    a = e.getchannel("A").filter(ImageFilter.MaxFilter(max(3, (z // 40) | 1)))
    edge = Image.new("RGBA", e.size, (255, 255, 255, 255))
    edge.putalpha(a)
    x0, y0 = (z - s) // 2, int(z * 0.08)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 90), (x0 + z // 30, y0 + z // 25), a)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(z // 40)))
    im.alpha_composite(edge, (x0, y0))
    im.alpha_composite(e, (x0, y0))
    bb = im.getbbox()
    return im.crop((0, 0, im.width, bb[3] + 2)) if bb else im


DRAW = {"ikan": a_ikan, "gurita": a_gurita, "kuda_laut": a_kuda_laut, "bintang_laut": a_bintang_laut, "hiu": a_hiu,
        "lumba": a_lumba, "paus": a_paus, "pari": a_pari, "kupu": a_kupu, "lebah": a_lebah, "semut": a_semut,
        "cacing": a_cacing, "gajah": a_gajah, "jerapah": a_jerapah, "burung": a_burung, "cendrawasih": a_cendrawasih,
        "bambu": a_bambu, "rafflesia": a_rafflesia, "bunga_bangkai": a_bunga_bangkai, "kelapa": a_kelapa,
        "kepiting": a_kepiting, "tarsius": a_tarsius, "tugu": a_tugu, "penyelam": a_penyelam, "astronot": a_astronot,
        "udang": a_udang}
for _p in PLANET:
    DRAW[_p] = (lambda k: lambda z, ph, r: a_planet(z, ph, r, k))(_p)

# how each kind moves: swim (across, wavy), fly (across, higher wobble), walk (slowly along the ground),
# float (bob in place), still (breathe in place), grow (rise from the ground)
MOVE = {"ikan": "renang", "hiu": "renang", "lumba": "renang", "paus": "renang", "pari": "renang", "penyelam": "renang",
        "udang": "jalan", "kupu": "terbang", "lebah": "terbang", "burung": "terbang", "semut": "jalan",
        "cacing": "jalan", "gajah": "jalan", "jerapah": "jalan", "kepiting": "jalan", "kelapa": "apung",
        "gurita": "apung", "kuda_laut": "apung", "astronot": "apung", "bambu": "tumbuh", "cendrawasih": "diam",
        "tarsius": "diam", "tugu": "diam", "rafflesia": "diam", "bunga_bangkai": "diam", "bintang_laut": "diam"}
PERIOD = {"renang": 0.9, "terbang": 0.5, "jalan": 1.1, "apung": 2.2, "diam": 2.5, "tumbuh": 2.0}
WIDE = {"ikan": 2, "hiu": 2.2, "lumba": 2.2, "paus": 3.5, "semut": 2, "cacing": 2, "gajah": 2, "kepiting": 2,
        "penyelam": 2, "rafflesia": 2, "udang": 2, "pari": 2}


# ----------------------------------------------------------------------------
# Settings (latar). Each returns far (RGB), ground (RGBA), front (RGBA) at SW x SH, plus info.
# ----------------------------------------------------------------------------
TALL = {"jerapah": 470, "bambu": 520, "bunga_bangkai": 520, "tugu": 560, "kuda_laut": 560, "astronot": 640,
        "tarsius": 640, "paus": 380}

MAIN = {}                                          # people and other leads: kind -> size factor
FX_EXTRA = {}                                      # name -> fn(scene, img, t, cam), added by other modules

TIMES = {
    "pagi": [(0, (120, 180, 240)), (0.5, (250, 214, 170)), (1, (250, 230, 200))],
    "siang": [(0, (70, 150, 240)), (0.55, (170, 220, 255)), (1, (220, 240, 255))],
    "senja": [(0, (60, 60, 130)), (0.4, (230, 120, 110)), (0.6, (255, 180, 110)), (1, (255, 220, 160))],
    "malam": [(0, (10, 14, 40)), (0.6, (30, 40, 90)), (1, (60, 60, 110))],
}


def sky(r, time):
    im = gradient(SW, SH, TIMES[time])
    d = ImageDraw.Draw(im, "RGBA")
    if time == "malam":
        for _ in range(220):
            x, y = r.uniform(0, SW), r.uniform(0, SH * 0.6)
            s = r.uniform(1, 3.2)
            d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, r.randint(120, 255)))
        mx, my = r.uniform(SW * 0.2, SW * 0.8), r.uniform(SH * 0.12, SH * 0.25)
        glow(im.convert("RGBA"), (0, 0, 1, 1), (0, 0, 0), 1, 0)
        d.ellipse((mx - 70, my - 70, mx + 70, my + 70), fill=(250, 244, 220))
        d.ellipse((mx - 40, my - 60, mx + 90, my + 60), fill=TIMES["malam"][0][1] + (255,))
    else:
        sx, sy = r.uniform(SW * 0.15, SW * 0.85), (SH * (0.2 if time == "siang" else 0.36))
        col = (255, 250, 220) if time == "siang" else (255, 220, 160)
        lay = im.convert("RGBA")
        glow(lay, (sx - 260, sy - 260, sx + 260, sy + 260), col, 80, 160)
        im = lay.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        d.ellipse((sx - 70, sy - 70, sx + 70, sy + 70), fill=rgba(col, 255))
    return im


def clouds(img, r, n, y0, y1, col=(255, 255, 255), alpha=230):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y = r.uniform(-100, SW + 100), r.uniform(y0, y1)
        s = r.uniform(70, 150)
        for k in range(5):
            ox, oy = (k - 2) * s * 0.55, -abs(k - 2) * -s * 0.12 - (s * 0.35 if k in (1, 2, 3) else 0)
            d.ellipse((x + ox - s * 0.6, y + oy - s * 0.5, x + ox + s * 0.6, y + oy + s * 0.5), fill=rgba(shade(col, 0.85), alpha))
            d.ellipse((x + ox - s * 0.55, y + oy - s * 0.55, x + ox + s * 0.5, y + oy + s * 0.38), fill=rgba(col, alpha))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))


def hills(d, r, y, amp, col, step=1):
    pts = [(0, SH)]
    ph = r.uniform(0, 6)
    for x in range(0, SW + 40, 40):
        pts.append((x, y + amp * math.sin(x / 260 + ph) + amp * 0.5 * math.sin(x / 97 + ph * 2)))
    pts.append((SW, SH))
    d.polygon(pts, fill=col)


def tree_round(d, x, y, s, col, trunk=(110, 74, 46)):
    d.rectangle((x - s * 0.08, y - s * 0.6, x + s * 0.08, y), fill=trunk)
    for ox, oy, rr in ((-0.3, -0.75, 0.38), (0.3, -0.78, 0.36), (0, -1.05, 0.45)):
        ball(d, x + ox * s, y + oy * s, rr * s, rr * s * 0.9, col, outline=False, hi=False)


def palm(d, x, y, s, lean=0.1):
    pts = [(x + lean * s * u * u, y - u * s) for u in [i / 10 for i in range(11)]]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        d.line((x1, y1, x2, y2), fill=(140, 100, 60), width=int(s * 0.07))
    tx, ty = pts[-1]
    for a in range(0, 360, 50):
        rad = math.radians(a)
        d.polygon([(tx, ty), (tx + math.cos(rad) * s * 0.45, ty + math.sin(rad) * s * 0.2 + s * 0.08),
                   (tx + math.cos(rad + 0.3) * s * 0.3, ty + math.sin(rad + 0.3) * s * 0.15)], fill=(60, 150, 70))


def coral(d, r, x, y, s):
    kind = r.choice(("bola", "cabang", "kipas"))
    col = r.choice([(250, 110, 120), (255, 170, 80), (180, 120, 230), (250, 220, 90), (90, 200, 190), (240, 90, 170)])
    if kind == "bola":
        ball(d, x, y - s * 0.3, s * 0.5, s * 0.36, col)
        for k in range(6):
            d.arc((x - s * 0.4, y - s * 0.62 + k * s * 0.09, x + s * 0.4, y - s * 0.3 + k * s * 0.09), 200, 340,
                  fill=shade(col, 0.7), width=3)
    elif kind == "cabang":
        def br(x0, y0, a, L, dep):
            x1, y1 = x0 + math.cos(a) * L, y0 + math.sin(a) * L
            d.line((x0, y0, x1, y1), fill=col, width=max(4, int(L * 0.28)))
            d.ellipse((x1 - L * 0.16, y1 - L * 0.16, x1 + L * 0.16, y1 + L * 0.16), fill=lighten(col, 0.25))
            if dep:
                br(x1, y1, a - 0.45, L * 0.75, dep - 1)
                br(x1, y1, a + 0.4, L * 0.75, dep - 1)
        br(x, y, -math.pi / 2, s * 0.36, 3)
    else:
        d.pieslice((x - s * 0.55, y - s * 1.0, x + s * 0.55, y + s * 0.1), 180, 360, fill=shade(col, 0.85))
        for a in range(185, 360, 12):
            rad = math.radians(a)
            d.line((x, y, x + math.cos(rad) * s * 0.55, y + math.sin(rad) * s * 0.55), fill=lighten(col, 0.3), width=3)


def seaweed(d, r, x, y, s, col=(60, 150, 90)):
    for k in range(3):
        pts = [(x + k * s * 0.12 + math.sin(u * 5 + k) * s * 0.08, y - u * s) for u in [i / 14 for i in range(15)]]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            d.line((x1, y1, x2, y2), fill=col, width=max(6, int(s * 0.07)))


def L_laut(r, v):
    pal = r.choice([((60, 190, 220), (16, 80, 140)), ((50, 200, 180), (10, 90, 110)), ((80, 170, 240), (20, 60, 150))])
    far = gradient(SW, SH, [(0, lighten(pal[0], 0.25)), (0.5, pal[0]), (1, pal[1])]).convert("RGBA")
    d = ImageDraw.Draw(far)
    for k in range(7):                                    # light rays from the surface
        x = r.uniform(0, SW)
        ray = Image.new("RGBA", far.size, (0, 0, 0, 0))
        ImageDraw.Draw(ray).polygon([(x - 30, 0), (x + 60, 0), (x + 260, SH * 0.8), (x + 60, SH * 0.8)],
                                    fill=(255, 255, 255, 34))
        far.alpha_composite(ray.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(far)
    hills(d, r, SH * 0.66, 60, mix(pal[0], pal[1], 0.55))
    far = far.filter(ImageFilter.GaussianBlur(4))
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    sand = r.choice([(236, 214, 160), (226, 200, 150), (240, 222, 180)])
    hills(d, r, SH * 0.78, 40, sand)
    for y in range(int(SH * 0.82), SH, 46):
        d.arc((r.uniform(-200, 200), y, SW + r.uniform(-200, 200), y + 60), 190, 350, fill=shade(sand, 0.9), width=3)
    if v != "polos":
        for _ in range(r.randint(7, 11)):
            x = r.uniform(0, SW)
            y = r.uniform(SH * 0.76, SH * 0.86)
            coral(d, r, x, y, r.uniform(90, 200))
        for _ in range(5):
            seaweed(d, r, r.uniform(0, SW), r.uniform(SH * 0.8, SH * 0.88), r.uniform(160, 300))
    front = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(front)
    for x in (r.uniform(-60, 120), r.uniform(SW - 160, SW + 40)):
        coral(d, r, x, SH * 0.98, r.uniform(260, 380))
        seaweed(d, r, x + 60, SH, 420, (40, 120, 80))
    front = front.filter(ImageFilter.GaussianBlur(5))
    return far.convert("RGB"), ground, front, {"floor": SH * 0.8, "fx": ["gelembung", "partikel"], "air": True}


def L_laut_dalam(r, v):
    far = gradient(SW, SH, [(0, (14, 40, 80)), (0.5, (6, 18, 44)), (1, (2, 6, 18))]).convert("RGBA")
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    if v == "palung":                                     # trench walls and a tiny Everest for scale
        for s in (-1, 1):
            pts = [((0 if s < 0 else SW), 0)]
            for y in range(0, SH + 80, 80):
                x = (SW * 0.5 + s * (SW * 0.18 + 120 * math.sin(y / 300) + y * 0.02))
                pts.append((x, y))
            pts.append(((0 if s < 0 else SW), SH))
            d.polygon(pts, fill=(20, 30, 50))
            d.line(pts[1:-1], fill=(40, 60, 90), width=6)
        d.polygon([(SW * 0.5 - 160, SH * 0.98), (SW * 0.5 - 20, SH * 0.84), (SW * 0.5 + 40, SH * 0.88),
                   (SW * 0.5 + 170, SH * 0.98)], fill=(70, 80, 100))
        d.polygon([(SW * 0.5 - 50, SH * 0.865), (SW * 0.5 - 20, SH * 0.84), (SW * 0.5 + 15, SH * 0.865)], fill=(220, 230, 240))
        d.rectangle((0, SH * 0.06, SW, SH * 0.075), fill=(80, 150, 200, 120))
    else:
        hills(d, r, SH * 0.84, 50, (18, 26, 44))
        for _ in range(6):
            x = r.uniform(0, SW)
            d.ellipse((x - 70, SH * 0.82 - 40, x + 70, SH * 0.82 + 20), fill=(26, 36, 56))
    return far.convert("RGB"), ground, None, {"floor": SH * 0.84, "fx": ["salju_laut", "kilau"], "air": True}


def L_pantai(r, v):
    time = r.choice(("pagi", "siang", "senja"))
    far = sky(r, time).convert("RGBA")
    clouds(far, r, 5, SH * 0.1, SH * 0.35, alpha=200 if time != "senja" else 150)
    d = ImageDraw.Draw(far)
    sea = {"pagi": (60, 150, 200), "siang": (30, 140, 210), "senja": (70, 90, 150)}[time]
    d.rectangle((0, SH * 0.5, SW, SH), fill=sea)
    for k in range(r.randint(2, 4)):                       # islands on the horizon
        x, w = r.uniform(0, SW), r.uniform(160, 380)
        d.ellipse((x - w, SH * 0.5 - w * 0.25, x + w, SH * 0.5 + w * 0.05), fill=mix(sea, (40, 100, 70), 0.6))
    for y in range(int(SH * 0.52), int(SH * 0.72), 22):
        x = r.uniform(0, SW)
        d.line((x, y, x + r.uniform(40, 140), y), fill=lighten(sea, 0.3), width=3)
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    d.polygon([(0, SH * 0.72), (SW, SH * 0.66), (SW, SH), (0, SH)], fill=(240, 220, 170))
    d.line([(0, SH * 0.72), (SW, SH * 0.66)], fill=(255, 255, 255), width=10)
    for _ in range(30):
        x, y = r.uniform(0, SW), r.uniform(SH * 0.74, SH)
        d.ellipse((x - 6, y - 3, x + 6, y + 3), fill=(220, 196, 150))
    front = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    palm(ImageDraw.Draw(front), r.choice((60, SW - 60)), SH * 1.02, 900, r.choice((-0.3, 0.3)))
    front = front.filter(ImageFilter.GaussianBlur(3))
    return far.convert("RGB"), ground, front, {"floor": SH * 0.8, "fx": ["kilau_air"], "water_y": SH * 0.58}


def L_kepulauan(r, v):
    sea = r.choice([(40, 150, 200), (30, 130, 190), (50, 170, 200)])
    far = gradient(SW, SH, [(0, lighten(sea, 0.1)), (1, shade(sea, 0.8))]).convert("RGBA")
    d = ImageDraw.Draw(far)
    for _ in range(r.randint(16, 24)):
        x, y = r.uniform(0, SW), r.uniform(0, SH)
        s = r.uniform(30, 120)
        pts = [(x + math.cos(a) * s * r.uniform(0.7, 1.2), y + math.sin(a) * s * 0.75 * r.uniform(0.7, 1.2))
               for a in [k * math.pi / 6 for k in range(12)]]
        d.polygon(pts, fill=lighten(sea, 0.45))
        d.polygon([(x + (px - x) * 0.8, y + (py - y) * 0.8) for px, py in pts], fill=(240, 224, 170))
        d.polygon([(x + (px - x) * 0.66, y + (py - y) * 0.66) for px, py in pts], fill=(70, 150, 80))
        for _ in range(int(s / 12)):
            tx, ty = x + r.uniform(-0.4, 0.4) * s, y + r.uniform(-0.3, 0.3) * s
            ball(d, tx, ty, 9, 8, (50, 130, 60), outline=False)
    front = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    clouds(front, r, 6, 0, SH, alpha=180)
    return far.convert("RGB"), Image.new("RGBA", (SW, SH)), front, {"floor": SH * 0.5, "fx": ["awan_bayang"], "atas": True}


def L_hutan(r, v):
    night = v == "malam"
    time = "malam" if night else r.choice(("pagi", "siang"))
    far = sky(r, time).convert("RGBA")
    d = ImageDraw.Draw(far)
    base = (40, 90, 60) if not night else (16, 34, 40)
    for k, y in enumerate((SH * 0.42, SH * 0.5, SH * 0.58)):
        col = mix(base, TIMES[time][1][1], 0.5 - k * 0.18)
        for _ in range(16):
            x = r.uniform(-100, SW + 100)
            tree_round(d, x, y + r.uniform(0, 80), r.uniform(220, 330), col, trunk=shade(col, 0.7))
    far = far.filter(ImageFilter.GaussianBlur(3))
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    gcol = (70, 120, 50) if not night else (24, 44, 40)
    hills(d, r, SH * 0.74, 30, gcol)
    for _ in range(4):
        x = r.uniform(0, SW)
        d.rectangle((x - 40, 0, x + 40, SH * 0.78), fill=shade(gcol, 0.6) if not night else (20, 30, 30))
        d.rectangle((x - 30, 0, x - 10, SH * 0.78), fill=shade(gcol, 0.8) if not night else (28, 40, 40))
    for _ in range(14):                                     # ferns
        x, y = r.uniform(0, SW), r.uniform(SH * 0.76, SH * 0.95)
        for a in range(-60, 61, 20):
            rad = math.radians(a - 90)
            d.line((x, y, x + math.cos(rad) * 120, y + math.sin(rad) * 90), fill=shade(gcol, 1.3), width=10)
    front = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(front)
    for x, s in ((-60, 1), (SW + 60, -1)):                  # big leaves at the corners
        for k in range(3):
            y = SH * (0.3 + k * 0.25) + r.uniform(-60, 60)
            d.ellipse((x - 260 + s * 120, y - 90, x + 260 + s * 120, y + 90), fill=shade(gcol, 0.8))
            d.line((x, y, x + s * 360, y), fill=shade(gcol, 0.6), width=8)
    front = front.filter(ImageFilter.GaussianBlur(9))
    return far.convert("RGB"), ground, front, {"floor": SH * 0.84, "fx": ["kunang"] if night else ["debu_cahaya"]}


def L_padang(r, v):
    time = r.choice(("pagi", "siang", "senja"))
    far = sky(r, time).convert("RGBA")
    clouds(far, r, 4, SH * 0.1, SH * 0.32)
    d = ImageDraw.Draw(far)
    hills(d, r, SH * 0.55, 50, mix((140, 160, 110), TIMES[time][1][1], 0.4))
    for _ in range(5):                                       # acacia
        x, y = r.uniform(0, SW), SH * 0.6 + r.uniform(-10, 30)
        d.line((x, y, x, y - 90), fill=(90, 70, 50), width=10)
        d.ellipse((x - 120, y - 130, x + 120, y - 80), fill=(80, 120, 60))
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    gcol = r.choice([(196, 176, 96), (170, 180, 90), (150, 170, 80)])
    hills(d, r, SH * 0.64, 20, gcol)
    for _ in range(140):
        x, y = r.uniform(0, SW), r.uniform(SH * 0.66, SH)
        h = 20 + (y - SH * 0.66) * 0.08
        d.line((x, y, x + r.uniform(-8, 8), y - h), fill=shade(gcol, r.uniform(0.75, 1.1)), width=4)
    front = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(front)
    for _ in range(40):
        x = r.uniform(0, SW)
        d.line((x, SH, x + r.uniform(-40, 40), SH - r.uniform(160, 300)), fill=shade(gcol, 0.8), width=14)
    front = front.filter(ImageFilter.GaussianBlur(6))
    return far.convert("RGB"), ground, front, {"floor": SH * 0.8, "fx": ["debu_cahaya"]}


def L_taman(r, v):
    far, ground, front, info = L_padang(r, v)
    d = ImageDraw.Draw(ground)
    for _ in range(26):
        x, y = r.uniform(0, SW), r.uniform(SH * 0.68, SH * 0.95)
        col = r.choice([(250, 100, 120), (255, 200, 60), (250, 250, 250), (190, 110, 230), (255, 150, 60)])
        s = 20 + (y - SH * 0.66) * 0.06
        d.line((x, y, x, y - s * 2), fill=(70, 130, 60), width=5)
        for a in range(0, 360, 60):
            rad = math.radians(a)
            d.ellipse((x + math.cos(rad) * s * 0.5 - s * 0.4, y - s * 2 + math.sin(rad) * s * 0.5 - s * 0.4,
                       x + math.cos(rad) * s * 0.5 + s * 0.4, y - s * 2 + math.sin(rad) * s * 0.5 + s * 0.4), fill=col)
        d.ellipse((x - s * 0.3, y - s * 2.3, x + s * 0.3, y - s * 1.7), fill=(255, 220, 80))
    info["fx"] = ["debu_cahaya"]
    return far, ground, front, info


def L_tanah(r, v):
    far = gradient(SW, SH, [(0, (150, 200, 240)), (0.25, (200, 230, 250)), (0.26, (110, 80, 54)), (1, (60, 40, 28))])
    far = far.convert("RGBA")
    d = ImageDraw.Draw(far)
    d.rectangle((0, SH * 0.22, SW, SH * 0.27), fill=(90, 150, 60))
    for _ in range(60):
        x = r.uniform(0, SW)
        d.line((x, SH * 0.24, x + r.uniform(-10, 10), SH * 0.18), fill=(80, 150, 60), width=6)
    for k, y in enumerate((SH * 0.4, SH * 0.6, SH * 0.8)):
        hills(d, r, y, 25, (110 - k * 16, 80 - k * 12, 54 - k * 8))
    for _ in range(50):
        x, y = r.uniform(0, SW), r.uniform(SH * 0.3, SH)
        s = r.uniform(8, 26)
        ball(d, x, y, s, s * 0.7, (150, 130, 110), outline=False)
    for _ in range(4):                                       # roots
        x = r.uniform(0, SW)
        pts = [(x + math.sin(u * 4) * 40, SH * 0.27 + u * SH * 0.3) for u in [i / 20 for i in range(21)]]
        d.line(pts, fill=(170, 130, 90), width=8)
    return far.convert("RGB"), Image.new("RGBA", (SW, SH)), None, {"floor": SH * 0.55, "fx": [], "tanah": True}


def L_angkasa(r, v):
    base = r.choice([((8, 6, 26), (30, 16, 60)), ((4, 10, 30), (12, 40, 70)), ((10, 4, 20), (50, 14, 50))])
    far = gradient(SW, SH, [(0, base[0]), (0.5, base[1]), (1, base[0])]).convert("RGBA")
    for _ in range(5):                                       # nebula
        x, y, s = r.uniform(0, SW), r.uniform(0, SH), r.uniform(300, 600)
        col = r.choice([(120, 60, 200), (40, 120, 220), (220, 60, 140), (60, 200, 200)])
        glow(far, (x - s, y - s * 0.6, x + s, y + s * 0.6), col, 120, 90)
    d = ImageDraw.Draw(far)
    for _ in range(500):
        x, y = r.uniform(0, SW), r.uniform(0, SH)
        s = r.choice((1, 1, 1.5, 2, 3))
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, r.randint(100, 255)))
    return far.convert("RGB"), Image.new("RGBA", (SW, SH)), None, {"floor": SH * 0.5, "fx": ["bintang"], "angkasa": True}


def L_gunung(r, v):
    time = r.choice(("senja", "siang", "malam"))
    far = sky(r, time).convert("RGBA")
    d = ImageDraw.Draw(far)
    hills(d, r, SH * 0.6, 40, mix((60, 70, 70), TIMES[time][1][1], 0.35))
    cx = r.uniform(SW * 0.35, SW * 0.65)
    rock = (90, 74, 70) if time != "malam" else (40, 34, 40)
    d.polygon([(cx - 760, SH * 0.66), (cx - 120, SH * 0.3), (cx + 120, SH * 0.3), (cx + 760, SH * 0.66)], fill=rock)
    d.polygon([(cx - 120, SH * 0.3), (cx + 120, SH * 0.3), (cx + 20, SH * 0.66), (cx + 760, SH * 0.66)],
              fill=shade(rock, 0.78))
    for k in range(5):                                       # lava streaks
        x = cx + r.uniform(-90, 90)
        pts = [(x + math.sin(u * 6 + k) * 30 + (x - cx) * u * 3, SH * 0.31 + u * SH * 0.3) for u in [i / 12 for i in range(13)]]
        d.line(pts, fill=(255, 110, 40), width=10)
    glow(far, (cx - 220, SH * 0.24, cx + 220, SH * 0.36), (255, 120, 40), 40, 200)
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    gcol = (60, 100, 60) if time != "malam" else (24, 40, 34)
    hills(d, r, SH * 0.68, 30, gcol)
    for _ in range(12):
        tree_round(d, r.uniform(0, SW), r.uniform(SH * 0.72, SH * 0.98), r.uniform(120, 200), shade(gcol, 1.25))
    for _ in range(4):                                       # village roofs
        x, y = r.uniform(0, SW), r.uniform(SH * 0.75, SH * 0.9)
        d.polygon([(x - 70, y), (x, y - 60), (x + 70, y)], fill=(170, 80, 60))
        d.rectangle((x - 50, y, x + 50, y + 50), fill=(230, 210, 180))
    fx = ["asap", "abu"] + (["gelombang_suara"] if v == "krakatau" else [])
    return far.convert("RGB"), ground, None, {"floor": SH * 0.82, "fx": fx, "kawah": (cx, SH * 0.3)}


def L_danau(r, v):
    time = r.choice(("pagi", "siang", "senja"))
    far = sky(r, time).convert("RGBA")
    clouds(far, r, 4, SH * 0.08, SH * 0.3)
    d = ImageDraw.Draw(far)
    for k, y in enumerate((SH * 0.36, SH * 0.42)):
        hills(d, r, y, 110 - k * 40, mix((60, 110, 90), TIMES[time][1][1], 0.45 - k * 0.2))
    water = mix((40, 120, 170), TIMES[time][1][1], 0.3)
    d.rectangle((0, SH * 0.5, SW, SH), fill=water)
    x = r.uniform(SW * 0.3, SW * 0.7)                        # island in the lake
    d.ellipse((x - 380, SH * 0.48, x + 380, SH * 0.56), fill=(70, 130, 70))
    d.ellipse((x - 330, SH * 0.5, x + 330, SH * 0.57), fill=shade(water, 0.85))
    for y in range(int(SH * 0.58), int(SH * 0.8), 24):
        x0 = r.uniform(0, SW)
        d.line((x0, y, x0 + r.uniform(60, 180), y), fill=lighten(water, 0.35), width=3)
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    d.polygon([(0, SH * 0.82), (SW * 0.5, SH * 0.86), (SW, SH * 0.8), (SW, SH), (0, SH)], fill=(80, 130, 60))
    for _ in range(80):
        x, y = r.uniform(0, SW), r.uniform(SH * 0.83, SH)
        d.line((x, y, x + r.uniform(-6, 6), y - 40), fill=(60, 110, 50), width=5)
    return far.convert("RGB"), ground, None, {"floor": SH * 0.9, "fx": ["kilau_air"], "water_y": SH * 0.5}


def L_langit(r, v):
    time = {"badai": "malam", "malam": "malam"}.get(v, r.choice(("pagi", "siang")))
    if v == "badai":
        far = gradient(SW, SH, [(0, (30, 30, 46)), (0.6, (70, 70, 90)), (1, (50, 54, 70))]).convert("RGBA")
        clouds(far, r, 14, 0, SH * 0.5, col=(80, 80, 100), alpha=255)
    else:
        far = sky(r, time).convert("RGBA")
        clouds(far, r, 8, SH * 0.05, SH * 0.6, alpha=220 if time != "malam" else 60)
    d = ImageDraw.Draw(far)
    if v == "pelangi":
        cx, cy, R = SW / 2, SH * 0.72, SW * 0.62
        cols = [(255, 70, 70), (255, 150, 50), (255, 230, 70), (90, 200, 90), (70, 140, 255), (110, 80, 220), (170, 90, 220)]
        lay = Image.new("RGBA", far.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        for k, c in enumerate(cols):
            rr = R - k * 34
            dl.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=rgba(c, 170), width=36)
        far.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    hcol = (60, 90, 60) if v not in ("badai", "malam") else (20, 26, 30)
    hills(d, r, SH * 0.78, 50, hcol)
    for _ in range(6):
        tree_round(d, r.uniform(0, SW), r.uniform(SH * 0.82, SH), r.uniform(140, 220), shade(hcol, 1.3), trunk=shade(hcol, 0.7))
    fx = {"badai": ["hujan", "kilat"], "malam": ["bintang"]}.get(v, ["debu_cahaya"])
    return far.convert("RGB"), ground, None, {"floor": SH * 0.85, "fx": fx}


def L_dapur(r, v):
    wall = r.choice([(240, 228, 206), (214, 230, 222), (250, 220, 200)])
    far = Image.new("RGBA", (SW, SH), wall + (255,))
    d = ImageDraw.Draw(far)
    for y in range(0, int(SH * 0.6), 90):                     # tiles
        for x in range(0 if (y // 90) % 2 else -45, SW, 90):
            d.rectangle((x + 3, y + 3, x + 87, y + 87), fill=lighten(wall, 0.25))
    wx = r.uniform(SW * 0.25, SW * 0.75)                     # window with light
    d.rectangle((wx - 220, SH * 0.12, wx + 220, SH * 0.42), fill=(170, 220, 250), outline=(120, 90, 60), width=18)
    d.line((wx, SH * 0.12, wx, SH * 0.42), fill=(120, 90, 60), width=12)
    glow(far, (wx - 400, SH * 0.1, wx + 400, SH * 0.6), (255, 240, 200), 90, 120)
    d = ImageDraw.Draw(far)
    d.rectangle((0, SH * 0.3, SW, SH * 0.32), fill=(150, 110, 70))
    for k in range(4):                                       # jars on the shelf
        x = 120 + k * 280 + r.uniform(-30, 30)
        c = r.choice([(220, 120, 60), (200, 200, 120), (120, 160, 200), (230, 180, 80)])
        d.rounded_rectangle((x - 50, SH * 0.3 - 120, x + 50, SH * 0.3), radius=18, fill=c)
        d.rectangle((x - 54, SH * 0.3 - 132, x + 54, SH * 0.3 - 110), fill=shade(c, 0.6))
    far = far.filter(ImageFilter.GaussianBlur(3))
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    wood = r.choice([(170, 120, 76), (150, 100, 64), (196, 150, 100)])
    d.polygon([(0, SH * 0.6), (SW, SH * 0.6), (SW, SH), (0, SH)], fill=wood)
    for k in range(-8, 9):
        d.line((SW / 2 + k * 80, SH * 0.6, SW / 2 + k * 260, SH), fill=shade(wood, 0.85), width=4)
    d.ellipse((SW * 0.5 - 380, SH * 0.68, SW * 0.5 + 380, SH * 0.86), fill=(250, 250, 250), outline=(200, 200, 210), width=10)
    d.ellipse((SW * 0.5 - 300, SH * 0.7, SW * 0.5 + 300, SH * 0.84), fill=(236, 236, 240))
    return far.convert("RGB"), ground, None, {"floor": SH * 0.79, "fx": ["debu_cahaya"]}


def L_tubuh(r, v):
    far = gradient(SW, SH, [(0, (8, 24, 50)), (1, (4, 50, 80))]).convert("RGBA")
    d = ImageDraw.Draw(far)
    for x in range(0, SW, 80):
        d.line((x, 0, x, SH), fill=(40, 120, 160, 60), width=2)
    for y in range(0, SH, 80):
        d.line((0, y, SW, y), fill=(40, 120, 160, 60), width=2)
    lay = Image.new("RGBA", far.size, (0, 0, 0, 0))           # a hologram person behind
    dl = ImageDraw.Draw(lay)
    cx = SW * r.choice((0.25, 0.75))
    dl.ellipse((cx - 110, SH * 0.2, cx + 110, SH * 0.32), outline=(110, 220, 255, 160), width=8)
    dl.rounded_rectangle((cx - 190, SH * 0.33, cx + 190, SH * 0.62), radius=90, outline=(110, 220, 255, 160), width=8)
    for s in (-1, 1):
        dl.line((cx + s * 90, SH * 0.62, cx + s * 110, SH * 0.88), fill=(110, 220, 255, 160), width=14)
    far.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    for k in range(5):
        rr = 420 - k * 60
        d.ellipse((SW / 2 - rr, SH * 0.78 - rr * 0.25, SW / 2 + rr, SH * 0.78 + rr * 0.25), outline=(90, 220, 255, 180 - k * 25),
                  width=6)
    glow(ground, (SW / 2 - 420, SH * 0.72, SW / 2 + 420, SH * 0.84), (90, 220, 255), 40, 110)
    return far.convert("RGB"), ground, None, {"floor": SH * 0.78, "fx": ["data"]}


def L_desa(r, v):
    time = "siang" if v == "khatulistiwa" else r.choice(("pagi", "siang", "senja"))
    far = sky(r, time).convert("RGBA")
    clouds(far, r, 4, SH * 0.06, SH * 0.3)
    d = ImageDraw.Draw(far)
    hills(d, r, SH * 0.52, 60, mix((70, 130, 80), TIMES[time][1][1], 0.4))
    ground = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ground)
    gcol = (110, 160, 80)
    hills(d, r, SH * 0.6, 15, gcol)
    d.polygon([(SW * 0.45, SH * 0.6), (SW * 0.55, SH * 0.6), (SW * 0.85, SH), (SW * 0.15, SH)], fill=(200, 180, 140))
    for _ in range(5):                                       # houses
        x, y = r.uniform(0, SW), r.uniform(SH * 0.6, SH * 0.68)
        s = 0.7 + (y - SH * 0.6) / (SH * 0.08) * 0.5
        roof = r.choice([(170, 70, 50), (120, 60, 40), (190, 100, 60)])
        d.rectangle((x - 80 * s, y - 70 * s, x + 80 * s, y), fill=(240, 226, 196))
        d.polygon([(x - 110 * s, y - 70 * s), (x - 50 * s, y - 140 * s), (x + 50 * s, y - 140 * s), (x + 110 * s, y - 70 * s)], fill=roof)
        d.rectangle((x - 15 * s, y - 45 * s, x + 15 * s, y), fill=(120, 80, 50))
    for _ in range(6):
        tree_round(d, r.uniform(0, SW), r.uniform(SH * 0.66, SH * 0.98), r.uniform(120, 200), (70, 140, 70))
    return far.convert("RGB"), ground, None, {"floor": SH * 0.82, "fx": ["debu_cahaya"],
                                              "tanpa_bayang": v == "khatulistiwa"}


LATAR = {"laut": L_laut, "laut_dalam": L_laut_dalam, "pantai": L_pantai, "kepulauan": L_kepulauan, "hutan": L_hutan,
         "padang": L_padang, "taman": L_taman, "tanah": L_tanah, "angkasa": L_angkasa, "gunung": L_gunung,
         "danau": L_danau, "langit": L_langit, "dapur": L_dapur, "tubuh": L_tubuh, "desa": L_desa}


# ----------------------------------------------------------------------------
# A scene, filmed with a moving camera
# ----------------------------------------------------------------------------
def parse_actor(s):
    """'ikan*6', 'emoji:🦴', 'planet:jupiter', 'siluet:🦖', 'gurita'"""
    n, mv, pos = 1, None, None
    if "@" in s:                                     # where it stands: kiri / kanan / tengah
        s, pos = s.split("@", 1)
    if "~" in s:
        s, mv = s.split("~", 1)
    if "*" in s:
        s, k = s.rsplit("*", 1)
        n = int(k)
    if s.startswith("emoji:"):
        return {"kind": "emoji", "ch": s[6:], "n": n, "mv": mv, "pos": pos}
    if s.startswith("siluet:"):
        return {"kind": "emoji", "ch": s[7:], "n": n, "siluet": True, "mv": mv, "pos": pos}
    return {"kind": s, "n": n, "mv": mv, "pos": pos}


class Scene:
    """One shot. shot='lebar' (establishing) or 'dekat' (close-up of the main subject)."""

    def __init__(self, spec, seed, shot, dur):
        r = random.Random(seed)
        self.r, self.shot, self.dur = r, shot, max(0.5, dur)
        latar, _, var = spec.get("latar", "taman").partition(".")
        self.latar, self.var = latar, var
        place = spec.get("tempat", seed // 2)            # same place in both shots (or a whole story)
        far, ground, front, info = LATAR[latar](random.Random(place), var)
        self.info = info
        actors = [parse_actor(a) for a in spec.get("aktor", [])]
        if shot == "dekat":                                # macro look: background soft, subject big
            far = far.filter(ImageFilter.GaussianBlur(14))
            ground = ground.filter(ImageFilter.GaussianBlur(10))
            front = None
            lead = bool(actors) and actors[0]["kind"] in MAIN
            actors = actors[:1] + [dict(a, n=min(a["n"], 3), bg=not a.get("siluet") and not lead, prop=lead)
                                   for a in actors[1:]]
        self.far, self.ground, self.front = far, ground, front
        self.items = self._place(actors, r)
        # camera: start/end centre and zoom. Some shots push in, some pan, some tilt.
        if shot == "lebar":
            move = r.choice(("pan", "pan", "naik", "dorong"))
            z0, z1 = (1.08, 1.16) if move != "dorong" else (1.05, 1.25)
        else:
            move = r.choice(("dorong", "orbit", "tarik"))
            z0, z1 = {"dorong": (1.1, 1.24), "orbit": (1.16, 1.18), "tarik": (1.26, 1.12)}[move]
        vw0, vw1 = SW / z0, SW / z1
        span = lambda vw: (SW - vw) / 2
        hero = self.items[0] if self.items else {"x": self.info.get("kawah", (SW / 2, 0))[0]}
        hx = hero["x"] if shot == "dekat" else SW / 2
        if move == "pan" or move == "orbit":
            s = r.choice((-1, 1))
            x0, x1 = SW / 2 - s * span(vw0) * 0.9, SW / 2 + s * span(vw1) * 0.9
        else:
            x0 = x1 = min(max(hx, SW / 2 - span(vw1)), SW / 2 + span(vw1))
        if move == "naik":
            y0, y1 = SH / 2 + (SH - SH / z0) / 2 * 0.8, SH / 2 - (SH - SH / z1) / 2 * 0.6
        else:
            y0 = y1 = SH / 2
        if not self.items and shot == "dekat" and "kawah" in self.info:     # no subject: close in on the crater
            y0 = y1 = self.info["kawah"][1] + SH * 0.12
        self.cam = (x0, y0, z0, x1, y1, z1)
        self.dutch = r.choice((0, 0, 0, -2.0, 2.0)) if shot == "dekat" else 0

    def _place(self, actors, r):
        info = self.info
        floor = info["floor"]
        items = []
        for i, a in enumerate(actors):
            kind = a["kind"]
            mv = "diam" if kind == "emoji" else MOVE.get(kind, "apung")
            if kind in PLANET:
                mv = "putar"
            mv = a.get("mv") or mv
            for j in range(a["n"]):
                hero = i == 0 and j == 0
                if self.shot == "dekat":
                    size = TALL.get(kind, min(760, 1050 / WIDE.get(kind, 1))) if hero else r.uniform(140, 260)
                else:
                    size = (430 if hero else r.uniform(150, 260))
                if kind == "paus":
                    size = (330 if self.shot == "lebar" else 380) if hero else size * 0.8
                if kind in ("semut", "cacing", "lebah", "kupu", "udang") and self.shot == "lebar" and hero:
                    size *= 0.9
                if kind in PLANET and not hero:
                    size *= 0.7
                if a.get("bg"):
                    size *= 0.6
                if kind == "emoji" and hero:
                    size = min(size * 1.15, 470)          # emoji art is small; larger looks blocky
                depth = 1.0 if hero else r.uniform(0.45, 0.95)
                size *= depth if not hero else 1.0
                if a.get("siluet"):                       # a big shadow standing behind the main subject
                    size, depth = items[0]["size"] * 1.7 if items else 600, 0.3
                x = SW / 2 + (r.uniform(-120, 120) if hero else r.uniform(-SW * 0.45, SW * 0.45))
                if a.get("siluet") and items:
                    x = items[0]["x"] + r.choice((-1, 1)) * items[0]["size"] * 0.45
                if a.get("pos") and self.shot == "lebar":
                    px = {"kiri": 0.3, "kanan": 0.7}.get(a["pos"], 0.5) * SW
                    if kind in MAIN:                   # a person: stands at their own house, full size
                        x, size, depth = px + r.uniform(-30, 30), 430 * MAIN[kind], 1.0
                    else:                              # their things, around them
                        x = px + r.choice((-1, 1)) * r.uniform(110, 200)
                        size, depth = r.uniform(170, 240), r.uniform(0.8, 0.98)
                if mv in ("renang", "terbang"):
                    y = (SH * 0.58 if hero else r.uniform(SH * 0.3, SH * 0.74))
                    if info.get("water_y") and kind in ("ikan", "lumba", "hiu", "paus", "pari"):
                        y = max(y, info["water_y"] + size * 0.3)
                elif mv == "apung" and kind == "kelapa":
                    y = info.get("water_y", SH * 0.6) + (40 if hero else r.uniform(10, 60))
                elif mv in ("apung", "putar"):
                    y = SH * (0.58 if hero else r.uniform(0.3, 0.72))
                    if info.get("angkasa") and not hero:
                        x = r.choice((r.uniform(80, SW * 0.3), r.uniform(SW * 0.7, SW - 80)))
                else:                                          # stands on the ground
                    y = floor + (0 if hero else r.uniform(-SH * 0.07, SH * 0.06))
                    if info.get("tanah"):
                        y = SH * (0.55 if hero else r.uniform(0.38, 0.9))
                if a.get("pos") and self.shot == "lebar" and mv in ("diam", "jalan"):
                    y = floor + (r.uniform(-8, 8) if kind in MAIN else r.uniform(-30, 70))
                if self.shot == "dekat" and hero and kind != "kelapa":
                    y = SH * 0.53 if mv not in ("jalan", "diam", "tumbuh") or info.get("tanah") else floor + 40
                if a.get("prop"):                        # a person's things, sharp, beside them
                    side = 1 if len(items) % 2 else -1
                    size, depth = r.uniform(230, 300), 1.0
                    x = SW / 2 + side * r.uniform(270, 370)
                    y = floor + r.uniform(40, 110)
                items.append({"kind": kind, "ch": a.get("ch"), "siluet": a.get("siluet"), "hero": hero, "x": x, "y": y,
                              "size": size, "depth": depth, "mv": mv, "face": r.choice((-1, 1)),
                              "speed": r.uniform(0.7, 1.2), "phase": r.random(), "seed": r.randint(0, 99), "bg": a.get("bg")})
        if not items:
            return items
        hero = items[0]
        if hero["kind"] in ("paus",) and self.shot == "lebar":
            hero["y"] = SH * 0.45
        if hero["mv"] in ("renang", "terbang", "jalan"):
            hero["face"] = 1 if hero["x"] < SW / 2 else -1
            if self.shot == "dekat":                    # close-up: drift slowly through the middle of the frame
                hero["x"] = SW / 2 - hero["face"] * 9 * hero["speed"] * self.dur
        items.sort(key=lambda it: (not it.get("siluet"), it["depth"], it["hero"]))
        return items

    # --- camera --------------------------------------------------------------
    def camera(self, t):
        u = max(0.0, min(1.0, t / self.dur))
        u = u * u * (3 - 2 * u)
        x0, y0, z0, x1, y1, z1 = self.cam
        return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u

    def screen_of(self, kind, t):
        """Where the first actor of a kind stands on screen: (x, feet y, height in px), or None."""
        cx, cy, z = self.camera(t)
        vw = SW / z
        S = W / vw
        ox, oy = cx - vw / 2, cy - (SH / z) / 2
        for it in self.items:
            if it["kind"] == kind:
                return (it["x"] - ox) * S, (it["y"] - oy) * S, it["size"] * S
        return None

    def _view(self, layer, cx, cy, z, par, out):
        vw, vh = SW / z, SH / z
        lx = SW / 2 + (cx - SW / 2) * par
        ly = SH / 2 + (cy - SH / 2) * par
        lx = min(max(lx, vw / 2), SW - vw / 2)
        ly = min(max(ly, vh / 2), SH - vh / 2)
        box = (lx - vw / 2, ly - vh / 2, lx + vw / 2, ly + vh / 2)
        im = layer.resize((W, H), Image.BILINEAR, box=box)
        if out is None:
            return im.convert("RGBA")
        out.alpha_composite(im if im.mode == "RGBA" else im.convert("RGBA"))
        return out

    def frame(self, t):
        cx, cy, z = self.camera(t)
        img = self._view(self.far, cx, cy, z, 0.55, None)
        img = self._view(self.ground, cx, cy, z, 1.0, img)
        vw = SW / z
        S = W / vw
        ox, oy = cx - vw / 2, cy - (SH / z) / 2
        for it in self.items:
            self._actor(img, it, t, S, ox, oy)
        if self.front is not None:
            img = self._view(self.front, cx, cy, z * 1.03, 1.35, img)
        self._fx(img, t, (cx, cy, z))
        if self.dutch:
            img = img.rotate(self.dutch * (0.5 + 0.5 * min(1, t / self.dur)), resample=Image.BILINEAR,
                             expand=False, fillcolor=(0, 0, 0)).resize((W, H))
            img = img.crop((40, 70, W - 40, H - 70)).resize((W, H), Image.BILINEAR)
        return img

    def _actor(self, img, it, t, S, ox, oy):
        kind, mv = it["kind"], it["mv"]
        per = PERIOD.get(mv, 2.0)
        ph = (t * it["speed"] / per + it["phase"]) % 1.0
        x, y = it["x"], it["y"]
        sc = 1.0
        if mv == "renang":
            x += it["face"] * t * ((18 if self.shot == "dekat" else 60) if it["hero"] else 130) * it["speed"]
            y += math.sin(t * 1.3 + it["phase"] * 6) * 26
        elif mv == "terbang":
            x += it["face"] * t * ((18 if self.shot == "dekat" else 50) if it["hero"] else 110) * it["speed"]
            y += math.sin(t * 2.2 + it["phase"] * 6) * 40
        elif mv == "jalan":
            x += it["face"] * t * ((18 if self.shot == "dekat" else 35) if it["hero"] else 60) * it["speed"]
            y += -abs(math.sin(ph * math.pi * 2)) * 6
        elif mv in ("apung", "putar"):
            y += math.sin(t * 1.4 + it["phase"] * 6) * 18
            x += math.sin(t * 0.6 + it["phase"] * 6) * 10
        elif mv == "diam":
            sc = 1 + 0.02 * math.sin(t * 2.4 + it["phase"] * 6)
        grow = 1.0
        if mv == "tumbuh":
            grow = 0.35 + 0.65 * min(1.0, t / max(1.0, self.dur * 0.9))
        z = int(max(16, it["size"] * S * sc) / 4) * 4
        key = (kind, it.get("ch"), z, round(ph * 12) % 12, it["seed"], round(grow * 10), bool(it.get("siluet")))
        spr = _SPR.get(key)
        if spr is None:
            if kind == "emoji":
                spr = a_emoji(z, ph, it["seed"], it["ch"])
            elif kind == "bambu":
                spr = a_bambu(z, round(ph * 12) / 12, it["seed"], grow=round(grow * 10) / 10)
            else:
                spr = DRAW.get(kind, lambda z, ph, r: a_emoji(z, ph, r, "✨"))(z, round(ph * 12) / 12, it["seed"])
            if it.get("siluet"):
                a = spr.getchannel("A")
                spr = Image.new("RGBA", spr.size, (20, 20, 30, 255))
                spr.putalpha(a.point(lambda v: v * 0.55))
            if (it.get("bg") or (not it["hero"] and it["depth"] < 0.6 and self.shot == "dekat")) and not it.get("siluet"):
                spr = spr.filter(ImageFilter.GaussianBlur(max(2, z // 60)))
            if len(_SPR) > 600:
                _SPR.clear()
            _SPR[key] = spr
        if it["face"] < 0 and mv in ("renang", "terbang", "jalan") and kind not in ("pari",):
            spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
        sx, sy = (x - ox) * S, (y - oy) * S
        grounded = mv in ("jalan", "diam", "tumbuh") and not self.info.get("tanah") and kind != "emoji" or \
            (kind == "emoji" and mv == "diam" and not self.info.get("angkasa") and not self.info.get("air"))
        if grounded:
            px, py = int(sx - spr.width / 2), int(sy - spr.height)
            if not self.info.get("tanpa_bayang"):
                sh = Image.new("RGBA", (spr.width, max(8, spr.height // 6)), (0, 0, 0, 0))
                ImageDraw.Draw(sh).ellipse((spr.width * 0.12, 0, spr.width * 0.88, sh.height), fill=(0, 0, 0, 80))
                img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (px, int(sy - sh.height * 0.6)))
        else:
            px, py = int(sx - spr.width / 2), int(sy - spr.height / 2)
        if -spr.width < px < W and -spr.height < py < H:
            img.alpha_composite(spr, (max(0, px), max(0, py)),
                                (max(0, -px), max(0, -py)))

    def _fx(self, img, t, cam=None):
        fx = self.info.get("fx", [])
        d = ImageDraw.Draw(img)
        r = random.Random(7)
        if "gelembung" in fx:
            for k in range(26):
                x = r.uniform(0, W) + math.sin(t * 2 + k) * 14
                y = (r.uniform(0, H) - t * r.uniform(80, 200)) % H
                s = r.uniform(5, 16)
                d.ellipse((x - s, y - s, x + s, y + s), outline=(255, 255, 255, 170), width=3)
                d.ellipse((x - s * 0.5, y - s * 0.6, x - s * 0.1, y - s * 0.2), fill=(255, 255, 255, 200))
        if "partikel" in fx or "salju_laut" in fx:
            n = 60 if "salju_laut" in fx else 35
            for k in range(n):
                x = (r.uniform(0, W) + t * r.uniform(-10, 10)) % W
                y = (r.uniform(0, H) + t * r.uniform(10, 30)) % H
                s = r.uniform(1.5, 4)
                d.ellipse((x - s, y - s, x + s, y + s), fill=(230, 240, 255, r.randint(80, 180)))
        if "kilau" in fx:
            for k in range(10):
                x, y = r.uniform(0, W), r.uniform(H * 0.2, H)
                a = int(120 + 120 * math.sin(t * 3 + k))
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(90, 230, 255, max(0, a)))
        if "debu_cahaya" in fx:
            for k in range(22):
                x = (r.uniform(0, W) + t * r.uniform(10, 30)) % W
                y = (r.uniform(0, H) - t * r.uniform(5, 20)) % H
                s = r.uniform(2, 5)
                d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 250, 220, int(90 + 70 * math.sin(t * 2 + k))))
        if "kunang" in fx:
            for k in range(24):
                x = r.uniform(0, W) + math.sin(t * 0.8 + k) * 40
                y = r.uniform(H * 0.3, H) + math.cos(t * 0.7 + k) * 30
                a = max(0, int(255 * math.sin(t * 2.5 + k * 1.7)))
                d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(220, 255, 120, a))
        if "bintang" in fx:
            for k in range(30):
                x, y = r.uniform(0, W), r.uniform(0, H)
                a = max(0, int(255 * math.sin(t * 3 + k * 2.1)))
                s = 4
                d.line((x - s * 2, y, x + s * 2, y), fill=(255, 255, 255, a), width=2)
                d.line((x, y - s * 2, x, y + s * 2), fill=(255, 255, 255, a), width=2)
        if "hujan" in fx:
            for k in range(120):
                x = (r.uniform(0, W) + t * 200) % W
                y = (r.uniform(0, H) + t * 1600 * r.uniform(0.8, 1.2)) % H
                d.line((x, y, x - 10, y + 40), fill=(200, 210, 240, 120), width=2)
        if "kilat" in fx:
            cyc = t % 1.7
            if cyc < 0.35:
                rr = random.Random(int(t / 1.7))
                x = rr.uniform(W * 0.2, W * 0.8)
                pts = [(x, 0)]
                y = 0
                while y < H * 0.75:
                    y += rr.uniform(60, 130)
                    x += rr.uniform(-90, 90)
                    pts.append((x, y))
                a = int(255 * (1 - cyc / 0.35))
                flash = Image.new("RGBA", img.size, (220, 230, 255, int(a * 0.35)))
                img.alpha_composite(flash)
                d = ImageDraw.Draw(img)
                d.line(pts, fill=(255, 255, 255, a), width=10)
                d.line(pts, fill=(200, 220, 255, a), width=22)
                d.line(pts, fill=(255, 255, 255, a), width=8)
        if "asap" in fx or "abu" in fx:
            cx, cy, z = cam
            vw, vh = SW / z, SH / z
            kx, ky = self.info.get("kawah", (SW / 2, SH * 0.3))
            # the crater sits on the far layer (parallax 0.55)
            lx = min(max(SW / 2 + (cx - SW / 2) * 0.55, vw / 2), SW - vw / 2)
            ly = min(max(SH / 2 + (cy - SH / 2) * 0.55, vh / 2), SH - vh / 2)
            kx, ky = (kx - (lx - vw / 2)) * W / vw, (ky - (ly - vh / 2)) * W / vw
            big = 1.6 if self.var == "letus" or self.var == "krakatau" else 1.0
            smoke = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ds = ImageDraw.Draw(smoke)
            for k in range(22):
                u = ((t * 0.16 + k / 22) % 1.0)
                x = kx + math.sin(k * 2.3) * 50 * (1 + u * 4) * big
                y = ky - 20 - u * H * 0.42 * big
                s = (40 + u * 220) * big
                g = int(110 + 60 * math.sin(k))
                ds.ellipse((x - s, y - s, x + s, y + s), fill=(g, g - 8, g - 4, int(170 * (1 - u) * min(1, u * 6))))
            img.alpha_composite(smoke.filter(ImageFilter.GaussianBlur(6)))
            d = ImageDraw.Draw(img)
            for k in range(40):
                x = (r.uniform(0, W) + t * 30) % W
                y = (r.uniform(0, H) + t * 60) % H
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 140, 60, 160))
        if "kilau_air" in fx:
            for k in range(20):
                x, y = r.uniform(0, W), r.uniform(H * 0.45, H * 0.8)
                a = max(0, int(200 * math.sin(t * 2.5 + k * 1.3)))
                d.line((x - 18, y, x + 18, y), fill=(255, 255, 255, a), width=4)
        if "data" in fx:
            for k in range(16):
                x = r.uniform(0, W)
                y = (r.uniform(0, H) - t * 120) % H
                d.rectangle((x, y, x + 4, y + 30), fill=(110, 230, 255, 120))
        for name in fx:
            if name in FX_EXTRA:
                FX_EXTRA[name](self, img, t, cam)
                d = ImageDraw.Draw(img)
        if "gelombang_suara" in fx:
            for k in range(4):
                u = (t * 0.5 + k / 4) % 1.0
                R = 80 + u * 900
                d.ellipse((W / 2 - R, H * 0.4 - R * 0.6, W / 2 + R, H * 0.4 + R * 0.6), outline=(255, 230, 200, int(220 * (1 - u))), width=8)


_SPR = {}


# ----------------------------------------------------------------------------
# Fallback guess for a fact that has no "adegan" yet
# ----------------------------------------------------------------------------
GUESS = {"🐙": ("laut", ["gurita", "ikan*4"]), "🐠": ("laut", ["ikan*6"]), "🐟": ("laut", ["ikan*6"]),
         "🦈": ("laut", ["hiu", "ikan*5"]), "🐬": ("laut.polos", ["lumba", "lumba*2"]), "🐋": ("laut.polos", ["paus", "ikan*6"]),
         "🦋": ("taman", ["kupu", "kupu*3"]), "🐝": ("taman", ["lebah", "lebah*3"]), "🐜": ("tanah", ["semut", "semut*4"]),
         "🐘": ("padang", ["gajah", "burung*2"]), "🦒": ("padang", ["jerapah", "burung*2"]), "🪐": ("angkasa", ["jupiter"]),
         "🌙": ("angkasa", ["bulan", "bumi"]), "☀️": ("angkasa", ["matahari", "bumi"]), "🌋": ("gunung", ["burung*3"]),
         "🌳": ("hutan", ["burung*3"]), "⚡": ("langit.badai", ["burung"]), "🌈": ("langit.pelangi", ["burung*3"]),
         "🦀": ("pantai", ["kepiting", "kelapa"]), "🦜": ("hutan", ["cendrawasih", "kupu*2"])}


def spec_for(fact):
    if fact.get("adegan"):
        return fact["adegan"]
    latar, aktor = GUESS.get(fact.get("emo", ""), ("taman", [f"emoji:{fact.get('emo', '✨')}", "kupu*2"]))
    return {"latar": latar, "aktor": aktor}
