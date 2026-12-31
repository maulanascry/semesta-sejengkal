"""Kok Gitu? #3: Nek Ipah puts her cat on a mango seller's scale. Next door it weighs three kilos, here four, and the
bell on its collar finds out why.

Cast: Nek (Nek Ipah), Jual (the seller), Cucu (the granddaughter), W1 caping, W2 kerudung, W3 peci, W4 sanggul, and
Gembul the cat. Sets: the stall at the origin (the scale at SX, SY), the rice shop next door at x = WX, Nek Ipah's
porch at x = HX.
"""
import math
import random
from contextlib import contextmanager

import bpy
from mathutils import Vector

import dunia as d
import gerak as g
import kokgitu3d as kg
import parodi3d as pd
import pustaka as pk

R = math.radians
SX, SY, SZ = 0.06, 0.55, 0.82            # the stall's scale stands on the table here
PAN = SZ + 0.47                          # top of its pan
NEK, JUAL = (-0.68, 0.62), (0.72, 1.32)
WX, HX = 5.6, -7.2
KS = 1.5                                 # the cat's size
AWAL = ((-0.1, -1.9, 1.6), (-0.05, 0.6, 1.5))      # the first and the last picture
KUNING, ORANYE, IJO = (252, 192, 62), (246, 158, 50), (176, 192, 74)

kg.LOOK.update({
    "nenek": {"shirt": (200, 78, 146), "pants": (104, 66, 58), "hat": "sanggul", "woman": True},
    "penjual": {"shirt": (52, 160, 156), "pants": (70, 70, 92), "hat": "polos", "woman": False},
    "cucu": {"shirt": (250, 204, 84), "pants": (238, 104, 128), "hat": "polos", "woman": True},
})


