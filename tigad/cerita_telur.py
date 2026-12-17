"""Choreography for "Kenapa telur asin bisa asin?" (story id telur-asin).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  the kitchen bench: Bu Sri takes a duck egg from the basket, rolls it in a basin of salty clay and sets it
       on a tray with the others; the days go by; Nanang: the shell is whole, how does it get salty?
    1  "you inject the salt?": a big syringe floats over the egg; Bu Sri, hands on hips: no injections
    2  "the duck eats salty food?": a duck on the floor pecks at salt; its fresh egg tastes plain
    3  the lab: one big egg, up close: thousands of tiny pores; inside, a duckling that breathes through them
    4  salt cubes melt into drops of water; the drops creep through the pores; day after day the inside
       gets saltier
    5  the kitchen: the eggs cut in half, the yolks orange, sandy and oily; Nanang eats; it takes patience
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Bu Sri and Nanang wave
"""
import math
import random

import bpy
from mathutils import Vector

import dunia as d
import gerak as g
import pustaka as pk

R = math.radians
SX, SY, SF = 0.0, 1.35, 0.0           # Bu Sri behind the bench
NX, NY, NF = 0.95, 0.3, R(-62)         # Nanang in front, to the right
L_BASKET = (R(-50), 0, R(-34))
L_BOWL = (R(-52), 0, R(10))
R_BOWL = (R(-52), 0, R(-10))
R_TRAY = (R(-50), 0, R(34))
HIPS = (R(-10), R(-35), R(40))         # times the side sign, like gerak.proud
SPOON_DOWN = (R(-58), 0, R(-26))
SPOON_UP = (R(-122), 0, R(-34))
PLATE = (R(-62), 0, R(18))
TELUR = (196, 224, 214)               # a duck egg's pale blue-green
ADONAN = (128, 112, 100)              # salty clay
KUNING = (240, 128, 30)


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


def telur(name, loc, s=1.0, col=TELUR, parent=None, coated=False):
    """A duck egg standing up (about 0.13 tall at s=1); coated: wrapped in salty clay."""
    if coated:
        return d.ball(name, 0.062 * s, loc, ADONAN, (1, 1, 1.25), parent, line=0.004 * s, seg=20, rough=1.0)
    return d.ball(name, 0.052 * s, loc, col, (1, 1, 1.28), parent, line=0.004 * s, seg=20, rough=0.35)


def bebek(name, loc, s=1.0, facing=0.0):
    """A white cartoon duck about 0.55 tall at s=1, its front along -y. Returns root, neck, wings."""
    B = {}
    root = d.empty(name, (0, 0, 0))       # built at the origin, then moved
    B["root"] = root
    white, bill = (246, 244, 236), (246, 150, 40)
    d.ball(f"{name}.badan", 0.16, (0, 0.02, 0.2), white, (0.85, 1.3, 0.78), root, line=0.006, seg=24)
    d.ball(f"{name}.ekor", 0.06, (0, 0.21, 0.27), white, (0.8, 1.0, 1.3), root, line=0.004, seg=16,
           rot=(R(-30), 0, 0))
    B["wings"] = []
    for sx in (-1, 1):
        h = d.empty(f"{name}.sayap{sx}", (0.12 * sx, 0.02, 0.25), root)
        d.ball(f"{name}.sayap{sx}.bulu", 0.1, (0.125 * sx, 0.05, 0.21), (236, 234, 226), (0.3, 1.2, 0.6), h,
               line=0.004, seg=16)
        B["wings"].append(h)
    for sx in (-1, 1):
        d.cyl(f"{name}.kaki{sx}", 0.015, 0.08, (0.05 * sx, -0.01, 0.06), bill, root, verts=10, line=0.003)
        d.box(f"{name}.selaput{sx}", (0.07, 0.08, 0.012), (0.05 * sx, -0.04, 0.008), bill, root, bevel=0.006,
              line=0.002)
    nk = d.empty(f"{name}.leher", (0, -0.12, 0.28), root)
    B["neck"] = nk
    d.ball(f"{name}.leher.bulu", 0.065, (0, -0.15, 0.34), white, (1, 1, 1.5), nk, line=0.004, seg=16)
    d.ball(f"{name}.kepala", 0.08, (0, -0.17, 0.45), white, parent=nk, line=0.005, seg=20)
    d.box(f"{name}.paruh", (0.075, 0.11, 0.026), (0, -0.26, 0.43), bill, nk, bevel=0.012, line=0.003)
    for sx in (-1, 1):
        d.ball(f"{name}.mata{sx}", 0.024, (0.05 * sx, -0.215, 0.47), (255, 255, 255), parent=nk, line=0.003,
               seg=12)
        d.ball(f"{name}.pupil{sx}", 0.013, (0.056 * sx, -0.234, 0.472), (20, 20, 24), parent=nk, line=0, seg=10)
    root.scale = (s, s, s)
    root.location = loc
    root.rotation_euler = (0, 0, facing)
    d.key(root, 1, location=loc, rotation_euler=(0, 0, facing))
    d.key(nk, 1, rotation_euler=(0, 0, 0))
    return B


