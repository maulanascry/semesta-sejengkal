"""Choreography for "Kenapa kerupuk bisa mengembang?" (story id kerupuk-mengembang).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  Wati drops a raw chip in the oil, it blooms; Tarno is stunned
    1  Tarno peeks at a raw chip and blows into it: "is there air inside?"
    2  a spatula lifts the puffed chip out of the oil: hardly any oil drips
    3  raw chips drying on a woven tray in the noon sun; one turns see-through: water drops inside
    4  cut-away: in hot oil the drops turn to steam, swell into bubbles and push the dough up
    5  Tarno bites a crunchy one; a chip left out of the jar goes soft and droops
    mbah   Mbah Wowo on his porch, sage nonsense with a wagging finger
    outro  Mbah smiles while the meaning is read, then Wati and Tarno wave from the kitchen
"""
import math
import random

import bpy

import dapur
import dunia as d

R = math.radians


def wpos(ob):
    bpy.context.view_layer.update()
    return ob.matrix_world.translation.copy()


def show(ob, frames_vis):
    """Visibility by scale: frames_vis is [(frame, visible), ...]; each change is a one-frame pop."""
    full = tuple(ob.scale)
    for f, vis in frames_vis:
        d.key(ob, f - 1, scale=(0, 0, 0) if vis else full)
        d.key(ob, f, scale=full if vis else (0, 0, 0))


def build(c):
    O = c.O
    oz = O["oil_z"]
    fps = c.fps
    END = c.last
    r = random.Random(7)

    wati = d.person("Wati", d.LOOK["warga_d"], (0, 1.35, 0))
    tarno = d.person("Tarno", d.LOOK["warga_a"], (0.85, 0.2, 0), facing=R(-66))
    bx = c.beranda
    mbah = d.person("Mbah", d.LOOK["mbah"], (bx[0], 0.88, 0.4))
    c.people = {"wati": wati, "tarno": tarno, "mbah": mbah}

    # props that hands hold are made now, while every arm is still at rest, and parented to the arm
    hand_w = wpos(bpy.data.objects["Wati.tangan1"])
    held = d.cyl("dipegang", 0.055, 0.014, (hand_w.x, hand_w.y - 0.09, hand_w.z - 0.02), (232, 150, 150),
                 line=0.004, rot=(R(80), 0, 0))
    d.keep(held, wati["arm_r"])
    hand_t = wpos(bpy.data.objects["Tarno.tangan1"])
    fwd = (-0.914, -0.407)          # Tarno's facing direction on the floor
    raw_t = d.cyl("mentah_tarno", 0.075, 0.014, (hand_t.x + fwd[0] * 0.08, hand_t.y + fwd[1] * 0.08, hand_t.z + 0.03),
                  (232, 150, 150), line=0.004, rot=(R(35), 0, R(-30)))
    d.keep(raw_t, tarno["arm_r"])
    big_t = d.ball("matang_tarno", 0.13, (hand_t.x + fwd[0] * 0.1, hand_t.y + fwd[1] * 0.1, hand_t.z + 0.07),
                   (252, 226, 180), (1, 0.32, 1), rough=0.75, line=0.004, rot=(0, 0, R(-66)))
    d.keep(big_t, tarno["arm_r"])

    for P, ph in ((wati, 0.0), (tarno, 1.7), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps)
    c.hold = {"wati": [], "tarno": []}       # (f0, f1) spans where an expression owns the eyes

    _buka(c, wati, tarno, held, oz)
    _tebak(c, wati, tarno, raw_t)
    _tebak2(c, oz)
    _jawab(c)
    _jawab2(c)
    _hasil(c, tarno, big_t)
    _mbah(c, mbah)
    _outro(c, wati, tarno, mbah)

    for P, nm, start, step in ((wati, "wati", 30, 97), (tarno, "tarno", 20, 83)):
        d.blink(P, [f for f in range(start, END, step)
                    if all(not (a - 4 <= f <= b + 4) for a, b in c.hold[nm])])

    # the flame flickers all along
    fl = O["firelight"]
    for f in range(1, END + 1, 3):
        fl.data.energy = 25 + 8 * math.sin(f * 1.7) + 5 * math.sin(f * 0.6)
        fl.data.keyframe_insert("energy", frame=f)
    c.oil_bubbles = _bubbles(c, oz, c.after(0, 0), c.at(2, 1.0))


