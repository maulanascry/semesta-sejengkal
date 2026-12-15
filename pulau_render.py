"""Renderer for Semesta Sejengkal: a miniature 2.5D island seen as a tabletop model.

Pure Pillow. The terrain (tiles, houses, trees) is drawn once into a large base image; each frame
crops it for the camera, scales it to 1080x1920 and draws the villagers, icons and the text on top.
"""
import math
import random
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import journey_render as jr
import pulau_art as pa
import pulau_sim as ps

FONT_DIR = "/usr/share/fonts/opentype/inter/"
W, H = 1080, 1920
TW, TH, HZ = 96, 48, 20            # tile width/height on the base image, px per height unit
LEVEL = {ps.SEA: 0.35, ps.SAND: 1.0, ps.LAND: 1.6, ps.HILL: 2.8}
SLAB = 1.6                          # wooden board thickness below sea level
PAD_X, PAD_Y = 260, 420
CREAM = (246, 241, 230)
INK = (24, 24, 28)
BLUE = (37, 99, 235)
TOP = {"laut": (124, 192, 228), "pasir": (238, 216, 160), "rumput": (146, 198, 108), "hutan": (128, 184, 96),
       "sawah": (118, 196, 84), "bukit": (160, 176, 112), "mata_air": (160, 176, 112), "pasar": (206, 190, 150)}
SOIL = (150, 112, 78)
WOOD = (196, 150, 104)

_fonts = {}