def suntik(name, loc):
    """A big cartoon syringe standing upright, its needle down at loc."""
    root = d.empty(name, loc)
    glass = pk.clear("suntik_kaca", (220, 236, 246), 0.35, 0.05)
    bar = d.cyl(f"{name}.tabung", 0.045, 0.26, (loc[0], loc[1], loc[2] + 0.22), (220, 236, 246), root, verts=24,
                line=0.004)
    bar.data.materials[0] = glass
    d.cyl(f"{name}.isi", 0.038, 0.16, (loc[0], loc[1], loc[2] + 0.18), (250, 250, 250), root, verts=20, line=0)
    d.cyl(f"{name}.jarum", 0.006, 0.14, (loc[0], loc[1], loc[2] + 0.02), (200, 204, 210), root, verts=8, line=0,
          metal=0.8)
    pl = d.empty(f"{name}.dorong", (loc[0], loc[1], loc[2] + 0.37), root)
    d.cyl(f"{name}.batang", 0.012, 0.2, (loc[0], loc[1], loc[2] + 0.4), (240, 240, 240), pl, verts=10,
          line=0.003)
    d.cyl(f"{name}.jempol", 0.05, 0.015, (loc[0], loc[1], loc[2] + 0.5), (240, 240, 240), pl, verts=24,
          line=0.003)
    for sx in (-1, 1):
        d.box(f"{name}.sayap{sx}", (0.06, 0.03, 0.012), (loc[0] + 0.07 * sx, loc[1], loc[2] + 0.35),
              (240, 240, 240), root, bevel=0.004, line=0.002)
    return root, pl


def build(c):
    END = c.last
    for ob in bpy.data.objects:            # the kerupuk and the stove are not in this story
        if ob.name.startswith(("toples_kerupuk", "mentah", "bakul", "matang", "kompor", "tungku", "dudukan",
                               "api", "wajan", "pegangan", "minyak")):
            ob.hide_render = True
            ob.hide_viewport = True
    sri = d.person("Sri", dict(d.LOOK["warga_c"], shirt=(214, 112, 80), pants=(96, 70, 110)), (SX, SY, 0),
                   facing=SF)
    nanang = d.person("Nanang", dict(d.LOOK["warga_b"], shirt=(240, 200, 90), pants=(60, 70, 90)), (NX, NY, 0),
                      facing=NF)
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"sri": sri, "nanang": nanang, "mbah": mbah}
    for P, ph in ((sri, 0.0), (nanang, 1.7), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"sri": [], "nanang": []}
    TOP = 0.55
    # the props sit under where her hands reach
    hb = hand_point(sri, "Sri", "arm_l", L_BASKET)
    rest(sri, "arm_l")
    hw = hand_point(sri, "Sri", "arm_l", L_BOWL)
    rest(sri, "arm_l")
    ht = hand_point(sri, "Sri", "arm_r", R_TRAY)
    rest(sri, "arm_r")
    bx, by = hb.x, min(1.1, max(0.72, hb.y))
    d.cyl("keranjang_telur", 0.16, 0.12, (bx, by, TOP + 0.06), (200, 160, 90), r2=0.19, rough=0.9, bevel=0.015,
          line=0.004)
    c.basket_eggs = []
    for k, (ox, oy) in enumerate(((0, 0), (0.07, 0.04), (-0.07, 0.03), (0.02, -0.07), (-0.05, -0.05))):
        e = telur(f"telur_keranjang{k}", (bx + ox, by + oy, TOP + 0.17))
        c.basket_eggs.append(e)
    wx, wy = hw.x, min(1.1, max(0.72, hw.y))
    d.cyl("baskom", 0.15, 0.12, (wx, wy, TOP + 0.06), (200, 92, 60), r2=0.18, bevel=0.012, line=0.004)
    d.cyl("baskom.adonan", 0.165, 0.02, (wx, wy, TOP + 0.11), ADONAN, rough=1.0, line=0)
    for k in range(6):
        a = k * 1.1
        d.box(f"garam_baskom{k}", (0.02, 0.02, 0.02), (wx + math.cos(a) * 0.09, wy + math.sin(a) * 0.09,
                                                        TOP + 0.125), (250, 250, 250), bevel=0.003, line=0.0015,
              rot=(a, a * 0.7, 0))
    tx, ty = ht.x, min(1.1, max(0.72, ht.y))
    d.box("nampan", (0.4, 0.3, 0.02), (tx, ty, TOP + 0.01), (150, 110, 70), bevel=0.008, line=0.003)
    c.tray_eggs = []
    for k, (ox, oy) in enumerate(((-0.12, -0.07), (0.0, -0.07), (0.12, -0.07), (-0.12, 0.07), (0.0, 0.07))):
        c.tray_eggs.append(telur(f"telur_nampan{k}", (tx + ox, ty + oy, TOP + 0.1), coated=True))
    c.new_egg = telur("telur_baru_bungkus", (tx + 0.12, ty + 0.07, TOP + 0.1), coated=True)
    c.tray = (tx, ty, TOP)
    # eggs held in her hands
    e = telur("telur_tangan_kiri", (hw.x, hw.y, hw.z - 0.07))
    sri["arm_l"].rotation_euler = L_BOWL
    bpy.context.view_layer.update()
    d.keep(e, sri["arm_l"])
    rest(sri, "arm_l")
    c.egg_l = e
    hr = hand_point(sri, "Sri", "arm_r", R_TRAY)
    c.egg_r = telur("telur_tangan_kanan", (hr.x, hr.y, hr.z - 0.07), coated=True)
    d.keep(c.egg_r, sri["arm_r"])
    rest(sri, "arm_r")
    # Nanang's plate and spoon for line 5
    hp = hand_point(nanang, "Nanang", "arm_l", PLATE)
    pc = hp + front(NF) * 0.06 + Vector((0, 0, 0.05))
    c.plate = d.empty("piring", tuple(pc))
    d.cyl("piring.alas", 0.13, 0.014, tuple(pc), (246, 246, 240), c.plate, r2=0.15, verts=36, line=0.004)
    for k in range(6):
        a = k * 2 * math.pi / 6
        d.ball(f"piring.nasi{k}", 0.04, (pc.x - 0.03 + math.cos(a) * 0.035, pc.y + math.sin(a) * 0.035,
                                         pc.z + 0.025), (250, 250, 244), (1, 1, 0.6), c.plate, line=0.002, seg=14)
    _half("piring.belahan", (pc.x + 0.06, pc.y - 0.01, pc.z + 0.012), 0.8, c.plate)
    d.keep(c.plate, nanang["arm_l"])
    rest(nanang, "arm_l")
    hs = hand_point(nanang, "Nanang", "arm_r", SPOON_DOWN)
    c.spoon = d.empty("sendok", tuple(hs))
    d.cyl("sendok.gagang", 0.008, 0.16, (hs.x, hs.y, hs.z + 0.06), (200, 204, 210), c.spoon, verts=10, line=0.002,
          rot=(R(-30), 0, 0))
    sp = d.ball("sendok.kepala", 0.03, (hs.x, hs.y - 0.07, hs.z + 0.13), (200, 204, 210), (1, 1.3, 0.35), c.spoon,
                line=0.002)
    sp.data.materials[0] = d.mat("sendok", (205, 208, 214), 0.15, metal=0.8)
    d.keep(c.spoon, nanang["arm_r"])
    rest(nanang, "arm_r")
    # the duck and its salt for line 2
    c.duck = bebek("bebek", (0.25, -0.15, 0.0), s=1.0, facing=R(-20))
    c.salt = []
    rr = random.Random(5)
    for k in range(9):
        c.salt.append(d.box(f"garam_lantai{k}", (0.025, 0.025, 0.025),
                            (0.08 + rr.uniform(-0.08, 0.08), -0.42 + rr.uniform(-0.06, 0.06), 0.013),
                            (250, 250, 250), bevel=0.004, line=0.0015, rot=(0, 0, rr.uniform(0, 1.5))))
    c.fresh = telur("telur_segar", (0.42, 0.0, 0.07))
    # the syringe for line 1
    c.syr, c.plunger = suntik("suntikan", (tx, ty - 0.07, TOP + 0.2))
    # the halved eggs for line 5, on a saucer at the front of the bench
    c.saucer = d.empty("lepek", (-0.25, 0.72, TOP))
    d.cyl("lepek.alas", 0.14, 0.014, (-0.25, 0.72, TOP + 0.007), (246, 246, 240), c.saucer, r2=0.16, verts=36,
          line=0.004)
    for k, ox in enumerate((-0.06, 0.06)):
        _half(f"lepek.belahan{k}", (-0.25 + ox, 0.72, TOP + 0.02), 1.0, c.saucer)
    # the lab egg
    _lab_build(c)

    _buka(c, sri, nanang)
    _tebak(c, sri, nanang)
    _tebak2(c, sri, nanang)
    _jawab(c)
    _jawab2(c)
    _hasil(c, sri, nanang)
    g.mbah_part(c, mbah)
    _outro(c, sri, nanang, mbah)
    g.blinks(c, {"sri": (sri, 30, 97), "nanang": (nanang, 20, 83)})


