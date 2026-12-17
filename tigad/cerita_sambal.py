"""Choreography for "Kenapa air putih nggak ngilangin pedas?" (story id sambal-air).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  the kitchen: Joko shows off with a plate of rice and sambal, two big spoonfuls; his mouth breathes
       fire, steam out of his ears; he downs three glasses of water, the fire comes back after each one
    1  Wati: "not enough water?"; a big bucket with a long straw; Joko drinks it dry, his belly swells,
       and the fire is still there: MASIH PEDAS
    2  Wati: "not cold enough?"; an iced glass: frost, Joko grins for a moment; then the fire comes back
       even bigger
    3  cut-away: a giant tongue with little chilli drops on it (oily, with angry faces); water drops land,
       the oil will not mix, and the water only carries the hot drops all over the tongue
    4  milk pours in: little white protein balls grab each hot drop and carry it off the tongue, which
       cools from red back to pink
    5  back in the kitchen: a glass of milk puts the fire out (a puff of smoke), a spoon of rice; SUSU and
       NASI yes, a cross over the three glasses of water
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Joko and Wati wave from the kitchen
"""
import math
import random

import bpy
from mathutils import Vector

import dunia as d
import gerak as g
import pustaka as pk

R = math.radians
JX, JY, JF = -0.45, 0.25, R(28)       # Joko's spot and facing (front toward Wati and the camera)
WX, WY, WF = 0.8, 0.35, R(-55)        # Wati's spot and facing
PLATE = (R(-62), 0, R(18))            # Joko's left arm holding the plate in front of him
SPOON_DOWN = (R(-58), 0, R(-26))      # right hand at the plate
SPOON_UP = (R(-122), 0, R(-34))       # right hand at the mouth
DRINK = (R(-128), 0, R(-30))          # right hand tipping a glass at the mouth
OFFER = (R(-74), 0, R(-6))            # Wati's right arm holding something out
AIR = (150, 200, 250)
SUSU = (250, 250, 244)
PEDAS = (236, 60, 30)
GLASS_Z = 0.55                        # bench top


def front(a):
    return Vector((math.sin(a), -math.cos(a), 0))


def hand_point(P, name, arm, rot):
    """World position of a hand with the arm held at rot (the arm is put back to rest afterwards)."""
    side = "-1" if arm == "arm_l" else "1"
    P[arm].rotation_euler = rot
    bpy.context.view_layer.update()
    p = g.wpos(bpy.data.objects[f"{name}.tangan{side}"])
    return p


def rest(P, arm):
    P[arm].rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()


def glass(name, loc, water=AIR, level=1.0, parent=None, ice=False):
    """A plain drinking glass with liquid in it. Returns (root, liquid); liquid z-scale is its level."""
    root = d.empty(name, loc)
    x, y, z = loc
    gl = d.cyl(name + ".kaca", 0.042, 0.13, (x, y, z + 0.065), (230, 240, 248), root, r2=0.048, verts=24,
               line=0.003)
    gl.data.materials[0] = pk.clear("kaca_gelas", (232, 242, 250), 0.25, 0.04)
    liq = d.empty(name + ".isi", (x, y, z + 0.006), root)
    w = d.cyl(name + ".air", 0.038, 0.11, (x, y, z + 0.061), water, liq, r2=0.043, verts=24, line=0)
    w.data.materials[0] = (pk.clear("air_gelas", water, 0.55, 0.05, emit=0.25) if water == AIR else
                           d.mat("susu_gelas", water, 0.4, emit=0.15))
    liq.scale = (1, 1, level)
    if ice:
        rr = random.Random(len(name))
        for k in range(3):
            cube = d.box(f"{name}.es{k}", (0.028,) * 3, (x + rr.uniform(-0.015, 0.015), y + rr.uniform(-0.015, 0.015),
                                                         z + 0.08 + k * 0.018), (230, 244, 255), liq, bevel=0.004,
                         line=0.002, rot=(rr.uniform(0, 1), rr.uniform(0, 1), rr.uniform(0, 1)))
            cube.data.materials[0] = pk.clear("es_batu", (230, 244, 255), 0.7, 0.05, emit=0.3)
    if parent:
        d.keep(root, parent)
    return root, liq


def drain(liq, f0, f1, full=1.0):
    d.key(liq, f0, scale=(1, 1, full))
    d.key(liq, f1, scale=(1, 1, 0.02))


def fire(name, mouth, a, head):
    """Cartoon flames out of the mouth: a fan of flame tongues shooting out to his left (screen left from
    the front, away from Wati) and a little up, so the face stays in view; parented to the head."""
    fv = front(a)
    rv = Vector((math.cos(a), math.sin(a), 0))
    v = (fv * 0.4 - rv * 0.9 + Vector((0, 0, 0.35))).normalized()
    up = v.cross(fv).normalized()
    side = v.cross(up).normalized()
    root = d.empty(name, tuple(mouth))
    m1 = d.mat(name + ".luar", (240, 64, 12), 0.5, emit=1.5)
    m2 = d.mat(name + ".tengah", (255, 150, 24), 0.5, emit=1.8)
    m3 = d.mat(name + ".dalam", (255, 226, 80), 0.5, emit=2.2)
    rr = random.Random(7)
    tongues = [(0.0, 0.0, 0.34, 0.07, m1), (0.35, 0.1, 0.27, 0.05, m1), (-0.35, -0.05, 0.26, 0.05, m1),
               (0.15, -0.25, 0.22, 0.045, m2), (-0.1, 0.3, 0.24, 0.045, m2), (0.0, 0.0, 0.2, 0.035, m3),
               (0.3, -0.1, 0.16, 0.03, m3)]
    for k, (du, ds, ln, rad, m) in enumerate(tongues):
        dv = (v + up * du + side * ds).normalized()
        cen = mouth + dv * (0.03 + ln / 2)
        cone = d.cyl(f"{name}.api{k}", rad, ln, tuple(cen), (255, 120, 30), root, verts=16, line=0, r2=0.004)
        cone.rotation_euler = (-dv).to_track_quat("Z", "Y").to_euler()
        cone.data.materials[0] = m
    for k in range(7):
        t = rr.uniform(0.2, 0.42)
        p = mouth + v * t + up * rr.uniform(-0.1, 0.1) + side * rr.uniform(-0.08, 0.08)
        b = d.ball(f"{name}.lidah{k}", rr.uniform(0.025, 0.045), tuple(p), (255, 120, 30), (1, 1, 1), root,
                   line=0, seg=12)
        b.data.materials[0] = (m1, m2, m3)[k % 3]
    d.keep(root, head)
    root.scale = (0, 0, 0)
    d.key(root, 1, scale=(0, 0, 0))
    return root


