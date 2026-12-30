"""Kok Gitu? #1: a whole kampung fears owls, and Mbah Darmo builds them a house.

Cast: Mbah (Mbah Darmo), Rt (Pak RT), W1 caping, W2 kerudung, W3 peci, W4 sanggul, and Si Serak, a barn owl.
Stage: the owl box stands on a pole at (0, 1.3), its hole toward the camera; the crowd stands behind the pole.
"""
import math
import random

import bpy

import benda3d
import dunia as d
import gerak as g
import kokgitu3d as kg
import parodi3d as pd
import pustaka as pk

R = math.radians
KX, KY, KZ = 0.0, 1.3, 2.66          # the box centre
MUKA = KY - 0.34                     # y of its front face
TANGGA = (-0.74, 0.86, 1.12)         # where someone stands on the ladder
WARGA = {"W1": (1.28, 3.0), "W2": (-0.42, 3.15), "W3": (-1.3, 2.9), "W4": (0.46, 3.3)}
# the first and the last picture are this one shot
AWAL = ((-0.22, -1.62, 2.4), (-0.24, 1.0, 2.6))


def kotak(name, x, y, z, papan=True):
    """The nest box: plank walls, a round-cornered dark hole, a tin roof, a little landing board, and a sign."""
    rt = d.empty(name, (x, y, z))
    kayu, tua = (206, 160, 100), (168, 122, 72)
    d.box(name + ".belakang", (0.84, 0.05, 0.74), (x, y + 0.31, z), tua, rt, bevel=0.01)
    d.box(name + ".alas", (0.84, 0.66, 0.05), (x, y, z - 0.36), tua, rt, bevel=0.01)
    for s in (-1, 1):
        d.box(f"{name}.sisi{s}", (0.05, 0.66, 0.74), (x + 0.4 * s, y, z), kayu, rt, bevel=0.01)
        d.box(f"{name}.depan{s}", (0.13, 0.05, 0.74), (x + 0.355 * s, y - 0.32, z), kayu, rt, bevel=0.01)
    d.box(name + ".depan_atas", (0.84, 0.05, 0.12), (x, y - 0.325, z + 0.31), kayu, rt, bevel=0.01)
    d.box(name + ".depan_bawah", (0.84, 0.05, 0.1), (x, y - 0.325, z - 0.32), kayu, rt, bevel=0.01)
    gelap = d.box(name + ".dalam", (0.74, 0.02, 0.64), (x, y + 0.27, z), (22, 14, 14), rt, bevel=0, line=0)
    gelap.visible_shadow = False
    for s, a in ((-1, -26), (1, 26)):
        atap = d.box(f"{name}.atap{s}", (0.62, 0.86, 0.05), (x + 0.25 * s, y - 0.03, z + 0.5), (196, 72, 54), rt,
                     bevel=0.012, rot=(0, R(a), 0))
        d.restyle(atap, d.stripe_mat("atap_kotak", (196, 72, 54), (158, 52, 42), 9.0, along="Y", width=0.2))
    d.box(name + ".teras", (0.66, 0.2, 0.04), (x, y - 0.43, z - 0.36), tua, rt, bevel=0.01, line=0.006)
    if papan:                                        # the sign hangs under the box, clear of the bird's face
        for s_ in (-1, 1):
            d.cyl(f"{name}.tali{s_}", 0.008, 0.12, (x + 0.2 * s_, y - 0.46, z - 0.42), (120, 90, 56), rt, verts=8, line=0)
        d.box(name + ".papan", (0.62, 0.035, 0.24), (x, y - 0.46, z - 0.56), (250, 240, 214), rt, bevel=0.012, line=0.007,
              rot=(0, R(-4), 0))
        t = pk.text(name + ".tulisan", "KOS", (x, y - 0.49, z - 0.565), 0.21, (190, 40, 40), emit=0.3,
                    rot=(R(90), R(-4), 0))
        d.keep(t, rt)
    return rt


