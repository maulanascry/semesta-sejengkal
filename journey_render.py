"""Renderer for "Kok Beda Sih?" — the journey of one everyday object, drawn on a world map.

Pure Pillow (no cairosvg), so it renders on GitHub Actions and in Termux alike.
One renderer serves both formats: 1080x1920 Shorts and 1920x1080 for the weekly long video.

Scene types (see kokbeda.py for the script schema):
  hook     big question, the object pops in over a glowing Indonesia
  station  the object travels along a dashed path to the next place; a card counts a number up
  compare  Indonesia next to 1-3 countries: highlighted on the map, bars race on a panel
  reveal   the answer: one big number counts up
  outro    back home; the top comment picks the next journey

Host: Jagad, a small globe with a red-and-white scarf. Lip-syncs to the voice envelope.
Map: Natural Earth 1:50m (public domain), simplified into data/world_50m.json.
Emoji: Noto Color Emoji when installed (apt: fonts-noto-color-emoji), else plain badges.
"""
import json
import math
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

from world_gfx import get_font, INK

_HERE = os.path.dirname(os.path.abspath(__file__))
WORLD_FILE = os.path.join(_HERE, "data", "world_50m.json")

OCEAN_TOP, OCEAN_BOT = (12, 34, 64), (8, 18, 36)
GRID = (22, 50, 84)
LAND, COAST = (43, 68, 104), (70, 100, 142)
HOME = (229, 72, 77)
YELLOW = (255, 228, 92)
WHITE = (255, 255, 255)
CMP_COLORS = [(255, 178, 36), (61, 214, 140), (82, 169, 255), (192, 132, 252)]
SS = 2   # map supersampling


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def back_out(t):
    t = max(0.0, min(1.0, t))
    c = 1.9
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def fmt_num(v, decimals=0):
    """Indonesian number style: 14.000 and 2,5"""
    if decimals > 0:
        s = f"{v:,.{decimals}f}"
    else:
        s = f"{round(v):,}"
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


def fmt_value(val, v=None):
    """val = {num, prefix, suffix, decimals}; v overrides num (for counting up)."""
    if not val:
        return ""
    num = val.get("num", 0) if v is None else v
    return f"{val.get('prefix', '')}{fmt_num(num, int(val.get('decimals', 0) or 0))}{val.get('suffix', '')}"


def merc(lon, lat):
    lat = max(-84.0, min(84.0, lat))
    x = lon / 360.0 + 0.5
    y = 0.5 - math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / (2 * math.pi)
    return x, y


# ----------------------------------------------------------------------------
# World data
# ----------------------------------------------------------------------------
_WORLD = None


def world():
    global _WORLD
    if _WORLD is None:
        with open(WORLD_FILE, encoding="utf-8") as f:
            raw = json.load(f)
        sc = raw["scale"]
        countries = {}
        for code, c in raw["countries"].items():
            rings = []
            for r in c["r"]:
                pts = [merc(r[i] / sc, r[i + 1] / sc) for i in range(0, len(r), 2)]
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                rings.append((pts, (min(xs), min(ys), max(xs), max(ys))))
            countries[code] = {"name": c["n"], "en": c["en"], "a2": c.get("a2"),
                               "label": merc(*c["c"]), "lonlat": tuple(c["c"]), "rings": rings}
        _WORLD = countries
    return _WORLD


def country_code(name_or_code):
    """Accepts 'JPN', 'Jepang', 'Japan' -> 'JPN'."""
    if not name_or_code:
        return None
    w = world()
    key = str(name_or_code).strip()
    if key.upper() in w:
        return key.upper()
    low = key.lower()
    for code, c in w.items():
        if c["name"].lower() == low or c["en"].lower() == low:
            return code
    return None


def country_name(code):
    c = world().get(code)
    return c["name"] if c else code


def flag_of(code):
    a2 = (world().get(code) or {}).get("a2") or ""
    if len(a2) != 2 or not a2.isalpha():
        return ""
    return "".join(chr(0x1F1E6 + ord(ch) - 65) for ch in a2.upper())


def country_box(code):
    """Bounding box of a country's land (ignores far-flung specks such as overseas territories)."""
    c = world().get(code)
    if not c:
        return None
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    big = max(area(r[1]) for r in c["rings"])
    main = max(c["rings"], key=lambda r: area(r[1]))[1]
    boxes = [r[1] for r in c["rings"] if area(r[1]) >= big * 0.02
             and abs((r[1][0] + r[1][2]) / 2 - (main[0] + main[2]) / 2) < 0.12]
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


# ----------------------------------------------------------------------------
# Emoji
# ----------------------------------------------------------------------------
_EMOJI_FONT = None
_EMOJI_CACHE = {}
EMOJI_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
    "/usr/share/fonts/noto/NotoColorEmoji.ttf",
    "/system/fonts/NotoColorEmoji.ttf",
    os.path.join(_HERE, "assets", "fonts", "NotoColorEmoji.ttf"),
]