# --- things --------------------------------------------------------------------------------------------
def timbangan(name, x, y, z, col, magnet=False):
    """A dial scale, 0 to 5 kilos: body, dial, needle, post, a loose aluminium pan. Its foot stands at (x, y, z)."""
    T = {"root": d.empty(name, (x, y, z))}
    rt = T["root"]
    d.box(name + ".badan", (0.44, 0.3, 0.36), (x, y, z + 0.19), col, rt, bevel=0.05, line=0.01)
    d.box(name + ".alas", (0.5, 0.36, 0.04), (x, y, z + 0.02), d.lighten(col, -0.2), rt, bevel=0.015)
    d.cyl(name + ".tiang", 0.05, 0.1, (x, y, z + 0.4), (150, 156, 168), rt, verts=20, line=0.006, metal=0.5)
    muka = y - 0.155
    d.cyl(name + ".bingkai", 0.168, 0.02, (x, muka, z + 0.19), (70, 74, 86), rt, rot=(R(90), 0, 0), line=0.006)
    d.cyl(name + ".piringan", 0.152, 0.024, (x, muka - 0.004, z + 0.19), (252, 250, 240), rt, rot=(R(90), 0, 0), line=0)
    for i in range(11):
        a = R(-135 + 27 * i)
        q, pj = 0.136, 0.022 if i % 2 else 0.034
        d.box(f"{name}.garis{i}", (0.008, 0.004, pj), (x + q * math.sin(a), muka - 0.018, z + 0.19 + q * math.cos(a)), (40, 40, 48), rt,
              bevel=0, line=0, rot=(0, a, 0))
        if i % 2 == 0:
            t = pk.text(f"{name}.angka{i}", str(i // 2), (x + 0.1 * math.sin(a), muka - 0.018, z + 0.19 + 0.1 * math.cos(a)), 0.05,
                        (40, 40, 48), emit=0)
            d.keep(t, rt)
    n = T["jarum"] = d.empty(name + ".poros", (x, muka - 0.026, z + 0.19), rt)
    d.box(name + ".jarum", (0.017, 0.006, 0.14), (x, muka - 0.026, z + 0.245), (222, 40, 40), n, bevel=0, line=0)
    d.ball(name + ".paku", 0.02, (x, muka - 0.03, z + 0.19), (222, 40, 40), (1, 0.5, 1), n, line=0, seg=12)
    p = T["pan"] = d.empty(name + ".pangkal_pan", (x, y, z + 0.44), rt)
    _pan(name + ".pan", (x, y, z + 0.455), p)
    if magnet:
        T["magnet"] = m = tapal(name + ".magnet", 0.8)
        m.location, m.rotation_euler = (x + 0.02, y - 0.17, z + 0.415), (R(90), R(180), 0)
        d.keep(m, p)
    return T


def _pan(name, at, parent, rot=(0, 0, 0)):
    d.cyl(name, 0.2, 0.035, at, (206, 212, 222), parent, rot=rot, r2=0.27, verts=48, line=0.009, rough=0.25, metal=0.55)


def jarum(T, keys):
    for f, kilo in keys:
        d.key(T["jarum"], f, rotation_euler=(0, R(-135 + 54 * kilo), 0))


def goyang_jarum(T, f0, kilo, dari=0.0):
    """The needle shoots past the weight, swings back, and settles."""
    jarum(T, [(f0, dari), (f0 + 5, kilo + 0.42 * (1 if kilo > dari else -1)), (f0 + 9, kilo - 0.2), (f0 + 13, kilo + 0.08), (f0 + 16, kilo)])


def tapal(name, s=1.0):
    """A red horseshoe magnet with silver tips, facing -y, its opening up. About 0.2 wide at s=1."""
    rt = d.empty(name)
    merah = (226, 40, 44)
    for i in range(9):
        a = R(180 + 22.5 * i)
        d.box(f"{name}.busur{i}", (0.036, 0.05, 0.05), (0.075 * math.cos(a), 0, 0.075 * math.sin(a)), merah, rt, bevel=0.006,
              line=0.005 if i in (0, 8) else 0, rot=(0, -a, 0))
    for sx in (-1, 1):
        d.box(f"{name}.kaki{sx}", (0.05, 0.05, 0.07), (0.075 * sx, 0, 0.032), merah, rt, bevel=0.006, line=0.005)
        d.box(f"{name}.ujung{sx}", (0.052, 0.052, 0.045), (0.075 * sx, 0, 0.088), (232, 236, 244), rt, bevel=0.006, line=0.005)
    rt.scale = (s, s, s)
    return rt


def mangga(name, loc, col=KUNING, s=1.0, parent=None, rot=(0, 0, 0)):
    ob = d.ball(name, 0.082 * s, loc, col, (0.86, 0.8, 1.15), parent, rough=0.45, line=0.006, seg=20, rot=rot)
    return ob


def tumpukan(name, x0, x1, y0, y1, z, lapis, seed=1):
    """Mangoes piled on the table: one empty per layer, so the pile can shrink."""
    r = random.Random(seed)
    out = []
    for k in range(lapis):
        rt = d.empty(f"{name}{k}")
        q = 0.075 * k
        nx, ny = max(1, round((x1 - x0 - 2 * q) / 0.145)), max(1, round((y1 - y0 - 2 * q) / 0.145))
        for i in range(nx):
            for j in range(ny):
                mangga(f"{name}{k}.{i}.{j}", (x0 + q + (i + 0.5) * 0.145 + r.uniform(-0.012, 0.012), y0 + q + (j + 0.5) * 0.145,
                       z + 0.07 + 0.105 * k), r.choice((KUNING, KUNING, ORANYE, IJO)), parent=rt,
                       rot=(R(r.uniform(50, 110)), 0, r.uniform(0, 3)))
        out.append(rt)
    return out


def di_pan(name, T, n, seed=2):
    """Mangoes lying in a scale's pan."""
    rt = d.empty(name)
    p = g.wpos(T["pan"])
    r = random.Random(seed)
    for i in range(n):
        a = i * 2.4 + 0.5
        q = 0.0 if n == 1 else (0.115 if i < 5 else 0.04)
        mangga(f"{name}.{i}", (p.x + q * math.cos(a), p.y + q * math.sin(a), p.z + 0.1 + (0.1 if i >= 5 else 0)),
               (KUNING, ORANYE, KUNING, IJO)[i % 4], parent=rt, rot=(R(80), 0, r.uniform(0, 3)))
    return rt


def karung(name, x, y, s=1.0, col=(238, 226, 196)):
    rt = d.empty(name)
    d.ball(name + ".isi", 0.32 * s, (x, y, 0.3 * s), col, (0.95, 0.75, 1.05), rt, rough=0.95, line=0.01)
    d.cyl(name + ".leher", 0.1 * s, 0.14 * s, (x, y, 0.66 * s), col, rt, r2=0.17 * s, verts=24, line=0.007)
    d.torus(name + ".tali", 0.105 * s, 0.018 * s, (x, y, 0.61 * s), (190, 60, 50), rt)
    return rt


def meja(name, x0, x1, y, dalam, z, col=(182, 128, 78)):
    d.box(name + ".daun", (x1 - x0, dalam, 0.06), ((x0 + x1) / 2, y, z - 0.03), col, bevel=0.015, line=0.01)
    d.box(name + ".tirai", (x1 - x0 - 0.1, 0.03, z - 0.14), ((x0 + x1) / 2, y - dalam / 2 + 0.05, (z - 0.06) / 2), (60, 110, 180), bevel=0.01,
          line=0.007)
    for i in range(5):
        d.box(f"{name}.lipat{i}", (0.09, 0.012, z - 0.16), (x0 + 0.2 + i * (x1 - x0 - 0.4) / 4, y - dalam / 2 + 0.028, (z - 0.06) / 2),
              (240, 240, 244), bevel=0, line=0)


def lapak(x, y, lebar, dalam, tinggi, c1, c2, name):
    """Four bamboo poles and a striped awning."""
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        d.cyl(f"{name}.tiang{i}", 0.04, tinggi, (x + sx * lebar / 2, y + sy * dalam / 2, tinggi / 2), (206, 178, 104), verts=14, line=0.006)
    m = d.stripe_mat(name + ".terpal", c1, c2, 7.0, along="X", width=0.5)
    a = d.box(name + ".atap", (lebar + 0.4, dalam + 0.5, 0.05), (x, y, tinggi + 0.1), c1, bevel=0.015, line=0.01, rot=(R(9), 0, 0))
    d.restyle(a, m)
    n = max(4, round((lebar + 0.4) / 0.26))
    for i in range(n):                               # the scalloped hem
        w = (lebar + 0.4) / n
        d.cyl(f"{name}.rumbai{i}", w / 2, 0.02, (x - lebar / 2 - 0.2 + (i + 0.5) * w, y - dalam / 2 - 0.24, tinggi - 0.115), c1 if i % 2 else c2,
              rot=(R(90), 0, 0), verts=24, line=0.006)


def uang(name, teks, col, loc, rz):
    rt = d.empty(name, loc)
    d.box(name + ".kertas", (0.3, 0.145, 0.008), loc, col, rt, bevel=0.003, line=0.005)
    d.box(name + ".bidang", (0.25, 0.105, 0.004), (loc[0], loc[1], loc[2] + 0.005), d.lighten(col, 0.3), rt, bevel=0, line=0)
    t = pk.text(name + ".angka", teks, (loc[0], loc[1], loc[2] + 0.009), 0.085, (40, 36, 60), emit=0, rot=(0, 0, 0))
    d.keep(t, rt)
    rt.rotation_euler = (0, 0, R(rz))
    return rt


@contextmanager
def lurus(P):
    """Stand a person straight at the origin while things are attached to them, then put every joint back."""
    sendi = [P[k] for k in ("root", "hips", "chest", "head", "arm_l", "arm_r")]
    simpan = [(e, tuple(e.location), tuple(e.rotation_euler)) for e in sendi]
    P["root"].location = (0, 0, 0)
    for e in sendi:
        e.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    yield
    for e, l, q in simpan:
        e.location, e.rotation_euler = l, q
    bpy.context.view_layer.update()


def _kresek(c, nm, spans, s=1, col=(236, 80, 70)):
    h = kg.tangan(nm, s)
    rt = d.empty(nm + ".kresek", tuple(h), c.orang[nm]["arm_r" if s > 0 else "arm_l"])
    d.ball(nm + ".kresek.isi", 0.16, (h.x, h.y - 0.02, h.z - 0.24), col, (1, 0.8, 1.05), rt, rough=0.3, line=0.007, seg=20)
    d.cyl(nm + ".kresek.leher", 0.075, 0.14, (h.x, h.y - 0.02, h.z - 0.08), col, rt, r2=0.03, verts=16, line=0.005)
    kg.tampil(c, rt, spans)
    return rt


def kresek(c, nm, spans, s=1, col=(236, 80, 70)):
    with lurus(c.orang[nm]):
        return _kresek(c, nm, spans, s, col)


def _pegang(c, nm, spans, s=1, besar=1.6, col=KUNING):
    """A mango in a raised hand."""
    h = kg.tangan(nm, s)
    rt = d.empty(nm + ".pegang" + str(s), tuple(h), c.orang[nm]["arm_r" if s > 0 else "arm_l"])
    mangga(f"{nm}.mangga{s}", (h.x, h.y - 0.03, h.z - 0.14), col, besar, rt)
    kg.tampil(c, rt, spans)
    return rt


def pegang(c, nm, spans, s=1, besar=1.6, col=KUNING):
    with lurus(c.orang[nm]):
        return _pegang(c, nm, spans, s, besar, col)


def dandan(nm, P, anting=True, u=1.0):
    """Lashes, lipstick and earrings."""
    for s, e in zip((-1, 1), P["eyes"]):
        m = g.wpos(e)
        for j in range(3):
            a = 28 + 24 * j
            d.cyl(f"{nm}.bulu{s}{j}", 0.009 * u, 0.055 * u, (m.x + s * u * 0.098 * math.sin(R(a)), m.y - 0.03 * u, m.z + u * 0.108 * math.cos(R(a))),
                  (26, 20, 20), P["head"], rot=(0, R(a * s), 0), verts=8, line=0)
    k = g.wpos(P["skull"])
    if anting:
        for s in (-1, 1):
            d.ball(f"{nm}.anting{s}", 0.03 * u, (k.x + s * 0.375 * u, k.y - 0.02, k.z - 0.12 * u), (250, 206, 80), parent=P["head"], line=0.004,
                   seg=14, rough=0.2)
    mu = g.wpos(P["mouth"])
    bb = d.ball(nm + ".bibir", 0.05 * u, (mu.x, mu.y + 0.004, mu.z), (214, 60, 90), (1.5, 0.35, 0.55), P["head"], line=0, seg=18)
    return bb


MULUT = {}                               # nm -> [("senyum" | "nangis", first, last), ...]


def senyum(c, P, nm, f0, f1):
    kg.senyum(c, P, nm, f0, f1)
    MULUT.setdefault(nm, []).append(("senyum", f0, f1))


def pasang_mulut(c):
    """Swap the round mouth for a grin (flat side up, teeth) or a sob (flat side down) inside the marked spans."""
    for nm, spans in MULUT.items():
        with lurus(c.orang[nm]):
            _mulut(c, nm, sorted(spans, key=lambda x: x[1]))


def _mulut(c, nm, spans):
    if spans:
        P = c.orang[nm]
        u = P["root"].scale[0] / 1.22
        m = g.wpos(P["skull"]) + Vector((0, -0.335, -0.19)) * u
        for jenis, rx in (("senyum", 180), ("nangis", 0)):
            mine = [(a, b) for j, a, b in spans if j == jenis]
            if not mine:
                continue
            rt = d.empty(f"{nm}.{jenis}", tuple(m), P["head"])
            d.dome(f"{nm}.{jenis}.rongga", 0.105 * u, tuple(m), (112, 26, 38), (1.15, 0.5, 0.95 if jenis == "senyum" else 0.8), rt, line=0.007)
            if jenis == "senyum":
                d.box(f"{nm}.{jenis}.gigi", (0.19 * u, 0.05 * u, 0.034 * u), (m.x, m.y - 0.034 * u, m.z + 0.02 * u), (252, 250, 244), rt, bevel=0.01,
                      line=0)
            else:
                d.ball(f"{nm}.{jenis}.lidah", 0.045 * u, (m.x, m.y - 0.03 * u, m.z + 0.022 * u), (226, 96, 110), (1.2, 0.6, 0.6), rt, line=0, seg=14)
            rt.rotation_euler = (0, R(rx), 0)
            kg.tampil(c, rt, mine)
        biasa, a = [], 1
        for _, f0, f1 in spans:
            if f0 > a:
                biasa.append((a, f0 - 1))
            a = max(a, f1 + 1)
        biasa.append((a, c.last + 1))
        for ob in (f"{nm}.mulut", f"{nm}.bibir"):
            if ob in bpy.data.objects:
                kg.tampil(c, bpy.data.objects[ob], biasa)


def _keringat(c, P, nm, f0, f1):
    """Fat drops rolling down both temples."""
    k = g.wpos(P["skull"])
    m = pd._glow_mat("keringat_besar", (130, 205, 255), 0.75)
    m.shadow_method = "NONE"
    for i in range(4):
        s = -1 if i % 2 else 1
        t = d.ball(f"{nm}.peluh{f0}{i}", 0.036, (k.x + s * (0.27 + 0.03 * (i // 2)), k.y - 0.24, k.z + 0.06), (130, 205, 255), (0.8, 0.8, 1.35),
                   P["head"], line=0.005, seg=14)
        t.data.materials[0] = m
        home, full = tuple(t.location), tuple(t.scale)
        d.key(t, 1, scale=(0, 0, 0), location=home)
        f = f0 + 6 * i
        while f + 18 < f1:
            d.key(t, f, scale=(0, 0, 0), location=home)
            d.key(t, f + 3, scale=full, location=home)
            d.key(t, f + 16, scale=full, location=(home[0] + 0.02 * s, home[1], home[2] - 0.26))
            d.key(t, f + 17, scale=(0, 0, 0), location=home)
            f += 24
        d.key(t, f1, scale=(0, 0, 0), location=home)


def keringat(c, P, nm, f0, f1):
    with lurus(P):
        return _keringat(c, P, nm, f0, f1)


def rupa_nek(N):
    """Nek Ipah: white hair in a top bun with a flower, grey brows, round red glasses, a batik skirt."""
    for ob in ("Nek.rambut", "Nek.sanggul"):
        g.recolor(ob, (236, 234, 230), "uban_nek")
    rb, sg = bpy.data.objects["Nek.rambut"], bpy.data.objects["Nek.sanggul"]
    rb.scale = tuple(v * 1.06 for v in rb.scale)
    rb.location.y += 0.055
    rb.location.z += 0.02
    sg.location = (sg.location.x, sg.location.y - 0.2, sg.location.z + 0.2)      # the bun sits on top, where it shows
    bpy.context.view_layer.update()
    b_ = g.wpos(sg)
    for i in range(5):
        a = i * 1.257
        d.ball(f"Nek.bunga{i}", 0.04, (b_.x + 0.16 + 0.04 * math.cos(a), b_.y - 0.12, b_.z - 0.03 + 0.04 * math.sin(a)), (255, 120, 160),
               parent=N["head"], line=0.003, seg=12)
    d.ball("Nek.bunga", 0.03, (b_.x + 0.16, b_.y - 0.15, b_.z - 0.03), (255, 220, 90), parent=N["head"], line=0, seg=12)
    for bw in N["brows"]:
        for ch in bw.children:
            d.restyle(ch, d.mat("alis_nek", (150, 146, 142), 0.9))
    for s, e in zip((-1, 1), N["eyes"]):
        m = g.wpos(e)
        d.torus(f"Nek.kacamata{s}", 0.108, 0.012, (m.x, m.y - 0.085, m.z - 0.005), (180, 60, 60), N["head"], rot=(R(90), 0, 0))
    m = g.wpos(N["skull"])
    d.cyl("Nek.jembatan", 0.009, 0.07, (m.x, g.wpos(N["eyes"][0]).y - 0.09, g.wpos(N["eyes"][0]).z + 0.01), (180, 60, 60), N["head"],
          rot=(0, R(90), 0), verts=8, line=0)
    d.restyle(bpy.data.objects["Nek.rok"], d.stripe_mat("batik_nek", (104, 66, 58), (216, 170, 104), 14.0, along="DIAGONAL", width=0.8))


def nol(P, f):
    for k in ("arm_l", "arm_r"):
        d.key(P[k], f, rotation_euler=(0, 0, 0))


def duduk(c, K, f, loc, rz=-90.0, sampai=None):
    """Put the cat somewhere, sitting, facing the camera (rz -90)."""
    r_ = K["root"]
    if f > 1:
        d.key(r_, f - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
    d.key(r_, f, location=loc, rotation_euler=(0, 0, R(rz)))
    if sampai:
        d.key(r_, sampai, location=loc, rotation_euler=(0, 0, R(rz)))


DI_PAN = (SX, SY + 0.06, PAN + 0.0)


def panggung_awal(c, f0, f1):
    """The opening picture, from f0 on: the cat in the pan, Nek Ipah's hand out to it, the seller aghast."""
    O = c.orang
    kg.taruh(c, O["Nek"], f0, NEK, 46, f1)
    kg.lengan(O["Nek"], "arm_l", [(f0, (0, 0, 0)), (f1, (0, 0, 0))])
    kg.lengan(O["Nek"], "arm_r", [(f0, (-112, 0, 6)), (f1, (-112, 0, 6))])
    senyum(c, O["Nek"], "Nek", f0, f1)
    kg.taruh(c, O["Jual"], f0, JUAL, -26, f1)
    kg.kaget(c, O["Jual"], "Jual", f0, f1)
    for nm in ("W1", "W2", "W3", "W4", "Cucu"):
        kg.pergi(c, O[nm], f0)


def build(c):
    kg.desa(c, seed=8, sawah=False, rumah=(3.3, 8.6))
    K, A, Z = c.kata, c.awal, c.akhir

    # the stall
    d.box("lantai_pasar", (9.0, 7.0, 0.03), (0.8, 2.6, 0.0), (196, 164, 122), bevel=0, line=0, rough=0.95)
    lapak(0.32, 1.15, 3.3, 1.9, 2.62, (236, 92, 60), (250, 236, 206), "lapak")
    meja("meja", -0.36, 1.62, 0.62, 0.66, SZ)
    T = timbangan("timbang", SX, SY, SZ, (70, 150, 90), magnet=True)
    MAG = T["magnet"]
    P1 = tumpukan("mangga_a", 0.48, 1.56, 0.34, 0.92, SZ, 3)
    keranjang = d.box("peti", (0.8, 0.4, 0.34), (1.0, 0.02, 0.18), (190, 142, 84), bevel=0.012)
    del keranjang
    for i in range(3):
        d.box(f"peti.bilah{i}", (0.84, 0.02, 0.07), (1.0, -0.19, 0.08 + 0.1 * i), (214, 168, 108), bevel=0.005, line=0.004)
    P3 = tumpukan("mangga_c", 0.9, 1.56, 0.4, 0.92, SZ, 2, 3)
    P2 = tumpukan("mangga_b", 0.64, 1.36, -0.14, 0.2, 0.34, 1, 4)
    tanda = d.empty("tanda", (1.12, 0.12, 2.42))
    d.box("tanda.karton", (0.86, 0.03, 0.42), (1.12, 0.12, 2.1), (226, 190, 130), tanda, bevel=0.01, line=0.008)
    for i, (t, z, u, col) in enumerate((("MANGGA MANIS", 2.19, 0.1, (150, 50, 30)), ("20.000/KG", 2.05, 0.14, (30, 90, 50)))):
        d.keep(pk.text(f"tanda.teks{i}", t, (1.12, 0.1, z), u, col, emit=0.15), tanda)
    for s in (-1, 1):
        d.cyl(f"tanda.tali{s}", 0.007, 0.22, (1.12 + 0.34 * s, 0.12, 2.4), (120, 90, 56), tanda, verts=8, line=0)
    # the market around it
    for i, (x, y, c1, c2, isi) in enumerate(((-2.3, 3.7, (70, 130, 214), (240, 244, 250), (214, 60, 50)),
                                             (3.2, 3.9, (250, 190, 60), (250, 244, 224), (120, 178, 70)),
                                             (0.6, 5.4, (110, 180, 100), (244, 248, 236), (240, 150, 60)))):
        lapak(x, y, 1.7, 1.2, 2.2, c1, c2, f"tetangga{i}")
        d.box(f"tetangga{i}.meja", (1.6, 0.8, 0.75), (x, y, 0.38), (170, 122, 78), bevel=0.02)
        r = random.Random(i)
        for j in range(14):
            d.ball(f"tetangga{i}.isi{j}", 0.1, (x - 0.65 + 0.1 * j, y - 0.2 + r.uniform(-0.1, 0.3), 0.82), isi if j % 3 else d.lighten(isi, 0.25),
                   line=0.005, seg=14)
    # the rice shop next door
    d.box("warung.lantai", (3.6, 3.0, 0.04), (WX, 0.6, 0.0), (190, 176, 160), bevel=0, line=0)
    d.box("warung.dinding", (3.6, 0.08, 2.9), (WX, 1.75, 1.45), (140, 196, 190), bevel=0, line=0.008)
    for k in range(2):
        d.box(f"warung.rak{k}", (2.6, 0.3, 0.05), (WX, 1.56, 1.55 + 0.5 * k), (170, 120, 74), bevel=0.01)
        for j in range(9):
            d.cyl(f"warung.kaleng{k}{j}", 0.085, 0.24, (WX - 1.05 + 0.26 * j, 1.54, 1.7 + 0.5 * k),
                  ((214, 60, 50), (250, 200, 70), (70, 120, 200))[(j + k) % 3], verts=18, line=0.005)
    meja("warung.meja", WX - 0.8, WX + 0.8, 0.62, 0.66, SZ, (150, 104, 66))
    T2 = timbangan("jujur", WX, SY, SZ, (60, 110, 190))
    for i, (dx, y, s) in enumerate(((-1.0, 1.2, 1.15), (1.02, 1.2, 1.2), (-1.25, 0.35, 0.9))):
        karung(f"karung{i}", WX + dx, y, s)
    # Nek Ipah's porch
    d.box("teras.lantai", (4.2, 3.2, 0.05), (HX, 0.6, 0.0), (206, 120, 92), bevel=0, line=0)
    d.box("teras.dinding", (4.2, 0.08, 3.0), (HX, 1.8, 1.5), (250, 226, 170), bevel=0, line=0.008)
    d.box("teras.pintu", (0.8, 0.06, 1.9), (HX + 1.25, 1.75, 0.97), (120, 76, 50), bevel=0.02)
    d.box("teras.jendela", (0.9, 0.06, 0.8), (HX - 0.15, 1.75, 1.75), (120, 76, 50), bevel=0.02)
    for s in (-1, 1):
        d.box(f"teras.kaca{s}", (0.36, 0.05, 0.66), (HX - 0.15 + 0.2 * s, 1.72, 1.75), (170, 216, 236), bevel=0.01, line=0.004)
    meja("teras.meja", HX - 0.62, HX + 0.62, 0.62, 0.6, 0.72, (176, 122, 74))
    T3 = timbangan("rumahan", HX, SY, 0.72, (240, 150, 70))
    for i in range(3):
        z = 0.28
        px = HX - 1.7 + 0.42 * i
        d.cyl(f"teras.pot{i}", 0.13, 0.26, (px, 1.45, 0.15), (190, 90, 60), r2=0.17, verts=24, line=0.006)
        for j in range(5):
            a = j * 1.257
            d.ball(f"teras.daun{i}{j}", 0.12, (px + 0.1 * math.cos(a), 1.45 + 0.1 * math.sin(a), z + 0.18 + 0.05 * (j % 2)), (76, 150, 70), line=0.005,
                   seg=14)

    # the people
    for i, (nm, rupa) in enumerate((("Nek", "nenek"), ("Jual", "penjual"), ("Cucu", "cucu"), ("W1", "caping"), ("W2", "kerudung"),
                                    ("W3", "peci"), ("W4", "sanggul"))):
        kg.orang(c, nm, rupa, i * 0.9)
    O = c.orang
    N, J, CU = O["Nek"], O["Jual"], O["Cucu"]
    rupa_nek(N)
    for nm in ("Nek", "W2", "W4"):
        dandan(nm, O[nm], anting=nm != "W2", u=1.1)
    dandan("Cucu", CU, anting=False)
    k = g.wpos(CU["skull"])
    for s in (-1, 1):                                # pigtails with red bobbles
        d.ball(f"Cucu.kuncir{s}", 0.13, (k.x + 0.45 * s, k.y + 0.06, k.z + 0.06), (30, 24, 22), (0.8, 0.8, 1.35), CU["head"], line=0.007)
        d.ball(f"Cucu.pita{s}", 0.055, (k.x + 0.37 * s, k.y + 0.04, k.z + 0.15), (240, 60, 80), parent=CU["head"], line=0.005, seg=14)
    CU["root"].scale = (0.86, 0.86, 0.86)
    kj = g.wpos(J["skull"])                          # a towel round his neck, a thin moustache
    d.torus("Jual.handuk", 0.2, 0.05, (kj.x, kj.y + 0.02, kj.z - 0.37), (250, 246, 236), J["chest"], rot=(R(8), 0, 0))
    mu = g.wpos(J["mouth"])
    for s in (-1, 1):
        d.ball(f"Jual.kumis{s}", 0.055, (mu.x + 0.06 * s, mu.y - 0.03, mu.z + 0.06), (34, 26, 24), (1.3, 0.5, 0.28), J["head"], line=0, seg=14,
               rot=(0, R(-12 * s), 0))
    for nm in O:
        kg.taruh(c, O[nm], 1, kg.JAUH)

    # the cat: a collar, a bell, and (later) a pan that will not let go of it
    G = pk.kucing("Gembul", (0, 0, 0), 0.0, KS)
    pk.pose(G, 1, "duduk")
    bpy.context.view_layer.update()
    hd = G["head"]
    lh = g.wpos(hd)
    d.torus("Gembul.kalung", 0.118, 0.022, (lh.x - 0.0, 0, lh.z + 0.0), (220, 50, 60), hd, rot=(0, R(62), 0))
    bel = Vector((lh.x + 0.125, 0, lh.z - 0.075))
    d.ball("Gembul.lonceng", 0.045, tuple(bel), (250, 204, 70), parent=hd, line=0.006, seg=18, rough=0.2)
    d.ball("Gembul.lubang", 0.014, (bel.x + 0.04, 0, bel.z - 0.012), (60, 40, 20), (0.6, 1.6, 0.6), hd, line=0, seg=8)
    GP = d.empty("pan_gantung", (bel.x + 0.05, 0, bel.z), hd)
    _pan("pan_gantung.pan", (bel.x + 0.068, 0, bel.z - 0.15), GP, rot=(0, R(-90), 0))
    MG = tapal("pan_gantung.magnet", 1.25)
    MG.location, MG.rotation_euler = (bel.x + 0.12, 0, bel.z - 0.03), (0, 0, R(90))
    d.keep(MG, GP)
    loop = K(14, "sekarang")

    # who is where, and when
    kg.suasana(c, [("siang", 1)])
    for i, (x, e) in enumerate(((0.2, 170), (WX, 140), (HX, 130))):      # soft daylight from the front, under the awning
        d.area((x + 0.5, -3.4, 2.5), (x, 0.9, 1.25), energy=e, size=3.2, col=(255, 246, 232))
    kg.tampil(c, T["pan"], [(1, A(8) - 1), (K(9, "Pas"), c.last)])
    kg.tampil(c, MAG, [(K(9, "Pas"), Z(9))])
    kg.tampil(c, GP, [(A(8), K(9, "Pas") - 1)])
    kemarin = di_pan("beli_kemarin", T, 7)
    kg.tampil(c, kemarin, [(A(4), K(4, "Ditimbang") - 1)])
    rumah3 = di_pan("beli_rumah", T3, 6, 5)
    kg.tampil(c, rumah3, [(K(4, "Ditimbang"), Z(5))])
    jujur1 = di_pan("beli_jujur", T, 4, 7)
    kg.tampil(c, jujur1, [(A(13), loop - 1)])
    for k_, rt in enumerate(P1):                     # the pile goes down layer by layer
        habis = [K(11, "Buat"), K(11, "Bukan"), K(11, "ludes")][k_]
        kg.tampil(c, rt, [(1, habis - 1), (loop, c.last)])
    for rt in P3:
        kg.tampil(c, rt, [(A(13), loop - 1)])
    kg.tampil(c, P2[0], [(1, K(11, "ludes") - 1), (A(12), c.last)])

    # --- 0. The odd thing, already happening.
    f0, f1, ft = 1, Z(0), K(0, "tukang")
    panggung_awal(c, f0, f1)
    duduk(c, G, 1, DI_PAN, -90, f1)
    jarum(T, [(1, 3.3), (5, 4.4), (9, 3.8), (13, 4.08), (17, 4.0), (Z(3), 4.0)])
    c.lensa("buka", f0, ft - 1, AWAL, ((-0.1, -1.5, 1.58), (-0.07, 0.6, 1.5)), 30, 5.6)
    c.lensa("buka_lebar", ft, f1, ((1.3, -2.5, 1.5), (0.22, 0.9, 1.4)), ((1.05, -2.2, 1.5), (0.24, 0.9, 1.42)), 28, 6)

    # --- 1. The seller protests; the cat could not care less.
    f0, f1, fp = A(1), Z(1), K(1, "bukan")
    kg.taruh(c, N, f0, NEK, 46, f1)
    kg.taruh(c, J, f0, JUAL, -20, f1)
    nol(J, f0)
    kg.marah(c, J, "Jual", f0, f1)
    for k_, f in enumerate(range(f0, f1, 6)):
        kg.lengan(J, "arm_r", [(f, (-84 - 22 * (k_ % 2), 0, 18))])
        kg.lengan(J, "arm_l", [(f, (-60 + 18 * (k_ % 2), 0, -18))])
    nol(J, f1)
    c.lensa("protes", f0, fp - 1, ((0.36, -0.5, 1.62), (0.68, 1.2, 1.5)), ((0.4, -0.25, 1.62), (0.69, 1.2, 1.52)), 28, 5.6)
    for e in G["eyes"]:
        for f, z in ((fp + 5, 1), (fp + 9, 0.1), (fp + 14, 0.1), (fp + 18, 1)):
            d.key(e, f, scale=(1, 1, z))
    c.lensa("cuek", fp, f1, ((SX - 0.02, -0.72, 1.62), (SX, 0.5, 1.6)), ((SX - 0.02, -0.5, 1.63), (SX, 0.5, 1.62)), 32, 5.6)

    # --- 2. Three kilos, next door.
    f0, f1, fb, ft = A(2), Z(2), K(2, "Barusan"), K(2, "tiga")
    kg.taruh(c, N, f0, NEK, 26, fb - 1)
    nol(N, f0)
    kg.lengan(N, "arm_r", [(f0 + 1, (-60, 0, 30)), (fb - 1, (-60, 0, 30))])
    g.proud(N, f0 + 2, fb - 2)
    MULUT.setdefault("Nek", []).append(("senyum", f0, fb - 1))
    c.hold.setdefault("Nek", []).append((f0, fb))
    kg.pergi(c, J, f0)
    kg.taruh(c, N, fb, (WX - 0.66, 0.98), 30, f1)
    nol(N, fb)
    kg.lengan(N, "arm_r", [(fb + 1, (-100, 0, 0)), (f1, (-100, 0, 0))])
    senyum(c, N, "Nek", fb, f1)
    duduk(c, G, fb, (WX, SY + 0.06, PAN), -90, f1)
    goyang_jarum(T2, fb + 1, 3.0)
    c.lensa("santai", f0, fb - 1, ((-0.42, -1.1, 1.62), (-0.66, 0.6, 1.5)), ((-0.46, -0.8, 1.62), (-0.67, 0.6, 1.52)), 30, 5.6)
    c.lensa("sebelah", fb, ft - 1, ((WX + 0.2, -1.9, 1.55), (WX - 0.12, 0.7, 1.38)), ((WX + 0.15, -1.6, 1.55), (WX - 0.12, 0.7, 1.38)), 29, 6)
    c.lensa("tiga", ft, f1, ((WX, -0.68, 1.14), (WX, 0.5, 1.03)), ((WX, -0.5, 1.08), (WX, 0.5, 0.98)), 32, 6)

    # --- 3. Four, here. And a compliment with a blade in it.
    f0, f1, fh, fn = A(3), Z(3), K(3, "Hebat"), K(3, "naik")
    duduk(c, G, f0, DI_PAN, -90, Z(6))
    kg.taruh(c, N, f0, NEK, 40, f1)
    nol(N, f0)
    kg.taruh(c, J, f0, JUAL, -36, f1)
    for k_, f in enumerate(range(fh, fn, 5)):        # slow clapping
        for sx, arm in ((-1, "arm_l"), (1, "arm_r")):
            kg.lengan(N, arm, [(f, (-88, 0, (-20 if k_ % 2 else 2) * sx))])
    nol(N, f1)
    senyum(c, N, "Nek", fh, f1)
    keringat(c, J, "Jual", fh, Z(3))
    keringat(c, J, "Jual", A(6), Z(7))
    d.key(G["body"], fn, scale=(1, 1, 1))            # a kilo heavier, in ten steps
    d.key(G["body"], fn + 6, scale=(1.22, 1.62, 1.12))
    d.key(G["body"], fn + 9, scale=(1.14, 1.46, 1.06))
    d.key(G["body"], fn + 12, scale=(1.18, 1.54, 1.09))
    d.key(G["body"], f1, scale=(1.18, 1.54, 1.09))
    d.key(G["body"], f1 + 1, scale=(1, 1, 1))
    c.lensa("empat", f0, fh - 1, ((SX, -0.75, 1.14), (SX, 0.5, 1.03)), ((SX, -0.5, 1.08), (SX, 0.5, 0.98)), 32, 6)
    c.lensa("hebat", fh, fn - 1, ((0.3, -1.75, 1.62), (0.0, 0.8, 1.48)), ((0.22, -1.45, 1.62), (0.0, 0.8, 1.5)), 29, 6)
    c.lensa("gendut", fn, f1, ((SX - 0.25, -0.98, 1.66), (SX, 0.5, 1.56)), ((SX - 0.2, -0.8, 1.66), (SX, 0.5, 1.56)), 31, 5.6)

    # --- 4. Yesterday: two kilos here, one and a half at home.
    f0, f1, fd, ft = A(4), Z(4), K(4, "Ditimbang"), K(4, "tinggal")
    duduk(c, G, f0, (0, -60, 0), -90, f1)
    goyang_jarum(T, f0, 2.0)
    jarum(T, [(fd, 2.0), (fd + 1, 4.0), (Z(7), 4.0)])
    kg.taruh(c, N, f0, NEK, 40, fd - 1)
    kg.taruh(c, J, f0, JUAL, -30, fd - 1)
    senyum(c, J, "Jual", f0, fd - 3)
    kg.lengan(J, "arm_r", [(f0, (-70, 0, 20)), (f0 + 10, (-118, 0, 20)), (fd - 1, (-118, 0, 20)), (fd, (0, 0, 0))])
    senyum(c, N, "Nek", f0, fd - 3)
    kg.taruh(c, N, fd, (HX - 0.62, 1.12), 26, f1)
    kg.lengan(N, "arm_r", [(fd, (-60, 0, 0)), (ft - 1, (-60, 0, 0))])
    kg.kaget(c, N, "Nek", ft, f1)
    goyang_jarum(T3, fd, 1.5)
    kg.pergi(c, J, fd)
    c.lensa("kemarin", f0, fd - 1, ((-0.1, -1.7, 1.6), (0.1, 0.8, 1.36)), ((0.0, -1.35, 1.55), (0.12, 0.8, 1.34)), 29, 6)
    c.lensa("rumah", fd, ft - 1, ((HX + 0.25, -1.65, 1.5), (HX - 0.18, 0.8, 1.28)), ((HX + 0.18, -1.35, 1.5), (HX - 0.18, 0.8, 1.3)), 29, 6)
    c.lensa("setengah", ft, f1, ((HX - 0.05, -0.85, 1.22), (HX - 0.12, 0.6, 1.05)), ((HX - 0.04, -0.62, 1.16), (HX - 0.1, 0.6, 1.02)), 31, 6)

    # --- 5. The wrong one gets the blame.
    f0, f1, fs, fp = A(5), Z(5), K(5, "sampai"), K(5, "Padahal")
    kg.taruh(c, N, f0, (HX - 1.02, 0.15), 62, f1)
    nol(N, f0)
    kg.marah(c, N, "Nek", f0, fs)
    for k_, f in enumerate(range(f0, fs, 5)):        # a wagging finger
        kg.lengan(N, "arm_r", [(f, (-98, 0, 22 if k_ % 2 else -8))])
    kg.lengan(N, "arm_r", [(fs, (0, 0, 0)), (f1, (0, 0, 0))])
    kg.taruh(c, CU, f0, (HX - 0.12, 0.05), -34, f1)
    for s, bw in zip((-1, 1), CU["brows"]):
        for f in (f0, f1):
            d.key(bw, f, rotation_euler=(0, R(24 * s), 0))
    mf = tuple(CU["mouth"].scale)
    MULUT.setdefault("Cucu", []).append(("nangis", f0, fp - 1))
    d.key(CU["mouth"], fp, scale=mf)
    d.key(CU["mouth"], f1, scale=mf)
    c.hold.setdefault("Cucu", []).append((f0, fp))
    for e in CU["eyes"]:
        d.key(e, fs - 1, scale=(1, 1, 1))
        d.key(e, fs + 2, scale=(1, 1, 0.3))
        d.key(e, fp - 1, scale=(1, 1, 0.3))
        d.key(e, fp + 2, scale=(1.08, 1, 1.12))
        d.key(e, f1, scale=(1.08, 1, 1.12))
    air = pd._glow_mat("air_mata", (120, 200, 255), 1.0)
    air.shadow_method = "NONE"
    with lurus(CU):
        mata = [g.wpos(e) for e in CU["eyes"]]
    simpan = (tuple(CU["root"].location), tuple(CU["root"].rotation_euler))
    CU["root"].location, CU["root"].rotation_euler = (0, 0, 0), (0, 0, 0)
    bpy.context.view_layer.update()
    for i in range(10):                              # tears, in two streams
        p = mata[i % 2]
        t = d.ball(f"tetes{i}", 0.032, (p.x, p.y - 0.05, p.z - 0.06), (120, 190, 255), (0.8, 0.8, 1.25), CU["head"], line=0.004, seg=14)
        t.data.materials[0] = air
        home, full = tuple(t.location), tuple(t.scale)
        d.key(t, 1, scale=(0, 0, 0), location=home)
        f = fs + 2 * i
        while f + 13 < fp + 10:
            d.key(t, f, scale=(0, 0, 0), location=home)
            d.key(t, f + 2, scale=full, location=home)
            d.key(t, f + 11, scale=full, location=(home[0] * 1.35, home[1] - 0.06, home[2] - 0.34))
            d.key(t, f + 12, scale=(0, 0, 0), location=home)
            f += 20
    CU["root"].location, CU["root"].rotation_euler = simpan
    kg.lengan(CU, "arm_l", [(f0, (0, 0, 0)), (fp - 1, (0, 0, 0)), (fp + 5, (-60, 34, 30)), (f1, (-60, 34, 30))])
    kg.lengan(CU, "arm_r", [(f0, (0, 0, 0)), (fp - 1, (0, 0, 0)), (fp + 5, (-60, -34, -30)), (f1, (-60, -34, -30))])
    c.lensa("dituduh", f0, fs - 1, ((HX - 0.2, -2.35, 1.4), (HX - 0.56, 0.1, 1.16)), ((HX - 0.25, -2.05, 1.4), (HX - 0.56, 0.1, 1.18)), 29, 6)
    c.lensa("nangis", fs, fp - 1, ((HX - 0.55, -1.25, 1.12), (HX - 0.14, 0.05, 1.0)), ((HX - 0.5, -1.0, 1.1), (HX - 0.14, 0.05, 1.0)), 31, 5.6)
    c.lensa("polos", fp, f1, ((HX - 0.35, -1.4, 1.1), (HX - 0.12, 0.05, 0.94)), ((HX - 0.3, -1.15, 1.1), (HX - 0.12, 0.05, 0.96)), 31, 5.6)

    # --- 6. The excuse; the cat takes it personally.
    f0, f1, fk = A(6), Z(6), K(6, "Kucingnya")
    kg.pergi(c, CU, f0)
    nol(CU, f0)
    duduk(c, G, f0, DI_PAN, -90, Z(7))
    kg.taruh(c, N, f0, NEK, 40, f1)
    nol(N, f0)
    kg.taruh(c, J, f0, JUAL, -18, f1)
    nol(J, f0)
    g.shrug(J, f0 + 1, f1 - 1)
    d.talk(J, f0 + 3, f1 - 6, c.fps, 1.0)
    fp = K(6, "pup")
    d.key(G["head"], fk + 2, rotation_euler=(0, R(26), 0))
    d.key(G["head"], fp - 2, rotation_euler=(0, R(26), 0))
    d.key(G["head"], fp + 6, rotation_euler=(0, R(22), R(48)))       # a slow look at the man who said that
    d.key(G["head"], f1 - 1, rotation_euler=(0, R(22), R(48)))
    d.key(G["head"], f1 + 1, rotation_euler=(0, R(26), 0))
    for e in G["eyes"]:
        for f, z in ((fp - 3, 1), (fp + 4, 0.42), (f1 - 1, 0.42), (f1 + 1, 1)):
            d.key(e, f, scale=(1, 1, z))
    c.lensa("ngeles", f0, fp - 1, ((0.42, -0.65, 1.62), (0.6, 1.2, 1.5)), ((0.45, -0.35, 1.62), (0.62, 1.2, 1.52)), 28, 5.6)
    c.lensa("tersinggung", fp, f1, ((SX + 0.1, -0.7, 1.64), (SX + 0.03, 0.5, 1.6)), ((SX + 0.08, -0.5, 1.64), (SX + 0.03, 0.5, 1.62)), 32, 5.6)

    # --- 7. She lifts the cat. It will not come.
    f0, f1, fn, fa = A(7), Z(7), K(7, "Nek"), K(7, "dan")
    kg.taruh(c, N, f0, NEK, 34)
    d.key(N["root"], fn, location=(NEK[0], NEK[1], 0), rotation_euler=(0, 0, R(34)))
    d.key(N["root"], fn + 6, location=(-0.52, 0.5, 0), rotation_euler=(0, 0, R(62)))
    d.key(N["root"], f1, location=(-0.52, 0.5, 0), rotation_euler=(0, 0, R(62)))
    for e in N["eyes"]:                              # unimpressed
        for f, z in ((f0, 1), (f0 + 4, 0.5), (fn - 2, 0.5), (fn + 2, 1)):
            d.key(e, f, scale=(1, 1, z))
    c.hold.setdefault("Nek", []).append((f0, fn + 2))
    for arm, rz in (("arm_l", 6), ("arm_r", -6)):
        kg.lengan(N, arm, [(f0, (0, 0, 0)), (fn, (0, 0, 0)), (fn + 7, (-112, 0, rz)), (f1, (-116, 0, rz))])
    kg.taruh(c, J, f0, JUAL, -34, f1)
    nol(J, f0)
    for k_, f in enumerate(range(fn + 8, f1, 4)):     # tug, tug
        z = 0.035 if k_ % 2 else 0.0
        d.key(G["root"], f, location=(DI_PAN[0] + (0.012 if k_ % 4 < 2 else -0.012), DI_PAN[1], DI_PAN[2] + z))
        d.key(G["body"], f, scale=(1.0, 1.0, 1.0 + 3 * z))
        d.key(T["root"], f, rotation_euler=(0, R(2.2 if k_ % 2 else -1.6), 0))
        jarum(T, [(f, 4.0 - (1.5 if k_ % 2 else 0.4))])
    d.key(T["root"], fn, rotation_euler=(0, 0, 0))
    d.key(G["body"], fn, scale=(1, 1, 1))
    c.lensa("gitu", f0, fn - 1, ((-0.4, -1.0, 1.6), (-0.66, 0.6, 1.52)), ((-0.45, -0.75, 1.6), (-0.67, 0.6, 1.53)), 30, 5.6)
    c.lensa("angkat", fn, fa - 1, ((0.2, -1.55, 1.6), (-0.12, 0.6, 1.46)), ((0.14, -1.2, 1.6), (-0.1, 0.6, 1.48)), 30, 6)
    c.lensa("dan", fa, f1, ((SX + 0.28, -0.6, 1.52), (SX, 0.5, 1.48)), ((SX + 0.2, -0.42, 1.52), (SX, 0.5, 1.48)), 32, 5.6)

    # --- 8. Off it comes, pan and all.
    f0, f1, fl = A(8), Z(8), K(8, "Nempel")
    d.key(T["root"], f0, rotation_euler=(0, 0, 0))
    goyang_jarum(T, f0, 0.0, 2.0)
    atas = (SX - 0.02, 0.24, 1.36)
    d.key(G["body"], f0, scale=(1, 1, 1))
    d.key(G["root"], f0, location=(SX, SY - 0.05, PAN + 0.02), rotation_euler=(0, 0, R(-90)))
    d.key(G["root"], f0 + 5, location=(atas[0], atas[1], atas[2] + 0.16))
    d.key(G["root"], f0 + 9, location=(atas[0], atas[1], atas[2] - 0.02))
    d.key(G["root"], f0 + 12, location=atas)
    d.key(G["root"], K(9, "Pas") - 1, location=atas)
    d.key(GP, f0, rotation_euler=(0, 0, 0))
    r = random.Random(3)
    for k_, f in enumerate(range(f0 + 5, K(9, "Pas"), 6)):      # it swings from the bell
        a = 15 * math.exp(-k_ * 0.16) * (1 if k_ % 2 else -1)
        d.key(GP, f, rotation_euler=(R(a), 0, 0))
    kg.taruh(c, N, f0, (-0.58, 0.36), 56, K(9, "Pas") - 1)
    for arm, rz in (("arm_l", 10), ("arm_r", -10)):
        kg.lengan(N, arm, [(f0, (-112, 0, rz)), (K(9, "Pas") - 1, (-112, 0, rz)), (K(9, "Pas"), (0, 0, 0))])
    kg.kaget(c, N, "Nek", f0, fl, arms=False)
    kg.taruh(c, J, f0, JUAL, -24, K(9, "Pas") - 1)
    kg.kaget(c, J, "Jual", f0, f1)
    g.surprise(N, fl + 2, fl + 5, K(9, "Pas") - 6, K(9, "Pas") - 1, False)
    c.lensa("keangkat", f0, fl - 1, ((0.3, -2.0, 1.62), (0.02, 0.7, 1.46)), ((0.24, -1.7, 1.62), (0.02, 0.7, 1.5)), 29, 6)
    c.lensa("lonceng", fl, f1, ((SX + 0.95, -0.85, 1.92), (SX, 0.02, 1.62)), ((SX + 0.8, -0.72, 1.88), (SX, 0.0, 1.62)), 32, 8)

    # --- 9. How the trick works.
    f0, f1, fp, fi, fm = A(9), Z(9), K(9, "Pas"), K(9, "Begitu"), K(9, "Kamu")
    duduk(c, G, fp, (0, -60, 0), -90)
    kg.pergi(c, N, fp)
    kg.pergi(c, J, fp)
    jarum(T, [(fp - 1, 0.0), (fp, 0.0), (fi + 4, 0.0), (fi + 9, 2.25), (fi + 13, 1.92), (fi + 16, 2.0), (fm, 2.0), (f1, 2.0)])
    d.key(T["pan"], fp, location=tuple(T["pan"].location))
    asal = tuple(T["pan"].location)
    d.key(T["pan"], fi + 4, location=asal)
    d.key(T["pan"], fi + 9, location=(asal[0], asal[1], asal[2] - 0.035))
    d.key(T["pan"], f1, location=(asal[0], asal[1], asal[2] - 0.035))
    d.key(T["pan"], f1 + 1, location=asal)
    isi = di_pan("beli_contoh", T, 7, 9)
    kg.tampil(c, isi, [(fi, f1)])
    d.key(isi, fi, location=(0, 0, 0.42))
    d.key(isi, fi + 5, location=(0, 0, -0.03))
    d.key(isi, f1, location=(0, 0, -0.035))
    for s in (-1, 1):                                # two red arrows, pulling down
        pn = d.empty(f"panah{s}", (SX + 0.33 * s, SY - 0.02, SZ + 0.5))
        m = pd._glow_mat("panah_merah", (255, 60, 50), 1.0)
        for nm, ob in (("batang", d.box(f"panah{s}.batang", (0.06, 0.03, 0.18), (SX + 0.33 * s, SY - 0.02, SZ + 0.6), (255, 60, 50), pn, bevel=0.008,
                                        line=0.006)),
                       ("mata", d.cyl(f"panah{s}.mata", 0.1, 0.13, (SX + 0.33 * s, SY - 0.02, SZ + 0.45), (255, 60, 50), pn, rot=(R(180), 0, 0),
                                      r2=0.004, verts=4, line=0.006))):
            ob.data.materials[0] = m
        kg.tampil(c, pn, [(K(9, "ditarik") - 2, fm - 1)])
        for k_, f in enumerate(range(K(9, "ditarik") - 2, fm, 5)):
            d.key(pn, f, location=(SX + 0.33 * s, SY - 0.02, SZ + (0.5 if k_ % 2 else 0.4)))
    kg.taruh(c, N, fm, (-0.56, 0.1), 8, f1)
    nol(N, fm)
    MH = tapal("magnet_tangan", 2.2)
    hb = kg.tangan("Nek", 1)
    kg.lengan(N, "arm_r", [(fm, (-90, 0, 6)), (fm + 4, (-132, 0, 6)), (f1, (-128, 0, 6)), (f1 + 1, (0, 0, 0))])
    senyum(c, N, "Nek", fm, f1)
    MH.location, MH.rotation_euler = (-0.17, -0.32, 1.24), (0, 0, 0)
    d.key(MH, fm, location=(-0.06, -0.3, 0.95))
    d.key(MH, fm + 4, location=(-0.06, -0.3, 1.36))
    d.key(MH, fm + 7, location=(-0.06, -0.3, 1.3))
    d.key(MH, f1, location=(-0.06, -0.3, 1.3))
    kg.tampil(c, MH, [(fm, f1)])
    del hb
    c.lensa("magnet", f0, fp - 1, ((SX - 0.12, -1.5, 1.55), (SX - 0.02, 0.0, 1.6)), ((SX - 0.08, -1.15, 1.58), (SX - 0.02, 0.0, 1.62)), 32, 6)
    c.lensa("kosong", fp, fi - 1, ((SX + 0.12, -0.9, 1.05), (SX, 0.5, 1.04)), ((SX + 0.06, -0.7, 1.05), (SX, 0.5, 1.03)), 31, 7)
    c.lensa("ditarik", fi, fm - 1, ((SX + 0.06, -1.0, 1.1), (SX, 0.5, 1.08)), ((SX, -0.82, 1.1), (SX, 0.5, 1.07)), 31, 7)
    c.lensa("kamu_bayar", fm, f1, ((-0.26, -1.95, 1.5), (-0.32, 0.1, 1.4)), ((-0.28, -1.7, 1.5), (-0.33, 0.1, 1.41)), 30, 6)

    # --- 10. Silence. Then everyone goes home, and everyone comes back.
    f0, f1, ft, fa, fu = A(10), Z(10), K(10, "Terus"), K(10, "ngambil"), K(10, "Timbang")
    jarum(T, [(f0, 0.0), (A(13) - 1, 0.0)])
    kg.pergi(c, N, f0)
    diam = (("W1", -0.2, 2.75, 6), ("W2", 0.5, 2.9, 0), ("W3", 1.2, 2.8, -8), ("W4", -0.85, 3.0, 14))
    for nm, x, y, a in diam:
        kg.taruh(c, O[nm], f0, (x, y), a, ft - 1)
        kg.kaget(c, O[nm], nm, f0, ft - 1, arms=False)
    kg.taruh(c, J, f0, (0.5, 1.4), 0, ft - 1)
    nol(J, f0)
    senyum(c, J, "Jual", f0, ft - 3)               # the grin of a man with nowhere to go
    keringat(c, J, "Jual", f0, ft - 1)
    for nm, x, y, a in diam:
        kg.pergi(c, O[nm], ft)
    debu = d.empty("debu")
    for i in range(12):
        d.ball(f"debu{i}", 0.24, (-1.0 + 0.21 * i, 2.5 + 0.12 * (i % 3), 0.6 + 0.2 * (i % 4)), (236, 222, 198), parent=debu, rough=1, line=0,
               seg=14)
    for ob in debu.children:
        ob.data.materials[0] = pd._glow_mat("debu_terang", (246, 236, 216), 0.85)
    d.key(debu, ft, location=(0, 0, 0))
    d.key(debu, fa - 1, location=(0, 0.1, 0.35))
    kg.tampil(c, debu, [(ft, fa - 1)])
    kg.taruh(c, J, ft, (0.5, 1.4), 0, fa - 1)
    antre = (("W2", -0.74, 0.5, 58), ("W1", -1.5, 0.42, 56), ("W4", -1.12, 1.3, 46), ("W3", -0.4, 1.5, 34))
    for i, (nm, x, y, a) in enumerate(antre):
        P = O[nm]
        kg.taruh(c, P, fa, (x - 0.9, y - 0.1), a)
        d.key(P["root"], fa + 1, location=(x - 0.9, y - 0.1, 0))
        d.key(P["root"], fa + 10 + i, location=(x, y, 0))
        d.key(P["root"], f1, location=(x, y, 0), rotation_euler=(0, 0, R(a)))
        kg.marah(c, P, nm, fa, f1)
        kg.teriak(P, fa, f1, i + 3, up=(-152, 0, 0), amp=16)
        pegang(c, nm, [(fa, f1)], 1, 1.7, (KUNING, ORANYE, IJO, KUNING)[i])
    for i, (nm, *_a) in enumerate(antre):
        kresek(c, nm, [(fa, f1)], -1, ((236, 80, 70), (40, 40, 48), (90, 160, 220), (250, 200, 80))[i])
    kg.taruh(c, J, fa, (0.86, 1.36), -44, f1)
    kg.kaget(c, J, "Jual", fa, f1)
    c.lensa("diem", f0, ft - 1, ((0.5, -1.25, 1.62), (0.42, 1.9, 1.6)), ((0.5, -0.95, 1.62), (0.42, 1.9, 1.62)), 28, 7)
    c.lensa("pulang", ft, fa - 1, ((0.5, -1.0, 1.62), (0.46, 1.9, 1.56)), ((0.5, -0.85, 1.62), (0.46, 1.9, 1.56)), 28, 7)
    c.lensa("balik", fa, fu - 1, ((0.75, -2.9, 1.75), (-0.2, 0.8, 1.45)), ((0.6, -2.6, 1.75), (-0.22, 0.8, 1.47)), 27, 8)
    c.lensa("ulang", fu, f1, ((0.5, -1.7, 1.82), (-0.72, 0.8, 1.55)), ((0.35, -1.45, 1.8), (-0.74, 0.8, 1.56)), 28, 7)

    # --- 11. Sold out, in a manner of speaking.
    f0, f1, fb, fn = A(11), Z(11), K(11, "Bukan"), K(11, "nombokin")
    for nm in ("W1", "W2", "W3", "W4"):
        kg.pergi(c, O[nm], f0)
        nol(O[nm], f0)
    kg.taruh(c, J, f0, (0.72, 1.16), -4, f1)
    nol(J, f0)
    g.slump(J, fb - 2, f1)
    for f, a in ((fn, 0), (fn + 3, 26), (fn + 6, 14), (min(fn + 9, f1 - 1), 21), (f1, 20), (f1 + 1, 0)):      # even the sign gives up
        d.key(tanda, f, rotation_euler=(0, R(a), 0))
    c.lensa("ludes", f0, fb - 1, ((0.3, -1.7, 1.8), (0.72, 0.8, 1.3)), ((0.4, -1.45, 1.8), (0.74, 0.8, 1.3)), 28, 7)
    c.lensa("nombok", fb, f1, ((0.62, -1.75, 1.66), (0.76, 1.0, 1.5)), ((0.66, -1.35, 1.66), (0.78, 1.0, 1.5)), 28, 7)

    # --- 12. The one who was right all along.
    f0, f1, fn = A(12), Z(12), K(12, "Nek")
    kg.pergi(c, J, f0)
    kg.taruh(c, CU, f0, (HX + 0.2, 0.0), -8, f1)
    besar = mangga("mangga_raksasa", (HX + 0.17, -0.31, 0.46), KUNING, 2.7)
    kg.tampil(c, besar, [(f0, f1)])
    kg.lengan(CU, "arm_l", [(f0, (-72, 0, 24)), (f1, (-72, 0, 24))])
    kg.lengan(CU, "arm_r", [(f0, (-72, 0, -24)), (f1, (-72, 0, -24))])
    for bw in CU["brows"]:
        d.key(bw, f0, rotation_euler=(0, 0, 0))
        d.key(bw, f1, rotation_euler=(0, 0, 0))
    for e in CU["eyes"]:
        d.key(e, f0, scale=(1, 1, 1))
    senyum(c, CU, "Cucu", f0 + 1, f1)
    kg.taruh(c, N, f0, (HX - 0.62, 0.2), 58, f1)
    nol(N, f0)
    for sx, arm in ((-1, "arm_l"), (1, "arm_r")):     # palms together
        kg.lengan(N, arm, [(fn - 3, (0, 0, 0)), (fn + 4, (-104, 0, -26 * sx * -1)), (f1, (-104, 0, -26 * sx * -1)), (f1 + 1, (0, 0, 0))])
    g.nod(N, fn + 4, f1 - 2, 2)
    for i in range(4):
        h = pk.heart(f"hati{i}", (HX + 0.02 + 0.2 * i, 0.3, 1.42 + 0.12 * (i % 2)), 1.3)
        a = fn + 3 + 5 * i
        z = h.location.z
        d.key(h, a, location=(h.location.x, h.location.y, z))
        d.key(h, f1, location=(h.location.x + 0.05, h.location.y, z + 0.4))
        kg.tampil(c, h, [(a, f1)])
    c.lensa("gede", f0, fn - 1, ((HX + 0.1, -1.95, 1.2), (HX + 0.14, 0.0, 0.98)), ((HX + 0.12, -1.65, 1.18), (HX + 0.15, 0.0, 0.98)), 30, 6)
    c.lensa("maaf", fn, f1, ((HX - 0.1, -2.25, 1.4), (HX - 0.24, 0.1, 1.16)), ((HX - 0.14, -2.0, 1.4), (HX - 0.24, 0.1, 1.18)), 29, 6)

    # --- 13. Next day: an honest needle, and fifteen for twenty.
    f0, f1, fn, fb = A(13), Z(13), K(13, "Nek"), K(13, "Bayarnya")
    kg.pergi(c, CU, f0)
    goyang_jarum(T, f0, 1.0)
    jarum(T, [(loop - 1, 1.0)])
    kg.taruh(c, N, f0, NEK, 40, K(14, "Nah") - 1)
    kg.taruh(c, J, f0, JUAL, -26, loop - 1)
    nol(J, f0)
    senyum(c, J, "Jual", fn, f1 - 2)
    senyum(c, N, "Nek", fn, f1)
    kg.lengan(N, "arm_r", [(fn, (-20, 0, 0)), (fb - 2, (-84, 0, -6)), (f1, (-84, 0, -6))])
    U1 = uang("uang10", "10", (150, 110, 190), (0.5, 0.42, SZ + 0.012), 10)
    U2 = uang("uang5", "5", (206, 150, 90), (0.7, 0.55, SZ + 0.022), -12)
    for i, u in enumerate((U1, U2)):
        a = K(13, "lima") if i == 0 else K(13, "belas")
        x, y, z = u.location
        kg.tampil(c, u, [(a - 5, loop - 1)])
        d.key(u, a - 5, location=(x - 0.3, y, z + 0.35))
        d.key(u, a, location=(x, y, z))
    c.lensa("jujur", f0, fn - 1, ((SX + 0.05, -0.8, 1.14), (SX, 0.5, 1.03)), ((SX + 0.02, -0.6, 1.1), (SX, 0.5, 1.0)), 32, 6)
    c.lensa("beli", fn, fb - 1, ((0.2, -1.8, 1.62), (0.08, 0.8, 1.4)), ((0.16, -1.55, 1.62), (0.08, 0.8, 1.42)), 29, 6)
    c.lensa("bayar", fb, f1, ((0.6, -0.3, 1.85), (0.57, 0.5, 0.88)), ((0.6, -0.12, 1.68), (0.57, 0.5, 0.86)), 31, 8)

    # --- 14. She has learned from the best.
    f0, fn, fm, fh = A(14), K(14, "Nek", 2), K(14, "magnet"), K(14, "Nah")
    kg.marah(c, J, "Jual", f0, fn - 1)
    kg.lengan(J, "arm_r", [(f0, (-96, 0, 10)), (f0 + 6, (-76, 0, 10)), (f0 + 12, (-96, 0, 10)), (fn, (0, 0, 0))])
    ML = tapal("magnet_uang", 1.05)
    ML.rotation_euler = (R(-90), 0, 0)
    d.key(ML, fm - 7, location=(0.58, 0.46, SZ + 0.55))
    d.key(ML, fm, location=(0.6, 0.47, SZ + 0.062))
    d.key(ML, fm + 3, location=(0.6, 0.47, SZ + 0.09))
    d.key(ML, fm + 6, location=(0.6, 0.47, SZ + 0.062))
    kg.tampil(c, ML, [(fm - 7, loop - 1)])
    kg.lengan(N, "arm_r", [(f0, (0, 0, 0)), (fn, (0, 0, 0)), (fm, (-80, 0, -6)), (fh - 1, (0, 0, 0))])
    kg.taruh(c, N, fh, NEK, 18, loop - 1)
    g.proud(N, fh + 1, loop - 1)
    MULUT.setdefault("Nek", []).append(("senyum", fh, loop - 1))
    c.hold.setdefault("Nek", []).append((fh, loop))
    c.lensa("kurang", f0, fn - 1, ((0.45, -0.5, 1.62), (0.68, 1.2, 1.5)), ((0.48, -0.28, 1.62), (0.69, 1.2, 1.52)), 28, 5.6)
    c.lensa("taruh", fn, fh - 1, ((0.6, -0.2, 1.75), (0.57, 0.5, 0.88)), ((0.59, -0.02, 1.55), (0.57, 0.5, 0.86)), 31, 8)
    c.lensa("nah", fh, loop - 1, ((-0.45, -0.75, 1.6), (-0.66, 0.6, 1.52)), ((-0.47, -0.6, 1.6), (-0.67, 0.6, 1.53)), 31, 5.6)
    panggung_awal(c, loop, c.last)
    r_ = G["root"]
    mendarat = c.last
    d.key(r_, loop - 1, location=(0, -60, 0), rotation_euler=(0, 0, R(-90)))
    d.key(r_, loop, location=(SX - 0.34, SY - 0.2, PAN - 0.3), rotation_euler=(0, 0, R(-60)))
    d.key(r_, (loop + mendarat) // 2, location=(SX - 0.12, SY - 0.02, PAN + 0.42), rotation_euler=(0, 0, R(-80)))
    d.key(r_, mendarat - 3, location=(DI_PAN[0], DI_PAN[1], DI_PAN[2] - 0.01), rotation_euler=(0, 0, R(-90)))
    d.key(r_, mendarat, location=DI_PAN, rotation_euler=(0, 0, R(-90)))
    jarum(T, [(loop, 0.0), (mendarat - 4, 0.0), (mendarat, 3.3)])
    c.lensa("kembali", loop, c.last, ((-0.14, -2.25, 1.58), (-0.07, 0.6, 1.42)), AWAL, 30, 5.6)
    pasang_mulut(c)