def flame(ob, f0, f1, big=1.0):
    """The fire on from f0 to f1, flickering."""
    d.key(ob, f0 - 1, scale=(0, 0, 0))
    d.key(ob, f0 + 2, scale=(big * 1.25,) * 3)
    fr, i = f0 + 5, 0
    while fr < f1 - 2:
        k = big * (1.08 if i % 2 else 0.9)
        d.key(ob, fr, scale=(k, k * 0.95, k))
        fr += 3
        i += 1
    d.key(ob, f1 - 1, scale=(big,) * 3)
    d.key(ob, f1 + 1, scale=(0, 0, 0))


_CHEEK = {}


def cheeks(name, keys):
    """Red hot cheeks: keys [(frame, 0..1)]."""
    for s in ("-1", "1"):
        ob = bpy.data.objects[f"{name}.pipi{s}"]
        base = _CHEEK.setdefault(ob.name, tuple(ob.scale))
        for fr, t in keys:
            d.key(ob, fr, scale=(base[0] * (1 + 0.8 * t), base[1] * (1 + 0.3 * t), base[2] * (1 + 0.7 * t)))


def ear_steam(name, f0, f1, tag, every=14):
    """Little puffs of steam out of both ears."""
    for s in ("-1", "1"):
        ear = g.wpos(bpy.data.objects[f"{name}.telinga{s}"])
        fr, i = f0, 0
        while fr < f1 - 10:
            pk.puff(f"{tag}{s}_{i}", (ear.x + (0.06 if s == "1" else -0.06), ear.y, ear.z + 0.02), fr, n=2, s=0.45,
                    seed=i + (3 if s == "1" else 0), rise=0.5)
            fr += every
            i += 1


def build(c):
    END = c.last
    for ob in bpy.data.objects:            # the kerupuk props of the shared kitchen are not in this story
        if ob.name.startswith(("toples_kerupuk", "mentah", "bakul", "matang")):
            ob.hide_render = True
            ob.hide_viewport = True
    joko = d.person("Joko", dict(d.LOOK["warga_a"], shirt=(240, 128, 40), pants=(70, 80, 110)), (JX, JY, 0),
                    facing=JF)
    wati = d.person("Wati", dict(d.LOOK["warga_d"], shirt=(226, 110, 156), pants=(110, 70, 140)), (WX, WY, 0),
                    facing=WF)
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"joko": joko, "wati": wati, "mbah": mbah}
    for P, ph in ((joko, 0.0), (wati, 1.7), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"joko": [], "wati": []}

    # Joko's plate in his left hand, a spoon in his right
    hp = hand_point(joko, "Joko", "arm_l", PLATE)
    fv = front(JF)
    pc = hp + fv * 0.06 + Vector((0, 0, 0.05))
    c.plate = d.empty("piring", tuple(pc))
    d.cyl("piring.alas", 0.13, 0.014, tuple(pc), (246, 246, 240), c.plate, r2=0.15, verts=36, line=0.004)
    d.ball("piring.nasi", 0.07, (pc.x - 0.03, pc.y, pc.z + 0.02), (250, 250, 246), (1.2, 1.0, 0.55), c.plate,
           line=0.003, rough=0.9)
    d.ball("piring.sambal", 0.055, (pc.x + 0.05, pc.y - 0.02, pc.z + 0.015), PEDAS, (1.2, 1.0, 0.45), c.plate,
           line=0.003, rough=0.4)
    for k in range(3):
        d.cyl(f"piring.cabai{k}", 0.009, 0.08, (pc.x + 0.02 + k * 0.03, pc.y + 0.06, pc.z + 0.02), (220, 40, 30),
              c.plate, rot=(R(90), 0, R(20 * k)), verts=10, line=0.002, r2=0.003)
    d.keep(c.plate, joko["arm_l"])
    rest(joko, "arm_l")
    hs = hand_point(joko, "Joko", "arm_r", SPOON_DOWN)
    c.spoon = d.empty("sendok", tuple(hs))
    d.cyl("sendok.gagang", 0.008, 0.16, (hs.x, hs.y, hs.z + 0.06), (200, 204, 210), c.spoon, verts=10, line=0.002,
          rot=(R(-30), 0, 0))
    sp = d.ball("sendok.kepala", 0.03, (hs.x, hs.y - 0.07, hs.z + 0.13), (200, 204, 210), (1, 1.3, 0.35), c.spoon,
                line=0.002)
    sp.data.materials[0] = d.mat("sendok", (205, 208, 214), 0.15, metal=0.8)
    d.ball("sendok.isi", 0.022, (hs.x, hs.y - 0.07, hs.z + 0.14), PEDAS, (1, 1.2, 0.5), c.spoon, line=0)
    d.keep(c.spoon, joko["arm_r"])
    rest(joko, "arm_r")
    # a glass for his right hand (water now, milk later) and one for Wati's
    hg = hand_point(joko, "Joko", "arm_r", DRINK)
    c.jglass, c.jliq = glass("gelas_tangan", (hg.x, hg.y - 0.02, hg.z - 0.06), parent=joko["arm_r"])
    c.iceglass, c.iceliq = glass("gelas_es_joko", (hg.x, hg.y - 0.02, hg.z - 0.06), parent=joko["arm_r"],
                                 ice=True)
    c.milkglass, c.milkliq = glass("gelas_susu_joko", (hg.x, hg.y - 0.02, hg.z - 0.06), water=SUSU,
                                   parent=joko["arm_r"])
    rest(joko, "arm_r")
    hw = hand_point(wati, "Wati", "arm_r", OFFER)
    c.wice, _ = glass("gelas_es_wati", (hw.x, hw.y, hw.z - 0.02), parent=wati["arm_r"], ice=True)
    c.wmilk, _ = glass("gelas_susu_wati", (hw.x, hw.y, hw.z - 0.02), water=SUSU, parent=wati["arm_r"])
    c.wbowl = d.empty("mangkuk_nasi", (hw.x, hw.y, hw.z + 0.01))
    d.cyl("mangkuk_nasi.mangkuk", 0.06, 0.05, (hw.x, hw.y, hw.z + 0.02), (240, 240, 236), c.wbowl, r2=0.08,
          verts=28, line=0.003)
    d.ball("mangkuk_nasi.nasi", 0.075, (hw.x, hw.y, hw.z + 0.05), (252, 252, 248), (1, 1, 0.55), c.wbowl, line=0.003,
           rough=0.9)
    d.keep(c.wbowl, wati["arm_r"])
    rest(wati, "arm_r")
    # the empty glasses that pile up on the bench
    c.empties = [glass(f"gelas_kosong{k}", (-1.15 + k * 0.13, 0.72, GLASS_Z), level=0.0)[0] for k in range(3)]
    # the fire
    bpy.context.view_layer.update()
    mouth = g.wpos(joko["mouth"])
    c.fire = fire("api_mulut", mouth, JF, joko["head"])
    c.mouth = mouth

    _buka(c, joko)
    _tebak(c, joko, wati)
    _tebak2(c, joko, wati)
    _jawab(c)
    _jawab2(c)
    _hasil(c, joko, wati)
    g.mbah_part(c, mbah)
    _outro(c, joko, wati, mbah)
    g.blinks(c, {"joko": (joko, 30, 97), "wati": (wati, 20, 83)})


