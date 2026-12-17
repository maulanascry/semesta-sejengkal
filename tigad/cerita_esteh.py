"""Choreography for "Kenapa plastik es teh basah di luar?" (story id es-teh-berkeringat).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  Nining buys a bag of iced tea at the yard warung; droplets bead on it, her hand gets wet; Paijo points: it leaks
    1  a magnifier goes round the bag on the counter: the tea level holds, no hole, a green tick; Paijo scratches his head
    2  the bag gets a face, a cartoon sun beats down and it sweats; the face pops: tea does not sweat. Nining laughs
    3  cut-away: water vapour revealed as little molecules in the air, rising thick from a seaside village diorama
    4  a giant cold plastic wall: the molecules drift in, slow down and turn into droplets that grow and run down
    5  back at the counter: vapour streams into the bag and beads; Nining holds it again, dripping; Paijo gapes
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Nining and Paijo wave from the warung
"""
import math
import random

import bpy

import dunia as d
import gerak as g

R = math.radians
TEH = (205, 112, 40)
AIR = (205, 232, 255)
HOLD = (R(-72), 0, R(-14))      # Nining's right arm holding the bag up in front of her


def clear(name, col, alpha, rough=0.08, emit=0.0):
    m = d.mat(name, col, rough, emit=emit)
    m.blend_method = "BLEND"
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


def bag(name, loc, parent=None, s=1.0, ndrops=26, seed=1):
    """A tied plastic bag of iced tea with a straw. Returns its root, body radii and the beads on it."""
    root = d.empty(name, loc)
    a, b, cc = 0.075 * s, 0.0675 * s, 0.116 * s
    x, y, z = loc
    body = d.ball(name + ".isi", 0.075 * s, loc, TEH, (1, 0.9, 1.55), root, rough=0.08, line=0.004)
    body.data.materials[0] = clear("plastik_teh", TEH, 0.62, 0.06, emit=0.08)
    rr = random.Random(seed)
    for k in range(4):                         # ice inside, upper half
        d.box(f"{name}.es{k}", (0.03 * s,) * 3, (x + rr.uniform(-0.03, 0.03) * s, y + rr.uniform(-0.025, 0.02) * s,
                                                  z + rr.uniform(0.0, 0.06) * s), (225, 240, 255), root, bevel=0.004,
              line=0.002, rot=(rr.uniform(0, 1), rr.uniform(0, 1), rr.uniform(0, 1)))
    neck = d.cyl(name + ".leher", 0.035 * s, 0.07 * s, (x, y, z + cc + 0.025 * s), (240, 240, 240), root,
                 r2=0.008 * s, line=0.003)
    neck.data.materials[0] = clear("plastik", (240, 244, 248), 0.45, 0.05)
    d.ball(name + ".simpul", 0.016 * s, (x, y, z + cc + 0.065 * s), (240, 240, 240), (1.2, 1, 0.8), root,
           line=0.003).data.materials[0] = neck.data.materials[0]
    straw = d.cyl(name + ".sedotan", 0.007 * s, 0.24 * s, (x + 0.02 * s, y - 0.01 * s, z + cc - 0.02 * s),
                  (230, 60, 60), root, rot=(R(-8), R(14), 0), verts=12, line=0.002)
    straw.data.materials[0] = d.stripe_mat("sedotan", (240, 240, 240), (225, 50, 50), 60.0, along="Z", width=0.5)
    # beads of water, mostly on the side that faces the camera
    em = d.mat("embun", AIR, rough=0.03, emit=0.3)
    drops = []
    for k in range(ndrops):
        u = rr.uniform(-math.pi + 0.15, -0.15) if k % 5 else rr.uniform(-math.pi, math.pi)
        v = rr.uniform(-0.9, 0.55)
        r_ = rr.uniform(0.006, 0.011) * s
        p = (x + (a + r_ * 0.4) * math.cos(v) * math.cos(u), y + (b + r_ * 0.4) * math.cos(v) * math.sin(u),
             z + (cc + r_ * 0.4) * math.sin(v))
        dp = d.ball(f"{name}.embun{k}", r_, p, AIR, (1, 1, 1.15), root, line=0.002, seg=12)
        dp.data.materials[0] = em
        drops.append(dp)
    if parent:
        d.keep(root, parent)
    return {"root": root, "r": (a, b, cc), "drops": drops, "loc": loc}


def bead(drops, f0, f1, seed=2):
    """The beads come out one after another between f0 and f1."""
    rr = random.Random(seed)
    for k, dp in enumerate(drops):
        full = tuple(dp.scale)
        t = f0 + int((f1 - f0) * (k / max(1, len(drops) - 1)) * rr.uniform(0.7, 1.0))
        d.key(dp, 1, scale=(0, 0, 0))
        d.key(dp, t, scale=(0, 0, 0))
        d.key(dp, t + 10, scale=full)


def drip(name, B, f0, f1, every=22, fall=0.6, seed=3, n=2):
    """Drops gather at the bottom of the bag and fall, over and over."""
    root = B["root"]
    a, b, cc = B["r"]
    x, y, z = B["loc"]
    em = d.mat("embun", AIR, rough=0.03, emit=0.3)
    rr = random.Random(seed)
    for j in range(n):
        st = (x + rr.uniform(-0.025, 0.025), y - 0.02, z - cc * 0.92)
        t = d.ball(f"{name}{j}", 0.012, st, AIR, (1, 1, 1.3), root, line=0.002, seg=12)
        t.data.materials[0] = em
        home = tuple(t.location)
        d.key(t, 1, scale=(0, 0, 0), location=home)
        f = f0 + j * every // n
        while f + every <= f1:
            d.key(t, f, scale=(0, 0, 0), location=home)
            d.key(t, f + every - 9, scale=(1, 1, 1.3), location=home)
            d.key(t, f + every - 7, scale=(0.8, 0.8, 1.6), location=(home[0], home[1], home[2] - 0.02))
            d.key(t, f + every, scale=(0.8, 0.8, 1.6), location=(home[0], home[1], home[2] - fall))
            d.key(t, f + every + 1, scale=(0, 0, 0), location=home)
            f += every