def _half(name, loc, s, parent):
    """Half a salted egg, cut face up: white rim, an orange, sandy, oily yolk."""
    root = d.empty(name, loc, parent)
    w = d.dome(f"{name}.putih", 0.06 * s, loc, (250, 248, 240), (1, 1.3, 0.9), root, line=0.003 * s, seg=32)
    w.rotation_euler = (R(180), 0, 0)
    w.location = (loc[0], loc[1], loc[2] + 0.002)
    ym = d.mat("kuning_masir", KUNING, 0.25, emit=0.15)
    y = d.ball(f"{name}.kuning", 0.034 * s, (loc[0], loc[1], loc[2] + 0.004), KUNING, (1, 1.2, 0.35), root,
               line=0.002 * s, seg=20)
    y.data.materials[0] = ym
    rr = random.Random(int(loc[0] * 1000) % 97)
    for k in range(8):
        a, rad = rr.uniform(0, 6.28), rr.uniform(0, 0.022) * s
        gb = d.ball(f"{name}.butir{k}", 0.006 * s, (loc[0] + math.cos(a) * rad, loc[1] + math.sin(a) * rad * 1.2,
                                                     loc[2] + 0.014 * s), (250, 150, 50), parent=root, line=0,
                    seg=8)
        gb.data.materials[0] = ym
    oil = pk.clear(f"{name}.minyak_m", (255, 190, 60), 0.6, 0.05, emit=0.3)
    o = d.ball(f"{name}.minyak", 0.012 * s, (loc[0] + 0.012 * s, loc[1] - 0.01 * s, loc[2] + 0.014 * s),
               (255, 190, 60), (1.4, 1, 0.3), root, line=0, seg=12)
    o.data.materials[0] = oil
    return root