def _head(dist, up=0.0, side=0.0, a=JF, base=(JX, JY)):
    """A camera spot in front of a face: dist along the facing, up, side to its right."""
    fv = front(a)
    rv = Vector((math.cos(a), math.sin(a), 0))
    p = Vector((base[0], base[1], 1.4)) + fv * dist + rv * side
    return (p.x, p.y, p.z + up)


# --- 0 buka: sambal, fire, three glasses ----------------------------------------------------------
def _buka(c, joko):
    f = lambda u: c.at(0, u)
    arm_l, arm_r, hd = joko["arm_l"], joko["arm_r"], joko["head"]
    d.key(arm_l, 1, rotation_euler=PLATE)
    d.key(arm_l, f(0.29), rotation_euler=PLATE)
    d.key(arm_l, f(0.33), rotation_euler=(0, 0, 0))
    g.appear(c.plate, 1, f(0.31))
    # the plate goes down on the bench behind him
    pb = d.empty("piring_meja", (-0.55, 0.86, GLASS_Z + 0.01))
    d.cyl("piring_meja.alas", 0.13, 0.014, (-0.55, 0.86, GLASS_Z + 0.01), (246, 246, 240), pb, r2=0.15, verts=36,
          line=0.004)
    d.ball("piring_meja.sambal", 0.06, (-0.53, 0.85, GLASS_Z + 0.03), PEDAS, (1.3, 1.0, 0.45), pb, line=0.003)
    g.appear(pb, f(0.31))
    # chin up, proud, then two big spoonfuls
    g.happy(joko, f(0.02), f(0.1))
    c.hold["joko"].append((f(0.0), f(0.12)))
    d.key(arm_r, 1, rotation_euler=SPOON_DOWN)
    for u0 in (0.08, 0.16):
        d.key(arm_r, f(u0), rotation_euler=SPOON_DOWN)
        d.key(arm_r, f(u0) + 6, rotation_euler=SPOON_UP)
        d.key(arm_r, f(u0) + 10, rotation_euler=SPOON_UP)
        d.key(arm_r, f(u0) + 16, rotation_euler=SPOON_DOWN)
        d.key(joko["mouth"], f(u0) + 3, scale=(1.2, 1, 2.2))
        d.key(joko["mouth"], f(u0) + 9, scale=(1, 1, 0.6))
        d.key(joko["mouth"], f(u0) + 16, scale=(1, 1, 1))
    # it hits him: eyes pop, fire, red cheeks, steam
    hot = f(0.27)
    g.surprise(joko, hot - 2, hot + 3, f(0.32), f(0.34), arms=False)
    c.hold["joko"].append((hot - 2, f(0.34)))
    cheeks("Joko", [(hot - 2, 0.0), (hot + 4, 1.0)])
    ear_steam("Joko", hot + 2, c.at(2, 0.3), "uap_telinga")
    pk.pop_text("hah", "HAAH!", (JX + 0.34, JY - 0.35, 1.64), 0.1, (255, 120, 40), hot, f(0.33),
                cam=_head(1.7, 0.05, 0.2), emit=0.8)
    # three glasses: each one puts it out for a second, then it comes back
    on = [hot]
    for k in range(3):
        t = f(0.34 + k * 0.13)
        d.key(arm_r, t - 4, rotation_euler=(0, 0, 0) if k == 0 else SPOON_DOWN)
        d.key(arm_r, t + 4, rotation_euler=DRINK)
        d.key(arm_r, t + 16, rotation_euler=DRINK)
        d.key(arm_r, t + 22, rotation_euler=SPOON_DOWN)
        g.calm(hd, t, t + 20)
        d.key(hd, t + 1, rotation_euler=(0, 0, 0))
        d.key(hd, t + 6, rotation_euler=(R(-22), 0, 0))
        d.key(hd, t + 16, rotation_euler=(R(-22), 0, 0))
        d.key(hd, t + 20, rotation_euler=(0, 0, 0))
        d.key(c.jliq, t + 4, scale=(1, 1, 1))
        drain(c.jliq, t + 6, t + 16)
        d.key(c.jliq, t + 21, scale=(1, 1, 0.02))
        d.key(c.jliq, t + 22, scale=(1, 1, 1))
        flame(c.fire, on[-1], t + 6, 0.8 + 0.1 * k)
        on.append(t + 24)
        g.appear(c.empties[k], t + 22)
        pk.pop_text(f"hitung{k}", str(k + 1), (-1.15 + k * 0.13, 0.66, GLASS_Z + 0.26), 0.1, (60, 120, 220),
                    t + 22, f(0.98), cam=(JX - 0.1, -1.9, 1.3), emit=0.6)
    d.key(arm_r, f(0.74), rotation_euler=SPOON_DOWN)
    d.key(arm_r, f(0.78), rotation_euler=(0, 0, 0))
    g.appear(c.jglass, f(0.33), f(0.76))
    flame(c.fire, on[-1], c.at(2, 0.3), 1.05)
    g.sweat(joko, "Joko", f(0.78), c.at(1, 0.4), seed=4)
    g.shrug(joko, f(0.8), f(1.0) + 6)
    for e in joko["eyes"]:
        d.key(e, f(0.8), scale=(1.3, 1.3, 1.4))
        d.key(e, f(1.0) + 6, scale=(1, 1, 1))
    c.hold["joko"].append((f(0.78), f(1.0) + 8))
    # cameras
    c.shot("makan", 1, [(1, (JX + 0.35, JY - 2.5, 1.45), (JX + 0.05, JY, 1.05)),
                        (f(0.27), (JX + 0.3, JY - 2.25, 1.45), (JX + 0.05, JY, 1.1))], 32, 3.0)
    c.shot("terbakar", f(0.27), [(f(0.27), _head(1.6, 0.05, 0.15), _head(0.25, -0.08, 0.0)),
                                 (f(0.34), _head(1.5, 0.05, 0.12), _head(0.25, -0.08, 0.0))], 32, 3.0)
    c.shot("minum", f(0.34), [(f(0.34), (JX - 0.2, -2.6, 1.45), (JX - 0.3, 0.5, 1.0)),
                              (f(0.78), (JX - 0.25, -2.4, 1.45), (JX - 0.3, 0.5, 1.0))], 28, 4.0)
    c.shot("tetap", f(0.78), [(f(0.78), (JX + 0.35, JY - 2.4, 1.5), (JX + 0.15, JY, 1.15)),
                              (f(1.0) + 8, (JX + 0.3, JY - 2.2, 1.5), (JX + 0.15, JY, 1.18))], 32, 3.0)


