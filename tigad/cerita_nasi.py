"""Choreography for "Kenapa nasi goreng enaknya pakai nasi semalam?" (story id nasi-semalam).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  the kitchen in the morning: Ratna stirs last night's rice in the wok, the grains hop about one by one;
       Slamet walks in and points at the steaming rice cooker: why not the fresh warm rice?
    1  Slamet: "just to save money?" with gold coins spinning over his head; Ratna half nods, then shakes
       her head and wags a finger: not the main reason
    2  Ratna tries fresh rice: the cooker lid opens in a cloud of steam; in the wok it is one wet lump that
       sticks to the spatula and drops back with a splat; Slamet goes quiet ("...")
    3  cut-away: giant fresh grains, swollen and dotted with water, slide together, stick with sticky
       threads and the middle one breaks under the spatula
    4  giant grains of last night's rice: drier, a last wisp of steam, they hop apart one by one; oil drops
       and spice specks fall and every grain turns golden on its own
    5  back in the kitchen: golden fried rice with egg and spring onion; Slamet eats, holds his plate out
       twice for more; Ratna proud
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Ratna and Slamet wave from the kitchen
"""
import math
import random

import bpy
from mathutils import Vector

import dunia as d
import gerak as g
import pustaka as pk

R = math.radians
RX, RY, RF = 0.0, 1.35, 0.0           # Ratna behind the bench, at the stove, facing the camera
SX, SY, SF = 0.95, 0.3, R(-70)        # Slamet in front, to the right, turned toward the stove
STIR = (R(-48), 0, R(6))              # Ratna's right arm with the spatula in the wok
STIR_B = (R(-42), 0, R(-6))
LIFT = (R(-82), 0, R(10))             # the spatula held up
SERVE = (R(-60), 0, R(46))            # the spatula swung over to Slamet's plate
PLATE = (R(-62), 0, R(18))            # Slamet's left arm holding the plate
PLATE_OUT = (R(-86), 0, R(-4))        # the plate held out for more
SPOON_DOWN = (R(-58), 0, R(-26))
SPOON_UP = (R(-122), 0, R(-34))
WOK = (0.0, 0.9, 0.81)                # the top of the oil in the wok
PUTIH = (248, 246, 236)
EMAS = (234, 166, 64)
AIR = (150, 200, 250)


def front(a):
    return Vector((math.sin(a), -math.cos(a), 0))


def hand_point(P, name, arm, rot):
    side = "-1" if arm == "arm_l" else "1"
    P[arm].rotation_euler = rot
    bpy.context.view_layer.update()
    return g.wpos(bpy.data.objects[f"{name}.tangan{side}"])


def rest(P, arm):
    P[arm].rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()


def key_col(m, frames):
    """Key a material's base colour: frames [(frame, rgb)]."""
    b = m.node_tree.nodes["Principled BSDF"]
    for fr, col in frames:
        b.inputs["Base Color"].default_value = d.srgb(col)
        b.inputs["Base Color"].keyframe_insert("default_value", frame=fr)


def stir(arm, f0, f1, every=8):
    """Stirring: the arm rocks between two poses."""
    f, i = f0, 0
    while f < f1:
        d.key(arm, f, rotation_euler=STIR if i % 2 == 0 else STIR_B)
        f += every
        i += 1
    d.key(arm, f1, rotation_euler=STIR)


def grain(name, loc, r, col, parent=None, mat=None, rot=0.0, long=1.9):
    b = d.ball(name, r, loc, col, (long, 1, 0.9), parent, line=r * 0.06, seg=20, rough=0.7, rot=(0, 0, rot))
    if mat:
        b.data.materials[0] = mat
    return b


