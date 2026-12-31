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


# --- three other looks -------------------------------------------------------------------------------
ANTON = os.path.join(AKAR, "assets", "fonts", "Anton-Regular.ttf")


def isi_penuh(p, dari, w=W, h=H):
    """A full picture cut to w x h: zoom, and geser [x, y] in pixels of the result; terang lifts the dark parts."""
    im = Image.open(os.path.join(dari, p["file"])).convert("RGBA")
    im = Image.alpha_composite(Image.new("RGBA", im.size, (10, 12, 40, 255)), im)
    k = max(w / im.width, h / im.height) * p.get("zoom", 1.0)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    dx, dy = p.get("geser", [0, 0])
    x, y = (im.width - w) // 2 - dx, (im.height - h) // 2 - dy
    if y < 0:                                        # pulled down past its edge: the sky goes on, mirrored
        lebih = Image.new("RGBA", (im.width, im.height - y))
        lebih.paste(im.crop((0, 0, im.width, -y)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
        lebih.paste(im, (0, -y))
        im, y = lebih, 0
    im = im.crop((x, y, x + w, y + h))
    return cerah(im, p.get("terang", 1.25), p.get("jenuh", 1.15), p.get("kontras", 1.08)).convert("RGB")


def padat(kanvas, t, x, y, s, isi=(255, 255, 255), tepi=(0, 0, 0), tebal=None, miring=0, jangkar="mm", maks=None, bayang=True):
    """One line in the tall poster letters; shrinks to maks pixels wide."""
    while True:
        f = ImageFont.truetype(ANTON, s)
        if not maks or f.getlength(t) <= maks:
            break
        s -= 4
    tebal = max(8, s // 14) if tebal is None else tebal
    k = Image.new("RGBA", (int(f.getlength(t) + 8 * tebal + 40), int(s * 1.7 + 8 * tebal)), (0, 0, 0, 0))
    m = (k.width / 2, k.height / 2)
    if bayang:
        b = Image.new("RGBA", k.size, (0, 0, 0, 0))
        ImageDraw.Draw(b).text((m[0], m[1] + tebal), t, font=f, fill=(0, 0, 0, 200), anchor=jangkar, stroke_width=tebal, stroke_fill=(0, 0, 0, 200))
        k = Image.alpha_composite(k, b.filter(ImageFilter.GaussianBlur(tebal)))
    ImageDraw.Draw(k).text(m, t, font=f, fill=isi, anchor=jangkar, stroke_width=tebal, stroke_fill=tepi)
    k = k.rotate(-miring, Image.BICUBIC, expand=True)
    kanvas.paste(k, (int(x - k.width / 2), int(y - k.height / 2)), k)
    return s


def gelapkan(im, atas=0.55, bawah=0.45, y0=0.5):
    """Darker towards the top (behind the words) and the bottom."""
    m = Image.new("L", (1, H))
    for y in range(H):
        u = y / H
        m.putpixel((0, y), int(255 * (atas * max(0, 1 - u / y0) ** 0.8 if u < y0 else bawah * max(0, (u - 0.72) / 0.28))))
    return Image.composite(Image.new("RGB", (W, H), (3, 4, 16)), im, m.resize((W, H)))


def tegang(r, dari):
    """Look 1: one tense night scene straight out of the film, poster letters."""
    im = gelapkan(isi_penuh(r["adegan"], dari), *r.get("gelap", [0.35, 0.5, 0.42]))
    padat(im, r["teks"][0], W / 2, r.get("y1", 385), r.get("s1", 130), maks=940)
    padat(im, r["teks"][1], W / 2, r.get("y2", 585), r.get("s2", 250), isi=tuple(r.get("warna", (255, 214, 0))), maks=980)
    return im


def satu(r, dari):
    """Look 2: one odd thing, huge, on a plain ground, and as few words as possible."""
    a, b = r["warna"]
    g = Image.new("RGB", (W // 8, H // 8))
    px, (cx, cy) = g.load(), r.get("pusat", (540, 1200))
    for y in range(H // 8):
        for x in range(W // 8):
            u = min(1, math.hypot(x * 8 - cx, (y * 8 - cy) * 0.75) / 1150) ** 1.3
            px[x, y] = tuple(int(b[i] + (a[i] - b[i]) * u) for i in range(3))
    im = g.resize((W, H), Image.BICUBIC)
    p = r["benda"]
    c = cerah(Image.open(os.path.join(dari, p["file"])).convert("RGBA"), p.get("terang", 1.3), 1.25, 1.08)
    c = c.crop(c.getbbox())
    k = p["lebar"] / c.width
    c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    x, y = p["di"]
    lap = Image.new("L", (W, H), 0)
    lap.paste(c.getchannel("A"), (int(x), int(y)))
    bay = Image.new("L", (W, H), 0)
    bay.paste(lap.filter(ImageFilter.GaussianBlur(46)).point(lambda v: int(v * 0.42)), (34, 44))
    im.paste(tuple(int(v * 0.25) for v in a), (0, 0), bay)
    im.paste(c.convert("RGB"), (int(x), int(y)), c.getchannel("A"))
    padat(im, r["teks"][0], W / 2, r.get("y1", 470), r.get("s1", 360), isi=tuple(r.get("huruf", (255, 255, 255))), tepi=GELAP, maks=960,
          miring=r.get("miring", 0))
    return im


def dua(r, dari):
    """Look 3: two halves that contradict each other, split by a slanted white bar."""
    im = isi_penuh(r["atas"], dari)
    bw = isi_penuh(r["bawah"], dari)
    y0, y1 = r.get("belah", [1010, 890])             # the bar at the left and the right edge
    for sisi, gb in (("rona_atas", im), ("rona_bawah", bw)):
        if sisi in r:
            *w_, q = r[sisi]
            gb.paste(Image.blend(gb, Image.new("RGB", (W, H), tuple(w_)), q))
    m = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(m).polygon([(0, y0 * 2), (W * 2, y1 * 2), (W * 2, H * 2), (0, H * 2)], fill=255)
    im.paste(bw, (0, 0), m.resize((W, H), Image.LANCZOS))
    g = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(g).line([(-20, y0 * 2), (W * 2 + 20, y1 * 2)], fill=255, width=44)
    im.paste((255, 255, 255), (0, 0), g.resize((W, H), Image.LANCZOS))
    a = math.degrees(math.atan2(y1 - y0, W))
    padat(im, r["teks"][0], *r.get("di1", [540, 395]), r.get("s1", 215), isi=(255, 255, 255), tepi=(190, 16, 16), miring=a, maks=900)
    padat(im, r["teks"][1], *r.get("di2", [540, 1540]), r.get("s2", 215), isi=(255, 224, 30), tepi=(10, 60, 30), miring=a, maks=960)
    return im


GAYA = {"tegang": tegang, "satu": satu, "dua": dua}


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f_:
        RESEP = json.load(f_)
    os.makedirs(sys.argv[3], exist_ok=True)
    for r_ in RESEP:
        GAYA.get(r_.get("gaya"), buat)(r_, sys.argv[2]).save(os.path.join(sys.argv[3], r_["nama"] + ".jpg"), quality=92)
        print(r_["nama"])