def _lab_build(c):
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    EG = Vector((x0, y0 + 0.1, zt + 0.47))
    RX_, RZ_ = 0.3, 0.39
    c.EG, c.RX_, c.RZ_ = EG, RX_, RZ_
    c.labroot = d.empty("lab_telur", (x0, y0, zt))
    d.torus("lab_telur.dudukan", 0.16, 0.03, (EG.x, EG.y, zt + 0.06), (200, 160, 90), c.labroot)
    shell = d.ball("lab_telur.cangkang", RX_, tuple(EG), TELUR, (1, 1, RZ_ / RX_), c.labroot, line=0.006, seg=48)
    c.shell_mat = pk.clear("cangkang_tembus", TELUR, 1.0, 0.35)
    shell.data.materials[0] = c.shell_mat
    c.shell = shell
    # the pores: dark dots over the front of the shell
    rr = random.Random(7)
    pm = d.mat("pori", (70, 86, 84), 0.8)
    c.pores = []
    for k in range(130):
        th = math.acos(rr.uniform(-0.92, 0.92))
        ph = rr.uniform(math.radians(200), math.radians(340))
        p = Vector((EG.x + RX_ * math.sin(th) * math.cos(ph) * 0.995, EG.y + RX_ * math.sin(th) * math.sin(ph) * 0.995,
                    EG.z + RZ_ * math.cos(th) * 0.995))
        b = d.ball(f"lab_telur.pori{k}", 0.006, tuple(p), (70, 86, 84), parent=c.labroot, line=0, seg=8)
        b.data.materials[0] = pm
        c.pores.append(p)
    # a duckling inside (line 3) and the yolk (line 4)
    c.duckling = d.empty("anak_bebek", (EG.x, EG.y + 0.04, EG.z - 0.1), c.labroot)
    yel = (250, 214, 70)
    d.ball("anak_bebek.badan", 0.12, (EG.x, EG.y + 0.04, EG.z - 0.12), yel, (1, 1.1, 0.9), c.duckling, line=0.005)
    d.ball("anak_bebek.kepala", 0.085, (EG.x - 0.04, EG.y - 0.04, EG.z + 0.04), yel, parent=c.duckling, line=0.005)
    d.box("anak_bebek.paruh", (0.05, 0.06, 0.018), (EG.x - 0.05, EG.y - 0.12, EG.z + 0.03), (246, 150, 40),
          c.duckling, bevel=0.008, line=0.002)
    for sx in (-1, 1):
        d.box(f"anak_bebek.mata{sx}", (0.03, 0.01, 0.006), (EG.x - 0.04 + 0.035 * sx, EG.y - 0.115, EG.z + 0.07),
              (30, 30, 34), c.duckling, bevel=0.003, line=0)
    c.yolk = d.ball("lab_telur.kuning", 0.15, (EG.x, EG.y, EG.z - 0.04), KUNING, (1, 1, 1.05), c.labroot,
                    line=0.005)
    c.white = d.ball("lab_telur.putih", RX_ * 0.94, tuple(EG), (250, 250, 246), (1, 1, RZ_ / RX_), c.labroot,
                     line=0)
    c.white.data.materials[0] = pk.clear("putih_telur", (250, 250, 246), 0.25, 0.2)
    for ob in (c.labroot,):
        g.show(ob, [(1, False), (c.at(3, 0.0) - 8, True), (c.at(5, 0.0) - 8, False)])
    g.show(c.duckling, [(1, True), (c.at(4, 0.0) - 6, False)])
    g.show(c.yolk, [(1, False), (c.at(4, 0.0) - 6, True)])
    g.show(c.white, [(1, False), (c.at(4, 0.0) - 6, True)])


def _cut(ob, f0):
    """Hide an object at frame f0 (scale to nothing)."""
    d.key(ob, f0 - 1, scale=tuple(ob.scale))
    d.key(ob, f0, scale=(0, 0, 0))


def _pop_in(ob, f0):
    full = tuple(ob.scale)
    d.key(ob, 1, scale=(0, 0, 0))
    d.key(ob, f0 - 1, scale=(0, 0, 0))
    d.key(ob, f0 + 3, scale=tuple(v * 1.2 for v in full))
    d.key(ob, f0 + 6, scale=full)


