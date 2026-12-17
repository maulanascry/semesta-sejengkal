"""Choreography for "Kenapa ayam berkokok sebelum subuh?" (story id ayam-kokok).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  before dawn at the house front: the sky is dark, the rooster on top of its bamboo coop crows; Darto and
       Lastri stand sleepy in the yard; she yawns, rubs her eyes and asks what the rooster sees
    1  "morning light?": a sun rises beside the house; the rooster looks; it sinks back: still dark
    2  "a motorbike?": a scooter goes by with its light on; the rooster jumps and loses a few feathers;
       then a dim little room: the light stays low and the rooster still crows near morning
    3  the dim room: a clock shows up in the rooster's chest, its hands run to four: KUKURUYUK
    4  three roosters on one perch: the boss (a small crown) crows first, the other two wait their turn
    5  back at the house: Darto's rooster wears the crown, BOS KANDANG; Darto is proud, Lastri gives up
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Darto and Lastri wave from the yard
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
KX, KY = X + 1.75, 1.0              # the coop
KTOP = 0.86                           # the coop roof, where the rooster stands
DX, DY, DF = X + 0.2, 0.8, R(40)      # Darto
LX, LY, LF = X - 0.6, 0.9, R(22)      # Lastri
RUB = (R(-128), 0, R(-28))            # right hand up to the eye
YAWN = (R(-150), 0, R(-10))           # left arm up over the head


def front(a):
    return Vector((math.sin(a), -math.cos(a), 0))


def ayam(name, loc, s=1.0, facing=0.0, body=(196, 92, 40), neck=(232, 152, 62), tail=(34, 70, 62)):
    """A cartoon rooster about 0.7 tall at s=1, its front along -y. Returns a dict: root, neck (tilts
    back to crow), jaw (lower beak hinge), wings (two hinges), head (object) and beak tip (local)."""
    A = {}
    root = d.empty(name, (0, 0, 0))            # built at the origin, then moved
    A["root"] = root
    dark = (tail[0] + 10, tail[1] + 10, tail[2] + 10)
    d.ball(f"{name}.badan", 0.17, (0, 0.03, 0.31), body, (0.9, 1.15, 0.95), root, line=0.006, seg=24)
    d.ball(f"{name}.dada", 0.12, (0, -0.09, 0.3), (150, 62, 32), (1, 0.9, 1.1), root, line=0.005, seg=20)
    for k in range(5):                                    # the tail: a fan of long dark feathers
        a = R(-30 + k * 15)
        d.ball(f"{name}.ekor{k}", 0.12, (math.sin(a) * 0.06, 0.24, 0.5), tail if k % 2 else dark,
               (0.22, 0.5, 1.45), root, line=0.005, seg=16, rot=(R(-30), a, 0))
    wings = []
    for sx in (-1, 1):
        h = d.empty(f"{name}.sayap{sx}", (0.15 * sx, 0.02, 0.38), root)
        d.ball(f"{name}.sayap{sx}.bulu", 0.11, (0.15 * sx, 0.06, 0.32), (164, 68, 34), (0.32, 1.1, 0.75), h,
               line=0.005, seg=16)
        wings.append(h)
    A["wings"] = wings
    for sx in (-1, 1):
        d.cyl(f"{name}.kaki{sx}", 0.016, 0.18, (0.055 * sx, 0.0, 0.09), (240, 186, 56), root, verts=10,
              line=0.003)
        for t in (-1, 0, 1):
            d.box(f"{name}.jari{sx}{t}", (0.016, 0.07, 0.012), (0.055 * sx + 0.02 * t, -0.03, 0.006),
                  (240, 186, 56), root, bevel=0.004, line=0.002, rot=(0, 0, R(25 * t)))
    nk = d.empty(f"{name}.leher", (0, -0.1, 0.38), root)
    A["neck"] = nk
    d.ball(f"{name}.leher.bulu", 0.085, (0, -0.13, 0.47), neck, (1, 1, 1.5), nk, line=0.005, seg=20)
    A["head"] = d.ball(f"{name}.kepala", 0.08, (0, -0.16, 0.6), neck, parent=nk, line=0.005, seg=20)
    for k in range(3):                                    # comb
        d.ball(f"{name}.jengger{k}", 0.034 + 0.006 * (k == 1), (0, -0.2 + k * 0.04, 0.68 + 0.012 * (k == 1)),
               (222, 34, 44), parent=nk, line=0.004, seg=14)
    d.ball(f"{name}.gelambir", 0.03, (0, -0.215, 0.515), (222, 34, 44), (0.7, 0.8, 1.35), nk, line=0.003,
           seg=12)
    for sx in (-1, 1):
        d.ball(f"{name}.mata{sx}", 0.027, (0.052 * sx, -0.205, 0.625), (255, 255, 255), parent=nk, line=0.003,
               seg=14)
        d.ball(f"{name}.pupil{sx}", 0.014, (0.06 * sx, -0.226, 0.627), (20, 20, 24), parent=nk, line=0,
               seg=10)
    d.cyl(f"{name}.paruh", 0.028, 0.075, (0, -0.25, 0.598), (246, 196, 60), nk, r2=0.003, verts=12,
          line=0.003, rot=(R(90), 0, 0))
    jaw = d.empty(f"{name}.rahang", (0, -0.22, 0.585), nk)
    d.cyl(f"{name}.paruh_bawah", 0.022, 0.055, (0, -0.25, 0.582), (230, 170, 46), jaw, r2=0.003, verts=12,
          line=0.003, rot=(R(90), 0, 0))
    A["jaw"] = jaw
    A["tip"] = (0, -0.3, 0.6)
    root.location = loc
    root.scale = (s, s, s)
    root.rotation_euler = (0, 0, facing)
    d.key(root, 1, location=loc, rotation_euler=(0, 0, facing))
    for ob in [nk, jaw] + wings:
        d.key(ob, 1, rotation_euler=(0, 0, 0))
    return A


def beak_world(A):
    bpy.context.view_layer.update()
    return A["root"].matrix_world @ Vector(A["tip"])


def kokok(A, f0, f1, flap=True):
    """Crow: the neck goes back, the beak opens wide and trembles, the wings beat."""
    nk, jaw = A["neck"], A["jaw"]
    d.key(nk, f0, rotation_euler=(0, 0, 0))
    d.key(nk, f0 + 5, rotation_euler=(R(-42), 0, 0))
    d.key(nk, f1 - 4, rotation_euler=(R(-46), 0, 0))
    d.key(nk, f1 + 2, rotation_euler=(0, 0, 0))
    d.key(jaw, f0 + 2, rotation_euler=(0, 0, 0))
    f, i = f0 + 6, 0
    while f < f1 - 4:
        d.key(jaw, f, rotation_euler=(R(40 if i % 2 else 32), 0, 0))
        f += 3
        i += 1
    d.key(jaw, f1, rotation_euler=(0, 0, 0))
    if flap:
        for k, h in enumerate(A["wings"]):
            sx = -1 if k == 0 else 1
            d.key(h, f0, rotation_euler=(0, 0, 0))
            f, i = f0 + 3, 0
            while f < f0 + 18:
                d.key(h, f, rotation_euler=(0, R((60 if i % 2 == 0 else 10) * -sx), 0))
                f += 3
                i += 1
            d.key(h, f0 + 21, rotation_euler=(0, 0, 0))


def rings(name, loc, f0, cam, n=4, col=(255, 228, 140), every=5, s=1.0):
    """Sound: thin glowing rings that grow out of the beak and vanish."""
    m = d.mat(name, col, 0.3, emit=2.0)
    yaw = pk.face_cam(loc, cam)
    for k in range(n):
        t = d.torus(f"{name}{k}", 0.08 * s, 0.008 * s, loc, col, rot=(R(90), 0, yaw))
        t.data.materials[0] = m
        a = f0 + k * every
        d.key(t, 1, scale=(0, 0, 0))
        d.key(t, a, scale=(0.2, 0.2, 0.2))
        d.key(t, a + 12, scale=(3.0, 3.0, 3.0))
        d.key(t, a + 13, scale=(0, 0, 0))


def feathers(name, loc, f0, n=6, seed=1, col=(196, 92, 40)):
    rr = random.Random(seed)
    for k in range(n):
        b = d.ball(f"{name}{k}", 0.03, loc, col, (0.4, 1, 0.2), line=0.003, seg=10,
                   rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0))
        e = (loc[0] + rr.uniform(-0.45, 0.45), loc[1] + rr.uniform(-0.3, 0.1), loc[2] + rr.uniform(0.1, 0.4))
        d.key(b, 1, scale=(0, 0, 0))
        d.key(b, f0 - 1, scale=(0, 0, 0), location=loc)
        d.key(b, f0 + 2, scale=(1, 1, 1))
        d.key(b, f0 + 12, location=e, rotation_euler=(rr.uniform(0, 3), rr.uniform(0, 3), 1))
        d.key(b, f0 + 40, location=(e[0], e[1], max(0.02, e[2] - 0.6)), scale=(1, 1, 1))
        d.key(b, f0 + 46, scale=(0, 0, 0))


def jam(name, loc, r, parent=None):
    """A round clock face toward -y with two hands on hinges (positive y rotation is clockwise)."""
    root = d.empty(name, loc, parent)
    d.cyl(f"{name}.muka", r, 0.02, loc, (250, 248, 238), root, rot=(R(90), 0, 0), verts=40, line=0.004)
    d.torus(f"{name}.bingkai", r, 0.012, loc, (214, 64, 52), root, rot=(R(90), 0, 0))
    for k in range(12):
        a = k * math.pi / 6
        d.ball(f"{name}.titik{k}", r * (0.07 if k % 3 == 0 else 0.04),
               (loc[0] + math.sin(a) * r * 0.8, loc[1] - 0.015, loc[2] + math.cos(a) * r * 0.8), (40, 40, 48),
               parent=root, line=0, seg=8)
    hands = []
    for nm, ln, w in (("pendek", 0.5, 0.06), ("panjang", 0.75, 0.04)):
        h = d.empty(f"{name}.jarum_{nm}", (loc[0], loc[1] - 0.02, loc[2]), root)
        d.box(f"{name}.jarum_{nm}.batang", (r * w, 0.008, r * ln), (loc[0], loc[1] - 0.02, loc[2] + r * ln / 2),
              (40, 40, 48), h, bevel=0.002, line=0)
        hands.append(h)
    d.ball(f"{name}.poros", r * 0.06, (loc[0], loc[1] - 0.03, loc[2]), (214, 64, 52), parent=root, line=0, seg=8)
    return root, hands


def mahkota(name, loc, s, parent):
    m = d.mat("emas_mahkota", (246, 196, 52), 0.25, metal=0.6, emit=0.4)
    root = d.empty(name, loc, parent)
    band = d.cyl(f"{name}.lingkar", 0.06 * s, 0.035 * s, loc, (246, 196, 52), root, verts=20, line=0.003)
    band.data.materials[0] = m
    for k in range(5):
        a = k * 2 * math.pi / 5
        t = d.cyl(f"{name}.gerigi{k}", 0.016 * s, 0.05 * s,
                  (loc[0] + math.cos(a) * 0.05 * s, loc[1] + math.sin(a) * 0.05 * s, loc[2] + 0.04 * s),
                  (246, 196, 52), root, r2=0.002, verts=8, line=0.002)
        t.data.materials[0] = m
    return root


def build(c):
    END = c.last
    c.malam = latar.malam(X)
    # a bamboo coop in the yard, right of the door
    bam, bam2 = (196, 168, 96), (176, 146, 78)
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.cyl(f"tiang_kandang{sx}{sy}", 0.03, 0.8, (KX + 0.5 * sx, KY + 0.35 * sy, 0.4), bam2, verts=10,
                  line=0.004)
    for i in range(11):
        x = KX - 0.5 + i * 0.1
        d.cyl(f"jeruji{i}", 0.014, 0.72, (x, KY - 0.35, 0.38), bam if i % 2 else bam2, verts=8, line=0.003)
    for z in (0.05, 0.4, 0.76):
        d.box(f"palang_kandang{z}", (1.06, 0.05, 0.04), (KX, KY - 0.36, z), (150, 116, 60), bevel=0.008,
              line=0.003)
    d.box("dinding_kandang", (1.0, 0.04, 0.76), (KX, KY + 0.35, 0.38), (168, 132, 70), bevel=0.01, line=0.004)
    d.box("atap_kandang", (1.2, 0.86, 0.06), (KX, KY, KTOP - 0.03), (150, 98, 58), bevel=0.015, line=0.005)
    c.jago = ayam("jago", (KX, KY - 0.05, KTOP), s=1.15, facing=R(-25))
    darto = d.person("Darto", dict(d.LOOK["warga_a"], shirt=(204, 84, 70), pants=(64, 92, 72)), (DX, DY, 0),
                     facing=DF)
    lastri = d.person("Lastri", dict(d.LOOK["warga_d"], shirt=(168, 138, 210), pants=(118, 86, 150)),
                      (LX, LY, 0), facing=LF)
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"darto": darto, "lastri": lastri, "mbah": mbah}
    for P, ph in ((darto, 0.0), (lastri, 1.7), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"darto": [], "lastri": []}
    # the crown that Darto's rooster gets at the end
    bpy.context.view_layer.update()
    hp = g.wpos(c.jago["head"])
    c.crown = mahkota("mahkota_jago", (hp.x, hp.y + 0.03, hp.z + 0.13), 1.15, c.jago["neck"])
    g.show(c.crown, [(1, False), (c.at(5, 0.08), True), (c.at("outro", 0.52), True)])
    # a scooter for the second guess, with a rider
    c.M = pk.motor("motor_lewat", (X - 6.0, -1.4, 0), col=(40, 120, 200), facing=0.0, s=1.0)
    c.rider = d.person("Ojek", dict(d.LOOK["warga_b"], shirt=(90, 150, 90)), (X - 6.12, -1.4, 0.35),
                       facing=R(90))
    # the lab: a dim room and three roosters on a perch
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    c.ruang = d.empty("ruang_redup", (x0, y0, zt))
    d.box("ruang.lantai", (1.6, 1.0, 0.04), (x0, y0 + 0.2, zt + 0.02), (120, 104, 84), c.ruang, bevel=0.01,
          line=0.004)
    d.box("ruang.dinding", (1.6, 0.05, 1.3), (x0, y0 + 0.7, zt + 0.67), (92, 86, 96), c.ruang, bevel=0.01,
          line=0.004)
    d.cyl("ruang.kabel", 0.006, 0.4, (x0 + 0.35, y0 + 0.2, zt + 1.3), (30, 30, 30), c.ruang, verts=6, line=0)
    c.bulb = d.ball("ruang.bohlam", 0.05, (x0 + 0.35, y0 + 0.2, zt + 1.08), (255, 220, 150), parent=c.ruang,
                    line=0.003, seg=16)
    bm = c.bulb.data.materials[0]
    bm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = d.srgb((255, 210, 140))
    bm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.2
    c.lab_ayam = ayam("ayam_lab", (x0 - 0.1, y0 + 0.2, zt + 0.04), s=1.0, facing=R(-12))
    g.show(c.ruang, [(1, False), (c.at(2, 0.5) - 6, True), (c.at(4, 0.0) - 8, False)])
    g.show(c.lab_ayam["root"], [(1, False), (c.at(2, 0.5) - 6, True), (c.at(4, 0.0) - 8, False)])
    c.lab_jam, c.lab_jarum = jam("jam_dada", (x0 - 0.1, y0 - 0.07, zt + 0.36), 0.12)
    g.show(c.lab_jam, [(1, False), (c.at(3, 0.15), True), (c.at(4, 0.0) - 8, False)])
    # the perch for the three roosters
    c.tengger = d.empty("tengger", (x0, y0, zt))
    d.cyl("tengger.batang", 0.03, 2.0, (x0, y0 + 0.3, zt + 0.35), (170, 130, 70), c.tengger,
          rot=(0, R(90), 0), verts=12, line=0.004)
    for sx in (-1, 1):
        d.cyl(f"tengger.kaki{sx}", 0.025, 0.36, (x0 + 0.95 * sx, y0 + 0.3, zt + 0.18), (150, 112, 60),
              c.tengger, verts=10, line=0.003)
    c.trio = [ayam("bos", (x0 - 0.6, y0 + 0.3, zt + 0.37), s=1.0, facing=R(-5)),
              ayam("jago2", (x0, y0 + 0.3, zt + 0.37), s=0.82, facing=R(-10), body=(230, 226, 214),
                   neck=(240, 236, 226), tail=(60, 60, 70)),
              ayam("jago3", (x0 + 0.6, y0 + 0.3, zt + 0.37), s=0.82, facing=R(10), body=(60, 56, 54),
                   neck=(196, 140, 60), tail=(30, 34, 40))]
    bpy.context.view_layer.update()
    hb = g.wpos(c.trio[0]["head"])
    mahkota("mahkota_bos", (hb.x, hb.y + 0.03, hb.z + 0.12), 1.0, c.trio[0]["neck"])
    for ob in [c.tengger] + [A["root"] for A in c.trio]:
        g.show(ob, [(1, False), (c.at(4, 0.0) - 8, True), (c.at(5, 0.0) - 8, False)])

    _buka(c, darto, lastri)
    _tebak(c, darto, lastri)
    _tebak2(c, darto, lastri)
    _jawab(c)
    _jawab2(c)
    _hasil(c, darto, lastri)
    g.mbah_part(c, mbah)
    _outro(c, darto, lastri, mbah)
    g.blinks(c, {"darto": (darto, 30, 97), "lastri": (lastri, 20, 83)})
    g.night(c, [(c.at(2, 0.5) - 6, c.at(5, 0.0) - 9), (c.at("mbah", 0.0) - 6, c.at("outro", 0.52) - 1)])


def sleepy(P, f0, f1):
    for e in P["eyes"]:
        d.key(e, f0, scale=(1.05, 1, 0.45))
        d.key(e, f1, scale=(1.05, 1, 0.45))
        d.key(e, f1 + 4, scale=(1, 1, 1))


# --- 0 buka: the rooster crows in the dark --------------------------------------------------------
def _buka(c, darto, lastri):
    f = lambda u: c.at(0, u)
    A = c.jago
    tip = beak_world(A)
    cam_j = (KX - 0.3, KY - 1.6, 1.5)
    pk.pop_text("jam4", "jam 4 pagi", (X + 0.4, 1.2, 2.55), 0.16, (250, 236, 180), f(0.0), f(0.3),
                cam=(X + 0.5, -3.4, 1.8), emit=1.2)
    kokok(A, f(0.12), f(0.34))
    rings("suara1", tuple(tip), f(0.14), cam_j, n=4, s=0.55)
    pk.pop_text("kukuruyuk", "KUKURUYUUUK!", (KX - 0.02, KY - 0.25, 1.74), 0.055, (255, 200, 70), f(0.15), f(0.35),
                cam=cam_j, emit=0.9, edge=(25, 22, 30))
    # the two are half asleep
    sleepy(darto, 1, f(0.5))
    sleepy(lastri, 1, f(0.33))
    c.hold["darto"].append((1, f(0.5) + 4))
    c.hold["lastri"].append((1, f(0.33) + 4))
    g.surprise(lastri, f(0.36), f(0.39), f(0.42), f(0.46), arms=False)
    la, ra = lastri["arm_l"], lastri["arm_r"]
    m = lastri["mouth"]
    d.key(la, f(0.46), rotation_euler=(0, 0, 0))
    d.key(la, f(0.5), rotation_euler=YAWN)
    d.key(la, f(0.6), rotation_euler=YAWN)
    d.key(la, f(0.64), rotation_euler=(0, 0, 0))
    d.key(m, f(0.47), scale=(1, 1, 1))
    d.key(m, f(0.5), scale=(1.5, 1, 4.0))
    d.key(m, f(0.6), scale=(1.5, 1, 4.0))
    d.key(m, f(0.63), scale=(1, 1, 1))
    for e in lastri["eyes"]:
        d.key(e, f(0.48), scale=(1.1, 1, 0.12))
        d.key(e, f(0.62), scale=(1.1, 1, 0.12))
        d.key(e, f(0.65), scale=(1, 1, 1))
    c.hold["lastri"].append((f(0.46), f(0.66)))
    pk.pop_text("hoam", "hoaaam", (LX - 0.15, LY - 0.3, 2.0), 0.13, (40, 60, 170), f(0.5), f(0.62),
                cam=(X - 0.2, -1.8, 1.5), emit=0.8)
    d.key(ra, f(0.6), rotation_euler=(0, 0, 0))
    d.key(ra, f(0.64), rotation_euler=RUB)
    for i, u in enumerate((0.67, 0.7, 0.73)):
        d.key(ra, f(u), rotation_euler=(RUB[0], 0, RUB[2] + R(10 if i % 2 else -10)))
    d.key(ra, f(0.76), rotation_euler=(0, 0, 0))
    g.scratch_head(darto, f(0.4), f(0.62), arm="arm_l")
    # she points at the rooster and asks
    g.point_at(lastri, f(0.78), f(1.0) + 4, arm="arm_r")
    d.talk(lastri, f(0.78), f(0.98), c.fps, 1.0)
    pk.pop_text("tanya", "lihat apa sih?", (LX + 0.1, LY - 0.3, 2.15), 0.09, (240, 220, 150), f(0.8),
                f(1.0) + 4, cam=(X - 0.2, -1.8, 1.5), emit=0.9)
    g.turn(darto, f(0.8), f(0.86), R(70))
    # cameras
    c.shot("subuh", 1, [(1, (X + 0.5, -3.4, 1.8), (X + 0.6, 1.2, 1.2)),
                        (f(0.12), (X + 0.6, -3.1, 1.75), (X + 0.7, 1.2, 1.2))], 26, 4.0)
    c.shot("jago", f(0.12), [(f(0.12), cam_j, (KX, KY, 1.32)),
                             (f(0.36), (KX - 0.28, KY - 1.42, 1.48), (KX, KY, 1.32))], 32, 3.0)
    c.shot("ngantuk", f(0.36), [(f(0.36), (X - 0.2, -1.8, 1.5), (X - 0.2, 0.85, 1.15)),
                                (f(0.76), (X - 0.2, -1.6, 1.5), (X - 0.2, 0.85, 1.15))], 26, 4.0)
    lf = Vector((LX, LY, 1.45)) + front(LF) * 1.6 + Vector((-0.35, 0, 0.05))
    c.shot("tanya", f(0.76), [(f(0.76), tuple(lf), (LX, LY, 1.35)),
                              (f(1.0) + 8, tuple(lf - front(LF) * 0.15), (LX, LY, 1.36))], 32, 3.0)


# --- 1 tebak: morning light? A sun rises beside the house, then sinks back --------------------------
def _tebak(c, darto, lastri):
    f = lambda u: c.at(1, u)
    d.talk(lastri, f(0.02), f(0.32), c.fps, 1.0)
    g.happy(lastri, f(0.05), f(0.35))
    c.hold["lastri"].append((f(0.03), f(0.38)))
    sx, sy = X + 7.0, 9.0
    sun = d.ball("matahari_palsu", 0.7, (sx, sy, 0.2), (255, 190, 70), line=0, seg=32)
    sm = sun.data.materials[0]
    sm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = d.srgb((255, 176, 60))
    sm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0
    d.key(sun, 1, location=(sx, sy, -1.0))
    d.key(sun, f(0.12), location=(sx, sy, -1.0))
    d.key(sun, f(0.38), location=(sx, sy, 2.2))
    d.key(sun, f(0.6), location=(sx, sy, 2.2))
    d.key(sun, f(0.8), location=(sx, sy, -1.2))
    pk.pop_text("cahaya", "cahaya pagi?", (X + 3.0, 1.2, 2.15), 0.2, (255, 200, 90), f(0.2), f(0.6),
                cam=(X + 1.4, -2.8, 1.3), emit=1.2)
    pk.pop_text("gelap", "masih GELAP", (X + 3.0, 1.2, 2.15), 0.2, (170, 190, 255), f(0.72), f(1.0) + 4,
                cam=(X + 1.4, -2.8, 1.3), emit=1.2)
    # the rooster turns its head to the sun, then back
    nk = c.jago["neck"]
    d.key(nk, f(0.2), rotation_euler=(0, 0, 0))
    d.key(nk, f(0.28), rotation_euler=(R(-12), 0, R(50)))
    d.key(nk, f(0.62), rotation_euler=(R(-12), 0, R(50)))
    d.key(nk, f(0.7), rotation_euler=(0, 0, 0))
    g.shake_head(darto, f(0.66), f(0.86))
    g.slump(lastri, f(0.75), f(1.0))
    c.shot("tebak", f(0.0) - 6, [(f(0.0) - 6, (X - 0.2, -1.8, 1.5), (X - 0.2, 0.85, 1.15)),
                                 (f(0.15), (X - 0.2, -1.65, 1.5), (X - 0.2, 0.85, 1.15))], 26, 4.0)
    c.shot("langit", f(0.15), [(f(0.15), (X + 1.4, -2.8, 1.3), (X + 4.4, 6.0, 1.9)),
                               (f(0.66), (X + 1.5, -2.6, 1.3), (X + 4.4, 6.0, 2.0))], 24, 6.0)
    c.shot("tebak_b", f(0.66), [(f(0.66), (X + 0.4, -2.9, 1.6), (X + 0.5, 1.0, 1.1)),
                                (f(1.0) + 8, (X + 0.4, -2.7, 1.6), (X + 0.5, 1.0, 1.1))], 26, 4.0)


# --- 2 tebak2: a motorbike? Then a dim little room ------------------------------------------------
def _tebak2(c, darto, lastri):
    f = lambda u: c.at(2, u)
    M, rider = c.M, c.rider
    g.ride_pose(rider, 1, True)
    for k in ("leg_l", "leg_r"):
        d.key(rider[k], 1, rotation_euler=(R(-60), 0, 0))
    pk.lamp(M, 1, True)
    pk.ride(M, f(0.04), f(0.34), (X - 6.0, -1.4), (X + 6.5, -1.4), extra=[(rider["root"], (-0.12, 0))])
    pk.pop_text("brem", "BREEEM", (X - 0.3, -1.2, 1.5), 0.16, (240, 240, 250), f(0.12), f(0.3),
                cam=(X + 0.5, -4.6, 1.4), emit=1.0)
    A = c.jago
    root = A["root"]
    p = tuple(root.location)
    d.key(root, f(0.16), location=p)
    d.key(root, f(0.19), location=(p[0], p[1], p[2] + 0.3))
    d.key(root, f(0.24), location=p)
    for h in A["wings"]:
        d.key(h, f(0.16), rotation_euler=(0, 0, 0))
        d.key(h, f(0.18), rotation_euler=(0, R(55 if h.name.endswith("-1") else -55), 0))
        d.key(h, f(0.2), rotation_euler=(0, R(10 if h.name.endswith("-1") else -10), 0))
        d.key(h, f(0.22), rotation_euler=(0, R(55 if h.name.endswith("-1") else -55), 0))
        d.key(h, f(0.25), rotation_euler=(0, 0, 0))
    feathers("bulu", (KX, KY - 0.05, KTOP + 0.4), f(0.18), n=7, seed=3)
    pk.pop_text("kaget", "!!", (KX - 0.1, KY - 0.2, 1.8), 0.16, (255, 90, 70), f(0.18), f(0.32),
                cam=(X + 0.5, -4.6, 1.4), emit=1.0)
    d.talk(lastri, f(0.3), f(0.48), c.fps, 1.0)
    g.point_at(lastri, f(0.3), f(0.48), arm="arm_r")
    g.happy(lastri, f(0.32), f(0.48))
    c.hold["lastri"].append((f(0.3), f(0.5)))
    # the dim room: the light stays low, and near morning it crows all the same
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    pk.pop_text("redup", "lampu REDUP terus", (x0, y0 + 0.2, zt + 1.3), 0.085, (255, 214, 140), f(0.55),
                f(0.82), cam=(x0, y0 - 1.6, zt + 0.75), emit=1.0)
    A2 = c.lab_ayam
    kokok(A2, f(0.78), f(0.95))
    tip = beak_world(A2)
    rings("suara_lab", tuple(tip), f(0.8), (x0, y0 - 1.6, zt + 0.75), n=3, s=0.8)
    pk.pop_text("kukuruyuk2", "tetap KUKURUYUK!", (x0, y0 + 0.2, zt + 1.3), 0.085, (255, 200, 70), f(0.83),
                f(1.0) + 4, cam=(x0, y0 - 1.6, zt + 0.75), emit=1.2)
    c.shot("motor", f(0.0) - 6, [(f(0.0) - 6, (X + 0.5, -4.6, 1.4), (X + 0.6, 0.2, 1.0)),
                                 (f(0.5), (X + 0.5, -4.3, 1.4), (X + 0.6, 0.2, 1.0))], 26, 5.0)
    c.shot("redup", f(0.5), [(f(0.5), (x0, y0 - 1.6, zt + 0.75), (x0, y0 + 0.2, zt + 0.55)),
                             (f(1.0) + 8, (x0, y0 - 1.4, zt + 0.72), (x0, y0 + 0.2, zt + 0.52))], 30, 5.0)


# --- 3 jawab: a clock inside -------------------------------------------------------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    root = c.lab_jam
    d.key(root, 1, scale=(1, 1, 1))
    short, long_ = c.lab_jarum
    d.key(short, f(0.15), rotation_euler=(0, R(60), 0))
    d.key(long_, f(0.15), rotation_euler=(0, 0, 0))
    d.key(short, f(0.72), rotation_euler=(0, R(120), 0))
    d.key(long_, f(0.72), rotation_euler=(0, R(360 * 2), 0))
    for fc in (short, long_):
        if fc.animation_data and fc.animation_data.action:
            for cv in fc.animation_data.action.fcurves:
                for kp in cv.keyframe_points:
                    kp.interpolation = "LINEAR"
    cam = (x0, y0 - 1.35, zt + 0.7)
    pk.pop_text("jamtubuh", "JAM di dalam tubuh", (x0, y0 + 0.2, zt + 1.15), 0.08, (255, 214, 140), f(0.18),
                f(0.6), cam=cam, emit=1.0)
    pk.pop_text("jepang", "penelitian di Jepang", (x0, y0 + 0.2, zt + 1.15), 0.065, (200, 220, 255), f(0.62),
                f(1.0) + 4, cam=cam, emit=1.0)
    pk.pop_text("jam4b", "4", (x0 + 0.32, y0 + 0.1, zt + 0.75), 0.14, (255, 120, 80), f(0.72), f(1.0) + 4,
                cam=cam, emit=1.2)
    A = c.lab_ayam
    kokok(A, f(0.74), f(0.94))
    tip = beak_world(A)
    rings("suara_jam", tuple(tip), f(0.76), cam, n=3, s=0.8)
    c.shot("dada", f(0.0) - 6, [(f(0.0) - 6, cam, (x0 - 0.05, y0 + 0.1, zt + 0.5)),
                                (f(0.7), (x0, y0 - 1.15, zt + 0.66), (x0 - 0.05, y0 + 0.1, zt + 0.5))], 32, 5.0)
    c.shot("dada2", f(0.7), [(f(0.7), (x0 + 0.2, y0 - 1.5, zt + 0.78), (x0 - 0.05, y0 + 0.1, zt + 0.55)),
                             (f(1.0) + 8, (x0 + 0.15, y0 - 1.4, zt + 0.76), (x0 - 0.05, y0 + 0.1, zt + 0.55))],
           30, 5.0)


# --- 4 jawab2: the boss first, the others wait their turn -----------------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    cam = (x0, y0 - 2.1, zt + 0.95)
    bos, j2, j3 = c.trio
    kokok(bos, f(0.1), f(0.32))
    rings("suara_bos", tuple(beak_world(bos)), f(0.12), cam, n=4)
    pk.pop_text("n1", "1", (x0 - 0.6, y0 + 0.3, zt + 1.25), 0.14, (255, 210, 80), f(0.12), f(1.0) + 4, cam=cam,
                emit=1.2)
    pk.pop_text("bosduluan", "bos kandang DULUAN", (x0, y0 + 0.4, zt + 1.55), 0.085, (255, 214, 140), f(0.14),
                f(0.5), cam=cam, emit=1.0)
    # the other two turn to look at the boss and wait
    for A, ang in ((j2, R(40)), (j3, R(38))):
        nk = A["neck"]
        d.key(nk, f(0.1), rotation_euler=(0, 0, 0))
        d.key(nk, f(0.16), rotation_euler=(0, 0, -ang))
        d.key(nk, f(0.4), rotation_euler=(0, 0, -ang))
        d.key(nk, f(0.46), rotation_euler=(0, 0, 0))
    pk.pop_text("tunggu", "...", (x0 + 0.3, y0 + 0.3, zt + 1.05), 0.12, (220, 220, 230), f(0.18), f(0.42),
                cam=cam, emit=0.8)
    kokok(j2, f(0.5), f(0.66))
    rings("suara_j2", tuple(beak_world(j2)), f(0.52), cam, n=3, s=0.8)
    pk.pop_text("n2", "2", (x0, y0 + 0.3, zt + 1.12), 0.12, (230, 230, 240), f(0.52), f(1.0) + 4, cam=cam,
                emit=1.0)
    kokok(j3, f(0.72), f(0.88))
    rings("suara_j3", tuple(beak_world(j3)), f(0.74), cam, n=3, s=0.8)
    pk.pop_text("n3", "3", (x0 + 0.6, y0 + 0.3, zt + 1.12), 0.12, (230, 230, 240), f(0.74), f(1.0) + 4, cam=cam,
                emit=1.0)
    pk.pop_text("giliran", "yang lain nunggu GILIRAN", (x0, y0 + 0.4, zt + 1.55), 0.075, (200, 220, 255),
                f(0.52), f(1.0) + 4, cam=cam, emit=1.0)
    c.shot("tengger", f(0.0) - 6, [(f(0.0) - 6, cam, (x0, y0 + 0.3, zt + 0.75)),
                                   (f(1.0) + 8, (x0, y0 - 1.9, zt + 0.92), (x0, y0 + 0.3, zt + 0.75))], 30, 6.0)


# --- 5 hasil: the boss of the coop; Lastri gives up --------------------------------------------------
def _hasil(c, darto, lastri):
    f = lambda u: c.at(5, u)
    A = c.jago
    cam_j = (KX - 0.3, KY - 1.6, 1.5)
    kokok(A, f(0.1), f(0.3))
    rings("suara_akhir", tuple(beak_world(A)), f(0.12), cam_j, n=4, s=0.55)
    pk.pop_text("boskandang", "BOS KANDANG", (KX - 0.04, KY - 0.25, 1.74), 0.062, (255, 210, 80), f(0.12),
                f(0.4), cam=cam_j, emit=0.9, edge=(25, 22, 30))
    g.proud(darto, f(0.36), f(1.0) + 4)
    c.hold["darto"].append((f(0.36), f(1.0) + 8))
    g.shrug(lastri, f(0.45), f(0.7))
    d.talk(lastri, f(0.5), f(0.7), c.fps, 1.0)
    g.slump(lastri, f(0.72), f(1.0))
    pk.pop_text("yaudah", "ya sudah...", (LX + 0.1, LY - 0.3, 2.02), 0.13, (40, 60, 170), f(0.52),
                f(1.0) + 4, cam=(X - 0.15, -1.9, 1.5), emit=0.9)
    c.shot("bos", f(0.0) - 6, [(f(0.0) - 6, cam_j, (KX, KY, 1.32)),
                               (f(0.34), (KX - 0.28, KY - 1.42, 1.48), (KX, KY, 1.34))], 32, 3.0)
    c.shot("pasrah", f(0.34), [(f(0.34), (X - 0.15, -1.9, 1.5), (X - 0.15, 0.85, 1.15)),
                               (f(1.0) + 8, (X - 0.15, -1.7, 1.5), (X - 0.15, 0.85, 1.15))], 26, 4.0)


# --- outro -------------------------------------------------------------------------------------------
def _outro(c, darto, lastri, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for P, loc, a in ((lastri, (X - 0.5, 0.9), R(6)), (darto, (X + 0.35, 0.95), R(-8))):
        r_ = P["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.0), rotation_euler=(0, 0, a))
        for k in ("leg_l", "leg_r", "arm_l", "arm_r", "head", "chest"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    g.wave(c, lastri, "lastri", f(0.54), c.last, arm="arm_l")
    g.wave(c, darto, "darto", f(0.54), c.last, arm="arm_r")
    c.shot("akhir", t, [(t, (X + 0.3, -1.9, 1.5), (X + 0.3, 1.0, 1.1)),
                        (f(1.0) + 12, (X + 0.3, -1.65, 1.48), (X + 0.3, 1.0, 1.1))], 26, 4.0)


def after_smooth(c):
    g.after_smooth(c)
    for h in c.lab_jarum:                      # clock hands run at a steady pace
        if h.animation_data and h.animation_data.action:
            for cv in h.animation_data.action.fcurves:
                for kp in cv.keyframe_points:
                    kp.interpolation = "LINEAR"