# --- 1 tebak: not enough water? A bucket with a straw ---------------------------------------------
def _tebak(c, joko, wati):
    f = lambda u: c.at(1, u)
    d.talk(wati, f(0.02), f(0.3), c.fps, 1.0)
    g.point_at(wati, f(0.04), f(0.3), arm="arm_l")
    # a big bucket of water at Joko's left, and a long straw up to his mouth
    bx, by = JX - 0.5, JY - 0.1
    bucket = d.empty("ember", (bx, by, 0))
    d.cyl("ember.badan", 0.2, 0.42, (bx, by, 0.21), (60, 130, 210), bucket, r2=0.24, verts=36, line=0.006)
    d.torus("ember.bibir", 0.24, 0.012, (bx, by, 0.42), (40, 100, 180), bucket)
    lv = d.empty("ember.isi", (bx, by, 0.02), bucket)
    w = d.cyl("ember.air", 0.215, 0.38, (bx, by, 0.21), AIR, lv, r2=0.232, verts=36, line=0)
    w.data.materials[0] = pk.clear("air_ember", AIR, 0.7, 0.05, emit=0.3)
    mth = c.mouth
    p0, p1, p2 = Vector((bx + 0.03, by, 0.1)), Vector((bx + 0.05, by - 0.05, 0.9)), mth + front(JF) * 0.04
    cu = bpy.data.curves.new("sedotan_panjang", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.011
    cu.bevel_resolution = 3
    spl = cu.splines.new("POLY")
    pts = [pk.bez(tuple(p0), tuple(p1), tuple(p2), i / 15) for i in range(16)]
    spl.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        spl.points[i].co = (p[0] - bx, p[1] - by, p[2], 1)
    straw = bpy.data.objects.new("sedotan_panjang", cu)
    bpy.context.collection.objects.link(straw)
    straw.location = (bx, by, 0)
    straw.data.materials.append(d.stripe_mat("sedotan_p", (245, 245, 245), (230, 60, 60), 40.0, along="Z"))
    d.keep(straw, bucket)
    t0 = f(0.3)
    d.key(bucket, 1, scale=(0, 0, 0))
    d.key(bucket, t0 - 1, scale=(0, 0, 0))
    d.key(bucket, t0 + 4, scale=(1.15, 1.15, 1.15))
    d.key(bucket, t0 + 7, scale=(1, 1, 1))
    d.key(bucket, c.at(2, 0.0) - 2, scale=(1, 1, 1))
    d.key(bucket, c.at(2, 0.0), scale=(0, 0, 0))
    # he sucks it dry; his belly swells
    drain(lv, f(0.38), f(0.72))
    belly = bpy.data.objects["Joko.badan"]
    b0 = tuple(belly.scale)
    d.key(belly, f(0.38), scale=b0)
    d.key(belly, f(0.72), scale=(b0[0] * 1.22, b0[1] * 1.45, b0[2] * 1.08))
    d.key(belly, c.at(2, 0.0) - 2, scale=(b0[0] * 1.22, b0[1] * 1.45, b0[2] * 1.08))
    d.key(belly, c.at(2, 0.0) + 6, scale=b0)
    for e in joko["eyes"]:
        d.key(e, f(0.38), scale=(1, 1, 1))
        d.key(e, f(0.42), scale=(1, 1, 0.35))
        d.key(e, f(0.72), scale=(1, 1, 0.35))
        d.key(e, f(0.76), scale=(1.3, 1.3, 1.4))
        d.key(e, f(1.0) + 6, scale=(1, 1, 1))
    c.hold["joko"].append((f(0.36), f(1.0) + 8))
    g.shake_head(joko, f(0.78), f(0.98))
    g.frown(wati, f(0.8), f(1.0) + 4)
    pk.pop_text("masih", "MASIH PEDAS!", (0.15, JY - 0.3, 2.05), 0.13, (230, 40, 30), f(0.76), f(1.0) + 6,
                cam=(0.15, -2.9, 1.5), emit=0.8)
    # cameras
    c.shot("wati", f(0.0) - 6, [(f(0.0) - 6, (-0.3, -0.9, 1.55), (WX, WY, 1.32)),
                                (f(0.3), (-0.25, -0.78, 1.55), (WX, WY, 1.33))], 32, 2.8)
    c.shot("ember", f(0.3), [(f(0.3), (JX + 0.1, -2.3, 1.25), (JX - 0.2, JY, 0.85)),
                             (f(0.76), (JX + 0.15, -2.1, 1.22), (JX - 0.2, JY, 0.88))], 30, 4.0)
    c.shot("masih", f(0.76), [(f(0.76), (0.15, -2.9, 1.5), (0.15, 0.3, 1.15)),
                              (f(1.0) + 8, (0.15, -2.65, 1.5), (0.15, 0.3, 1.15))], 28, 4.0)


# --- 2 tebak2: not cold enough? Ice, a moment of relief, then worse --------------------------------
def _tebak2(c, joko, wati):
    f = lambda u: c.at(2, u)
    ar = wati["arm_r"]
    d.talk(wati, f(0.02), f(0.25), c.fps, 1.0)
    d.key(ar, f(0.02), rotation_euler=(0, 0, 0))
    d.key(ar, f(0.08), rotation_euler=OFFER)
    d.key(ar, f(0.28), rotation_euler=OFFER)
    d.key(ar, f(0.34), rotation_euler=(0, 0, 0))
    g.appear(c.wice, f(0.06), f(0.3))
    # the glass is in Joko's hand now; he gulps it
    jr, hd = joko["arm_r"], joko["head"]
    t = f(0.32)
    d.key(jr, t - 2, rotation_euler=(0, 0, 0))
    d.key(jr, t + 4, rotation_euler=DRINK)
    d.key(jr, t + 16, rotation_euler=DRINK)
    d.key(jr, t + 22, rotation_euler=(0, 0, 0))
    g.appear(c.iceglass, t, t + 22)
    drain(c.iceliq, t + 6, t + 16)
    g.calm(hd, t, t + 20)
    d.key(hd, t + 1, rotation_euler=(0, 0, 0))
    d.key(hd, t + 6, rotation_euler=(R(-22), 0, 0))
    d.key(hd, t + 16, rotation_euler=(R(-22), 0, 0))
    d.key(hd, t + 20, rotation_euler=(0, 0, 0))
    # brrr: frost, red cheeks fade, a grin
    pk.puff("embun_es", (c.mouth.x + 0.1, c.mouth.y - 0.1, c.mouth.z), t + 14, n=8, s=0.7, seed=8,
            col=(200, 230, 255), rise=0.3)
    cheeks("Joko", [(t + 14, 1.0), (t + 22, 0.1), (f(0.62), 0.1), (f(0.7), 1.2)])
    pk.pop_text("brrr", "segeer...", (JX + 0.35, JY - 0.35, 1.95), 0.12, (90, 170, 240), t + 18, f(0.6),
                cam=_head(1.7, 0.05, 0.2), emit=0.8)
    g.happy(joko, t + 22, f(0.6))
    g.happy(wati, t + 24, f(0.58))
    c.hold["joko"].append((t, f(0.62)))
    c.hold["wati"].append((t + 20, f(0.6)))
    # then it warms up and the fire is back, bigger
    back = f(0.7)
    flame(c.fire, back, c.at(5, 0.18), 1.3)
    g.surprise(joko, back - 2, back + 3, f(0.95), f(1.0) + 6)
    c.hold["joko"].append((back - 2, f(1.0) + 8))
    g.sweat(joko, "Joko", back, c.at(3, 0.0), seed=6)
    ear_steam("Joko", back, c.at(3, 0.0), "uap_telinga2", every=10)
    pk.pop_text("wuss", "WUSSS!", (JX + 0.45, JY - 0.5, 1.75), 0.16, (255, 110, 30), back + 2, f(1.0) + 6,
                cam=(JX + 0.7, -1.7, 1.4), emit=0.9)
    g.frown(wati, f(0.74), f(1.0) + 4)
    # cameras
    c.shot("es", f(0.0) - 6, [(f(0.0) - 6, (0.15, -2.9, 1.5), (0.15, 0.3, 1.15)),
                              (f(0.3), (0.15, -2.65, 1.5), (0.15, 0.3, 1.15))], 28, 3.5)
    c.shot("segar", f(0.3), [(f(0.3), _head(1.7, 0.15, 0.2), (JX, JY, 1.32)),
                             (f(0.66), _head(1.6, 0.15, 0.18), (JX, JY, 1.33))], 32, 2.8)
    c.shot("balik", f(0.66), [(f(0.66), (0.15, -2.9, 1.5), (0.15, 0.3, 1.15)),
                              (f(1.0) + 8, (0.15, -2.65, 1.5), (0.15, 0.3, 1.15))], 28, 3.5)


# --- 3 jawab: the oily hot drops will not mix with water ------------------------------------------
def _face_drop(name, loc, r, col, m, cross=True):
    """A round drop with two eyes and angry brows, looking toward -y."""
    root = d.empty(name, loc)
    b = d.ball(name + ".badan", r, loc, col, (1, 1, 0.72), root, line=0.004, seg=24)
    b.data.materials[0] = m
    for s in (-1, 1):
        d.ball(f"{name}.mata{s}", r * 0.18, (loc[0] + s * r * 0.35, loc[1] - r * 0.85, loc[2] + r * 0.18),
               (30, 20, 20), parent=root, line=0, seg=10)
        if cross:
            d.box(f"{name}.alis{s}", (r * 0.42, r * 0.08, r * 0.09),
                  (loc[0] + s * r * 0.33, loc[1] - r * 0.84, loc[2] + r * 0.42), (30, 20, 20), root, bevel=0,
                  line=0, rot=(0, R(25 * s), 0))
    return root


def _tongue(c):
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    yy = y0 + 0.3
    if getattr(c, "tongue", None):
        return c.tongue
    m = d.mat("lidah", (236, 120, 130), 0.5, emit=0.0)
    tg = d.ball("lidah", 0.5, (x0, yy, zt + 0.06), (236, 120, 130), (1.0, 1.45, 0.2), rough=0.5, line=0.006, seg=48)
    tg.data.materials[0] = m
    d.box("lidah.alur", (0.02, 0.9, 0.01), (x0, yy - 0.05, zt + 0.16), (200, 90, 104), bevel=0, line=0)
    rr = random.Random(5)
    pm = d.mat("papila", (246, 150, 158), 0.6)
    for k in range(60):
        a = rr.uniform(0, 2 * math.pi)
        rad = math.sqrt(rr.uniform(0, 1))
        px, py = x0 + math.cos(a) * rad * 0.42, yy + math.sin(a) * rad * 0.62
        b = d.ball(f"papila{k}", 0.012, (px, py, zt + 0.155 - 0.05 * rad * rad), (246, 150, 158), line=0, seg=8)
        b.data.materials[0] = pm
    c.tongue = (x0, yy, zt, tg, m)
    return c.tongue


def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, yy, zt, tg, tm = _tongue(c)
    top = zt + 0.165
    hm = d.mat("pedas_minyak", (250, 120, 30), 0.12, emit=0.6)
    rr = random.Random(9)
    home = [(x0 - 0.08, yy - 0.18), (x0 + 0.1, yy - 0.12), (x0 - 0.02, yy + 0.02), (x0 + 0.14, yy + 0.1),
            (x0 - 0.15, yy + 0.08), (x0 + 0.03, yy - 0.3), (x0 - 0.12, yy - 0.05)]
    spread = [(x0 - 0.33, yy - 0.42), (x0 + 0.34, yy - 0.3), (x0 - 0.1, yy + 0.5), (x0 + 0.3, yy + 0.35),
              (x0 - 0.36, yy + 0.2), (x0 + 0.12, yy - 0.55), (x0 - 0.28, yy - 0.15)]
    drops = []
    for k, (hx, hy) in enumerate(home):
        dr = _face_drop(f"pedas{k}", (hx, hy, top + 0.035), 0.055, (250, 120, 30), hm)
        a = f(0.02) + k * 4
        d.key(dr, 1, scale=(0, 0, 0))
        d.key(dr, a - 1, scale=(0, 0, 0))
        d.key(dr, a + 4, scale=(1.3, 1.3, 1.3))
        d.key(dr, a + 7, scale=(1, 1, 1))
        drops.append(dr)
    c.hot_drops, c.hot_spread = drops, spread
    pk.pop_text("minyak", "zat pedas = mirip MINYAK", (x0, yy + 0.2, top + 0.42), 0.07, (255, 140, 40), f(0.16),
                f(0.38), cam=(x0, yy - 2.0, zt + 1.4), emit=0.9)
    # water drops fall in
    wm = pk.clear("tetes_air", AIR, 0.75, 0.04, emit=0.4)
    wl = [(x0 - 0.02, yy - 0.08), (x0 + 0.06, yy + 0.06), (x0 - 0.1, yy - 0.2), (x0 + 0.1, yy - 0.22)]
    wspread = [(x0 - 0.3, yy - 0.5), (x0 + 0.32, yy + 0.45), (x0 - 0.35, yy + 0.4), (x0 + 0.36, yy - 0.42)]
    for k, (wx, wy) in enumerate(wl):
        wd = d.ball(f"tetes{k}", 0.08, (wx, wy, top + 0.9), AIR, (1, 1, 0.8), line=0.004, seg=24)
        wd.data.materials[0] = wm
        t = f(0.4) + k * 6
        d.key(wd, 1, scale=(0, 0, 0))
        d.key(wd, t - 1, scale=(0, 0, 0), location=(wx, wy, top + 0.9))
        d.key(wd, t, scale=(1, 1, 1.2), location=(wx, wy, top + 0.9))
        d.key(wd, t + 9, scale=(1, 1, 1.2), location=(wx, wy, top + 0.05))
        d.key(wd, t + 12, scale=(1.4, 1.4, 0.55), location=(wx, wy, top + 0.03))
        d.key(wd, f(0.7), scale=(1.4, 1.4, 0.55), location=(wx, wy, top + 0.03))
        d.key(wd, f(0.92), scale=(1.6, 1.6, 0.4), location=(wspread[k][0], wspread[k][1], top + 0.02))
        d.key(wd, f(1.0) + 6, scale=(0, 0, 0), location=(wspread[k][0], wspread[k][1], top + 0.02))
    # the oily drops shy away from the water, then ride it all over the tongue
    for k, dr in enumerate(drops):
        hx, hy = home[k]
        dx, dy = hx - x0, hy - yy
        n = max(0.05, math.hypot(dx, dy))
        nud = (hx + dx / n * 0.07, hy + dy / n * 0.07)
        z = top + 0.035
        d.key(dr, f(0.48), location=(hx, hy, z))
        d.key(dr, f(0.56), location=(nud[0], nud[1], z))
        d.key(dr, f(0.7), location=(nud[0], nud[1], z))
        sx, sy = spread[k]
        d.key(dr, f(0.92) + k * 2, location=(sx, sy, z))
    pk.pop_text("nyatu", "minyak + air = nggak nyatu", (x0, yy + 0.2, top + 0.42), 0.065, (90, 170, 240), f(0.52),
                f(0.72), cam=(x0, yy - 2.0, zt + 1.4), emit=0.9)
    pk.pop_text("rata", "pedasnya menyebar", (x0, yy + 0.2, top + 0.42), 0.075, (240, 60, 40), f(0.78),
                f(1.0) + 6, cam=(x0, yy - 2.0, zt + 1.4), emit=0.9)
    # the tongue turns red hot
    b = tm.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = d.srgb((255, 60, 40))
    for fr, v in ((1, 0.0), (f(0.06), 0.0), (f(0.3), 0.25), (f(0.72), 0.3), (f(0.95), 0.8)):
        b.inputs["Emission Strength"].default_value = v
        b.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr)
    c.tongue_b = b
    # cameras
    c.shot("lidah", f(0.0) - 8, [(f(0.0) - 8, (x0, yy - 1.45, zt + 1.0), (x0, yy + 0.02, zt + 0.2)),
                                 (f(0.4), (x0 + 0.1, yy - 1.3, zt + 0.95), (x0, yy + 0.02, zt + 0.2))], 32, 5.0)
    c.shot("nyebar", f(0.4), [(f(0.4), (x0 - 0.15, yy - 1.75, zt + 1.4), (x0, yy + 0.02, zt + 0.1)),
                              (f(1.0) + 8, (x0 + 0.1, yy - 1.9, zt + 1.55), (x0, yy + 0.05, zt + 0.1))], 32, 5.0)


