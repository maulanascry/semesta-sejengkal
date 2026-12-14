"""Shared constants, fonts and text helpers for the Shellora Labs renderer."""
import os
from PIL import ImageFont

# Output frame (YouTube Shorts 9:16)
CAM_W, CAM_H = 1080, 1920
# Wide 2D world. Every theme puts its ground line at GROUND_Y.
WORLD_W, WORLD_H = 2600, 2400
GROUND_Y = 1700

# Screen-space safe zones (YouTube Shorts UI covers top ~150px, bottom ~420px,
# and the right-hand action buttons from y~800 to ~1650).
SAFE_TOP = 165
SAFE_BOTTOM = 1490
SAFE_RIGHT = 930
SCREEN_GROUND = 1265      # where the world ground line lands on screen
SUB_Y = 1385              # subtitle baseline (centre) for in-scene shots

INK = "#18181B"
ACCENT = "#E9ED76"

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONT_DIR = os.path.join(_HERE, "assets", "fonts")
_FONT_CACHE = {}


def ensure_cairo_fonts():
    """Copy bundled fonts where fontconfig looks, so SVG text (signs, labels) uses Fredoka One."""
    import shutil
    for d in (os.path.expanduser("~/.fonts"), os.path.expanduser("~/.local/share/fonts")):
        try:
            os.makedirs(d, exist_ok=True)
            for f in ("FredokaOne-Regular.ttf", "DejaVuSans-Bold.ttf"):
                src, dst = os.path.join(_FONT_DIR, f), os.path.join(d, f)
                if os.path.exists(src) and not os.path.exists(dst):
                    shutil.copy(src, dst)
        except OSError:
            pass


ensure_cairo_fonts()


def _font_candidates(kind):
    display = [os.path.join(_FONT_DIR, "FredokaOne-Regular.ttf")]
    bold = [
        os.path.join(_FONT_DIR, "DejaVuSans-Bold.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/system/fonts/Roboto-Bold.ttf",
        "/system/fonts/Roboto-Regular.ttf",
    ]
    return display + bold if kind == "display" else bold + display


def get_font(size, kind="display"):
    key = (size, kind)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    font = None
    for p in _font_candidates(kind):
        if os.path.exists(p):
            try:
                font = ImageFont.truetype(p, size)
                break
            except OSError:
                continue
    if font is None:
        font = ImageFont.load_default()
    _FONT_CACHE[key] = font
    return font


def draw_outlined_text(draw, pos, text, font, fill="#FFFFFF", outline=INK, stroke_w=6, anchor="mm"):
    x, y = pos
    draw.text((x + 4, y + 6), text, font=font, fill=(24, 24, 27, 140), anchor=anchor,
              stroke_width=stroke_w, stroke_fill=(24, 24, 27, 140))
    draw.text((x, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=outline, anchor=anchor)


def text_width(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0]


def wrap_text_lines(draw, text, font, max_width):
    lines, cur = [], []
    for w in text.split():
        if text_width(draw, " ".join(cur + [w]), font) <= max_width or not cur:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def fit_font(draw, text, max_width, start=56, minimum=34, kind="display"):
    size = start
    while size > minimum and text_width(draw, text, get_font(size, kind)) > max_width:
        size -= 2
    return get_font(size, kind)