def build(c):
    END = c.last
    for ob in bpy.data.objects:            # the kerupuk props of the shared kitchen are not in this story
        if ob.name.startswith(("toples_kerupuk", "mentah", "bakul", "matang")):
            ob.hide_render = True
            ob.hide_viewport = True
    ratna = d.person("Ratna", dict(d.LOOK["warga_d"], shirt=(92, 168, 152), pants=(150, 84, 96)), (RX, RY, 0),
                     facing=RF)
    slamet = d.person("Slamet", dict(d.LOOK["warga_a"], shirt=(232, 196, 70), pants=(70, 80, 110)),
                      (SX, SY, 0), facing=SF)
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"ratna": ratna, "slamet": slamet, "mbah": mbah}
    for P, ph in ((ratna, 0.0), (slamet, 1.7), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"ratna": [], "slamet": []}

    # the spatula in Ratna's right hand, its blade down in the wok
    h = hand_point(ratna, "Ratna", "arm_r", STIR)
    blade = Vector((WOK[0] + 0.06, WOK[1] - 0.02, WOK[2] + 0.03))
    c.spat = d.empty("sutil", tuple(h))
    v = blade - h
    mid = h + v * 0.5
    gg = d.cyl("sutil.gagang", 0.011, v.length + 0.08, tuple(mid), (120, 78, 46), c.spat, verts=10, line=0.003)
    gg.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    sb = d.box("sutil.daun", (0.12, 0.1, 0.008), tuple(blade), (186, 188, 194), c.spat, bevel=0.004, line=0.003,
               rot=(R(-20), 0, 0))
    sb.data.materials[0] = d.mat("sutil", (190, 192, 198), 0.2, metal=0.8)
    d.keep(c.spat, ratna["arm_r"])
    c.blade = blade
    # the stuck lump that rides up on the blade in line 2
    c.lump_up = _lump("gumpal_sutil", (blade.x, blade.y, blade.z + 0.05), 0.8)
    d.keep(c.lump_up, ratna["arm_r"])
    rest(ratna, "arm_r")

    # last night's rice in the wok: separate grains that hop when stirred
    c.gm = d.mat("butir_nasi", PUTIH, 0.55)
    c.rice = d.empty("nasi_wajan", WOK)
    rr = random.Random(3)
    c.grains = []
    for k in range(96):
        a = rr.uniform(0, 2 * math.pi)
        rad = math.sqrt(rr.uniform(0, 1)) * 0.19
        lay = k // 48
        p = (WOK[0] + math.cos(a) * rad, WOK[1] + math.sin(a) * rad, WOK[2] + 0.012 + lay * 0.018 - rad * 0.05)
        c.grains.append(grain(f"butir{k}", p, 0.012, PUTIH, c.rice, c.gm, rr.uniform(0, 3.2)))
    # egg and spring onion that join it in line 5
    c.extras = d.empty("isian", WOK)
    em = d.mat("telur", (252, 214, 70), 0.5)
    om = d.mat("daun_bawang", (90, 170, 70), 0.5)
    for k in range(16):
        a = rr.uniform(0, 2 * math.pi)
        rad = math.sqrt(rr.uniform(0, 1)) * 0.17
        p = (WOK[0] + math.cos(a) * rad, WOK[1] + math.sin(a) * rad, WOK[2] + 0.05)
        if k % 2:
            b = d.ball(f"telur{k}", 0.018, p, (252, 214, 70), (1.3, 1, 0.6), c.extras, line=0.002, seg=12)
            b.data.materials[0] = em
        else:
            b = d.cyl(f"daunbawang{k}", 0.008, 0.02, p, (90, 170, 70), c.extras, verts=10, line=0.002,
                      rot=(R(90), 0, rr.uniform(0, 3)))
            b.data.materials[0] = om
    # the fresh-rice lump that sits in the wok in line 2
    c.lump = _lump("gumpal", (WOK[0] - 0.02, WOK[1], WOK[2] + 0.04), 1.0)
    # the rice cooker on the bench to the left, and the bowl the rice came from
    c.cooker = _cooker((-0.75, 0.86))
    bx, by = 0.5, 0.78
    bowl = d.empty("mangkuk_semalam", (bx, by, 0.55))
    d.cyl("mangkuk_semalam.badan", 0.085, 0.07, (bx, by, 0.59), (236, 236, 230), bowl, r2=0.12, verts=32,
          line=0.003)
    d.ball("mangkuk_semalam.sisa", 0.07, (bx, by, 0.62), PUTIH, (1, 1, 0.4), bowl, line=0.002)
    # Slamet's plate (left hand) and spoon (right hand) for line 5
    hp = hand_point(slamet, "Slamet", "arm_l", PLATE)
    pc = hp + front(SF) * 0.06 + Vector((0, 0, 0.05))
    c.plate = d.empty("piring", tuple(pc))
    d.cyl("piring.alas", 0.13, 0.014, tuple(pc), (246, 246, 240), c.plate, r2=0.15, verts=36, line=0.004)
    c.heap = d.empty("piring.nasi", (pc.x, pc.y, pc.z + 0.01), c.plate)
    hm = d.mat("nasi_goreng", EMAS, 0.6)
    for k in range(7):
        a = k * 2 * math.pi / 7
        b = d.ball(f"piring.gunung{k}", 0.045, (pc.x + math.cos(a) * 0.04, pc.y + math.sin(a) * 0.04,
                                                pc.z + 0.03), EMAS, (1, 1, 0.65), c.heap, line=0.003, seg=16)
        b.data.materials[0] = hm
    tb = d.ball("piring.telur", 0.03, (pc.x, pc.y, pc.z + 0.07), (252, 214, 70), (1.2, 1, 0.5), c.heap, line=0.003)
    tb.data.materials[0] = em
    d.keep(c.plate, slamet["arm_l"])
    rest(slamet, "arm_l")
    hs = hand_point(slamet, "Slamet", "arm_r", SPOON_DOWN)
    c.spoon = d.empty("sendok", tuple(hs))
    d.cyl("sendok.gagang", 0.008, 0.16, (hs.x, hs.y, hs.z + 0.06), (200, 204, 210), c.spoon, verts=10, line=0.002,
          rot=(R(-30), 0, 0))
    sp = d.ball("sendok.kepala", 0.03, (hs.x, hs.y - 0.07, hs.z + 0.13), (200, 204, 210), (1, 1.3, 0.35), c.spoon,
                line=0.002)
    sp.data.materials[0] = d.mat("sendok", (205, 208, 214), 0.15, metal=0.8)
    si = d.ball("sendok.isi", 0.022, (hs.x, hs.y - 0.07, hs.z + 0.14), EMAS, (1, 1.2, 0.5), c.spoon, line=0)
    si.data.materials[0] = hm
    d.keep(c.spoon, slamet["arm_r"])
    rest(slamet, "arm_r")

    _buka(c, ratna, slamet)
    _tebak(c, ratna, slamet)
    _tebak2(c, ratna, slamet)
    _jawab(c)
    _jawab2(c)
    _hasil(c, ratna, slamet)
    g.mbah_part(c, mbah)
    _outro(c, ratna, slamet, mbah)
    g.blinks(c, {"ratna": (ratna, 30, 97), "slamet": (slamet, 20, 83)})


def _lump(name, loc, s):
    """One wet sticky lump of fresh rice: fused blobs with a few grain shapes on the outside."""
    root = d.empty(name, loc)
    m = d.mat(name, (244, 244, 238), 0.2, spec=0.6)
    rr = random.Random(11)
    for k in range(7):
        off = (rr.uniform(-0.05, 0.05) * s, rr.uniform(-0.05, 0.05) * s, rr.uniform(0, 0.03) * s)
        b = d.ball(f"{name}.b{k}", rr.uniform(0.045, 0.06) * s, (loc[0] + off[0], loc[1] + off[1], loc[2] + off[2]),
                   (244, 244, 238), (1.2, 1, 0.8), root, line=0.003, seg=16)
        b.data.materials[0] = m
    for k in range(10):
        a = rr.uniform(0, 2 * math.pi)
        p = (loc[0] + math.cos(a) * 0.08 * s, loc[1] + math.sin(a) * 0.07 * s, loc[2] + rr.uniform(0.0, 0.05) * s)
        grain(f"{name}.g{k}", p, 0.012 * s, (250, 250, 244), root, m, a)
    return root