# --- 4 jawab2: milk proteins grab the hot drops and carry them away -------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, yy, zt, tg, tm = _tongue(c)
    top = zt + 0.165
    # a glass of milk tips over at the upper left and pours
    gx, gy, gz = x0 - 0.42, yy - 0.15, top + 0.62
    root, liq = glass("gelas_susu_besar", (gx, gy, gz), water=SUSU)
    root.scale = (2.4, 2.4, 2.4)
    d.key(root, 1, scale=(0, 0, 0))
    d.key(root, f(0.0) - 9, scale=(0, 0, 0), rotation_euler=(0, 0, 0))
    d.key(root, f(0.0) - 4, scale=(2.4, 2.4, 2.4), rotation_euler=(0, 0, 0))
    d.key(root, f(0.12), rotation_euler=(0, R(105), 0), scale=(2.4, 2.4, 2.4))
    d.key(root, f(0.5), rotation_euler=(0, R(105), 0), scale=(2.4, 2.4, 2.4))
    d.key(root, f(0.58), rotation_euler=(0, R(105), 0), scale=(0, 0, 0))
    drain(liq, f(0.14), f(0.45))
    pk.pop_text("susu", "SUSU", (x0 - 0.12, gy, gz + 0.42), 0.12, (255, 255, 255), f(0.0), f(0.4),
                cam=(x0, yy - 2.0, zt + 1.4), emit=1.2)
    # protein balls: white, round, with arms out
    pm = d.mat("protein", SUSU, 0.4, emit=0.4)
    spout = (gx + 0.33, gy, gz - 0.06)
    out = []
    for k, dr in enumerate(c.hot_drops):
        sx, sy = c.hot_spread[k]
        pr = d.empty(f"protein{k}", spout)
        d.ball(f"protein{k}.badan", 0.045, spout, SUSU, parent=pr, line=0.004, seg=20).data.materials[0] = pm
        for s in (-1, 1):
            d.cyl(f"protein{k}.lengan{s}", 0.009, 0.06, (spout[0] + s * 0.05, spout[1], spout[2]), SUSU, pr,
                  rot=(0, R(90 + 30 * s), 0), verts=8, line=0.002).data.materials[0] = pm
            d.ball(f"protein{k}.mata{s}", 0.008, (spout[0] + s * 0.016, spout[1] - 0.042, spout[2] + 0.012),
                   (30, 30, 40), parent=pr, line=0, seg=8)
        t0 = f(0.16) + k * 7
        t1 = t0 + 16
        grab = (sx, sy, top + 0.065)
        d.key(pr, 1, scale=(0, 0, 0), location=spout)
        d.key(pr, t0 - 1, scale=(0, 0, 0), location=spout)
        d.key(pr, t0, scale=(1, 1, 1), location=spout)
        mid = ((spout[0] + sx) / 2, (spout[1] + sy) / 2, top + 0.4)
        d.key(pr, t0 + 8, location=mid)
        d.key(pr, t1, location=grab)
        # both float up and away together
        lift = f(0.6) + k * 5
        away = (sx + (0.9 if sx > x0 else -0.9), sy - 0.2, top + 1.4)
        d.key(pr, lift, location=grab, scale=(1, 1, 1))
        d.key(pr, lift + 30, location=away, scale=(0.6, 0.6, 0.6))
        d.key(pr, lift + 31, scale=(0, 0, 0))
        z = top + 0.035
        d.key(dr, t1, location=(sx, sy, z))
        d.key(dr, lift, location=(sx, sy, z), scale=(1, 1, 1))
        d.key(dr, lift + 30, location=(away[0], away[1], away[2] - 0.04), scale=(0.6, 0.6, 0.6))
        d.key(dr, lift + 31, scale=(0, 0, 0))
        out.append(lift + 30)
    pk.pop_text("protein_teks", "protein menangkap zat pedas", (x0, yy + 0.25, top + 0.45), 0.062,
                (255, 255, 255), f(0.42), f(0.72), cam=(x0, yy - 2.0, zt + 1.4), emit=1.1)
    pk.pop_text("dibawa", "lalu dibawa pergi", (x0, yy + 0.25, top + 0.45), 0.075, (120, 220, 140), f(0.76),
                f(1.0) + 6, cam=(x0, yy - 2.0, zt + 1.4), emit=1.0)
    b = c.tongue_b
    for fr, v in ((f(0.6), 0.8), (max(out) + 4, 0.0)):
        b.inputs["Emission Strength"].default_value = v
        b.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr)
    # cameras
    c.shot("tuang", f(0.0) - 8, [(f(0.0) - 8, (x0 - 0.1, yy - 1.9, zt + 1.35), (x0 - 0.12, yy, zt + 0.35)),
                                 (f(0.42), (x0 - 0.05, yy - 1.75, zt + 1.35), (x0 - 0.08, yy, zt + 0.32))], 30, 5.0)
    c.shot("bawa", f(0.42), [(f(0.42), (x0 + 0.1, yy - 1.6, zt + 1.2), (x0, yy, zt + 0.3)),
                             (f(1.0) + 8, (x0 + 0.05, yy - 1.75, zt + 1.3), (x0, yy, zt + 0.35))], 30, 5.0)