def molecule(name, loc, s=1.0, o_col=(110, 185, 245), emit=0.35, mat_o=None):
    """Water vapour as a little molecule: one blue O with two white H."""
    root = d.empty(name, loc)
    mo = mat_o or d.mat("uap_o", o_col, 0.3, emit=emit)
    mh = d.mat("uap_h", (250, 250, 255), 0.3, emit=emit)
    o = d.ball(name + ".o", 0.05 * s, loc, o_col, parent=root, line=0.003 * s, seg=16)
    o.data.materials[0] = mo
    for sg in (-1, 1):
        h = d.ball(f"{name}.h{sg}", 0.032 * s, (loc[0] + 0.045 * s * sg, loc[1], loc[2] + 0.035 * s), (250, 250, 255),
                   parent=root, line=0.003 * s, seg=12)
        h.data.materials[0] = mh
    return root


def wander(ob, rr, f0, f1, home, amp=0.08, step=12, spin=1.0):
    f = f0
    i = 0
    while f <= f1:
        p = (home[0] + rr.uniform(-amp, amp), home[1] + rr.uniform(-amp, amp), home[2] + rr.uniform(-amp, amp))
        d.key(ob, f, location=p, rotation_euler=(i * 0.4 * spin, i * 0.25 * spin, i * 0.55 * spin))
        f += step
        i += 1


def build(c):
    END = c.last
    X0 = c.halaman["tray"][0]
    c.X0 = X0
    # the kerupuk drying rack of the shared yard is not in this story
    for ob in bpy.data.objects:
        if ob.name.startswith(("tampah", "bibir_tampah", "jemur", "alas_rak", "kaki_rak")):
            ob.hide_render = True
            ob.hide_viewport = True
    _warung(c, X0)

    c.NX, c.NY, c.NF = X0 - 0.38, 0.55, 22
    c.PX, c.PY, c.PF = X0 + 0.42, 0.35, -62
    nining = d.person("Nining", dict(d.LOOK["warga_d"], shirt=(245, 196, 70), pants=(70, 90, 140)),
                      (c.NX, c.NY, 0), facing=R(c.NF))
    for part in ("kerudung", "jilbab"):
        g.recolor(f"Nining.{part}", (150, 80, 160), "kerudung_ungu")
    paijo = d.person("Paijo", dict(d.LOOK["warga_a"], shirt=(200, 64, 56), pants=(60, 60, 64)),
                     (c.PX, c.PY, 0), facing=R(c.PF))
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"nining": nining, "paijo": paijo, "mbah": mbah}

    # bag A in Nining's hand: built at the holding pose and parented to the arm
    arm = nining["arm_r"]
    arm.rotation_euler = HOLD
    hand = g.wpos(bpy.data.objects["Nining.tangan1"])
    c.A = bag("es_tangan", (hand.x, hand.y - 0.01, hand.z - 0.19), None, 1.0, 26, seed=11)
    em = d.mat("embun", AIR, rough=0.03, emit=0.3)
    c.hand_drops = []
    rr = random.Random(4)
    for k in range(7):
        a = rr.uniform(-math.pi, 0)
        p = (hand.x + math.cos(a) * 0.075, hand.y + math.sin(a) * 0.07, hand.z + rr.uniform(-0.05, 0.05))
        dp = d.ball(f"basah{k}", rr.uniform(0.006, 0.01), p, AIR, parent=c.A["root"], line=0.002, seg=12)
        dp.data.materials[0] = em
        c.hand_drops.append(dp)
    d.keep(c.A["root"], arm)
    c.A_world = g.wpos(c.A["root"])
    arm.rotation_euler = (0, 0, 0)
    # bag B standing on the counter
    c.B = bag("es_meja", (X0 - 0.95, 0.62, 0.86 + 0.116), None, 1.0, 30, seed=12)

    for P, ph in ((nining, 0.0), (paijo, 1.7), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"nining": [], "paijo": []}

    _buka(c, nining, paijo)
    _tebak(c, nining, paijo)
    _tebak2(c, nining, paijo)
    _jawab(c)
    _jawab2(c)
    _hasil(c, nining, paijo)
    g.mbah_part(c, mbah)
    _outro(c, nining, paijo, mbah)

    g.blinks(c, {"nining": (nining, 30, 97), "paijo": (paijo, 20, 83)})