def _cooker(xy):
    """A white rice cooker with a pink band, a red light and a lid on a back hinge."""
    x, y = xy
    root = d.empty("magic_com", (x, y, 0.55))
    d.cyl("magic_com.badan", 0.16, 0.2, (x, y, 0.65), (246, 246, 242), root, verts=40, line=0.005, bevel=0.02)
    d.cyl("magic_com.sabuk", 0.163, 0.03, (x, y, 0.705), (232, 120, 146), root, verts=40, line=0.003)
    lamp = d.ball("magic_com.lampu", 0.014, (x + 0.05, y - 0.158, 0.62), (255, 60, 40), parent=root, line=0)
    lamp.data.materials[0] = d.mat("lampu_masak", (255, 60, 40), 0.3, emit=3.0)
    d.box("magic_com.tombol", (0.04, 0.02, 0.03), (x - 0.03, y - 0.16, 0.62), (232, 120, 146), root, bevel=0.005,
          line=0.002)
    hinge = d.empty("magic_com.engsel", (x, y + 0.16, 0.75), root)
    d.ball("magic_com.tutup", 0.16, (x, y, 0.75), (246, 246, 242), (1, 1, 0.38), hinge, line=0.005)
    d.box("magic_com.gagang", (0.08, 0.03, 0.025), (x, y - 0.02, 0.815), (200, 200, 204), hinge, bevel=0.008,
          line=0.003)
    nasi = d.ball("magic_com.nasi", 0.15, (x, y, 0.74), (252, 252, 248), (1, 1, 0.25), root, line=0.003)
    nasi.data.materials[0] = d.mat("nasi_baru", (252, 252, 248), 0.3, spec=0.6)
    return {"root": root, "hinge": hinge, "top": (x, y, 0.8)}


def hop(grains, f0, f1, seed, hi=0.07, every=10):
    """Grains jump up one by one and land, each on its own beat."""
    rr = random.Random(seed)
    for gr in grains:
        base = tuple(gr.location)
        rot = gr.rotation_euler.z
        f = f0 + rr.randint(0, every)
        d.key(gr, f0, location=base)
        while f < f1 - 8:
            up = rr.uniform(0.3, 1.0) * hi
            d.key(gr, f, location=base)
            d.key(gr, f + 3, location=(base[0], base[1], base[2] + up), rotation_euler=(0, rr.uniform(-1, 1), rot))
            d.key(gr, f + 6, location=base, rotation_euler=(0, 0, rot + rr.uniform(-0.6, 0.6)))
            f += every + rr.randint(2, every)
        d.key(gr, f1, location=base)


# --- 0 buka: last night's rice in the wok; Slamet points at the rice cooker -------------------------
def _buka(c, ratna, slamet):
    f = lambda u: c.at(0, u)
    arm = ratna["arm_r"]
    d.key(arm, 1, rotation_euler=STIR)
    stir(arm, 1, f(0.9))
    hop(c.grains, 1, f(0.95), seed=1)
    d.key(c.rice, 1, rotation_euler=(0, 0, 0))
    d.key(c.rice, f(1.0), rotation_euler=(0, 0, R(50)))
    g.appear(c.lump, c.at(2, 0.22), c.at(2, 0.95))
    g.appear(c.lump_up, c.at(2, 0.42), c.at(2, 0.6))
    g.appear(c.extras, c.at(5, 0.0) - 8)
    pk.puff("uap_wajan", (WOK[0], WOK[1], WOK[2] + 0.05), f(0.04), n=5, s=0.3, seed=2, rise=0.9)
    pk.pop_text("semalam", "nasi semalam", (0.3, 0.6, 1.28), 0.075, (240, 140, 60), f(0.08), f(0.22),
                cam=(0.3, -0.45, 1.55), emit=0.8)
    g.happy(ratna, f(0.06), f(0.3))
    c.hold["ratna"].append((f(0.03), f(0.32)))
    # Slamet walks in from the front right and stops by the bench
    p0, p1 = (SX + 0.9, SY - 1.4), (SX, SY)
    root = slamet["root"]
    d.key(root, 1, location=(p0[0], p0[1], 0), rotation_euler=(0, 0, g.heading(p1[0] - p0[0], p1[1] - p0[1])))
    g.walk(slamet, f(0.22), f(0.5), p0, p1)
    g.turn(slamet, f(0.5), f(0.56), SF)
    # the cooker steams and glows
    pk.puff("uap_magic", (c.cooker["top"][0], c.cooker["top"][1], 0.86), f(0.52), n=5, s=0.3, seed=4, rise=0.9)
    pk.pop_text("anget", "masih anget!", (-0.55, 0.6, 1.58), 0.2, (230, 110, 60), f(0.62), f(1.0) + 6,
                cam=(0.1, -2.9, 1.6), emit=0.8)
    g.surprise(slamet, f(0.56), f(0.6), f(0.62), f(0.66), arms=False)
    g.point_at(slamet, f(0.6), f(0.96), arm="arm_l")
    d.talk(slamet, f(0.6), f(0.98), c.fps, 1.0)
    g.frown(slamet, f(0.66), f(0.98))
    # cameras
    c.shot("wajan", 1, [(1, (0.32, -0.5, 1.55), (0.0, 1.0, 1.1)),
                        (f(0.24), (0.26, -0.35, 1.5), (0.0, 1.0, 1.08))], 30, 4.0)
    c.shot("pagi", f(0.24), [(f(0.24), (0.45, -2.6, 1.55), (0.35, 0.8, 1.1)),
                             (f(0.56), (0.4, -2.4, 1.55), (0.35, 0.8, 1.1))], 28, 4.0)
    c.shot("protes", f(0.56), [(f(0.56), (0.1, -2.9, 1.6), (0.05, 0.7, 1.05)),
                               (f(1.0) + 8, (0.1, -2.7, 1.58), (0.05, 0.7, 1.05))], 26, 4.0)


