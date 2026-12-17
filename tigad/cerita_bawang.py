"""Choreography for "Kenapa motong bawang bikin nangis?" (story id bawang-nangis).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  Bu Lastri chops shallots for a feast, tears pour down; Joko scratches his head
    1  Joko: "are you sad the onion got cut?" Lastri, still crying, shakes her head
    2  a shallot and a red chilli side by side on the board: "is it hot like chilli?" The chilli is waved off
    3  cut-away: a giant half shallot, the knife goes through, cells burst and a light gas floats up
    4  a giant eye: the gas reaches it, it stings red, and a flood of tears washes the gas away
    5  a sharp knife glints, a cold shallot comes out of the fridge; Lastri chops with dry eyes, Joko gapes
    mbah   Mbah Wowo on his porch, sage nonsense with a wagging finger
    outro  Mbah smiles while the meaning is read, then Lastri and Joko wave from the kitchen
"""
import math
import random

import bpy

import dunia as d

R = math.radians
LX, LY = -0.85, 1.35            # Lastri's spot behind the bench
JX, JY, JF = 0.85, 0.2, -66     # Joko's spot and facing
J_DV = (-0.914, -0.407)         # Joko's facing direction on the floor
BAWANG = (150, 50, 90)
DAGING = (246, 222, 236)


def wpos(ob):
    bpy.context.view_layer.update()
    return ob.matrix_world.translation.copy()


def show(ob, frames_vis):
    """Visibility by scale: frames_vis is [(frame, visible), ...]; each change is a one-frame pop."""
    full = tuple(ob.scale)
    for f, vis in frames_vis:
        d.key(ob, f - 1, scale=(0, 0, 0) if vis else full)
        d.key(ob, f, scale=full if vis else (0, 0, 0))


def hide_between(obs, f0, f1):
    """Out of the render from f0 up to f1 (exclusive); keys are switched to CONSTANT in after_smooth."""
    for ob in obs:
        for f, h in ((f0 - 1, False), (f0, True), (f1, False)):
            ob.hide_render = h
            ob.keyframe_insert("hide_render", frame=f)


def shallot(name, loc, s=1.0, rot=(0, 0, 0)):
    """A bawang merah: a purple-red bulb with a dry tip."""
    b = d.ball(name, 0.045 * s, loc, BAWANG, (1, 1, 0.95), rough=0.45, line=0.003, rot=rot)
    d.cyl(name + ".pucuk", 0.012 * s, 0.035 * s, (loc[0], loc[1], loc[2] + 0.05 * s), (190, 150, 110), b,
          r2=0.002, line=0.002)
    return b