def _warung(c, X0):
    """A small tea stall at the edge of the yard: counter, striped awning, a sign, bags hanging."""
    cx, cy = X0 - 1.1, 0.75
    d.box("meja_warung", (0.7, 0.45, 0.82), (cx, cy, 0.41), (150, 104, 62), bevel=0.015, line=0.006)
    d.box("papan_meja", (0.78, 0.52, 0.04), (cx, cy, 0.84), (196, 150, 96), bevel=0.01, line=0.005)
    for i in range(3):
        d.box(f"papan_depan{i}", (0.7, 0.012, 0.05), (cx, cy - 0.23, 0.2 + i * 0.22), (120, 80, 48), bevel=0.004,
              line=0.003)
    for sx in (-0.33, 0.33):
        d.cyl(f"tiang{sx}", 0.025, 2.0, (cx + sx, cy + 0.2, 1.0), (150, 115, 60), line=0.004, verts=12)
    roof = d.box("terpal", (0.98, 0.8, 0.03), (cx, cy - 0.1, 2.0), (220, 60, 50), bevel=0.005, line=0.005,
                 rot=(R(-12), 0, 0))
    d.restyle(roof, d.stripe_mat("terpal", (235, 235, 230), (215, 55, 45), 10.0, along="X", width=0.5))
    d.box("papan_nama", (0.62, 0.025, 0.2), (cx, cy - 0.52, 2.16), (40, 90, 60), bevel=0.006, line=0.005)
    cu = bpy.data.curves.new("tulisan", "FONT")
    cu.body = "ES TEH"
    cu.size, cu.extrude = 0.13, 0.006
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    ob = bpy.data.objects.new("tulisan", cu)
    bpy.context.collection.objects.link(ob)
    ob.location = (cx, cy - 0.54, 2.16)
    ob.rotation_euler = (R(90), 0, 0)
    ob.data.materials.append(d.mat("tulisan", (250, 236, 160), 0.6, emit=0.2))
    # a glass dispenser of tea and a cooler of ice
    disp = d.cyl("galon_teh", 0.1, 0.28, (cx - 0.22, cy + 0.08, 1.0), TEH, verts=32, line=0.004, bevel=0.01)
    disp.data.materials[0] = clear("galon", TEH, 0.7, 0.05, emit=0.1)
    d.cyl("tutup_galon", 0.1, 0.03, (cx - 0.22, cy + 0.08, 1.155), (60, 120, 200), verts=32, line=0.004)
    d.box("termos_es", (0.38, 0.28, 0.3), (cx - 0.55, cy - 0.35, 0.15), (60, 140, 220), bevel=0.03, line=0.006)
    d.box("tutup_termos", (0.4, 0.3, 0.05), (cx - 0.55, cy - 0.35, 0.32), (240, 240, 245), bevel=0.02, line=0.005)
    # a few bags hanging from the awning on strings
    for i, sx in enumerate((-0.28, 0.0, 0.28)):
        top = 1.86 - 0.02 * i
        d.cyl(f"tali{i}", 0.003, 0.2, (cx + sx, cy - 0.38, top), (240, 240, 240), verts=6, line=0)
        bag(f"gantung{i}", (cx + sx, cy - 0.38, top - 0.24), None, 0.85, 0, seed=20 + i)
    d.area((cx + 0.6, -1.4, 2.4), (cx + 0.6, 0.6, 1.0), energy=220, size=2.5, col=(255, 240, 220))


# --- 0 buka: the tea bag sweats, her hand gets wet, Paijo blames a leak ---------------------------
def _buka(c, nining, paijo):
    f = lambda u: c.at(0, u)
    f0 = 1
    arm = nining["arm_r"]
    d.key(arm, f0, rotation_euler=HOLD)
    d.key(arm, f(0.2), rotation_euler=(HOLD[0] - R(8), HOLD[1], HOLD[2]))       # a little lift, pleased
    d.key(arm, f(0.3), rotation_euler=HOLD)
    d.key(arm, c.at(1, 0.0) - 1, rotation_euler=HOLD)
    d.key(arm, c.at(1, 0.0), rotation_euler=(0, 0, 0))
    g.happy(nining, f(0.04), f(0.22))
    c.hold["nining"].append((f(0.04), f(0.22) + 4))
    # five minutes later: beads everywhere, a drip, a wet hand
    bead(c.A["drops"], f(0.28), f(0.5), seed=5)
    bead(c.hand_drops, f(0.42), f(0.56), seed=6)
    drip("tetes_a", c.A, f(0.45), c.at(1, 0.0) - 1, every=20, fall=0.62, seed=7)
    # she looks down at her wet hand: head down, eyes down, a "yuck" mouth
    hd = nining["head"]
    g.calm(hd, f(0.51), f(0.87))
    d.key(hd, f(0.52), rotation_euler=(0, 0, 0))
    d.key(hd, f(0.58), rotation_euler=(R(16), 0, R(10)))
    d.key(hd, f(0.8), rotation_euler=(R(16), 0, R(10)))
    d.key(hd, f(0.86), rotation_euler=(0, 0, 0))
    for pg in nining["pupils"]:
        loc = tuple(pg.location)
        d.key(pg, f(0.52), location=loc)
        d.key(pg, f(0.56), location=(loc[0] + 0.01, loc[1], loc[2] - 0.025))
        d.key(pg, f(0.82), location=(loc[0] + 0.01, loc[1], loc[2] - 0.025))
        d.key(pg, f(0.86), location=loc)
    for sg, bw in zip((-1, 1), nining["brows"]):
        d.key(bw, f(0.52), rotation_euler=(0, 0, 0))
        d.key(bw, f(0.56), rotation_euler=(0, R(20 * sg), 0))
        d.key(bw, f(0.82), rotation_euler=(0, R(20 * sg), 0))
        d.key(bw, f(0.86), rotation_euler=(0, 0, 0))
    m = nining["mouth"]
    d.key(m, f(0.54), scale=(1, 1, 1))
    d.key(m, f(0.58), scale=(1.5, 1, 0.5))
    d.key(m, f(0.82), scale=(1.5, 1, 0.5))
    d.key(m, f(0.86), scale=(1, 1, 1))
    c.hold["nining"].append((f(0.52), f(0.86)))
    # Paijo points at the bag: "it leaks!"
    ar = paijo["arm_l"]
    d.key(ar, f(0.72), rotation_euler=(0, 0, 0))
    d.key(ar, f(0.77), rotation_euler=(R(-84), 0, R(-42)))
    d.key(ar, f(0.98), rotation_euler=(R(-84), 0, R(-42)))
    d.key(ar, c.at(1, 0.06), rotation_euler=(0, 0, 0))
    al = paijo["arm_r"]                        # other hand on the hip
    d.key(al, f(0.72), rotation_euler=(0, 0, 0))
    d.key(al, f(0.77), rotation_euler=(R(-10), R(-35), R(40)))
    d.key(al, c.at(1, 0.06), rotation_euler=(0, 0, 0))
    g.frown(paijo, f(0.75), f(0.98))
    c.hold["paijo"].append((f(0.75), f(0.98) + 4))
    d.talk(paijo, f(0.76), f(0.98), c.fps, 1.1)
    # cameras: the warung, the bag in her hand, her face, Paijo pointing
    X0 = c.X0
    c.shot("warung", f0, [(f0, (X0 - 0.15, -2.7, 1.55), (X0 - 0.22, 0.6, 1.05)),
                          (f(0.28), (X0 - 0.2, -2.3, 1.45), (X0 - 0.22, 0.6, 1.0))], 24, 4.0)
    A = c.A_world
    c.shot("tetes", f(0.28), [(f(0.28), (A.x + 0.18, A.y - 0.62, A.z + 0.06), (A.x, A.y, A.z - 0.01)),
                              (f(0.52), (A.x + 0.12, A.y - 0.48, A.z + 0.04), (A.x, A.y, A.z))], 42, 2.4)
    face = (c.NX + 0.05, c.NY - 0.3, 1.38)
    c.shot("jijik", f(0.52), [(f(0.52), (c.NX + 0.5, c.NY - 2.0, 1.4), (face[0] + 0.08, face[1], 1.0)),
                              (f(0.72), (c.NX + 0.42, c.NY - 1.75, 1.38), (face[0] + 0.08, face[1], 1.0))], 32, 3.0)
    c.shot("tuduh", f(0.72), [(f(0.72), (c.PX - 0.1, -1.9, 1.5), (c.PX - 0.55, c.PY + 0.1, 1.1)),
                              (c.at(1, 0.0) - 1, (c.PX - 0.15, -1.7, 1.48), (c.PX - 0.55, c.PY + 0.1, 1.1))], 28,
           4.0)
    g.show(c.A["root"], [(c.at(1, 0.0), False), (c.at(5, 0.5), True)])