# --- 0 buka ----------------------------------------------------------------------------------------
def _buka(c, wati, tarno, held, oz):
    a, b = c.seg(0)
    k = (b - a + 0.25) / 9.58           # the approved test clip's timing, stretched to this line

    def o(fo):
        return c.F(a - 0.25 + (fo - 1) / 24 * k) if fo > 1 else c.F(max(0.0, a - 0.25))

    arm = wati["arm_r"]
    d.key(arm, o(1), rotation_euler=(0, 0, 0))
    d.key(arm, o(22), rotation_euler=(0, 0, 0))
    d.key(arm, o(50), rotation_euler=(R(-62), 0, R(-12)))
    d.key(arm, o(80), rotation_euler=(R(-66), 0, R(-14)))
    d.key(arm, o(84), rotation_euler=(R(-66), 0, R(-14)))
    d.key(arm, o(92), rotation_euler=(R(-15), 0, R(-4)))
    d.key(arm, o(102), rotation_euler=(0, 0, 0))
    d.key(held, 1, scale=(1, 1, 1))
    d.key(held, o(82), scale=(1, 1, 1))
    d.key(held, o(83), scale=(0, 0, 0))
    d.talk(wati, o(10), o(60), c.fps, 0.7)
    # Wati steps out of the wok close-up, where her body would fill the frame from above
    back_in = c.at(2, 1.0) + 1
    for ob in bpy.data.objects:
        if ob.name.startswith("Wati") or ob.name == "dipegang":
            for f, h in ((o(80), False), (o(81), True), (back_in - 1, True), (back_in, False)):
                ob.hide_render = h
                ob.keyframe_insert("hide_render", frame=f)
    # the chip: dropped, lands, blooms; it stays in the wok until the spatula lifts it in line 2
    chip, disp, col = dapur.puff_chip("kerupuk", (0.03, 0.92, oz + 0.31), 0, 0, 0, 0)
    c.chip = chip
    X, Y = 0.03, 0.92
    d.key(chip, 1, location=(X, Y, oz + 0.5), scale=(0, 0, 0), rotation_euler=(0, 0, 0))
    d.key(chip, o(82), location=(X, Y, oz + 0.5), scale=(0, 0, 0), rotation_euler=(0, 0, 0))
    d.key(chip, o(83), location=(X, Y, oz + 0.31), scale=(1, 1, 0.22), rotation_euler=(0.6, 0.2, 0))
    d.key(chip, o(92), location=(X, Y, oz + 0.008), scale=(1, 1, 0.22), rotation_euler=(0.1, 0, 0.3))
    d.key(chip, o(100), location=(X, Y, oz + 0.01), scale=(1.1, 1.1, 0.24), rotation_euler=(0, 0, 0.4))
    d.key(chip, o(112), location=(X, Y, oz + 0.02), scale=(1.9, 1.8, 0.45), rotation_euler=(0.05, 0, 0.6))
    d.key(chip, o(128), location=(X, Y, oz + 0.03), scale=(2.7, 2.5, 0.62), rotation_euler=(0.04, 0.02, 0.7))
    d.key(chip, o(230), location=(X, Y, oz + 0.032), scale=(2.75, 2.55, 0.63), rotation_euler=(0.04, 0.02, 0.85))
    disp.strength = 0.0
    disp.keyframe_insert("strength", frame=o(100))
    disp.strength = 0.016
    disp.keyframe_insert("strength", frame=o(128))
    col.default_value = d.srgb((232, 150, 150))
    col.keyframe_insert("default_value", frame=o(100))
    col.default_value = d.srgb((252, 208, 160))
    col.keyframe_insert("default_value", frame=o(126))
    # splash ring where it lands
    ring = d.cyl("cincin", 0.05, 0.004, (X, Y, oz + 0.003), (255, 230, 170), line=0)
    ring.data.materials[0] = d.mat("cincin", (255, 214, 130), rough=0.05)
    d.key(ring, 1, scale=(0, 0, 1))
    d.key(ring, o(91), scale=(0, 0, 1))
    d.key(ring, o(93), scale=(1.2, 1.2, 1))
    d.key(ring, o(100), scale=(1.8, 1.8, 1))
    d.key(ring, o(101), scale=(0, 0, 1))
    d.area((0.0, 0.75, oz + 0.9), (X, Y, oz), energy=18, size=0.6, col=(255, 236, 210))
    # Tarno: stunned when it blooms
    root = tarno["root"]
    base = (0.85, 0.2, 0)
    d.key(root, o(168), location=base)
    d.key(root, o(172), location=(base[0], base[1], 0.09))
    d.key(root, o(178), location=base)
    surprise(tarno, o(168), o(174), hold_to=c.after(1, 0.1), back=c.after(1, 0.45))
    c.hold["tarno"].append((o(168), c.after(1, 0.45)))
    # cameras
    c.shot("lebar", o(1), [(o(1), (1.0, -3.0, 1.55), (0.15, 0.95, 1.15)), (o(80), (0.45, -2.0, 1.45), (0.1, 0.95, 1.1))],
           30, 4.0)
    c.shot("wajan", o(81), [(o(81), (0.14, 0.6, oz + 0.62), (X, Y, oz)), (o(110), (0.12, 0.66, oz + 0.53), (X, Y, oz)),
                            (o(160), (0.1, 0.7, oz + 0.47), (X, Y, oz + 0.01))], 35, 2.4)
    face = (0.85, 0.2, 1.42)
    dv = (-0.91, -0.41)
    far = (face[0] + dv[0] * 1.6 + 0.2, face[1] + dv[1] * 1.6 - 0.25, 1.42)
    near = (face[0] + dv[0] * 1.2 + 0.15, face[1] + dv[1] * 1.2 - 0.18, 1.44)
    c.shot("tarno", o(161), [(o(161), far, face), (o(170), far, face), (o(175), near, face),
                             (c.F(b), (near[0] - 0.03, near[1] - 0.02, 1.45), face)], 35, 2.8)