# --- 0 buka: wrapping the eggs --------------------------------------------------------------------
def _buka(c, sri, nanang):
    f = lambda u: c.at(0, u)
    la, ra = sri["arm_l"], sri["arm_r"]
    # left hand: to the basket, the egg comes up, to the basin, rolled in the clay
    d.key(la, f(0.02), rotation_euler=(0, 0, 0))
    d.key(la, f(0.07), rotation_euler=L_BASKET)
    d.key(la, f(0.1), rotation_euler=L_BASKET)
    d.key(la, f(0.16), rotation_euler=L_BOWL)
    for i, u in enumerate((0.19, 0.22, 0.25)):
        d.key(la, f(u), rotation_euler=(L_BOWL[0] + R(6 if i % 2 else -4), 0, L_BOWL[2]))
    d.key(la, f(0.28), rotation_euler=L_BOWL)
    d.key(la, f(0.33), rotation_euler=(0, 0, 0))
    _cut(c.basket_eggs[3], f(0.1))
    g.show(c.egg_l, [(1, False), (f(0.1), True), (f(0.27), False)])
    c.egg_l.scale = (0, 0, 0)
    d.key(c.egg_l, 1, scale=(0, 0, 0))
    # right hand joins at the basin, takes the wrapped egg to the tray
    d.key(ra, f(0.17), rotation_euler=(0, 0, 0))
    d.key(ra, f(0.22), rotation_euler=R_BOWL)
    d.key(ra, f(0.27), rotation_euler=R_BOWL)
    d.key(ra, f(0.34), rotation_euler=R_TRAY)
    d.key(ra, f(0.38), rotation_euler=R_TRAY)
    d.key(ra, f(0.43), rotation_euler=(0, 0, 0))
    g.show(c.egg_r, [(1, False), (f(0.27), True), (f(0.38), False)])
    c.egg_r.scale = (0, 0, 0)
    d.key(c.egg_r, 1, scale=(0, 0, 0))
    g.show(c.new_egg, [(1, False), (f(0.38), True)])
    c.new_egg.scale = (0, 0, 0)
    d.key(c.new_egg, 1, scale=(0, 0, 0))
    pk.pop_text("tanahgaram", "tanah + garam", (c.tray[0] - 0.35, 0.75, 1.05), 0.08, (30, 40, 110), f(0.18),
                f(0.36), cam=(0.0, -0.95, 1.6), emit=0.3)
    # the days go by
    for k, (u, txt) in enumerate(((0.44, "hari 1"), (0.5, "hari 5"), (0.56, "hari 10"))):
        pk.pop_text(f"hari{k}", txt, (0.0, 0.7, 2.3), 0.16, (250, 220, 120), f(u), f(u + 0.06) - 1,
                    cam=(0.15, -2.9, 1.5), emit=1.0)
    g.happy(sri, f(0.3), f(0.6))
    c.hold["sri"].append((f(0.3), f(0.62)))
    # Nanang wonders
    g.scratch_head(nanang, f(0.62), f(0.98))
    d.talk(nanang, f(0.64), f(0.98), c.fps, 1.0)
    pk.pop_text("utuh", "cangkangnya UTUH", (NX - 0.05, NY - 0.2, 1.95), 0.08, (30, 90, 200), f(0.64), f(0.8),
                cam=tuple(Vector((NX, NY, 1.45)) + front(NF) * 1.8), emit=0.3)
    pk.pop_text("asin", "kok bisa ASIN?", (NX - 0.15, NY - 0.2, 1.95), 0.09, (230, 110, 60), f(0.81), f(1.0) + 4,
                cam=tuple(Vector((NX, NY, 1.45)) + front(NF) * 1.8), emit=0.8)
    # cameras
    c.shot("adonan", 1, [(1, (0.0, -0.95, 1.6), (c.tray[0] * 0.3, 0.95, 1.05)),
                         (f(0.4), (0.0, -0.8, 1.58), (c.tray[0] * 0.3, 0.95, 1.05))], 28, 4.0)
    c.shot("hari", f(0.4), [(f(0.4), (0.15, -2.9, 1.5), (0.15, 0.3, 1.15)),
                            (f(0.6), (0.15, -2.7, 1.5), (0.15, 0.3, 1.15))], 28, 4.0)
    nf = Vector((NX, NY, 1.45)) + front(NF) * 2.05 + Vector((0.15, 0, 0.08))
    c.shot("heran", f(0.6), [(f(0.6), tuple(nf), (NX, NY, 1.35)),
                             (f(1.0) + 8, tuple(nf - front(NF) * 0.15), (NX, NY, 1.36))], 32, 3.0)


# --- 1 tebak: an injection? -------------------------------------------------------------------------
def _tebak(c, sri, nanang):
    f = lambda u: c.at(1, u)
    d.talk(nanang, f(0.02), f(0.3), c.fps, 1.0)
    g.happy(nanang, f(0.04), f(0.32))
    c.hold["nanang"].append((f(0.02), f(0.34)))
    root, pl = c.syr, c.plunger
    base = tuple(root.location)
    d.key(root, 1, scale=(0, 0, 0), location=(base[0], base[1], base[2] + 0.3))
    d.key(root, f(0.06), scale=(0, 0, 0), location=(base[0], base[1], base[2] + 0.3))
    d.key(root, f(0.12), scale=(1, 1, 1), location=(base[0], base[1], base[2] + 0.12))
    d.key(root, f(0.2), location=base)
    d.key(pl, f(0.22), location=tuple(pl.location))
    d.key(pl, f(0.34), location=(pl.location.x, pl.location.y, pl.location.z - 0.12))
    d.key(root, f(0.5), scale=(1, 1, 1), location=base)
    d.key(root, f(0.54), scale=(0, 0, 0), location=(base[0], base[1], base[2] + 0.1))
    pk.pop_text("suntik", "disuntik?", (c.tray[0] - 0.28, 0.72, 1.0), 0.07, (120, 170, 230), f(0.14), f(0.4),
                cam=(0.0, -0.95, 1.6), emit=0.9)
    pk.puff("puf_suntik", (base[0], base[1], base[2] + 0.2), f(0.52), n=4, s=0.3, seed=3, rise=0.6)
    # Bu Sri is offended: hands on hips, a frown, a short word
    for s, k in ((-1, "arm_l"), (1, "arm_r")):
        a = sri[k]
        d.key(a, f(0.44), rotation_euler=(0, 0, 0))
        d.key(a, f(0.5), rotation_euler=(HIPS[0], HIPS[1] * s, HIPS[2] * s))
        d.key(a, f(1.0), rotation_euler=(HIPS[0], HIPS[1] * s, HIPS[2] * s))
        d.key(a, f(1.0) + 6, rotation_euler=(0, 0, 0))
    g.frown(sri, f(0.46), f(1.0))
    d.talk(sri, f(0.56), f(0.92), c.fps, 1.2)
    g.shake_head(sri, f(0.58), f(0.8))
    pk.pop_text("nggak", "NGGAK ada suntikan!", (SX, SY - 0.3, 2.25), 0.09, (220, 60, 50), f(0.58), f(1.0) + 4,
                cam=(SX + 0.1, SY - 1.75, 1.6), emit=0.9)
    g.sweat(nanang, "Nanang", f(0.62), f(1.0), seed=2)
    c.shot("suntik", f(0.0) - 6, [(f(0.0) - 6, (0.1, -0.9, 1.6), (c.tray[0] * 0.6, 0.9, 1.05)),
                                  (f(0.44), (0.12, -0.75, 1.58), (c.tray[0] * 0.6, 0.9, 1.05))], 28, 4.0)
    c.shot("tersinggung", f(0.44), [(f(0.44), (SX + 0.1, SY - 1.75, 1.6), (SX, SY, 1.4)),
                                    (f(1.0) + 8, (SX + 0.08, SY - 1.6, 1.6), (SX, SY, 1.42))], 32, 3.0)


