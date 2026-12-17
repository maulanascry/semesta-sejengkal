"""Choreography for "Kenapa nyamuk cuma gigit orang tertentu?" (story id nyamuk-pilih).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  evening on a house terrace: Paijo (a hoe beside him, a towel round his neck) and Nining sit on a low
       bench; mosquitoes buzz round Paijo only, bumps pop up on him, he slaps (PLAK) and scratches; Nining
       sips her tea in peace; Paijo: why me?
    1  Nining: "your blood's too sweet?"; sugar cubes and a heart round Paijo, he puffs up proudly; a red
       MITOS stamp
    2  "they have a grudge?": a mosquito with angry brows; then it sniffs with its feelers: NYAMUK PUNYA HIDUNG
    3  the yard, wide: Paijo breathes out big clouds (CO2) that drift far across the yard, Nining only small
       ones; a mosquito by the street lamp smells the trail and follows it all the way to Paijo
    4  close: warm glow on Paijo, sweat, green smell wisps; a mosquito with heart eyes circles him; at Nining
       it sniffs and turns away: everyone smells different
    5  Paijo pants like after the rice field; the whole swarm on him: MENU UTAMA; Nining points at the door:
       he trudges off with his towel, the mosquitoes follow in a line
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Paijo (fresh) and Nining wave from the terrace
"""
import math
import random

import bpy
from mathutils import Vector

import dunia as d
import gerak as g
import latar
import pustaka as pk

R = math.radians
X = 90.0
FLOOR = 0.14                          # terrace top
SEAT = FLOOR + 0.36                   # a low bench
BY = 2.0                              # where they sit
PX, NX = X - 0.7, X + 0.3             # Paijo and Nining
SIT_Z = SEAT + 0.03 - 0.51            # root height that puts the hips on the seat
LEGS = (R(-72), 0, 0)
CUP = (R(-62), 0, R(14))              # Nining's left arm, tea cup in front
SIP = (R(-126), 0, R(30))
SLAP = (R(-70), 0, R(-62))            # Paijo's right hand across to his left arm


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


def cycle(ob, path, frames_vals):
    """Key a property on a few frames and make the curve repeat forever (wing beats)."""
    for fr, v in frames_vals:
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=fr)
    for fc in ob.animation_data.action.fcurves:
        if fc.data_path == path and not fc.modifiers:
            fc.modifiers.new("CYCLES")


def nyamuk(name, loc, s=1.0, angry=False):
    """A cartoon mosquito, its front along -y: big eyes, a long snout, striped tail, six thin legs, two
    flapping glassy wings and two feelers. Returns its root."""
    root = d.empty(name, loc)
    x, y, z = loc
    dark = d.mat("nyamuk.badan", (54, 54, 66), 0.5)
    stripe = d.stripe_mat("nyamuk.belang", (54, 54, 66), (230, 230, 236), 70.0, along="Y", width=0.45) \
        if hasattr(d, "stripe_mat") else dark
    d.restyle(d.ball(name + ".dada", 0.03 * s, (x, y, z), (54, 54, 66), (1, 1.2, 1), root, line=0.003 * s, seg=16),
              dark)
    tail = d.ball(name + ".perut", 0.024 * s, (x, y + 0.07 * s, z + 0.012 * s), (54, 54, 66), (1, 2.4, 0.9), root,
                  line=0.003 * s, seg=16, rot=(R(-12), 0, 0))
    d.restyle(tail, stripe)
    hd = d.ball(name + ".kepala", 0.02 * s, (x, y - 0.042 * s, z + 0.008 * s), (54, 54, 66), parent=root,
                line=0.003 * s, seg=14)
    d.restyle(hd, dark)
    for sd in (-1, 1):
        d.ball(f"{name}.mata{sd}", 0.011 * s, (x + sd * 0.011 * s, y - 0.058 * s, z + 0.016 * s), (255, 255, 255),
               parent=root, line=0.0015 * s, seg=12)
        d.ball(f"{name}.pupil{sd}", 0.005 * s, (x + sd * 0.011 * s, y - 0.068 * s, z + 0.016 * s), (20, 20, 24),
               parent=root, line=0, seg=8)
        if angry:
            d.box(f"{name}.alis{sd}", (0.014 * s, 0.003 * s, 0.003 * s),
                  (x + sd * 0.011 * s, y - 0.066 * s, z + 0.03 * s), (20, 20, 24), root, bevel=0, line=0,
                  rot=(0, R(28 * sd), 0))
        ant = d.cyl(f"{name}.antena{sd}", 0.0016 * s, 0.04 * s, (x + sd * 0.012 * s, y - 0.06 * s, z + 0.036 * s),
                    (54, 54, 66), root, rot=(R(-30), R(25 * sd), 0), verts=6, line=0)
        d.restyle(ant, dark)
    sn = d.cyl(name + ".belalai", 0.0022 * s, 0.06 * s, (x, y - 0.085 * s, z - 0.012 * s), (40, 40, 48), root,
               rot=(R(65), 0, 0), verts=6, line=0, r2=0.0008 * s)
    d.restyle(sn, dark)
    for k in range(3):
        for sd in (-1, 1):
            lg = d.cyl(f"{name}.kaki{k}{sd}", 0.0014 * s, 0.07 * s,
                       (x + sd * 0.03 * s, y + (k - 1) * 0.018 * s, z - 0.025 * s), (54, 54, 66), root,
                       rot=(R((k - 1) * 20), R(-40 * sd), 0), verts=6, line=0)
            d.restyle(lg, dark)
    wm = pk.clear("nyamuk.sayap", (220, 236, 255), 0.4, 0.05, emit=0.2)
    wings = []
    for sd in (-1, 1):
        hinge = d.empty(f"{name}.engsel{sd}", (x + sd * 0.012 * s, y + 0.005 * s, z + 0.025 * s), root)
        w = d.ball(f"{name}.sayap{sd}", 0.032 * s, (x + sd * 0.045 * s, y + 0.025 * s, z + 0.03 * s),
                   (220, 236, 255), (1.4, 0.55, 0.06), hinge, line=0.0015 * s, seg=14, rot=(0, 0, R(-25 * sd)))
        w.data.materials[0] = wm
        cycle(hinge, "rotation_euler", [(1, (0, R(-40 * sd), 0)), (2, (0, R(30 * sd), 0)),
                                        (3, (0, R(-40 * sd), 0))])
        wings.append(hinge)
    return root


