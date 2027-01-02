"""Kok Gitu? #2: Nek Ipah dresses her jackfruit in a school shirt, collar and all, and the whole lane thinks she has
lost it.

Cast: Nek (Nek Ipah), Rt (Pak RT), W1 caping, W2 kerudung, W3 peci, W4 sanggul (the visitor), Cucu (the granddaughter), Gembul the cat, and the shirtless
men of the ending (T1, T2, T3). Stage: the jackfruit hangs from a trunk at (0, 1.62), its shirt toward the camera.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import dunia as d
import gerak as g
import kg_timbangan as kt
import kokgitu3d as kg
import parodi3d as pd
import pustaka as pk

R = math.radians
NX, NY, NZ = 0.16, 1.14, 1.56        # the fruit's centre
TUMI = (-0.6, 0.84)
# the first and the last picture are this one shot
AWAL = ((-0.2, -1.62, 1.74), (-0.24, 1.0, 1.58))
HIJAU, KUNING = (150, 168, 70), (250, 196, 60)


# --- the fruit and its wardrobe ------------------------------------------------------------------------
def _duri(name, a, h, col, parent, n=230, bagian=(-1.0, 1.0)):
    """The blunt spikes of a jackfruit, one mesh: n cones spread evenly over the ellipsoid (a, a, h)."""
    bm = bmesh.new()
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        if not bagian[0] <= z <= bagian[1]:
            continue
        q, t = math.sqrt(1 - z * z), i * 2.39996
        p = Vector((a * q * math.cos(t), a * q * math.sin(t), h * z))
        nrm = Vector((p.x / a ** 2, p.y / a ** 2, p.z / h ** 2)).normalized()
        m = Matrix.Translation(p + nrm * 0.008) @ nrm.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=0.036, radius2=0.006, depth=0.034, matrix=m)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(d.mat(name, col, 0.8))
    ob.parent = parent
    return ob


def nangka(name, s=1.0):
    """A jackfruit around its own origin, about 1.15 tall, with its stalk. Returns the root."""
    rt = d.empty(name)
    d.ball(name + ".buah", 0.32, (0, 0, -0.12), HIJAU, (1, 1, 1.8), rt, rough=0.8, line=0.012)     # long: its spiky end hangs out of the shirt
    _duri(name + ".duri", 0.32, 0.576, (112, 132, 48), rt, 290).location = (0, 0, -0.12)
    d.cyl(name + ".tangkai", 0.035, 0.3, (0, 0.03, 0.56), (110, 84, 48), rt, rot=(R(-12), 0, 0), verts=12, line=0.006)
    rt.scale = (s, s, s)
    return rt


def baju(name, col, saku=False, motif=None):
    """A short-sleeved shirt cut for a jackfruit: body, collar, placket, buttons, sleeves. Around the fruit's origin."""
    rt = d.empty(name)
    prof = [(0.35, 0.215), (0.31, 0.27), (0.22, 0.33), (0.1, 0.365), (-0.04, 0.38), (-0.18, 0.385), (-0.31, 0.4)]
    n = 40
    verts, faces = [], []
    for k, (z, r_) in enumerate(prof):
        for i in range(n):
            t = 2 * math.pi * i / n
            rr = r_ * (1 + (0.035 * math.cos(6 * t) if k >= len(prof) - 2 else 0))      # the hem ripples
            verts.append((rr * math.cos(t), rr * math.sin(t), z))
    for k in range(len(prof) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j))
    badan = pd._mesh(name + ".badan", verts, faces, col, line=0.012, parent=rt)
    for p in badan.data.polygons:
        p.use_smooth = True
    m = d.mat(name + ".kain", col, 0.9)
    if motif:
        m = d.stripe_mat(name + ".motif", col, motif, 16.0, along="X", width=0.35)
    d.restyle(badan, m)
    gelap = d.lighten(col, -0.14)
    for i, (z, r_) in enumerate(((0.24, 0.325), (0.1, 0.368), (-0.04, 0.383), (-0.18, 0.39))):     # placket + buttons
        d.box(f"{name}.lis{i}", (0.07, 0.014, 0.15), (0, -r_ - 0.002, z - 0.03), d.lighten(col, 0.25), rt, bevel=0.004, line=0,
              rot=(R((-24, -10, -3, 0)[i]), 0, 0))
        d.ball(f"{name}.kancing{i}", 0.02, (0, -r_ - 0.018, z), (70, 60, 56), (1, 0.5, 1), rt, line=0.003, seg=12)
    for s in (-1, 1):
        d.box(f"{name}.kerah{s}", (0.2, 0.03, 0.12), (0.105 * s, -0.235, 0.33), d.lighten(col, 0.3), rt, bevel=0.012, line=0.007,
              rot=(R(-32), R(24 * s), R(24 * s)))
        ln = d.cyl(f"{name}.lengan{s}", 0.11, 0.27, (0.42 * s, -0.02, 0.1), col, rt, rot=(0, R(180 - 52 * s if s > 0 else 180 + 52), 0),
                   r2=0.15, verts=28, line=0.01)
        d.restyle(ln, m)
        d.cyl(f"{name}.lubang{s}", 0.125, 0.02, (0.42 * s + 0.112 * s, -0.02, 0.1 - 0.086), gelap, rt,
              rot=(0, R(180 - 52 * s if s > 0 else 180 + 52), 0), verts=28, line=0)
    if saku:                                         # a senior high uniform: a pocket and a badge
        d.box(name + ".saku", (0.13, 0.016, 0.13), (0.17, -0.335, 0.08), d.lighten(col, 0.35), rt, bevel=0.01, line=0.006,
              rot=(R(-8), 0, R(26)))
        d.cyl(name + ".lencana", 0.042, 0.014, (0.172, -0.352, 0.09), (150, 100, 50), rt, rot=(R(82), 0, R(26)), verts=20, line=0.004)
        d.ball(name + ".bintang", 0.018, (0.174, -0.362, 0.09), (250, 210, 80), (1, 0.5, 1), rt, line=0, seg=10)
    return rt