def serak(name, s=1.0):
    """A barn owl (serak jawa): a white heart face, big dark eyes, golden back. Built around its own origin
    (between its feet), about 0.62 tall. Joints: root, head, wing_l, wing_r, beak, eyes."""
    B = {}
    rt = B["root"] = d.empty(name)
    emas, putih, paruh = (222, 158, 74), (250, 244, 232), (244, 190, 90)
    d.ball(name + ".badan", 0.2, (0, 0.02, 0.22), emas, (1.0, 0.85, 1.2), rt, rough=0.85)
    d.ball(name + ".dada", 0.165, (0, -0.06, 0.2), putih, (1.0, 0.75, 1.2), rt, rough=0.9, line=0)
    r = random.Random(4)
    for i in range(9):
        d.ball(f"{name}.bintik{i}", 0.012, (r.uniform(-0.1, 0.1), -0.185 + abs(i - 4) * 0.004, r.uniform(0.1, 0.3)),
               (150, 100, 60), (1, 0.4, 1.3), rt, line=0, seg=8)
    for s_, k in ((-1, "wing_l"), (1, "wing_r")):
        w = B[k] = d.empty(f"{name}.bahu{s_}", (0.17 * s_, 0.02, 0.34), rt)
        d.ball(f"{name}.sayap{s_}", 0.17, (0.2 * s_, 0.03, 0.2), (196, 130, 58), (0.36, 0.85, 1.15), w, rough=0.85,
               line=0.009)
    for s_ in (-1, 1):
        for t in (-1, 0, 1):
            d.ball(f"{name}.cakar{s_}{t}", 0.024, (0.08 * s_ + 0.03 * t, -0.1, 0.015), paruh, (0.8, 1.6, 0.7), rt,
                   line=0.003, seg=10)
    hd = B["head"] = d.empty(name + ".leher", (0, 0, 0.42), rt)
    d.ball(name + ".kepala", 0.215, (0, 0.02, 0.56), emas, (1.08, 0.86, 0.95), hd, rough=0.85, seg=40)
    m = d.mat(name + ".wajah", putih, 0.9, emit=0.12)
    for s_ in (-1, 1):                              # two tilted discs make the heart
        ob = d.ball(f"{name}.wajah{s_}", 0.15, (0.078 * s_, -0.105, 0.57), putih, (0.86, 0.5, 1.14), hd, rough=0.9,
                    line=0.008, rot=(0, R(24 * s_), 0))
        d.restyle(ob, m)
    dagu = d.ball(name + ".dagu", 0.1, (0, -0.115, 0.485), putih, (1.0, 0.5, 1.0), hd, rough=0.9, line=0)
    d.restyle(dagu, m)
    B["eyes"], B["biji"] = [], []
    for s_ in (-1, 1):
        e = d.empty(f"{name}.mata{s_}", (0.082 * s_, -0.17, 0.585), hd)
        d.ball(f"{name}.bola{s_}", 0.062, (0.082 * s_, -0.17, 0.585), (28, 18, 18), (1, 0.55, 1.1), e, rough=0.08,
               line=0)
        for k, (ox, oz, rr) in enumerate(((0.02, 0.026, 0.02), (-0.018, -0.02, 0.009))):
            gl = d.ball(f"{name}.kilau{s_}{k}", rr, (0.082 * s_ + ox, -0.207, 0.585 + oz), (255, 255, 255), (1, 0.5, 1),
                        e, line=0, seg=10)
            gl.data.materials[0] = pd._glow_mat("kilau_serak", (255, 255, 255), 2.5)
        B["eyes"].append(e)
    bk = B["beak"] = d.empty(name + ".paruhg", (0, -0.19, 0.53), hd)
    d.cyl(name + ".paruh", 0.034, 0.1, (0, -0.2, 0.5), paruh, bk, rot=(R(196), 0, 0), r2=0.004, verts=16, line=0.004)
    mu = B["mouth"] = d.ball(name + ".mulut", 0.05, (0, -0.172, 0.455), (120, 30, 40), (0.8, 0.5, 0.9), hd, line=0.004)
    B["mouth_full"] = tuple(mu.scale)
    d.key(mu, 0, scale=(0, 0, 0))
    rt.scale = (s, s, s)
    return B


def kedip(B, frames):
    for f in frames:
        for e in B["eyes"]:
            d.key(e, f - 2, scale=(1, 1, 1))
            d.key(e, f, scale=(1, 1, 0.08))
            d.key(e, f + 2, scale=(1, 1, 1))


def melotot(B, f0, f1, k=1.3):
    for e in B["eyes"]:
        d.key(e, f0 - 1, scale=(1, 1, 1))
        d.key(e, f0 + 2, scale=(k, 1, k))
        d.key(e, f1 - 2, scale=(k, 1, k))
        d.key(e, f1, scale=(1, 1, 1))


def noleh(B, keys):
    for f, (rx, ry, rz) in keys:
        d.key(B["head"], f, rotation_euler=(R(rx), R(ry), R(rz)))


def jerit(B, f0, f1):
    """A screech: beak wide, eyes wide, wings half open."""
    mu, full = B["mouth"], B["mouth_full"]
    d.key(mu, f0 - 1, scale=(0, 0, 0))
    f = f0 + 2
    while f < f1 - 2:
        d.key(mu, f, scale=tuple(v * (1.5 if (f - f0) % 6 < 3 else 1.15) for v in full))
        f += 3
    d.key(mu, f1, scale=(0, 0, 0))
    melotot(B, f0, f1, 1.35)
    sayap(B, [(f0 - 1, 0), (f0 + 3, 62), (f1 - 3, 58), (f1, 0)])


def sayap(B, keys):
    for f, a in keys:
        d.key(B["wing_l"], f, rotation_euler=(0, R(a), 0))
        d.key(B["wing_r"], f, rotation_euler=(0, R(-a), 0))