def buzz(ob, f0, f1, cen, rad=(0.35, 0.25, 0.3), seed=1, every=7):
    """Fly about a point in little zigzags, facing the way it goes."""
    rr = random.Random(seed)
    prev = None
    f = f0
    while f <= f1:
        p = Vector((cen[0] + rr.uniform(-rad[0], rad[0]), cen[1] + rr.uniform(-rad[1], rad[1]),
                    cen[2] + rr.uniform(-rad[2], rad[2])))
        a = ob.rotation_euler.z if prev is None else g.heading(p.x - prev.x, p.y - prev.y)
        d.key(ob, f, location=tuple(p), rotation_euler=(0, 0, a))
        prev = p
        f += every + rr.randint(0, 3)


def fly(ob, frames_pts):
    """Fly along given points [(frame, (x, y, z))], facing the way it goes."""
    prev = None
    for f, p in frames_pts:
        a = ob.rotation_euler.z if prev is None else g.heading(p[0] - prev[0], p[1] - prev[1])
        d.key(ob, f, location=p, rotation_euler=(0, 0, a))
        prev = p


def sit(P, f0, z=SIT_Z):
    r_ = P["root"]
    d.key(r_, f0, location=(r_.location.x, r_.location.y, z), rotation_euler=(0, 0, 0))
    for k in ("leg_l", "leg_r"):
        d.key(P[k], f0, rotation_euler=LEGS)