# --- 2 tebak2: the duck eats salty food? ---------------------------------------------------------
def _tebak2(c, sri, nanang):
    f = lambda u: c.at(2, u)
    B = c.duck
    root = B["root"]
    g.show(root, [(1, False), (f(0.0) - 6, True), (c.at(3, 0.0) - 8, False)])
    for ob in c.salt:
        g.show(ob, [(1, False), (f(0.0) - 6, True), (c.at(3, 0.0) - 8, False)])
    d.talk(nanang, f(0.02), f(0.3), c.fps, 1.0)
    g.point_at(nanang, f(0.04), f(0.32), arm="arm_l")
    nk = B["neck"]
    for k, u in enumerate((0.12, 0.2, 0.28, 0.36)):
        d.key(nk, f(u), rotation_euler=(0, 0, 0))
        d.key(nk, f(u) + 4, rotation_euler=(R(55), 0, R(-10)))
        d.key(nk, f(u) + 8, rotation_euler=(0, 0, 0))
        if k < len(c.salt) - 5:
            _cut(c.salt[k * 2], f(u) + 4)
            _cut(c.salt[k * 2 + 1], f(u) + 5)
    pk.pop_text("nyam", "nyam nyam", (0.35, -0.2, 0.75), 0.06, (240, 140, 60), f(0.14), f(0.4),
                cam=(0.55, -1.3, 0.75), emit=0.8)
    # a fresh egg: it tastes plain
    _pop_in(c.fresh, f(0.5))
    d.key(c.fresh, c.at(3, 0.0) - 9, scale=tuple(c.fresh.scale))
    d.key(c.fresh, c.at(3, 0.0) - 8, scale=(0, 0, 0))
    pk.pop_text("pluk", "pluk", (0.5, -0.05, 0.3), 0.05, (150, 150, 160), f(0.5), f(0.6), cam=(0.55, -1.3, 0.75),
                emit=0.6)
    pk.pop_text("biasa", "rasanya BIASA", (0.3, -0.1, 0.85), 0.07, (120, 150, 200), f(0.6), f(1.0) + 4,
                cam=(0.55, -1.3, 0.75), emit=0.8)
    for e in nanang["eyes"]:
        d.key(e, f(0.62), scale=(1, 1, 1))
        d.key(e, f(0.66), scale=(1.05, 1, 0.45))
        d.key(e, f(1.0) + 4, scale=(1.05, 1, 0.45))
        d.key(e, f(1.0) + 8, scale=(1, 1, 1))
    c.hold["nanang"].append((f(0.62), f(1.0) + 8))
    c.shot("bebek", f(0.0) - 6, [(f(0.0) - 6, (0.55, -1.3, 0.75), (0.25, -0.15, 0.35)),
                                 (f(0.76), (0.5, -1.15, 0.72), (0.25, -0.15, 0.35))], 30, 3.0)
    c.shot("biasa", f(0.76), [(f(0.76), (0.15, -2.9, 1.5), (0.15, 0.3, 1.0)),
                              (f(1.0) + 8, (0.15, -2.7, 1.5), (0.15, 0.3, 1.0))], 28, 4.0)


# --- 3 jawab: thousands of pores ----------------------------------------------------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    EG = c.EG
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    cam_w = (x0, y0 - 1.55, zt + 0.62)
    near = c.pores[min(range(len(c.pores)), key=lambda i: (c.pores[i] - Vector((EG.x + 0.05, EG.y - 0.3,
                                                                               EG.z + 0.05))).length)]
    cam_n = tuple(Vector(near) + Vector((0.02, -0.32, 0.02)))
    pk.pop_text("pori", "ribuan PORI-PORI", (x0, EG.y - 0.3, EG.z + 0.52), 0.08, (240, 180, 90), f(0.08),
                f(0.44), cam=cam_w, emit=1.0)
    # shell turns see-through: the duckling inside, breathing
    inp = c.shell_mat.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
    inp.default_value = 1.0
    inp.keyframe_insert("default_value", frame=f(0.46))
    inp.default_value = 0.35
    inp.keyframe_insert("default_value", frame=f(0.52))
    inp.keyframe_insert("default_value", frame=c.at(4, 1.0))
    body = bpy.data.objects["anak_bebek.badan"]
    for k in range(6):
        t = f(0.52) + k * 12
        d.key(body, t, scale=(1, 1.1, 0.9))
        d.key(body, t + 6, scale=(1.08, 1.18, 0.98))
    # air dots come in through the pores and out again
    am = d.mat("udara", (200, 230, 255), 0.3, emit=1.2)
    rr = random.Random(11)
    for k in range(10):
        p = c.pores[rr.randrange(len(c.pores))]
        out = p + (p - EG).normalized() * 0.18
        b = d.ball(f"udara{k}", 0.012, tuple(out), (200, 230, 255), line=0, seg=8)
        b.data.materials[0] = am
        t = f(0.54) + k * 6
        d.key(b, 1, scale=(0, 0, 0))
        d.key(b, t - 1, scale=(0, 0, 0), location=tuple(out))
        d.key(b, t, scale=(1, 1, 1))
        d.key(b, t + 14, location=tuple(p))
        d.key(b, t + 26, location=tuple(EG.lerp(p, 0.5)))
        d.key(b, t + 28, scale=(0, 0, 0))
    pk.pop_text("napas", "biar anak bebek bisa NAPAS", (x0, EG.y - 0.3, EG.z + 0.52), 0.06, (160, 210, 255),
                f(0.56), f(1.0) + 4, cam=cam_w, emit=1.0)
    c.shot("telur", f(0.0) - 8, [(f(0.0) - 8, cam_w, tuple(EG)),
                                 (f(0.14), (x0, y0 - 1.3, zt + 0.6), tuple(EG))], 32, 5.0)
    c.shot("pori", f(0.14), [(f(0.14), (x0 + 0.12, y0 - 1.0, zt + 0.5), tuple(EG.lerp(Vector(near), 0.5))),
                             (f(0.44), (x0 + 0.1, y0 - 0.85, zt + 0.48), tuple(EG.lerp(Vector(near), 0.6)))], 38, 6.0)
    c.shot("napas", f(0.44), [(f(0.44), cam_w, tuple(EG)),
                              (f(1.0) + 8, (x0, y0 - 1.35, zt + 0.6), tuple(EG))], 32, 5.0)