def caping(name):
    rt = d.empty(name)
    d.cyl(name + ".topi", 0.44, 0.2, (0, 0, 0), (214, 180, 110), rt, r2=0.03, verts=48, line=0.012, rough=0.9)
    for i in range(7):
        d.cyl(f"{name}.anyam{i}", 0.42 * (1 - i / 8), 0.01, (0, 0, -0.085 + i * 0.026), (170, 132, 70), rt, verts=48, line=0)
    return rt


def pohon(name, x, y, daun=True, s=1.0):
    """A jackfruit tree: a bent trunk, a stub for the fruit, a heavy crown above the frame's upper third."""
    rt = d.empty(name)
    for i, (dx, z, r_) in enumerate(((0, 0.5, 0.19), (0.02, 1.4, 0.165), (0.0, 2.3, 0.145))):
        d.cyl(f"{name}.batang{i}", r_, 1.0, (x + dx, y, z), (132, 98, 64), rt, verts=20, line=0.01, r2=r_ * 0.93)
    d.cyl(name + ".dahan", 0.05, 0.62, (x + 0.1, y - 0.24, 2.16), (132, 98, 64), rt, rot=(R(64), 0, R(18)), verts=14, line=0.007)
    for i in range(5):                               # roots, so the trunk stands in the ground
        a = i * 1.257 + 0.4
        d.ball(f"{name}.akar{i}", 0.12, (x + math.cos(a) * 0.17, y + math.sin(a) * 0.17, 0.02), (118, 86, 56), (1.3, 1.3, 0.8), rt,
               line=0.006, seg=14)
    if daun:
        r = random.Random(5)
        for i in range(15):
            a = i * 2.4
            q = 0.35 + 0.75 * (i / 15)
            d.ball(f"{name}.daun{i}", 0.52 + r.uniform(-0.08, 0.1), (x + math.cos(a) * q * 1.25, y + 0.25 + math.sin(a) * q * 0.7,
                   3.28 + r.uniform(-0.12, 0.5)), (66, 138, 62) if i % 2 else (86, 156, 70), (1.15, 1, 0.72), rt, line=0.012, rough=0.9,
                   seg=20)
    return rt


# --- the villains --------------------------------------------------------------------------------------
def lalat(name, s=1.0):
    """A fruit fly, facing -y: amber body, big red eyes, clear wings, and a syringe for a tail. Joints: root, wings."""
    B = {"root": d.empty(name)}
    rt = B["root"]
    d.ball(name + ".badan", 0.1, (0, 0.06, 0), (206, 140, 50), (0.9, 1.35, 0.9), rt, line=0.007, seg=20)
    for i in range(3):
        d.torus(f"{name}.belang{i}", 0.083 - 0.016 * i, 0.012, (0, 0.08 + 0.045 * i, 0), (70, 44, 26), rt, rot=(R(90), 0, 0))
    d.ball(name + ".kepala", 0.082, (0, -0.1, 0.015), (190, 120, 46), (1, 0.9, 1), rt, line=0.006, seg=20)
    for sx in (-1, 1):
        d.ball(f"{name}.mata{sx}", 0.056, (0.056 * sx, -0.145, 0.04), (214, 44, 40), (0.9, 0.7, 1.1), rt, line=0.005, seg=16, rough=0.15)
        d.ball(f"{name}.kilau{sx}", 0.014, (0.056 * sx + 0.014, -0.187, 0.062), (255, 255, 255), (1, 0.5, 1), rt, line=0, seg=8)
        w = B["w%d" % sx] = d.empty(f"{name}.pangkal{sx}", (0.05 * sx, 0.03, 0.08), rt)
        sy = d.ball(f"{name}.sayap{sx}", 0.13, (0.15 * sx, 0.09, 0.11), (225, 240, 255), (1.1, 0.6, 0.09), w, line=0.004, seg=18)
        d.restyle(sy, pk.clear("sayap_lalat", (225, 240, 255), 0.62))
    d.cyl(name + ".suntik", 0.03, 0.12, (0, 0.24, -0.02), (235, 245, 250), rt, rot=(R(100), 0, 0), verts=14, line=0.005)
    d.cyl(name + ".jarum", 0.006, 0.12, (0, 0.35, -0.04), (170, 176, 190), rt, rot=(R(100), 0, 0), verts=8, line=0.002)
    rt.scale = (s, s, s)
    return B


def terbang(B, f0, f1):
    f, i = f0, 0
    while f <= f1:
        for sx in (-1, 1):
            d.key(B["w%d" % sx], f, rotation_euler=(0, R((-38 if i % 2 else 26) * sx), 0))
        f += 2
        i += 1


def belatung(name, s=1.0):
    """A dancing maggot, upright: four soft rings, two eyes, a grin."""
    rt = d.empty(name)
    sendi, induk = [], rt
    for i in range(4):
        e = d.empty(f"{name}.sendi{i}", (0, 0, 0.055 * i), induk)
        d.ball(f"{name}.ruas{i}", 0.05 - 0.003 * i, (0, 0, 0.03 + 0.055 * i), (250, 240, 210), (1, 1, 0.85), e, line=0.005, seg=16)
        sendi.append(e)
        induk = e
    for sx in (-1, 1):
        d.ball(f"{name}.mata{sx}", 0.012, (0.017 * sx, -0.04, 0.205), (24, 20, 20), (1, 0.6, 1.2), induk, line=0, seg=8)
    d.ball(name + ".mulut", 0.012, (0, -0.042, 0.182), (120, 40, 40), (1.5, 0.5, 0.8), induk, line=0, seg=8)
    rt.scale = (s, s, s)
    return rt, sendi