def build(c):
    END = c.last
    c.malam = latar.malam(X)
    # a low wooden bench on the terrace, against the wall
    bx = X - 0.2
    d.box("bangku", (1.8, 0.42, 0.06), (bx, BY + 0.02, SEAT - 0.03), (150, 104, 62), bevel=0.012, line=0.005)
    for sx in (-0.8, 0.8):
        for sy in (-0.16, 0.16):
            d.box(f"kaki_bangku{sx}{sy}", (0.05, 0.05, SEAT - FLOOR - 0.06),
                  (bx + sx, BY + 0.02 + sy, FLOOR + (SEAT - FLOOR - 0.06) / 2), (120, 80, 48), bevel=0.006,
                  line=0.003)
    # the hoe Paijo brought back from the field, leaning on the bench
    hx = PX - 0.55
    d.cyl("cangkul.gagang", 0.022, 1.2, (hx, BY - 0.1, FLOOR + 0.6), (176, 130, 76), rot=(R(-8), R(-14), 0),
          verts=12, line=0.004)
    d.box("cangkul.mata", (0.22, 0.04, 0.2), (hx - 0.13, BY - 0.13, FLOOR + 0.1), (120, 120, 126), bevel=0.01,
          line=0.004, rot=(R(-8), R(-14), 0))
    # tea on the bench
    d.cyl("teh_bangku", 0.045, 0.1, (X + 0.68, BY + 0.05, SEAT + 0.05), (196, 120, 60), rough=0.1, bevel=0.005,
          line=0.003)
    paijo = d.person("Paijo", dict(d.LOOK["warga_b"], shirt=(70, 120, 196), pants=(80, 70, 60)), (PX, BY, SIT_Z))
    nining = d.person("Nining", dict(d.LOOK["warga_d"], shirt=(240, 186, 70), pants=(150, 84, 120)),
                      (NX, BY, SIT_Z))
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"paijo": paijo, "nining": nining, "mbah": mbah}
    for P, ph in ((paijo, 0.0), (nining, 1.7), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"paijo": [], "nining": []}
    for P in (paijo, nining):
        sit(P, 1)
    # a towel round Paijo's neck (a torus on the chest)
    bpy.context.view_layer.update()
    sk = g.wpos(bpy.data.objects["Paijo.kepala"])
    d.torus("handuk", 0.2, 0.05, (sk.x, sk.y + 0.02, sk.z - 0.36), (250, 250, 250), paijo["chest"])
    d.box("handuk.ujung", (0.1, 0.04, 0.24), (sk.x + 0.12, sk.y - 0.18, sk.z - 0.5), (250, 250, 250),
          paijo["chest"], bevel=0.02, line=0.004)
    # Nining's tea cup in her left hand
    hp = hand_point(nining, "Nining", "arm_l", CUP)
    c.cup = d.cyl("cangkir", 0.04, 0.08, (hp.x, hp.y - 0.03, hp.z + 0.04), (240, 240, 236), nining["arm_l"],
                  bevel=0.005, line=0.003)
    rest(nining, "arm_l")
    # bumps that pop up on Paijo: forehead, cheek, both hands
    c.bumps = []
    spots = [("Paijo.kepala", (0.12, -0.3, 0.12)), ("Paijo.kepala", (-0.2, -0.26, -0.05)),
             ("Paijo.tangan1", (0.0, -0.05, 0.03)), ("Paijo.tangan-1", (0.02, -0.05, 0.02)),
             ("Paijo.kepala", (0.24, -0.2, 0.08)), ("Paijo.kepala", (-0.05, -0.32, 0.2))]
    bm = d.mat("bentol", (236, 120, 120), 0.5)
    for k, (base, off) in enumerate(spots):
        ob = bpy.data.objects[base]
        p = g.wpos(ob) + Vector(off)
        b = d.ball(f"bentol{k}", 0.03, tuple(p), (236, 120, 120), (1, 0.6, 1), ob, line=0.003, seg=12)
        b.data.materials[0] = bm
        c.bumps.append(b)
    # the mosquitoes
    c.flies = [nyamuk(f"nyamuk{k}", (PX, BY - 0.3, 1.4), s=2.2) for k in range(5)]
    c.angry = nyamuk("nyamuk_marah", (PX - 0.3, BY - 0.6, 1.5), s=4.0, angry=True)
    c.scout = nyamuk("nyamuk_jauh", (X - 2.05, 0.8, 2.5), s=2.6)
    c.lover = nyamuk("nyamuk_cinta", (PX, BY - 0.6, 1.5), s=3.0)
    bpy.context.view_layer.update()
    c.pmouth = g.wpos(paijo["mouth"])
    c.nmouth = g.wpos(nining["mouth"])

    _buka(c, paijo, nining)
    _tebak(c, paijo, nining)
    _tebak2(c, paijo, nining)
    _jawab(c, paijo, nining)
    _jawab2(c, paijo, nining)
    _hasil(c, paijo, nining)
    g.mbah_part(c, mbah)
    _outro(c, paijo, nining, mbah)
    g.blinks(c, {"paijo": (paijo, 30, 97), "nining": (nining, 20, 83)})
    g.night(c, [(c.at("mbah", 0.0) - 6, c.at("outro", 0.52) - 1)])


def _pop(ob, f0, s=1.0):
    full = tuple(v * s for v in ob.scale)
    d.key(ob, 1, scale=(0, 0, 0))
    d.key(ob, f0 - 1, scale=(0, 0, 0))
    d.key(ob, f0 + 3, scale=tuple(v * 1.3 for v in full))
    d.key(ob, f0 + 6, scale=full)


