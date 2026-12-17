"""Choreography for "Kenapa kucing suka tidur di motor?" (story id kucing-motor).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  night: Bambang rides home and parks; a village cat trots in, jumps on the seat, circles and sleeps
    1  Ratna: "it's a fan of yours!"; hearts round the cat, Bambang beams; the hearts pop, the cat turns away
    2  the seat turns into a little bed (pillow, blanket, it squishes); Bambang moves the cat to the neighbour's
       scooter; it sniffs, jumps down and goes straight back to his
    3  thermal view: the scooter just ridden glows hot at the engine, the other is cold blue; a glowing cat
       walks past the cold one and curls up on the warm one
    4  two thermometers: a person 37, a cat 38,5; a warm cushion: the person fans himself, the cat dozes;
       a battery over the cat fills up: it saves energy
    5  the cat has crept in by the engine; Bambang taps the seat (tok tok), a soft horn (tin), the cat strolls off
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Bambang and Ratna wave, the cat sits up on the seat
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
SEAT = 0.78


def clear(name, col, alpha, rough=0.08, emit=0.0):
    m = d.mat(name, col, rough, emit=emit)
    m.blend_method = "BLEND"
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


def ornament(P, name, col=(250, 120, 160)):
    """A flower pinned by her hair bun and a rosy mouth, so Ratna reads as a woman at a glance."""
    bpy.context.view_layer.update()
    mw = P["root"].matrix_world
    s = P["root"].scale[0]
    cen = Vector((0.16, 0.2, 1.36))
    pm = d.mat(name + ".kelopak", col, 0.5)
    for k in range(5):
        a = k * 2 * math.pi / 5
        p = mw @ (cen + Vector((0.0, math.cos(a) * 0.04, math.sin(a) * 0.04)))
        d.restyle(d.ball(f"{name}.kelopak{k}", 0.032 * s, tuple(p), col, (0.6, 1, 1), P["head"], line=0.003, seg=12),
                  pm)
    d.ball(f"{name}.putik", 0.022 * s, tuple(mw @ (cen + Vector((0.01, 0, 0)))), (250, 220, 90), parent=P["head"],
           line=0.003, seg=12)
    mo = bpy.data.objects.get(name + ".mulut")
    if mo:
        d.restyle(mo, d.mat("bibir_merah", (190, 50, 70), 0.4))


def build(c):
    END = c.last
    X = 90.0
    c.X = X
    c.malam = latar.malam(X)
    # Bambang's red scooter, and the neighbour's blue one parked further along
    c.M = pk.motor("motor_bambang", (X - 0.3, 0.75, 0), col=(204, 46, 52), facing=0.0, s=1.0)
    c.M2 = pk.motor("motor_tetangga", (X + 1.9, 1.0, 0), col=(54, 112, 204), facing=0.0, s=1.0)
    c.seat = (X - 0.64, 0.75, SEAT)
    c.seat2 = (X + 1.56, 1.0, SEAT)
    bambang = d.person("Bambang", dict(d.LOOK["warga_b"], shirt=(60, 124, 204), pants=(56, 56, 64)),
                       (X - 0.42, 0.75, 0.35), facing=R(90))
    ratna = d.person("Ratna", dict(d.LOOK["warga_c"], shirt=(236, 128, 168), pants=(126, 70, 140)),
                     (X - 1.65, 1.05, 0), facing=R(22))
    ornament(ratna, "Ratna")
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"bambang": bambang, "ratna": ratna, "mbah": mbah}
    c.K = pk.kucing("kucing", (X + 3.0, 0.28, 0), facing=R(180))
    for P, ph in ((bambang, 0.0), (ratna, 1.7), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"bambang": [], "ratna": []}

    _buka(c, bambang)
    _tebak(c, bambang, ratna)
    _tebak2(c, bambang, ratna)
    _jawab(c)
    _jawab2(c)
    _hasil(c, bambang, ratna)
    g.mbah_part(c, mbah)
    _outro(c, bambang, ratna, mbah)
    g.night(c, [(c.at("mbah", 0.0) - 6, c.at("outro", 0.52) - 1)])
    g.blinks(c, {"bambang": (bambang, 30, 97), "ratna": (ratna, 20, 83)})


# --- 0 buka: ride home, park, the cat takes the seat ----------------------------------------------
def _buka(c, bambang):
    f = lambda u: c.at(0, u)
    X, M, K = c.X, c.M, c.K
    root = bambang["root"]
    # riding in with the headlight on, then the light goes off and he gets down
    g.ride_pose(bambang, 1, True)
    for k in ("leg_l", "leg_r"):
        d.key(bambang[k], 1, rotation_euler=(R(-60), 0, 0))
    pk.lamp(M, 1, True)
    start = (X - 4.2, 0.75)
    pk.ride(M, 1, f(0.22), start, (X - 0.3, 0.75), extra=[(root, (-0.12, 0))])
    d.key(root, 1, rotation_euler=(0, 0, R(90)))
    pk.lamp(M, f(0.27), False)
    d.key(root, f(0.29), location=(X - 0.42, 0.75, 0.35), rotation_euler=(0, 0, R(90)))
    d.key(root, f(0.33), location=(X - 0.42, 1.25, 0.0), rotation_euler=(0, 0, R(150)))
    for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
        d.key(bambang[k], f(0.29), rotation_euler=(R(-60), 0, 0) if k.startswith("leg") else (R(-62), 0, 0))
        d.key(bambang[k], f(0.33), rotation_euler=(0, 0, 0))
    g.walk(bambang, f(0.34), f(0.47), (X - 0.42, 1.25), (X + 0.9, 1.18))
    g.turn(bambang, f(0.48), f(0.52), math.pi)                 # at the door, back to us
    g.turn(bambang, f(0.8), f(0.84), R(-12))                   # turns round, sees the cat
    g.shrug(bambang, f(0.86), f(1.0) + 8)
    c.hold["bambang"].append((f(0.86), f(1.0) + 8))
    # the cat trots in, jumps on the seat, circles and sleeps
    g.appear(K["root"], f(0.4))
    pk.walk(K, f(0.42), f(0.54), (X + 2.6, 0.28), (c.seat[0], 0.28))
    pk.leap(K, f(0.555), f(0.6), (c.seat[0], 0.28, 0.0), c.seat, h=0.3)
    c.cat_h = pk.settle(K, f(0.61), f(0.7), R(90), R(0))
    pk.breathe(K, f(0.7), c.at(2, 0.4))
    pk.zzz("zzz_a", (c.seat[0] + 0.18, c.seat[1] - 0.1, SEAT + 0.32), f(0.72), c.at(1, 0.34))
    # cameras
    c.shot("malam", 1, [(1, (X - 2.2, -3.5, 1.55), (X - 3.4, 0.9, 0.8)),
                        (f(0.12), (X - 1.6, -3.4, 1.55), (X - 1.9, 0.9, 0.8)),
                        (f(0.24), (X - 0.8, -3.3, 1.6), (X - 0.5, 0.95, 0.82))], 26, 4.0)
    c.shot("parkir", f(0.24), [(f(0.24), (X + 0.2, -1.9, 1.25), (X - 0.2, 0.85, 0.75)),
                               (f(0.4), (X + 0.35, -2.1, 1.3), (X + 0.1, 0.95, 0.8))], 28, 3.5)
    c.shot("datang", f(0.4), [(f(0.4), (X + 1.3, -1.7, 0.34), (X + 2.5, 0.28, 0.18)),
                              (f(0.555), (X + 0.3, -1.6, 0.38), (X - 0.55, 0.3, 0.25))], 36, 2.6)
    c.shot("lompat", f(0.555), [(f(0.555), (X - 0.45, -1.4, 0.8), (c.seat[0], 0.6, 0.6)),
                                (f(0.7), (X - 0.5, -1.25, 0.86), (c.seat[0], 0.6, 0.72))], 32, 3.0)
    c.shot("pulas", f(0.7), [(f(0.7), (c.seat[0] + 0.3, -0.35, 1.15), (c.seat[0] + 0.06, 0.75, 0.86)),
                             (f(0.82), (c.seat[0] + 0.26, -0.25, 1.12), (c.seat[0] + 0.06, 0.75, 0.86))], 32, 2.4)
    c.shot("heran", f(0.82), [(f(0.82), (X - 1.4, -1.5, 1.1), (X + 0.1, 1.0, 0.9)),
                              (f(1.0) + 8, (X - 1.3, -1.35, 1.1), (X + 0.1, 1.0, 0.92))], 26, 4.0)


# --- 1 tebak: "it's a fan of yours"; hearts, then not ---------------------------------------------
def _tebak(c, bambang, ratna):
    f = lambda u: c.at(1, u)
    X, K = c.X, c.K
    d.talk(ratna, f(0.02), f(0.36), c.fps, 1.0)
    g.point_at(ratna, f(0.06), f(0.34), arm="arm_r")
    g.happy(ratna, f(0.14), f(0.34))
    c.hold["ratna"].append((f(0.14), f(0.34) + 4))
    # hearts round the sleeping cat
    sx, sy, sz = c.seat
    hearts = []
    for k in range(5):
        a = k * 2 * math.pi / 5
        loc = (sx + math.cos(a) * 0.26, sy - 0.12, sz + 0.28 + math.sin(a) * 0.14)
        h = pk.heart(f"hati{k}", loc, 0.9)
        h.scale = (0, 0, 0)
        d.key(h, 1, scale=(0, 0, 0))
        t = f(0.32) + k * 3
        d.key(h, t, scale=(0, 0, 0))
        d.key(h, t + 4, scale=(1.25, 1.25, 1.25))
        d.key(h, t + 7, scale=(1, 1, 1))
        fr = t + 8
        i = 0
        while fr < f(0.64):
            d.key(h, fr, scale=(1.12, 1.12, 1.12) if i % 2 else (1, 1, 1))
            fr += 6
            i += 1
        d.key(h, f(0.66), scale=(1.4, 1.4, 1.4))
        d.key(h, f(0.66) + 2, scale=(0, 0, 0))
        hearts.append(h)
    pm = d.mat("asap", (245, 245, 250), 0.6, emit=0.3)
    rr = random.Random(12)
    for k in range(8):                        # the hearts go poof
        p0 = (sx + rr.uniform(-0.25, 0.25), sy - 0.15, sz + 0.28 + rr.uniform(-0.12, 0.12))
        pf = d.ball(f"poof_hati{k}", 0.025, p0, (245, 245, 250), line=0.003, seg=12)
        pf.data.materials[0] = pm
        d.key(pf, 1, scale=(0, 0, 0))
        d.key(pf, f(0.66), scale=(0, 0, 0), location=p0)
        d.key(pf, f(0.66) + 4, scale=(1, 1, 1), location=(p0[0], p0[1], p0[2] + 0.03))
        d.key(pf, f(0.66) + 11, scale=(0, 0, 0), location=(p0[0], p0[1], p0[2] + 0.08))
    # Bambang beams, then deflates; the cat turns its head away without waking
    g.proud(bambang, f(0.38), f(0.62))
    c.hold["bambang"].append((f(0.38), f(0.62) + 4))
    hd = K["head"]
    tidur = pk.POSES["tidur"][3]
    d.key(hd, f(0.67), rotation_euler=tidur)
    d.key(hd, f(0.73), rotation_euler=(R(10), R(20), R(50)))
    d.key(hd, c.at(2, 0.0) - 1, rotation_euler=(R(10), R(20), R(50)))
    d.key(hd, c.at(2, 0.0), rotation_euler=tidur)
    g.slump(bambang, f(0.74), f(1.0) + 4)
    c.hold["bambang"].append((f(0.74), f(1.0) + 6))
    # cameras
    c.shot("ratna", f(0.0), [(f(0.0), (X - 1.2, -0.75, 1.5), (X - 1.6, 1.05, 1.3)),
                             (f(0.34), (X - 1.25, -0.6, 1.5), (X - 1.6, 1.05, 1.32))], 34, 3.0)
    c.shot("bangga", f(0.34), [(f(0.34), (X - 0.2, -1.6, 1.25), (X + 0.2, 0.95, 0.98)),
                               (f(0.62), (X - 0.15, -1.45, 1.25), (X + 0.2, 0.95, 0.98))], 28, 4.0)
    c.shot("cuek", f(0.62), [(f(0.62), (sx + 0.32, -0.38, 1.15), (sx + 0.06, sy, 0.9)),
                             (f(0.78), (sx + 0.28, -0.3, 1.13), (sx + 0.06, sy, 0.9))], 32, 2.4)
    c.shot("lesu", f(0.78), [(f(0.78), (X + 0.45, -1.05, 1.35), (X + 0.9, 1.18, 0.95)),
                             (f(1.0) + 8, (X + 0.5, -0.95, 1.33), (X + 0.9, 1.18, 0.95))], 28, 3.0)


# --- 2 tebak2: a soft seat like a bed? the other seat is soft too; it goes back -------------------
def _tebak2(c, bambang, ratna):
    f = lambda u: c.at(2, u)
    X, K, M = c.X, c.K, c.M
    sx, sy, sz = c.seat
    # the seat becomes a little bed: a pillow, a blanket, and it squishes like a mattress
    pillow = d.ball("bantal", 0.1, (sx + 0.2, sy, sz + 0.03), (250, 250, 246), (1.1, 1.5, 0.45), line=0.005,
                    rough=0.9)
    blanket = d.box("selimut", (0.34, 0.4, 0.05), (sx - 0.04, sy - 0.01, sz + 0.13), (120, 170, 230), bevel=0.02,
                    line=0.005, rot=(0, R(-6), 0))
    d.restyle(blanket, d.stripe_mat("selimut", (120, 170, 230), (250, 250, 250), 26.0, along="X", width=0.35))
    for ob in (pillow, blanket):
        g.appear(ob, f(0.06), f(0.32))
    seat = M["seat"]
    for i, u in enumerate((0.12, 0.15, 0.18, 0.21, 0.24)):
        d.key(seat, f(u), scale=(1.03, 1.03, 0.8) if i % 2 == 0 else (1, 1, 1.05))
    d.key(seat, f(0.27), scale=(1, 1, 1))
    pillow2 = d.ball("bantal2", 0.11, (c.seat2[0], c.seat2[1], SEAT + 0.03), (250, 250, 246), (1.9, 1.5, 0.4),
                     line=0.005, rough=0.9)
    g.appear(pillow2, f(0.46), c.at(5, 0.0))
    # Bambang fetches the cat and sets it on the neighbour's seat
    g.walk(bambang, f(0.3), f(0.4), (X + 0.9, 1.18), (sx, 0.3))
    g.turn(bambang, f(0.4), f(0.42), math.pi)
    for k in ("arm_l", "arm_r"):
        d.key(bambang[k], f(0.42), rotation_euler=(0, 0, 0))
        d.key(bambang[k], f(0.45), rotation_euler=(R(-72), 0, 0))
    g.walk(bambang, f(0.47), f(0.56), (sx, 0.3), (c.seat2[0] - 0.4, 0.45), arms=False)
    for k in ("arm_l", "arm_r"):
        d.key(bambang[k], f(0.56), rotation_euler=(R(-72), 0, 0))
        d.key(bambang[k], f(0.6), rotation_euler=(R(-80), 0, 0))
        d.key(bambang[k], f(0.64), rotation_euler=(0, 0, 0))
    g.turn(bambang, f(0.56), f(0.58), math.pi)
    g.turn(bambang, f(0.66), f(0.7), R(-40))
    g.scratch_head(bambang, f(0.72), f(1.0), arm="arm_r")
    # the cat: woken, carried, put down, sniffs, jumps off, trots back, curls up again
    root = K["root"]
    h = c.cat_h
    d.key(root, f(0.4), location=c.seat, rotation_euler=(0, 0, h))
    pk.pose(K, f(0.4), "tidur")
    pk.pose(K, f(0.43), "berdiri")
    for e in K["eyes"]:
        d.key(e, f(0.44), scale=(1, 1, 0.5))
    d.key(root, f(0.45), location=(sx, 0.3 + 0.4, 0.62), rotation_euler=(0, 0, h))
    d.key(root, f(0.47), location=(sx + 0.4, 0.3, 0.62))
    d.key(root, f(0.56), location=(c.seat2[0] + 0.0, 0.45, 0.62))
    d.key(root, f(0.58), location=(c.seat2[0] - 0.4, 0.45 + 0.4, 0.66))
    top2 = (c.seat2[0], c.seat2[1], SEAT + 0.06)
    d.key(root, f(0.6), location=top2, rotation_euler=(0, 0, h))
    for e in K["eyes"]:
        d.key(e, f(0.6), scale=(1, 1, 1))
    hd = K["head"]
    d.key(hd, f(0.6), rotation_euler=(0, 0, 0))
    for i, u in enumerate((0.62, 0.64)):          # sniff, sniff
        d.key(hd, f(u), rotation_euler=(0, R(30), 0))
        d.key(hd, f(u) + 3, rotation_euler=(0, R(12), 0))
    d.key(hd, f(0.66), rotation_euler=(0, 0, R(25)))
    d.key(hd, f(0.67), rotation_euler=(0, 0, R(-25)))
    d.key(hd, f(0.68), rotation_euler=(0, 0, 0))
    pk.leap(K, f(0.685), f(0.72), top2, (X + 1.2, 0.3, 0.0), h=0.15)
    pk.walk(K, f(0.73), f(0.84), (X + 1.2, 0.3), (sx, 0.28))
    pk.leap(K, f(0.85), f(0.89), (sx, 0.28, 0.0), c.seat, h=0.3)
    c.cat_h = pk.settle(K, f(0.9), f(0.985), R(90), R(0))
    pk.breathe(K, f(0.985), c.at(5, 0.0) - 2)
    # Ratna nods along
    d.talk(ratna, f(0.02), f(0.18), c.fps, 0.8)
    # cameras
    c.shot("kasur", f(0.0), [(f(0.0), (sx + 0.3, -0.55, 1.12), (sx, sy, 0.84)),
                             (f(0.3), (sx + 0.22, -0.4, 1.08), (sx, sy, 0.84))], 34, 2.6)
    c.shot("pindah", f(0.3), [(f(0.3), (X + 0.5, -3.0, 1.55), (X + 0.5, 0.9, 0.8)),
                              (f(0.6), (X + 0.7, -2.8, 1.5), (X + 0.7, 0.9, 0.8))], 26, 4.0)
    c.shot("endus", f(0.6), [(f(0.6), (c.seat2[0] + 0.95, 0.2, 1.15), (c.seat2[0], c.seat2[1], 0.9)),
                             (f(0.685), (c.seat2[0] + 0.85, 0.28, 1.13), (c.seat2[0], c.seat2[1], 0.9))], 34, 2.6)
    c.shot("balik", f(0.685), [(f(0.685), (X + 0.6, -2.4, 0.95), (X + 0.4, 0.8, 0.55)),
                               (f(1.0) + 8, (X + 0.3, -2.2, 0.95), (X + 0.1, 0.8, 0.6))], 26, 4.0)


# --- 3 jawab: thermal view, the warm scooter wins -------------------------------------------------
def _thermal_stage(x0):
    back = bpy.data.objects.get("latar_lab")
    if back:
        m = back.data.materials[0].copy()
        m.name = "latar_termal"
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = d.srgb((10, 12, 30))
        b.inputs["Emission Color"].default_value = d.srgb((12, 14, 40))
        back.data.materials[0] = m
    meja = bpy.data.objects.get("meja_lab")
    if meja:
        d.restyle(meja, d.mat("meja_termal", (14, 16, 40), 0.8))
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and abs(ob.location.x - x0) < 4:
            ob.data.energy *= 0.25


def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    _thermal_stage(x0)
    hot = pk.motor("termal_panas", (x0 - 0.75, y0 + 0.35, zt), facing=0.0, s=0.72, pal=pk.TERMAL_PANAS)
    cold = pk.motor("termal_dingin", (x0 + 0.85, y0 + 0.35, zt), facing=0.0, s=0.72, pal=pk.TERMAL_DINGIN)
    eng = pk.world_point(hot, (-0.38, -0.2, 0.3))
    # the engine throbs hot
    pk.glow(hot["engine"], (255, 246, 190), [(f(0.0) - 8, 3.0), (f(0.2), 5.5), (f(0.3), 3.5), (f(0.4), 5.5),
                                            (f(1.0) + 8, 4.0)])
    # heat rising from it in soft rings
    hm = clear("gelombang_panas", (255, 170, 70), 0.45, 0.4, emit=2.0)
    for k in range(5):
        w = d.torus(f"panas{k}", 0.1, 0.008, (eng.x, eng.y, eng.z + 0.05), (255, 170, 70))
        w.data.materials[0] = hm
        fr = f(0.0) - 8 + k * 10
        d.key(w, 1, scale=(0, 0, 0))
        while fr < f(1.0) + 8:
            d.key(w, fr, scale=(0.5, 0.5, 1), location=(eng.x, eng.y, eng.z + 0.05))
            d.key(w, fr + 40, scale=(1.8, 1.8, 1), location=(eng.x, eng.y, eng.z + 0.6))
            d.key(w, fr + 41, scale=(0, 0, 0))
            fr += 50
    # cold air: blue specks drifting low round the other scooter
    cm = d.mat("udara_dingin", (120, 170, 255), 0.4, emit=1.5)
    rr = random.Random(33)
    for k in range(26):
        home = (x0 + rr.uniform(0.0, 1.9), y0 + rr.uniform(-0.3, 0.8), zt + rr.uniform(0.05, 0.7))
        s = d.ball(f"dingin{k}", rr.uniform(0.01, 0.02), home, (120, 170, 255), line=0, seg=8)
        s.data.materials[0] = cm
        fr = f(0.0) - 8
        i = 0
        while fr < f(1.0) + 8:
            d.key(s, fr, location=(home[0] + (0.05 if i % 2 else -0.05), home[1], home[2] + (0.02 if i % 2 else 0)))
            fr += 30
            i += 1
    # a heat scale on the side
    bar = d.empty("skala", (x0 + 1.95, y0 - 0.3, 0.2))
    cols = [(40, 50, 190), (130, 40, 170), (230, 60, 60), (255, 150, 40), (255, 240, 170)]
    for i, cc in enumerate(cols):
        seg = d.box(f"skala{i}", (0.08, 0.04, 0.16), (x0 + 1.95, y0 - 0.3, -0.2 + i * 0.16), cc, bar, bevel=0.01,
                    line=0.003)
        seg.data.materials[0] = d.mat(f"skala{i}", cc, 0.5, emit=1.6)
    pk.text("tulisan_panas", "PANAS", (x0 + 1.95, y0 - 0.32, 0.67), 0.09, (255, 230, 170), emit=1.4)
    pk.text("tulisan_dingin", "DINGIN", (x0 + 1.95, y0 - 0.32, -0.36), 0.09, (150, 180, 255), emit=1.4)
    # a glowing cat walks past the cold scooter and curls up on the warm seat
    K = pk.kucing("kucing_termal", (x0 + 2.4, y0 - 0.1, zt), facing=R(180), s=0.72, pal=pk.KUCING_TERMAL)
    seat = pk.world_point(hot, (-0.34, 0, 0.78))
    pk.walk(K, f(0.42), f(0.66), (x0 + 2.4, y0 - 0.1), (seat.x, y0 - 0.1), z=zt)
    hd = K["head"]
    d.key(hd, f(0.5), rotation_euler=(0, 0, 0))
    d.key(hd, f(0.53), rotation_euler=(0, 0, R(-40)))        # a glance at the cold one, no thanks
    d.key(hd, f(0.58), rotation_euler=(0, 0, R(-40)))
    d.key(hd, f(0.61), rotation_euler=(0, 0, 0))
    pk.leap(K, f(0.67), f(0.72), (seat.x, y0 - 0.1, zt), (seat.x, seat.y, seat.z), h=0.22)
    fin = pk.settle(K, f(0.73), f(0.84), R(90), R(0))
    pk.breathe(K, f(0.84), f(1.0) + 8)
    pk.zzz("zzz_t", (seat.x + 0.12, seat.y - 0.08, seat.z + 0.24), f(0.86), f(1.0) + 8, s=0.8,
           col=(255, 240, 180))
    c.shot("termal", f(0.0) - 8, [(f(0.0) - 8, (x0 + 0.4, y0 - 2.9, 0.45), (x0 + 0.4, y0 + 0.35, -0.02)),
                                  (f(0.22), (x0 + 0.3, y0 - 2.6, 0.42), (x0 + 0.3, y0 + 0.35, -0.02))], 28, 4.0)
    c.shot("mesin", f(0.22), [(f(0.22), (eng.x + 0.45, eng.y - 1.9, eng.z + 0.4), (eng.x + 0.2, eng.y, eng.z + 0.22)),
                              (f(0.42), (eng.x + 0.4, eng.y - 1.75, eng.z + 0.38), (eng.x + 0.2, eng.y, eng.z + 0.24))],
           28, 3.6)
    c.shot("pilih", f(0.42), [(f(0.42), (x0 + 0.5, y0 - 2.7, 0.42), (x0 + 0.5, y0 + 0.2, -0.05)),
                              (f(1.0) + 8, (x0 - 0.6, y0 - 2.2, 0.42), (x0 - 0.8, y0 + 0.3, -0.02))], 28, 4.0)


# --- 4 jawab2: a cat runs warmer than us, so warm spots save it energy -----------------------------
def _thermometer(name, x, y, z, height, level_keys, col=(230, 50, 50)):
    """A big glass thermometer; level_keys [(frame, 0..1), ...] raise its red column."""
    glass = clear("kaca_termometer", (230, 240, 255), 0.25, 0.1)
    tube = d.cyl(name + ".tabung", 0.055, height, (x, y, z + 0.1 + height / 2), (230, 240, 255), verts=24,
                 line=0.004, bevel=0.01)
    tube.data.materials[0] = glass
    bulb = d.ball(name + ".bola", 0.1, (x, y, z + 0.06), col, line=0.005)
    bulb.data.materials[0] = d.mat("raksa", col, 0.3, emit=0.6)
    piv = d.empty(name + ".tinggi", (x, y, z + 0.1))
    col_ob = d.cyl(name + ".raksa", 0.03, height - 0.06, (x, y, z + 0.1 + (height - 0.06) / 2), col, piv, verts=16,
                   line=0)
    col_ob.data.materials[0] = d.mat("raksa", col, 0.3, emit=0.6)
    for i in range(9):
        d.box(f"{name}.garis{i}", (0.05, 0.01, 0.008), (x + 0.07, y - 0.02, z + 0.2 + i * (height - 0.2) / 8),
              (40, 40, 50), bevel=0, line=0)
    piv.scale = (1, 1, 0.05)
    for fr, v in level_keys:
        d.key(piv, fr, scale=(1, 1, max(0.05, v)))
    return piv


def _battery(name, loc, s=1.0):
    root = d.empty(name, loc)
    x, y, z = loc
    frame_m = d.mat("baterai_bingkai", (240, 240, 245), 0.5, emit=0.6)
    for nm, size, off in (("atas", (0.36, 0.03, 0.03), (0, 0.08)), ("bawah", (0.36, 0.03, 0.03), (0, -0.08)),
                          ("kiri", (0.03, 0.03, 0.19), (-0.165, 0)), ("kanan", (0.03, 0.03, 0.19), (0.165, 0)),
                          ("kutub", (0.03, 0.03, 0.08), (0.195, 0))):
        b = d.box(f"{name}.{nm}", tuple(v * s for v in size), (x + off[0] * s, y, z + off[1] * s), (240, 240, 245),
                  root, bevel=0.005, line=0.003)
        b.data.materials[0] = frame_m
    bars = []
    for i in range(4):
        b = d.box(f"{name}.isi{i}", (0.065 * s, 0.025 * s, 0.12 * s), (x + (-0.115 + i * 0.077) * s, y, z),
                  (80, 220, 110), root, bevel=0.004, line=0.002)
        b.data.materials[0] = d.mat("baterai_hijau", (80, 220, 110), 0.4, emit=1.6)
        bars.append(b)
    return root, bars


def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    x1 = x0 + 4.0
    zt = -0.37
    d.box("panggung2", (3.6, 2.4, 0.1), (x1, y0 + 0.5, zt - 0.05), (64, 46, 40), bevel=0.02, line=0)
    d.ball("latar2", 4.0, (x1, y0 + 2.8, 0.5), (70, 40, 36), (1, 0.3, 1), line=0, rough=1.0)
    d.area((x1 - 1.2, y0 - 2.0, 1.6), (x1, y0, 0.0), energy=260, size=2.0, col=(230, 235, 255))
    d.area((x1 + 1.5, y0 - 0.8, 0.8), (x1, y0, 0.0), energy=90, size=1.2, col=(255, 210, 170))
    # a little Bambang and a cat, each beside a thermometer
    mini = d.person("BambangKecil", dict(d.LOOK["warga_b"], shirt=(60, 124, 204), pants=(56, 56, 64)),
                    (x1 - 1.05, y0 + 0.2, zt), facing=R(10), size=0.42)
    K = pk.kucing("kucing_suhu", (x1 + 0.55, y0 + 0.15, zt), facing=R(-90), s=0.9)
    pk.pose(K, 1, "duduk")
    _thermometer("termo_orang", x1 - 0.55, y0 + 0.3, zt, 0.95, [(f(0.04), 0.05), (f(0.3), 0.72)])
    _thermometer("termo_kucing", x1 + 1.05, y0 + 0.3, zt, 0.95, [(f(0.08), 0.05), (f(0.36), 0.86)])
    t1 = pk.text("suhu_orang", "37°C", (x1 - 0.55, y0 + 0.25, zt + 1.22), 0.12, (255, 250, 235), emit=0.9)
    t2 = pk.text("suhu_kucing", "38,5°C", (x1 + 1.05, y0 + 0.25, zt + 1.22), 0.12, (255, 220, 120), emit=1.2)
    g.appear(t1, f(0.3))
    g.appear(t2, f(0.36))
    # a warm cushion: just right for the cat, too warm for the person
    cush = d.cyl("bantal_hangat", 0.26, 0.07, (x1 + 0.15, y0 - 0.05, zt + 0.035), (240, 130, 60), verts=32,
                 line=0.005, bevel=0.03)
    cush.data.materials[0] = d.mat("bantal_hangat", (240, 130, 60), 0.7, emit=0.5)
    g.appear(cush, f(0.42))
    hm = clear("gelombang_panas2", (255, 170, 80), 0.35, 0.4, emit=1.2)
    for k in range(3):
        w = d.torus(f"hangat{k}", 0.16, 0.006, (x1 + 0.15, y0 - 0.05, zt + 0.1), (255, 170, 80))
        w.data.materials[0] = hm
        d.key(w, 1, scale=(0, 0, 0))
        fr = f(0.44) + k * 14
        while fr < f(1.0) + 8:
            d.key(w, fr, scale=(0.6, 0.6, 1), location=(x1 + 0.15, y0 - 0.05, zt + 0.1))
            d.key(w, fr + 36, scale=(1.5, 1.5, 1), location=(x1 + 0.15, y0 - 0.05, zt + 0.55))
            d.key(w, fr + 37, scale=(0, 0, 0))
            fr += 42
    # the cat hops onto it and curls up, happy; little Bambang steps close, then fans himself
    root = K["root"]
    pk.pose(K, f(0.44), "berdiri")
    pk.leap(K, f(0.46), f(0.52), (x1 + 0.55, y0 + 0.15, zt), (x1 + 0.2, y0 - 0.05, zt + 0.07), h=0.12)
    fin = pk.settle(K, f(0.53), f(0.62), R(180), R(0))
    pk.breathe(K, f(0.62), f(1.0) + 8)
    g.walk(mini, f(0.48), f(0.58), (x1 - 1.05, y0 + 0.2), (x1 - 0.42, y0 + 0.05))
    g.turn(mini, f(0.58), f(0.6), R(10))
    g.sweat(mini, "BambangKecil", f(0.6), f(1.0), seed=4)
    al = mini["arm_r"]
    d.key(al, f(0.6), rotation_euler=(0, 0, 0))
    for i in range(12):
        d.key(al, f(0.62) + i * 4, rotation_euler=(R(-120), R(-30 if i % 2 else -5), 0))
    d.key(al, f(1.0), rotation_euler=(0, 0, 0))
    for sg, bw in zip((-1, 1), mini["brows"]):
        d.key(bw, f(0.6), rotation_euler=(0, 0, 0))
        d.key(bw, f(0.63), rotation_euler=(0, R(20 * sg), 0))
    # a battery over the sleeping cat fills up: it saves energy
    bat, bars = _battery("baterai", (x1 + 0.18, y0 - 0.1, zt + 0.55), 0.9)
    g.appear(bat, f(0.66))
    for i, b in enumerate(bars):
        g.appear(b, f(0.7) + i * 8)
    d.key(bat, f(0.95), scale=(1, 1, 1))
    d.key(bat, f(0.97), scale=(1.15, 1.15, 1.15))
    d.key(bat, f(0.99), scale=(1, 1, 1))
    c.shot("termometer", f(0.0) - 8, [(f(0.0) - 8, (x1 + 0.2, y0 - 2.6, 0.65), (x1 + 0.1, y0 + 0.3, 0.22)),
                                      (f(0.42), (x1 + 0.15, y0 - 2.4, 0.6), (x1 + 0.1, y0 + 0.3, 0.2))], 28, 4.0)
    c.shot("bantal", f(0.42), [(f(0.42), (x1 - 0.1, y0 - 1.8, 0.45), (x1 - 0.1, y0 + 0.1, 0.0)),
                               (f(0.66), (x1 - 0.05, y0 - 1.6, 0.42), (x1 - 0.05, y0 + 0.1, 0.0))], 30, 3.5)
    c.shot("hemat", f(0.66), [(f(0.66), (x1 + 0.35, y0 - 1.25, 0.4), (x1 + 0.18, y0, 0.15)),
                              (f(1.0) + 8, (x1 + 0.3, y0 - 1.05, 0.38), (x1 + 0.18, y0, 0.17))], 32, 3.0)


# --- 5 hasil: it creeps in by the engine; tap the seat, a soft horn, it strolls off ----------------
def _hasil(c, bambang, ratna):
    f = lambda u: c.at(5, u)
    X, K, M = c.X, c.K, c.M
    root = K["root"]
    sx, sy, sz = c.seat
    gap = (X - 0.32, 0.43, 0.0)
    d.key(root, f(0.0) - 1, location=c.seat, rotation_euler=(0, 0, c.cat_h))
    pk.pose(K, f(0.0) - 1, "tidur")
    d.key(root, f(0.0), location=gap, rotation_euler=(0, 0, R(160)))
    pk.pose(K, f(0.0), "rebah")
    for e in K["eyes"]:
        d.key(e, f(0.0), scale=(1, 1, 0.45))
        d.key(e, f(0.7), scale=(1, 1, 0.45))
    pk.glow(M["engine"], (255, 150, 70), [(f(0.0), 0.5), (f(0.3), 0.5), (f(0.31), 0.0)])
    # Bambang comes out, taps the seat, then a soft toot of the horn
    d.key(bambang["root"], f(0.0) - 1, location=tuple(bambang["root"].location))
    d.key(bambang["root"], f(0.0), location=(X + 0.9, 1.18, 0.0), rotation_euler=(0, 0, 0))
    for k in ("arm_l", "arm_r", "leg_l", "leg_r"):
        d.key(bambang[k], f(0.0), rotation_euler=(0, 0, 0))
    g.walk(bambang, f(0.3), f(0.42), (X + 0.9, 1.18), (X - 0.45, 1.22))
    g.turn(bambang, f(0.42), f(0.44), 0.0)                    # behind the seat, facing us
    ar = bambang["arm_r"]
    d.key(ar, f(0.44), rotation_euler=(0, 0, 0))
    for i, u in enumerate((0.47, 0.5, 0.53, 0.56, 0.59)):
        d.key(ar, f(u), rotation_euler=(R(-62 if i % 2 else -78), 0, R(-28)))
    d.key(ar, f(0.62), rotation_euler=(0, 0, 0))
    for k, u in enumerate((0.48, 0.54)):
        t = pk.text(f"tok{k}", "tok!", (sx - 0.05 + k * 0.18, sy - 0.25, SEAT + 0.3 + k * 0.06), 0.13,
                    (240, 110, 30), emit=0.4)
        g.appear(t, f(u), f(u) + 14)
    al = bambang["arm_l"]
    d.key(al, f(0.62), rotation_euler=(0, 0, 0))
    d.key(al, f(0.66), rotation_euler=(R(-80), 0, R(20)))
    d.key(al, f(0.74), rotation_euler=(R(-80), 0, R(20)))
    d.key(al, f(0.78), rotation_euler=(0, 0, 0))
    horn = pk.world_point(M, (0.5, -0.25, 1.25))
    tin = pk.text("tin", "tin!", (horn.x, horn.y - 0.05, horn.z + 0.1), 0.15, (240, 110, 30), emit=0.4)
    g.appear(tin, f(0.67), f(0.79))
    # the cat wakes, blinks and strolls off in no hurry
    for e in K["eyes"]:
        d.key(e, f(0.71), scale=(1.25, 1.25, 1.3))
        d.key(e, f(0.76), scale=(1, 1, 1))
    pk.pose(K, f(0.74), "rebah")
    pk.pose(K, f(0.78), "berdiri")
    pk.walk(K, f(0.79), f(0.97), (gap[0], gap[1]), (X + 2.6, 0.05))
    g.happy(bambang, f(0.86), f(1.0) + 6)
    c.hold["bambang"].append((f(0.86), f(1.0) + 6))
    g.turn(bambang, f(0.82), f(0.86), R(-20))
    g.nod(ratna, f(0.86), f(1.0))
    g.happy(ratna, f(0.86), f(1.0) + 4)
    c.hold["ratna"].append((f(0.86), f(1.0) + 4))
    # cameras
    c.shot("nyelip", f(0.0), [(f(0.0), (X - 0.0, -0.75, 0.32), (gap[0] - 0.05, gap[1] + 0.1, 0.18)),
                              (f(0.3), (X - 0.05, -0.6, 0.3), (gap[0] - 0.05, gap[1] + 0.1, 0.18))], 30, 2.4)
    c.shot("ketuk", f(0.3), [(f(0.3), (X - 0.75, -1.5, 0.95), (X - 0.3, 0.75, 0.62)),
                             (f(0.7), (X - 0.7, -1.35, 0.93), (X - 0.3, 0.75, 0.64))], 28, 4.0)
    c.shot("pergi", f(0.7), [(f(0.7), (X + 0.2, -2.7, 1.25), (X + 0.3, 0.7, 0.6)),
                             (f(1.0) + 8, (X + 0.3, -2.5, 1.25), (X + 0.4, 0.7, 0.62))], 26, 4.0)


# --- outro ---------------------------------------------------------------------------------------
def _outro(c, bambang, ratna, mbah):
    f = lambda u: c.at("outro", u)
    X, K = c.X, c.K
    g.mbah_outro(c, mbah)
    br, rr_ = bambang["root"], ratna["root"]
    d.key(br, f(0.51), location=tuple(br.location), rotation_euler=tuple(br.rotation_euler))
    d.key(br, f(0.52), location=(X + 0.35, 0.3, 0.0), rotation_euler=(0, 0, R(-8)))
    d.key(rr_, f(0.51), location=tuple(rr_.location), rotation_euler=tuple(rr_.rotation_euler))
    d.key(rr_, f(0.52), location=(X - 1.15, 0.45, 0.0), rotation_euler=(0, 0, R(10)))
    root = K["root"]
    d.key(root, f(0.51), location=tuple(root.location))
    d.key(root, f(0.52), location=c.seat, rotation_euler=(0, 0, R(-70)))
    pk.pose(K, f(0.51), "berdiri")
    pk.pose(K, f(0.52), "duduk")
    for k in range(3):
        for e in K["eyes"]:
            fr = f(0.62) + k * 30
            d.key(e, fr - 2, scale=(1, 1, 1))
            d.key(e, fr, scale=(1, 1, 0.1))
            d.key(e, fr + 3, scale=(1, 1, 1))
    g.wave(c, bambang, "bambang", f(0.54), c.last, arm="arm_r")
    g.wave(c, ratna, "ratna", f(0.54), c.last, arm="arm_l")
    c.shot("akhir", f(0.52), [(f(0.52), (X - 0.4, -2.6, 1.5), (X - 0.4, 0.6, 1.0)),
                              (f(1.0) + 12, (X - 0.4, -2.3, 1.48), (X - 0.4, 0.6, 1.0))], 26, 4.0)


def after_smooth(c):
    g.after_smooth(c)