def pindah(B, f, loc, rz=0.0, keras=True):
    r_ = B["root"]
    if keras and f > 1:
        d.key(r_, f - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
    d.key(r_, f, location=loc, rotation_euler=(0, 0, R(rz)))


SARANG = (KX + 0.02, KY - 0.2, KZ - 0.33)      # in the hole, peeking out
TERAS = (KX, KY - 0.42, KZ - 0.33)              # on the landing board


def memaku(c, P, nm, f0, f1):
    """Cheerful hammering on the box."""
    f, i = f0, 0
    while f <= f1:
        kg.lengan(P, "arm_r", [(f, (-128, 0, 34)), (f + 4, (-84, 0, 34))])
        f += 9
        i += 1
    kg.lengan(P, "arm_l", [(f0, (-96, 0, 38)), (f1, (-96, 0, 38))])
    kg.senyum(c, P, nm, f0, f1)


def lengan_nol(P, f):
    for k in ("arm_l", "arm_r"):
        d.key(P[k], f, rotation_euler=(0, 0, 0))


def panggung_awal(c, f0, f1, B):
    """Everything the opening picture needs, from f0 on: used for the first shot and for the last one."""
    O = c.orang
    kg.taruh(c, O["Mbah"], f0, TANGGA, 20, f1)
    memaku(c, O["Mbah"], "Mbah", f0, f1)
    for i, (nm, (x, y)) in enumerate(WARGA.items()):
        kg.taruh(c, O[nm], f0, (x, y), -6 * x, f1)
        kg.teriak(O[nm], f0, f1, i, up=(-158, 0, 0))
        kg.marah(c, O[nm], nm, f0, f1)
    kg.pergi(c, O["Rt"], f0)
    pindah(B, f0, SARANG)


def tulang(c, f0, f1):
    """Rat bones: a heap that grows under the box, a few that tumble out of the hole, little skulls on top."""
    r = random.Random(12)
    m = d.mat("tulang", (244, 238, 218), 0.7, emit=0.05)
    boxes = []
    for i in range(130):
        a, q = r.uniform(0, 6.28), r.random() ** 0.6
        rr = 0.62 * q
        h = 0.34 * (1 - q) + 0.02
        boxes.append(((math.cos(a) * rr, math.sin(a) * rr * 0.7, h * r.uniform(0.4, 1.0)), (0.2, 0.034, 0.034),
                      r.uniform(0, 3.1)))
    heap = pd._boxes_mesh("tumpukan", boxes, m)
    heap.visible_shadow = True
    root = d.empty("tulang_akar", (0.0, 0.0, 0.0))
    heap.parent = root
    for i in range(5):
        a = 0.6 + i * 1.2
        x, y, z = math.cos(a) * 0.3, math.sin(a) * 0.18 - 0.12, 0.2 + 0.05 * (i % 2)
        d.ball(f"tengkorak{i}", 0.085, (x, y, z), (246, 240, 222), (1.0, 1.15, 0.85), root, rough=0.7, line=0.005,
               seg=16)
        for s in (-1, 1):
            d.ball(f"tengkorak{i}.mata{s}", 0.024, (x + 0.032 * s, y - 0.085, z + 0.015), (30, 20, 20), (1, 0.5, 1),
                   root, line=0, seg=8)
    root.location = (0.12, 0.42, 0)
    d.key(root, 0, scale=(0, 0, 0))
    d.key(root, f0 + 5, scale=(0.05, 0.05, 0.05))
    d.key(root, f0 + 26, scale=(1.1, 1.1, 1.15))
    d.key(root, f1, scale=(1.1, 1.1, 1.15))
    d.key(root, f1 + 1, scale=(0, 0, 0))
    for i in range(26):
        b = d.cyl(f"jatuh{i}", 0.022, 0.2, (0, 0, 0), (246, 240, 222), verts=8, line=0.004, bevel=0.006)
        a = f0 + int(i * 0.9)
        x0, x1, y1 = r.uniform(-0.2, 0.2), r.uniform(-0.5, 0.6), r.uniform(0.0, 0.7)
        d.key(b, 0, scale=(0, 0, 0), location=(x0, MUKA - 0.1, KZ - 0.2))
        d.key(b, a - 1, scale=(0, 0, 0))
        d.key(b, a, scale=(1, 1, 1), location=(x0, MUKA - 0.1, KZ - 0.2), rotation_euler=(r.uniform(0, 3), 0, 0))
        d.key(b, a + 9, location=((x0 + x1) / 2, (MUKA + y1) / 2, 1.3), rotation_euler=(r.uniform(3, 6), 2, 1))
        d.key(b, a + 15, location=(x1, y1, 0.1), scale=(1, 1, 1), rotation_euler=(r.uniform(6, 9), 3, 2))
        d.key(b, f1, scale=(1, 1, 1))
        d.key(b, f1 + 1, scale=(0, 0, 0))


def build(c):
    kg.desa(c)
    K, A, Z = c.kata, c.awal, c.akhir
    d.cyl("tiang", 0.075, 2.32, (KX, KY + 0.05, 1.16), (150, 110, 66), verts=20, line=0.008)
    kotak("kotak", KX, KY, KZ)
    # the ladder leans on the box's left side
    tg = d.empty("tangga", (0, 0, 0))
    for s in (-1, 1):
        d.cyl(f"tangga.rel{s}", 0.032, 2.55, (TANGGA[0] + 0.2 * s, 1.08, 1.24), (214, 178, 104), tg, rot=(R(-9), 0, 0),
              verts=12, line=0.005)
    for i in range(7):
        z = 0.24 + i * 0.33
        d.cyl(f"tangga.anak{i}", 0.024, 0.42, (TANGGA[0], 0.92 + z * 0.158, z), (196, 158, 86), tg, rot=(0, R(90), 0),
              verts=10, line=0.004)
    for i, (nm, rupa) in enumerate((("Mbah", "mbah_tani"), ("Rt", "pak_rt"), ("W1", "caping"), ("W2", "kerudung"),
                                    ("W3", "peci"), ("W4", "sanggul"))):
        kg.orang(c, nm, rupa, i * 0.9)
    O = c.orang
    B = serak("Serak", 1.12)
    c.F2 = 0
    loop = K(10, "Di")

    # who carries what, when
    malam_marah = [(1, Z(1)), (loop, c.last)]
    for nm in ("W1", "W3", "W4"):
        kg.obor(c, nm, malam_marah)
    kg.palu(c, "Mbah", malam_marah)
    kg.linggis(c, "Rt", [(A(4), Z(4))])
    for nm in ("Rt", "W1", "W2", "W3", "W4"):
        kg.papan(c, nm, [(A(9), Z(9))])
    api = d.point((0.1, 2.5, 2.3), energy=0, col=(255, 150, 70), radius=0.4, name="cahaya_obor")
    for f, e in ((1, 190), (A(2), 60), (A(8), 0), (A(10), 60), (loop, 190)):
        api.data.energy = e
        api.data.keyframe_insert("energy", frame=f)
    lampu = d.point((0.55, -0.7, 3.2), energy=0, col=(255, 224, 180), radius=0.35, name="cahaya_kotak")
    for f, e in ((1, 95), (A(8), 0), (A(10), 95)):
        lampu.data.energy = e
        lampu.data.keyframe_insert("energy", frame=f)
    kg.suasana(c, [("malam", 1), ("siang", A(8)), ("malam", A(10))])
    kg.tampil(c, c.padi["muda", -1], [(1, A(8) - 1), (A(10), c.last)])
    kg.tampil(c, c.padi["muda", 1], [(1, A(8) - 1), (A(10), c.last)])
    kg.tampil(c, c.padi["panen", -1], [(A(8), A(10) - 1)])
    kg.tampil(c, c.padi["rusak", 1], [(A(8), A(10) - 1)])

    # --- 0. The odd thing, already happening: an old man hammers a house for the bird everyone fears.
    f0, f1, fm = 1, Z(0), K(0, "Mbah")
    panggung_awal(c, f0, f1, B)
    c.lensa("buka", f0, fm - 1, AWAL, ((-0.2, -1.32, 2.44), (-0.2, 1.0, 2.62)), 30, 5.6)
    noleh(B, [(1, (0, 0, 0)), (12, (0, 0, 0)), (17, (0, 28, 0)), (fm - 4, (0, 28, 0)), (fm + 2, (0, 0, 0)),
              (K(0, "bikinin"), (0, 0, 24)), (K(0, "rumah"), (0, 0, 24)), (K(0, "rumah") + 4, (0, -20, 0)), (f1, (0, 0, 0))])
    melotot(B, 4, fm - 2, 1.22)
    c.lensa("buka_lebar", fm, f1, ((1.75, -3.5, 1.05), (-0.1, 1.5, 1.75)), ((1.2, -3.2, 1.15), (-0.1, 1.5, 1.85)), 28)

    # --- 1. The angry crowd, the screech, and the man who takes it personally.
    f0, f1, fb, fd = A(1), Z(1), K(1, "bunyi"), K(1, "besok")
    for i, (nm, (x, y)) in enumerate(WARGA.items()):
        kg.taruh(c, O[nm], f0, (x, y), 22 - 8 * i if nm != "W1" else 4, f1)
        kg.teriak(O[nm], f0, (fb if nm != "W1" else fd) - 1, i + 7, up=(-150, 0, 0), amp=20)
        kg.marah(c, O[nm], nm, f0, fb - 1)
    kg.taruh(c, O["Mbah"], f0, TANGGA, 20, f1)
    memaku(c, O["Mbah"], "Mbah", f0, fb)
    fo = K(1, "Kata")
    c.lensa("warga", f0, fo - 1, ((1.5, 0.35, 1.45), (-0.6, 3.0, 1.55)), ((1.25, 0.6, 1.5), (-0.6, 3.0, 1.55)), 26)
    c.lensa("gosip", fo, fb - 1, ((0.35, 1.1, 1.72), (-0.42, 3.1, 1.66)), ((0.2, 1.4, 1.72), (-0.42, 3.1, 1.68)), 30, 5.6)
    pindah(B, fb, TERAS)
    noleh(B, [(fb, (-10, 0, 0)), (fb + 4, (-18, 0, 0)), (fd - 1, (-14, 0, 0))])
    jerit(B, fb, fd - 1)
    c.lensa("jerit", fb, fd - 1, ((0.1, -1.0, 2.62), (0, 0.9, 2.72)), ((0.06, -0.55, 2.7), (0, 0.9, 2.76)), 32, 5.6)
    W = O["W1"]                                     # "tomorrow somebody dies": he looks up, sways and topples
    kg.kaget(c, W, "W1", fd, K(1, "meninggal") + 2)
    r_ = W["root"]
    ft = K(1, "meninggal") + 3
    d.key(r_, ft, rotation_euler=(0, 0, R(4)))
    d.key(r_, ft + 9, rotation_euler=(R(-84), 0, R(4)), location=(1.28, 3.1, 0.2))
    d.key(r_, f1, rotation_euler=(R(-84), 0, R(4)), location=(1.28, 3.1, 0.2))
    kg.lengan(W, "arm_l", [(ft, (0, 0, 0)), (ft + 8, (0, 70, 0)), (f1, (0, 70, 0)), (f1 + 1, (0, 0, 0))])
    for nm in ("W2", "W3", "W4"):
        kg.lengan(O[nm], "arm_r", [(fd, (-150, 0, 0)), (f1, (-150, 0, 0))])
        kg.kaget(c, O[nm], nm, ft + 4, f1, arms=False)
    c.lensa("pingsan", fd, f1, ((1.15, 0.0, 1.55), (0.95, 3.0, 1.35)), ((1.15, -0.25, 1.5), (0.95, 3.0, 1.05)), 30)

    # --- 2. Mbah only smiles; behind him the bird turns its head all the way round.
    f0, f1 = A(2), Z(2)
    for nm in WARGA:
        lengan_nol(O[nm], f0)
        kg.pergi(c, O[nm], f0)
    kg.taruh(c, O["Mbah"], f0, (-0.78, 0.0), 10, f1)
    lengan_nol(O["Mbah"], f0)
    g.proud(O["Mbah"], f0 + 2, f1 - 6)
    c.hold.setdefault("Mbah", []).append((f0, f1))
    d.talk(O["Mbah"], K(2, "tunggu"), f1 - 4, c.fps, 0.8)
    pindah(B, f0, SARANG)
    fs = K(2, "Katanya")
    noleh(B, [(f0, (0, 0, 0)), (fs, (0, 0, 0)), (fs + 9, (0, 0, 120)), (fs + 18, (0, 0, 240)), (fs + 27, (0, 0, 360)),
              (f1, (0, 0, 360))])
    fp = K(2, "sampai")
    c.lensa("senyum", f0, fs - 1, ((-0.1, -2.7, 1.5), (-0.46, 0.6, 1.95)), ((-0.2, -2.4, 1.55), (-0.47, 0.6, 1.98)), 30)
    c.lensa("putar", fs, fp - 1, ((0.12, -1.0, 2.72), (0.02, 1.0, 2.78)), ((0.08, -0.7, 2.75), (0.02, 1.0, 2.82)), 31, 5.6)
    c.lensa("panen_nanti", fp, f1, ((-0.45, -2.0, 1.55), (-0.68, 0.0, 1.62)), ((-0.5, -1.75, 1.58), (-0.7, 0.0, 1.62)), 31, 5.6)

    # --- 3. Night after night they throw things; the bird keeps them.
    f0, fk, fz, f1 = A(3), K(3, "Malam", 2), K(3, "Burungnya"), Z(3)
    kg.pergi(c, O["Mbah"], f0)
    noleh(B, [(f0 - 1, (0, 0, 360)), (f0, (0, 0, 0))])
    HEAD = (KX + 0.02, KY - 0.18, KZ + 0.55)
    for nm, a, kena, benda in (("sandal", f0, K(3, "sandal"), _sandal), ("panci", fk, K(3, "panci"), _panci)):
        rt = benda("lempar_" + nm)
        s = 1 if nm == "sandal" else -1
        p0, p1 = (1.7 * s, -1.0, 2.0), (0.1 * s, MUKA - 0.12, KZ + 0.05)
        for k in range(7):
            u = k / 6
            p = pk.bez(p0, (0.9 * s, 0.2, 3.6), p1, u)
            d.key(rt, kena - 10 + round(10 * u), location=tuple(p), rotation_euler=(R(400 * u), 0, R(200 * u)))
        d.key(rt, kena + 7, location=(-0.3 * s, MUKA - 0.5, KZ - 0.7), rotation_euler=(R(520), 0, R(260)))
        kg.tampil(c, rt, [(kena - 10, kena + 7)])
        # duck, then pop back up
        sar = SARANG
        for f, q in ((kena - 4, 1), (kena, 0.5), (kena + 9, 0.5), (kena + 13, 1.1), (kena + 16, 1)):
            d.key(B["root"], f, location=sar, scale=(1.12 * (1.5 - 0.5 * q), 1.12, 1.12 * q))
        kot = bpy.data.objects["kotak"]
        for j, a_ in enumerate((0, 5, -4, 3, -2, 0)):
            d.key(kot, kena + j * 2, rotation_euler=(0, R(a_ * s), 0))
    topi = _panci("topi_panci", helm=True)
    topi.location = (SARANG[0], SARANG[1] + 0.02, SARANG[2] + 0.79)
    d.keep(topi, B["head"])
    kg.tampil(c, topi, [(K(3, "panci") + 8, f1), (K(7, "Lembur"), Z(7))])
    kedip(B, [K(3, "sandal") + 19, fz + 6, K(3, "betah") + 8])
    c.lensa("malam1", f0, fk - 1, ((0.5, -1.55, 2.5), (0, 1.0, 2.66)), ((0.42, -1.4, 2.5), (0, 1.0, 2.68)), 31)
    c.lensa("malam2", fk, fz - 1, ((-0.7, -1.4, 2.35), (0, 1.0, 2.68)), ((-0.6, -1.25, 2.4), (0, 1.0, 2.7)), 31)
    c.lensa("betah", fz, f1, ((0.05, -1.05, 2.72), (0.01, 1.0, 2.8)), ((0.03, -0.45, 2.78), (0.01, 1.0, 2.84)), 32, 5.6)
    fg = K(3, "betah")
    noleh(B, [(fz, (0, 0, 0)), (fg, (0, 0, 0)), (fg + 4, (0, 26, 0)), (f1, (0, 26, 0))])

    # --- 4. Pak RT climbs up himself, and opens the door.
    f0, f1, fo, fdan = A(4), Z(4), K(4, "Dia"), K(4, "dan")
    T = O["Rt"]
    pindah(B, f0, (0, -60, 0))                      # only the dark hole to look at
    noleh(B, [(f0, (0, 0, 0))])
    r_ = T["root"]
    kg.taruh(c, T, f0, (TANGGA[0], TANGGA[1], 0.1), 62)
    n = 6
    for k in range(n + 1):
        f = f0 + round((fo - 4 - f0) * k / n)
        d.key(r_, f, location=(TANGGA[0], TANGGA[1], 0.1 + (TANGGA[2] - 0.1) * k / n))
        q = 1 if k % 2 else -1
        for key_, a_ in (("leg_l", -40 * (q > 0)), ("leg_r", -40 * (q < 0))):
            d.key(T[key_], f, rotation_euler=(R(a_), 0, 0))
        kg.lengan(T, "arm_l", [(f, (-150 + 26 * q, 0, 0))])
        kg.lengan(T, "arm_r", [(f, (-46, 0, 10))])
    for k in ("leg_l", "leg_r"):
        d.key(T[k], fo, rotation_euler=(0, 0, 0))
    kg.marah(c, T, "Rt", f0, fo)
    kg.lengan(T, "arm_l", [(fo, (-100, 0, 0)), (fdan, (-112, 0, 0)), (f1, (-112, 0, 0)), (f1 + 1, (0, 0, 0))])
    kg.lengan(T, "arm_r", [(f1, (-46, 0, 10)), (f1 + 1, (0, 0, 0))])
    fb = K(4, "bawa")
    c.lensa("naik", f0, fb - 1, ((1.0, -2.9, 0.75), (-0.42, 0.95, 1.7)), ((0.7, -2.6, 1.2), (-0.4, 0.95, 1.95)), 29)
    c.lensa("linggis", fb, fo - 1, ((0.8, -1.35, 1.35), (-0.42, 0.9, 2.0)), ((0.7, -1.1, 1.5), (-0.42, 0.9, 2.2)), 28, 5.6)
    c.lensa("intip", fo, fdan + 1, ((0.1, -1.5, 2.45), (-0.36, 0.95, 2.55)), ((-0.05, -1.05, 2.5), (-0.34, 0.95, 2.6)), 30,
            5.6)
    pindah(B, fdan + 2, (KX - 0.05, KY - 0.42, KZ - 0.36), -38)
    jerit(B, fdan + 3, f1)
    kg.kaget(c, T, "Rt", fdan + 3, f1, arms=False)
    c.lensa("muncul", fdan + 2, f1, ((-0.12, -0.75, 2.6), (-0.34, 0.95, 2.68)), ((-0.14, -0.55, 2.62), (-0.34, 0.95, 2.7)),
            30, 6.3)

    # --- 5. No demon: a sackful of rat bones.
    f0, f1 = A(5), Z(5)
    pindah(B, f0, SARANG)
    noleh(B, [(f0, (14, 0, 0)), (f1, (14, 0, 0))])
    kg.taruh(c, T, f0, (-0.55, -0.12, -0.28), 14, f1)
    for k, s in (("leg_l", 12), ("leg_r", -12)):
        d.key(T[k], f0 - 1, rotation_euler=(0, 0, 0))
        d.key(T[k], f0, rotation_euler=(R(-84), 0, R(-s)))
        d.key(T[k], f1, rotation_euler=(R(-84), 0, R(-s)))
        d.key(T[k], f1 + 1, rotation_euler=(0, 0, 0))
    kg.kaget(c, T, "Rt", f0 + 2, f1)
    tulang(c, f0, f1)
    topi_t = d.cyl("tulang_topi", 0.03, 0.3, (0, 0, 0), (246, 240, 222), verts=10, line=0.005, bevel=0.01, rot=(0, R(78), 0))
    kp = g.wpos(bpy.data.objects["Rt.kepala"])
    topi_t.location = (kp.x, kp.y, kp.z + 0.38)
    d.keep(topi_t, T["head"])
    kg.tampil(c, topi_t, [(f0 + 12, f1)])
    for i, (nm, (x, y)) in enumerate(WARGA.items()):
        kg.taruh(c, O[nm], f0, (x * 1.05 if nm != "W3" else -1.95, 2.4 + 0.2 * (i % 2)), -8 * x, f1)
        kg.kaget(c, O[nm], nm, K(5, "Tulang"), f1)
    c.lensa("jatuh", f0, K(5, "Tulang") - 1, ((0.35, -3.6, 1.35), (-0.1, 0.8, 1.5)), ((0.3, -3.35, 1.3), (-0.1, 0.7, 1.35)), 30)
    c.lensa("tulang", K(5, "Tulang"), f1, ((0.25, -2.5, 0.95), (-0.2, 0.3, 0.72)), ((0.15, -2.15, 0.9), (-0.2, 0.35, 0.7)), 27)

    # --- 6. The real thieves, and the one who fights them.
    f0, f1, fj = A(6), Z(6), K(6, "Yang")
    for nm in ("Rt", *WARGA):
        kg.pergi(c, O[nm], f0)
    kg.lengan(T, "arm_l", [(f0, (0, 0, 0))])
    tikus = []
    r = random.Random(8)
    pos = [(-2.75, 0.35), (-2.35, 0.05), (-1.95, 0.4), (-2.5, 0.85), (-2.05, 0.95), (-3.1, 0.1)]
    for i, (x, y) in enumerate(pos):
        rt = benda3d.tikus(f"tikus{i}")
        rt.location = (x, y, 0.09 if x > -2.1 else 0.02)
        rt.rotation_euler = (0, 0, R(r.uniform(-120, -30)))
        rt.scale = (2.5, 2.5, 2.5)
        merah = pd._glow_mat("mata_tikus", (255, 60, 40), 4.0)
        for ob in list(bpy.data.objects):
            if ob.name.startswith(f"tikus{i}.") and ("mata" in ob.name or "eye" in ob.name):
                ob.data.materials[0] = merah
        z0 = rt.location.z
        for f in range(f0, f1 + 1, 4):
            d.key(rt, f, rotation_euler=(0, R(r.uniform(-10, 10)), rt.rotation_euler.z))
        tikus.append((rt, z0))
        if i != 1:
            kg.tampil(c, rt, [(f0, f1)])
    mangsa, z0 = tikus[1]
    ft = fj + 13                                    # the strike
    pindah(B, f0, (2.5, 3.0, 4.0))
    lin = [(fj - 2, (1.4, 2.6, 2.6)), (fj + 6, (-0.9, 1.3, 1.5)), (ft, (-2.3, 0.1, 0.35)), (ft + 8, (-2.9, 0.2, 1.3)),
           (ft + 20, (-3.0, 1.2, 2.3)), (f1, (-1.8, 2.8, 3.2))]
    for f, p in lin:
        d.key(B["root"], f, location=p, rotation_euler=(R(-32 if f < ft else 8), 0, R(-40 if f <= ft else 20)))
    f, i = fj - 4, 0
    while f < f1:
        sayap(B, [(f, 118 if i % 2 else 48)])
        f += 4
        i += 1
    sayap(B, [(A(7) - 1, 60), (A(7), 0)])
    kg.tampil(c, mangsa, [(f0, f1)])
    d.key(mangsa, ft, location=(-2.35, 0.05, z0))
    for f, p in lin[3:]:
        d.key(mangsa, f, location=(p[0], p[1] - 0.05, p[2] - 0.2))
    d.key(mangsa, f1 + 1, location=(SARANG[0], SARANG[1] - 0.05, SARANG[2] - 0.2))     # same curve as the owl's
    noleh(B, [(f0, (0, 0, 0))])
    fg = K(6, "digerogoti")
    c.lensa("tikus", f0, fg - 1, ((-1.35, -1.75, 0.55), (-2.35, 0.7, 0.42)), ((-1.5, -1.5, 0.5), (-2.4, 0.7, 0.4)), 30)
    c.lensa("mata_merah", fg, fj - 1, ((-1.95, -1.35, 0.42), (-2.3, 0.3, 0.36)), ((-2.0, -1.1, 0.4), (-2.32, 0.3, 0.36)), 30)
    sm = c.shot("sambar", fj, [(fj, (-1.5, -2.3, 0.8), (-1.6, 0.9, 1.3)), (ft, (-1.6, -2.1, 0.8), (-2.3, 0.4, 0.6)),
                               (ft + 20, (-1.6, -2.3, 0.9), (-2.6, 1.0, 1.9)), (f1, (-1.6, -2.4, 0.9), (-2.1, 2.0, 2.4))], 27, 5.6)
    for k in range(0, 8, 2):                         # the camera feels the strike
        p = sm.location.copy()
        d.key(sm, ft + k, location=(p.x + 0.05 * (1 if k % 4 else -1), p.y, p.z + 0.03 * (-1 if k % 4 else 1)))

    # --- 7. Two or three a night, no holiday bonus.
    f0, f1, fl = A(7), Z(7), K(7, "Lembur")
    kot = bpy.data.objects["kotak"]
    pindah(B, f0, SARANG)
    B["root"].rotation_euler = (0, 0, 0)
    d.key(B["root"], f0, rotation_euler=(0, 0, 0))
    noleh(B, [(f0, (0, 0, 0)), (fl - 1, (0, 0, 0))])
    for i, w in enumerate(("dua", "sampai", "tiga")):
        rt = benda3d.tikus(f"hasil{i}")
        rt.scale = (1.9, 1.9, 1.9)
        rt.location = (KX - 0.56 + 0.52 * i, KY - 0.62, KZ - 0.42)
        rt.rotation_euler = (0, R(90), R(90))        # hung out by the tail, like washing
        a = K(7, w)
        kg.tampil(c, rt, [(a, fl - 1)])
        for k, a_ in enumerate((26, -18, 10, -5, 0)):
            d.key(rt, a + k * 5, rotation_euler=(R(a_), R(90), R(90)))
    tali = d.cyl("jemuran", 0.012, 1.7, (KX, KY - 0.62, KZ - 0.04), (240, 236, 220), rot=(0, R(90), 0), verts=8, line=0.003)
    kg.tampil(c, tali, [(f0, fl - 1)])
    kedip(B, [f0 + 20])
    c.lensa("jemuran", f0, fl - 1, ((0.35, -1.75, 2.3), (0, 0.95, 2.52)), ((0.2, -1.5, 2.35), (0, 0.95, 2.55)), 30)
    pindah(B, fl, TERAS)
    d.key(B["wing_r"], fl, rotation_euler=(0, 0, 0))
    d.key(B["wing_r"], fl + 5, rotation_euler=(R(-20), R(-138), 0))      # a salute
    d.key(B["wing_r"], f1, rotation_euler=(R(-20), R(-138), 0))
    d.key(B["wing_r"], f1 + 1, rotation_euler=(0, 0, 0))
    ftr = K(7, "THR")
    noleh(B, [(fl, (0, 0, 0)), (ftr, (0, 0, 0)), (ftr + 5, (6, 20, 0)), (f1, (6, 20, 0))])
    kedip(B, [fl + 14, ftr + 8])
    c.lensa("hormat", fl, f1, ((-0.35, -1.35, 2.5), (0, 0.85, 2.74)), ((-0.15, -0.85, 2.62), (0, 0.85, 2.8)), 31, 5.6)

    # --- 8. Harvest: gold on one side, straws on the other.
    f0, f1, fs = A(8), Z(8), K(8, "Sawah")
    pindah(B, f0, SARANG)
    noleh(B, [(f0, (0, 0, 0))])
    M = O["Mbah"]
    kg.taruh(c, M, f0, (-1.6, 0.2), 12, f1)
    g.proud(M, f0 + 2, f1 - 6)
    c.hold["Mbah"].append((f0, f1))
    for i, (nm, x, y, a) in enumerate((("Rt", 1.5, 0.35, -14), ("W3", 2.3, 0.1, -8), ("W2", 3.05, 0.45, -16))):
        kg.taruh(c, O[nm], f0, (x, y), a, f1)
        g.slump(O[nm], fs + 2 + 2 * i, f1 - 2)
    c.lensa("panen", f0, fs - 3, ((-1.35, -2.9, 1.5), (-2.4, 1.6, 1.15)), ((-1.2, -2.7, 1.5), (-2.2, 1.6, 1.15)), 28, 6)
    c.shot("sebelah", fs - 2, [(fs - 2, (0.2, -2.9, 1.5), (-0.6, 1.6, 1.15)), (fs + 4, (1.5, -2.8, 1.45), (2.5, 1.2, 1.05)),
                               (f1, (1.75, -2.4, 1.4), (2.45, 1.2, 1.05))], 28, 6)
    gemuk = benda3d.tikus("tikus_gemuk")             # one stuffed rat, still picking its teeth
    gemuk.location, gemuk.scale, gemuk.rotation_euler = (1.98, -0.35, 0.12), (3.0, 4.4, 3.4), (0, 0, R(-60))
    kg.tampil(c, gemuk, [(f0, f1)])

    # --- 9. The queue; look who is first.
    f0, f1, fp = A(9), Z(9), K(9, "Paling")
    for i, nm in enumerate(("Rt", "W1", "W3", "W2", "W4")):
        kg.taruh(c, O[nm], f0, (0.35 + 0.82 * i, -0.15 + 0.16 * i), -62, f1)
        kg.lengan(O[nm], "arm_l", [(f0, (-70, 0, -18)), (f1, (-70, 0, -18)), (f1 + 1, (0, 0, 0))])
        kg.lengan(O[nm], "arm_r", [(f0, (-70, 0, 18)), (f1, (-70, 0, 18)), (f1 + 1, (0, 0, 0))])
        kg.senyum(c, O[nm], nm, f0, f1)
        z = 0.0
        for f in range(f0 + 3 * i, f1 - 8, 12):      # shuffling with excitement
            x, y, _ = 0.35 + 0.82 * i, -0.15 + 0.16 * i, 0
            d.key(O[nm]["root"], f, location=(x, y, z))
            d.key(O[nm]["root"], f + 5, location=(x, y, z + 0.06))
    kg.taruh(c, M, f0, (-0.75, -0.1), 58, f1)
    g.frown(M, fp, f1 - 4)
    kg.lengan(M, "arm_l", [(f0, (-48, 0, 52)), (f1, (-48, 0, 52)), (f1 + 1, (0, 0, 0))])
    kg.lengan(M, "arm_r", [(f0, (-58, 0, -52)), (f1, (-58, 0, -52)), (f1 + 1, (0, 0, 0))])
    fm = K(9, "minta")
    c.lensa("antre", f0, fm - 1, ((0.9, -4.6, 1.95), (1.95, 0.2, 1.25)), ((0.6, -4.3, 1.9), (1.75, 0.2, 1.25)), 25, 8)
    c.lensa("antre2", fm, fp - 1, ((-0.5, -2.7, 1.7), (1.35, 0.25, 1.35)), ((-0.6, -2.5, 1.7), (1.15, 0.2, 1.38)), 27, 6)
    c.lensa("paling_depan", fp, f1, ((-0.05, -2.9, 1.6), (-0.15, 0.0, 1.5)), ((-0.1, -2.35, 1.65), (-0.12, 0.0, 1.58)), 29, 6)

    # --- 10. Somewhere else it starts all over: the last picture is the first one.
    f0 = A(10)
    for nm in O:
        kg.pergi(c, O[nm], f0)
    pindah(B, f0, SARANG)
    fkampung = K(10, "belum")
    noleh(B, [(f0, (0, 0, 0)), (fkampung - 6, (0, 0, 0)), (fkampung, (0, 0, -55)), (loop - 4, (0, 0, -55)), (loop, (0, 0, 0)),
              (c.last, (0, 0, 0))])
    kedip(B, [f0 + 8])
    for i, (x, y) in enumerate(((-1.35, 5.2), (1.35, 5.6), (-2.6, 7.6), (2.7, 7.9), (0.3, 8.6))):
        kk = d.empty(f"kos{i}", (0, 0, 0))
        q = kotak(f"kos{i}.kotak", x, y, 2.5 + 0.2 * (i % 2), papan=False)
        d.keep(q, kk)
        d.cyl(f"kos{i}.tiang", 0.07, 2.3, (x, y, 1.1), (150, 110, 66), kk, verts=12, line=0.006)
        for s in (-1, 1):
            e = d.ball(f"kos{i}.mata{s}", 0.085, (x + 0.12 * s, y - 0.2, 2.54 + 0.2 * (i % 2)), (255, 214, 90), (1, 0.4, 1.1),
                       kk, line=0, seg=12)
            e.data.materials[0] = pd._glow_mat("mata_kos", (255, 206, 80), 3.5)
        kg.tampil(c, kk, [(f0, loop - 1)])
    c.lensa("banyak_kos", f0, loop - 1, ((0.9, -2.6, 2.1), (-0.05, 3.2, 2.45)), ((0.5, -2.0, 2.25), (-0.05, 3.2, 2.5)), 28, 8)
    panggung_awal(c, loop, c.last, B)
    c.lensa("kembali", loop, c.last, ((-0.3, -2.25, 2.3), (-0.26, 1.0, 2.52)), AWAL, 30, 5.6)


# --- things that fly ---------------------------------------------------------------------------------
def _sandal(name):
    rt = d.empty(name)
    d.box(name + ".sol", (0.17, 0.38, 0.045), (0, 0, 0), (60, 170, 220), rt, bevel=0.02, line=0.006)
    for s in (-1, 1):
        d.cyl(f"{name}.tali{s}", 0.017, 0.19, (0.04 * s, -0.06, 0.055), (250, 250, 245), rt, rot=(R(70), 0, R(28 * s)),
              verts=10, line=0.003)
    return rt


def _panci(name, helm=False):
    rt = benda3d._root(name)
    benda3d._cyl(f"{name}.badan", 0.25, 0.2, (0, 0, 0.0), (176, 180, 192), rt, verts=32, line=0.008)
    benda3d._cyl(f"{name}.bibir", 0.265, 0.03, (0, 0, -0.1), (150, 154, 168), rt, verts=32, line=0.006)
    benda3d._cyl(f"{name}.gagang", 0.022, 0.3, (0.38, 0, -0.04), (40, 32, 30), rt, rot=(0, R(90), 0))
    return rt
