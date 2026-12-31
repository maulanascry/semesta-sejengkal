"""Front pictures (thumbnails) for Kok Gitu: a cut-out from kokgitu3d.depan() on a loud ground, two short lines of text.

    python tigad/gambar_depan.py RESEP.json CUTOUTS_DIR OUT_DIR

YouTube shows a Short's picture cropped: about 8% off the top and bottom on the channel page, up to 15% on the home page.
Words and faces therefore stay between 16% and 86% of the height, and have to read at 110 pixels wide.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HURUF = os.path.join(AKAR, "assets", "fonts", "FredokaOne-Regular.ttf")
W, H = 1080, 1920
GELAP = (26, 16, 44)


def latar(a, b, pusat, n=22, putar=6):
    """Sunburst: rays of b over a, brighter in the middle, darker at the rim."""
    s = 2
    im = Image.new("RGB", (W * s, H * s), a)
    d = ImageDraw.Draw(im)
    cx, cy = pusat[0] * s, pusat[1] * s
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n + math.radians(putar), 2 * math.pi * (i + 0.5) / n + math.radians(putar)
        d.polygon([(cx, cy), (cx + 9000 * math.cos(t0), cy + 9000 * math.sin(t0)), (cx + 9000 * math.cos(t1), cy + 9000 * math.sin(t1))], fill=b)
    im = im.resize((W, H), Image.LANCZOS)
    m = Image.new("L", (W // 4, H // 4), 0)
    px = m.load()
    for y in range(H // 4):
        for x in range(W // 4):
            r = math.hypot(x * 4 - pusat[0], (y * 4 - pusat[1]) * 0.8) / 1100
            px[x, y] = int(255 * min(1, max(0, r)) ** 2.2 * 0.34)
    im = Image.composite(Image.new("RGB", (W, H), tuple(int(c * 0.35) for c in a)), im, m.resize((W, H), Image.BICUBIC))
    m2 = m.point(lambda v: max(0, 120 - v)).resize((W, H), Image.BICUBIC)
    return Image.composite(Image.new("RGB", (W, H), (255, 255, 240)), im, m2)


def cerah(im, gamma=1.14, jenuh=1.4, kontras=1.1):
    a = im.getchannel("A")
    rgb = im.convert("RGB").point([int(255 * (i / 255) ** (1 / gamma)) for i in range(256)] * 3)
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(rgb).enhance(jenuh)).enhance(kontras)
    rgb.putalpha(a)
    return rgb


def stiker(kanvas, im, xy, garis=12):
    """Paste a cut-out with a white sticker edge and a soft shadow."""
    lapis = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lapis.paste(im, xy)
    a = lapis.getchannel("A").point(lambda v: 255 if v > 90 else 0)
    k = a.resize((W // 2, H // 2)).filter(ImageFilter.MaxFilter(garis // 2 * 2 + 1)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.4))
    k = k.point(lambda v: min(255, max(0, (v - 90) * 3)))
    bay = Image.new("L", (W, H), 0)
    bay.paste(k.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.6)), (0, 20))
    kanvas.paste((14, 8, 30), (0, 0), bay)
    kanvas.paste((255, 255, 255), (0, 0), k)
    kanvas.paste(lapis.convert("RGB"), (0, 0), lapis.getchannel("A"))


def tulis(kanvas, baris, y, miring=-4, lebar=0.92, warna=((255, 255, 255), (255, 224, 30)), maks=250, latar_=None):
    """Lines of text, each as big as the width allows; returns the bottom."""
    for i, t in enumerate(baris):
        s = maks
        while True:
            f = ImageFont.truetype(HURUF, s)
            tw = f.getlength(t)
            if tw <= W * lebar - 40 or s < 60:
                break
            s -= 4
        tepi = max(12, s // 9)
        kot = Image.new("RGBA", (int(tw + 6 * tepi), int(s * 1.5 + 4 * tepi)), (0, 0, 0, 0))
        d = ImageDraw.Draw(kot)
        p = (3 * tepi, 2 * tepi)
        d.text((p[0], p[1] + tepi * 0.7), t, font=f, fill=GELAP, stroke_width=tepi, stroke_fill=GELAP)
        d.text(p, t, font=f, fill=warna[min(i, len(warna) - 1)], stroke_width=tepi, stroke_fill=GELAP)
        kot = kot.rotate(-miring, Image.BICUBIC, expand=True)
        bb = kot.getbbox()
        kot = kot.crop(bb)
        x = (W - kot.width) // 2
        kanvas.paste(kot, (x, int(y)), kot)
        y += kot.height - tepi * 1.5
    return y


def panah(kanvas, x0, y0, x1, y1, tebal=44, warna=(255, 40, 40)):
    d = ImageDraw.Draw(kanvas)
    a = math.atan2(y1 - y0, x1 - x0)
    kx, ky = math.cos(a), math.sin(a)

    def bentuk(t, kepala, e):
        bx, by = x1 - kx * kepala, y1 - ky * kepala
        nx, ny = -ky, kx
        return [(x0 - kx * e + nx * t, y0 - ky * e + ny * t), (bx + nx * t, by + ny * t), (bx + nx * (t * 2.3 + e * 0.6), by + ny * (t * 2.3 + e * 0.6)),
                (x1 + kx * e * 1.6, y1 + ky * e * 1.6), (bx - nx * (t * 2.3 + e * 0.6), by - ny * (t * 2.3 + e * 0.6)), (bx - nx * t, by - ny * t),
                (x0 - kx * e - nx * t, y0 - ky * e - ny * t)]
    d.polygon(bentuk(tebal / 2 + 14, tebal * 1.9, 14), fill=(255, 255, 255))
    d.polygon(bentuk(tebal / 2, tebal * 1.7, 0), fill=warna)


def pil(kanvas, t, x, y, s=70, bg=(226, 34, 40), fg=(255, 255, 255), miring=0):
    f = ImageFont.truetype(HURUF, s)
    tw = f.getlength(t)
    k = Image.new("RGBA", (int(tw + s * 1.3), int(s * 1.7)), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    d.rounded_rectangle((4, 4, k.width - 5, k.height - 5), s * 0.45, fill=bg, outline=(255, 255, 255), width=max(5, s // 11))
    d.text((k.width / 2, k.height / 2), t, font=f, fill=fg, anchor="mm")
    k = k.rotate(-miring, Image.BICUBIC, expand=True)
    kanvas.paste(k, (int(x - k.width / 2), int(y - k.height / 2)), k)


def buat(r, dari):
    im = latar(tuple(r["warna"][0]), tuple(r["warna"][1]), r.get("pusat", (540, 1080)))
    for p in r["potong"]:
        c = cerah(Image.open(os.path.join(dari, p["file"])).convert("RGBA"), p.get("gamma", 1.14))
        if "kotak" in p:                              # only this part of the cut-out: x0, y0, x1, y1
            c = c.crop(p["kotak"])
        c = c.crop(c.getbbox())
        if p.get("balik"):
            c = c.transpose(Image.FLIP_LEFT_RIGHT)
        k = p["tinggi"] / c.height if "tinggi" in p else p["lebar"] / c.width
        c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
        x, y = p["di"]                                # the middle of its foot
        stiker(im, c, (int(x - c.width / 2), int(y - c.height)), p.get("garis", 12))
    for a in r.get("panah", []):
        panah(im, *a)
    tulis(im, r["teks"], r.get("y", 300), r.get("miring", -4), maks=r.get("maks", 250), lebar=r.get("lebar", 0.94))
    for p in r.get("pil", []):
        pil(im, **p)
    return im


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f_:
        RESEP = json.load(f_)
    os.makedirs(sys.argv[3], exist_ok=True)
    for r_ in RESEP:
        buat(r_, sys.argv[2]).save(os.path.join(sys.argv[3], r_["nama"] + ".jpg"), quality=92)
        print(r_["nama"])
