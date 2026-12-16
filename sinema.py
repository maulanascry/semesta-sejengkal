"""Cinematic camera and lens for the drawn scenes.

The scene engine (adegan) already moves a camera across layered artwork. This module adds what makes a
shot read as filmed instead of drawn:

* a stronger, eased camera move per shot (slow push-in on close-ups, a crane down on the opening shot)
* a hand-held drift: a slow sway of a few pixels and a fraction of a degree, never a jitter
* an out-of-focus foreground (leaves or a fence post) that slides past faster than the scene, for depth
* light: sun rays from a top corner, floating dust in the light, bloom on bright parts
* a film grade: S-curve contrast, cool shadows and warm highlights, vignette, fine grain
* a whip pan between story beats instead of a plain cross-fade

Everything is drawn with Pillow and numpy, so it runs on GitHub's free runners.
"""
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 1080, 1920


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (x - W / 2) / (W * 0.62), (y - H * 0.47) / (H * 0.6)
    d = np.sqrt(dx * dx + dy * dy)
    v = np.clip(1.0 - 0.42 * np.clip(d - 0.45, 0, None) ** 1.6, 0.55, 1.0)
    return Image.fromarray(np.uint8(v * 255), "L").convert("RGB")


def _grain(seed):
    r = np.random.default_rng(seed)
    out = []
    for _ in range(6):
        g = r.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
        im = Image.fromarray(np.uint8(np.clip(128 + g * 40, 0, 255)), "L").resize((W, H), Image.BILINEAR)
        g8 = (np.asarray(im, np.float32) - 128) / 128 * 5.0 + 8
        out.append(Image.fromarray(np.uint8(np.clip(g8, 0, 16)), "L").convert("RGB"))
    return out


# curve tables, applied per channel through Pillow's fast point() lookups
def _curve(lift, gain, contrast):
    lut = []
    for v in range(256):
        u = v / 255
        s = u + contrast * (u - 0.5) * (1 - abs(2 * u - 1))       # gentle S
        s = lift + (gain - lift) * s
        lut.append(int(max(0, min(255, s * 255))))
    return lut


LUT = (_curve(0.015, 1.0, 0.55) +       # red: warm highlights
       _curve(0.02, 0.985, 0.5) +
       _curve(0.06, 0.93, 0.45))        # blue: teal shadows, less blue in highlights