# --- 0 buka: mosquitoes only on Paijo -------------------------------------------------------------
def _buka(c, paijo, nining):
    f = lambda u: c.at(0, u)
    head = (PX, BY - 0.1, 1.55)
    for k, m in enumerate(c.flies):
        buzz(m, 1, c.at(1, 0.0), head, rad=(0.45, 0.3, 0.35), seed=k + 1)
    # bumps pop one by one
    for k, b in enumerate(c.bumps):
        base = tuple(b.scale)
        t = f(0.12 + k * 0.1)
        d.key(b, 1, scale=(0, 0, 0))
        d.key(b, t - 1, scale=(0, 0, 0))
        d.key(b, t + 3, scale=tuple(v * 1.5 for v in base))
        d.key(b, t + 6, scale=base)
    pk.pop_text("nguung", "nguuung...", (PX - 0.1, BY - 0.4, 1.95), 0.17, (60, 60, 80), f(0.06), f(0.3),
                cam=(PX, -0.6, 1.5), emit=0.4)
    # a slap on his own arm, then scratching
    ra = paijo["arm_r"]
    t = f(0.36)
    d.key(ra, t - 6, rotation_euler=(0, 0, 0))
    d.key(ra, t - 2, rotation_euler=(R(-80), 0, R(-20)))
    d.key(ra, t + 1, rotation_euler=SLAP)
    d.key(ra, t + 10, rotation_euler=SLAP)
    d.key(ra, t + 16, rotation_euler=(0, 0, 0))
    pk.pop_text("plak", "PLAK!", (PX - 0.3, BY - 0.45, 1.25), 0.13, (230, 70, 50), t + 1, t + 16,
                cam=(PX, -0.6, 1.5), emit=0.8)
    g.frown(paijo, t + 2, f(0.62))
    g.scratch_head(paijo, f(0.48), f(0.66), arm="arm_l")
    # Nining sips her tea in peace
    la = nining["arm_l"]
    d.key(la, 1, rotation_euler=CUP)
    for u in (0.2, 0.58):
        d.key(la, f(u), rotation_euler=CUP)
        d.key(la, f(u) + 8, rotation_euler=SIP)
        d.key(la, f(u) + 22, rotation_euler=SIP)
        d.key(la, f(u) + 30, rotation_euler=CUP)
    g.happy(nining, f(0.3), f(0.5))
    c.hold["nining"].append((f(0.28), f(0.52)))
    pk.pop_text("aman", "aman...", (NX + 0.1, BY - 0.35, 1.95), 0.09, (90, 160, 100), f(0.32), f(0.52),
                cam=(NX, -0.6, 1.5), emit=0.6)
    # why me?
    g.shrug(paijo, f(0.72), f(1.0) + 4)
    d.talk(paijo, f(0.72), f(0.98), c.fps, 1.0)
    pk.pop_text("kenapa", "kenapa AKU?!", (PX + 0.1, BY - 0.4, 2.0), 0.11, (230, 90, 60), f(0.74), f(1.0) + 6,
                cam=(X - 0.2, -0.8, 1.35), emit=0.8)
    # cameras: the house at dusk, Paijo, Nining, both
    c.shot("teras", 1, [(1, (X + 0.9, -3.2, 1.7), (X - 0.2, BY, 1.0)),
                        (f(0.12), (X + 0.6, -2.7, 1.6), (X - 0.2, BY, 1.0))], 26, 5.0)
    c.shot("paijo", f(0.12), [(f(0.12), (PX + 0.1, BY - 1.75, 1.55), (PX, BY, 1.3)),
                              (f(0.46), (PX + 0.05, BY - 1.6, 1.55), (PX, BY, 1.3))], 32, 3.0)
    c.shot("nining", f(0.46), [(f(0.46), (NX - 0.05, BY - 1.7, 1.55), (NX, BY, 1.3)),
                               (f(0.7), (NX - 0.05, BY - 1.6, 1.55), (NX, BY, 1.3))], 32, 3.0)
    c.shot("berdua", f(0.7), [(f(0.7), (X - 0.2, BY - 2.8, 1.35), (X - 0.2, BY, 1.0)),
                              (f(1.0) + 8, (X - 0.2, BY - 2.6, 1.35), (X - 0.2, BY, 1.0))], 30, 4.0)


# --- 1 tebak: "your blood's too sweet?" ----------------------------------------------------------
def _tebak(c, paijo, nining):
    f = lambda u: c.at(1, u)
    head = (PX, BY - 0.1, 1.55)
    for k, m in enumerate(c.flies):
        buzz(m, f(0.0), c.at(2, 0.0), head, rad=(0.45, 0.3, 0.35), seed=k + 11)
    d.talk(nining, f(0.02), f(0.36), c.fps, 1.0)
    g.point_at(nining, f(0.04), f(0.34), arm="arm_r")
    # sugar cubes and a heart round Paijo; he puffs up
    sm = d.mat("gula", (252, 252, 252), 0.6, emit=0.3)
    for k in range(4):
        a = k * 2 * math.pi / 4 + 0.4
        loc = (PX + math.cos(a) * 0.42, BY - 0.25 + math.sin(a) * 0.1, 1.55 + math.sin(a * 2) * 0.12)
        cube = d.box(f"gula{k}", (0.07, 0.07, 0.07), loc, (252, 252, 252), bevel=0.01, line=0.003,
                     rot=(0.4 * k, 0.3, 0.6 * k))
        cube.data.materials[0] = sm
        _pop(cube, f(0.12) + k * 3)
        d.key(cube, f(0.66), scale=(1, 1, 1))
        d.key(cube, f(0.7), scale=(0, 0, 0))
    ht = pk.heart("hati_manis", (PX, BY - 0.35, 2.0), s=1.3)
    _pop(ht, f(0.2))
    d.key(ht, f(0.66), scale=(1, 1, 1))
    d.key(ht, f(0.7), scale=(0, 0, 0))
    g.proud(paijo, f(0.22), f(0.6))
    c.hold["paijo"].append((f(0.2), f(0.64)))
    # MITOS: a red stamp, Paijo deflates
    st = pk.text("mitos", "MITOS", (PX + 0.05, BY - 0.5, 1.6), 0.2, (220, 40, 40), emit=0.9,
                 rot=(R(90), R(-10), 0))
    _pop(st, f(0.66))
    d.key(st, f(1.0) + 6, scale=(1, 1, 1))
    d.key(st, f(1.0) + 7, scale=(0, 0, 0))
    g.slump(paijo, f(0.7), f(1.0) + 4)
    # cameras
    c.shot("manis", f(0.0) - 6, [(f(0.0) - 6, (X - 0.2, BY - 2.6, 1.4), (X - 0.2, BY, 1.1)),
                                 (f(0.2), (X - 0.25, BY - 2.4, 1.4), (X - 0.25, BY, 1.1))], 30, 4.0)
    c.shot("bangga", f(0.2), [(f(0.2), (PX + 0.1, BY - 1.9, 1.6), (PX, BY, 1.45)),
                              (f(1.0) + 8, (PX + 0.05, BY - 1.75, 1.6), (PX, BY, 1.45))], 30, 3.0)