def belah(name, isi_busuk):
    """Half a jackfruit lying cut side up toward the camera."""
    rt = d.empty(name)
    kulit = d.ball(name + ".kulit", 0.32, (0, 0.05, 0), HIJAU, (1.35, 0.7, 1.0), rt, line=0.012)
    del kulit
    _d = _duri(name + ".duri", 0.32, 0.32, (112, 132, 48), rt, 150)
    _d.scale = (1.35, 0.72, 1.0)
    _d.location = (0, 0.07, 0)
    d.cyl(name + ".daging", 0.29, 0.03, (0, -0.165, 0), (250, 226, 150) if not isi_busuk else (196, 150, 84), rt, rot=(R(90), 0, 0),
          verts=40, line=0.006).scale = (1.33, 1.0, 1.0)
    r = random.Random(3)
    for i in range(13):
        a = i * 2.4
        q = 0.24 * math.sqrt((i + 0.6) / 13)
        d.ball(f"{name}.nyamplung{i}", 0.062, (math.cos(a) * q * 1.3, -0.185, math.sin(a) * q), KUNING if not isi_busuk else (150, 104, 50),
               (0.85, 0.5, 1.2), rt, rough=0.35, line=0.005, seg=16, rot=(0, r.uniform(-0.8, 0.8), 0))
    return rt


def botol(c, nm, spans, s=1):
    """The little green bottle of warming oil every worried neighbour carries."""
    h = kg.tangan(nm, s)
    rt = d.empty(nm + ".botol", tuple(h), c.orang[nm]["arm_r" if s > 0 else "arm_l"])
    d.cyl(nm + ".botol.badan", 0.06, 0.2, (h.x, h.y - 0.05, h.z - 0.13), (60, 170, 90), rt, rot=(R(180), 0, 0), verts=20, line=0.006, rough=0.15)
    d.cyl(nm + ".botol.tutup", 0.035, 0.07, (h.x, h.y - 0.05, h.z - 0.26), (230, 60, 50), rt, verts=14, line=0.005)
    d.box(nm + ".botol.label", (0.075, 0.02, 0.09), (h.x, h.y - 0.105, h.z - 0.13), (250, 244, 220), rt, bevel=0.004, line=0)
    kg.tampil(c, rt, spans)
    return rt


def goyang(ob, f0, f1, amp=7, tiap=3, seed=1):
    """Shake something hanging: the shirt that moves by itself."""
    r = random.Random(seed)
    d.key(ob, f0, rotation_euler=(0, 0, 0))
    f = f0 + tiap
    while f < f1 - tiap:
        d.key(ob, f, rotation_euler=(R(r.uniform(-amp, amp) * 0.6), R(r.uniform(-amp, amp)), R(r.uniform(-amp, amp))))
        f += tiap
    d.key(ob, f1, rotation_euler=(0, 0, 0))


def nol(P, f):
    for k in ("arm_l", "arm_r"):
        d.key(P[k], f, rotation_euler=(0, 0, 0))


def panggung_awal(c, f0, f1):
    """The opening picture from f0 on (also the closing one): Nek Ipah buttons the collar, the lane stares."""
    O = c.orang
    T = O["Nek"]
    kg.taruh(c, T, f0, TUMI, 48, f1)
    f, i = f0, 0
    while f <= f1:
        kg.lengan(T, "arm_r", [(f, (-118 - 10 * (i % 2), 0, -4))])
        kg.lengan(T, "arm_l", [(f, (-114 + 10 * (i % 2), 0, 30))])
        f += 6
        i += 1
    kt.senyum(c, T, "Nek", f0, f1)
    for nm, x, y, a in (("W2", 1.22, 3.5, -16), ("W1", 1.98, 3.6, -24), ("W3", -1.72, 3.5, 20)):
        kg.taruh(c, O[nm], f0, (x, y), a, f1)
        kg.kaget(c, O[nm], nm, f0, f1, arms=False)
    kg.pergi(c, O["Rt"], f0)