# --- 1 tebak: "just to save money?" -------------------------------------------------------------
def _tebak(c, ratna, slamet):
    f = lambda u: c.at(1, u)
    arm = ratna["arm_r"]
    d.key(arm, f(0.0), rotation_euler=STIR)
    d.talk(slamet, f(0.02), f(0.4), c.fps, 1.0)
    g.happy(slamet, f(0.08), f(0.45))
    c.hold["slamet"].append((f(0.05), f(0.48)))
    # gold coins spin over his head
    hd = (SX - 0.05, SY - 0.05, 2.05)
    cm = d.mat("koin", (244, 192, 52), 0.3, metal=0.6, emit=0.5)
    for k in range(3):
        loc = (hd[0] - 0.22 + k * 0.22, hd[1], hd[2] + (0.08 if k == 1 else 0.0))
        coin = d.empty(f"koin{k}", loc)
        cy = d.cyl(f"koin{k}.badan", 0.075, 0.016, loc, (244, 192, 52), coin, rot=(R(90), 0, 0), verts=28,
                   line=0.003)
        cy.data.materials[0] = cm
        t = pk.text(f"koin{k}.rp", "Rp", (loc[0], loc[1] - 0.01, loc[2]), 0.05, (170, 110, 20), emit=0.3)
        t.parent = coin
        t.matrix_parent_inverse = coin.matrix_world.inverted()
        a = f(0.06) + k * 4
        d.key(coin, 1, scale=(0, 0, 0))
        d.key(coin, a - 1, scale=(0, 0, 0), rotation_euler=(0, 0, 0))
        d.key(coin, a + 4, scale=(1.3, 1.3, 1.3))
        d.key(coin, a + 7, scale=(1, 1, 1))
        d.key(coin, f(0.66), rotation_euler=(0, 0, R(720)), scale=(1, 1, 1))
        d.key(coin, f(0.72), scale=(0, 0, 0))
    # Ratna: a half nod ("a bit"), then no, with a wagging finger
    g.nod(ratna, f(0.4), f(0.56), n=1)
    g.shake_head(ratna, f(0.6), f(0.92), n=4, ang=16)
    la = ratna["arm_l"]
    d.key(la, f(0.58), rotation_euler=(0, 0, 0))
    d.key(la, f(0.64), rotation_euler=(R(-35), R(140), 0))
    for i, u in enumerate((0.7, 0.76, 0.82, 0.88)):
        d.key(la, f(u), rotation_euler=(R(-35), R(140), R(16 if i % 2 else -16)))
    d.key(la, f(1.0) + 4, rotation_euler=(0, 0, 0))
    d.talk(ratna, f(0.6), f(0.96), c.fps, 0.8)
    # cameras: Slamet with the coins, then Ratna
    sv = Vector((SX, SY, 1.5)) + front(SF) * 1.75 + Vector((0.25, 0, 0))
    c.shot("hemat", f(0.0) - 6, [(f(0.0) - 6, tuple(sv), (SX - 0.05, SY, 1.55)),
                                 (f(0.56), tuple(sv - front(SF) * 0.15), (SX - 0.05, SY, 1.58))], 30, 3.0)
    c.shot("bukan", f(0.56), [(f(0.56), (RX + 0.15, RY - 1.85, 1.55), (RX, RY, 1.25)),
                              (f(1.0) + 8, (RX + 0.12, RY - 1.7, 1.55), (RX, RY, 1.27))], 32, 3.0)