def font(size, w="Black", display=True):
    key = (size, w, display)
    if key not in _fonts:
        try:
            _fonts[key] = ImageFont.truetype(FONT_DIR + ("InterDisplay-" if display else "Inter-") + w + ".otf", size)
        except OSError:
            _fonts[key] = jr.get_font(size)
    return _fonts[key]


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def mixc(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ----------------------------------------------------------------------------- projection
class Iso:
    def __init__(self, st):
        self.h = st["world"]["height"]
        self.k = st["world"]["kind"]
        self.ox = PAD_X + ps.N * TW / 2
        self.oy = PAD_Y

    def lvl(self, i, j):
        a, b = int(round(i)), int(round(j))
        a, b = max(0, min(ps.N - 1, a)), max(0, min(ps.N - 1, b))
        return LEVEL[self.h[a][b]]

    def p(self, i, j, z=None):
        """Tile coords (centre of tile i,j is i+0.5, j+0.5) -> base image px."""
        if z is None:
            z = self.lvl(i - 0.5, j - 0.5)
        return self.ox + (i - j) * TW / 2, self.oy + (i + j) * TH / 2 - z * HZ

    def size(self):
        return int(PAD_X * 2 + ps.N * TW), int(PAD_Y * 2 + ps.N * TH)


# ----------------------------------------------------------------------------- terrain
def _tile(d, iso, i, j, top, z, side_col, base=-SLAB, stripes=False):
    P = lambda a, b, zz: iso.p(a, b, zz)  # noqa: E731
    t = [P(i, j, z), P(i + 1, j, z), P(i + 1, j + 1, z), P(i, j + 1, z)]
    # right face (+i side) and left face (+j side)
    d.polygon([P(i + 1, j, z), P(i + 1, j + 1, z), P(i + 1, j + 1, base), P(i + 1, j, base)], fill=shade(side_col, 0.66))
    d.polygon([P(i, j + 1, z), P(i + 1, j + 1, z), P(i + 1, j + 1, base), P(i, j + 1, base)], fill=shade(side_col, 0.84))
    d.polygon(t, fill=top)
    if stripes:
        for s in (0.25, 0.5, 0.75):
            d.line([P(i + s, j + 0.08, z), P(i + s, j + 0.92, z)], fill=shade(top, 0.86), width=3)


def box(d, iso, i, j, w, dd, h, col, z0=None, roof=None, roof_h=0.0):
    """Box centred on tile coords (i, j) with height h (in height units)."""
    if z0 is None:
        z0 = iso.lvl(i, j)
    a0, a1, b0, b1 = i - w / 2, i + w / 2, j - dd / 2, j + dd / 2
    P = iso.p
    d.polygon([P(a1, b0, z0 + h), P(a1, b1, z0 + h), P(a1, b1, z0), P(a1, b0, z0)], fill=shade(col, 0.68))
    d.polygon([P(a0, b1, z0 + h), P(a1, b1, z0 + h), P(a1, b1, z0), P(a0, b1, z0)], fill=shade(col, 0.86))
    if roof:
        top = z0 + h
        ridge0, ridge1 = P(a0, (b0 + b1) / 2, top + roof_h), P(a1, (b0 + b1) / 2, top + roof_h)
        d.polygon([P(a0, b0, top), P(a1, b0, top), ridge1, ridge0], fill=shade(roof, 1.08))
        d.polygon([P(a0, b1, top), P(a1, b1, top), ridge1, ridge0], fill=shade(roof, 0.82))
        d.polygon([P(a1, b0, top), P(a1, b1, top), ridge1], fill=shade(roof, 0.66))
    else:
        d.polygon([P(a0, b0, z0 + h), P(a1, b0, z0 + h), P(a1, b1, z0 + h), P(a0, b1, z0 + h)], fill=shade(col, 1.1))


def tree(d, iso, i, j, s=1.0, col=(58, 150, 74)):
    z = iso.lvl(i, j)
    box(d, iso, i, j, 0.08 * s, 0.08 * s, 0.9 * s, (120, 82, 50), z0=z)
    top = iso.p(i, j, z + 3.4 * s)
    l, r = iso.p(i - 0.22 * s, j + 0.22 * s, z + 0.9 * s), iso.p(i + 0.22 * s, j - 0.22 * s, z + 0.9 * s)
    f = iso.p(i + 0.22 * s, j + 0.22 * s, z + 0.9 * s)
    d.polygon([top, l, f], fill=shade(col, 1.06))
    d.polygon([top, f, r], fill=shade(col, 0.76))


def palm(d, iso, i, j):
    z = iso.lvl(i, j)
    base = iso.p(i, j, z)
    topp = iso.p(i + 0.1, j - 0.05, z + 3.6)
    d.line([base, topp], fill=(140, 100, 60), width=7)
    for a in range(6):
        ang = a / 6 * math.tau
        tip = (topp[0] + math.cos(ang) * 30, topp[1] + math.sin(ang) * 14 + 8)
        d.polygon([topp, tip, (tip[0] + 6, tip[1] + 6)], fill=(70, 160, 80) if a % 2 else (52, 136, 64))


def boat(d, iso, i, j):
    z = LEVEL[ps.SEA]
    P = iso.p
    pts = [P(i - 0.35, j - 0.12, z + 0.25), P(i + 0.35, j - 0.12, z + 0.25), P(i + 0.45, j, z + 0.3),
           P(i + 0.35, j + 0.12, z + 0.25), P(i - 0.35, j + 0.12, z + 0.25)]
    d.polygon([P(i - 0.35, j + 0.12, z), P(i + 0.35, j + 0.12, z), P(i + 0.45, j, z), P(i + 0.45, j, z + 0.3),
               P(i + 0.35, j + 0.12, z + 0.25), P(i - 0.35, j + 0.12, z + 0.25)], fill=(176, 92, 60))
    d.polygon(pts, fill=(214, 120, 80))
    d.line([P(i, j, z + 0.3), P(i, j, z + 2.2)], fill=(90, 70, 50), width=4)
    d.polygon([P(i, j, z + 2.1), P(i, j, z + 0.6), P(i + 0.3, j, z + 0.7)], fill=(250, 248, 240))


def mbah_spot(st):
    """The tile of Mbah Wowo's pendopo: dry land a little way out of Kampung Sawah, toward the middle."""
    world = st["world"]
    hi, hj = ps.KAMPUNG["sawah"]["home"]
    best, bd = (hi, hj), 1e9
    for i in range(ps.N):
        for j in range(ps.N):
            if world["kind"][i][j] not in ("rumput", "pasir"):
                continue
            r = math.hypot(i - hi, j - hj)
            if 2.6 <= r <= 4.5:
                dd = abs(r - 3.2) + 0.15 * math.hypot(i - ps.N / 2, j - ps.N / 2)
                if dd < bd:
                    best, bd = (i, j), dd
    return best


_mbah_spr = {}


def mbah_figure(img, x, y, s):
    """Mbah Wowo sitting in his pendopo, s px tall."""
    key = int(s / 4) * 4
    if key < 12:
        return
    if key not in _mbah_spr:
        import mbahwowo
        m = mbahwowo.mbah(0.0, "open", None)
        m = m.crop(m.getbbox())
        _mbah_spr[key] = m.resize((max(1, int(key * m.width / m.height)), key), Image.LANCZOS)
    m = _mbah_spr[key]
    img.paste(m, (int(x - m.width / 2), int(y - m.height)), m)


def build_terrain(st):
    iso = Iso(st)
    img = Image.new("RGB", iso.size(), CREAM)
    # board shadow
    sh = Image.new("L", img.size, 0)
    corners = [iso.p(0, 0, -SLAB), iso.p(ps.N, 0, -SLAB), iso.p(ps.N, ps.N, -SLAB), iso.p(0, ps.N, -SLAB)]
    ImageDraw.Draw(sh).polygon([(x + 30, y + 60) for x, y in corners], fill=110)
    sh = sh.resize((img.width // 8, img.height // 8)).filter(ImageFilter.GaussianBlur(10)).resize(img.size)
    img.paste(Image.new("RGB", img.size, (120, 100, 70)), (0, 0), sh)
    d = ImageDraw.Draw(img)
    # wooden board
    P = iso.p
    zt = LEVEL[ps.SEA] - 0.05
    d.polygon([P(ps.N, 0, zt), P(ps.N, ps.N, zt), P(ps.N, ps.N, -SLAB), P(ps.N, 0, -SLAB)], fill=shade(WOOD, 0.7))
    d.polygon([P(0, ps.N, zt), P(ps.N, ps.N, zt), P(ps.N, ps.N, -SLAB), P(0, ps.N, -SLAB)], fill=shade(WOOD, 0.88))
    rnd = random.Random(st["seed"])
    world = st["world"]
    order = sorted(((i, j) for i in range(ps.N) for j in range(ps.N)), key=lambda t: t[0] + t[1])
    for i, j in order:
        k = world["kind"][i][j]
        h = world["height"][i][j]
        z = LEVEL[h]
        top = TOP.get(k, TOP["rumput"])
        if k == "laut":
            top = mixc(top, (150, 210, 238), rnd.random() * 0.35)
            _tile(d, iso, i, j, top, z, (92, 150, 190), base=-SLAB + 0.6)
        else:
            side = (214, 190, 140) if h == ps.SAND else SOIL
            _tile(d, iso, i, j, top, z, side, stripes=(k == "sawah"))
    # board front edge drawn over the water sides
    d.polygon([P(ps.N, 0, zt - 0.6), P(ps.N, ps.N, zt - 0.6), P(ps.N, ps.N, -SLAB), P(ps.N, 0, -SLAB)], fill=shade(WOOD, 0.7))
    d.polygon([P(0, ps.N, zt - 0.6), P(ps.N, ps.N, zt - 0.6), P(ps.N, ps.N, -SLAB), P(0, ps.N, -SLAB)], fill=shade(WOOD, 0.88))
    # spring: pond on the hill
    si, sj = ps.SPRING
    z = LEVEL[ps.HILL]
    cx_, cy_ = si + 0.5, sj + 0.5
    def ring(r, zz, n=20):
        return [P(cx_ + r * math.cos(k * math.tau / n), cy_ + r * math.sin(k * math.tau / n), zz) for k in range(n)]
    d.polygon(ring(1.25, z + 0.01), fill=(132, 128, 120))
    d.polygon(ring(1.05, z + 0.02), fill=(70, 150, 214))
    d.polygon(ring(0.8, z + 0.03), fill=(96, 180, 236))
    d.polygon([P(cx_ - 0.4, cy_ - 0.35, z + 0.04), P(cx_ + 0.05, cy_ - 0.45, z + 0.04), P(cx_ - 0.1, cy_ - 0.15, z + 0.04)],
              fill=(205, 236, 252))
    for k in range(9):
        ang = k * math.tau / 9 + 0.3
        box(d, iso, cx_ + 1.22 * math.cos(ang) - 0.17, cy_ + 1.22 * math.sin(ang) - 0.15, 0.34, 0.3, 0.28 + 0.1 * (k % 2),
            (156, 154, 148))
    objs = []
    for i in range(ps.N):
        for j in range(ps.N):
            k = world["kind"][i][j]
            if k == "hutan":
                objs.append((i + j + 1, "tree", i + 0.5 + rnd.uniform(-0.15, 0.15), j + 0.5 + rnd.uniform(-0.15, 0.15)))
            elif k == "bukit" and rnd.random() < 0.25:
                objs.append((i + j + 1, "tree", i + 0.5, j + 0.5))
    # houses
    for kk, info in ps.KAMPUNG.items():
        hi, hj = info["home"]
        rr = random.Random(hash(kk) % 1000)
        n = 8
        for m in range(n):
            a = m / n * math.tau + rr.uniform(-0.2, 0.2)
            r = 1.6 + rr.uniform(-0.3, 0.4)
            objs.append((hi + hj + 1, "house_" + kk, hi + 0.5 + r * math.cos(a), hj + 0.5 + r * math.sin(a)))
    objs.append((sum(ps.KAMPUNG["sawah"]["home"]) + 1, "lumbung", ps.KAMPUNG["sawah"]["home"][0] + 0.5,
                 ps.KAMPUNG["sawah"]["home"][1] + 0.5))
    for t in ps.coast_tiles(world, ps.KAMPUNG["pantai"]["home"], 7)[:6:2]:
        objs.append((t[0] + t[1] + 1, "palm", t[0] + 0.5, t[1] + 0.5))
    # boats on the water next to Pantai
    pi, pj = ps.KAMPUNG["pantai"]["home"]
    for a in range(ps.N):
        for b in range(ps.N):
            if world["kind"][a][b] == "laut" and 3.5 < math.hypot(a - pi, b - pj) < 5.2 and rnd.random() < 0.18:
                objs.append((a + b, "boat", a + 0.5, b + 0.5))
    mi, mj = ps.MARKET
    objs.append((mi + mj + 1, "pasar", mi + 0.5, mj + 0.5))
    bi, bj = mbah_spot(st)
    objs.append((bi + bj + 1, "pendopo", bi + 0.5, bj + 0.5))
    for _, kind, i, j in sorted(objs, key=lambda o: o[2] + o[3]):
        if kind == "tree":
            tree(d, iso, i, j, rnd.uniform(0.8, 1.1), col=rnd.choice([(58, 150, 74), (72, 164, 80), (50, 136, 66)]))
        elif kind == "house_sawah":
            box(d, iso, i, j, 0.55, 0.45, 1.3, (236, 214, 176), roof=(196, 78, 56), roof_h=1.0)
        elif kind == "house_pantai":
            box(d, iso, i, j, 0.5, 0.45, 1.2, (240, 236, 226), roof=(52, 110, 190), roof_h=0.9)
        elif kind == "lumbung":
            box(d, iso, i, j, 0.6, 0.6, 1.8, (200, 150, 90), roof=(140, 90, 50), roof_h=1.3)
        elif kind == "palm":
            palm(d, iso, i, j)
        elif kind == "boat":
            boat(d, iso, i, j)
        elif kind == "pendopo":                     # Mbah Wowo's open pavilion: four posts and a roof
            z0 = iso.lvl(i, j)
            box(d, iso, i, j, 0.9, 0.9, 0.08, (190, 150, 100), z0=z0)
            for a, b in ((-0.38, -0.38), (0.38, -0.38), (-0.38, 0.38), (0.38, 0.38)):
                box(d, iso, i + a, j + b, 0.08, 0.08, 1.1, (110, 72, 44), z0=z0)
            box(d, iso, i, j, 1.0, 1.0, 0.05, (120, 78, 46), z0=z0 + 1.1, roof=(150, 80, 44), roof_h=0.8)
        elif kind == "pasar":
            box(d, iso, i - 0.2, j, 0.5, 0.5, 1.0, (210, 180, 130), roof=(230, 160, 40), roof_h=0.6)
            box(d, iso, i + 0.35, j + 0.2, 0.25, 0.25, 0.5, (150, 110, 70))
    return iso, img


# ----------------------------------------------------------------------------- camera
class Camera:
    def __init__(self, cx, cy, zoom):
        self.cx, self.cy, self.zoom = cx, cy, zoom

    def rect(self):
        w, h = W / self.zoom, H / self.zoom
        return self.cx - w / 2, self.cy - h / 2, self.cx + w / 2, self.cy + h / 2

    def s(self, x, y):
        x0, y0, _, _ = self.rect()
        return (x - x0) * self.zoom, (y - y0) * self.zoom


def mix_cam(a, b, t):
    t = jr.ease(max(0.0, min(1.0, t)))
    za = math.log(a.zoom) + (math.log(b.zoom) - math.log(a.zoom)) * t
    return Camera(a.cx + (b.cx - a.cx) * t, a.cy + (b.cy - a.cy) * t, math.exp(za))


_bg_cache = {}
_ts_mask = None


def tilt_shift(im):
    """Blur the top and bottom of the frame, like a photo of a model, so the middle reads as tiny."""
    global _ts_mask
    if _ts_mask is None:
        m = Image.new("L", (1, H), 0)
        for y in range(H):
            if y < 700:
                v = (700 - y) / 700
            elif y > 1250:
                v = (y - 1250) / 520
            else:
                v = 0
            m.putpixel((0, y), int(255 * min(1.0, v) ** 1.3))
        _ts_mask = m.resize((W, H))
    small = im.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2.2))
    return Image.composite(small.resize((W, H), Image.BILINEAR), im, _ts_mask)


def background(base, cam):
    key = (round(cam.cx), round(cam.cy), round(cam.zoom, 4))
    if key in _bg_cache:
        return _bg_cache[key].copy()
    x0, y0, x1, y1 = cam.rect()
    im = Image.new("RGB", (W, H), CREAM)
    a0, b0 = max(0.0, x0), max(0.0, y0)
    a1, b1 = min(base.width, x1), min(base.height, y1)
    if a1 > a0 and b1 > b0:
        z = cam.zoom
        tw_, th_ = max(1, round((a1 - a0) * z)), max(1, round((b1 - b0) * z))
        part = base.resize((tw_, th_), Image.BILINEAR, box=(a0, b0, a1, b1))
        im.paste(part, (round((a0 - x0) * z), round((b0 - y0) * z)))
    im = tilt_shift(im)
    if len(_bg_cache) > 4:
        _bg_cache.clear()
    _bg_cache[key] = im
    return im.copy()


# ----------------------------------------------------------------------------- villagers
def figurine(img, x, y, s, shirt, leader=False, bob=0.0, faded=False):
    """Rounded little figure standing at screen (x, y). s = px height of the whole figure."""
    if s < 6:
        return
    d = ImageDraw.Draw(img, "RGBA")
    y -= bob
    d.ellipse((x - s * 0.32, y - s * 0.09, x + s * 0.32, y + s * 0.09), fill=(40, 30, 10, 70))
    bw = s * 0.25
    d.rounded_rectangle((x - bw, y - s * 0.6, x + bw, y), radius=max(1, int(bw * 0.9)), fill=shirt)
    d.rounded_rectangle((x + bw * 0.1, y - s * 0.6, x + bw, y), radius=max(1, int(bw * 0.9)), fill=shade(shirt, 0.78))
    r = s * 0.23
    hx, hy = x, y - s * 0.76
    d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(246, 204, 168))
    d.chord((hx - r, hy - r, hx + r, hy + r), 190, 350, fill=(58, 42, 36))
    if s > 22:
        e = max(1.0, r * 0.12)
        for ex in (-0.32, 0.25):
            d.ellipse((hx + r * ex - e, hy + r * 0.1 - e, hx + r * ex + e, hy + r * 0.1 + e * 1.4), fill=(30, 30, 34))
    if leader:
        cy = hy - r * 1.05
        cw = r * 0.9
        d.polygon([(hx - cw, cy), (hx - cw, cy - r * 0.6), (hx - cw * 0.5, cy - r * 0.25), (hx, cy - r * 0.75),
                   (hx + cw * 0.5, cy - r * 0.25), (hx + cw, cy - r * 0.6), (hx + cw, cy)], fill=(250, 196, 40))