# --- 4 jawab2: salt melts into water and creeps in, day after day -----------------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    EG = c.EG
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    cam = (x0 - 0.2, y0 - 1.6, zt + 0.66)
    wm = pk.clear("tetes_air", (110, 170, 240), 0.5, 0.05, emit=0.2)
    sm = d.mat("garam_lab", (252, 252, 252), 0.4)
    rr = random.Random(3)
    drops = []
    for k in range(5):
        loc = Vector((EG.x - 0.55 + rr.uniform(-0.08, 0.08), EG.y - 0.15 + k * 0.08, zt + 0.12 + k * 0.1))
        wb = d.ball(f"tetes{k}", 0.055, tuple(loc), (110, 170, 240), line=0.003, seg=20)
        wb.data.materials[0] = wm
        cube = d.box(f"kristal{k}", (0.045, 0.045, 0.045), tuple(loc + Vector((0, 0, 0.2))), (252, 252, 252),
                     bevel=0.005, line=0.002, rot=(k, k * 0.6, 0))
        cube.data.materials[0] = sm
        a = f(0.04) + k * 5
        _pop_in(wb, a)
        d.key(cube, 1, scale=(0, 0, 0))
        d.key(cube, a - 1, scale=(0, 0, 0), location=tuple(loc + Vector((0, 0, 0.2))))
        d.key(cube, a + 2, scale=(1, 1, 1))
        d.key(cube, a + 12, location=tuple(loc), scale=(1, 1, 1))
        d.key(cube, f(0.36), scale=(0.2, 0.2, 0.2))
        d.key(cube, f(0.38), scale=(0, 0, 0))
        specks = d.empty(f"bintik{k}", tuple(loc), wb)
        for j in range(4):
            sb = d.ball(f"bintik{k}.{j}", 0.009, tuple(loc + Vector((rr.uniform(-0.03, 0.03), rr.uniform(-0.03, 0.03),
                                                                     rr.uniform(-0.03, 0.03)))),
                        (255, 255, 255), parent=specks, line=0, seg=8)
            sb.data.materials[0] = sm
        d.key(specks, 1, scale=(0, 0, 0))
        d.key(specks, f(0.3), scale=(0, 0, 0))
        d.key(specks, f(0.38), scale=(1, 1, 1))
        # the drop creeps to a pore and through it
        p = min(c.pores, key=lambda q: (q - (EG + Vector((-0.3, -0.12 + k * 0.03, -0.1 + k * 0.06)))).length)
        d.key(wb, f(0.42), location=tuple(loc))
        d.key(wb, f(0.56) + k * 4, location=tuple(p + (p - EG).normalized() * 0.05))
        d.key(wb, f(0.6) + k * 4, scale=(1, 1, 1))
        d.key(wb, f(0.66) + k * 4, location=tuple(p), scale=(0.3, 0.3, 0.3))
        d.key(wb, f(0.67) + k * 4, scale=(0, 0, 0))
        drops.append(wb)
    pk.pop_text("larut", "garam LARUT dalam air", (x0 - 0.2, EG.y - 0.3, EG.z + 0.55), 0.06, (160, 210, 255),
                f(0.1), f(0.44), cam=cam, emit=1.0)
    pk.pop_text("lewat", "masuk lewat PORI", (x0 - 0.2, EG.y - 0.3, EG.z + 0.55), 0.065, (240, 180, 90), f(0.46),
                f(0.7), cam=cam, emit=1.0)
    # inside, salt specks pile up day by day
    for k in range(24):
        a, rad = rr.uniform(0, 6.28), rr.uniform(0.05, 0.2)
        sp = d.ball(f"asin_dalam{k}", 0.012, (EG.x + math.cos(a) * rad, EG.y - 0.05, EG.z + math.sin(a) * rad * 1.2),
                    (255, 255, 255), line=0, seg=8)
        sp.data.materials[0] = sm
        _pop_in(sp, f(0.66) + k * 2)
    for k, (u, txt) in enumerate(((0.7, "hari 1"), (0.78, "hari 5"), (0.86, "hari 10"))):
        pk.pop_text(f"hari_lab{k}", txt, (x0 + 0.45, EG.y - 0.3, EG.z + 0.3), 0.08, (250, 220, 120), f(u),
                    f(u + 0.08) - 1 if k < 2 else f(1.0) + 4, cam=cam, emit=1.0)
    pk.pop_text("makin", "makin ASIN", (x0 - 0.2, EG.y - 0.3, EG.z + 0.55), 0.08, (240, 120, 70), f(0.72),
                f(1.0) + 4, cam=cam, emit=1.0)
    c.shot("larut", f(0.0) - 6, [(f(0.0) - 6, cam, (x0 - 0.25, EG.y, EG.z - 0.05)),
                                 (f(1.0) + 8, (x0 - 0.2, y0 - 1.45, zt + 0.64), (x0 - 0.22, EG.y, EG.z - 0.05))],
           30, 5.0)