# --- 5 hasil: milk and rice, not three glasses of water --------------------------------------------
def _hasil(c, joko, wati):
    f = lambda u: c.at(5, u)
    wr, jr, hd = wati["arm_r"], joko["arm_r"], joko["head"]
    # Wati brings milk
    d.key(wr, f(0.0), rotation_euler=(0, 0, 0))
    d.key(wr, f(0.05), rotation_euler=OFFER)
    d.key(wr, f(0.13), rotation_euler=OFFER)
    d.key(wr, f(0.17), rotation_euler=(0, 0, 0))
    g.appear(c.wmilk, f(0.03), f(0.15))
    d.talk(wati, f(0.02), f(0.12), c.fps, 0.8)
    t = f(0.16)
    d.key(jr, t - 2, rotation_euler=(0, 0, 0))
    d.key(jr, t + 4, rotation_euler=DRINK)
    d.key(jr, t + 18, rotation_euler=DRINK)
    d.key(jr, t + 24, rotation_euler=(0, 0, 0))
    g.appear(c.milkglass, t, t + 24)
    drain(c.milkliq, t + 6, t + 18)
    g.calm(hd, t, t + 22)
    d.key(hd, t + 1, rotation_euler=(0, 0, 0))
    d.key(hd, t + 6, rotation_euler=(R(-22), 0, 0))
    d.key(hd, t + 18, rotation_euler=(R(-22), 0, 0))
    d.key(hd, t + 22, rotation_euler=(0, 0, 0))
    # the fire dies down to a puff of smoke
    m = c.mouth
    pk.puff("asap_padam", (m.x + 0.12, m.y - 0.15, m.z + 0.05), f(0.18) + 4, n=7, s=0.6, seed=14,
            col=(170, 170, 176), rise=0.5)
    cheeks("Joko", [(f(0.18), 1.2), (f(0.3), 0.0)])
    g.happy(joko, f(0.3), f(0.5))
    c.hold["joko"].append((f(0.28), f(0.52)))
    pk.pop_text("lega", "legaa...", (JX + 0.3, JY - 0.3, 1.95), 0.12, (120, 200, 120), f(0.32), f(0.5),
                cam=_head(1.7, 0.05, 0.2), emit=0.8)
    # and a bowl of rice, one spoonful
    d.key(wr, f(0.46), rotation_euler=(0, 0, 0))
    d.key(wr, f(0.5), rotation_euler=OFFER)
    d.key(wr, f(0.7), rotation_euler=OFFER)
    d.key(wr, f(0.74), rotation_euler=(0, 0, 0))
    g.appear(c.wbowl, f(0.48), f(0.73))
    g.show(c.spoon, [(1, True), (c.at(0, 0.3), False), (f(0.52), True), (f(0.7), False)])
    d.key(jr, f(0.52), rotation_euler=(0, 0, 0))
    d.key(jr, f(0.55), rotation_euler=SPOON_DOWN)
    d.key(jr, f(0.6), rotation_euler=SPOON_UP)
    d.key(jr, f(0.64), rotation_euler=SPOON_UP)
    d.key(jr, f(0.69), rotation_euler=(0, 0, 0))
    # the verdict: milk and rice yes, a big cross over the three glasses of water
    cam = (0.05, -2.75, 1.5)
    pk.pop_text("v_susu", "SUSU", (-0.45, 0.0, 2.25), 0.15, (60, 170, 90), f(0.72), f(1.0) + 6, cam=cam, emit=0.8)
    pk.pop_text("v_nasi", "NASI", (0.15, 0.0, 2.25), 0.15, (60, 170, 90), f(0.76), f(1.0) + 6, cam=cam, emit=0.8)
    xm = d.mat("silang", (225, 40, 30), 0.5, emit=0.8)
    cx = -1.02
    xroot = d.empty("silang", (cx, 0.66, GLASS_Z + 0.08))
    for s in (-1, 1):
        d.box(f"silang{s}", (0.46, 0.035, 0.05), (cx, 0.66, GLASS_Z + 0.08), (225, 40, 30), xroot, bevel=0.01,
              line=0, rot=(0, R(35 * s), 0)).data.materials[0] = xm
    g.appear(xroot, f(0.84))
    for e in joko["eyes"]:
        d.key(e, f(0.84), scale=(1, 1, 1))
        d.key(e, f(0.88), scale=(1.3, 1.3, 1.4))
        d.key(e, f(1.0) + 6, scale=(1, 1, 1))
    c.hold["joko"].append((f(0.82), f(1.0) + 8))
    g.proud(wati, f(0.74), f(1.0) + 4)
    c.hold["wati"].append((f(0.74), f(1.0) + 6))
    # cameras
    c.shot("susu_datang", f(0.0), [(f(0.0), (0.15, -2.9, 1.5), (0.15, 0.3, 1.15)),
                                   (f(0.3), (0.15, -2.65, 1.5), (0.15, 0.3, 1.15))], 28, 3.5)
    c.shot("lega", f(0.3), [(f(0.3), _head(1.7, 0.15, 0.2), (JX, JY, 1.32)),
                            (f(0.48), _head(1.6, 0.15, 0.18), (JX, JY, 1.33))], 32, 2.8)
    c.shot("nasi", f(0.48), [(f(0.48), (0.15, -2.9, 1.5), (0.15, 0.3, 1.15)),
                             (f(0.72), (0.15, -2.65, 1.5), (0.15, 0.3, 1.15))], 28, 3.5)
    c.shot("pilih", f(0.72), [(f(0.72), (0.05, -2.75, 1.5), (0.05, 0.4, 1.15)),
                              (f(1.0) + 8, (0.05, -2.55, 1.5), (0.05, 0.4, 1.15))], 26, 4.0)


# --- outro ---------------------------------------------------------------------------------------
def _outro(c, joko, wati, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for P, loc, a in ((joko, (-0.4, 0.15), R(6)), (wati, (0.45, 0.2), R(-8))):
        r_ = P["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.0), rotation_euler=(0, 0, a))
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    g.wave(c, joko, "joko", f(0.54), c.last, arm="arm_r")
    g.wave(c, wati, "wati", f(0.54), c.last, arm="arm_l")
    c.shot("akhir", t, [(t, (0.05, -2.9, 1.5), (0.03, 0.3, 1.1)),
                        (f(1.0) + 12, (0.05, -2.65, 1.48), (0.03, 0.3, 1.1))], 28, 4.0)


def after_smooth(c):
    g.after_smooth(c)
