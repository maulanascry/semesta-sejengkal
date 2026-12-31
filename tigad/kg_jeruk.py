"""Kok Gitu? #4: Nek Ipah puts her cat in a bag of oranges, and the seller, out of habit, swaps the bag.

Cast: Nek (Nek Ipah), Jual (the orange seller), W1 to W4 (the market) and Gembul the cat. Sets: the orange stall at the
origin, its table hollow behind a curtain, and Nek Ipah's porch at x = HX. Props and helpers come from kg_timbangan.
"""
import math
import random

import bpy
from mathutils import Vector

import dunia as d
import gerak as g
import kg_timbangan as kt
import kokgitu3d as kg
import pustaka as pk

R = math.radians
SZ, HX, KS = kt.SZ, kt.HX, kt.KS
NEK, JUAL = kt.NEK, kt.JUAL
BX, BY = 0.06, 0.52                      # the bag stands here
BZ = SZ + 0.1                            # on a small crate
DALAM = (BX, BY + 0.14, BZ + 0.23)       # the cat, sitting in it
AWAL = ((-0.1, -1.95, 1.62), (-0.05, 0.6, 1.47))
JERUK = ((250, 140, 34), (255, 160, 44), (240, 124, 28), (250, 176, 60))
MERAH = (232, 62, 58)

kg.LOOK.update({
    "penjual_jeruk": {"shirt": (60, 150, 96), "pants": (70, 70, 92), "hat": "caping", "woman": False},
    "warga_biru": {"shirt": (70, 130, 214), "pants": (60, 60, 84), "hat": "polos", "woman": False},
})


# --- things --------------------------------------------------------------------------------------------
def jeruk(name, loc, s=1.0, parent=None, busuk=False, i=0):
    if not busuk:
        ob = d.ball(name, 0.07 * s, loc, JERUK[i % 4], (1, 1, 0.92), parent, rough=0.5, line=0.005, seg=20)
        d.ball(name + ".pusar", 0.014 * s, (loc[0] + 0.012 * s, loc[1] - 0.03 * s, loc[2] + 0.057 * s), (76, 140, 60), (1.3, 1, 0.6), parent, line=0,
               seg=8)
        return ob
    ob = d.ball(name, 0.068 * s, loc, ((124, 104, 62), (104, 92, 58), (138, 104, 58))[i % 3], (1.08, 1, 0.78), parent, rough=0.95, line=0.005,
                seg=20)
    for k in range(3):                               # grey green mould, facing the camera
        a = 0.9 * k + i
        d.ball(f"{name}.jamur{k}", 0.026 * s, (loc[0] + 0.04 * s * math.cos(a), loc[1] - 0.045 * s, loc[2] + 0.034 * s * math.sin(a)),
               (150, 176, 140), (1.2, 0.7, 1), parent, rough=1, line=0, seg=10)
    return ob


PROFIL = ((0.0, 0.0), (0.1, 0.0), (0.165, 0.025), (0.198, 0.085), (0.205, 0.16), (0.196, 0.24), (0.178, 0.31), (0.166, 0.36), (0.176, 0.4),
          (0.196, 0.44))


def _mesh(name, verts, faces, s, col, parent, tebal):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v * s for v in p) for p in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    d.finish(ob, d.mat(name, col, 0.28), 0.007, subdiv=1)
    so = ob.modifiers.new("tebal", "SOLIDIFY")
    so.thickness = tebal
    so.offset = 0
    with bpy.context.temp_override(object=ob):
        ob.modifiers.move(len(ob.modifiers) - 1, 0)
    if parent:
        d.keep(ob, parent)
    return ob


def plastik(name, s, col, parent):
    """The bag itself: sagging, lumpy where the fruit pushes, pleated towards an uneven mouth."""
    n = 48
    V, F = [(0, 0, 0)], []
    for j, (r_, z) in enumerate(PROFIL[1:]):
        u = z / 0.44
        for i in range(n):
            a = 2 * math.pi * i / n
            lumps = 0.055 * math.sin(math.pi * min(1, u * 1.35)) * math.cos(5 * a + 7 * z / 0.44) if u < 0.74 else 0
            pleats = 0.085 * max(0, (u - 0.35) / 0.65) * math.cos(12 * a + 1.2 * math.sin(3 * a))
            rr = r_ * (1 + lumps + pleats)
            zz = z + (0.03 * abs(math.cos(a)) ** 3 + 0.012 * math.cos(7 * a + 1)) * max(0, (u - 0.8) / 0.2)
            V.append((rr * math.cos(a), 0.94 * rr * math.sin(a), zz))
    for i in range(n):
        F.append((0, 1 + (i + 1) % n, 1 + i))
        for j in range(len(PROFIL) - 2):
            p, q = 1 + j * n, 1 + (j + 1) * n
            F.append((p + i, p + (i + 1) % n, q + (i + 1) % n, q + i))
    return _mesh(name, V, F, s, col, parent, 0.004 * s)


def tali(name, s, col, parent, sx):
    """One handle: a tall flat strap looping up from the mouth, turned a little so the loop reads from the front."""
    V, F, n, lebar = [], [], 18, 0.02
    ca, sa = math.cos(R(38 * sx)), math.sin(R(38 * sx))
    for i in range(n + 1):
        t = math.pi * i / n
        u, z = 0.062 * math.cos(t) * (1 + 0.25 * math.sin(t)), 0.41 + 0.2 * math.sin(t) ** 0.8
        x0 = sx * (0.165 + 0.18 * (z - 0.41))
        for w in (-lebar, lebar):
            V.append((x0 + u * ca - w * sa, u * sa + w * ca, z))
    for i in range(n):
        F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return _mesh(name, V, F, s, col, parent, 0.012 * s)


def isi_kresek(name, rt, s, at, busuk=False, tengah=True):
    """Fruit showing at the mouth of a bag."""
    x, y, z = at
    e = d.empty(name, at, rt)
    n = 7
    for i in range(n):
        a = i * 2 * math.pi / n + 0.3
        jeruk(f"{name}.{i}", (x + 0.098 * s * math.cos(a), y + 0.09 * s * math.sin(a), z + 0.435 * s), s, e, busuk, i)
    if tengah:
        for i in range(3):
            a = i * 2.1 + 0.6
            jeruk(f"{name}.t{i}", (x + 0.052 * s * math.cos(a), y + 0.052 * s * math.sin(a) - 0.02 * s, z + 0.5 * s), s, e, busuk, i + 1)
    return e


def kantong(name, s=1.0, col=MERAH, busuk=False, tengah=True, bening=False):
    """An open plastic bag of oranges, its foot at the origin: (root, the fruit in the middle)."""
    rt = d.empty(name)
    bagian = [plastik(name + ".badan", s, col, rt)]
    bagian += [tali(f"{name}.tali{sx}", s, col, rt, sx) for sx in (-1, 1)]
    if bening:
        m = pk.clear(name + ".plastik", (226, 240, 250), 0.18)
        for ob in bagian:
            d.restyle(ob, m)
            ob.modifiers.remove(ob.modifiers["tebal"])     # one skin only, or four layers of it turn grey
        for i in range(9):
            a = i * 2.4
            jeruk(f"{name}.dalam{i}", (0.1 * s * math.cos(a), 0.085 * s * math.sin(a), (0.09 + 0.028 * i) * s), s, rt, i=i)
    else:
        d.cyl(name + ".mulut", 0.158 * s, 0.012 * s, (0, 0, 0.385 * s), d.lighten(col, -0.45), rt, verts=32, line=0)
    e = isi_kresek(name + ".isi", rt, s, (0, 0, 0), busuk, tengah)
    return rt, e