# --- 5 hasil: cut in half, sandy oily yolk; Nanang eats --------------------------------------------------
def _hasil(c, sri, nanang):
    f = lambda u: c.at(5, u)
    g.show(c.saucer, [(1, False), (f(0.0) - 8, True), (c.at("outro", 0.52), False)])
    pk.pop_text("masir", "kuning MASIR & berminyak", (-0.25, 0.6, 0.82), 0.034, (240, 140, 50), f(0.06), f(0.34),
                cam=(-0.24, 0.32, 1.2), emit=0.9)
    # Nanang eats
    la, ra = nanang["arm_l"], nanang["arm_r"]
    g.show(c.plate, [(1, False), (f(0.34), True), (c.at("outro", 0.52), False)])
    c.plate.scale = (0, 0, 0)
    d.key(c.plate, 1, scale=(0, 0, 0))
    g.show(c.spoon, [(1, False), (f(0.34), True), (f(0.72), False)])
    c.spoon.scale = (0, 0, 0)
    d.key(c.spoon, 1, scale=(0, 0, 0))
    d.key(la, f(0.33), rotation_euler=(0, 0, 0))
    d.key(la, f(0.36), rotation_euler=PLATE)
    d.key(ra, f(0.36), rotation_euler=SPOON_DOWN)
    for u0 in (0.38, 0.52):
        d.key(ra, f(u0), rotation_euler=SPOON_DOWN)
        d.key(ra, f(u0) + 6, rotation_euler=SPOON_UP)
        d.key(ra, f(u0) + 10, rotation_euler=SPOON_UP)
        d.key(ra, f(u0) + 16, rotation_euler=SPOON_DOWN)
        d.key(nanang["mouth"], f(u0) + 3, scale=(1.2, 1, 2.2))
        d.key(nanang["mouth"], f(u0) + 9, scale=(1, 1, 0.6))
        d.key(nanang["mouth"], f(u0) + 16, scale=(1, 1, 1))
    d.key(ra, f(0.7), rotation_euler=SPOON_DOWN)
    d.key(ra, f(0.73), rotation_euler=(0, 0, 0))
    g.happy(nanang, f(0.6), f(1.0) + 4)
    c.hold["nanang"].append((f(0.58), f(1.0) + 8))
    pk.pop_text("enak", "enaak!", (NX - 0.35, NY - 0.5, 2.0), 0.16, (240, 120, 50), f(0.62), f(0.8),
                cam=(0.15, -2.9, 1.5), emit=0.9)
    g.proud(sri, f(0.72), f(1.0) + 4)
    c.hold["sri"].append((f(0.72), f(1.0) + 8))
    pk.pop_text("sabar", "butuh SABAR", (SX - 0.1, SY - 0.9, 2.1), 0.16, (120, 190, 255), f(0.74), f(1.0) + 4,
                cam=(0.15, -2.9, 1.5), emit=0.8, edge=(25, 22, 30))
    c.shot("belah", f(0.0) - 6, [(f(0.0) - 6, (-0.24, 0.32, 1.2), (-0.25, 0.72, 0.6)),
                                 (f(0.32), (-0.24, 0.4, 1.14), (-0.25, 0.72, 0.6))], 32, 2.8)
    sv = Vector((NX, NY, 1.4)) + front(NF) * 2.0 + Vector((0.3, 0, 0))
    c.shot("makan", f(0.32), [(f(0.32), tuple(sv), (NX - 0.05, NY, 1.2)),
                              (f(0.7), tuple(sv - front(NF) * 0.2), (NX - 0.05, NY, 1.22))], 32, 3.0)
    c.shot("sabar", f(0.7), [(f(0.7), (0.15, -2.9, 1.5), (0.15, 0.3, 1.15)),
                             (f(1.0) + 8, (0.15, -2.65, 1.5), (0.15, 0.3, 1.15))], 28, 4.0)


# --- outro -------------------------------------------------------------------------------------------
def _outro(c, sri, nanang, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for P, loc, a in ((sri, (-0.4, 0.15), R(6)), (nanang, (0.45, 0.2), R(-8))):
        r_ = P["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.0), rotation_euler=(0, 0, a))
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    g.wave(c, sri, "sri", f(0.54), c.last, arm="arm_l")
    g.wave(c, nanang, "nanang", f(0.54), c.last, arm="arm_r")
    c.shot("akhir", t, [(t, (0.05, -2.9, 1.5), (0.03, 0.3, 1.1)),
                        (f(1.0) + 12, (0.05, -2.65, 1.48), (0.03, 0.3, 1.1))], 28, 4.0)


def after_smooth(c):
    g.after_smooth(c)