# --- 1 tebak: check for a leak with a magnifier; the tea level holds ------------------------------
def _tebak(c, nining, paijo):
    f = lambda u: c.at(1, u)
    B = c.B
    bx, by, bz = B["loc"]
    g.show(B["root"], [(f(0.0), True), (c.at(5, 0.5), False)])
    B["root"].scale = (0, 0, 0)
    d.key(B["root"], 1, scale=(0, 0, 0))
    for dp in B["drops"][:18]:               # it has been sweating on the counter since she put it down
        full = tuple(dp.scale)
        d.key(dp, 1, scale=full)
    bead(B["drops"][18:], c.at(5, 0.05), c.at(5, 0.45), seed=8)
    # magnifier sweeping round the bag
    lup = d.empty("kaca_pembesar", (bx, by - 0.14, bz))
    d.torus("lup.bingkai", 0.07, 0.009, (bx, by - 0.14, bz), (50, 40, 34), lup, rot=(R(90), 0, 0))
    lens = d.cyl("lup.kaca", 0.066, 0.004, (bx, by - 0.14, bz), (200, 230, 255), lup, rot=(R(90), 0, 0),
                 line=0, rough=0.0)
    lens.data.materials[0] = clear("kaca", (210, 235, 255), 0.18, 0.0)
    d.cyl("lup.gagang", 0.012, 0.13, (bx + 0.08, by - 0.14, bz - 0.1), (120, 70, 40), lup,
          rot=(0, R(-40), 0), line=0.003)
    path = [(0.04, (bx - 0.25, by - 0.14, bz + 0.15)), (0.12, (bx - 0.05, by - 0.14, bz + 0.07)),
            (0.22, (bx + 0.05, by - 0.14, bz - 0.04)), (0.32, (bx - 0.04, by - 0.14, bz - 0.09)),
            (0.42, (bx + 0.04, by - 0.14, bz + 0.03)), (0.5, (bx + 0.3, by - 0.14, bz + 0.2))]
    lup.scale = (0, 0, 0)
    d.key(lup, 1, scale=(0, 0, 0), location=path[0][1])
    d.key(lup, f(0.03), scale=(0, 0, 0), location=path[0][1])
    d.key(lup, f(0.04), scale=(1, 1, 1), location=path[0][1])
    for u, p in path[1:]:
        d.key(lup, f(u), location=p)
    d.key(lup, f(0.5), scale=(1, 1, 1))
    d.key(lup, f(0.51), scale=(0, 0, 0))
    # the tea level: a red line round the bag that stays put
    lvl = d.torus("garis_isi", 0.072, 0.0035, (bx, by, bz + 0.05), (230, 40, 40), rot=(0, 0, 0))
    lvl.data.materials[0] = d.mat("garis_merah", (235, 40, 40), 0.4, emit=1.2)
    lvl.scale = (1, 0.92, 1)
    g.appear(lvl, f(0.3), f(0.95))
    # a green tick: the plastic is whole
    tick = d.empty("centang", (bx + 0.02, by - 0.05, bz + 0.25))
    gm = d.mat("hijau", (60, 200, 90), 0.4, emit=0.6)
    for nm, sz, off, rot in (("pendek", (0.025, 0.02, 0.07), (-0.035, 0, -0.01), R(40)),
                             ("panjang", (0.025, 0.02, 0.14), (0.02, 0, 0.02), R(-30))):
        p = d.box(f"centang.{nm}", sz, (bx + 0.02 + off[0], by - 0.05, bz + 0.25 + off[2]), (60, 200, 90), tick,
                  bevel=0.006, line=0.004, rot=(0, rot, 0))
        p.data.materials[0] = gm
    tick.scale = (0, 0, 0)
    d.key(tick, 1, scale=(0, 0, 0))
    d.key(tick, f(0.55), scale=(0, 0, 0))
    d.key(tick, f(0.6), scale=(1.3, 1.3, 1.3))
    d.key(tick, f(0.64), scale=(1, 1, 1))
    d.key(tick, f(1.0) + 2, scale=(1, 1, 1))
    d.key(tick, f(1.0) + 3, scale=(0, 0, 0))
    # in the two-shot: Paijo talks then scratches his head; Nining shakes hers
    d.talk(paijo, f(0.02), f(0.3), c.fps, 1.0)
    g.scratch_head(paijo, f(0.6), f(1.0))
    g.shake_head(nining, f(0.64), f(0.9))
    c.shot("periksa", f(0.0), [(f(0.0), (bx + 0.06, by - 0.6, bz + 0.1), (bx, by, bz)),
                               (f(0.55), (bx + 0.02, by - 0.5, bz + 0.08), (bx, by, bz + 0.02))], 40, 2.2)
    X0 = c.X0
    c.shot("utuh", f(0.55), [(f(0.55), (X0 - 0.2, -2.6, 1.4), (X0 - 0.22, 0.6, 1.0)),
                             (f(1.0), (X0 - 0.2, -2.4, 1.38), (X0 - 0.22, 0.6, 1.0))], 24, 4.0)