class Lens:
    """Per-video lens. Call frame() on each scene frame before captions are drawn on it."""

    def __init__(self, seed=0):
        self.r = random.Random(seed)
        self.vig = _vignette()
        self.grain = _grain(seed)
        self.rays = self._rays()
        self.fronts = {}
        self.dust = [(self.r.uniform(0, W), self.r.uniform(0, H * 0.75), self.r.uniform(2, 6),
                      self.r.uniform(0.2, 1.0), self.r.uniform(0, 6.3)) for _ in range(46)]

    # --- light ---------------------------------------------------------------
    def _rays(self):
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        ox, oy = -W * 0.15, -H * 0.12
        r = random.Random(5)
        for _ in range(9):
            a = r.uniform(0.55, 1.25)
            w = r.uniform(0.025, 0.07)
            L = H * 1.6
            pts = [(ox, oy), (ox + math.cos(a - w) * L, oy + math.sin(a - w) * L),
                   (ox + math.cos(a + w) * L, oy + math.sin(a + w) * L)]
            d.polygon(pts, fill=int(r.uniform(28, 60)))
        im = im.filter(ImageFilter.GaussianBlur(40))
        fade = Image.linear_gradient("L").resize((W, H)).point(lambda v: 255 - v)   # strong at the top
        return Image.composite(im, Image.new("L", (W, H), 0), fade)

    # --- foreground ----------------------------------------------------------
    def _front(self, key, shot):
        """A soft, dark foreground element on one edge; None for some shots so it does not repeat."""
        if key in self.fronts:
            return self.fronts[key]
        r = random.Random(hash(key) & 0xFFFF)
        if r.random() < 0.35:
            self.fronts[key] = None
            return None
        side = r.choice((-1, 1))
        im = Image.new("RGBA", (int(W * 0.7), H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        kind = r.choice(("daun", "daun", "tiang"))
        col = (24, 46, 30, 235) if kind == "daun" else (48, 34, 24, 240)
        if kind == "daun":
            for _ in range(14):
                cx, cy = r.uniform(0, W * 0.4), r.uniform(H * 0.05, H * 0.95)
                rx, ry = r.uniform(90, 200), r.uniform(40, 80)
                ang = r.uniform(-60, 60)
                leaf = Image.new("RGBA", (int(rx * 2.4), int(rx * 2.4)), (0, 0, 0, 0))
                ImageDraw.Draw(leaf).ellipse((rx * 1.2 - rx, rx * 1.2 - ry, rx * 1.2 + rx, rx * 1.2 + ry), fill=col)
                leaf = leaf.rotate(ang, resample=Image.BICUBIC)
                im.alpha_composite(leaf, (int(cx - rx * 1.2), int(cy - rx * 1.2)))
        else:
            x = r.uniform(W * 0.05, W * 0.22)
            d.rectangle((x, 0, x + r.uniform(110, 170), H), fill=col)
        im = im.filter(ImageFilter.GaussianBlur(26 if shot == "dekat" else 18))
        if side > 0:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        self.fronts[key] = (im, side, r.uniform(70, 140))
        return self.fronts[key]

    # --- the shot ------------------------------------------------------------
    def camera(self, img, t, st, dur, shot, punch=0.0):
        """Hand-held drift plus an eased push. punch adds a quick zoom (0..1) at a key moment."""
        u = ease(st / max(dur, 0.1))
        z = 1.0 + (0.07 if shot == "dekat" else 0.035) * u + 0.12 * punch
        sx = 7 * math.sin(t * 0.7) + 4 * math.sin(t * 1.9 + 1.3)
        sy = 6 * math.sin(t * 0.55 + 2.1) + 3 * math.sin(t * 1.6)
        ang = math.radians(0.35 * math.sin(t * 0.45 + 0.7))
        k = 1 / (z * 1.03)                                # 3% margin hides the rotated corners
        c, s_ = math.cos(ang) * k, math.sin(ang) * k
        cx, cy = W / 2 + sx, H / 2 + sy
        # output (x, y) -> input: centre, rotate and scale, back to the drift point
        a, b, d_, e = c, -s_, s_, c
        return img.transform((W, H), Image.AFFINE,
                             (a, b, cx - a * W / 2 - b * H / 2, d_, e, cy - d_ * W / 2 - e * H / 2),
                             resample=Image.BILINEAR)

    def frame(self, img, t, key, st, dur, shot, punch=0.0, cold=False):
        img = self.camera(img.convert("RGB"), t, st, dur, shot, punch)
        # foreground slides past faster than the scene
        fr = self._front(key, shot) if key is not None else None
        if fr is not None:
            im, side, speed = fr
            x = (-W * 0.18 if side < 0 else W - im.width + W * 0.18) + side * speed * min(st, 3.0)   # drifts out
            img = img.convert("RGBA")
            img.alpha_composite(im, (int(x), 0))
            img = img.convert("RGB")
        # sun rays and dust in the light
        warm = Image.new("RGB", (W, H), (255, 226, 170) if not cold else (200, 230, 255))
        rays = self.rays.point(lambda v: int(v * (0.85 + 0.15 * math.sin(t * 0.8))))
        img = Image.composite(warm, img, rays)
        d = ImageDraw.Draw(img, "RGBA")
        for (x, y, s, sp, ph) in self.dust:
            yy = (y - t * 14 * sp) % (H * 0.75)
            xx = x + 18 * math.sin(t * 0.5 * sp + ph)
            a = int(70 + 60 * math.sin(t * 1.3 + ph))
            d.ellipse((xx - s, yy - s, xx + s, yy + s), fill=(255, 245, 220, max(0, a)))
        # bloom: bright parts glow
        bright = img.reduce(8).point(lambda v: max(0, v - 170) * 3)
        bright = bright.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR).point(lambda v: v * 35 // 100)
        img = ImageChops.screen(img, bright)
        # vignette, grain, grade
        img = ImageChops.multiply(img, self.vig)
        img = ImageChops.add(img, self.grain[int(t * 24) % len(self.grain)], 1.0, -8)
        img = img.point(LUT)
        return img.convert("RGBA")


def whip(prev, cur, u, side=1):
    """Whip pan from prev to cur, u in 0..1: both frames streak sideways with motion blur."""
    u = ease(u)
    off = int(W * u) * side
    blur = 1 + int(10 * math.sin(math.pi * u))
    def streak(im):
        if blur <= 1:
            return im
        return im.resize((max(1, W // blur), H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
    out = Image.new("RGB", (W, H))
    out.paste(streak(prev), (-off, 0))
    out.paste(streak(cur), (W * side - off, 0))
    return out