def di(rt, f, loc, rz=0.0):
    """Put a bag at loc from frame f on, no gliding."""
    if f > 1:
        d.key(rt, f - 1, location=tuple(rt.location), rotation_euler=tuple(rt.rotation_euler))
    d.key(rt, f, location=loc, rotation_euler=(0, 0, R(rz)))


def tumpuk(name, x0, x1, y0, y1, z, lapis, seed=1):
    r = random.Random(seed)
    rt = d.empty(name)
    n = 0
    for k in range(lapis):
        q = 0.068 * k
        nx, ny = max(1, round((x1 - x0 - 2 * q) / 0.138)), max(1, round((y1 - y0 - 2 * q) / 0.138))
        for i in range(nx):
            for j in range(ny):
                jeruk(f"{name}.{k}.{i}.{j}", (x0 + q + (i + 0.5) * 0.138 + r.uniform(-0.008, 0.008), y0 + q + (j + 0.5) * 0.138,
                      z + 0.066 + 0.1 * k), 1.0, rt, i=r.randrange(4))
                n += 1
    return rt


def lalat(c, name, pusat, spans, n=5, jari=0.22):
    """Flies, circling."""
    r = random.Random(name)
    for i in range(n):
        e = d.empty(f"{name}{i}", pusat)
        d.ball(f"{name}{i}.badan", 0.014, pusat, (26, 26, 30), (1.4, 1, 1), e, line=0, seg=8)
        for s in (-1, 1):
            d.ball(f"{name}{i}.sayap{s}", 0.012, (pusat[0], pusat[1] + 0.012 * s, pusat[2] + 0.01), (210, 220, 230), (0.8, 1.4, 0.3), e, line=0, seg=8)
        kg.tampil(c, e, spans)
        for a, b in spans:
            for k, f in enumerate(range(a, b + 1, 4)):
                t = k * 0.9 + i * 1.3
                d.key(e, f, location=(pusat[0] + jari * math.cos(t) * r.uniform(0.7, 1.1), pusat[1] - 0.1 + 0.1 * math.sin(t),
                                      pusat[2] + 0.1 * math.sin(1.7 * t + i)))


def panah(c, name, x, y, z, turun, col, spans):
    """A bobbing arrow."""
    m = kt.pd._glow_mat(name, col, 1.0)
    rt = d.empty(name, (x, y, z))
    s = 1 if turun else -1
    a = d.box(name + ".batang", (0.07, 0.03, 0.22), (x, y, z + 0.1 * s), col, rt, bevel=0.008, line=0.006)
    b = d.cyl(name + ".mata", 0.12, 0.15, (x, y, z - 0.08 * s), col, rt, rot=(R(180), 0, 0) if turun else (0, 0, 0), r2=0.004, verts=4, line=0.006)
    for ob in (a, b):
        ob.data.materials[0] = m
    kg.tampil(c, rt, spans)
    for u, v in spans:
        for k, f in enumerate(range(u, v + 1, 5)):
            d.key(rt, f, location=(x, y, z + (0.05 if k % 2 else -0.05)))


def bicara_jeruk(name):
    """The orange that gets talked to: (root, its face)."""
    rt = d.empty(name)
    jeruk(name + ".buah", (0, 0, 0), 2.1, rt, i=0)
    m = d.empty(name + ".muka", (0, 0, 0), rt)
    for s in (-1, 1):
        d.ball(f"{name}.mata{s}", 0.036, (0.05 * s, -0.128, 0.03), (255, 255, 255), (1, 0.5, 1.15), m, line=0.004, seg=16)
        d.ball(f"{name}.biji{s}", 0.018, (0.05 * s, -0.147, 0.026), (24, 20, 20), (1, 0.5, 1.1), m, line=0, seg=12)
    d.ball(name + ".mulut", 0.024, (0, -0.138, -0.045), (120, 30, 34), (1.3, 0.5, 0.8), m, line=0.003, seg=12)
    return rt, m


def rayu(c, P, nm, JM, i, f0, f1):
    """Knocked, sniffed, talked to: the same three beats for whoever is choosing (line i holds the words)."""
    K = c.kata
    J, muka = JM
    x, y = -0.62, 0.3
    ft, fc, fb = K(i, "Diketok"), K(i, "dicium"), K(i, "diajak")
    kg.taruh(c, P, f0, (x, y), 12, f1)
    kt.nol(P, f0)
    kg.lengan(P, "arm_r", [(f0 + 1, (-100, 0, -6)), (fc - 2, (-100, 0, -6)), (fc + 3, (-122, 0, -16)), (fb - 2, (-122, 0, -16)), (fb + 3, (-104, 0, -4)),
                           (f1, (-104, 0, -4)), (f1 + 1, (0, 0, 0))])
    for k, f in enumerate(range(ft - 2, fc - 1, 3)):                # knuckles on the peel
        kg.lengan(P, "arm_l", [(f, (-92, 0, 34 if k % 2 else 14))])
    kg.lengan(P, "arm_l", [(fc, (0, 0, 0)), (f1, (0, 0, 0))])
    tangan, hidung = (x + 0.27, y - 0.6, 1.2), (x + 0.13, y - 0.56, 1.38)
    d.key(J, f0, location=tangan, rotation_euler=(0, 0, 0))
    for k, f in enumerate(range(ft - 2, fc - 1, 3)):
        d.key(J, f, location=(tangan[0] + (0.018 if k % 2 else 0), tangan[1], tangan[2]))
    d.key(J, fc - 1, location=tangan)
    d.key(J, fc + 4, location=hidung)
    d.key(J, fb - 2, location=(hidung[0], hidung[1], hidung[2] + 0.015))
    d.key(J, fb + 3, location=(tangan[0] + 0.03, tangan[1], tangan[2] + 0.1), rotation_euler=(0, 0, R(-22)))
    for k, f in enumerate(range(fb + 5, f1, 5)):
        d.key(J, f, location=(tangan[0] + 0.03, tangan[1], tangan[2] + 0.1), rotation_euler=(0, R(8 if k % 2 else -8), R(-22)))
    d.talk(P, fb + 2, f1 - 3, c.fps, 0.9)
    for e in P["eyes"]:                              # eyes shut for the sniff
        for f, z in ((fc, 1), (fc + 4, 0.25), (fb - 1, 0.25), (fb + 2, 1)):
            d.key(e, f, scale=(1, 1, z))
    return ft, fb