# --- 2 tebak2: fresh rice is one wet lump ---------------------------------------------------------
def _tebak2(c, ratna, slamet):
    f = lambda u: c.at(2, u)
    arm = ratna["arm_r"]
    # the cooker lid swings open in a cloud of steam
    hinge = c.cooker["hinge"]
    d.key(hinge, 1, rotation_euler=(0, 0, 0))
    d.key(hinge, f(0.03), rotation_euler=(0, 0, 0))
    d.key(hinge, f(0.09), rotation_euler=(R(-78), 0, 0))
    d.key(hinge, f(0.2), rotation_euler=(R(-78), 0, 0))
    d.key(hinge, f(0.24), rotation_euler=(0, 0, 0))
    x, y, z = c.cooker["top"]
    pk.puff("uap_buka", (x, y, z + 0.02), f(0.07), n=7, s=0.4, seed=7, rise=1.2)
    pk.pop_text("nasibaru", "nasi baru", (x, y - 0.25, z + 0.42), 0.09, (220, 120, 60), f(0.08), f(0.22),
                cam=(x + 0.3, y - 1.4, 1.35), emit=0.8)
    # the old grains go out of the wok while we look at the cooker; the lump comes in
    g.show(c.rice, [(f(0.2), False), (c.at(5, 0.0) - 8, True)])
    d.key(arm, f(0.0), rotation_euler=STIR)
    stir(arm, f(0.24), f(0.36), every=6)
    for k, u in enumerate((0.25, 0.29, 0.33)):
        d.key(c.lump, f(u), scale=(1, 1, 1))
        d.key(c.lump, f(u) + 2, scale=(1.08, 1.08, 0.9))
        d.key(c.lump, f(u) + 4, scale=(1, 1, 1))
    pk.puff("uap_gumpal", (WOK[0], WOK[1], WOK[2] + 0.08), f(0.24), n=4, s=0.3, seed=8, rise=0.9)
    # it comes up stuck to the spatula and shakes; it will not fall off, then drops back with a splat
    d.key(arm, f(0.4), rotation_euler=STIR)
    d.key(arm, f(0.45), rotation_euler=LIFT)
    for i, u in enumerate((0.48, 0.51, 0.54, 0.57)):
        d.key(arm, f(u), rotation_euler=(LIFT[0], 0, LIFT[2] + R(12 if i % 2 else -12)))
    d.key(arm, f(0.6), rotation_euler=LIFT)
    d.key(arm, f(0.64), rotation_euler=STIR)
    pk.pop_text("lengket", "LENGKET!", (WOK[0] + 0.06, WOK[1] - 0.2, 1.22), 0.08, (230, 90, 60), f(0.47), f(0.62),
                cam=(0.2, -0.25, 1.55), emit=0.8)
    d.key(c.lump, f(0.6), scale=(1, 1, 1))
    d.key(c.lump, f(0.62), scale=(1.4, 1.4, 0.5))
    d.key(c.lump, f(0.66), scale=(1.25, 1.25, 0.65))
    d.key(c.lump, f(0.93), scale=(1.25, 1.25, 0.65))
    pk.pop_text("plok", "plok", (WOK[0] + 0.2, WOK[1] - 0.2, 1.0), 0.08, (150, 150, 160), f(0.61), f(0.7),
                cam=(0.2, -0.25, 1.55), emit=0.6)
    g.frown(ratna, f(0.46), f(0.64))
    # Slamet goes quiet
    for e in slamet["eyes"]:
        d.key(e, f(0.66), scale=(1, 1, 1))
        d.key(e, f(0.7), scale=(1.05, 1, 0.45))
        d.key(e, f(1.0) + 6, scale=(1.05, 1, 0.45))
        d.key(e, f(1.0) + 10, scale=(1, 1, 1))
    c.hold["slamet"].append((f(0.66), f(1.0) + 10))
    g.sweat(slamet, "Slamet", f(0.72), f(1.0) + 6, seed=3)
    for k in range(3):
        dot = d.ball(f"titik{k}", 0.03, (SX - 0.15 + k * 0.1, SY - 0.2, 2.05), (60, 60, 70), line=0, seg=12)
        g.appear(dot, f(0.72) + k * 6, f(1.0) + 6)
    # cameras: the cooker, the wok, Slamet
    c.shot("magic", f(0.0) - 6, [(f(0.0) - 6, (x + 0.35, y - 1.35, 1.3), (x, y, 0.85)),
                                 (f(0.22), (x + 0.3, y - 1.2, 1.3), (x, y, 0.88))], 32, 3.5)
    c.shot("gumpal", f(0.22), [(f(0.22), (0.2, -0.25, 1.55), (0.0, 0.9, 0.95)),
                               (f(0.66), (0.17, -0.12, 1.52), (0.0, 0.9, 0.98))], 32, 4.0)
    sv = Vector((SX, SY, 1.5)) + front(SF) * 1.7 + Vector((0.2, 0, 0))
    c.shot("diam", f(0.66), [(f(0.66), tuple(sv), (SX - 0.05, SY, 1.5)),
                             (f(1.0) + 8, tuple(sv - front(SF) * 0.2), (SX - 0.05, SY, 1.52))], 32, 3.0)