# --- 2 tebak2: the bag gets a face and sweats in the sun; then the face pops ----------------------
def _tebak2(c, nining, paijo):
    f = lambda u: c.at(2, u)
    B = c.B
    bx, by, bz = B["loc"]
    a, b, cc = B["r"]
    face = d.empty("wajah_es", (bx, by, bz))
    yf = by - b - 0.004
    eyes = []
    for sg in (-1, 1):
        w = d.ball(f"wajah.mata{sg}", 0.019, (bx + 0.028 * sg, yf, bz + 0.05), (252, 252, 250), (1, 0.6, 1.1), face,
                   line=0.003, rough=0.2)
        p = d.ball(f"wajah.pupil{sg}", 0.009, (bx + 0.028 * sg, yf - 0.01, bz + 0.045), (20, 16, 14), (1, 0.5, 1),
                   face, line=0, rough=0.1)
        eyes.append((w, p))
    mouth = d.ball("wajah.mulut", 0.016, (bx, yf, bz + 0.005), (90, 30, 34), (1.2, 0.4, 1.0), face, line=0.003)
    tongue = d.ball("wajah.lidah", 0.008, (bx, yf - 0.004, bz - 0.004), (230, 100, 110), (1.2, 0.5, 0.8), face,
                    line=0)
    # big cartoon sweat drops from the top of the bag
    sm = d.mat("keringat_es", (150, 210, 255), 0.05, emit=0.4)
    sweat = []
    for k, (sx, sz) in enumerate(((-0.05, 0.08), (0.055, 0.075), (-0.03, 0.095), (0.04, 0.1))):
        t = d.ball(f"wajah.keringat{k}", 0.009, (bx + sx, yf - 0.006, bz + sz), (150, 210, 255), (0.9, 0.7, 1.3),
                   face, line=0.002, seg=12)
        t.data.materials[0] = sm
        sweat.append(t)
    # a cartoon sun with rays, behind and above
    sun = d.empty("matahari_kartun", (bx + 0.2, by + 0.35, bz + 0.22))
    sb = d.ball("matahari.bola", 0.07, (bx + 0.2, by + 0.35, bz + 0.22), (255, 200, 60), parent=sun, line=0.004)
    sb.data.materials[0] = d.mat("matahari", (255, 196, 50), 0.4, emit=2.0)
    for k in range(10):
        an = k * 2 * math.pi / 10
        ray = d.cyl(f"matahari.sinar{k}", 0.014, 0.05, (bx + 0.2 + math.cos(an) * 0.1, by + 0.35,
                                                       bz + 0.22 + math.sin(an) * 0.1),
                    (255, 170, 40), sun, r2=0.001, rot=(0, R(90) - an, 0), verts=12, line=0.003)
        ray.data.materials[0] = d.mat("sinar", (255, 170, 40), 0.4, emit=1.5)
    # timing
    on, pop = f(0.06), f(0.56)
    for ob in (face, sun):
        ob.scale = (0, 0, 0)
        d.key(ob, 1, scale=(0, 0, 0))
        d.key(ob, on - 1, scale=(0, 0, 0))
        d.key(ob, on + 3, scale=(1.15, 1.15, 1.15))
        d.key(ob, on + 6, scale=(1, 1, 1))
        d.key(ob, pop, scale=(1, 1, 1))
    d.key(face, pop + 2, scale=(1.3, 1.3, 1.3))
    d.key(face, pop + 3, scale=(0, 0, 0))
    d.key(sun, pop + 3, scale=(0, 0, 0))
    for k in range(int((pop - on) / 8)):     # the sun throbs, the rays turn
        fr = on + 6 + k * 8
        d.key(sun, fr, rotation_euler=(0, R(-k * 9), 0), scale=(1.08, 1.08, 1.08) if k % 2 else (1, 1, 1))
    for w, p in eyes:                         # droopy, tired eyes
        d.key(w, on, scale=(1, 0.6, 0.75))
        d.key(p, on, location=tuple(p.location))
    f_ = on + 6
    i = 0
    while f_ < pop - 4:                       # panting
        d.key(mouth, f_, scale=(1.2, 0.4, 1.4 if i % 2 else 0.8))
        d.key(tongue, f_, location=(tongue.location[0], tongue.location[1], tongue.location[2] - (0.006 if i % 2 else 0)))
        f_ += 5
        i += 1
    for k, t in enumerate(sweat):
        home = tuple(t.location)
        full = tuple(t.scale)
        d.key(t, 1, scale=(0, 0, 0), location=home)
        fr = on + 8 + k * 7
        while fr + 18 < pop:
            d.key(t, fr, scale=(0, 0, 0), location=home)
            d.key(t, fr + 3, scale=full, location=home)
            d.key(t, fr + 16, scale=full, location=(home[0], home[1], home[2] - 0.09))
            d.key(t, fr + 17, scale=(0, 0, 0), location=home)
            fr += 20
    # the face goes poof: a ring of puffs
    pm = d.mat("asap", (245, 245, 250), 0.6, emit=0.3)
    for k in range(7):
        an = k * 2 * math.pi / 7
        p0 = (bx, yf - 0.02, bz + 0.04)
        p1 = (bx + math.cos(an) * 0.09, yf - 0.03, bz + 0.04 + math.sin(an) * 0.09)
        pf = d.ball(f"poof{k}", 0.02, p0, (245, 245, 250), line=0.003, seg=12)
        pf.data.materials[0] = pm
        d.key(pf, 1, scale=(0, 0, 0), location=p0)
        d.key(pf, pop, scale=(0, 0, 0), location=p0)
        d.key(pf, pop + 3, scale=(1, 1, 1), location=p1)
        d.key(pf, pop + 9, scale=(1.4, 1.4, 1.4), location=(p1[0] * 1.0, p1[1], p1[2] + 0.02))
        d.key(pf, pop + 12, scale=(0, 0, 0), location=p1)
    # two-shot: Nining laughs, Paijo rubs his neck, a bit embarrassed
    g.happy(nining, f(0.64), f(0.95))
    c.hold["nining"].append((f(0.64), f(0.95) + 4))
    al = nining["arm_l"]
    d.key(al, f(0.62), rotation_euler=(0, 0, 0))
    d.key(al, f(0.68), rotation_euler=(R(-95), 0, R(30)))   # hand over her mouth
    d.key(al, f(0.92), rotation_euler=(R(-95), 0, R(30)))
    d.key(al, f(0.98), rotation_euler=(0, 0, 0))
    hd = nining["head"]
    g.calm(hd, f(0.65), f(0.91))
    for i, u in enumerate((0.66, 0.7, 0.74, 0.78, 0.82)):
        d.key(hd, f(u), rotation_euler=(R(-6 if i % 2 else 4), 0, R(-8)))
    d.key(hd, f(0.9), rotation_euler=(0, 0, 0))
    g.scratch_head(paijo, f(0.66), f(1.0), arm="arm_l")
    g.frown(paijo, f(0.0), f(0.5))
    c.hold["paijo"].append((f(0.0), f(0.5) + 4))
    d.talk(paijo, f(0.02), f(0.4), c.fps, 1.0)
    c.shot("keringat", f(0.0), [(f(0.0), (bx - 0.02, by - 0.62, bz + 0.12), (bx + 0.05, by + 0.05, bz + 0.07)),
                                (f(0.6), (bx + 0.0, by - 0.5, bz + 0.1), (bx + 0.05, by + 0.05, bz + 0.06))], 36,
           2.2)
    g.show(nining["root"], [(f(0.0), False), (f(0.6), True)])   # she stands right beside this close-up
    X0 = c.X0
    c.shot("lucu", f(0.6), [(f(0.6), (X0 - 0.05, -2.2, 1.45), (X0 - 0.05, 0.5, 1.1)),
                            (f(1.0), (X0 - 0.05, -2.0, 1.42), (X0 - 0.05, 0.5, 1.1))], 26, 4.0)