def panggung_awal(c, f0, f1):
    """The opening picture: the cat's head out of the bag, Nek Ipah's hand on it, the seller lost for words."""
    O = c.orang
    kg.taruh(c, O["Nek"], f0, NEK, 46, f1)
    kg.lengan(O["Nek"], "arm_l", [(f0, (0, 0, 0)), (f1, (0, 0, 0))])
    kg.lengan(O["Nek"], "arm_r", [(f0, (-112, 0, 6)), (f1, (-112, 0, 6))])
    kt.senyum(c, O["Nek"], "Nek", f0, f1)
    kg.taruh(c, O["Jual"], f0, JUAL, -26, f1)
    kg.kaget(c, O["Jual"], "Jual", f0, f1)
    for nm in ("W1", "W2", "W3", "W4"):
        kg.pergi(c, O[nm], f0)


def build(c):
    kt.MULUT.clear()
    kg.desa(c, seed=11, sawah=False, rumah=(3.3, 8.6))
    K, A, Z = c.kata, c.awal, c.akhir
    loop = K(14, "sekarang")

    # the stall: a hollow table, its cloth a curtain that slides aside
    d.box("lantai_pasar", (9.0, 7.0, 0.03), (0.8, 2.6, 0.0), (196, 164, 122), bevel=0, line=0, rough=0.95)
    kt.lapak(0.32, 1.15, 3.3, 1.9, 2.62, (70, 160, 96), (252, 246, 220), "lapak")
    x0, x1, y, dalam = -0.36, 1.62, 0.62, 0.66
    d.box("meja.daun", (x1 - x0, dalam, 0.06), ((x0 + x1) / 2, y, SZ - 0.03), (176, 122, 74), bevel=0.015, line=0.01)
    d.box("meja.belakang", (x1 - x0 - 0.06, 0.03, SZ - 0.08), ((x0 + x1) / 2, y + dalam / 2 - 0.03, (SZ - 0.06) / 2), (120, 80, 52), bevel=0, line=0.005)
    for s, x in ((-1, x0 + 0.05), (1, x1 - 0.05)):
        d.box(f"meja.kaki{s}", (0.06, dalam - 0.06, SZ - 0.06), (x, y, (SZ - 0.06) / 2), (150, 102, 62), bevel=0.01, line=0.006)
    TR = d.empty("tirai", (x0 + 0.05, y - dalam / 2 + 0.05, 0))
    d.box("tirai.kain", (x1 - x0 - 0.1, 0.03, SZ - 0.14), ((x0 + x1) / 2, y - dalam / 2 + 0.05, (SZ - 0.06) / 2), (240, 118, 60), TR, bevel=0.01, line=0.007)
    for i in range(6):
        d.box(f"tirai.lipat{i}", (0.1, 0.012, SZ - 0.16), (x0 + 0.2 + i * (x1 - x0 - 0.4) / 5, y - dalam / 2 + 0.028, (SZ - 0.06) / 2), (252, 236, 206),
              TR, bevel=0, line=0)
    P1 = tumpuk("jeruk_a", 0.5, 1.56, 0.36, 0.92, SZ, 3)
    peti = d.box("peti_alas", (0.5, 0.42, 0.09), (BX, BY, SZ + 0.05), (200, 152, 92), bevel=0.012)
    for i in range(2):
        d.box(f"peti_alas.bilah{i}", (0.51, 0.012, 0.03), (BX, BY - 0.216, SZ + 0.03 + 0.045 * i), (224, 180, 118), peti, bevel=0.003, line=0.003)
    d.box("peti", (0.8, 0.4, 0.34), (2.15, 0.2, 0.18), (190, 142, 84), bevel=0.012)
    for i in range(3):
        d.box(f"peti.bilah{i}", (0.84, 0.02, 0.07), (2.15, -0.01, 0.08 + 0.1 * i), (214, 168, 108), bevel=0.005, line=0.004)
    tumpuk("jeruk_b", 1.79, 2.51, 0.04, 0.36, 0.34, 1, 4)
    d.box("tanda.karton", (0.86, 0.03, 0.42), (1.12, 0.12, 2.1), (226, 190, 130), bevel=0.01, line=0.008)
    for i, (t, z, u, col) in enumerate((("JERUK MANIS", 2.19, 0.105, (200, 84, 20)), ("15.000/KG", 2.05, 0.14, (30, 90, 50)))):
        pk.text(f"tanda.teks{i}", t, (1.12, 0.1, z), u, col, emit=0.15)
    for s in (-1, 1):
        d.cyl(f"tanda.tali{s}", 0.007, 0.22, (1.12 + 0.34 * s, 0.12, 2.4), (120, 90, 56), verts=8, line=0)
    for i, (x, yy, c1, c2, isi) in enumerate(((-2.3, 3.7, (70, 130, 214), (240, 244, 250), (214, 60, 50)),
                                              (3.2, 3.9, (236, 92, 60), (250, 244, 224), (120, 178, 70)),
                                              (0.6, 5.4, (250, 190, 60), (244, 248, 236), (240, 220, 90)))):
        kt.lapak(x, yy, 1.7, 1.2, 2.2, c1, c2, f"tetangga{i}")
        d.box(f"tetangga{i}.meja", (1.6, 0.8, 0.75), (x, yy, 0.38), (170, 122, 78), bevel=0.02)
        r = random.Random(i)
        for j in range(14):
            d.ball(f"tetangga{i}.isi{j}", 0.1, (x - 0.65 + 0.1 * j, yy - 0.2 + r.uniform(-0.1, 0.3), 0.82), isi if j % 3 else d.lighten(isi, 0.25),
                   line=0.005, seg=14)
    # the porch
    d.box("teras.lantai", (4.2, 3.2, 0.05), (HX, 0.6, 0.0), (206, 120, 92), bevel=0, line=0)
    d.box("teras.dinding", (4.2, 0.08, 3.0), (HX, 1.8, 1.5), (250, 226, 170), bevel=0, line=0.008)
    d.box("teras.jendela", (0.9, 0.06, 0.8), (HX - 0.15, 1.75, 1.75), (120, 76, 50), bevel=0.02)
    for s in (-1, 1):
        d.box(f"teras.kaca{s}", (0.36, 0.05, 0.66), (HX - 0.15 + 0.2 * s, 1.72, 1.75), (170, 216, 236), bevel=0.01, line=0.004)
    kt.meja("teras.meja", HX - 0.62, HX + 0.62, 0.62, 0.6, 0.72, (176, 122, 74))

    # the people
    for i, (nm, rupa) in enumerate((("Nek", "nenek"), ("Jual", "penjual_jeruk"), ("W1", "warga_biru"), ("W2", "kerudung"), ("W3", "peci"),
                                    ("W4", "sanggul"))):
        kg.orang(c, nm, rupa, i * 0.9)
    O = c.orang
    N, J = O["Nek"], O["Jual"]
    kt.rupa_nek(N)
    for nm in ("Nek", "W2", "W4"):
        kt.dandan(nm, O[nm], anting=nm != "W2", u=1.1)
    mu = g.wpos(J["mouth"])
    for s in (-1, 1):                                # a moustache with ambitions
        d.ball(f"Jual.kumis{s}", 0.07, (mu.x + 0.075 * s, mu.y - 0.03, mu.z + 0.065), (34, 26, 24), (1.4, 0.5, 0.32), J["head"], line=0, seg=14,
               rot=(0, R(14 * s), 0))
    for nm in O:
        kg.taruh(c, O[nm], 1, kg.JAUH)

    # the cat
    G = pk.kucing("Gembul", (0, 0, 0), 0.0, KS)
    pk.pose(G, 1, "duduk")
    bpy.context.view_layer.update()
    hd = G["head"]
    lh = g.wpos(hd)
    d.torus("Gembul.kalung", 0.118, 0.022, (lh.x, 0, lh.z), (220, 50, 60), hd, rot=(0, R(62), 0))
    d.ball("Gembul.lonceng", 0.045, (lh.x + 0.125, 0, lh.z - 0.075), (250, 204, 70), parent=hd, line=0.006, seg=18, rough=0.2)

    for lg in G["legs"][:2]:                          # front legs folded away while it sits in the bag (its paws are on the rim)
        for f, v in ((1, 0), (K(9, "Taplaknya") - 1, 0), (K(9, "Taplaknya"), 1), (c.last - 10, 1), (c.last - 9, 0), (c.last, 0)):
            d.key(lg, f, scale=(v, v, v))

    # the bags
    KA, TUTUP = kantong("kresek_a", 1.45)              # hers: the cat fits in it
    for ob in list(TUTUP.children):                   # the fruit in the middle only once the cat has ducked
        if ".t" not in ob.name.replace("kresek_a.isi", ""):
            d.keep(ob, KA)
    KB, _ = kantong("kresek_b", 1.45)                  # its twin, prepared earlier
    CK = d.empty("cakar", (0, 0, 0), KA)              # paws over the rim
    lr = d.stripe_mat("Gembul.loreng", (236, 150, 66), (196, 104, 36), 30.0, along="X", width=0.42)
    for sx in (-1, 1):
        lg = d.ball(f"cakar.lengan{sx}", 0.052, (0.105 * sx, -0.235, 0.645), (236, 150, 66), (0.9, 1.5, 0.85), CK, line=0.006, seg=18)
        d.restyle(lg, lr)
        d.ball(f"cakar.telapak{sx}", 0.056, (0.105 * sx, -0.305, 0.605), (252, 238, 218), (1, 0.8, 1.15), CK, line=0.006, seg=18)
        for k in (-1, 1):
            d.box(f"cakar.jari{sx}{k}", (0.006, 0.01, 0.035), (0.105 * sx + 0.016 * k, -0.35, 0.582), (150, 110, 90), CK, bevel=0, line=0)
    KAKI = d.empty("tersembunyi")
    baris = [(0.02, 0.76), (0.36, 0.78), (0.9, 0.78), (1.24, 0.76), (-0.06, 0.56), (0.25, 0.55), (1.01, 0.55), (1.32, 0.56)]
    for i, (x, yy) in enumerate(baris):
        b, _ = kantong(f"simpan{i}", 0.78, (MERAH, (70, 130, 214), (40, 42, 50), (250, 200, 80))[i % 4])
        b.location = (x, yy, 0.02)
        d.keep(b, KAKI)
    PILIH, _ = kantong("kresek_pilih", 1.0)
    PULANG, _ = kantong("kresek_pulang", 1.0, busuk=True)
    JM = bicara_jeruk("jeruk_sahabat")

    # who is where, and when
    kg.suasana(c, [("siang", 1)])
    for i, (x, e) in enumerate(((0.2, 170), (HX, 130))):
        d.area((x + 0.5, -3.4, 2.5), (x, 0.9, 1.25), energy=e, size=3.2, col=(255, 246, 232))
    d.area((0.63, -1.1, 0.9), (0.63, 0.7, 0.3), energy=22, size=1.0, col=(255, 240, 214))      # so the hiding place can be seen
    fk, ftb, fsw = K(5, "kresek"), K(6, "nunduk"), K(6, "Ini")
    kg.tampil(c, KA, [(1, Z(2)), (A(5), fsw - 1), (loop, c.last)])
    kg.tampil(c, CK, [(1, Z(2)), (A(5), fk + 1), (c.last - 9, c.last)])
    kg.tampil(c, TUTUP, [(fk + 3, fsw - 1)])
    kg.tampil(c, KB, [(fsw, Z(8))])
    kg.tampil(c, KAKI, [(A(8), Z(10))])
    kg.tampil(c, PILIH, [(A(10), Z(10))])
    kg.tampil(c, PULANG, [(A(4), K(4, "Yang") - 1), (K(10, "Yang", 2) - 2, Z(10))])
    kg.tampil(c, JM[0], [(A(3), Z(3)), (K(12, "Satusatu"), Z(12))])
    kg.tampil(c, JM[1], [(K(3, "diajak"), Z(3)), (K(12, "diajak"), Z(12))])
    kg.tampil(c, peti, [(1, Z(9)), (A(11), Z(12)), (A(14), c.last)])
    di(KA, 1, (BX, BY, BZ))
    MATI = (0.0, -60.0, 0.0)

    # --- 0. A cat, in a bag of oranges.
    f0, f1, ft = 1, Z(0), K(0, "kresek")
    panggung_awal(c, f0, f1)
    kt.duduk(c, G, 1, DALAM, -90)
    for f, z in ((1, 0.0), (5, -0.12), (9, 0.05), (13, 0.0), (f1, 0.0)):       # in it goes
        d.key(G["root"], f, location=(DALAM[0], DALAM[1], DALAM[2] + z), rotation_euler=(0, 0, R(-90)))
    c.lensa("buka", f0, ft - 1, AWAL, ((-0.1, -1.55, 1.6), (-0.05, 0.6, 1.47)), 30, 5.6)
    c.lensa("buka_lebar", ft, f1, ((1.3, -2.5, 1.55), (0.24, 0.9, 1.36)), ((1.05, -2.2, 1.55), (0.26, 0.9, 1.38)), 28, 6)

    # --- 1. A fair question.
    f0, f1, fj = A(1), Z(1), K(1, "jus")
    kg.taruh(c, N, f0, NEK, 46, f1)
    kg.taruh(c, J, f0, JUAL, -20, f1)
    kt.nol(J, f0)
    g.shrug(J, f0 + 1, fj - 1)
    d.talk(J, f0 + 2, f1 - 4, c.fps, 1.0)
    kt.duduk(c, G, f0, DALAM, -90, Z(2))
    for f, z, r in ((fj - 2, 1, 0), (fj + 3, 0.42, 44), (f1 - 1, 0.42, 44), (f1 + 1, 1, 0)):      # the cat has heard that word
        d.key(hd, f, rotation_euler=(0, R(26), R(r)))
        for e in G["eyes"]:
            d.key(e, f, scale=(1, 1, z))
    c.lensa("tanya", f0, fj - 1, ((0.36, -0.5, 1.62), (0.68, 1.2, 1.5)), ((0.4, -0.25, 1.62), (0.69, 1.2, 1.52)), 28, 5.6)
    c.lensa("jus", fj, f1, ((BX + 0.12, -0.95, 1.72), (BX, 0.5, 1.6)), ((BX + 0.1, -0.7, 1.72), (BX, 0.5, 1.62)), 31, 5.6)

    # --- 2. Company for the oranges.
    f0, f1, fb = A(2), Z(2), K(2, "Biar")
    kg.taruh(c, N, f0, NEK, 26, fb - 1)
    kt.nol(N, f0)
    g.proud(N, f0 + 2, fb - 2)
    kt.MULUT.setdefault("Nek", []).append(("senyum", f0, f1))
    c.hold.setdefault("Nek", []).append((f0, f1))
    kg.taruh(c, N, fb, NEK, 42, f1)
    for k, f in enumerate(range(fb + 2, f1 - 2, 5)):  # pat, pat
        kg.lengan(N, "arm_r", [(f, (-124 if k % 2 else -108, 0, 6))])
        d.key(hd, f, rotation_euler=(0, R(26 if k % 2 else 38), 0))
    d.key(hd, f1, rotation_euler=(0, R(26), 0))
    kg.taruh(c, J, f0, JUAL, -34, f1)
    kt.nol(J, f0)
    c.lensa("senyum", f0, fb - 1, ((-0.42, -1.1, 1.62), (-0.66, 0.6, 1.5)), ((-0.46, -0.8, 1.62), (-0.67, 0.6, 1.52)), 30, 5.6)
    c.lensa("temenin", fb, f1, ((0.24, -1.85, 1.64), (-0.08, 0.7, 1.45)), ((0.18, -1.5, 1.64), (-0.08, 0.7, 1.47)), 30, 6)

    # --- 3. Last week she chose them one by one.
    f0, f1 = A(3), Z(3)
    kt.duduk(c, G, f0, MATI, -90, Z(4))
    kg.pergi(c, J, f0)
    ft, fb = rayu(c, N, "Nek", JM, 3, f0, f1)
    kt.senyum(c, N, "Nek", f0, ft - 1)
    c.lensa("milih", f0, ft - 1, ((0.35, -2.5, 1.65), (-0.22, 0.4, 1.3)), ((0.25, -2.2, 1.62), (-0.26, 0.4, 1.32)), 29, 6)
    c.lensa("ketok", ft, fb - 1, ((-0.25, -1.75, 1.45), (-0.5, 0.0, 1.36)), ((-0.28, -1.5, 1.45), (-0.5, 0.0, 1.37)), 31, 6)
    c.lensa("ngobrol", fb, f1, ((-0.32, -1.6, 1.42), (-0.46, 0.0, 1.38)), ((-0.33, -1.35, 1.4), (-0.45, 0.0, 1.38)), 32, 6)

    # --- 4. At home.
    f0, f1, fb, fy, fm = A(4), Z(4), K(4, "Busuk"), K(4, "Yang"), K(4, "mulut")
    kg.taruh(c, N, f0, (HX - 0.62, 1.12), 26, fy - 1)
    kt.nol(N, f0)
    kt.senyum(c, N, "Nek", f0, fb - 2)
    kg.kaget(c, N, "Nek", fb, fy - 1)
    di(PULANG, f0, (HX + 0.12, 0.55, 0.72))
    r = random.Random(5)
    for i in range(6):                               # they roll out
        e = d.empty(f"gelinding{i}", (0, 0, 0))
        jeruk(f"gelinding{i}.b", (0, 0, 0), 1.15, e, True, i)
        tj = (HX - 0.32 + 0.16 * i + r.uniform(-0.03, 0.03), 0.4 + 0.05 * (i % 2), 0.79)
        kg.tampil(c, e, [(fb - 1, fy - 1)])
        d.key(e, fb - 1, location=(HX + 0.12, 0.5, 1.2), rotation_euler=(0, 0, 0))
        d.key(e, fb + 4 + i, location=tj, rotation_euler=(0, R(200 * (1 if tj[0] > HX + 0.1 else -1)), 0))
    lalat(c, "lalat_rumah", (HX + 0.1, 0.45, 1.22), [(fb + 1, fy - 1)], 7, 0.34)
    kg.taruh(c, J, fy, JUAL, -16, f1)
    kt.nol(J, fy)
    kt.senyum(c, J, "Jual", fy, f1)
    for i in range(5):
        h = pk.heart(f"manis{i}", (0.3 + 0.2 * i, 0.9, 1.72 + 0.1 * (i % 2)), 1.0, (255, 120, 160))
        a, z = fy + 2 + 3 * i, h.location.z
        d.key(h, a, location=(h.location.x, h.location.y, z))
        d.key(h, f1, location=(h.location.x + 0.04, h.location.y, z + 0.35))
        kg.tampil(c, h, [(a, f1)])
    c.lensa("rumah", f0, fb - 1, ((HX + 0.25, -1.65, 1.5), (HX - 0.16, 0.8, 1.2)), ((HX + 0.18, -1.4, 1.5), (HX - 0.16, 0.8, 1.22)), 29, 6)
    c.lensa("busuk", fb, fy - 1, ((HX + 0.12, -1.25, 1.42), (HX - 0.08, 0.6, 1.08)), ((HX + 0.08, -0.95, 1.38), (HX - 0.06, 0.6, 1.06)), 30, 6)
    c.lensa("manis", fy, f1, ((0.42, -0.55, 1.62), (0.7, 1.2, 1.52)), ((0.48, -0.2, 1.62), (0.71, 1.2, 1.54)), 28, 5.6)

    # --- 5. Again, with a passenger.
    f0, f1, fp, fm, fy = A(5), Z(5), K(5, "Jeruknya"), K(5, "masuk"), K(5, "bayar")
    kg.taruh(c, N, f0, NEK, 42, Z(6))
    kt.nol(N, f0)
    kt.senyum(c, N, "Nek", f0, fy)
    kg.lengan(N, "arm_r", [(fp - 2, (0, 0, 0)), (fp + 3, (-116, 0, 6)), (fm + 8, (-116, 0, 6)), (fy - 1, (-40, 0, 0)), (fy + 4, (-86, 0, -6)),
                           (f1, (-86, 0, -6)), (f1 + 4, (0, 0, 0))])
    kg.taruh(c, J, f0, JUAL, -28, f1)
    kt.senyum(c, J, "Jual", f0, f1)
    di(KA, f0, (BX, BY, BZ))
    kt.duduk(c, G, f0, DALAM, -90)
    d.key(G["root"], fm + 2, location=DALAM)
    d.key(G["root"], fk + 3, location=(DALAM[0], DALAM[1], DALAM[2] - 0.5))        # under the fruit it goes
    kt.duduk(c, G, fk + 5, MATI, -90)
    for i in range(5):
        e = d.empty(f"lempar{i}", (0, 0, 0))
        jeruk(f"lempar{i}.b", (0, 0, 0), 1.2, e, i=i)
        a = fp + 2 + 4 * i
        kg.tampil(c, e, [(a, a + 9)])
        d.key(e, a, location=(0.55, 0.45, SZ + 0.35))
        d.key(e, a + 5, location=(0.28, 0.42, BZ + 1.02))
        d.key(e, a + 9, location=(BX + 0.09 * (i % 3 - 1), BY - 0.1, BZ + 0.56))
    U = [kt.uang("uang10", "10", (150, 110, 190), (0.46, 0.3, SZ + 0.3), 10), kt.uang("uang5", "5", (206, 150, 90), (0.62, 0.4, SZ + 0.33), -12)]
    for i, (u, tx) in enumerate(zip(U, (0.36, 0.5))):
        kg.tampil(c, u, [(fy + 2 * i, Z(5))])
        d.key(u, fy + 2 * i, location=(tx - 0.4, 0.1, SZ + 0.6), rotation_euler=(R(62), 0, R(-10 + 18 * i)))
        d.key(u, fy + 6 + 2 * i, location=(tx + 0.08, 0.3 - 0.02 * i, SZ + 0.21))
    c.lensa("ulang", f0, fm - 1, ((0.25, -1.9, 1.66), (0.02, 0.7, 1.42)), ((0.2, -1.6, 1.66), (0.02, 0.7, 1.44)), 30, 6)
    c.lensa("masuk", fm, fy - 1, ((BX + 0.16, -1.0, 1.72), (BX, 0.5, 1.5)), ((BX + 0.1, -0.8, 1.72), (BX, 0.5, 1.48)), 31, 6)
    c.lensa("bayar", fy, f1, ((0.4, -1.55, 1.75), (0.2, 0.6, 1.32)), ((0.34, -1.35, 1.72), (0.2, 0.6, 1.32)), 30, 7)

    # --- 6. Old habits.
    f0, f1, fu, fm = A(6), Z(6), K(6, "Udah"), K(6, "Makasih")
    TJ = (0.98, 1.16)
    kg.taruh(c, J, f0, TJ, -8)
    kt.nol(J, f0)
    d.key(J["root"], ftb, location=(TJ[0], TJ[1], 0), rotation_euler=(0, 0, R(-8)))
    d.key(J["root"], ftb + 7, location=(TJ[0], TJ[1], -1.05))
    for k, f in enumerate(range(ftb + 11, fsw - 6, 5)):      # only the hat, busy
        d.key(J["root"], f, location=(TJ[0] - (0.34 if k % 2 == 0 else 0.1), TJ[1], -0.62 if k % 2 == 0 else -0.8))
    d.key(J["root"], fsw - 5, location=(TJ[0], TJ[1], -1.05))
    d.key(J["root"], fsw + 1, location=(TJ[0], TJ[1], 0.04))
    d.key(J["root"], fsw + 4, location=(TJ[0], TJ[1], 0))
    d.key(J["root"], f1, location=(TJ[0], TJ[1], 0), rotation_euler=(0, 0, R(-8)))
    for arm, rz in (("arm_l", 10), ("arm_r", -10)):
        kg.lengan(J, arm, [(f0, (-84, 0, rz)), (ftb, (-84, 0, rz)), (fsw - 2, (-84, 0, rz)), (fm - 1, (-84, 0, rz)), (f1, (-70, 0, rz)), (f1 + 1, (0, 0, 0))])
    pegangan = (0.46, 0.66, SZ + 0.1)
    d.key(KA, f0, location=(BX, BY, BZ))
    d.key(KA, f0 + 1, location=(BX, BY, BZ))
    d.key(KA, ftb, location=pegangan)
    d.key(KA, ftb + 3, location=(0.46, 1.02, SZ + 0.08))
    d.key(KA, ftb + 8, location=(0.46, 1.02, -0.6))
    di(KB, fsw, (0.46, 1.02, SZ - 0.3))
    d.key(KB, fsw + 3, location=(0.46, 0.92, SZ + 0.14))
    d.key(KB, fsw + 7, location=pegangan)
    d.key(KB, fm - 2, location=pegangan)
    d.key(KB, fm + 4, location=(BX, BY, BZ))
    d.key(KB, f1, location=(BX, BY, BZ))
    kt.senyum(c, J, "Jual", fsw, f1)
    c.lensa("nunduk", f0, fu - 1, ((0.3, -1.95, 1.66), (0.3, 0.9, 1.36)), ((0.32, -1.7, 1.66), (0.32, 0.9, 1.36)), 29, 6)
    c.lensa("kebiasaan", fu, fsw - 1, ((0.66, -1.25, 1.55), (0.66, 0.9, 1.2)), ((0.66, -1.0, 1.55), (0.66, 0.9, 1.18)), 29, 6)
    c.lensa("makasih", fsw, f1, ((0.2, -1.95, 1.66), (0.2, 0.9, 1.4)), ((0.18, -1.7, 1.66), (0.18, 0.9, 1.42)), 29, 6)

    # --- 7. Light. Too light, and it does not say a word.
    f0, f1, fl, fn = A(7), Z(8), K(7, "Lho"), K(7, "Kok", 2)
    X, Y = -0.62, 0.3
    kg.taruh(c, N, f0, (X, Y), 12, f1)
    kg.taruh(c, J, f0, JUAL, -40, f1)
    kt.nol(J, f0)
    kt.senyum(c, J, "Jual", f0, Z(7))
    h = (X + 0.4, Y - 0.5)
    di(KB, f0, (h[0], h[1], 0.12))
    kg.lengan(N, "arm_r", [(f0, (-66, 0, 0)), (f0 + 5, (-66, 0, 0)), (f0 + 9, (-128, 0, 0)), (fl, (-96, 0, 0)), (fn, (-96, 0, 0)), (fn + 5, (-124, 0, -8)),
                           (f1, (-124, 0, -8)), (f1 + 1, (0, 0, 0))])
    d.key(KB, f0 + 5, location=(h[0], h[1], 0.1))
    d.key(KB, f0 + 9, location=(h[0], h[1], 0.52))
    d.key(KB, fl, location=(h[0], h[1], 0.3))
    for k, f in enumerate(range(fl + 3, fn, 5)):     # weighing it in one hand
        d.key(KB, f, location=(h[0], h[1], 0.3 + (0.14 if k % 2 == 0 else 0.0)))
    d.key(KB, fn + 5, location=(h[0] + 0.02, h[1] + 0.02, 0.5), rotation_euler=(0, 0, 0))
    for k, f in enumerate(range(fn + 8, Z(7), 3)):   # a shake, by the ear
        d.key(KB, f, location=(h[0] + (0.05 if k % 2 else -0.03), h[1] + 0.02, 0.5), rotation_euler=(0, R(6 if k % 2 else -6), 0))
    d.key(KB, Z(8), location=(h[0], h[1], 0.5), rotation_euler=(0, 0, 0))
    kg.kaget(c, N, "Nek", fl, Z(7), arms=False)
    c.lensa("angkat", f0, fl - 1, ((0.3, -2.6, 1.6), (-0.24, 0.4, 0.98)), ((0.22, -2.45, 1.6), (-0.26, 0.4, 1.02)), 29, 6)
    c.lensa("enteng", fl, fn - 1, ((-0.1, -2.3, 1.5), (-0.4, 0.1, 1.04)), ((-0.12, -2.1, 1.5), (-0.4, 0.1, 1.05)), 30, 6)
    c.lensa("ngeong", fn, Z(7), ((-0.2, -2.0, 1.5), (-0.42, 0.1, 1.15)), ((-0.22, -1.75, 1.5), (-0.42, 0.1, 1.17)), 31, 6)

    # --- 8. Something moves behind the cloth.
    f0, f1 = A(8), Z(8)
    ek = d.empty("ekor_intip", (0.82, 0.32, 0.08))
    pr, lr = ek, d.stripe_mat("ekor_loreng", (236, 150, 66), (196, 104, 36), 30.0, along="X", width=0.42)
    ruas = []
    for i in range(6):
        e = d.empty(f"ekor_intip{i}", (0.82, 0.32 - 0.08 * i, 0.08), pr)
        ob = d.ball(f"ekor_intip{i}.b", 0.052, (0.82, 0.28 - 0.08 * i, 0.08), (236, 150, 66), (1, 1.2, 1), e, line=0.005, seg=16)
        d.restyle(ob, lr)
        ruas.append(e)
        pr = e
    kg.tampil(c, ek, [(f0, K(9, "Taplaknya") - 1)])
    for k, f in enumerate(range(f0, K(9, "Taplaknya"), 7)):
        for i, e in enumerate(ruas[1:]):
            d.key(e, f, rotation_euler=(R(-13), 0, R((13 if k % 2 else -13) * (1 if i < 3 else -1))))
        d.key(TR, f, rotation_euler=(R(1.6 if k % 2 else -1.6), 0, 0))
    c.lensa("bawah", f0, f1, ((0.4, -2.3, 1.15), (0.66, 0.4, 0.5)), ((0.45, -1.35, 0.6), (0.76, 0.2, 0.12)), 29, 7)

    # --- 9. There it is, and it is not alone.
    f0, f1, fb, fk2, fd = A(9), Z(9), K(9, "Taplaknya"), K(9, "Kucingnya"), K(9, "bareng")
    kg.taruh(c, N, f0, (-0.5, 0.42), 34, f1)
    kg.kaget(c, N, "Nek", f0, fb - 1)
    kg.taruh(c, J, f0, JUAL, -30, f1)
    kg.kaget(c, J, "Jual", f0, fb - 1)
    kg.tampil(c, TR, [(1, fb + 7), (A(11), c.last)])
    d.key(TR, fb, rotation_euler=(0, 0, 0), scale=(1, 1, 1))
    d.key(TR, fb + 7, scale=(0.05, 1, 1))
    d.key(TR, A(11) - 1, scale=(0.05, 1, 1))
    d.key(TR, A(11), scale=(1, 1, 1))
    kt.duduk(c, G, fb, (0.63, 0.46, 0.02), -90, f1)
    for k, f in enumerate(range(fk2, f1 - 6, 12)):    # it licks its lips; blinks
        for e in G["eyes"]:
            d.key(e, f, scale=(1, 1, 1))
            d.key(e, f + 3, scale=(1, 1, 0.12))
            d.key(e, f + 6, scale=(1, 1, 1))
    d.key(hd, fk2 - 1, rotation_euler=(0, R(26), 0))
    d.key(hd, fk2 + 4, rotation_euler=(0, R(10), R(-14)))
    d.key(hd, f1, rotation_euler=(0, R(10), R(12)))
    c.lensa("meong", f0, fb - 1, ((0.12, -2.0, 1.62), (0.06, 0.8, 1.46)), ((0.1, -1.7, 1.62), (0.06, 0.8, 1.48)), 29, 6)
    c.lensa("taplak", fb, fk2 - 1, ((0.63, -2.2, 0.72), (0.63, 0.5, 0.46)), ((0.63, -1.9, 0.66), (0.63, 0.5, 0.44)), 29, 8)
    c.lensa("kucing", fk2, fd - 1, ((0.66, -1.15, 0.5), (0.63, 0.5, 0.42)), ((0.65, -0.95, 0.5), (0.63, 0.5, 0.43)), 30, 7)
    c.lensa("delapan", fd, f1, ((0.63, -1.5, 0.62), (0.63, 0.5, 0.4)), ((0.63, -1.85, 0.7), (0.63, 0.5, 0.42)), 29, 9)

    # --- 10. How the trick works.
    f0, f1, ft, fy = A(10), Z(10), K(10, "turun"), K(10, "Yang", 2)
    kt.duduk(c, G, f0, MATI, -90)
    kg.pergi(c, N, f0)
    kg.pergi(c, J, f0)
    di(PILIH, f0, (0.12, 0.42, SZ))
    d.key(PILIH, ft - 1, location=(0.12, 0.42, SZ))
    d.key(PILIH, ft + 4, location=(0.12, -0.02, SZ - 0.05))
    d.key(PILIH, ft + 12, location=(0.12, -0.02, 0.03))
    d.key(PILIH, ft + 18, location=(0.2, 0.36, 0.03))
    d.key(PILIH, f1, location=(0.2, 0.36, 0.03))
    di(PULANG, fy - 2, (0.96, 0.3, 0.03))
    d.key(PULANG, fy + 2, location=(0.96, -0.02, 0.05))
    d.key(PULANG, fy + 12, location=(0.96, -0.02, SZ + 0.12))
    d.key(PULANG, fy + 17, location=(0.8, 0.3, SZ + 0.02))
    d.key(PULANG, f1, location=(0.8, 0.3, SZ + 0.02))
    lalat(c, "lalat_kresek", (0.8, 0.2, SZ + 0.62), [(fy + 14, f1)], 5, 0.2)
    panah(c, "panah_hijau", -0.22, -0.02, 0.62, True, (70, 220, 110), [(ft - 2, fy - 3)])
    panah(c, "panah_merah2", 1.32, -0.02, 0.62, False, (255, 60, 50), [(fy, f1)])
    kg.tampil(c, P1, [(1, Z(9)), (A(11), c.last)])
    c.lensa("trik", f0, fy - 1, ((0.36, -2.35, 1.12), (0.4, 0.5, 0.66)), ((0.34, -2.1, 1.05), (0.38, 0.5, 0.56)), 28, 9)
    c.lensa("trik2", fy, f1, ((0.72, -2.2, 1.12), (0.7, 0.5, 0.64)), ((0.74, -1.95, 1.2), (0.74, 0.5, 0.78)), 28, 9)

    # --- 11. Everyone wants their oranges back.
    f0, f1, fi, fl = A(11), Z(11), K(11, "Itu"), K(11, "Itu", 2)
    antre = (("W2", -0.74, 0.5, 58), ("W1", -1.5, 0.42, 56), ("W4", -1.12, 1.3, 46), ("W3", -0.4, 1.5, 34))
    for i, (nm, x, yy, a) in enumerate(antre):
        P = O[nm]
        kg.taruh(c, P, f0, (x - 0.6, yy - 0.1), a)
        d.key(P["root"], f0 + 1, location=(x - 0.6, yy - 0.1, 0))
        d.key(P["root"], f0 + 9 + i, location=(x, yy, 0))
        d.key(P["root"], f1, location=(x, yy, 0), rotation_euler=(0, 0, R(a)))
        kg.marah(c, P, nm, f0, f1)
        kg.teriak(P, f0, f1, i + 3, up=(-152, 0, 0), amp=16)
        kt.kresek(c, nm, [(fi if nm == "W2" else f0 + 14, f1)], -1, (MERAH, (70, 130, 214), (40, 42, 50), (250, 200, 80))[i])
    with kt.lurus(O["W3"]):                          # one of them has been waiting a while
        ht = kg.tangan("W3", 1)
        e = d.empty("lebaran", tuple(ht), O["W3"]["arm_r"])
        jeruk("lebaran.b", (ht.x + 0.1, ht.y - 0.18, ht.z - 0.14), 2.6, e, True, 1)
        for k in range(14):                          # mouldy all the way round: the arm turns it
            a, b = k * 2.4, -0.9 + 0.138 * k
            q = 0.178
            d.ball(f"lebaran.bulu{k}", 0.045, (ht.x + 0.1 + q * math.cos(a) * math.cos(b), ht.y - 0.18 + q * math.sin(a) * math.cos(b),
                   ht.z - 0.14 + 0.78 * q * math.sin(b)), (156, 184, 146), rough=1, line=0.003, seg=12, parent=e)
        kg.tampil(c, e, [(f0, f1)])
    kg.taruh(c, J, f0, (0.86, 1.36), -44, f1)
    kg.kaget(c, J, "Jual", f0, f1)
    lalat(c, "lalat_lebaran", (0.0, 1.0, 1.74), [(fl, f1)], 5, 0.2)
    c.lensa("nyerbu", f0, fi - 1, ((0.5, -2.9, 1.75), (-0.42, 0.8, 1.42)), ((0.4, -2.6, 1.75), (-0.44, 0.8, 1.44)), 27, 8)
    c.lensa("jerukku", fi, fl - 1, ((0.35, -1.35, 1.75), (-0.74, 0.6, 1.55)), ((0.25, -1.15, 1.75), (-0.75, 0.6, 1.56)), 29, 7)
    c.lensa("lebaran", fl, f1, ((0.3, -1.0, 1.85), (-0.38, 1.4, 1.7)), ((0.22, -0.7, 1.85), (-0.39, 1.4, 1.72)), 29, 6)

    # --- 12. His turn to choose, one by one.
    f0, f1, fs = A(12), Z(12), K(12, "Satusatu")
    kg.pergi(c, N, f0)
    for i, (nm, x, yy, a) in enumerate((("W2", -1.3, 1.45, 34), ("W3", -0.88, 1.95, 22), ("W4", -0.28, 1.7, 6), ("W1", 0.3, 2.1, -10))):
        P = O[nm]
        kg.taruh(c, P, f0, (x, yy), a, f1)
        g.frown(P, f0 + 2, f1 - 3)
        for arm, s in (("arm_l", -1), ("arm_r", 1)):  # folded arms
            kg.lengan(P, arm, [(f0, (-62, 0, -38 * s)), (f1, (-62, 0, -38 * s)), (f1 + 1, (0, 0, 0))])
    ft, fb = rayu(c, J, "Jual", JM, 12, f0, f1)
    kt.keringat(c, J, "Jual", f0, f1)
    c.lensa("disuruh", f0, ft - 1, ((0.45, -2.6, 1.75), (-0.42, 0.8, 1.4)), ((0.32, -2.25, 1.72), (-0.44, 0.8, 1.42)), 28, 8)
    c.lensa("ketok2", ft, fb - 1, ((-0.25, -1.75, 1.45), (-0.5, 0.0, 1.36)), ((-0.28, -1.5, 1.45), (-0.5, 0.0, 1.37)), 31, 6)
    c.lensa("ngobrol2", fb, f1, ((-0.32, -1.6, 1.42), (-0.46, 0.0, 1.38)), ((-0.33, -1.35, 1.4), (-0.45, 0.0, 1.38)), 32, 6)
    del fs

    # --- 13. Nothing to hide.
    f0, f1 = A(13), Z(13)
    for nm in ("W1", "W2", "W3", "W4"):
        kg.pergi(c, O[nm], f0)
    kg.taruh(c, J, f0, (0.62, 1.2), -4, f1)
    kt.nol(J, f0)
    kt.senyum(c, J, "Jual", f0, f1)
    for i in range(3):
        b, _ = kantong(f"bening{i}", 0.95, (240, 246, 250), bening=True)
        b.location = (-0.1 + 0.36 * i, 0.4, SZ)
        kg.tampil(c, b, [(f0, f1)])
    c.lensa("bening", f0, f1, ((0.42, -1.7, 1.6), (0.4, 0.8, 1.22)), ((0.38, -1.4, 1.55), (0.36, 0.8, 1.2)), 29, 7)

    # --- 14. The expert is back.
    f0, fo = A(14), K(14, "Oh")
    kg.taruh(c, J, f0, JUAL, -24, loop - 1)
    kt.nol(J, f0)
    kg.lengan(J, "arm_r", [(f0, (0, 0, 0)), (f0 + 5, (-86, 0, 16)), (fo - 1, (-86, 0, 16)), (fo, (0, 0, 0))])
    d.talk(J, f0 + 2, fo - 3, c.fps, 1.1)
    kg.taruh(c, N, f0, NEK, 20, loop - 1)
    kt.nol(N, f0)
    g.proud(N, fo + 1, loop - 1)
    kt.MULUT.setdefault("Nek", []).append(("senyum", fo, loop - 1))
    c.hold.setdefault("Nek", []).append((fo, loop))
    c.lensa("lagi", f0, fo - 1, ((0.42, -0.55, 1.62), (0.68, 1.2, 1.5)), ((0.46, -0.3, 1.62), (0.69, 1.2, 1.52)), 28, 5.6)
    c.lensa("oh", fo, loop - 1, ((-0.45, -0.85, 1.6), (-0.66, 0.6, 1.52)), ((-0.47, -0.65, 1.6), (-0.67, 0.6, 1.53)), 31, 5.6)
    panggung_awal(c, loop, c.last)
    di(KA, loop, (BX, BY, BZ))
    r_, akhir = G["root"], c.last
    d.key(hd, loop - 1, rotation_euler=(0, R(26), 0))
    d.key(r_, loop - 1, location=MATI, rotation_euler=(0, 0, R(-90)))
    d.key(r_, loop, location=(BX - 0.42, BY - 0.3, BZ - 0.1), rotation_euler=(0, 0, R(-60)))
    d.key(r_, (loop + akhir) // 2, location=(BX - 0.1, BY - 0.08, BZ + 0.72), rotation_euler=(0, 0, R(-80)))
    d.key(r_, akhir - 4, location=(DALAM[0], DALAM[1], DALAM[2] - 0.08), rotation_euler=(0, 0, R(-90)))
    d.key(r_, akhir, location=DALAM, rotation_euler=(0, 0, R(-90)))
    c.lensa("kembali", loop, c.last, ((-0.14, -2.3, 1.6), (-0.07, 0.6, 1.42)), AWAL, 30, 5.6)
    kt.pasang_mulut(c)