# --- 3 jawab: fresh grains, swollen with water, stick and break -------------------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    yy = y0
    gz = zt + 0.13
    wm = d.mat("butir_basah", (246, 246, 240), 0.15, spec=0.7)
    dm = pk.clear("titik_air", AIR, 0.7, 0.04, emit=0.4)
    sm = pk.clear("lapisan_lengket", (255, 255, 250), 0.35, 0.05, emit=0.2)
    xs = [x0 - 0.38, x0, x0 + 0.38]
    rr = random.Random(21)
    roots = []
    for k, gx in enumerate(xs):
        root = d.empty(f"butir_baru{k}", (gx, yy, gz))
        grain(f"butir_baru{k}.isi", (gx, yy, gz), 0.11, (246, 246, 240), root, wm, rot=R(8 * (k - 1)))
        coat = d.ball(f"butir_baru{k}.lapis", 0.122, (gx, yy, gz), (255, 255, 250), (1.9, 1, 0.9), root, line=0,
                      seg=20, rot=(0, 0, R(8 * (k - 1))))
        coat.data.materials[0] = sm
        for j in range(7):
            a = rr.uniform(0, 2 * math.pi)
            p = (gx + math.cos(a) * 0.18, yy - 0.1 + math.sin(a) * 0.02, gz + rr.uniform(-0.03, 0.08))
            dd = d.ball(f"butir_baru{k}.air{j}", rr.uniform(0.018, 0.028), p, AIR, parent=root, line=0, seg=12)
            dd.data.materials[0] = dm
        t = f(0.02) + k * 4
        d.key(root, 1, scale=(0, 0, 0))
        d.key(root, t - 1, scale=(0, 0, 0), location=(gx, yy, gz))
        d.key(root, t + 4, scale=(1.25, 1.25, 1.25))
        d.key(root, t + 7, scale=(1, 1, 1))
        d.key(root, f(0.14), scale=(1, 1, 1))
        d.key(root, f(0.3), scale=(1.15, 1.15, 1.12))
        roots.append(root)
    cam = (x0, yy - 1.9, zt + 0.75)
    pk.pop_text("j_baru", "nasi BARU", (x0, yy + 0.1, zt + 0.62), 0.1, (230, 120, 60), f(0.03), f(0.3), cam=cam,
                emit=0.9)
    pk.pop_text("j_air", "banyak AIR", (x0, yy + 0.1, zt + 0.48), 0.09, (80, 160, 240), f(0.12), f(0.36), cam=cam,
                emit=0.9)
    # they slide together and stick: sticky threads between them
    for k, gx in ((0, x0 - 0.38), (2, x0 + 0.38)):
        nx = x0 - 0.27 if k == 0 else x0 + 0.27
        d.key(roots[k], f(0.36), location=(gx, yy, gz))
        d.key(roots[k], f(0.46), location=(nx, yy, gz))
    for k, sx in enumerate((x0 - 0.135, x0 + 0.135)):
        for j, dz in enumerate((-0.03, 0.03)):
            th = d.cyl(f"benang{k}{j}", 0.01, 0.12, (sx, yy - 0.02, gz + dz), (255, 255, 250), rot=(0, R(90), 0),
                       verts=10, line=0)
            th.data.materials[0] = sm
            g.appear(th, f(0.47) + j * 3, f(0.68))
    pk.pop_text("j_lengket", "permukaannya LENGKET", (x0, yy + 0.1, zt + 0.58), 0.085, (240, 140, 60), f(0.42),
                f(0.66), cam=cam, emit=0.9)
    # the spatula presses and the middle one breaks in two
    sp = d.empty("sutil_besar", (x0 + 0.05, yy, gz + 0.75))
    b = d.box("sutil_besar.daun", (0.42, 0.3, 0.02), (x0 + 0.05, yy, gz + 0.75), (186, 188, 194), sp, bevel=0.01,
              line=0.004, rot=(0, R(-12), 0))
    b.data.materials[0] = d.mat("sutil_lab", (190, 192, 198), 0.2, metal=0.8)
    d.cyl("sutil_besar.gagang", 0.022, 0.9, (x0 + 0.6, yy, gz + 1.05), (120, 78, 46), sp, rot=(0, R(58), 0),
          verts=12, line=0.004)
    d.key(sp, 1, location=(x0 + 0.05, yy, gz + 0.75), scale=(0, 0, 0))
    d.key(sp, f(0.56), scale=(0, 0, 0))
    d.key(sp, f(0.6), scale=(1, 1, 1))
    d.key(sp, f(0.84), scale=(1, 1, 1))
    d.key(sp, f(0.88), scale=(0, 0, 0))
    d.key(sp, f(0.62), location=(x0 + 0.05, yy, gz + 0.75))
    d.key(sp, f(0.7), location=(x0 + 0.05, yy, gz + 0.14))
    d.key(sp, f(0.76), location=(x0 + 0.05, yy, gz + 0.14))
    d.key(sp, f(0.84), location=(x0 + 0.05, yy, gz + 0.75))
    mid = roots[1]
    d.key(mid, f(0.69), scale=(1.15, 1.15, 1.12))
    d.key(mid, f(0.7), scale=(0, 0, 0))
    halves = []
    for s in (-1, 1):
        hr = d.empty(f"belahan{s}", (x0 + s * 0.06, yy, gz))
        hb = d.ball(f"belahan{s}.isi", 0.11, (x0 + s * 0.06, yy, gz), (246, 246, 240), (0.95, 1, 0.7), hr,
                    line=0.006, seg=20)
        hb.data.materials[0] = wm
        d.key(hr, 1, scale=(0, 0, 0))
        d.key(hr, f(0.7) - 1, scale=(0, 0, 0), location=(x0 + s * 0.06, yy, gz), rotation_euler=(0, 0, 0))
        d.key(hr, f(0.7), scale=(1.1, 1.1, 1.1))
        d.key(hr, f(0.78), location=(x0 + s * 0.1, yy - 0.04, gz - 0.03), rotation_euler=(0, R(-22 * s), 0))
        halves.append(hr)
    rc = random.Random(4)
    for k in range(9):
        cr = d.ball(f"remah{k}", rc.uniform(0.015, 0.03), (x0, yy - 0.05, gz), (246, 246, 240), line=0, seg=10)
        cr.data.materials[0] = wm
        e = (x0 + rc.uniform(-0.3, 0.3), yy - rc.uniform(0.05, 0.25), zt + 0.03)
        d.key(cr, 1, scale=(0, 0, 0))
        d.key(cr, f(0.7) - 1, scale=(0, 0, 0), location=(x0, yy - 0.05, gz))
        d.key(cr, f(0.7), scale=(1, 1, 1))
        d.key(cr, f(0.78), location=(e[0], e[1], e[2] + 0.08))
        d.key(cr, f(0.82), location=e)
    pk.pop_text("j_hancur", "menempel & HANCUR", (x0, yy + 0.1, zt + 0.62), 0.07, (230, 80, 60), f(0.72),
                f(1.0) + 6, cam=cam, emit=0.9)
    # everything goes before the next line
    for ob in roots + halves:
        d.key(ob, f(1.0) + 6, scale=tuple(ob.scale))
        d.key(ob, f(1.0) + 7, scale=(0, 0, 0))
    for k in range(9):
        cr = bpy.data.objects[f"remah{k}"]
        d.key(cr, f(1.0) + 6, scale=(1, 1, 1))
        d.key(cr, f(1.0) + 7, scale=(0, 0, 0))
    # cameras
    c.shot("butir", f(0.0) - 8, [(f(0.0) - 8, cam, (x0, yy, zt + 0.2)),
                                 (f(0.56), (x0 + 0.05, yy - 1.75, zt + 0.72), (x0, yy, zt + 0.2))], 32, 5.0)
    c.shot("hancur", f(0.56), [(f(0.56), (x0 + 0.15, yy - 1.45, zt + 0.62), (x0, yy, zt + 0.18)),
                               (f(1.0) + 8, (x0 + 0.1, yy - 1.3, zt + 0.58), (x0, yy, zt + 0.16))], 32, 5.0)