# --- 3 jawab: vapour in the air, thick over a seaside village ------------------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    rr = random.Random(31)
    mols = []
    for k in range(40):
        home = (x0 + rr.uniform(-1.1, 1.1), y0 + rr.uniform(-0.5, 0.9), z0 + rr.uniform(-0.1, 1.05))
        mols.append((molecule(f"uap{k}", home, rr.uniform(0.8, 1.1)), home))
    for k, (m, home) in enumerate(mols):
        t = f(0.1) + int(k * (f(0.38) - f(0.1)) / len(mols))
        m.scale = (0, 0, 0)
        d.key(m, 1, scale=(0, 0, 0))
        d.key(m, t, scale=(0, 0, 0))
        d.key(m, t + 4, scale=(1.25, 1.25, 1.25))
        d.key(m, t + 7, scale=(1, 1, 1))
        wander(m, rr, f(0.0) - 6, f(1.0) + 8, home, 0.06, 14)
    # the seaside village under it, a little diorama on the table
    zt = z0 - 0.37
    sea = d.cyl("laut", 0.95, 0.04, (x0 + 0.25, y0 + 0.35, zt + 0.02), (50, 140, 210), verts=64, line=0.006,
                rough=0.15)
    sea.data.materials[0] = d.mat("laut", (50, 140, 210), 0.12, emit=0.15)
    for k in range(3):
        w = d.torus(f"ombak{k}", 0.25, 0.008, (x0 + 0.35, y0 + 0.35, zt + 0.045), (200, 235, 255))
        w.data.materials[0] = d.mat("ombak", (220, 240, 255), 0.3, emit=0.6)
        t0 = f(0.45) + k * 12
        d.key(w, 1, scale=(0.2, 0.2, 1))
        fr = t0
        while fr < f(1.0) + 8:
            d.key(w, fr, scale=(0.2, 0.2, 1))
            d.key(w, fr + 35, scale=(3.0, 3.0, 1))
            d.key(w, fr + 36, scale=(0.2, 0.2, 1))
            fr += 36
    d.cyl("pasir", 0.55, 0.05, (x0 - 0.85, y0 + 0.35, zt + 0.025), (236, 210, 150), verts=48, line=0.005)
    # a stilt house and a palm
    hx, hy = x0 - 0.95, y0 + 0.45
    for sx in (-0.1, 0.1):
        d.cyl(f"tiang_rumah{sx}", 0.012, 0.12, (hx + sx, hy, zt + 0.11), (120, 80, 50), verts=8, line=0.003)
    d.box("rumah_kecil", (0.28, 0.22, 0.16), (hx, hy, zt + 0.25), (230, 200, 150), bevel=0.008, line=0.004)
    d.box("atap_kecil", (0.32, 0.26, 0.04), (hx, hy, zt + 0.35), (190, 80, 60), bevel=0.008, line=0.004,
          rot=(R(8), 0, 0))
    d.cyl("batang_kelapa", 0.02, 0.5, (hx + 0.28, hy - 0.12, zt + 0.3), (150, 110, 70), verts=10, line=0.004,
          rot=(0, R(10), 0))
    for k in range(6):
        an = k * 2 * math.pi / 6
        d.ball(f"daun_kelapa{k}", 0.13, (hx + 0.33 + math.cos(an) * 0.1, hy - 0.12 + math.sin(an) * 0.1, zt + 0.56),
               (70, 160, 80), (1.4, 0.35, 0.12), line=0.004, rot=(0, R(25), an))
    # more vapour rising from the sea
    for k in range(18):
        st = (x0 + 0.25 + rr.uniform(-0.7, 0.7), y0 + 0.35 + rr.uniform(-0.4, 0.4), zt + 0.06)
        top = (st[0] + rr.uniform(-0.2, 0.2), st[1] + rr.uniform(-0.2, 0.1), zt + rr.uniform(0.6, 1.2))
        m = molecule(f"naik{k}", st, 0.8)
        t = f(0.5) + int(k * (f(0.85) - f(0.5)) / 18)
        m.scale = (0, 0, 0)
        d.key(m, 1, scale=(0, 0, 0), location=st)
        d.key(m, t, scale=(0, 0, 0), location=st)
        d.key(m, t + 5, scale=(1, 1, 1), location=(st[0], st[1], st[2] + 0.06))
        d.key(m, t + 60, scale=(1, 1, 1), location=top, rotation_euler=(R(90), R(40), R(120)))
        wander(m, rr, t + 66, f(1.0) + 8, top, 0.04, 14)
    d.area((x0, y0 - 1.6, 1.6), (x0, y0, 0.2), energy=80, size=2.0, col=(200, 225, 255))
    c.shot("udara", f(0.0) - 6, [(f(0.0) - 6, (x0 + 0.15, y0 - 1.3, 0.72), (x0, y0 + 0.3, 0.6)),
                                 (f(0.46), (x0 + 0.05, y0 - 0.95, 0.68), (x0, y0 + 0.3, 0.6))], 28, 3.0)
    c.shot("laut", f(0.46), [(f(0.46), (x0 + 0.5, y0 - 2.3, 0.9), (x0 - 0.1, y0 + 0.35, 0.05)),
                             (f(1.0) + 6, (x0 + 0.3, y0 - 2.7, 1.05), (x0 - 0.1, y0 + 0.35, 0.15))], 30, 4.0)