_emoji = {}


def emoji(ch, size):
    size = max(8, int(size))
    key = (ch, size)
    if key not in _emoji:
        im = jr.emoji_img(ch, 109)
        _emoji[key] = im.resize((size, size), Image.LANCZOS) if im is not None else None
    return _emoji[key]


def paste_icon(img, ch, x, y, size):
    im = emoji(ch, size)
    if im is None:
        return
    pad = int(size * 0.18)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((x - size / 2 - pad, y - size / 2 - pad, x + size / 2 + pad, y + size / 2 + pad), fill=(255, 255, 255, 235))
    img.paste(im, (int(x - size / 2), int(y - size / 2)), im)


CARRY = {"air": "💧", "beras": "🌾", "ikan": "🐟"}
ACT_ICON = {"mencuri": "🤫", "marah": "💢", "diusir": "💢", "dagang": "🤝", "menggali": "⛏️", "menutup": "🪨",
            "berbagi": "🤝", "masak": "🍳", "mencuci": "🧺", "menjahit": "🧵", "menjemur": "🐟"}


def agent_pos(agent, act, f, guard_tile=None, spot=None):
    """Tile position during the day. f in [0,1]: walk out, work, walk back. spot overrides where they stop."""
    home = agent["home"]
    a, target, carry = act if act else ("istirahat", home, None)
    if guard_tile is not None:
        return (guard_tile[0] + 2.7, guard_tile[1] + 2.6), "jaga", None
    tgt = (target[0] + 0.5, target[1] + 0.5) if a != "istirahat" else (home[0] + 0.5, home[1] + 0.5)
    if tuple(target) == tuple(ps.SPRING):
        tgt = (tgt[0] + 3.6, tgt[1] + 3.4)       # queue below the guard, off the pond
    off = ((agent["id"] * 37) % 11 / 11 - 0.5) * 0.7, ((agent["id"] * 53) % 13 / 13 - 0.5) * 0.7
    tgt = (tgt[0] + off[0], tgt[1] + off[1]) if spot is None else spot
    hm = (home[0] + 0.5, home[1] + 0.5)
    if a == "istirahat":
        wob = 0.25 * math.sin(f * math.tau + agent["id"])
        return (hm[0] + wob, hm[1] + 0.2 * math.cos(f * 5 + agent["id"])), a, None
    if f < 0.38:
        t = jr.ease(f / 0.38)
        return (hm[0] + (tgt[0] - hm[0]) * t, hm[1] + (tgt[1] - hm[1]) * t), a, None
    if f < 0.62:
        return tgt, a, None
    t = jr.ease((f - 0.62) / 0.38)
    return (tgt[0] + (hm[0] - tgt[0]) * t, tgt[1] + (hm[1] - tgt[1]) * t), a, carry