def surprise(P, f0, f1, hold_to, back):
    """Eyes pop, brows jump, mouth drops, arms fly out; then all of it relaxes again."""
    for e in P["eyes"]:
        d.key(e, f0, scale=(1, 1, 1))
        d.key(e, f1, scale=(1.35, 1.35, 1.5))
        d.key(e, hold_to, scale=(1.3, 1.3, 1.45))
        d.key(e, back, scale=(1, 1, 1))
    for bw in P["brows"]:
        loc = tuple(bw.location)
        d.key(bw, f0, location=loc)
        d.key(bw, f1, location=(loc[0], loc[1], loc[2] + 0.06))
        d.key(bw, hold_to, location=(loc[0], loc[1], loc[2] + 0.055))
        d.key(bw, back, location=loc)
    m = P["mouth"]
    d.key(m, f0, scale=(1, 1, 1))
    d.key(m, f1 + 1, scale=(1.3, 1, 4.2))
    d.key(m, hold_to, scale=(1.25, 1, 3.8))
    d.key(m, back, scale=(1, 1, 1))
    for s, armk in ((-1, "arm_l"), (1, "arm_r")):
        a = P[armk]
        d.key(a, f0, rotation_euler=(0, 0, 0))
        d.key(a, f1 + 1, rotation_euler=(R(-20), R(-60 * s), 0))
        d.key(a, hold_to, rotation_euler=(R(-18), R(-55 * s), 0))
        d.key(a, back, rotation_euler=(0, 0, 0))


def _bubbles(c, oz, f0, f1):
    r = random.Random(4)
    bub = d.mat("gelembung", (255, 220, 140), rough=0.05)
    obs = []
    for i in range(44):
        a = r.uniform(0, 6.3)
        rr = r.uniform(0.03, 0.17)
        b = d.ball(f"gelembung{i}", r.uniform(0.006, 0.014), (0.03 + math.cos(a) * rr, 0.92 + math.sin(a) * rr, oz),
                   (255, 220, 140), line=0.002, seg=12)
        b.data.materials[0] = bub
        d.key(b, 1, scale=(0, 0, 0))
        f = f0 + c.after(0, 0) * 0 + r.randrange(0, 6)
        f = max(f, c.at(0, 0.48))
        while f < f1:
            d.key(b, f, scale=(1, 1, 1))
            d.key(b, f + r.randrange(4, 9), scale=(0, 0, 0))
            f += r.randrange(6, 12)
        obs.append(b)
    return obs