# --- 2 tebak2: a grudge? No, a nose ---------------------------------------------------------------
def _tebak2(c, paijo, nining):
    f = lambda u: c.at(2, u)
    head = (PX, BY - 0.1, 1.55)
    for k, m in enumerate(c.flies):
        buzz(m, f(0.0), c.at(3, 0.0), head, rad=(0.45, 0.3, 0.35), seed=k + 21)
    d.talk(nining, f(0.02), f(0.3), c.fps, 1.0)
    # the angry mosquito hovers in front of Paijo's face
    am = c.angry
    g.show(am, [(f(0.04), True), (f(1.0) + 6, False)])
    am.scale = (0, 0, 0)
    d.key(am, 1, scale=(0, 0, 0))
    hover = (PX + 0.05, BY - 0.85, 1.55)
    fly(am, [(f(0.04), (PX - 0.8, BY - 1.0, 1.9)), (f(0.16), hover)])
    for k in range(6):
        d.key(am, f(0.16) + k * 8, location=(hover[0] + (0.03 if k % 2 else -0.03), hover[1],
                                              hover[2] + (0.02 if k % 2 else 0.0)), rotation_euler=(0, 0, R(180)))
    g.surprise(paijo, f(0.12), f(0.16), f(0.4), f(0.44), arms=True)
    c.hold["paijo"].append((f(0.12), f(0.46)))
    pk.pop_text("dendam", "dendam?", (PX + 0.05, BY - 0.85, 1.9), 0.1, (200, 50, 50), f(0.12), f(0.4),
                cam=(PX + 1.3, BY - 1.75, 1.6), emit=0.8)
    # it sniffs: feelers wiggle, it bobs; the brows were a joke, the nose is real
    for sd in (-1, 1):
        ant = bpy.data.objects[f"nyamuk_marah.antena{sd}"]
        r0 = tuple(ant.rotation_euler)
        for k, u in enumerate((0.5, 0.54, 0.58, 0.62, 0.66, 0.7)):
            d.key(ant, f(u), rotation_euler=(r0[0] + R(18 if k % 2 else -12), r0[1], r0[2]))
        d.key(ant, f(0.74), rotation_euler=r0)
    for sd in (-1, 1):
        bw = bpy.data.objects[f"nyamuk_marah.alis{sd}"]
        d.key(bw, f(0.44), scale=(1, 1, 1))
        d.key(bw, f(0.48), scale=(0, 0, 0))
    pk.pop_text("hidung", "nyamuk punya HIDUNG", (PX + 0.3, BY - 0.6, 1.9), 0.065, (60, 150, 90), f(0.5),
                f(1.0) + 6, cam=(PX + 1.25, BY - 0.95, 1.62), emit=0.8)
    for k in range(3):
        sl = (PX + 0.05, BY - 0.95 + k * 0.12, 1.74 - k * 0.04)
        sn = pk.text(f"sniff{k}", "sniff", sl, 0.04, (90, 90, 110), emit=0.4,
                     rot=(R(90), 0, pk.face_cam(sl, (PX + 1.25, BY - 0.95, 1.62))))
        _pop(sn, f(0.54) + k * 6)
        d.key(sn, f(0.54) + k * 6 + 14, scale=(1, 1, 1))
        d.key(sn, f(0.54) + k * 6 + 18, scale=(0, 0, 0))
    # cameras: the face-off from the side, then close on the mosquito
    c.shot("dendam", f(0.0) - 6, [(f(0.0) - 6, (PX + 1.3, BY - 1.75, 1.6), (PX - 0.05, BY - 0.55, 1.5)),
                                  (f(0.46), (PX + 1.2, BY - 1.6, 1.6), (PX - 0.05, BY - 0.55, 1.5))], 30, 3.0)
    c.shot("endus", f(0.46), [(f(0.46), (PX + 1.25, BY - 0.95, 1.62), (PX, BY - 0.45, 1.58)),
                              (f(1.0) + 8, (PX + 1.1, BY - 0.9, 1.62), (PX, BY - 0.45, 1.58))], 26, 2.8)