# --- 4 jawab2: last night's grains, dry and apart, each coated in oil and spice ---------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    yy = y0
    gz = zt + 0.11
    spots = [(x0 - 0.42, yy + 0.08), (x0 - 0.14, yy - 0.12), (x0 + 0.14, yy + 0.1), (x0 + 0.42, yy - 0.08),
             (x0, yy + 0.32)]
    cm = pk.clear("selimut_minyak", (250, 190, 70), 0.45, 0.05, emit=0.3)
    roots, mats = [], []
    for k, (gx, gy) in enumerate(spots):
        root = d.empty(f"butir_lama{k}", (gx, gy, gz))
        m = d.mat(f"butir_lama{k}", (240, 236, 222), 0.9)
        grain(f"butir_lama{k}.isi", (gx, gy, gz), 0.095, (240, 236, 222), root, m, rot=R(25 * k - 40))
        coat = d.ball(f"butir_lama{k}.selimut", 0.104, (gx, gy, gz), (250, 190, 70), (1.9, 1, 0.9), root, line=0,
                      seg=20, rot=(0, 0, R(25 * k - 40)))
        coat.data.materials[0] = cm
        coat.scale = (0, 0, 0)
        d.key(coat, 1, scale=(0, 0, 0))
        d.key(coat, f(0.62) + k * 3, scale=(0, 0, 0))
        d.key(coat, f(0.7) + k * 3, scale=(1.9, 1, 0.9))
        t = f(0.02) + k * 3
        d.key(root, 1, scale=(0, 0, 0))
        d.key(root, t - 1, scale=(0, 0, 0), location=(gx, gy, gz))
        d.key(root, t + 4, scale=(1.25, 1.25, 1.25))
        d.key(root, t + 7, scale=(1, 1, 1))
        key_col(m, [(1, (240, 236, 222)), (f(0.6) + k * 3, (240, 236, 222)), (f(0.74) + k * 3, EMAS)])
        roots.append(root)
        mats.append(m)
    cam = (x0, yy - 1.9, zt + 0.8)
    pk.pop_text("j2_lama", "nasi SEMALAM", (x0, yy + 0.25, zt + 0.66), 0.1, (90, 90, 170), f(0.03), f(0.3),
                cam=cam, emit=0.9)
    pk.pop_text("j2_kering", "lebih kering", (x0, yy + 0.25, zt + 0.52), 0.09, (200, 150, 70), f(0.1), f(0.3),
                cam=cam, emit=0.9)
    for k, (gx, gy) in enumerate(spots[:3]):
        pk.puff(f"uap_kering{k}", (gx, gy, gz + 0.08), f(0.1) + k * 6, n=3, s=0.3, seed=30 + k, rise=0.4)
    # stirred, they hop and land apart, each on its own
    rr = random.Random(8)
    for k, root in enumerate(roots):
        gx, gy = spots[k]
        f0 = f(0.3) + rr.randint(0, 6)
        for j in range(3):
            t = f0 + j * 11
            up = rr.uniform(0.12, 0.22)
            d.key(root, t, location=(gx, gy, gz), rotation_euler=(0, 0, 0))
            d.key(root, t + 4, location=(gx, gy, gz + up), rotation_euler=(rr.uniform(-0.5, 0.5), 0,
                                                                          rr.uniform(-0.8, 0.8)))
            d.key(root, t + 8, location=(gx, gy, gz), rotation_euler=(0, 0, 0))
    pk.pop_text("j2_pisah", "TERPISAH satu-satu", (x0, yy + 0.25, zt + 0.62), 0.09, (90, 160, 100), f(0.32),
                f(0.56), cam=cam, emit=0.9)
    # oil drops and spice specks rain on every grain
    om = pk.clear("tetes_minyak", (250, 190, 70), 0.75, 0.04, emit=0.5)
    for k, (gx, gy) in enumerate(spots):
        dr = d.ball(f"minyak{k}", 0.04, (gx, gy, gz + 0.8), (250, 190, 70), (1, 1, 1.25), line=0.003, seg=16)
        dr.data.materials[0] = om
        t = f(0.56) + k * 3
        d.key(dr, 1, scale=(0, 0, 0))
        d.key(dr, t - 1, scale=(0, 0, 0), location=(gx, gy, gz + 0.8))
        d.key(dr, t, scale=(1, 1, 1))
        d.key(dr, t + 8, location=(gx, gy, gz + 0.09), scale=(1, 1, 1))
        d.key(dr, t + 11, location=(gx, gy, gz + 0.07), scale=(0, 0, 0))
    sm1 = d.mat("bumbu_merah", (210, 60, 40), 0.6)
    sm2 = d.mat("bumbu_coklat", (150, 90, 40), 0.6)
    rs = random.Random(12)
    for k in range(22):
        gx, gy = spots[k % 5]
        p = (gx + rs.uniform(-0.15, 0.15), gy + rs.uniform(-0.05, 0.05))
        sp = d.ball(f"bumbu{k}", 0.012, (p[0], p[1], gz + 0.7), (210, 60, 40), line=0, seg=8)
        sp.data.materials[0] = sm1 if k % 2 else sm2
        t = f(0.66) + rs.randint(0, 14)
        land = gz + 0.075 + rs.uniform(0, 0.03)
        d.key(sp, 1, scale=(0, 0, 0))
        d.key(sp, t - 1, scale=(0, 0, 0), location=(p[0], p[1], gz + 0.7))
        d.key(sp, t, scale=(1, 1, 1))
        d.key(sp, t + 9, location=(p[0], p[1], land))
        d.key(sp, f(1.0) + 6, scale=(1, 1, 1))
        d.key(sp, f(1.0) + 7, scale=(0, 0, 0))
    pk.pop_text("j2_selimut", "minyak & bumbu", (x0, yy + 0.25, zt + 0.66), 0.09, (230, 150, 40), f(0.6),
                f(1.0) + 6, cam=cam, emit=0.9)
    pk.pop_text("j2_selimut2", "menyelimuti tiap butir", (x0, yy + 0.25, zt + 0.54), 0.08, (230, 150, 40),
                f(0.68), f(1.0) + 6, cam=cam, emit=0.9)
    for ob in roots:
        d.key(ob, f(1.0) + 6, scale=(1, 1, 1))
        d.key(ob, f(1.0) + 7, scale=(0, 0, 0))
    # the kitchen rice turns golden while we are away
    key_col(c.gm, [(1, PUTIH), (f(0.5), PUTIH), (f(0.6), EMAS)])
    # cameras
    c.shot("kering", f(0.0) - 8, [(f(0.0) - 8, cam, (x0, yy + 0.08, zt + 0.2)),
                                  (f(0.56), (x0 - 0.05, yy - 1.75, zt + 0.78), (x0, yy + 0.08, zt + 0.2))], 32, 5.0)
    c.shot("selimut", f(0.56), [(f(0.56), (x0 + 0.12, yy - 1.5, zt + 0.72), (x0, yy + 0.08, zt + 0.22)),
                                (f(1.0) + 8, (x0 + 0.08, yy - 1.35, zt + 0.68), (x0, yy + 0.08, zt + 0.2))],
           32, 5.0)