# --- 1 tebak: is there air inside? ----------------------------------------------------------------
def _tebak(c, wati, tarno, raw_t):
    f = lambda u: c.at(1, u)
    show(raw_t, [(f(0.02), True), (c.after(2, 0.2), False)])
    raw_t.scale = (0, 0, 0)
    d.key(raw_t, 1, scale=(0, 0, 0))
    arm = tarno["arm_r"]
    d.key(arm, f(0.06), rotation_euler=(0, 0, 0))
    d.key(arm, f(0.22), rotation_euler=(R(-118), 0, R(-26)))      # chip up to his eye
    d.key(arm, f(0.42), rotation_euler=(R(-118), 0, R(-26)))
    d.key(arm, f(0.5), rotation_euler=(R(-108), 0, R(-34)))       # down to his mouth
    d.key(arm, f(0.72), rotation_euler=(R(-108), 0, R(-34)))
    d.key(arm, f(0.86), rotation_euler=(R(-40), 0, R(-10)))
    d.key(arm, f(1.0), rotation_euler=(R(-40), 0, R(-10)))
    # one eye squints through it
    e = tarno["eyes"][0]
    d.key(e, f(0.24), scale=(1, 1, 1))
    d.key(e, f(0.28), scale=(1, 1, 0.12))
    d.key(e, f(0.42), scale=(1, 1, 0.12))
    d.key(e, f(0.46), scale=(1, 1, 1))
    # he blows: cheeks balloon, lips purse
    for s in (-1, 1):
        ch = bpy.data.objects[f"Tarno.pipi{s}"]
        sc0 = tuple(ch.scale)
        d.key(ch, f(0.5), scale=sc0)
        d.key(ch, f(0.55), scale=(sc0[0] * 1.9, sc0[1] * 2.4, sc0[2] * 1.9))
        d.key(ch, f(0.7), scale=(sc0[0] * 1.9, sc0[1] * 2.4, sc0[2] * 1.9))
        d.key(ch, f(0.74), scale=sc0)
    m = tarno["mouth"]
    d.key(m, f(0.5), scale=(1, 1, 1))
    d.key(m, f(0.54), scale=(0.45, 1, 2.0))
    d.key(m, f(0.7), scale=(0.45, 1, 2.0))
    d.key(m, f(0.74), scale=(1, 1, 1))
    d.talk(tarno, f(0.04), f(0.2), c.fps, 0.8)
    # Wati, behind, shakes her head
    hd = wati["head"]
    d.key(hd, f(0.7), rotation_euler=(0, 0, 0))
    for i, u in enumerate((0.74, 0.79, 0.84, 0.89)):
        d.key(hd, f(u), rotation_euler=(0, 0, R(18 if i % 2 else -18)))
    d.key(hd, f(0.95), rotation_euler=(0, 0, 0))
    c.hold["tarno"].append((f(0.22), f(0.48)))
    face = (0.85, 0.2, 1.42)
    dv = (-0.914, -0.407)
    look = (face[0] - 0.22, face[1] - 0.1, 1.3)
    pos1 = (face[0] + dv[0] * 2.1 + 0.55, face[1] + dv[1] * 2.1 - 0.5, 1.5)
    pos2 = (face[0] + dv[0] * 1.75 + 0.45, face[1] + dv[1] * 1.75 - 0.42, 1.46)
    c.shot("tebak", f(0.0) - 6, [(f(0.0) - 6, pos1, look), (f(1.0), pos2, look)], 32, 3.5)