def build(c):
    kt.MULUT.clear()
    kg.desa(c, seed=6, sawah=False, rumah=(2.75, 7.2))
    K, A, Z = c.kata, c.awal, c.akhir
    # a bamboo fence behind, pots in front of it, a clothes line with one empty hanger's gap
    for i in range(26):
        x = -3.2 + i * 0.256
        d.cyl(f"pagar{i}", 0.045, 0.82 + 0.06 * (i % 3), (x, 4.35, 0.4), (196, 170, 96) if i % 2 else (176, 150, 80), verts=10, line=0.004)
    for z in (0.28, 0.62):
        d.box(f"palang{z}", (6.6, 0.05, 0.05), (0, 4.3, z), (150, 120, 60), bevel=0.01)
    pohon("pohon", 0.0, 1.62)
    N = nangka("nangka")
    N.location = (NX, NY, NZ)
    B1 = baju("seragam", (238, 240, 244), saku=True)
    B1.parent, B1.location = N, (0, 0, 0)
    H = caping("topi_nangka")
    H.parent = N
    for i, (nm, rupa) in enumerate((("Nek", "nenek"), ("Rt", "pak_rt"), ("W1", "caping"), ("W2", "kerudung"), ("W3", "peci"),
                                    ("W4", "sanggul"), ("Cucu", "cucu"), ("T1", "caping_polos"), ("T2", "rt_polos"),
                                    ("T3", "peci_polos"))):
        kg.orang(c, nm, rupa, i * 0.9)
    O = c.orang
    T, RT, S = O["Nek"], O["Rt"], O["Cucu"]
    kt.rupa_nek(T)
    for nm in ("Nek", "W2", "W4", "Cucu"):
        kt.dandan(nm, O[nm], anting=nm in ("Nek", "W4"), u=1.0 if nm == "Cucu" else 1.1)
    k = g.wpos(S["skull"])
    for s in (-1, 1):                                # the granddaughter: pigtails with red bobbles
        d.ball(f"Cucu.kuncir{s}", 0.13, (k.x + 0.45 * s, k.y + 0.06, k.z + 0.06), (30, 24, 22), (0.8, 0.8, 1.35), S["head"], line=0.007)
        d.ball(f"Cucu.pita{s}", 0.055, (k.x + 0.37 * s, k.y + 0.04, k.z + 0.15), (240, 60, 80), parent=S["head"], line=0.005, seg=14)
    tas = d.ball("tas", 0.3, tuple(g.wpos(S["chest"]) + Vector((0, 0.34, 0.34))), (220, 80, 60), (0.95, 0.6, 1.25), S["chest"], line=0.01)
    del tas
    S["root"].scale = (0.86, 0.86, 0.86)
    for nm in O:
        kg.taruh(c, O[nm], 1, kg.JAUH)
    loop = K(11, "Katanya")
    kg.suasana(c, [("siang", 1), ("malam", A(4)), ("siang", A(6))])
    lampu = d.point((0.7, -0.6, 2.7), energy=0, col=(255, 222, 176), radius=0.35, name="cahaya_pohon")
    for f, e in ((1, 26), (A(4), 80), (A(6), 26)):       # the crown shades the fruit by day, a porch light by night
        lampu.data.energy = e
        lampu.data.keyframe_insert("energy", frame=f)

    # --- 0. The odd thing, already happening: a jackfruit gets its collar straightened.
    f0, f1, fk, fs = 1, Z(0), K(0, "Lengkap"), K(0, "Satu")
    panggung_awal(c, f0, f1)
    goyang(N, 1, fk + 14, 2.2, 6, 3)
    c.lensa("buka", f0, fk - 1, AWAL, ((-0.12, -1.3, 1.7), (-0.14, 1.0, 1.6)), 30, 5.6)
    c.lensa("kerah", fk, fs - 1, ((0.5, -0.42, 1.98), (NX, NY - 0.2, 1.74)), ((0.42, -0.2, 1.92), (NX, NY - 0.2, 1.76)), 34, 5.6)
    c.lensa("segang", fs, f1, ((1.5, -3.1, 1.25), (0.1, 1.9, 1.35)), ((1.05, -2.8, 1.35), (0.1, 1.9, 1.38)), 28, 6)

    # --- 1. The gossip, with a grain of heartbreak in it.
    f0, f1, fd = A(1), Z(1), K(1, "nangkanya")
    for nm, x, y, a in (("W2", 1.02, 2.55, 34), ("W1", 1.78, 2.5, -36), ("W3", 2.35, 3.1, -26)):
        kg.taruh(c, O[nm], f0, (x, y), a, f1)
        nol(O[nm], f0)
    d.talk(O["W2"], f0 + 2, fd - 2, c.fps, 1.2)
    kg.lengan(O["W2"], "arm_r", [(f0 + 1, (-150, 0, -30)), (fd, (-150, 0, -30)), (fd + 1, (0, 0, 0))])     # a hand by the mouth
    g.nod(O["W1"], f0 + 6, fd - 2, 3)
    kg.taruh(c, T, f0, (-0.42, 0.72), 62, f1)
    kg.lengan(T, "arm_r", [(f0, (-92, 0, 26)), (f1, (-92, 0, 26))])
    kg.lengan(T, "arm_l", [(f0, (-92, 0, 14)), (f1, (-92, 0, 14))])
    kt.senyum(c, T, "Nek", f0, f1)
    T["head"].rotation_euler = (0, 0, 0)
    goyang(N, fd, f1, 4, 9, 5)
    for i in range(3):
        h = pk.heart(f"hati{i}", (-0.1 + 0.22 * i, 0.62, 2.0 + 0.1 * (i % 2)), 1.5)
        a = fd + 5 + 7 * i
        z = h.location.z
        d.key(h, a, location=(h.location.x, h.location.y, z))
        d.key(h, f1, location=(h.location.x + 0.06, h.location.y, z + 0.4))
        kg.tampil(c, h, [(a, f1)])
    c.lensa("gosip", f0, fd - 1, ((1.6, -0.15, 1.6), (1.46, 2.5, 1.5)), ((1.5, 0.2, 1.6), (1.44, 2.5, 1.52)), 27, 6)
    c.lensa("peluk", fd, f1, ((-0.35, -1.35, 1.72), (-0.12, 1.0, 1.62)), ((-0.25, -1.0, 1.72), (-0.1, 1.0, 1.66)), 30, 5.6)

    # --- 2. Every morning: buttons, a stroke, a chat. The fruit does not care.
    f0, f1, fe, fa, fn = A(2), Z(2), K(2, "Dielus"), K(2, "Diajak"), K(2, "Nangkanya")
    for nm in ("W1", "W2", "W3"):
        kg.pergi(c, O[nm], f0)
        nol(O[nm], f0)
    kg.taruh(c, T, f0, TUMI, 52, f1)
    kt.senyum(c, T, "Nek", f0, fa - 6)
    for f in range(f0, fe, 5):
        kg.lengan(T, "arm_r", [(f, (-86 - 10 * ((f - f0) // 5 % 2), 0, -14))])
        kg.lengan(T, "arm_l", [(f, (-88 + 8 * ((f - f0) // 5 % 2), 0, 20))])
    for k, f in enumerate(range(fe, fa, 6)):
        kg.lengan(T, "arm_r", [(f, (-150 + 26 * (k % 2), 0, -18))])
        kg.lengan(T, "arm_l", [(f, (-20, 0, 0))])
    d.talk(T, fa + 1, fn - 2, c.fps, 1.3)
    for k, f in enumerate(range(fa, fn, 8)):
        kg.lengan(T, "arm_r", [(f, (-70 - 24 * (k % 2), 0, 30))])
        kg.lengan(T, "arm_l", [(f, (-60 + 24 * (k % 2), 0, -30))])
    kg.lengan(T, "arm_r", [(fn, (0, 0, 0)), (f1, (0, 0, 0))])
    kg.lengan(T, "arm_l", [(fn, (0, 0, 0)), (f1, (0, 0, 0))])
    L0 = lalat("lalat_lewat", 0.5)
    terbang(L0, fn, f1)
    for u in range(0, 6):
        d.key(L0["root"], fn + round((f1 - fn) * u / 5), location=(0.95 - 0.32 * u, 0.42, 1.9 + 0.07 * math.sin(u * 2.4)),
              rotation_euler=(0, 0, R(-70)))
    kg.tampil(c, L0["root"], [(fn, f1)])
    c.lensa("kancing", f0, fe - 1, ((0.62, -0.62, 1.5), (0.02, 1.0, 1.5)), ((0.5, -0.4, 1.5), (0.04, 1.0, 1.5)), 32, 5.6)
    c.lensa("elus", fe, fa - 1, ((-0.62, -1.15, 2.05), (-0.18, 1.0, 1.72)), ((-0.52, -0.95, 2.0), (-0.16, 1.0, 1.74)), 31, 5.6)
    c.lensa("ngobrol", fa, fn - 1, ((1.15, -1.5, 1.6), (-0.24, 1.0, 1.5)), ((1.0, -1.25, 1.6), (-0.24, 1.0, 1.52)), 30, 5.6)
    c.lensa("cuek", fn, f1, ((NX, -0.62, 1.62), (NX, 1.0, 1.58)), ((NX, -0.35, 1.62), (NX, 1.0, 1.6)), 32, 5.6)

    # --- 3. Pak RT brings the warming oil; Nek Ipah adds a hat.
    f0, f1, fb, ft = A(3), Z(3), K(3, "Nek"), K(3, "topi")
    botol(c, "Rt", [(f0, f1)])
    kg.taruh(c, RT, f0, (1.3, 0.62), -40)
    d.key(RT["root"], f0 + 1, location=(1.3, 0.62, 0))
    d.key(RT["root"], fb - 4, location=(0.95, 0.72, 0))
    d.key(RT["root"], f1, location=(0.95, 0.72, 0))
    kg.lengan(RT, "arm_r", [(f0, (-66, 0, -8)), (fb, (-74, 0, -8)), (f1, (-74, 0, -8)), (f1 + 1, (0, 0, 0))])
    for s, bw in zip((-1, 1), RT["brows"]):          # worried, not angry
        d.key(bw, f0, rotation_euler=(0, R(20 * s), 0))
        d.key(bw, fb, rotation_euler=(0, R(20 * s), 0))
        d.key(bw, fb + 4, rotation_euler=(0, 0, 0))
    d.talk(RT, f0 + 4, fb - 4, c.fps, 1.0)
    kg.kaget(c, RT, "Rt", ft + 1, f1, arms=False)
    kg.taruh(c, T, f0, TUMI, 44, f1)
    kg.lengan(T, "arm_r", [(f0, (0, 0, 0)), (fb, (0, 0, 0)), (ft - 6, (-172, 0, -20)), (ft + 3, (-128, 0, -20)), (f1, (-128, 0, -20))])
    kg.lengan(T, "arm_l", [(f0, (0, 0, 0)), (fb, (0, 0, 0)), (ft - 6, (-166, 0, 16)), (ft + 3, (-124, 0, 16)), (f1, (-124, 0, 16)),
                           (f1 + 1, (0, 0, 0))])
    kt.senyum(c, T, "Nek", fb, f1)
    d.key(H, fb, location=(-0.1, -0.1, 0.86))
    d.key(H, ft - 5, location=(-0.05, -0.05, 0.84))
    d.key(H, ft + 2, location=(0, 0.0, 0.44))
    d.key(H, ft + 5, location=(0, 0.0, 0.49))
    d.key(H, ft + 8, location=(0, 0.0, 0.47))
    d.key(H, f1, location=(0, 0.0, 0.47))
    H.location = (0, 0, 0.47)
    kg.tampil(c, H, [(fb + 2, Z(5)), (K(9, "Terus"), Z(9))])
    c.lensa("minyak", f0, fb - 1, ((0.55, -2.1, 1.6), (0.42, 0.9, 1.45)), ((0.45, -1.8, 1.6), (0.36, 0.9, 1.48)), 29, 5.6)
    c.lensa("topi", fb, f1, ((0.05, -2.2, 1.75), (0.0, 1.0, 1.66)), ((0.05, -1.8, 1.75), (0.02, 1.0, 1.7)), 29, 5.6)

    # --- 4. Night: the shirt moves by itself, and Pak RT unbuttons it.
    f0, f1, fr, fk, fd = A(4), Z(4), K(4, "Pak"), K(4, "buka"), K(4, "dan")
    kg.pergi(c, T, f0)
    kg.pergi(c, RT, f0)
    goyang(N, f0 + 2, fr - 2, 9, 3, 2)
    goyang(N, fk, f1, 11, 3, 7)
    kg.taruh(c, RT, fr, (-1.15, 0.45), 60)
    d.key(RT["root"], fr + 1, location=(-1.15, 0.45, 0))
    d.key(RT["root"], fk - 2, location=(-0.62, 0.72, 0))
    d.key(RT["root"], f1, location=(-0.6, 0.72, 0))
    for k, f in enumerate(range(fr, fk - 2, 6)):     # tiptoe
        d.key(RT["leg_l"], f, rotation_euler=(R(-34 if k % 2 else 10), 0, 0))
        d.key(RT["leg_r"], f, rotation_euler=(R(10 if k % 2 else -34), 0, 0))
    for k in ("leg_l", "leg_r"):
        d.key(RT[k], fk, rotation_euler=(0, 0, 0))
    kg.lengan(RT, "arm_r", [(fr, (-30, 0, 0)), (fk, (-92, 0, -10)), (f1, (-96, 0, -10)), (f1 + 1, (0, 0, 0))])
    kg.lengan(RT, "arm_l", [(fr, (-30, 0, 0)), (fk, (-88, 0, 18)), (f1, (-92, 0, 18)), (f1 + 1, (0, 0, 0))])
    g.sweat(RT, "Rt", fr, f1, 4)
    c.lensa("gerak", f0, fr - 1, ((0.75, -1.75, 1.3), (NX, 1.0, 1.55)), ((0.55, -1.25, 1.4), (NX, 1.0, 1.6)), 30, 5.6)
    c.lensa("nekat", fr, fk - 1, ((0.55, -2.0, 1.5), (-0.36, 0.9, 1.45)), ((0.42, -1.7, 1.5), (-0.3, 0.9, 1.5)), 29, 5.6)
    c.lensa("kancing_malam", fk, f1, ((0.35, -1.0, 1.55), (-0.12, 1.0, 1.56)), ((0.22, -0.55, 1.58), (-0.02, 1.0, 1.58)), 31, 5.6)

    # --- 5. Only a cat.
    f0, f1, fc = A(5), Z(5), K(5, "Cuma")
    KU = pk.kucing("Gembul", (0, 0, 0), 0.0, 1.55)
    pk.pose(KU, 1, "duduk")
    bpy.context.view_layer.update()
    lh = g.wpos(KU["head"])
    d.torus("Gembul.kalung", 0.118, 0.022, (lh.x, 0, lh.z), (220, 50, 60), KU["head"], rot=(0, R(62), 0))
    d.ball("Gembul.lonceng", 0.045, (lh.x + 0.125, 0, lh.z - 0.075), (250, 204, 70), parent=KU["head"], line=0.006, seg=18, rough=0.2)
    r_ = KU["root"]
    puncak = (-0.6, 0.66, 1.72)                      # the top of his bald head
    d.key(r_, f0, location=(0.12, 0.72, 1.3), rotation_euler=(0, 0, R(-120)))
    d.key(r_, f0 + 4, location=(-0.2, 0.45, 2.05), rotation_euler=(0, 0, R(-110)))
    d.key(r_, f0 + 9, location=puncak, rotation_euler=(0, 0, R(-80)))
    d.key(r_, f1, location=puncak, rotation_euler=(0, 0, R(-80)))
    d.key(KU["mouth"], f0, scale=(1.6, 1.8, 4))
    d.key(KU["mouth"], fc - 3, scale=(1.6, 1.8, 4))
    d.key(KU["mouth"], fc, scale=(1, 1, 1))
    for e in KU["eyes"]:
        d.key(e, fc + 8, scale=(1, 1, 1))
        d.key(e, fc + 14, scale=(1, 1, 0.12))        # and straight back to sleep
    kg.tampil(c, r_, [(f0, f1)])
    kg.taruh(c, RT, f0, (-0.6, 0.72), 20, f1)
    kg.kaget(c, RT, "Rt", f0, f1)
    c.lensa("meong", f0, fc - 1, ((-0.1, -1.95, 1.9), (-0.3, 0.8, 2.02)), ((-0.15, -1.65, 1.95), (-0.36, 0.8, 2.06)), 29, 5.6)
    c.lensa("tidur", fc, f1, ((-0.45, -1.05, 2.0), (-0.58, 0.7, 1.86)), ((-0.5, -0.85, 2.02), (-0.6, 0.7, 1.9)), 30, 5.6)

    # --- 6. His own jackfruit, the next day.
    f0, f1, fi = A(6), Z(6), K(6, "Isinya")
    MX, MY = 3.6, -0.2                               # his table stands in front of his own fence, off to the right
    d.box("meja", (1.7, 0.75, 0.08), (MX, MY, 0.5), (170, 118, 70), bevel=0.02)
    for sx in (-1, 1):
        d.box(f"kaki_meja{sx}", (0.09, 0.6, 0.48), (MX + 0.72 * sx, MY, 0.24), (140, 94, 56), bevel=0.01)
    BU = belah("busuk", True)
    BU.location, BU.rotation_euler = (MX + 0.02, MY - 0.08, 0.83), (R(-24), 0, 0)
    d.keep(BU, d.empty("busuk_akar"))
    kg.tampil(c, bpy.data.objects["busuk_akar"], [(f0, f1)])
    r = random.Random(9)
    for i in range(9):
        b, sendi = belatung(f"ulat{i}", 1.0)
        x, z = -0.3 + 0.075 * i, 0.02 + 0.13 * math.cos(i * 1.9)
        b.location = (MX + x, MY - 0.31 + 0.42 * z, 0.86 + z)
        kg.tampil(c, b, [(fi - 2, f1)])
        for k, f in enumerate(range(fi - 2, f1 + 1, 5)):          # the dance, all on one beat
            a = 20 if k % 2 else -20
            for q, e in enumerate(sendi):
                d.key(e, f, rotation_euler=(0, R(a * (0.4 + 0.3 * q)), 0))
            d.key(b, f, location=(MX + x, MY - 0.31 + 0.42 * z, 0.86 + z + (0.03 if k % 2 else 0)))
    kg.taruh(c, RT, f0, (MX - 0.05, MY + 0.85), 0, f1)
    golok = d.box("golok", (0.05, 0.02, 0.42), (0, 0, 0), (200, 206, 216), bevel=0.008, line=0.006)
    golok.location = (MX + 0.7, MY - 0.2, 0.57)
    golok.rotation_euler = (0, R(90), R(20))
    kg.lengan(RT, "arm_r", [(f0, (-60, 0, 0)), (fi - 6, (-60, 0, 0))])
    kg.lengan(RT, "arm_l", [(f0, (-60, 0, 0)), (fi - 6, (-60, 0, 0))])
    kt.senyum(c, RT, "Rt", f0, fi - 10)
    kg.kaget(c, RT, "Rt", fi, f1)
    c.lensa("belah", f0, fi - 1, ((MX + 0.35, MY - 2.3, 1.7), (MX, MY + 0.3, 1.16)), ((MX + 0.2, MY - 1.9, 1.65), (MX, MY + 0.3, 1.18)), 29, 6)
    c.lensa("joget", fi, f1, ((MX + 0.1, MY - 1.45, 1.4), (MX, MY + 0.2, 1.1)), ((MX + 0.05, MY - 1.15, 1.36), (MX, MY + 0.2, 1.08)), 28, 7)

    # --- 7. What really happens: a fly with a needle, and a fruit with nothing on.
    f0, f1, fy = A(7), Z(7), K(7, "Yang")
    kg.pergi(c, RT, f0)
    kg.tampil(c, B1, [(1, f0 - 1), (A(8), Z(9)), (A(10), c.last)])
    L1 = lalat("lalat_suntik", 1.15)
    terbang(L1, f0, f0 + 16)
    ftu = K(7, "nyuntikin")
    X0 = (NX + 0.02, NY - 0.86, NZ + 0.1)
    d.key(L1["root"], f0, location=(NX + 0.8, NY - 1.0, NZ + 0.55), rotation_euler=(0, 0, R(40)))
    d.key(L1["root"], ftu - 6, location=X0, rotation_euler=(R(6), 0, R(12)))
    for k in range(3):                               # tap, tap, tap
        f = ftu + 7 * k
        d.key(L1["root"], f, location=(X0[0], X0[1] + 0.13, X0[2]))
        d.key(L1["root"], f + 4, location=X0)
    d.key(L1["root"], fy, location=X0)
    kg.tampil(c, L1["root"], [(f0, fy - 1)])
    KAW = []
    for i in range(9):
        L = lalat(f"kawanan{i}", 0.62)
        terbang(L, fy, Z(8))
        KAW.append(L)
        a = i * 0.72 - 1.0
        for k, f in enumerate(range(fy, f1 + 1, 6)):
            q = 0.62 + 0.1 * math.sin(k + i)
            d.key(L["root"], f, location=(NX + math.sin(a + 0.16 * k) * q, NY - 0.35 - 0.2 * abs(math.cos(a)),
                                          NZ + 0.42 * math.cos(a * 1.7 + 0.3 * k)), rotation_euler=(0, 0, R(180 - 50 * math.sin(a))))
        kg.tampil(c, L["root"], [(fy, f1)] + ([(A(8), Z(8))] if i in (1, 3, 5, 7) else []))
    kulit = bpy.data.objects["nangka.buah"]
    c.lensa("datang", f0, ftu - 7, ((NX + 0.85, -1.05, 1.86), (NX - 0.02, 0.6, 1.62)), ((NX + 0.62, -0.95, 1.8), (NX, 0.6, 1.62)), 30, 7)
    c.lensa("suntik", ftu - 6, fy - 1, ((NX + 1.2, -0.3, 1.76), (NX - 0.04, 0.6, 1.64)), ((NX + 1.05, -0.2, 1.74), (NX - 0.02, 0.62, 1.64)), 29, 7)
    c.lensa("habis", fy, f1, ((NX - 0.15, -1.45, 1.55), (NX, 1.0, 1.56)), ((NX - 0.1, -1.15, 1.55), (NX, 1.0, 1.56)), 30, 6)
    del kulit

    # --- 8. With a shirt on: needles bend, flies sulk.
    f0, f1, fl = A(8), Z(8), K(8, "Lalatnya")
    for i in (1, 3, 5, 7):
        L = KAW[i]
        sx = -1 if i < 4 else 1
        y0 = NY - 0.95
        for k, f in enumerate(range(f0, fl, 8)):     # bump, bounce, bump
            maju = k % 2
            d.key(L["root"], f, location=(NX + sx * (0.12 + 0.05 * i) , y0 + 0.4 * maju, NZ + 0.06 * (i - 4)),
                  rotation_euler=(R(-24 if maju else 0), 0, R(180)))
        j = (i - 1) // 2
        px = NX - 0.42 + 0.28 * j                    # then a row of them, sitting on nothing, wings down
        d.key(L["root"], fl + 4, location=(px, NY - 0.78, NZ - 0.12), rotation_euler=(R(10), 0, 0))
        d.key(L["root"], f1, location=(px, NY - 0.78, NZ - 0.17), rotation_euler=(R(14), 0, 0))
    c.lensa("tameng", f0, fl - 1, ((NX + 0.95, -0.85, 1.62), (NX - 0.02, 0.8, 1.56)), ((NX + 0.8, -0.7, 1.62), (NX, 0.8, 1.56)), 30, 6)
    c.lensa("sebal", fl, f1, ((NX, -1.15, 1.6), (NX, 0.6, 1.52)), ((NX, -0.85, 1.58), (NX, 0.6, 1.5)), 30, 6)

    # --- 9. Harvest, then the son comes home.
    f0, f1, fa, fl = A(9), Z(9), K(9, "Terus"), K(9, "Loh")
    BG = belah("mulus", False)
    BG.location, BG.rotation_euler = (MX - 0.4, MY - 0.08, 0.83), (R(-24), 0, 0)
    BH = belah("mulus2", False)
    BH.location, BH.rotation_euler = (MX + 0.44, MY - 0.02, 0.83), (R(-24), 0, 0)
    for b in (BG, BH):
        kg.tampil(c, b, [(f0, fa - 1)])
    kg.taruh(c, T, f0, (MX, MY + 0.85), 0, fa - 1)
    g.proud(T, f0 + 2, fa - 7)
    kt.MULUT.setdefault("Nek", []).append(("senyum", f0, fa - 1))
    c.hold.setdefault("Nek", []).append((f0, fa))
    for i, (nm, x, y, a) in enumerate((("W2", MX - 0.98, MY + 0.55, 38), ("W1", MX + 1.02, MY + 0.55, -38), ("W3", MX - 0.72, MY + 1.7, 12))):
        kg.taruh(c, O[nm], f0, (x, y), a, fa - 1)
        kt.senyum(c, O[nm], nm, f0, fa - 6)
        kg.lengan(O[nm], "arm_r", [(f0, (-150, 0, 0)), (f0 + 12, (-128, 0, 0)), (f0 + 24, (-152, 0, 0)), (fa - 1, (-140, 0, 0)), (fa, (0, 0, 0))])
        kg.pergi(c, O[nm], fa)
    kg.taruh(c, S, fa, (1.5, 0.5), -38)
    d.key(S["root"], fa + 1, location=(1.5, 0.5, 0))
    d.key(S["root"], fl - 3, location=(1.02, 0.66, 0), rotation_euler=(0, 0, R(-38)))
    d.key(S["root"], f1, location=(1.02, 0.66, 0), rotation_euler=(0, 0, R(-38)))
    kt.senyum(c, S, "Cucu", fa, fl - 8)
    kg.lengan(S, "arm_r", [(fa, (0, 160, 0)), (fa + 8, (0, 130, 0)), (fa + 16, (0, 160, 0)), (fl - 3, (0, 0, 0)), (fl + 3, (-96, 0, -4)),
                           (f1, (-96, 0, -4)), (f1 + 1, (0, 0, 0))])
    kg.kaget(c, S, "Cucu", fl, f1, arms=False)
    kg.taruh(c, T, fa, TUMI, 40, f1)
    kt.senyum(c, T, "Nek", fa + 4, f1)
    fg = K(9, "seragam")
    fm, fd = K(9, "nangka"), K(9, "langsung")
    c.lensa("panen", f0, fm - 1, ((MX + 0.1, MY - 2.2, 1.7), (MX, MY + 0.4, 1.2)), ((MX + 0.05, MY - 2.0, 1.66), (MX, MY + 0.4, 1.2)), 28, 7)
    c.lensa("mulus", fm, fd - 1, ((MX - 0.1, MY - 1.15, 1.34), (MX - 0.36, MY, 0.9)), ((MX - 0.18, MY - 0.95, 1.28), (MX - 0.38, MY, 0.9)), 30, 7)
    c.lensa("borong", fd, fa - 1, ((MX + 1.5, MY - 1.9, 1.5), (MX - 0.06, MY + 0.5, 1.22)), ((MX + 1.2, MY - 1.9, 1.5), (MX - 0.04, MY + 0.5, 1.24)), 28, 7)
    c.lensa("pulang", fa, fl - 1, ((0.2, -2.6, 1.6), (0.32, 0.9, 1.42)), ((0.25, -2.35, 1.6), (0.34, 0.9, 1.44)), 29, 6)
    c.lensa("kenal", fl, fg - 1, ((0.35, -0.95, 1.42), (0.92, 0.66, 1.26)), ((0.42, -0.75, 1.42), (0.94, 0.66, 1.28)), 30, 6)
    c.lensa("lencana", fg, f1, ((NX + 0.42, -0.35, 1.68), (NX + 0.1, 1.0, 1.62)), ((NX + 0.36, -0.1, 1.68), (NX + 0.12, 1.0, 1.62)), 33, 7)

    # --- 10. The whole lane, bare-chested; every fruit, dressed.
    f0, f1 = A(10), Z(10)
    for nm in ("Cucu", "Nek"):
        kg.pergi(c, O[nm], f0)
        nol(O[nm], f0)
    kebun = d.empty("kebun")
    for i, (x, y, z, col, mot) in enumerate(((-1.35, 2.9, 1.62, (70, 130, 220), None), (1.55, 3.0, 1.5, (240, 128, 40), None),
                                             (-0.62, 1.9, 2.25, (176, 156, 104), None), (0.95, 2.2, 2.3, (200, 70, 80), (250, 220, 120)))):
        n_ = nangka(f"buah{i}", 0.86)
        b_ = baju(f"baju{i}", col, motif=mot)
        b_.parent = n_
        n_.location = (x, y, z)
        n_.parent = kebun
        if i < 2:
            q = pohon(f"pohon{i}", x - 0.12, y + 0.5, daun=False)
            d.keep(q, kebun)
    kg.tampil(c, kebun, [(f0, loop - 1)])
    fb = K(10, "Bajunya")
    for i, (nm, x, a) in enumerate((("T1", 0.86, -16), ("T2", 0.0, 0), ("T3", -0.86, 16))):
        kg.taruh(c, O[nm], f0, (x, 0.42 - 0.12 * (i % 2)), a, fb - 1)
        if nm == "T2":
            for sx, arm in ((-1, "arm_l"), (1, "arm_r")):
                kg.lengan(O[nm], arm, [(f0, (-8, -34 * sx, 38 * sx)), (f1, (-8, -34 * sx, 38 * sx))])
        else:
            kg.lengan(O[nm], "arm_l", [(f0, (-30, -30, 0)), (f1, (-30, -30, 0))])
            kg.lengan(O[nm], "arm_r", [(f0, (-36, 30, 0)), (f1, (-36, 30, 0))])
        for k, f in enumerate(range(f0, fb - 1, 3)):      # shivering
            d.key(O[nm]["root"], f, location=(x + (0.012 if k % 2 else -0.012), 0.42 - 0.12 * (i % 2), 0))
        for s, bw in zip((-1, 1), O[nm]["brows"]):
            d.key(bw, f0, rotation_euler=(0, R(18 * s), 0))
            d.key(bw, f1, rotation_euler=(0, R(18 * s), 0))
        kg.pergi(c, O[nm], fb)
    fs = K(10, "Sekarang")                          # first only his face, then why he looks like that
    c.lensa("nyontek", f0, fs - 1, ((0.06, -1.0, 1.84), (0, 0.4, 1.76)), ((0.05, -0.85, 1.84), (0, 0.4, 1.77)), 31, 7)
    c.lensa("telanjang_dada", fs, fb - 1, ((0.25, -2.75, 1.45), (0, 0.6, 1.35)), ((0.15, -2.45, 1.45), (0, 0.6, 1.38)), 28, 7)
    c.lensa("kebun_baju", fb, f1, ((-0.7, -2.0, 1.2), (0.0, 1.9, 1.8)), ((0.5, -1.8, 1.3), (0.1, 1.9, 1.85)), 26, 9)

    # --- 11. A stranger walks by, and it starts all over.
    f0, fg = A(11), K(11, "bengong")
    V = O["W4"]
    kg.taruh(c, V, f0, (-1.5, 0.2), 74)
    d.key(V["root"], f0 + 1, location=(-1.5, 0.2, 0), rotation_euler=(0, 0, R(74)))
    d.key(V["root"], fg - 3, location=(-0.5, 0.28, 0), rotation_euler=(0, 0, R(74)))
    d.key(V["root"], fg + 3, location=(-0.42, 0.28, 0), rotation_euler=(0, 0, R(20)))
    d.key(V["root"], loop - 1, location=(-0.42, 0.28, 0), rotation_euler=(0, 0, R(20)))
    kg.kaget(c, V, "W4", fg, loop - 1)
    kg.pergi(c, V, loop)
    c.lensa("tamu", f0, loop - 1, ((0.5, -2.3, 1.55), (-0.22, 0.9, 1.55)), ((0.3, -1.85, 1.6), (-0.24, 0.9, 1.62)), 28, 7)
    panggung_awal(c, loop, c.last)
    c.lensa("kembali", loop, c.last, ((-0.3, -2.1, 1.78), (-0.28, 1.0, 1.55)), AWAL, 30, 5.6)
    kt.pasang_mulut(c)