# --- 4 jawab2: vapour meets the cold plastic and turns into droplets -------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    x1 = x0 + 4.0
    RW = 1.6
    wall = d.cyl("plastik_besar", RW, 6.0, (x1, y0 + RW, 0.4), TEH, verts=96, line=0.0)
    wall.data.materials[0] = clear("plastik_besar", (215, 120, 45), 0.88, 0.4, emit=0.12)
    rr = random.Random(41)
    # a glowing snowflake says "cold"
    snow = d.empty("salju", (x1 - 0.3, y0 - 0.25, 0.95))
    sm_ = d.mat("salju", (200, 230, 255), 0.3, emit=1.6)
    for k in range(3):
        arm_ = d.box(f"salju.lengan{k}", (0.02, 0.02, 0.3), (x1 - 0.3, y0 - 0.25, 0.95), (200, 230, 255), snow,
                     bevel=0.006, line=0.003, rot=(0, R(60 * k), 0))
        arm_.data.materials[0] = sm_
        for sg in (-1, 1):
            for side in (-1, 1):
                an = R(60 * k)
                cx_, cz_ = math.sin(an) * 0.1 * sg, math.cos(an) * 0.1 * sg
                tw = d.box(f"salju.ranting{k}{sg}{side}", (0.014, 0.014, 0.07),
                           (x1 - 0.3 + cx_ + math.cos(an) * 0.025 * side, y0 - 0.25, 0.95 + cz_ - math.sin(an) * 0.025 * side),
                           (200, 230, 255), snow, bevel=0.004, line=0.002, rot=(0, an + R(40 * side * sg), 0))
                tw.data.materials[0] = sm_
    d.key(snow, f(0.0) - 6, rotation_euler=(0, 0, 0))
    d.key(snow, f(1.0) + 6, rotation_euler=(0, R(90), 0))
    em = clear("embun_besar", (190, 225, 255), 0.7, 0.02, emit=0.6)

    def surface(dx, z):
        return (x1 + dx, y0 + RW - math.sqrt(RW * RW - dx * dx) - 0.02, z)

    drops = []
    for k in range(16):
        dx, z = rr.uniform(-0.75, 0.75), rr.uniform(-0.05, 0.95)
        p = surface(dx, z)
        st = (p[0] + rr.uniform(-0.3, 0.3), y0 - rr.uniform(0.6, 1.1), p[2] + rr.uniform(-0.3, 0.3))
        m = molecule(f"dekat{k}", st, 1.3)
        arrive = f(0.12) + int(k * (f(0.6) - f(0.12)) / 16)
        m.scale = (0, 0, 0)
        d.key(m, 1, scale=(0, 0, 0), location=st)
        d.key(m, f(0.0) - 6, scale=(1, 1, 1), location=st)
        mid = ((st[0] + p[0]) / 2 + rr.uniform(-0.1, 0.1), (st[1] + p[1]) / 2, (st[2] + p[2]) / 2 + 0.05)
        d.key(m, (f(0.0) - 6 + arrive) // 2, location=mid, rotation_euler=(R(200), R(140), R(260)))
        d.key(m, arrive - 6, location=(p[0], p[1] - 0.06, p[2]), rotation_euler=(R(230), R(160), R(290)))
        d.key(m, arrive, scale=(1, 1, 1), location=(p[0], p[1] - 0.03, p[2]), rotation_euler=(R(235), R(162), R(292)))
        d.key(m, arrive + 4, scale=(0, 0, 0), location=p)
        dp = d.ball(f"titik{k}", 0.06, p, AIR, (1, 0.6, 1.15), line=0.004, seg=24)
        dp.data.materials[0] = em
        dp.scale = (0, 0, 0)
        d.key(dp, 1, scale=(0, 0, 0))
        d.key(dp, arrive + 1, scale=(0, 0, 0))
        d.key(dp, arrive + 8, scale=(1, 0.6, 1.1))
        d.key(dp, f(0.82), scale=(1.5, 0.75, 1.6))
        drops.append((dp, p))
    # the two biggest run down the plastic at the end
    for dp, p in sorted(drops, key=lambda t: -t[1][2])[:3]:
        d.key(dp, f(0.84), location=p)
        d.key(dp, f(1.0) + 6, location=(p[0], p[1], p[2] - 0.7), scale=(1.4, 0.7, 2.0))
    # a frosty glint near the plastic
    sm = d.mat("kilau_dingin", (230, 245, 255), 0.2, emit=3.0)
    for k in range(10):
        p = surface(rr.uniform(-0.8, 0.8), rr.uniform(-0.1, 1.0))
        s = d.ball(f"kilau_es{k}", 0.012, (p[0], p[1] - 0.02, p[2]), (230, 245, 255), line=0, seg=8)
        s.data.materials[0] = sm
        s.scale = (0, 0, 0)
        d.key(s, 1, scale=(0, 0, 0))
        fr = f(0.0) + k * 9
        while fr < f(1.0):
            d.key(s, fr, scale=(0, 0, 0))
            d.key(s, fr + 4, scale=(1, 1, 1))
            d.key(s, fr + 8, scale=(0, 0, 0))
            fr += 40
    d.area((x1 - 0.8, y0 - 1.8, 1.5), (x1, y0, 0.4), energy=160, size=1.8, col=(195, 222, 255))
    d.area((x1 + 1.3, y0 - 0.9, 0.3), (x1, y0, 0.4), energy=60, size=1.0, col=(255, 220, 190))
    c.shot("embun", f(0.0) - 6, [(f(0.0) - 6, (x1 + 0.15, y0 - 2.0, 0.55), (x1, y0 + 0.1, 0.45)),
                                 (f(0.6), (x1 + 0.05, y0 - 1.6, 0.5), (x1, y0 + 0.1, 0.45)),
                                 (f(1.0) + 6, (x1 - 0.05, y0 - 1.45, 0.4), (x1, y0 + 0.1, 0.35))], 35, 4.0)


# --- 5 hasil: vapour streams into the bag; she holds it again, dripping; Paijo gapes -------------
def _hasil(c, nining, paijo):
    f = lambda u: c.at(5, u)
    B = c.B
    bx, by, bz = B["loc"]
    a, b, cc = B["r"]
    rr = random.Random(51)
    for k in range(22):
        an = rr.uniform(-math.pi + 0.3, -0.3)
        v = rr.uniform(-0.7, 0.6)
        p = (bx + a * math.cos(v) * math.cos(an), by + b * math.cos(v) * math.sin(an), bz + cc * math.sin(v))
        st = (p[0] + math.cos(an) * 0.3 + rr.uniform(-0.05, 0.05), p[1] + math.sin(an) * 0.3,
              p[2] + rr.uniform(-0.1, 0.1))
        m = molecule(f"masuk{k}", st, 0.22)
        t = f(0.02) + int(k * (f(0.42) - f(0.02)) / 22)
        m.scale = (0, 0, 0)
        d.key(m, 1, scale=(0, 0, 0), location=st)
        d.key(m, t, scale=(0, 0, 0), location=st)
        d.key(m, t + 3, scale=(1, 1, 1), location=st)
        d.key(m, t + 16, scale=(1, 1, 1), location=p, rotation_euler=(R(120), R(80), R(200)))
        d.key(m, t + 18, scale=(0, 0, 0), location=p)
    # back in her hand, wetter than before
    arm = nining["arm_r"]
    d.key(arm, f(0.5) - 1, rotation_euler=(0, 0, 0))
    d.key(arm, f(0.5), rotation_euler=HOLD)
    d.key(arm, c.last, rotation_euler=HOLD)
    drip("tetes_b", c.A, f(0.5), c.last, every=14, fall=0.62, seed=9, n=3)
    for sg, bw in zip((-1, 1), nining["brows"]):
        d.key(bw, f(0.52), rotation_euler=(0, 0, 0))
        d.key(bw, f(0.56), rotation_euler=(0, R(18 * sg), 0))
        d.key(bw, f(0.74), rotation_euler=(0, R(18 * sg), 0))
        d.key(bw, f(0.78), rotation_euler=(0, 0, 0))
    g.happy(nining, f(0.78), f(1.0))
    c.hold["nining"].append((f(0.52), f(1.0) + 4))
    al = nining["arm_l"]                       # she shakes the water off her other hand
    d.key(al, f(0.55), rotation_euler=(0, 0, 0))
    for i, u in enumerate((0.6, 0.63, 0.66, 0.69, 0.72)):
        d.key(al, f(u), rotation_euler=(R(-60), 0, R(20 if i % 2 else -10)))
    d.key(al, f(0.78), rotation_euler=(0, 0, 0))
    g.surprise(paijo, f(0.62), f(0.66), hold_to=f(0.95), back=f(1.0) + 6)
    c.hold["paijo"].append((f(0.62), f(1.0) + 6))
    c.shot("dari_udara", f(0.0), [(f(0.0), (bx + 0.1, by - 0.7, bz + 0.12), (bx, by, bz)),
                                  (f(0.5), (bx + 0.03, by - 0.52, bz + 0.08), (bx, by, bz))], 38, 2.4)
    X0 = c.X0
    c.shot("basah_lagi", f(0.5), [(f(0.5), (X0 - 0.05, -2.2, 1.45), (X0 - 0.05, 0.5, 1.05)),
                                  (f(1.0) + 6, (X0 - 0.05, -2.0, 1.42), (X0 - 0.05, 0.5, 1.05))], 26, 4.0)


# --- outro ---------------------------------------------------------------------------------------
def _outro(c, nining, paijo, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    d.key(nining["root"], f(0.45), rotation_euler=(0, 0, R(c.NF)))
    d.key(nining["root"], f(0.52), rotation_euler=(0, 0, R(6)))
    d.key(paijo["root"], f(0.45), rotation_euler=(0, 0, R(c.PF)), location=(c.PX, c.PY, 0))
    d.key(paijo["root"], f(0.52), rotation_euler=(0, 0, R(-14)), location=(c.PX, c.PY + 0.1, 0))
    g.wave(c, nining, "nining", f(0.52), c.last, arm="arm_l")
    g.wave(c, paijo, "paijo", f(0.52), c.last, arm="arm_r")
    X0 = c.X0
    c.shot("akhir", f(0.52), [(f(0.52), (X0 - 0.05, -2.6, 1.5), (X0 - 0.05, 0.5, 1.1)),
                              (f(1.0) + 12, (X0 - 0.05, -2.3, 1.48), (X0 - 0.05, 0.5, 1.1))], 26, 4.0)


def after_smooth(c):
    g.after_smooth(c)