# --- 2 tebak2: does the oil soak in? ---------------------------------------------------------------
def _tebak2(c, oz):
    f = lambda u: c.at(2, u)
    X, Y = 0.03, 0.92
    chip = c.chip
    # a slotted spatula (sutil) comes in from the right, slides under, lifts
    sutil = d.empty("sutil", (0.6, Y, oz + 0.05))
    plate = d.cyl("sutil.daun", 0.11, 0.008, (0.6, Y, oz + 0.05), (170, 170, 176), sutil, metal=0.8, rough=0.25,
                  line=0.004)
    for i in range(5):
        hole = d.cyl(f"sutil.lubang{i}", 0.012, 0.01, (0.56 + (i % 3) * 0.04, Y - 0.03 + (i // 3) * 0.06,
                                                     oz + 0.05), (40, 40, 44), sutil, line=0)
    d.cyl("sutil.gagang", 0.012, 0.42, (0.85, Y, oz + 0.16), (110, 72, 44), sutil, rot=(0, R(-62), 0), line=0.004)
    d.key(sutil, 1, location=(0.6 + 0.6, Y, oz + 0.2))
    d.key(sutil, f(0.08), location=(0.6 + 0.6, Y, oz + 0.2))
    d.key(sutil, f(0.26), location=(0.6, Y, oz + 0.05))
    d.key(sutil, f(0.36), location=(0.03 + 0.0, Y, oz + 0.0))
    d.key(sutil, f(0.6), location=(0.03, Y, oz + 0.34))
    d.key(sutil, f(1.0), location=(0.03, Y, oz + 0.38))
    for ob in (plate,):
        pass
    sx, sy, sz = 2.75, 2.55, 0.63
    d.key(chip, f(0.36), location=(X, Y, oz + 0.032))
    d.key(chip, f(0.6), location=(X, Y, oz + 0.38))
    d.key(chip, f(1.0), location=(X, Y, oz + 0.42))
    # just three small drops fall off it: good kerupuk hardly drinks oil
    for i, (dx, u0) in enumerate(((-0.05, 0.6), (0.04, 0.7), (0.0, 0.82))):
        dr = d.ball(f"tetes{i}", 0.012, (X + dx, Y - 0.02, oz + 0.33), (240, 170, 50), (1, 1, 1.5), line=0.002)
        dr.data.materials[0] = d.mat("minyak_tetes", (220, 140, 40), rough=0.04)
        d.key(dr, 1, scale=(0, 0, 0), location=(X + dx, Y - 0.02, oz + 0.33))
        d.key(dr, f(u0) - 1, scale=(0, 0, 0), location=(X + dx, Y - 0.02, oz + 0.33))
        d.key(dr, f(u0), scale=(1, 1, 1), location=(X + dx, Y - 0.02, oz + 0.33))
        d.key(dr, f(u0 + 0.1), scale=(1, 1, 1.3), location=(X + dx, Y - 0.02, oz + 0.02))
        d.key(dr, f(u0 + 0.1) + 1, scale=(0, 0, 0), location=(X + dx, Y - 0.02, oz + 0.02))
    c.shot("angkat", f(0.0) - 6, [(f(0.0) - 6, (0.3, 0.05, oz + 0.25), (X, Y, oz + 0.08)),
                                  (f(0.5), (0.26, 0.1, oz + 0.33), (X, Y, oz + 0.24)),
                                  (f(1.0), (0.22, 0.14, oz + 0.4), (X, Y, oz + 0.36))], 36, 3.2)


# --- 3 jawab: dried in the sun, still a little water inside ----------------------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    H = c.halaman
    tx, ty, tz = H["tray"]
    # the centre chip on the tray turns see-through to show the water kept inside
    mid = H["chips"][0]
    m = d.mat("mentah_tembus", (232, 150, 150), rough=0.35)
    m.blend_method = "BLEND"
    m.show_transparent_back = False
    mid.data.materials[0] = m
    alpha = m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
    alpha.default_value = 1.0
    alpha.keyframe_insert("default_value", frame=f(0.62))
    alpha.default_value = 0.35
    alpha.keyframe_insert("default_value", frame=f(0.8))
    rr = random.Random(11)
    wet = d.mat("air", (90, 170, 250), rough=0.05, emit=0.6)
    for i in range(8):
        a = rr.uniform(0, 6.3)
        q = rr.uniform(0, 0.03)
        w = d.ball(f"air{i}", rr.uniform(0.004, 0.007), (tx + math.cos(a) * q, ty + math.sin(a) * q, tz), (90, 170, 250),
                   line=0, seg=12)
        w.data.materials[0] = wet
        show(w, [(f(0.66), True)])
        d.key(w, 1, scale=(0, 0, 0))
    c.shot("jemur", f(0.0) - 6, [(f(0.0) - 6, (tx + 1.5, -1.9, 2.5), (tx, ty, tz)),
                                 (f(0.55), (tx + 0.6, 0.0, 1.35), (tx, ty, tz))], 32, 5.0)
    c.shot("jemur_dekat", f(0.58), [(f(0.58), (tx + 0.1, ty - 0.2, tz + 0.12), (tx, ty, tz)),
                                    (f(1.0) + 6, (tx + 0.06, ty - 0.16, tz + 0.11), (tx, ty, tz))], 50, 4.0)


# --- 4 jawab2: cut-away, water turns to steam and blows the dough up ------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    z0 = z0 + 0.05
    W, T, H = 0.5, 0.24, 0.1            # a slice of raw chip, cut open, seen from its cut face
    G = (1.3, 1.1, 3.0)                 # how much it grows
    slab = d.box("irisan", (W, T, H), (x0, y0, z0), (232, 150, 150), bevel=0.02, line=0.006, rough=0.6)
    bs = slab.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    bs.default_value = d.srgb((232, 150, 150))
    bs.keyframe_insert("default_value", frame=f(0.35))
    bs.default_value = d.srgb((250, 224, 180))
    bs.keyframe_insert("default_value", frame=f(0.75))
    d.key(slab, 1, scale=(1, 1, 1))
    d.key(slab, f(0.35), scale=(1, 1, 1))
    d.key(slab, f(0.75), scale=G)
    d.key(slab, f(1.0) + 6, scale=(G[0] * 1.01, G[1], G[2] * 1.02))
    # drops on the cut face: they shiver, go white (steam), and swell into air pockets
    dm = d.mat("tetes_air", (60, 140, 250), rough=0.1, emit=0.2)
    col = dm.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    em = dm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    for u, cc in ((0.15, (90, 170, 250)), (0.32, (240, 246, 255)), (0.75, (226, 196, 150))):
        col.default_value = d.srgb(cc)
        col.keyframe_insert("default_value", frame=f(u))
        em.default_value = d.srgb(cc)
        em.keyframe_insert("default_value", frame=f(u))
    rr = random.Random(21)
    pts = []
    while len(pts) < 14:
        p = (rr.uniform(-0.2, 0.2), rr.uniform(-0.028, 0.028))
        if all((p[0] - q[0]) ** 2 + ((p[1] - q[1]) * 2.5) ** 2 > 0.065 ** 2 for q in pts):
            pts.append(p)
    yf = y0 - T / 2
    for i, (px, pz) in enumerate(pts):
        rad = rr.uniform(0.016, 0.022)
        b = d.ball(f"uap{i}", rad, (x0 + px, yf, z0 + pz), (90, 170, 250), (1, 0.5, 1), line=0.003, seg=16)
        b.data.materials[0] = dm
        d.key(b, 1, location=(x0 + px, yf, z0 + pz), scale=(1, 0.5, 1))
        for fr in range(f(0.15), f(0.35), 2):           # shiver
            d.key(b, fr, location=(x0 + px + rr.uniform(-0.003, 0.003), yf, z0 + pz + rr.uniform(-0.003, 0.003)))
        d.key(b, f(0.35), location=(x0 + px, yf, z0 + pz), scale=(1, 0.5, 1))
        g = rr.uniform(2.2, 2.9)
        d.key(b, f(0.75), location=(x0 + px * G[0], y0 - T * G[1] / 2, z0 + pz * G[2]), scale=(g, 0.5 * g, g * 1.3))
    # hot oil glowing under it, with bubbles rising
    oil = d.box("minyak_lab", (1.6, 0.9, 0.04), (x0, y0 + 0.1, z0 - 0.26), (255, 150, 40), bevel=0, line=0)
    oil.data.materials[0] = d.mat("minyak_panas", (255, 150, 40), rough=0.1, emit=0.5)
    heat = d.point((x0, y0 - 0.25, z0 - 0.18), energy=0, col=(255, 140, 50), radius=0.3, name="panas")
    heat.data.energy = 4
    heat.data.keyframe_insert("energy", frame=f(0.0))
    heat.data.energy = 40
    heat.data.keyframe_insert("energy", frame=f(0.3))
    d.area((x0 - 0.4, y0 - 1.0, z0 + 0.6), (x0, y0, z0), energy=40, size=0.8, col=(230, 236, 255))
    for i in range(16):
        bx = x0 + rr.uniform(-0.4, 0.4)
        b = d.ball(f"naik{i}", rr.uniform(0.007, 0.013), (bx, y0 - 0.2, z0 - 0.24), (255, 220, 160), line=0.002,
                   seg=12)
        t = f(0.1) + rr.randrange(0, 20)
        d.key(b, 1, scale=(0, 0, 0))
        while t < f(1.0):
            z1 = z0 - 0.24
            d.key(b, t, scale=(0, 0, 0), location=(bx, y0 - 0.2, z1))
            d.key(b, t + 1, scale=(1, 1, 1), location=(bx, y0 - 0.2, z1))
            d.key(b, t + 18, scale=(1, 1, 1), location=(bx, y0 - 0.2, z1 + 0.12))
            d.key(b, t + 19, scale=(0, 0, 0), location=(bx, y0 - 0.2, z1 + 0.12))
            t += 20 + rr.randrange(0, 10)
    c.shot("irisan", f(0.0) - 6, [(f(0.0) - 6, (x0 + 0.18, y0 - 0.95, z0 + 0.12), (x0, y0, z0)),
                                  (f(0.5), (x0 + 0.06, y0 - 0.85, z0 + 0.1), (x0, y0, z0 + 0.01)),
                                  (f(1.0) + 6, (x0 - 0.16, y0 - 0.9, z0 + 0.16), (x0, y0, z0 + 0.03))], 45, 6.0)


# --- 5 hasil: crunchy, and why it goes soft --------------------------------------------------------
def _hasil(c, tarno, big_t):
    f = lambda u: c.at(5, u)
    d.key(big_t, 1, scale=(0, 0, 0))
    show(big_t, [(f(0.0) - 6, True), (f(0.5), False)])
    arm = tarno["arm_r"]
    d.key(arm, f(0.0) - 6, rotation_euler=(R(-108), 0, R(-34)))
    d.key(arm, f(0.45), rotation_euler=(R(-108), 0, R(-34)))
    # the bite: a chunk goes, crumbs fly
    sc0 = tuple(big_t.scale)
    d.key(big_t, f(0.16), scale=(1, 1, 1))
    d.key(big_t, f(0.19), scale=(0.72, 1, 0.8))
    c.hold["tarno"].append((f(0.18), f(0.46)))
    for e in tarno["eyes"]:                               # happy closed eyes while he chews
        d.key(e, f(0.18), scale=(1, 1, 1))
        d.key(e, f(0.21), scale=(1.1, 1, 0.14))
        d.key(e, f(0.42), scale=(1.1, 1, 0.14))
        d.key(e, f(0.46), scale=(1, 1, 1))
    d.talk(tarno, f(0.2), f(0.45), c.fps, 0.9)
    mouth = wpos(tarno["mouth"])
    rr = random.Random(31)
    for i in range(14):
        cr = d.ball(f"remah{i}", rr.uniform(0.008, 0.016), (mouth.x - 0.12, mouth.y - 0.06, mouth.z), (250, 224, 176),
                    line=0.002, seg=10)
        d.key(cr, 1, scale=(0, 0, 0))
        a = rr.uniform(-1.2, 1.2)
        end = (mouth.x - 0.12 + math.sin(a) * 0.3 - 0.15, mouth.y - 0.06 - 0.25, mouth.z - 0.5 - rr.uniform(0, 0.3))
        mid = (mouth.x - 0.12 + math.sin(a) * 0.18 - 0.09, mouth.y - 0.06 - 0.15, mouth.z + 0.1)
        d.key(cr, f(0.18), scale=(0, 0, 0), location=(mouth.x - 0.12, mouth.y - 0.06, mouth.z))
        d.key(cr, f(0.19), scale=(1, 1, 1), location=(mouth.x - 0.12, mouth.y - 0.06, mouth.z))
        d.key(cr, f(0.26), scale=(1, 1, 1), location=mid)
        d.key(cr, f(0.4), scale=(1, 1, 1), location=end)
        d.key(cr, f(0.41), scale=(0, 0, 0), location=end)
    face = (0.85, 0.2, 1.42)
    dv = (-0.914, -0.407)
    look = (face[0] - 0.15, face[1] - 0.05, 1.3)
    c.shot("gigit", f(0.0) - 6, [(f(0.0) - 6, (face[0] + dv[0] * 1.8 + 0.4, face[1] + dv[1] * 1.8 - 0.4, 1.45), look),
                                 (f(0.5), (face[0] + dv[0] * 1.55 + 0.35, face[1] + dv[1] * 1.55 - 0.36, 1.42), look)],
           34, 3.5)
    # the jar: open, one chip left out goes soft and droops; the lid goes back on
    jx, jy, jz = -0.3, 0.8, 0.55
    jar = d.cyl("toples_matang", 0.13, 0.22, (jx, jy, jz + 0.11), (215, 232, 240), rough=0.06, bevel=0.02)
    jm = jar.data.materials[0]
    jm.blend_method = "BLEND"
    jm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.3
    for i in range(5):
        d.ball(f"isi_toples{i}", 0.1, (jx + (i % 2) * 0.03 - 0.015, jy, jz + 0.05 + i * 0.035), (250, 230, 186),
               (1, 1, 0.3), rough=0.8, line=0.003, rot=(0.3 * (i % 3 - 1), 0.2, 0))
    lid = d.cyl("tutup_toples", 0.14, 0.04, (jx, jy, jz + 0.24), (220, 60, 50), bevel=0.01)
    d.key(lid, 1, location=(jx, jy, jz + 0.24), rotation_euler=(0, 0, 0))
    d.key(lid, f(0.55), location=(jx, jy, jz + 0.24), rotation_euler=(0, 0, 0))
    d.key(lid, f(0.6), location=(jx + 0.18, jy - 0.04, jz + 0.12), rotation_euler=(0, R(70), 0))
    d.key(lid, f(0.62), location=(jx + 0.24, jy - 0.06, jz + 0.03), rotation_euler=(0, R(85), 0))
    d.key(lid, f(0.88), location=(jx + 0.24, jy - 0.06, jz + 0.03), rotation_euler=(0, R(85), 0))
    d.key(lid, f(0.95), location=(jx, jy, jz + 0.24), rotation_euler=(0, 0, 0))
    soft = d.ball("melempem", 0.1, (jx + 0.05, jy - 0.26, jz + 0.07), (252, 230, 186), (1, 1, 0.28), rough=0.8,
                  line=0.003, seg=32)
    d.key(soft, 1, rotation_euler=(R(25), 0, 0), location=(jx + 0.05, jy - 0.26, jz + 0.07))
    bend = soft.modifiers.new("lemas", "SIMPLE_DEFORM")
    bend.deform_method = "BEND"
    bend.deform_axis = "Y"
    bend.angle = 0.0
    bend.keyframe_insert("angle", frame=f(0.62))
    bend.angle = R(-150)
    bend.keyframe_insert("angle", frame=f(0.86))
    soft.modifiers.move(len(soft.modifiers) - 1, 0)
    d.key(soft, f(0.62), rotation_euler=(R(25), 0, 0), location=(jx + 0.05, jy - 0.26, jz + 0.07))
    d.key(soft, f(0.86), rotation_euler=(R(5), 0, 0), location=(jx + 0.05, jy - 0.26, jz + 0.03))
    d.key(soft, f(0.62), scale=(1, 1, 0.28))
    d.key(soft, f(0.86), scale=(1.18, 1.1, 0.16))
    sm = soft.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    sm.default_value = d.srgb((252, 230, 186))
    sm.keyframe_insert("default_value", frame=f(0.62))
    sm.default_value = d.srgb((196, 170, 132))
    sm.keyframe_insert("default_value", frame=f(0.86))
    c.shot("toples", f(0.5), [(f(0.5), (jx + 0.15, jy - 1.0, jz + 0.45), (jx + 0.02, jy - 0.12, jz + 0.12)),
                              (f(1.0) + 6, (jx + 0.1, jy - 0.8, jz + 0.36), (jx + 0.03, jy - 0.15, jz + 0.08))],
           40, 4.0)


# --- Mbah Wowo -------------------------------------------------------------------------------------
def _mbah(c, mbah):
    f = lambda u: c.at("mbah", u)
    x0 = c.beranda[0]
    d.talk(mbah, f(0.02), f(0.98), c.fps, 1.0)
    for e in mbah["eyes"]:                    # wise half-closed eyes
        d.key(e, f(0.0) - 6, scale=(1, 1, 0.35))
        d.key(e, f(1.0), scale=(1, 1, 0.35))
    arm = mbah["arm_r"]
    d.key(arm, f(0.0) - 6, rotation_euler=(0, 0, 0))
    d.key(arm, f(0.15), rotation_euler=(R(-35), R(-140), 0))
    for i, u in enumerate((0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85)):
        d.key(arm, f(u), rotation_euler=(R(-35), R(-140), R(18 if i % 2 else -18)))
    d.key(arm, f(0.97), rotation_euler=(0, 0, 0))
    head = (x0, 0.88, 1.8)
    c.shot("mbah", f(0.0) - 6, [(f(0.0) - 6, (x0 + 0.5, 0.88 - 1.7, 1.65), head),
                                (f(1.0), (x0 + 0.35, 0.88 - 1.35, 1.7), head)], 38, 3.5)


# --- outro --------------------------------------------------------------------------------------------
def _outro(c, wati, tarno, mbah):
    f = lambda u: c.at("outro", u)
    x0 = c.beranda[0]
    for e in mbah["eyes"]:                    # eyes open, a pleased nod
        d.key(e, f(0.0), scale=(1, 1, 0.35))
        d.key(e, f(0.06), scale=(1, 1, 1))
    hd = mbah["head"]
    for i, u in enumerate((0.1, 0.16, 0.22, 0.28)):
        d.key(hd, f(u), rotation_euler=(R(10 if i % 2 == 0 else -2), 0, 0))
    head = (x0, 0.88, 1.8)
    c.shot("mbah2", f(0.0), [(f(0.0), (x0 - 0.45, 0.88 - 1.5, 1.75), head),
                             (f(0.5), (x0 - 0.3, 0.88 - 1.25, 1.78), head)], 40, 3.5)
    # kitchen: both turn to the camera and wave
    d.key(tarno["root"], f(0.45), rotation_euler=(0, 0, R(-66)), location=(0.85, 0.2, 0))
    d.key(tarno["root"], f(0.52), rotation_euler=(0, 0, R(-12)), location=(0.62, 0.45, 0))
    d.key(wati["root"], f(0.45), location=(0, 1.35, 0), rotation_euler=(0, 0, 0))
    d.key(wati["root"], f(0.52), location=(-0.15, 0.6, 0), rotation_euler=(0, 0, R(8)))
    for P in (wati, tarno):
        a = P["arm_r"]
        d.key(a, f(0.5), rotation_euler=(0, 0, 0))
        for i, u in enumerate((0.58, 0.64, 0.7, 0.76, 0.82, 0.88, 0.94)):
            d.key(a, f(u), rotation_euler=(R(-15), R(-150 if i % 2 else -125), 0))
        for e in P["eyes"]:
            d.key(e, f(0.52), scale=(1, 1, 1))
            d.key(e, f(0.56), scale=(1.1, 1, 0.16))
    c.hold["wati"].append((f(0.5), c.last))
    c.hold["tarno"].append((f(0.5), c.last))
    for m in (wati["mouth"], tarno["mouth"]):
        d.key(m, f(0.52), scale=(1, 1, 1))
        d.key(m, f(0.56), scale=(1.7, 1, 1.6))
    c.shot("akhir", f(0.52), [(f(0.52), (0.35, -2.3, 1.4), (0.25, 0.6, 1.1)),
                              (f(1.0) + 12, (0.3, -1.9, 1.38), (0.25, 0.6, 1.1))], 32, 4.0)


def after_smooth(c):
    """Visibility keys must switch, not ease."""
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path == "hide_render":
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