# ----------------------------------------------------------------------------- overlays
_WM = None


def watermark(img):
    """Small channel badge (logo + name) under the header, clear of the Shorts buttons."""
    global _WM
    if _WM is None:
        import os
        f = font(28, "Bold", False)
        text = "Semesta Sejengkal"
        tw = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f))
        h, pad = 56, 10
        badge = Image.new("RGBA", (h + 12 + tw + 24, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(badge)
        d.rounded_rectangle((0, 0, badge.width - 1, h - 1), radius=h // 2, fill=(255, 255, 255, 200))
        lp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "brand", "logo-128.png")
        if os.path.exists(lp):
            logo = Image.open(lp).convert("RGBA").resize((h - 8, h - 8), Image.LANCZOS)
            badge.paste(logo, (4, 4), logo)
        d.text((h + 6, h // 2), text, font=f, fill=(40, 40, 48, 235), anchor="lm")
        _WM = badge
    img.paste(_WM, (W - 48 - _WM.width, 420), _WM)


def header(img, label, title, pill, u=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    x = 64
    # soft cream fade behind the text so it reads over the map
    fade = Image.new("L", (1, 560))
    for y in range(560):
        fade.putpixel((0, y), int(235 * max(0.0, min(1.0, (520 - y) / 200))))
    img.paste(Image.new("RGB", (W, 560), CREAM), (0, 0), fade.resize((W, 560)))
    d.ellipse((x, 128, x + 16, 144), fill=BLUE)
    d.text((x + 30, 136), label.upper(), font=font(30, "Bold", False), fill=(70, 70, 76), anchor="lm")
    f = font(92)
    tw = d.textlength(title, font=f)
    if tw > W - 2 * x:
        f = font(int(92 * (W - 2 * x) / tw))
    d.text((x, 176), title, font=f, fill=INK)
    if pill:
        pf = font(60, "ExtraBold")
        pw = d.textlength(pill, font=pf)
        if pw > W - 2 * x - 50:
            pf = font(int(60 * (W - 2 * x - 50) / pw), "ExtraBold")
            pw = d.textlength(pill, font=pf)
        k = jr.back_out(min(1.0, u * 2.2))
        w_ = (pw + 44) * k
        y0 = 292
        if w_ > 30:
            d.rounded_rectangle((x - 4, y0, x - 4 + w_, y0 + 90), radius=26, fill=BLUE)
            if k > 0.9:
                d.text((x + 18, y0 + 45), pill, font=pf, fill=(255, 255, 255), anchor="lm")


def stats(img, snap, y=1440):
    d = ImageDraw.Draw(img, "RGBA")
    for n, k in enumerate(("sawah", "pantai")):
        x0 = 40 + n * 510
        x1 = x0 + 490
        d.rounded_rectangle((x0, y + 8, x1, y + 128), radius=28, fill=(60, 45, 20, 40))
        d.rounded_rectangle((x0, y, x1, y + 120), radius=28, fill=(255, 255, 255))
        col = ps.KAMPUNG[k]["color"]
        d.rounded_rectangle((x0 + 18, y + 18, x0 + 32, y + 102), radius=7, fill=col)
        d.text((x0 + 50, y + 36), ps.KAMPUNG[k]["label"], font=font(30, "Bold", False), fill=(60, 60, 66), anchor="lm")
        items = [("👥", snap["pop"][k]), ("🍚" if k == "sawah" else "🐟", snap["food"][k]), ("💧", snap["water"][k])]
        cx = x0 + 50
        for ch, v in items:
            im = emoji(ch, 38)
            if im is not None:
                img.paste(im, (int(cx), y + 64), im)
            d.text((cx + 46, y + 84), str(v), font=font(40, "ExtraBold"), fill=INK, anchor="lm")
            cx += 140


def caption(img, words, t, y=1630):
    if not words:
        return
    cur = None
    for i, (w, s, e) in enumerate(words):
        if s <= t:
            cur = i
    if cur is None:
        return
    start, k = 0, 0
    bounds = []
    for i, (w, _, _) in enumerate(words):
        k += 1
        if k == 3 or w[-1:] in ".,!?:" or i == len(words) - 1:
            bounds.append((start, i + 1))
            start, k = i + 1, 0
    start, end = next((a, b) for a, b in bounds if a <= cur < b)
    chunk = words[start:end]
    d = ImageDraw.Draw(img, "RGBA")
    f = font(66, "ExtraBold")
    widths = [d.textlength(w, font=f) for w, _, _ in chunk]
    gap = 20
    total = sum(widths) + gap * (len(chunk) - 1) + 64
    if total > W - 60:
        f = font(int(66 * (W - 124) / (total - 64)), "ExtraBold")
        widths = [d.textlength(w, font=f) for w, _, _ in chunk]
        total = sum(widths) + gap * (len(chunk) - 1) + 64
    x = (W - total) / 2
    d.rounded_rectangle((x, y + 12, x + total, y + 132), radius=34, fill=(60, 45, 20, 45))
    d.rounded_rectangle((x, y, x + total, y + 120), radius=34, fill=(255, 255, 255))
    cx = x + 32
    for k, ((w, _, _), ww) in enumerate(zip(chunk, widths)):
        if start + k == cur:
            d.rounded_rectangle((cx - 10, y + 22, cx + ww + 10, y + 98), radius=16, fill=BLUE)
            d.text((cx, y + 60), w, font=f, fill=(255, 255, 255), anchor="lm")
        else:
            d.text((cx, y + 60), w, font=f, fill=INK if start + k < cur else (90, 90, 96), anchor="lm")
        cx += ww + gap


def name_tag(img, x, y, text, col):
    d = ImageDraw.Draw(img, "RGBA")
    f = font(30, "ExtraBold")
    w_ = d.textlength(text, font=f)
    d.rounded_rectangle((x - w_ / 2 - 16, y - 50, x + w_ / 2 + 16, y - 8), radius=18, fill=col)
    d.polygon([(x - 8, y - 10), (x + 8, y - 10), (x, y)], fill=col)
    d.text((x, y - 29), text, font=f, fill=(255, 255, 255), anchor="mm")


def rain(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(int(t * 30))
    for _ in range(140):
        x, y = rnd.uniform(-200, W), rnd.uniform(0, H)
        d.line([(x, y), (x + 18, y + 46)], fill=(120, 170, 220, 120), width=3)


def vote_chips(img, options, u):
    d = ImageDraw.Draw(img, "RGBA")
    y = 1150
    a = int(235 * min(1.0, u * 4))
    d.rounded_rectangle((90, y - 100, W - 90, y + 398), radius=44, fill=(60, 45, 20, a // 5))
    d.rounded_rectangle((90, y - 108, W - 90, y + 388), radius=44, fill=(250, 245, 234, a))
    d.text((W / 2, y - 48), "Kejadian berikutnya, kalian yang pilih:", font=font(38, "Bold", False), fill=INK,
           anchor="mm")
    d.text((W / 2, y + 350), "Tulis di komentar", font=font(32, "Bold", False),
           fill=(90, 90, 96), anchor="mm")
    for n, (ch, text) in enumerate(options):
        k = jr.back_out(max(0.0, min(1.0, (u - 0.1 - n * 0.08) * 3)))
        if k <= 0:
            continue
        yy = y + 30 + n * 100
        f = font(46, "ExtraBold")
        tw = d.textlength(text, font=f) + 110
        x0 = W / 2 - tw / 2
        d.rounded_rectangle((x0, yy + 8, x0 + tw, yy + 88), radius=30, fill=(60, 45, 20, 45))
        d.rounded_rectangle((x0, yy, x0 + tw * k, yy + 80), radius=30, fill=(255, 255, 255))
        if k > 0.9:
            im = emoji(ch, 46)
            if im is not None:
                img.paste(im, (int(x0 + 24), yy + 17), im)
            d.text((x0 + 86, yy + 40), text, font=f, fill=INK, anchor="lm")


# ----------------------------------------------------------------------------- episode frames
class Episode:
    def __init__(self, st, record, scenes, timeline):
        self.st, self.rec, self.scenes, self.tl = st, record, scenes, timeline
        self.iso, self.base = pa.build_island(st)
        self.days = {d["day"]: d for d in record["days"]}
        self.first_day = record["days"][0]["day"]
        self.last_day = record["days"][-1]["day"]
        self.guard = None
        for e in record["log"]:
            if e["type"] == "guard" and e["who"]:
                self.guard = (e["who"][0], e["day"])
        self.leaders = {}
        for e in record["log"]:
            if e["type"] == "leader":
                self.leaders[e["who"][0]] = e["day"]
        self.rain_days = {d["day"] for d in record["days"] if d["snap"].get("rain")}
        self.land = land = [(i, j) for i in range(ps.N) for j in range(ps.N) if st["world"]["kind"][i][j] != "laut"]
        self.centre = (sum(p[0] for p in land) / len(land), sum(p[1] for p in land) / len(land))
        self.cams = [self.scene_cam(sc) for sc in scenes]
        self.looks = {a["id"]: pa.look(a) for a in st["agents"]}

    def tile_px(self, ij):
        return self.iso.p(ij[0] + 0.5, ij[1] + 0.5)

    def scene_cam(self, sc):
        if sc["cam"] == "wide":
            xs = [self.tile_px(q)[0] for q in self.land]
            ys = [self.tile_px(q)[1] for q in self.land]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            z = min(0.42, (W - 50) / (max(xs) - min(xs) + 2 * pa.TW))
            return Camera(cx, cy + 60 / z, z)
        if sc["cam"] == "mid":
            a, b = self.tile_px(ps.KAMPUNG["sawah"]["home"]), self.tile_px(ps.SPRING)
            return Camera((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 60, 0.5)
        if sc["cam"] == "follow" and sc.get("follow") is not None:
            sc = dict(sc, at=self.st["agents"][sc["follow"]]["home"])
        at = sc.get("at") or ps.KAMPUNG.get(sc["cam"], {}).get("home") or (ps.N / 2, ps.N / 2)
        cx, cy = self.tile_px(at)
        return Camera(cx, cy + 40, sc.get("zoom", 0.95))

    def day_at(self, sc, u):
        """Scene-local u in [0,1] -> (day, fraction of that day)."""
        d0, d1 = sc["days"]
        if d0 == d1:
            f = u * sc.get("day_speed", 1.0)
            return d0, f % 1.0 if sc.get("day_speed", 1.0) > 1 else min(0.999, f)
        lapse = 0.4
        if u < lapse:
            x = d0 + (d1 - d0) * (u / lapse)
            return int(x), x - int(x)
        return d1, min(0.999, (u - lapse) / (1 - lapse))

    def frame(self, t, words):
        idx = 0
        for i, tl in enumerate(self.tl):
            if t >= tl["start"]:
                idx = i
        sc, tl = self.scenes[idx], self.tl[idx]
        u = max(0.0, min(1.0, (t - tl["start"]) / max(0.01, tl["dur"])))
        cam = self.cams[idx]
        day, f = self.day_at(sc, u)
        day = max(self.first_day, min(self.last_day, day))
        if sc["cam"] == "follow" and sc.get("follow") is not None:
            a = self.st["agents"][sc["follow"]]
            pos, _, _ = agent_pos(a, self.days[day]["acts"].get(str(a["id"])), f)
            bx, by = self.iso.p(pos[0], pos[1])
            cam = Camera(bx, by + 60, cam.zoom)
        if idx > 0 and u * tl["dur"] < 0.8:
            cam = mix_cam(self.cams[idx - 1], cam, u * tl["dur"] / 0.8)
        elif sc.get("push"):
            cam = Camera(cam.cx, cam.cy, cam.zoom * (1 + 0.06 * u))
        img = background(self.base, cam).convert("RGBA")
        rec = self.days[day]
        snap = rec["snap"]
        d = ImageDraw.Draw(img, "RGBA")
        # canal
        if snap.get("canal") is not None and self.st.get("canal_path"):
            path = self.st["canal_path"]
            n = max(1, int(len(path) * max(0.03, snap["canal"])))
            pts = [cam.s(*self.iso.p(p[0] + 0.5, p[1] + 0.5)) for p in path[:n + 1]]
            if len(pts) > 1:
                d.line(pts, fill=(120, 84, 52), width=max(3, int(16 * cam.zoom)))
                wet = pts[len(pts) // 2:] if snap.get("blocked") else pts     # path runs Sawah -> spring
                if len(wet) > 1:
                    d.line(wet, fill=(96, 176, 230), width=max(2, int(7 * cam.zoom)))
                if snap.get("blocked"):
                    bx, by = pts[len(pts) // 2]
                    r = max(5, int(24 * cam.zoom))
                    for ox, oy, rr, c in ((-0.7, 0.2, 1.0, (122, 116, 106)), (0.6, 0.3, 0.9, (140, 132, 120)),
                                          (0, -0.4, 1.1, (160, 152, 138))):
                        x0, y0 = bx + ox * r, by + oy * r
                        d.ellipse((x0 - rr * r, y0 - rr * r * 0.8, x0 + rr * r, y0 + rr * r * 0.8), fill=c,
                                  outline=(70, 64, 58), width=max(1, int(2 * cam.zoom)))
        focus_ids = set(x for x in (sc.get("who") or []) if x is not None)
        # a face-off at the spring: the other person stands right beside the guard
        spot = None
        if (self.guard and self.guard[0] in focus_ids and len(focus_ids) == 2 and day >= self.guard[1]
                and tuple(sc.get("at") or ()) == tuple(ps.SPRING)):
            gp = agent_pos(self.st["agents"][self.guard[0]], None, 0, ps.SPRING)[0]
            spot = (gp[0] - 0.55, gp[1] + 0.95)
        # villagers, painter-sorted
        figs = []
        for a in self.st["agents"]:
            if a["id"] >= len(snap["alive"]) or not snap["alive"][a["id"]]:
                continue      # not born yet, or gone
            act = rec["acts"].get(str(a["id"]))
            g = None
            if self.guard and a["id"] == self.guard[0] and day >= self.guard[1]:
                g = ps.SPRING
            fa = f
            if a["id"] in focus_ids and day == sc["days"][1] and sc["days"][0] != sc["days"][1] or (
                    a["id"] in focus_ids and sc.get("type") == "compare"):
                fa = min(f, 0.6)          # the people in this beat stay where it happens
            sp = None
            if spot is not None and a["id"] in focus_ids and a["id"] != self.guard[0]:
                sp = spot
                if not act or tuple(act[1]) != tuple(ps.SPRING):
                    act = ("marah" if sc.get("type") == "compare" else "jalan_jauh", ps.SPRING, None)
            pos, what, carry = agent_pos(a, act, fa, g, sp)
            prev, _, _ = agent_pos(a, act, max(0.0, fa - 0.02), g, sp)
            bx, by = self.iso.p(pos[0], pos[1])
            x, y = cam.s(bx, by)
            px_, _ = cam.s(*self.iso.p(prev[0], prev[1]))
            moving = abs(x - px_) > 0.2 * cam.zoom
            right = x > px_
            if not moving and sp is not None:
                right = True                       # facing the guard
            if -80 < x < W + 80 and -60 < y < H + 160:
                figs.append((pos[0] + pos[1], a, x, y, what, carry, moving, right))
        focus = focus_ids
        size = 72 * cam.zoom
        compare = sc.get("type") == "compare"
        fxs = sorted(q[2] for q in figs if q[1]["id"] in focus)
        for _, a, x, y, what, carry, moving, right in sorted(figs, key=lambda q: q[0]):
            lead = a["id"] in self.leaders and day >= self.leaders[a["id"]]
            infocus = a["id"] in focus
            mood, pose, hold = "", "idle", carry
            if moving:
                pose = "walk"
            elif what in ("bertani", "menggali"):
                pose = "work"
            if what in ("marah",) or (infocus and compare):
                mood, pose = "angry", "angry"
            elif what == "diusir" or (infocus and sc.get("sad")):
                mood, hold = "sad", "kosong"
            elif what in ("ambil_air", "jalan_jauh") and not carry:
                hold = "kosong" if infocus else None
            sz = size * (1.35 if infocus else 1.0) * (0.55 if a.get("bayi") else 1.0)
            frame = int(t * 8 + a["id"]) % 4
            spr = pa.sprite(self.looks[a["id"]], sz, frame, pose, mood, hold, lead, right, big=infocus)
            img.paste(spr, (int(x - spr.width / 2), int(y - spr.height + sz * 0.04)), spr)
            ic = None
            if a["id"] in focus and sc.get("icon"):
                ic = sc["icon"]
            elif what in ACT_ICON and size > 20:
                ic = ACT_ICON[what]
            elif carry and size > 26 and (a["id"] % 3 == 0):
                ic = CARRY.get(carry)
            if what == "jaga" and size > 16:
                ic = "✋"
            if ic and (infocus or size > 40):
                if infocus:
                    side = (1 if right else -1) if len(fxs) != 2 else (-1 if x == fxs[0] else 1)
                    paste_icon(img, ic, x + sz * 0.48 * side, y - sz * 1.0, max(16, sz * 0.4))
                else:
                    paste_icon(img, ic, x, y - sz * 1.3, max(16, sz * 0.4))
        bi, bj = mbah_spot(self.st)                 # Mbah Wowo, the island's elder, always at his pendopo
        mx, my = cam.s(*self.iso.p(bi + 0.5, bj + 0.5))
        if -100 < mx < W + 100 and 0 < my < H + 100 and size > 26:
            mbah_figure(img, mx, my, size * 1.25)
            if sc.get("mbah") or (cam.zoom > 0.95 and not focus):
                name_tag(img, mx, my - size * 1.35, "Mbah Wowo", (240, 128, 40))
        tags = sorted([(x, y, a) for _, a, x, y, *_ in figs if a["id"] in focus], key=lambda q: q[0])
        if u > 0.42:
            for n, (x, y, a) in enumerate(tags):
                dx = 0
                if len(tags) == 2 and abs(tags[0][0] - tags[1][0]) < 190:
                    dx = (-1 if n == 0 else 1) * (95 - abs(tags[0][0] - tags[1][0]) / 2)
                name_tag(img, x + dx, y - size * 1.35 * 1.18, a["name"], ps.KAMPUNG[a["k"]]["color"])
        if sc.get("type") == "compare" and len(tags) == 2 and u > 0.5:
            mx = (tags[0][0] + tags[1][0]) / 2
            my = min(tags[0][1], tags[1][1]) - size * 0.85
            pulse = 1 + 0.18 * math.sin(t * 14)
            paste_icon(img, "💥", mx, my, size * 0.8 * pulse)
        if cam.zoom > 0.7 and not focus:
            sx, sy = cam.s(*self.iso.p(ps.SPRING[0] + 0.5, ps.SPRING[1] - 0.6))
            if 0 < sx < W and 380 < sy < 1400:
                name_tag(img, sx, sy - 40 * cam.zoom, "Mata air", (70, 150, 214))
        if day in self.rain_days or sc.get("rain"):
            rain(img, t)
        header(img, sc["label"], sc["title"], sc.get("pill"), u * tl["dur"] / 1.2)
        if sc.get("vote"):
            vote_chips(img, sc["vote"], u)
        else:
            stats(img, snap)
        caption(img, words, t)
        watermark(img)
        return img.convert("RGB")


def render_video(ep, timeline_words, total, out_path, fps=30, audio=None, log=print):
    n = int(total * fps)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for k in range(n):
        t = k / fps
        try:
            p.stdin.write(ep.frame(t, timeline_words).tobytes())
        except BrokenPipeError:            # ffmpeg stops at the end of the audio (-shortest)
            break
        if k % (fps * 5) == 0:
            log(f"  frame {k}/{n}")
    try:
        p.stdin.close()
    except BrokenPipeError:
        pass
    p.wait()
    if p.returncode != 0:
        raise RuntimeError("ffmpeg gagal")