# --- 5 hasil: golden fried rice; Slamet asks for more, twice ------------------------------------------
def _hasil(c, ratna, slamet):
    f = lambda u: c.at(5, u)
    arm = ratna["arm_r"]
    stir(arm, f(0.0) - 8, f(0.16))
    hop(c.grains, f(0.0) - 8, f(0.18), seed=5, hi=0.05)
    pk.puff("uap_jadi", (WOK[0], WOK[1], WOK[2] + 0.06), f(0.02), n=5, s=0.35, seed=9, rise=0.9)
    pk.pop_text("mantap", "pulen,\nbumbunya rata", (0.12, 0.6, 1.3), 0.065, (230, 140, 50), f(0.06),
                f(0.18), cam=(0.3, -0.45, 1.52), emit=0.8)
    # Slamet eats from his plate
    la, ra = slamet["arm_l"], slamet["arm_r"]
    g.show(c.plate, [(f(0.18), True), (c.at("outro", 0.52), False)])
    c.plate.scale = (0, 0, 0)
    d.key(c.plate, 1, scale=(0, 0, 0))
    g.appear(c.spoon, f(0.18), f(0.44))
    d.key(la, f(0.17), rotation_euler=(0, 0, 0))
    d.key(la, f(0.19), rotation_euler=PLATE)
    d.key(ra, f(0.19), rotation_euler=SPOON_DOWN)
    for u0 in (0.22, 0.3):
        d.key(ra, f(u0), rotation_euler=SPOON_DOWN)
        d.key(ra, f(u0) + 6, rotation_euler=SPOON_UP)
        d.key(ra, f(u0) + 10, rotation_euler=SPOON_UP)
        d.key(ra, f(u0) + 16, rotation_euler=SPOON_DOWN)
        d.key(slamet["mouth"], f(u0) + 3, scale=(1.2, 1, 2.2))
        d.key(slamet["mouth"], f(u0) + 9, scale=(1, 1, 0.6))
        d.key(slamet["mouth"], f(u0) + 16, scale=(1, 1, 1))
    d.key(ra, f(0.42), rotation_euler=SPOON_DOWN)
    d.key(ra, f(0.45), rotation_euler=(0, 0, 0))
    g.happy(slamet, f(0.38), f(1.0) + 6)
    c.hold["slamet"].append((f(0.36), f(1.0) + 10))
    # the plate goes out, Ratna's spatula swings over, the heap grows: twice
    heap = c.heap
    for k, u in enumerate((0.48, 0.68)):
        t = f(u)
        d.key(la, t - 6, rotation_euler=PLATE)
        d.key(la, t, rotation_euler=PLATE_OUT)
        d.key(la, t + 14, rotation_euler=PLATE_OUT)
        d.key(la, t + 20, rotation_euler=PLATE)
        d.key(arm, t - 2, rotation_euler=STIR)
        d.key(arm, t + 6, rotation_euler=SERVE)
        d.key(arm, t + 12, rotation_euler=SERVE)
        d.key(arm, t + 18, rotation_euler=STIR)
        s0 = 1.0 + 0.3 * k
        d.key(heap, t + 9, scale=(s0, s0, s0))
        d.key(heap, t + 12, scale=(s0 + 0.4, s0 + 0.4, s0 + 0.45))
        d.key(heap, t + 15, scale=(s0 + 0.3, s0 + 0.3, s0 + 0.3))
        pk.pop_text(f"nambah{k}", "nambah!" if k == 0 else "nambah lagi!", (0.35, SY - 0.15, 2.4), 0.19,
                    (230, 120, 50), t + 4, t + 30, cam=(0.3, -2.9, 1.6), emit=0.8)
    g.proud(ratna, f(0.86), f(1.0) + 6)
    c.hold["ratna"].append((f(0.86), f(1.0) + 10))
    # cameras
    c.shot("jadi", f(0.0) - 8, [(f(0.0) - 8, (0.32, -0.5, 1.55), (0.0, 1.0, 1.1)),
                                (f(0.18), (0.26, -0.35, 1.5), (0.0, 1.0, 1.08))], 30, 4.0)
    sv = Vector((SX, SY, 1.4)) + front(SF) * 2.0 + Vector((0.3, 0, 0))
    c.shot("makan", f(0.18), [(f(0.18), tuple(sv), (SX - 0.05, SY, 1.2)),
                              (f(0.44), tuple(sv - front(SF) * 0.2), (SX - 0.05, SY, 1.22))], 32, 3.0)
    c.shot("nambah", f(0.44), [(f(0.44), (0.3, -2.9, 1.6), (0.45, 0.8, 1.15)),
                               (f(1.0) + 8, (0.28, -2.7, 1.6), (0.45, 0.8, 1.15))], 26, 4.0)


def _outro(c, ratna, slamet, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for P, loc, a in ((ratna, (-0.4, 0.15), R(6)), (slamet, (0.45, 0.2), R(-8))):
        r_ = P["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.0), rotation_euler=(0, 0, a))
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    g.wave(c, ratna, "ratna", f(0.54), c.last, arm="arm_l")
    g.wave(c, slamet, "slamet", f(0.54), c.last, arm="arm_r")
    c.shot("akhir", t, [(t, (0.05, -2.9, 1.5), (0.03, 0.3, 1.1)),
                        (f(1.0) + 12, (0.05, -2.65, 1.48), (0.03, 0.3, 1.1))], 28, 4.0)


def after_smooth(c):
    g.after_smooth(c)