# --- 3 jawab: breath travels far; a far-off mosquito follows the trail -------------------------------
def _jawab(c, paijo, nining):
    f = lambda u: c.at(3, u)
    for k, m in enumerate(c.flies):
        g.show(m, [(f(0.0) - 6, False), (c.at(4, 0.4), True)])
    # Paijo breathes out big clouds that drift left across the yard; Nining only small ones
    bm = pk.clear("napas", (180, 200, 230), 0.45, 0.4, emit=0.4)
    lamp = Vector((X - 2.05, 0.9, 2.45))
    pm = Vector(c.pmouth) + Vector((0, -0.1, 0))
    for k in range(10):
        t = f(0.04) + k * 9
        b = d.ball(f"napas_p{k}", 0.075, tuple(pm), (180, 200, 230), line=0, seg=16)
        b.data.materials[0] = bm
        u = min(1.0, 0.25 + k * 0.09)
        end = pm.lerp(lamp, u) + Vector((0, -0.2 * math.sin(k), 0.1 * math.sin(k * 1.7)))
        d.key(b, 1, scale=(0, 0, 0))
        d.key(b, t - 1, scale=(0, 0, 0), location=tuple(pm))
        d.key(b, t + 4, scale=(1.2, 1.2, 1.0))
        d.key(b, t + 60, scale=(1.7, 1.7, 1.4), location=tuple(end))
        d.key(b, f(0.9), scale=(1.8, 1.8, 1.5), location=tuple(end + Vector((0, 0, 0.1))))
        d.key(b, f(1.0) + 6, scale=(0, 0, 0))
    for k in range(3):
        t = f(0.1) + k * 24
        nm = Vector(c.nmouth) + Vector((0, -0.08, 0))
        b = d.ball(f"napas_n{k}", 0.05, tuple(nm), (180, 200, 230), line=0, seg=12)
        b.data.materials[0] = bm
        d.key(b, 1, scale=(0, 0, 0))
        d.key(b, t - 1, scale=(0, 0, 0), location=tuple(nm))
        d.key(b, t + 3, scale=(1, 1, 1))
        d.key(b, t + 20, scale=(0, 0, 0), location=tuple(nm + Vector((0.1, -0.3, 0.15))))
    for P, ph in ((paijo, 0), (nining, 1)):
        m = P["mouth"]
        fr = f(0.04) + ph * 6
        while fr < f(0.9):
            d.key(m, fr, scale=(1.2, 1, 2.0 if P is paijo else 1.2))
            d.key(m, fr + 5, scale=(1, 1, 1))
            fr += 9 if P is paijo else 24
    pk.pop_text("co2", "napas = CO2", (X - 1.0, 1.2, 2.15), 0.24, (70, 110, 210), f(0.08), f(0.34),
                cam=(X - 0.6, -2.6, 1.8), emit=0.9)
    pk.pop_text("jauh", "tercium dari JAUH", (X - 1.0, 1.2, 2.15), 0.17, (70, 110, 210), f(0.36), f(0.6) - 2,
                cam=(X - 0.6, -2.6, 1.8), emit=0.9)
    # the mosquito by the street lamp follows the trail
    sc = c.scout
    g.show(sc, [(f(0.0) - 6, True), (f(1.0) + 6, False)])
    sc.scale = (0, 0, 0)
    d.key(sc, 1, scale=(0, 0, 0))
    buzz(sc, f(0.0) - 6, f(0.4), (lamp.x, lamp.y, lamp.z), rad=(0.15, 0.15, 0.1), seed=31)
    path = [(f(0.44), (lamp.x + 0.1, lamp.y, lamp.z - 0.1))]
    for k in range(1, 7):
        p = lamp.lerp(pm, k / 7)
        path.append((f(0.44) + k * 12, (p.x, p.y - 0.15 * math.sin(k * 1.3), p.z + 0.1 * math.sin(k * 2.1))))
    path.append((f(0.44) + 8 * 12, (pm.x + 0.15, pm.y - 0.1, pm.z + 0.05)))
    fly(sc, path)
    g.surprise(paijo, f(0.92), f(0.95), f(1.0), f(1.0) + 4, arms=False)
    # cameras: wide across the yard, then on Paijo as it arrives
    c.shot("halaman", f(0.0) - 6, [(f(0.0) - 6, (X - 0.7, -3.3, 1.9), (X - 1.1, 1.3, 1.6)),
                                   (f(0.6), (X - 0.9, -3.1, 1.9), (X - 1.1, 1.3, 1.6))], 24, 6.0)
    c.shot("ikut", f(0.6), [(f(0.6), (X - 1.2, -2.6, 1.8), (X - 1.6, 1.0, 2.0)),
                            (f(0.86), (PX - 0.5, BY - 2.6, 1.65), (PX, BY, 1.4)),
                            (f(1.0) + 8, (PX - 0.4, BY - 2.3, 1.62), (PX, BY, 1.4))], 28, 4.0)