def build(c):
    END = c.last
    # the kerupuk props of the shared kitchen are not in this story
    for ob in bpy.data.objects:
        if ob.name.startswith(("toples_kerupuk", "mentah", "bakul", "matang")):
            ob.hide_render = True
            ob.hide_viewport = True

    lastri = d.person("Lastri", d.LOOK["warga_c"], (LX, LY, 0))
    joko = d.person("Joko", d.LOOK["warga_b"], (JX, JY, 0), facing=R(JF))
    bx = c.beranda
    mbah = d.person("Mbah", d.LOOK["mbah"], (bx[0], 0.88, 0.4))
    c.people = {"lastri": lastri, "joko": joko, "mbah": mbah}

    # the knife is made at the bottom of a chop and parented to the arm, so it follows every swing
    arm = lastri["arm_r"]
    arm.rotation_euler = CHOP_DOWN
    hand = wpos(bpy.data.objects["Lastri.tangan1"])
    board_top = 0.585
    tip = board_top + 0.004
    pisau = d.empty("pisau", (hand.x, hand.y, hand.z))
    d.box("pisau.gagang", (0.035, 0.035, 0.1), (hand.x, hand.y, hand.z), (60, 40, 30), pisau, bevel=0.01,
          line=0.004)
    blade_h = hand.z - 0.05 - tip
    blade = d.box("pisau.mata", (0.006, 0.16, blade_h), (hand.x, hand.y - 0.07, tip + blade_h / 2),
                  (210, 214, 220), pisau, bevel=0.002, line=0.003, rough=0.15)
    blade.data.materials[0] = d.mat("baja", (210, 214, 220), rough=0.12, metal=0.9)
    d.keep(pisau, arm)
    arm.rotation_euler = (0, 0, 0)
    c.board = (hand.x, hand.y - 0.07)
    bxy = c.board
    d.box("talenan", (0.42, 0.3, 0.03), (bxy[0] - 0.05, bxy[1], board_top - 0.015), (196, 150, 96), bevel=0.01,
          line=0.005)
    # shallots: a heap beside the board, one under the knife, slices piling up
    r = random.Random(3)
    for i in range(9):
        shallot(f"tumpuk{i}", (bxy[0] - 0.42 + r.uniform(-0.07, 0.07), bxy[1] + r.uniform(-0.1, 0.1),
                               0.6 + (i // 4) * 0.05), 1.0, (r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), 0))
    c.under = shallot("dipotong", (bxy[0] - 0.05, bxy[1] - 0.06, board_top + 0.04), 1.1, (0, R(90), 0))
    c.slices = []
    for i in range(10):
        sl = d.cyl(f"irisan{i}", 0.04, 0.008, (bxy[0] + 0.05 + (i % 5) * 0.018, bxy[1] - 0.06 + (i // 5) * 0.05,
                                             board_top + 0.004), DAGING, line=0.002, rot=(0, R(70 + i * 3), 0))
        d.torus(f"irisan{i}.kulit", 0.04, 0.005, sl.location, BAWANG, sl, rot=(0, R(70 + i * 3), 0))
        c.slices.append(sl)

    for P, ph in ((lastri, 0.0), (joko, 1.7), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"lastri": [], "joko": []}

    _buka(c, lastri, joko)
    _tebak(c, lastri, joko)
    _tebak2(c)
    _jawab(c)
    _jawab2(c)
    _hasil(c, lastri, joko)
    _mbah(c, mbah)
    _outro(c, lastri, joko, mbah)

    for P, nm, start, step in ((lastri, "lastri", 30, 97), (joko, "joko", 20, 83)):
        d.blink(P, [f for f in range(start, END, step)
                    if all(not (a - 4 <= f <= b + 4) for a, b in c.hold[nm])])
    fl = c.O["firelight"]
    for f in range(1, END + 1, 3):
        fl.data.energy = 25 + 8 * math.sin(f * 1.7) + 5 * math.sin(f * 0.6)
        fl.data.keyframe_insert("energy", frame=f)


CHOP_UP = (R(-74), 0, R(-6))
CHOP_DOWN = (R(-56), 0, R(-6))


def chop(c, P, f0, f1, beat=7):
    """Chop, chop, chop between two frames; a slice appears on each fall."""
    arm = P["arm_r"]
    d.key(arm, f0 - 8, rotation_euler=(0, 0, 0))
    d.key(arm, f0, rotation_euler=CHOP_UP)
    f, n = f0, 0
    while f + beat <= f1:
        d.key(arm, f + beat // 2, rotation_euler=CHOP_DOWN)
        d.key(arm, f + beat, rotation_euler=CHOP_UP)
        f += beat
        n += 1
    d.key(arm, f1 + 8, rotation_euler=(0, 0, 0))
    return n


def cry(c, P, name, f0, f1, rate=10):
    """Tears roll down both cheeks, the eyes pinched, sad brows, a wobbly mouth."""
    head = P["head"]
    rr = random.Random(sum(map(ord, name)))
    tm = d.mat("airmata", (150, 210, 255), rough=0.05, emit=0.5)
    for s in (-1, 1):
        eye = wpos(bpy.data.objects[f"{name}.putih{s}"])
        for k in range(3):
            t = d.ball(f"{name}.tetes{s}{k}", 0.022, (eye.x + 0.02 * s, eye.y - 0.04, eye.z - 0.06),
                       (150, 210, 255), (0.8, 0.8, 1.2), head, line=0.003, seg=16)
            t.data.materials[0] = tm
            home = tuple(t.location)
            sc0 = tuple(t.scale)
            d.key(t, 1, scale=(0, 0, 0), location=home)
            f = f0 + k * rate // 3 * 2 + rr.randrange(0, 4)
            while f + rate * 2 < f1:
                d.key(t, f, scale=(0, 0, 0), location=home)
                d.key(t, f + 1, scale=sc0, location=home)
                d.key(t, f + rate * 2, scale=sc0, location=(home[0] + 0.01 * s, home[1] - 0.01, home[2] - 0.16))
                d.key(t, f + rate * 2 + 1, scale=(0, 0, 0), location=home)
                f += rate * 2 + 2 + rr.randrange(0, 5)
    for e in P["eyes"]:
        d.key(e, f0 - 4, scale=(1, 1, 1))
        d.key(e, f0, scale=(1.05, 1, 0.3))
        d.key(e, f1, scale=(1.05, 1, 0.3))
        d.key(e, f1 + 6, scale=(1, 1, 1))
    for s, bw in zip((-1, 1), P["brows"]):
        d.key(bw, f0 - 4, rotation_euler=(0, 0, 0))
        d.key(bw, f0, rotation_euler=(0, R(-22 * s), 0))
        d.key(bw, f1, rotation_euler=(0, R(-22 * s), 0))
        d.key(bw, f1 + 6, rotation_euler=(0, 0, 0))
    m = P["mouth"]
    f = f0
    i = 0
    while f < f1:
        d.key(m, f, scale=(1.15, 1, 0.7 + 0.25 * (i % 2)))
        f += 5
        i += 1
    d.key(m, f1 + 6, scale=(1, 1, 1))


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


def _joko_face():
    return (JX, JY, 1.42)


# --- 0 buka ----------------------------------------------------------------------------------------
def _buka(c, lastri, joko):
    a, b = c.seg(0)
    f = lambda u: c.at(0, u)
    f0 = max(1, c.F(a - 0.25))
    n = chop(c, lastri, f0 + 10, f(0.62))
    # each chop drops a slice and the shallot under the knife shortens
    step = max(1, n // len(c.slices))
    for i, sl in enumerate(c.slices):
        show(sl, [(f0 + 10 + 7 * min(n - 1, i * step + 1) - 3, True)])
        sl.scale = (0, 0, 0)
        d.key(sl, 1, scale=(0, 0, 0))
    cry(c, lastri, "Lastri", f(0.2), c.at(1, 1.0))
    c.hold["lastri"].append((f(0.2) - 4, c.at(1, 1.0) + 6))
    # she wipes her eye with the back of her left hand
    al = lastri["arm_l"]
    d.key(al, f(0.62), rotation_euler=(0, 0, 0))
    d.key(al, f(0.7), rotation_euler=(R(-150), 0, R(-30)))
    d.key(al, f(0.74), rotation_euler=(R(-145), 0, R(-36)))
    d.key(al, f(0.78), rotation_euler=(R(-150), 0, R(-30)))
    d.key(al, f(0.86), rotation_euler=(0, 0, 0))
    # Joko, puzzled: scratches his head, one brow up, head tilted
    ar = joko["arm_r"]
    d.key(ar, f(0.68), rotation_euler=(0, 0, 0))
    d.key(ar, f(0.76), rotation_euler=(R(-35), R(-140), 0))
    for i, u in enumerate((0.8, 0.84, 0.88, 0.92, 0.96)):
        d.key(ar, f(u), rotation_euler=(R(-35), R(-140), R(12 if i % 2 else -12)))
    d.key(ar, c.at(1, 0.06), rotation_euler=(0, 0, 0))
    bw = joko["brows"][1]
    loc = tuple(bw.location)
    d.key(bw, f(0.7), location=loc)
    d.key(bw, f(0.76), location=(loc[0], loc[1], loc[2] + 0.06))
    d.key(bw, c.at(1, 0.1), location=(loc[0], loc[1], loc[2] + 0.06))
    d.key(bw, c.at(1, 0.16), location=loc)
    hd = joko["head"]
    d.key(hd, f(0.7), rotation_euler=(0, 0, 0))
    d.key(hd, f(0.78), rotation_euler=(0, R(14), 0))
    d.key(hd, c.at(1, 0.1), rotation_euler=(0, R(14), 0))
    d.key(hd, c.at(1, 0.16), rotation_euler=(0, 0, 0))
    m = joko["mouth"]
    d.key(m, f(0.74), scale=(1, 1, 1))
    d.key(m, f(0.78), scale=(0.55, 1, 1.8))
    d.key(m, c.at(1, 0.02), scale=(0.55, 1, 1.8))
    d.key(m, c.at(1, 0.06), scale=(1, 1, 1))
    # cameras: the kitchen, the board, her face, then Joko
    bx, by = c.board
    c.shot("lebar", f0, [(f0, (0.3, -2.9, 1.6), (-0.25, 0.95, 1.05)), (f(0.22), (0.0, -2.2, 1.5), (-0.4, 1.0, 1.05))],
           30, 4.0)
    c.shot("talenan", f(0.22), [(f(0.22), (bx + 0.25, by - 0.75, 0.95), (bx - 0.05, by, 0.62)),
                                (f(0.42), (bx + 0.12, by - 0.62, 0.88), (bx - 0.02, by, 0.62))], 38, 2.6)
    face = (LX, LY - 0.36, 1.45)
    c.shot("nangis", f(0.42), [(f(0.42), (LX + 0.25, LY - 1.75, 1.5), face),
                               (f(0.68), (LX + 0.15, LY - 1.35, 1.48), face)], 40, 2.8)
    jf = _joko_face()
    far = (jf[0] + J_DV[0] * 1.6 + 0.2, jf[1] + J_DV[1] * 1.6 - 0.25, 1.42)
    near = (jf[0] + J_DV[0] * 1.25 + 0.15, jf[1] + J_DV[1] * 1.25 - 0.18, 1.44)
    c.shot("joko", f(0.68), [(f(0.68), far, jf), (c.F(b), near, jf)], 35, 2.8)


# --- 1 tebak: sad that it got cut? ----------------------------------------------------------------
def _tebak(c, lastri, joko):
    f = lambda u: c.at(1, u)
    d.talk(joko, f(0.04), f(0.3), c.fps, 0.8)
    # hand on his chest, a pitying face
    ar = joko["arm_r"]
    d.key(ar, f(0.08), rotation_euler=(0, 0, 0))
    d.key(ar, f(0.16), rotation_euler=(R(-70), 0, R(38)))
    d.key(ar, f(0.6), rotation_euler=(R(-70), 0, R(38)))
    d.key(ar, f(0.7), rotation_euler=(0, 0, 0))
    for s, bw in zip((-1, 1), joko["brows"]):
        d.key(bw, f(0.12), rotation_euler=(0, 0, 0))
        d.key(bw, f(0.18), rotation_euler=(0, R(-20 * s), 0))
        d.key(bw, f(0.6), rotation_euler=(0, R(-20 * s), 0))
        d.key(bw, f(0.68), rotation_euler=(0, 0, 0))
    # Lastri, still crying, shakes her head
    hd = lastri["head"]
    d.key(hd, f(0.7), rotation_euler=(0, 0, 0))
    for i, u in enumerate((0.74, 0.79, 0.84, 0.89)):
        d.key(hd, f(u), rotation_euler=(0, 0, R(18 if i % 2 else -18)))
    d.key(hd, f(0.95), rotation_euler=(0, 0, 0))
    # both in frame: Joko asking in front, Lastri crying behind the bench
    c.shot("tebak", f(0.0) - 6, [(f(0.0) - 6, (0.65, -2.0, 1.58), (0.1, 0.8, 1.22)),
                                 (f(1.0), (0.6, -1.8, 1.55), (0.1, 0.8, 1.22))], 26, 5.0)


# --- 2 tebak2: hot like chilli? -------------------------------------------------------------------
def _tebak2(c):
    f = lambda u: c.at(2, u)
    bx, by = c.board
    z = 0.555
    ox, oy = bx - 0.2, by - 0.33            # the front edge of the bench, clear of both hands
    on = shallot("banding_bawang", (ox - 0.08, oy, z + 0.035), 1.6)
    cabai = d.empty("cabai", (ox + 0.09, oy, z + 0.02))
    body = d.cyl("cabai.badan", 0.022, 0.16, (ox + 0.09, oy, z + 0.022), (220, 30, 30), cabai, r2=0.004,
                 rot=(0, R(80), 0), line=0.004, rough=0.25)
    body.data.materials[0] = d.mat("cabai", (220, 30, 30), rough=0.2)
    d.cyl("cabai.tangkai", 0.006, 0.05, (ox + 0.0, oy, z + 0.03), (70, 130, 50), cabai, rot=(0, R(100), 0),
          line=0.002)
    for ob in (on, cabai):
        show(ob, [(f(0.0) - 6, True), (c.at(3, 0.0), False)])
        ob.scale = (0, 0, 0)
        d.key(ob, 1, scale=(0, 0, 0))
    # the chilli hops up beside the shallot, like a rival; at "Juga bukan" it gets flicked away
    d.key(cabai, f(0.1), location=(ox + 0.09, oy, z + 0.02), rotation_euler=(0, 0, 0))
    for i, u in enumerate((0.18, 0.26, 0.34, 0.42)):
        d.key(cabai, f(u), location=(ox + 0.09, oy, z + (0.06 if i % 2 == 0 else 0.02)),
              rotation_euler=(0, 0, R(10 if i % 2 == 0 else -10)))
    d.key(cabai, f(0.62), location=(ox + 0.09, oy, z + 0.02), rotation_euler=(0, 0, 0))
    d.key(cabai, f(0.68), location=(ox + 0.35, oy - 0.1, z + 0.25), rotation_euler=(R(40), R(-180), R(60)))
    d.key(cabai, f(0.74), location=(ox + 0.8, oy - 0.2, z + 0.1), rotation_euler=(R(80), R(-360), R(120)))
    # a little red heat shimmer over the chilli, none over the shallot
    rr = random.Random(5)
    for i in range(6):
        h = d.ball(f"pedas{i}", 0.012, (ox + 0.09 + rr.uniform(-0.05, 0.05), oy, z + 0.05), (255, 90, 50),
                   line=0, seg=10)
        h.data.materials[0] = d.mat("pedas", (255, 90, 50), emit=1.5)
        d.key(h, 1, scale=(0, 0, 0))
        t = f(0.12) + i * 4
        while t < f(0.6):
            d.key(h, t, scale=(0, 0, 0), location=(h.location[0], oy, z + 0.05))
            d.key(h, t + 1, scale=(1, 1, 1), location=(h.location[0], oy, z + 0.05))
            d.key(h, t + 14, scale=(1, 1, 1), location=(h.location[0], oy, z + 0.17))
            d.key(h, t + 15, scale=(0, 0, 0), location=(h.location[0], oy, z + 0.17))
            t += 18
    d.area((ox, oy - 0.7, z + 0.6), (ox, oy, z), energy=14, size=0.6, col=(255, 240, 220))
    c.shot("banding", f(0.0) - 6, [(f(0.0) - 6, (ox + 0.12, oy - 0.8, z + 0.18), (ox + 0.05, oy, z + 0.05)),
                                   (f(1.0), (ox + 0.1, oy - 0.68, z + 0.16), (ox + 0.05, oy, z + 0.05))], 40, 2.4)


# --- 3 jawab: the cells burst, a light gas floats up -----------------------------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    R0 = 0.5
    zc = z0 + 0.05
    # a giant half shallot, its cut face to the camera
    skin = d.dome("bawang_besar", R0, (x0, y0, zc), BAWANG, (1, 1, 1.0), rough=0.45, line=0.01)
    skin.rotation_euler = (R(-90), 0, 0)
    face = d.cyl("bawang_muka", R0 * 0.97, 0.02, (x0, y0 - 0.005, zc), DAGING, rot=(R(90), 0, 0), line=0.006,
                 rough=0.5, verts=64)
    d.torus("tepi_bawang", R0 * 0.97, 0.03, (x0, y0 - 0.01, zc), BAWANG, rot=(R(90), 0, 0))
    for i, rr_ in enumerate((0.18, 0.28, 0.38)):
        d.torus(f"cincin_bawang{i}", rr_, 0.008, (x0, y0 - 0.02, zc), (225, 170, 200), rot=(R(90), 0, 0))
    # cells: little rounded blocks over the face
    cells = []
    for ix in range(-6, 7):
        for iz in range(-6, 7):
            px, pz = ix * 0.07, iz * 0.07
            if px * px + pz * pz > (R0 * 0.85) ** 2:
                continue
            cl = d.ball(f"sel{ix}_{iz}", 0.03, (x0 + px, y0 - 0.025, zc + pz), (250, 232, 244), (1, 0.45, 1),
                        line=0.003, seg=12, rough=0.5)
            cells.append((cl, px, pz))
    # the knife comes down through the middle
    kn = d.empty("pisau_besar", (x0, y0 - 0.1, zc + 1.4))
    bl = d.box("pisau_besar.mata", (0.03, 0.75, 0.5), (x0, y0 - 0.1, zc + 1.4), (210, 214, 220), kn, bevel=0.01,
               line=0.006)
    bl.data.materials[0] = d.mat("baja_besar", (210, 214, 220), rough=0.12, metal=0.9)
    d.box("pisau_besar.gagang", (0.07, 0.4, 0.12), (x0, y0 - 0.65, zc + 1.55), (70, 45, 30), kn, bevel=0.02,
          line=0.006)
    d.key(kn, 1, location=(x0 + 0.02, y0 - 0.12, zc + 1.6))
    d.key(kn, f(0.08), location=(x0 + 0.02, y0 - 0.12, zc + 1.6))
    d.key(kn, f(0.2), location=(x0 + 0.02, y0 - 0.12, zc - 0.1))
    d.key(kn, f(0.32), location=(x0 + 0.02, y0 - 0.12, zc + 1.6))
    # the cells along the cut burst: each releases a yellow and a purple drop that merge into gas
    rr = random.Random(9)
    gm = d.mat("gas", (200, 240, 140), rough=0.3, emit=0.4)
    gm.blend_method = "BLEND"
    gm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.6
    burst = [(cl, px, pz) for cl, px, pz in cells if abs(px) < 0.15]
    gas_from = set(range(0, len(burst), 2))
    for k, (cl, px, pz) in enumerate(burst):
        fb = f(0.14) + int((0.5 - (pz + 0.5) / 1.0) * 6) + rr.randrange(0, 3)
        d.key(cl, fb - 1, scale=(1, 0.45, 1))
        d.key(cl, fb + 1, scale=(1.5, 0.6, 1.5))
        d.key(cl, fb + 2, scale=(0, 0, 0))
        start = (x0 + px, y0 - 0.06, zc + pz)
        for j, col in enumerate(((250, 220, 60), (180, 90, 200))):
            dp = d.ball(f"zat{k}_{j}", 0.016, start, col, line=0.002, seg=10)
            d.key(dp, 1, scale=(0, 0, 0), location=start)
            d.key(dp, fb + 1, scale=(0, 0, 0), location=start)
            d.key(dp, fb + 2, scale=(1, 1, 1), location=(start[0] + (0.03 if j else -0.03), start[1], start[2]))
            d.key(dp, fb + 10, scale=(1, 1, 1), location=start)
            d.key(dp, fb + 11, scale=(0, 0, 0), location=start)
        if k not in gas_from:
            continue
        g = d.ball(f"gas{k}", 0.03, start, (200, 240, 140), line=0, seg=16)
        g.data.materials[0] = gm
        top = (start[0] + rr.uniform(-0.35, 0.35), start[1] - rr.uniform(0.0, 0.25), zc + 1.0 + rr.uniform(0, 0.6))
        mid = ((start[0] + top[0]) / 2 + rr.uniform(-0.1, 0.1), start[1] - 0.1, (start[2] + top[2]) / 2)
        d.key(g, 1, scale=(0, 0, 0), location=start)
        d.key(g, fb + 10, scale=(0, 0, 0), location=start)
        d.key(g, fb + 12, scale=(1, 1, 1), location=start)
        d.key(g, f(0.62), scale=(1.7, 1.7, 1.7), location=mid)
        d.key(g, f(1.0) + 6, scale=(2.3, 2.3, 2.3), location=top)
    d.area((x0, y0 - 1.2, zc + 1.2), (x0, y0, zc + 0.5), energy=60, size=1.2, col=(235, 240, 255))
    c.shot("sel", f(0.0) - 6, [(f(0.0) - 6, (x0 + 1.3, y0 - 1.6, zc + 0.35), (x0, y0, zc + 0.1)),
                               (f(0.3), (x0 + 0.6, y0 - 1.8, zc + 0.3), (x0, y0, zc + 0.15)),
                               (f(0.45), (x0 + 0.15, y0 - 1.75, zc + 0.3), (x0, y0, zc + 0.2)),
                               (f(1.0) + 6, (x0 + 0.05, y0 - 2.1, zc + 0.75), (x0, y0, zc + 0.95))], 35, 8.0)
    c.jawab_gas = gm


# --- 4 jawab2: the eye stings and floods itself ----------------------------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    x1 = x0 + 4.0                         # beside the cut-away, out of its camera's view
    ze = z0 + 0.6
    skin = (236, 190, 150)
    d.ball("pipi_besar", 1.4, (x1, y0 + 0.75, ze - 0.2), skin, (1, 0.45, 1), line=0, rough=0.7)
    putih = d.ball("bola_mata", 0.42, (x1, y0, ze), (250, 250, 248), (1, 0.75, 1), line=0.01, rough=0.2, seg=48)
    pm = d.mat("putih_mata", (250, 250, 248), rough=0.2)
    putih.data.materials[0] = pm
    pc = pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    for u, col in ((0.18, (250, 250, 248)), (0.36, (248, 160, 160)), (0.75, (248, 170, 170)),
                   (1.0, (250, 236, 236))):
        pc.default_value = d.srgb(col)
        pc.keyframe_insert("default_value", frame=f(u))
    d.ball("iris_besar", 0.2, (x1, y0 - 0.29, ze), (110, 70, 40), (1, 0.4, 1), line=0, rough=0.2)
    d.ball("pupil_besar", 0.1, (x1, y0 - 0.36, ze), (20, 14, 12), (1, 0.3, 1), line=0, rough=0.1)
    d.ball("kilau_besar", 0.04, (x1 + 0.07, y0 - 0.4, ze + 0.07), (255, 255, 255), (1, 0.3, 1), line=0, rough=0.05)
    # lids: two shells that squeeze in when it stings
    lid = d.empty("kelopak", (x1, y0, ze))
    up = d.dome("kelopak_atas", 0.47, (x1, y0, ze), skin, (1, 0.8, 1), lid, rough=0.7, line=0.01)
    up.rotation_euler = (R(-55), 0, 0)
    lo = d.dome("kelopak_bawah", 0.47, (x1, y0, ze), skin, (1, 0.8, 1), lid, rough=0.7, line=0.01)
    lo.rotation_euler = (R(235), 0, 0)
    for ob, open_, shut in ((up, -55, -16), (lo, 235, 196)):
        d.key(ob, 1, rotation_euler=(R(open_), 0, 0))
        d.key(ob, f(0.28), rotation_euler=(R(open_), 0, 0))
        d.key(ob, f(0.36), rotation_euler=(R(shut), 0, 0))
        d.key(ob, f(0.78), rotation_euler=(R(shut), 0, 0))
        d.key(ob, f(0.92), rotation_euler=(R(open_), 0, 0))
    # gas drifts up from below and reaches the eye
    rr = random.Random(13)
    gas = []
    for i in range(9):
        g = d.ball(f"gas_mata{i}", 0.06, (x1, y0, ze), (200, 240, 140), line=0, seg=16)
        g.data.materials[0] = c.jawab_gas
        s0 = (x1 + rr.uniform(-0.6, 0.6), y0 - 0.7, ze - 1.2)
        s1 = (x1 + rr.uniform(-0.3, 0.3), y0 - 0.55, ze + rr.uniform(-0.25, 0.15))
        d.key(g, 1, location=s0, scale=(1, 1, 1))
        d.key(g, f(0.04) + i * 2, location=s0, scale=(1, 1, 1))
        d.key(g, f(0.3), location=s1, scale=(1.3, 1.3, 1.3))
        gas.append((g, s1))
    # the flood: a stream of tears from the corners, carrying the gas down and away
    tm = d.mat("banjir", (130, 200, 255), rough=0.05, emit=0.5)
    for i in range(30):
        side = -1 if i % 2 else 1
        st = (x1 + side * rr.uniform(0.05, 0.3), y0 - 0.42, ze - 0.12)
        en = (st[0] + side * rr.uniform(0.0, 0.25), y0 - 0.55, ze - 1.7)
        t = d.ball(f"banjir{i}", rr.uniform(0.05, 0.08), st, (130, 200, 255), (0.85, 0.85, 1.25), line=0.004,
                   seg=16)
        t.data.materials[0] = tm
        d.key(t, 1, scale=(0, 0, 0), location=st)
        t0 = f(0.4) + i
        while t0 + 15 < f(0.97):
            d.key(t, t0, scale=(0, 0, 0), location=st)
            d.key(t, t0 + 1, scale=(0.85, 0.85, 1.25), location=st)
            d.key(t, t0 + 14, scale=(0.85, 0.85, 1.25), location=en)
            d.key(t, t0 + 15, scale=(0, 0, 0), location=en)
            t0 += 16 + rr.randrange(0, 4)
    for g, s1 in gas:
        d.key(g, f(0.5), location=s1, scale=(1.3, 1.3, 1.3))
        d.key(g, f(0.72), location=(s1[0], s1[1], ze - 1.4), scale=(0.6, 0.6, 0.6))
        d.key(g, f(0.74), location=(s1[0], s1[1], ze - 1.4), scale=(0, 0, 0))
    d.area((x1 - 0.6, y0 - 2.0, ze + 0.8), (x1, y0, ze), energy=180, size=1.6, col=(235, 240, 255))
    c.shot("mata", f(0.0) - 6, [(f(0.0) - 6, (x1 + 0.15, y0 - 3.0, ze - 0.1), (x1, y0, ze - 0.25)),
                                (f(0.5), (x1 + 0.05, y0 - 2.7, ze), (x1, y0, ze - 0.2)),
                                (f(1.0) + 6, (x1 - 0.1, y0 - 2.9, ze + 0.05), (x1, y0, ze - 0.25))], 35, 8.0)


# --- 5 hasil: sharp knife, cold shallot, dry eyes -------------------------------------------------
def _hasil(c, lastri, joko):
    f = lambda u: c.at(5, u)
    bx, by = c.board
    # the blade glints: a four-pointed star flashes on it
    star = d.empty("kilap")
    for k in range(2):
        s = d.box(f"kilap{k}", (0.006, 0.006, 0.12), (0, 0, 0), (255, 255, 240), star, bevel=0, line=0,
                  rot=(0, R(45 + 90 * k), 0))
        s.data.materials[0] = d.mat("kilap", (255, 255, 240), emit=8)
    star.parent = bpy.data.objects["pisau"]
    star.location = (0, -0.1, -0.12)
    d.key(star, 1, scale=(0, 0, 0))
    for fs in (f(0.06), f(0.2)):
        d.key(star, fs - 1, scale=(0, 0, 0), rotation_euler=(0, 0, 0))
        d.key(star, fs + 3, scale=(1, 1, 1), rotation_euler=(0, R(45), 0))
        d.key(star, fs + 7, scale=(0, 0, 0), rotation_euler=(0, R(90), 0))
    arm = lastri["arm_r"]
    d.key(arm, f(0.0) - 6, rotation_euler=(0, 0, 0))
    d.key(arm, f(0.04), rotation_euler=(R(-80), 0, R(10)))         # knife held up to show it
    d.key(arm, f(0.26), rotation_euler=(R(-80), 0, R(10)))
    d.key(arm, f(0.32), rotation_euler=(0, 0, 0))
    # one neat slice, hardly any gas
    gm = c.jawab_gas
    for i in range(2):
        g = d.ball(f"gas_sedikit{i}", 0.02, (bx, by - 0.06, 0.62), (200, 240, 140), line=0, seg=12)
        g.data.materials[0] = gm
        d.key(g, 1, scale=(0, 0, 0))
        d.key(g, f(0.3) + i * 4, scale=(0, 0, 0), location=(bx, by - 0.06, 0.62))
        d.key(g, f(0.31) + i * 4, scale=(1, 1, 1), location=(bx, by - 0.06, 0.62))
        d.key(g, f(0.45) + i * 4, scale=(0.4, 0.4, 0.4), location=(bx + 0.05 * (i - 0.5), by - 0.1, 0.8))
        d.key(g, f(0.46) + i * 4, scale=(0, 0, 0), location=(bx + 0.05 * (i - 0.5), by - 0.1, 0.8))
    arm.rotation_euler = (R(-80), 0, R(10))
    kp = wpos(bpy.data.objects["pisau.mata"])
    arm.rotation_euler = (0, 0, 0)
    c.shot("tajam", f(0.0) - 6, [(f(0.0) - 6, (kp.x + 0.55, kp.y - 0.75, kp.z + 0.05), (kp.x, kp.y, kp.z)),
                                 (f(0.3), (kp.x + 0.45, kp.y - 0.6, kp.z + 0.02), (kp.x, kp.y, kp.z - 0.03))],
           40, 2.8)
    # a small fridge on the left wall: the door swings open, cold light and mist, chilled shallots inside
    kx, ky = -1.9, 1.15
    wc = (236, 240, 244)
    d.box("kulkas.belakang", (0.62, 0.05, 1.3), (kx, ky + 0.25, 0.65), wc, bevel=0.02, line=0.008, rough=0.3)
    for s_ in (-1, 1):
        d.box(f"kulkas.sisi{s_}", (0.05, 0.55, 1.3), (kx + 0.285 * s_, ky, 0.65), wc, bevel=0.02, line=0.008,
              rough=0.3)
    for z_ in (0.025, 1.275):
        d.box(f"kulkas.tutup{z_}", (0.62, 0.55, 0.05), (kx, ky, z_), wc, bevel=0.02, line=0.008, rough=0.3)
    d.box("kulkas.dalam", (0.52, 0.02, 1.2), (kx, ky + 0.22, 0.65), (190, 215, 240), bevel=0, line=0)
    for z in (0.4, 0.8):
        d.box(f"kulkas.rak{z}", (0.52, 0.4, 0.015), (kx, ky - 0.05, z), (210, 230, 250), bevel=0, line=0.003)
    for i in range(4):
        shallot(f"dingin{i}", (kx - 0.12 + i * 0.08, ky - 0.12, 0.85), 1.0)
    cold = d.point((kx, ky - 0.25, 0.9), energy=0, col=(170, 210, 255), radius=0.2, name="dingin")
    hinge = d.empty("kulkas.engsel", (kx - 0.31, ky - 0.28, 0.65))
    d.box("kulkas.pintu", (0.62, 0.05, 1.28), (kx, ky - 0.3, 0.65), (244, 246, 250), hinge, bevel=0.03, line=0.008)
    d.box("kulkas.gagang", (0.03, 0.04, 0.3), (kx + 0.24, ky - 0.34, 0.8), (170, 175, 185), hinge, bevel=0.01,
          line=0.004)
    d.key(hinge, 1, rotation_euler=(0, 0, 0))
    d.key(hinge, f(0.4), rotation_euler=(0, 0, 0))
    d.key(hinge, f(0.5), rotation_euler=(0, 0, R(-115)))
    d.key(hinge, f(0.68), rotation_euler=(0, 0, R(-115)))
    d.key(hinge, f(0.76), rotation_euler=(0, 0, 0))
    cold.data.energy = 0
    cold.data.keyframe_insert("energy", frame=f(0.42))
    cold.data.energy = 30
    cold.data.keyframe_insert("energy", frame=f(0.5))
    cold.data.keyframe_insert("energy", frame=f(0.68))
    cold.data.energy = 0
    cold.data.keyframe_insert("energy", frame=f(0.76))
    mm = d.mat("embun", (235, 245, 255), rough=0.4, emit=0.3)
    mm.blend_method = "BLEND"
    mm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.55
    rr = random.Random(17)
    for i in range(12):
        st = (kx + rr.uniform(-0.2, 0.2), ky - 0.32, rr.uniform(0.6, 1.1))
        en = (st[0] + rr.uniform(-0.15, 0.25), ky - 0.75, st[2] - rr.uniform(0.2, 0.5))
        m_ = d.ball(f"embun{i}", rr.uniform(0.03, 0.06), st, (235, 245, 255), line=0, seg=16)
        m_.data.materials[0] = mm
        t0 = f(0.48) + rr.randrange(0, 8)
        d.key(m_, 1, scale=(0, 0, 0), location=st)
        d.key(m_, t0, scale=(0, 0, 0), location=st)
        d.key(m_, t0 + 2, scale=(1, 1, 1), location=st)
        d.key(m_, t0 + 22, scale=(1.8, 1.8, 1.6), location=en)
        d.key(m_, t0 + 24, scale=(0, 0, 0), location=en)
    c.shot("kulkas", f(0.36), [(f(0.36), (kx + 0.45, ky - 2.0, 1.1), (kx, ky, 0.78)),
                               (f(0.68), (kx + 0.3, ky - 1.6, 1.0), (kx, ky, 0.8))], 32, 4.0)
    # back at the board: she chops again, smiling, no tears; Joko is amazed
    chop(c, lastri, f(0.72), f(0.98), beat=6)
    for e in lastri["eyes"]:
        d.key(e, f(0.7), scale=(1, 1, 1))
        d.key(e, f(0.74), scale=(1.1, 1, 0.16))
        d.key(e, f(1.0), scale=(1.1, 1, 0.16))
        d.key(e, f(1.0) + 6, scale=(1, 1, 1))
    m = lastri["mouth"]
    d.key(m, f(0.7), scale=(1, 1, 1))
    d.key(m, f(0.74), scale=(1.6, 1, 1.5))
    d.key(m, f(1.0) + 6, scale=(1, 1, 1))
    c.hold["lastri"].append((f(0.7), f(1.0) + 6))
    surprise(joko, f(0.76), f(0.8), hold_to=f(1.0), back=f(1.0) + 8)
    c.hold["joko"].append((f(0.76), f(1.0) + 8))
    c.shot("senyum", f(0.7), [(f(0.7), (0.3, -1.95, 1.5), (0.15, 0.8, 1.2)),
                              (f(1.0) + 6, (0.28, -1.75, 1.48), (0.15, 0.8, 1.2))], 24, 4.0)


# --- Mbah Wowo -------------------------------------------------------------------------------------
def _mbah(c, mbah):
    f = lambda u: c.at("mbah", u)
    x0 = c.beranda[0]
    d.talk(mbah, f(0.02), f(0.98), c.fps, 1.0)
    for e in mbah["eyes"]:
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
def _outro(c, lastri, joko, mbah):
    f = lambda u: c.at("outro", u)
    x0 = c.beranda[0]
    for e in mbah["eyes"]:
        d.key(e, f(0.0), scale=(1, 1, 0.35))
        d.key(e, f(0.06), scale=(1, 1, 1))
    hd = mbah["head"]
    for i, u in enumerate((0.1, 0.16, 0.22, 0.28)):
        d.key(hd, f(u), rotation_euler=(R(10 if i % 2 == 0 else -2), 0, 0))
    head = (x0, 0.88, 1.8)
    c.shot("mbah2", f(0.0), [(f(0.0), (x0 - 0.45, 0.88 - 1.5, 1.75), head),
                             (f(0.5), (x0 - 0.3, 0.88 - 1.25, 1.78), head)], 40, 3.5)
    # kitchen: both come round to the front and wave
    d.key(joko["root"], f(0.45), rotation_euler=(0, 0, R(JF)), location=(JX, JY, 0))
    d.key(joko["root"], f(0.52), rotation_euler=(0, 0, R(-10)), location=(0.45, 0.2, 0))
    d.key(lastri["root"], f(0.45), location=(LX, LY, 0), rotation_euler=(0, 0, 0))
    d.key(lastri["root"], f(0.52), location=(LX + 0.3, LY, 0), rotation_euler=(0, 0, R(-8)))
    # she waves the hand without the knife
    for P, armk, sg in ((lastri, "arm_l", -1), (joko, "arm_r", 1)):
        a = P[armk]
        d.key(a, f(0.5), rotation_euler=(0, 0, 0))
        for i, u in enumerate((0.58, 0.64, 0.7, 0.76, 0.82, 0.88, 0.94)):
            d.key(a, f(u), rotation_euler=(R(-15), R((-150 if i % 2 else -125) * sg), 0))
        for e in P["eyes"]:
            d.key(e, f(0.52), scale=(1, 1, 1))
            d.key(e, f(0.56), scale=(1.1, 1, 0.16))
    c.hold["lastri"].append((f(0.5), c.last))
    c.hold["joko"].append((f(0.5), c.last))
    for m in (lastri["mouth"], joko["mouth"]):
        d.key(m, f(0.52), scale=(1, 1, 1))
        d.key(m, f(0.56), scale=(1.7, 1, 1.6))
    c.shot("akhir", f(0.52), [(f(0.52), (0.05, -2.4, 1.5), (0.05, 0.8, 1.15)),
                              (f(1.0) + 12, (0.03, -2.1, 1.48), (0.05, 0.8, 1.15))], 30, 4.0)


def after_smooth(c):
    """Visibility keys must switch, not ease."""
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path == "hide_render":
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