def _emoji_font():
    global _EMOJI_FONT
    if _EMOJI_FONT is None:
        _EMOJI_FONT = False
        for p in EMOJI_PATHS:
            if os.path.exists(p):
                try:
                    _EMOJI_FONT = ImageFont.truetype(p, 109)
                    break
                except OSError:
                    continue
    return _EMOJI_FONT or None


def emoji_img(ch, size):
    """RGBA image of an emoji at `size` px, or a plain badge if the colour font is missing."""
    key = (ch, size)
    if key in _EMOJI_CACHE:
        return _EMOJI_CACHE[key]
    font = _emoji_font()
    img = None
    if font and ch:
        try:
            canvas = Image.new("RGBA", (180 * max(1, len(ch)), 180), (0, 0, 0, 0))
            ImageDraw.Draw(canvas).text((10, 20), ch, font=font, embedded_color=True)
            bb = canvas.getbbox()
            if bb:
                g = canvas.crop(bb)
                scale = size / max(g.width, g.height)
                img = g.resize((max(1, int(g.width * scale)), max(1, int(g.height * scale))), Image.LANCZOS)
        except Exception:
            img = None
    if img is None:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.ellipse((2, 2, size - 3, size - 3), fill=YELLOW, outline=INK, width=max(2, size // 20))
        letter = (ch or "?")[:1] if (ch or "?")[:1].isalnum() else "★"
        d.text((size / 2, size / 2), letter, font=get_font(int(size * 0.55), "bold"), fill=INK, anchor="mm")
    _EMOJI_CACHE[key] = img
    return img


def paste_center(base, im, x, y, scale=1.0, rotate=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rotate:
        im = im.rotate(rotate, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    base.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


# ----------------------------------------------------------------------------
# Jagad, the host
# ----------------------------------------------------------------------------
_CONTINENTS = [  # rough blobs on a unit globe (x, y in -1..1)
    [(-0.75, -0.45), (-0.35, -0.7), (0.0, -0.55), (-0.1, -0.2), (-0.45, -0.05), (-0.8, -0.15)],
    [(-0.35, 0.05), (0.0, 0.1), (0.05, 0.5), (-0.2, 0.85), (-0.4, 0.45)],
    [(0.3, -0.55), (0.75, -0.6), (0.9, -0.2), (0.55, 0.0), (0.35, -0.2)],
    [(0.45, 0.25), (0.62, 0.22), (0.8, 0.32), (0.72, 0.4), (0.5, 0.38)],
    [(0.55, 0.55), (0.85, 0.52), (0.8, 0.75), (0.58, 0.72)],
]


def draw_jagad(size, t, mouth=0.0, mood="happy", point=None):
    """Returns an RGBA image of Jagad, `size` px square. point: None | 'up' | 'down' | 'right'."""
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bounce = math.sin(t * 2 * math.pi * 1.4) * S * 0.012 + mouth * S * 0.01
    cx, cy, r = S * 0.5, S * 0.47 + bounce, S * 0.33
    lw = max(3, int(S * 0.018))
    # shadow
    d.ellipse((cx - r * 0.8, S * 0.93, cx + r * 0.8, S * 0.98), fill=(0, 0, 0, 70))
    # globe with continents (clipped by a circle mask)
    globe = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    g = ImageDraw.Draw(globe)
    g.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(59, 130, 246))
    g.ellipse((cx - r * 0.9, cy - r * 0.95, cx + r * 0.6, cy + r * 0.2), fill=(96, 165, 250))
    spin = (t * 0.08) % 2.0
    for blob in _CONTINENTS:
        for shift in (0.0, -2.0):
            pts = [(cx + (x + spin + shift) * r * 0.95, cy + y * r * 0.95) for x, y in blob]
            g.polygon(pts, fill=(52, 199, 89))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    img.paste(globe, (0, 0), mask)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=lw)
    # scarf: red over white, like the flag, with a tail flapping
    sy = cy + r * 0.74
    flap = math.sin(t * 6.0) * S * 0.015
    tail = [(cx + r * 0.3, sy + r * 0.05), (cx + r * 0.66 + flap, sy + r * 0.62), (cx + r * 0.4 + flap, sy + r * 0.7),
            (cx + r * 0.12, sy + r * 0.15)]
    d.polygon(tail, fill=HOME)
    d.line(tail + [tail[0]], fill=INK, width=lw, joint="curve")
    d.rounded_rectangle((cx - r * 0.86, sy - r * 0.2, cx + r * 0.86, sy + r * 0.05), radius=int(r * 0.12),
                        fill=HOME, outline=INK, width=lw)
    d.rounded_rectangle((cx - r * 0.8, sy + r * 0.05, cx + r * 0.8, sy + r * 0.27), radius=int(r * 0.12),
                        fill=WHITE, outline=INK, width=lw)
    # eyes
    blink = (t % 3.3) < 0.12
    ex, ey, er = r * 0.34, cy - r * 0.18, r * 0.19
    if mood == "kaget":
        er *= 1.25
    look = {"mikir": (-0.35, -0.45), "sombong": (0.3, 0.1), "kaget": (0, 0)}.get(mood, (0.1, 0.15))
    for side in (-1, 1):
        x = cx + side * ex
        if blink:
            d.line((x - er, ey, x + er, ey), fill=INK, width=lw + 2)
        else:
            d.ellipse((x - er, ey - er * 1.15, x + er, ey + er * 1.15), fill=WHITE, outline=INK, width=lw)
            pr = er * (0.38 if mood == "kaget" else 0.52)
            px, py = x + look[0] * er * 0.45, ey + look[1] * er * 0.5
            d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=INK)
            d.ellipse((px - pr * 0.35 + pr * 0.3, py - pr * 0.55, px + pr * 0.15 + pr * 0.3, py - pr * 0.05), fill=WHITE)
            if mood == "sombong":   # half-lidded
                d.chord((x - er - 2, ey - er * 1.2, x + er + 2, ey + er * 1.1), 180, 360, fill=(59, 130, 246), outline=INK,
                        width=lw)
        # brows
        by = ey - er * (1.75 if mood == "kaget" else 1.45)
        tilt = {"mikir": 0.25 * side, "sombong": -0.3 if side > 0 else 0.1, "kaget": 0.0}.get(mood, -0.1 * side)
        d.line((x - er * 0.8, by + tilt * er, x + er * 0.8, by - tilt * er), fill=INK, width=lw + 3)
    # mouth
    my = cy + r * 0.3
    mw = r * (0.26 if mood != "kaget" else 0.2)
    mh = r * (0.04 + 0.22 * max(0.0, min(1.0, mouth)))
    if mood == "kaget":
        mh = max(mh, r * 0.14)
    if mh < r * 0.06:
        if mood == "sombong":
            d.arc((cx - mw, my - mw * 0.6, cx + mw * 1.2, my + mw * 0.5), 10, 150, fill=INK, width=lw + 2)
        else:
            d.arc((cx - mw, my - mw * 0.7, cx + mw, my + mw * 0.5), 15, 165, fill=INK, width=lw + 2)
    else:
        d.ellipse((cx - mw, my - mh * 0.5, cx + mw, my + mh), fill=(120, 20, 30), outline=INK, width=lw)
        d.chord((cx - mw * 0.6, my + mh * 0.2, cx + mw * 0.6, my + mh * 0.95), 0, 180, fill=(240, 110, 120))
    # pointing arm
    if point:
        sx, sy2 = cx + r * 0.92, cy + r * 0.15
        tx, ty = {"up": (cx + r * 1.25, cy - r * 0.75), "down": (cx + r * 1.25, cy + r * 0.95),
                  "right": (cx + r * 1.42, cy - r * 0.05)}.get(point, (cx + r * 1.25, cy - r * 0.75))
        wob = math.sin(t * 8) * S * 0.01
        d.line((sx, sy2, tx + wob, ty), fill=INK, width=lw * 3)
        d.line((sx, sy2, tx + wob, ty), fill=(59, 130, 246), width=lw)
        d.ellipse((tx + wob - r * 0.12, ty - r * 0.12, tx + wob + r * 0.12, ty + r * 0.12), fill=WHITE, outline=INK,
                  width=lw)
    return img.resize((size, size), Image.LANCZOS)


# ----------------------------------------------------------------------------
# Layouts
# ----------------------------------------------------------------------------
def layout(W, H):
    if H > W:   # Shorts 1080x1920. YouTube's UI covers the top ~150px, the bottom ~420px and the right buttons.
        return dict(vertical=True, header=(W // 2, 215), card=(60, 300, 1020, 545), map_focus=(W // 2, 880),
                    map_box=(0, 280, W, 1500), caption=(W // 2 + 60, 1395), caption_w=700, host=(185, 1335, 300),
                    panel=(60, 790, 900, 1120), big=(W // 2, 860), safe_right=930, title_size=64)
    return dict(vertical=False, header=(60, 70), card=(60, 140, 760, 360), map_focus=(int(W * 0.62), H // 2 + 20),
                map_box=(0, 0, W, H), caption=(W // 2 + 120, H - 120), caption_w=1250, host=(150, H - 170, 260),
                panel=(60, 420, 820, 820), big=(W // 2, H // 2 - 20), safe_right=W - 40, title_size=52)


# ----------------------------------------------------------------------------
# Map drawing
# ----------------------------------------------------------------------------
_BG_CACHE = {}


def _ocean(W, H):
    key = (W, H)
    if key not in _BG_CACHE:
        g = Image.new("RGB", (1, 256))
        for y in range(256):
            g.putpixel((0, y), tuple(int(lerp(a, b, y / 255)) for a, b in zip(OCEAN_TOP, OCEAN_BOT)))
        _BG_CACHE[key] = g.resize((W * SS, H * SS), Image.BILINEAR)
    return _BG_CACHE[key]


def draw_map(W, H, cam, highlights=None, glow=0.0):
    """cam = (cx, cy, s, fx, fy): mercator centre, px per mercator unit, screen focus point."""
    cx, cy, s, fx, fy = cam
    img = _ocean(W, H).copy()
    d = ImageDraw.Draw(img)
    k = SS
    sx = lambda x: ((x - cx) * s + fx) * k
    sy = lambda y: ((y - cy) * s + fy) * k
    # graticule every 15 degrees
    for lon in range(-180, 181, 15):
        x = sx(lon / 360 + 0.5)
        if -10 < x < W * k + 10:
            d.line((x, 0, x, H * k), fill=GRID, width=k)
    for lat in range(-75, 76, 15):
        y = sy(merc(0, lat)[1])
        if -10 < y < H * k + 10:
            d.line((0, y, W * k, y), fill=GRID, width=k)
    highlights = highlights or {}
    x0w, x1w = cx - fx / s, cx + (W - fx) / s
    y0w, y1w = cy - fy / s, cy + (H - fy) / s
    later = []
    for code, c in world().items():
        col = highlights.get(code)
        for pts, (bx0, by0, bx1, by1) in c["rings"]:
            if bx1 < x0w or bx0 > x1w or by1 < y0w or by0 > y1w:
                continue
            if (bx1 - bx0) * s < 1.2 and (by1 - by0) * s < 1.2:
                continue
            poly = [(sx(x), sy(y)) for x, y in pts]
            if col:
                later.append((poly, col))
            else:
                d.polygon(poly, fill=LAND, outline=COAST)
    for poly, col in later:
        if glow > 0:
            d.line(poly + [poly[0]], fill=tuple(int(lerp(v, 255, 0.5)) for v in col), width=int(k * (3 + 6 * glow)),
                   joint="curve")
        d.polygon(poly, fill=col)
        d.line(poly + [poly[0]], fill=WHITE, width=k * 2, joint="curve")
    return img.reduce(SS).convert("RGBA")


def to_screen(cam, mx, my):
    cx, cy, s, fx, fy = cam
    return (mx - cx) * s + fx, (my - cy) * s + fy


def fit_cam(points, L, W, H, pad=0.3, min_span=0.012, focus=None, box=None):
    """Camera that fits mercator points inside the map box."""
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
    span_x, span_y = max(bx1 - bx0, min_span), max(by1 - by0, min_span)
    mb = box or L["map_box"]
    avail_w, avail_h = (mb[2] - mb[0]) * (1 - pad), (mb[3] - mb[1]) * (1 - pad)
    s = min(avail_w / span_x, avail_h / span_y)
    fx, fy = focus or L["map_focus"]
    return ((bx0 + bx1) / 2, (by0 + by1) / 2, s, fx, fy)


def mix_cam(a, b, t):
    """Zoom-aware camera blend (log-scale interpolation of the zoom)."""
    t = ease(t)
    s = math.exp(lerp(math.log(a[2]), math.log(b[2]), t))
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), s, lerp(a[3], b[3], t), lerp(a[4], b[4], t))


def dashed(d, p0, p1, progress, width, color, dash=26, gap=18):
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1:
        return
    end = L * max(0.0, min(1.0, progress))
    pos = 0.0
    while pos < end:
        a, b = pos, min(pos + dash, end)
        d.line((x0 + (x1 - x0) * a / L, y0 + (y1 - y0) * a / L, x0 + (x1 - x0) * b / L, y0 + (y1 - y0) * b / L),
               fill=color, width=width)
        pos += dash + gap


# ----------------------------------------------------------------------------
# Text pieces
# ----------------------------------------------------------------------------
def outlined(d, xy, text, size, fill=WHITE, kind="display", stroke=None, anchor="mm"):
    f = get_font(size, kind)
    sw = stroke if stroke is not None else max(3, size // 11)
    d.text((xy[0] + 3, xy[1] + 5), text, font=f, fill=(0, 0, 0, 120), anchor=anchor, stroke_width=sw,
           stroke_fill=(0, 0, 0, 120))
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=INK)


def fit_size(d, text, max_w, start, minimum=28, kind="display"):
    size = start
    while size > minimum and d.textlength(text, font=get_font(size, kind)) > max_w:
        size -= 2
    return size


def wrap(d, text, size, max_w, kind="display"):
    f = get_font(size, kind)
    lines, cur = [], []
    for w in text.split():
        if not cur or d.textlength(" ".join(cur + [w]), font=f) <= max_w:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def draw_header(img, L, script, scene_type, u):
    d = ImageDraw.Draw(img)
    hx, hy = L["header"]
    badge = "KOK BEDA SIH?"
    f = get_font(40, "display")
    tw = d.textlength(badge, font=f)
    title = script.get("header") or f"Perjalanan {script.get('object', '')}".strip()
    if L["vertical"]:
        bx0 = hx - tw / 2 - 26
        d.rounded_rectangle((bx0, hy - 64, bx0 + tw + 52, hy - 8), radius=28, fill=YELLOW, outline=INK, width=4)
        d.text((hx, hy - 36), badge, font=f, fill=INK, anchor="mm")
        size = fit_size(d, title, 900, 50)
        outlined(d, (hx, hy + 34), title, size)
    else:
        d.rounded_rectangle((hx, hy - 30, hx + tw + 52, hy + 26), radius=28, fill=YELLOW, outline=INK, width=4)
        d.text((hx + 26 + tw / 2, hy - 2), badge, font=f, fill=INK, anchor="mm")
        outlined(d, (hx + tw + 80, hy - 2), title, fit_size(d, title, 1000, 46), anchor="lm")


def draw_caption(img, L, words, t, max_words=3):
    """Word-by-word captions; the word being spoken is yellow and pops."""
    if not words:
        return
    d = ImageDraw.Draw(img)
    idx = None
    for i, (_, s, e) in enumerate(words):
        if s <= t < e + 0.25:
            idx = i
    if idx is None:
        return
    size = 76 if L["vertical"] else 64
    f = get_font(size, "display")
    # chunk words into groups that fit
    chunks, cur = [], []
    for i, (w, _, _) in enumerate(words):
        test = " ".join(words[j][0] for j in cur + [i])
        if cur and (len(cur) >= max_words or d.textlength(test.upper(), font=f) > L["caption_w"]
                    or words[cur[-1]][0][-1:] in ".?!,"):
            chunks.append(cur)
            cur = []
        cur.append(i)
    if cur:
        chunks.append(cur)
    chunk = next(c for c in chunks if idx in c)
    texts = [words[j][0].upper() for j in chunk]
    space = d.textlength(" ", font=f)
    widths = [d.textlength(w, font=f) for w in texts]
    total = sum(widths) + space * (len(texts) - 1)
    cx, cy = L["caption"]
    x = cx - total / 2
    for j, w, wd in zip(chunk, texts, widths):
        active = j == idx
        pop = 1.0
        if active:
            age = t - words[j][1]
            pop = 1.0 + 0.12 * max(0.0, 1 - age / 0.15)
        sz = int(size * pop)
        outlined(d, (x + wd / 2, cy), w, sz, fill=YELLOW if active else WHITE, stroke=9)
        x += wd + space


def draw_card(img, L, sc, u, dur, counter_t):
    """Top card: emoji, place, label and a number that counts up."""
    x0, y0, x1, y1 = L["card"]
    slide = ease_out(u / 0.35)
    off = (1 - slide) * -(y1 + 20)
    y0o, y1o = y0 + off, y1 + off
    card = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((x0 + 6, y0o + 10, x1 + 6, y1o + 10), radius=34, fill=(0, 0, 0, 110))
    d.rounded_rectangle((x0, y0o, x1, y1o), radius=34, fill=WHITE, outline=INK, width=5)
    h = y1o - y0o
    em = emoji_img(sc.get("emoji", "📍"), int(h * 0.6))
    paste_center(card, em, x0 + h * 0.5, y0o + h / 2, scale=back_out(min(1.0, u / 0.45)))
    tx = x0 + h * 0.98
    place = sc.get("place", "")
    label = sc.get("label", "")
    maxw = x1 - tx - 30
    d.text((tx, y0o + h * 0.12), place.upper(), font=get_font(fit_size(d, place.upper(), maxw, 38, 24, "bold"), "bold"),
           fill=(90, 90, 100), anchor="la")
    lbl = label
    d.text((tx, y0o + h * 0.30), lbl, font=get_font(fit_size(d, lbl, maxw, 52, 30), "display"), fill=INK, anchor="la")
    val = sc.get("value")
    if val and isinstance(val.get("num"), (int, float)):
        v = val["num"] * ease_out(counter_t)
        txt = fmt_value(val, v)
        size = fit_size(d, fmt_value(val), maxw, 84, 40)
        d.text((tx, y0o + h * 0.60), txt, font=get_font(size, "display"), fill=(232, 89, 12), anchor="la",
               stroke_width=2, stroke_fill=(232, 89, 12))
    elif sc.get("note"):
        note = sc["note"]
        size = fit_size(d, note, maxw, 46, 28, "bold")
        d.text((tx, y0o + h * 0.64), note, font=get_font(size, "bold"), fill=(232, 89, 12), anchor="la")
    img.alpha_composite(card)


def draw_stamp(img, x, y, text, u, color=HOME, size=96, angle=-9):
    if u <= 0:
        return
    k = back_out(min(1.0, u / 0.28))
    d0 = ImageDraw.Draw(img)
    f = get_font(size, "display")
    tw = d0.textlength(text, font=f)
    w, h = int(tw + 80), int(size * 1.6)
    st = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    d.rounded_rectangle((6, 6, w - 6, h - 6), radius=24, fill=color, outline=WHITE, width=8)
    d.text((w / 2, h / 2), text, font=f, fill=WHITE, anchor="mm", stroke_width=5, stroke_fill=INK)
    paste_center(img, st, x, y, scale=k * (1.6 - 0.6 * min(1.0, u / 0.28)), rotate=angle)


# ----------------------------------------------------------------------------
# Timeline
# ----------------------------------------------------------------------------
def plan(script, L, W, H):
    """Adds _cam (target camera) and _pt (station point) to every scene."""
    scenes = script["scenes"]
    home = country_box("IDN") or (0.75, 0.48, 0.9, 0.53)
    home_pts = [(home[0], home[1]), (home[2], home[3])]
    prev_pt = None
    stations = []
    for sc in scenes:
        typ = sc.get("type")
        if typ == "hook":
            focus = country_code(sc.get("focus")) or "IDN"
            bx = country_box(focus) or home
            focus = (L["map_focus"][0], L["map_focus"][1] + (220 if L["vertical"] else 60))
            sc["_cam"] = fit_cam([(bx[0], bx[1]), (bx[2], bx[3])], L, W, H, pad=0.1, focus=focus)
        elif typ == "station":
            pt = merc(float(sc.get("lon", 106.8)), float(sc.get("lat", -6.2)))
            sc["_pt"] = pt
            sc["_from"] = prev_pt
            pts = [pt] + ([prev_pt] if prev_pt else [])
            focus = (L["map_focus"][0], L["map_focus"][1] + (60 if L["vertical"] else 0))
            sc["_cam"] = fit_cam(pts, L, W, H, pad=0.5, min_span=0.05, focus=focus)
            prev_pt = pt
            stations.append(sc)
        elif typ == "compare":
            codes = [country_code(it.get("country")) for it in sc.get("items", [])]
            codes = [c for c in codes if c]
            sc["_codes"] = codes
            pts = [world()[c]["label"] for c in codes] or home_pts
            if L["vertical"]:
                box, focus = (0, 330, W, 760), (W // 2, 545)
            else:
                box, focus = (840, 100, W, H - 180), (int(W * 0.68), H // 2 - 20)
            sc["_cam"] = fit_cam(pts, L, W, H, pad=0.35, min_span=0.06, focus=focus, box=box)
        elif typ in ("reveal",):
            sc["_cam"] = None   # keep the previous camera, slightly zoomed out
        else:   # outro
            sc["_cam"] = fit_cam(home_pts, L, W, H, pad=0.1,
                                 focus=(L["map_focus"][0], L["map_focus"][1] + (200 if L["vertical"] else 0)))
    last = None
    for sc in scenes:
        if sc["_cam"] is None:
            base = last or fit_cam(home_pts, L, W, H)
            sc["_cam"] = (base[0], base[1], base[2] * 0.7, base[3], base[4])
        last = sc["_cam"]
    script["_stations"] = stations
    return script


def camera_at(scenes, i, u, dur):
    cur = scenes[i]["_cam"]
    prev = scenes[i - 1]["_cam"] if i > 0 else (cur[0], cur[1], cur[2] * 0.35, cur[3], cur[4])
    move = min(0.9, dur * 0.35)
    cam = mix_cam(prev, cur, u / move) if u < move else cur
    drift = 1.0 + 0.04 * ease(u / max(dur, 0.1))
    return (cam[0], cam[1], cam[2] * drift, cam[3], cam[4])


# ----------------------------------------------------------------------------
# Frame
# ----------------------------------------------------------------------------
def render_frame(script, L, W, H, i, u, dur, t, words, mouth):
    scenes = script["scenes"]
    sc = scenes[i]
    typ = sc.get("type")
    cam = camera_at(scenes, i, u, dur)
    highlights = {"IDN": HOME}
    glow = 0.0
    if typ == "hook" or typ == "outro":
        glow = 0.5 + 0.5 * math.sin(t * 5)
    if typ == "compare":
        for k, code in enumerate(sc.get("_codes", [])):
            if code != "IDN":
                appear = (k + 0.5) / (len(sc["_codes"]) + 1) * 0.6 * dur
                if u > appear:
                    highlights[code] = CMP_COLORS[k % len(CMP_COLORS)]
    img = draw_map(W, H, cam, highlights, glow)
    d = ImageDraw.Draw(img)

    # journey path: every station visited so far
    visited = [s for s in script["_stations"] if scenes.index(s) <= i] if typ not in ("hook", "outro") else []
    obj_pos = None
    for s in visited:
        p1 = to_screen(cam, *s["_pt"])
        if s.get("_from"):
            p0 = to_screen(cam, *s["_from"])
            if s is sc:
                prog = ease((u - 0.1 * dur) / (0.5 * dur))
            else:
                prog = 1.0
            dashed(d, p0, p1, prog, 16, (20, 20, 24))
            dashed(d, p0, p1, prog, 9, YELLOW)
            if s is sc:
                obj_pos = (lerp(p0[0], p1[0], prog), lerp(p0[1], p1[1], prog))
        elif s is sc:
            obj_pos = p1
    for s in visited:
        x, y = to_screen(cam, *s["_pt"])
        arrived = s is not sc or not s.get("_from") or u > 0.6 * dur
        if arrived:
            r = 17
            d.ellipse((x - r - 5, y - r - 5, x + r + 5, y + r + 5), fill=INK)
            d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE)
            d.ellipse((x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5), fill=HOME)
            others = [to_screen(cam, *o["_pt"]) for o in visited if o is not s]
            crowded = any(math.hypot(x - ox, y - oy) < 90 for ox, oy in others)
            if s is not sc and not crowded and 0 < x < L["safe_right"] and 0 < y < H:
                nm = (s.get("place") or "").split(",")[0]
                outlined(d, (x, y + 46), nm, 34, stroke=5)
    if typ == "station" and obj_pos:
        bob = math.sin(t * 7) * 8
        em = emoji_img(script.get("emoji", "📦"), 150 if L["vertical"] else 120)
        d.ellipse((obj_pos[0] - 50, obj_pos[1] + 50, obj_pos[0] + 50, obj_pos[1] + 66), fill=(0, 0, 0, 90))
        pop = back_out(min(1.0, u / 0.4)) if not sc.get("_from") else 1.0
        paste_center(img, em, obj_pos[0], obj_pos[1] - 30 + bob, scale=pop, rotate=math.sin(t * 4) * 6)
        draw_card(img, L, sc, u, dur, (u - 0.25 * dur) / (0.45 * dur))

    if typ == "hook":
        bx, by = L["big"]
        lines = wrap(d, sc.get("text", ""), 92 if L["vertical"] else 80, 900 if L["vertical"] else 1300)
        y = by - 470 if L["vertical"] else by - 330
        for ln in lines:
            outlined(d, (bx, y), ln, 92 if L["vertical"] else 80, fill=WHITE, stroke=10)
            y += 104
        em = emoji_img(script.get("emoji", "📦"), 330 if L["vertical"] else 260)
        shake = math.sin(t * 30) * 6 * max(0.0, 1 - u / 0.6)
        paste_center(img, em, bx + shake, by + (150 if L["vertical"] else 110), scale=back_out(min(1.0, u / 0.5)),
                     rotate=math.sin(t * 3) * 8)
        draw_stamp(img, bx + (190 if L["vertical"] else 420), by + (330 if L["vertical"] else 250),
                   "KOK BEDA SIH?", u - 0.6, color=HOME, size=64 if L["vertical"] else 58, angle=-10)

    if typ == "compare":
        draw_compare(img, L, sc, u, dur)

    if typ == "reveal":
        shade = Image.new("RGBA", img.size, (5, 10, 20, int(170 * ease(u / 0.4))))
        img.alpha_composite(shade)
        d = ImageDraw.Draw(img)
        bx, by = L["big"]
        em = emoji_img(sc.get("emoji") or script.get("emoji", "💡"), 230 if L["vertical"] else 190)
        paste_center(img, em, bx, by - (330 if L["vertical"] else 250), scale=back_out(min(1.0, u / 0.45)))
        big = sc.get("big")
        y_text = by
        if big and isinstance(big.get("num"), (int, float)):
            v = big["num"] * ease_out((u - 0.2) / max(0.6, 0.45 * dur))
            size = fit_size(d, fmt_value(big), 960 if L["vertical"] else 1400, 190 if L["vertical"] else 170, 60)
            outlined(d, (bx, by - 60), fmt_value(big, v), size, fill=YELLOW, stroke=12)
            y_text = by + 90
        for ln in wrap(d, sc.get("text", ""), 64, 920 if L["vertical"] else 1400):
            outlined(d, (bx, y_text), ln, 64, stroke=8)
            y_text += 78

    if typ == "outro":
        bx, by = L["big"]
        txt = sc.get("text") or "Mau perjalanan apa besok?"
        y = by - (360 if L["vertical"] else 260)
        for ln in wrap(d, txt, 84, 920 if L["vertical"] else 1300):
            outlined(d, (bx, y), ln, 84, stroke=10)
            y += 96
        sub = sc.get("sub") or "Komentar teratas jadi video berikutnya"
        y += 20
        for ln in wrap(d, sub, 54, 900 if L["vertical"] else 1300, "display"):
            outlined(d, (bx, y), ln, 54, fill=YELLOW, stroke=7)
            y += 64
        em = emoji_img("👇", 150 if L["vertical"] else 120)
        paste_center(img, em, bx, y + 90 + math.sin(t * 6) * 14)

    draw_header(img, L, script, typ, u)
    hx, hy, hs = L["host"]
    mood = sc.get("mood") or {"hook": "kaget", "compare": "kaget", "reveal": "sombong", "outro": "happy"}.get(typ, "happy")
    point = "up" if typ in ("outro",) else ("right" if typ == "compare" else None)
    host = draw_jagad(hs, t, mouth, mood, point)
    img.alpha_composite(host, (int(hx - hs / 2), int(hy - hs / 2)))
    draw_caption(img, L, words, t)
    return img


def draw_compare(img, L, sc, u, dur):
    items = sc.get("items", [])[:4]
    if not items:
        return
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = L["panel"]
    panel = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    show = ease_out(u / 0.4)
    pd.rounded_rectangle((x0, y0 + (1 - show) * 400, x1, y1 + (1 - show) * 400), radius=30, fill=(255, 255, 255, 240),
                         outline=INK, width=5)
    metric = sc.get("metric", "")
    pd.text(((x0 + x1) / 2, y0 + 44 + (1 - show) * 400), metric, fill=INK, anchor="mm",
            font=get_font(fit_size(pd, metric, x1 - x0 - 50, 44, 26), "display"))
    vals = [float(it.get("value", 0) or 0) for it in items]
    vmax = max(vals) if vals and max(vals) > 0 else 1.0
    row_h = (y1 - y0 - 90) / len(items)
    for k, it in enumerate(items):
        code = country_code(it.get("country"))
        appear = (k + 0.5) / (len(items) + 1) * 0.6 * dur
        lt = (u - appear) / 0.6
        if lt <= 0:
            continue
        ry = y0 + 90 + row_h * k + row_h / 2 + (1 - show) * 400
        col = HOME if code == "IDN" else CMP_COLORS[(sc.get("_codes", []).index(code) if code in sc.get("_codes", []) else k)
                                                  % len(CMP_COLORS)]
        fl = emoji_img(flag_of(code) or "🏳", 58)
        paste_center(panel, fl, x0 + 52, ry, scale=back_out(min(1.0, lt / 0.5)))
        name = it.get("name") or country_name(code) if code else (it.get("name") or it.get("country", "?"))
        pd.text((x0 + 96, ry - 16), name, font=get_font(30, "bold"), fill=INK, anchor="lm")
        bar_x0, bar_x1 = x0 + 96, x1 - 30
        frac = vals[k] / vmax * ease_out(lt)
        bar_w = max(8, (bar_x1 - bar_x0) * frac * 0.62)
        pd.rounded_rectangle((bar_x0, ry + 6, bar_x0 + bar_w, ry + 38), radius=14, fill=col, outline=INK, width=3)
        label = it.get("display") or fmt_num(vals[k] * ease_out(lt), int(it.get("decimals", 0) or 0))
        pd.text((bar_x0 + bar_w + 14, ry + 22), label, font=get_font(fit_size(pd, label, 300, 34, 22), "display"),
                fill=INK, anchor="lm")
    img.alpha_composite(panel)
    # country flags on the map
    if sc.get("stamp", True):
        x = (x0 + x1) / 2 if L["vertical"] else x1 + 260
        y = y0 - 70 if L["vertical"] else y0 - 60
        draw_stamp(img, x, y, sc.get("stamp_text") or "KOK BEDA?!", u - 0.68 * dur, size=60, angle=-7)


# ----------------------------------------------------------------------------
# Video
# ----------------------------------------------------------------------------
def render_video(script, timeline, out_path, W=1080, H=1920, fps=30, audio=None, envelope=None, log=print,
                 preset="veryfast"):
    """timeline: [{"start": s, "dur": d, "words": [(w, s_abs, e_abs), ...]}] one per scene.
    envelope: per-frame mouth openness 0..1 (from audio_fx)."""
    L = layout(W, H)
    plan(script, L, W, H)
    total = timeline[-1]["start"] + timeline[-1]["dur"]
    n = int(math.ceil(total * fps))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-"]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", preset, "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(fps),
            "-movflags", "+faststart", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    all_words = [w for tl in timeline for w in tl["words"]]
    try:
        si = 0
        for f in range(n):
            t = f / fps
            while si + 1 < len(timeline) and t >= timeline[si + 1]["start"]:
                si += 1
            tl = timeline[si]
            u = t - tl["start"]
            mouth = envelope[f] if envelope and f < len(envelope) else 0.0
            frame = render_frame(script, L, W, H, si, u, tl["dur"], t, all_words, mouth)
            proc.stdin.write(frame.convert("RGB").tobytes())
            if f % (fps * 5) == 0:
                log(f"  frame {f}/{n}")
    finally:
        proc.stdin.close()
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg gagal saat menyusun video")
    return out_path


def render_still(script, scene_index, u, W=1080, H=1920, t=None, mouth=0.3, words=None):
    L = layout(W, H)
    plan(script, L, W, H)
    dur = script["scenes"][scene_index].get("_dur", 4.0)
    return render_frame(script, L, W, H, scene_index, u, dur, t if t is not None else u, words or [], mouth)