# --- 4 jawab2: up close it's sweat and warmth; Nining smells different -------------------------------
def _jawab2(c, paijo, nining):
    f = lambda u: c.at(4, u)
    # Paijo warms up: an orange glow on his shirt and face
    for nm in ("Paijo.badan", "Paijo.kepala"):
        ob = bpy.data.objects[nm]
        m = ob.data.materials[0].copy()
        ob.data.materials[0] = m
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = d.srgb((255, 120, 40))
        for fr, v in ((1, 0.0), (f(0.06), 0.0), (f(0.2), 0.35), (f(0.5), 0.35), (f(0.58), 0.0)):
            b.inputs["Emission Strength"].default_value = v
            b.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr)
    pk.pop_text("hangat", "badan HANGAT", (PX, BY - 0.45, 2.05), 0.09, (240, 120, 40), f(0.08), f(0.3),
                cam=(PX + 0.1, BY - 1.9, 1.55), emit=0.9)
    g.sweat(paijo, "Paijo", f(0.18), c.at(5, 1.0), seed=5)
    # green smell wisps rise off Paijo
    for k in range(4):
        pk.puff(f"bau_p{k}", (PX + (k - 1.5) * 0.15, BY - 0.2, 1.2), f(0.22) + k * 10, n=4, s=0.35, seed=40 + k,
                col=(140, 210, 120), rise=0.7)
    pk.pop_text("keringat", "bau KERINGAT", (PX, BY - 0.45, 2.05), 0.09, (90, 170, 90), f(0.3), f(0.52),
                cam=(PX + 0.1, BY - 1.9, 1.55), emit=0.9)
    # the mosquito with heart eyes circles him
    lv = c.lover
    g.show(lv, [(f(0.2), True), (f(1.0) + 6, False)])
    lv.scale = (0, 0, 0)
    d.key(lv, 1, scale=(0, 0, 0))
    pts = []
    for k in range(9):
        a = k * 0.8
        pts.append((f(0.2) + k * 8, (PX + math.cos(a) * 0.45, BY - 0.35 + math.sin(a) * 0.2, 1.5 + 0.08 * math.sin(a))))
    # then over to Nining: a sniff, and it turns away
    pts += [(f(0.66), (NX - 0.15, BY - 0.6, 1.55)), (f(0.74), (NX - 0.05, BY - 0.55, 1.5)),
            (f(0.86), (PX + 0.3, BY - 0.5, 1.55)), (f(0.96), (PX + 0.15, BY - 0.45, 1.5))]
    fly(lv, pts)
    for sd in (-1, 1):
        h = pk.heart(f"hati_mata{sd}", (0, 0, 0), s=0.22)
        pp = bpy.data.objects[f"nyamuk_cinta.mata{sd}"]
        h.location = g.wpos(pp) + Vector((0, -0.02, 0))
        d.keep(h, lv)
        _pop(h, f(0.24))
        d.key(h, f(0.62), scale=(1, 1, 1))
        d.key(h, f(0.64), scale=(0, 0, 0))
        d.key(h, f(0.84), scale=(0, 0, 0))
        d.key(h, f(0.87), scale=(1, 1, 1))
    pk.puff("bau_n", (NX, BY - 0.25, 1.3), f(0.6), n=3, s=0.3, seed=50, col=(210, 180, 240), rise=0.5)
    pk.pop_text("beda", "tiap orang baunya BEDA", (X - 0.2, BY - 0.5, 2.1), 0.11, (120, 70, 190), f(0.68),
                f(1.0) + 6, cam=(X - 0.2, BY - 2.6, 1.45), emit=0.9)
    g.happy(nining, f(0.74), f(0.9))
    c.hold["nining"].append((f(0.72), f(0.92)))
    # cameras
    c.shot("hangat", f(0.0) - 6, [(f(0.0) - 6, (PX + 0.1, BY - 1.9, 1.55), (PX, BY, 1.35)),
                                  (f(0.6), (PX + 0.05, BY - 1.75, 1.55), (PX, BY, 1.35))], 30, 3.0)
    c.shot("beda", f(0.6), [(f(0.6), (X - 0.2, BY - 2.6, 1.45), (X - 0.2, BY, 1.1)),
                            (f(1.0) + 8, (X - 0.2, BY - 2.45, 1.45), (X - 0.2, BY, 1.1))], 30, 4.0)


# --- 5 hasil: the main course; a bath -------------------------------------------------------------
def _hasil(c, paijo, nining):
    f = lambda u: c.at(5, u)
    head = (PX, BY - 0.1, 1.55)
    for k, m in enumerate(c.flies):
        buzz(m, c.at(4, 0.4), f(0.5), head, rad=(0.35, 0.25, 0.3), seed=k + 41, every=5)
    # panting
    m = paijo["mouth"]
    fr = f(0.02)
    while fr < f(0.4):
        d.key(m, fr, scale=(1.3, 1, 2.2))
        d.key(m, fr + 3, scale=(1, 1, 0.8))
        fr += 6
    ch = paijo["chest"]
    g.calm(ch, f(0.02), f(0.4))
    fr = f(0.02)
    while fr < f(0.4):
        d.key(ch, fr, scale=(1, 1, 1))
        d.key(ch, fr + 3, scale=(1.05, 1.05, 1.03))
        fr += 6
    d.key(ch, f(0.4), scale=(1, 1, 1))
    pk.pop_text("hosh", "hosh hosh", (PX - 0.3, BY - 0.45, 1.8), 0.1, (90, 90, 120), f(0.04), f(0.3),
                cam=(X - 0.2, BY - 2.5, 1.45), emit=0.5)
    pk.pop_text("menu", "MENU UTAMA", (PX + 0.1, BY - 0.5, 2.15), 0.13, (230, 110, 50), f(0.2), f(0.5),
                cam=(X - 0.2, BY - 2.5, 1.45), emit=0.9)
    # Nining points at the door; he gets up and trudges off, the mosquitoes in a line behind him
    g.point_at(nining, f(0.48), f(0.7), arm="arm_r")
    d.talk(nining, f(0.48), f(0.66), c.fps, 1.0)
    root = paijo["root"]
    t0 = f(0.6)
    d.key(root, t0 - 6, location=(PX, BY, SIT_Z), rotation_euler=(0, 0, 0))
    d.key(root, t0, location=(PX, BY - 0.35, FLOOR), rotation_euler=(0, 0, 0))
    for k in ("leg_l", "leg_r"):
        d.key(paijo[k], t0 - 6, rotation_euler=LEGS)
        d.key(paijo[k], t0, rotation_euler=(0, 0, 0))
    door = (X + 0.9, 1.75)
    g.walk(paijo, t0 + 4, f(1.0), (PX, BY - 0.35), door)
    g.slump(paijo, t0 + 4, f(1.0))
    for k, mq in enumerate(c.flies):
        pts = []
        for j in range(8):
            fr = f(0.5) + j * ((f(1.0) - f(0.5)) // 8)
            u = max(0.0, min(1.0, (fr - t0 - 4) / max(1, f(1.0) - t0 - 4)))
            px = PX + (door[0] - PX) * u
            py = (BY - 0.35) + (door[1] - BY + 0.35) * u
            pts.append((fr, (px - 0.25 - k * 0.22, py - 0.1, 1.6 + 0.08 * math.sin(j + k))))
        fly(mq, pts)
    g.happy(nining, f(0.72), f(1.0) + 4)
    c.hold["nining"].append((f(0.7), f(1.0) + 6))
    # cameras
    c.shot("menu", f(0.0) - 6, [(f(0.0) - 6, (PX + 0.2, BY - 2.1, 1.5), (PX + 0.1, BY, 1.3)),
                                (f(0.46), (PX + 0.25, BY - 2.3, 1.5), (PX + 0.2, BY, 1.25))], 30, 3.5)
    c.shot("mandi", f(0.46), [(f(0.46), (X - 0.1, BY - 3.0, 1.5), (X - 0.1, BY, 1.05)),
                              (f(1.0) + 8, (X + 0.1, BY - 3.1, 1.5), (X + 0.2, BY, 1.05))], 26, 4.5)


def _outro(c, paijo, nining, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for mq in c.flies:
        d.key(mq, t - 1, scale=tuple(mq.scale))
        d.key(mq, t, scale=(0, 0, 0))
    for nm in ("handuk", "handuk.ujung"):
        ob = bpy.data.objects[nm]
        d.key(ob, t - 1, scale=tuple(ob.scale))
        d.key(ob, t, scale=(0, 0, 0))
    for b in c.bumps:
        d.key(b, t - 1, scale=tuple(b.scale))
        d.key(b, t, scale=(0, 0, 0))
    for P, loc, a in ((paijo, (X - 0.55, 1.15), R(6)), (nining, (X + 0.3, 1.2), R(-8))):
        r_ = P["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.0), rotation_euler=(0, 0, a))
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    g.wave(c, paijo, "paijo", f(0.54), c.last, arm="arm_r")
    g.wave(c, nining, "nining", f(0.54), c.last, arm="arm_l")
    c.shot("akhir", t, [(t, (X - 0.1, -1.8, 1.5), (X - 0.12, 1.2, 1.1)),
                        (f(1.0) + 12, (X - 0.1, -1.55, 1.48), (X - 0.12, 1.2, 1.1))], 28, 4.0)


def after_smooth(c):
    g.after_smooth(c)
    for ob in bpy.data.objects:            # wing beats stay sharp and keep repeating
        if ".engsel" in ob.name and ob.animation_data and ob.animation_data.action:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                if not fc.modifiers:
                    fc.modifiers.new("CYCLES")
