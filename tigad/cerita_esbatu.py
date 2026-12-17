"""Choreography for "Kenapa es batu mengapung di air?" (story id es-batu-mengapung).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  the kitchen bench: Budi drops ice into a big glass of red syrup; the ice floats; ice is water, isn't it?
    1  "air bubbles inside?": a close look at a cloudy cube full of bubbles; then a clear cube floats too
    2  "the ice wants to get warm?": a cube shivers with a face; ice can't feel cold
    3  the lab: water molecules jostle close together; they freeze into hexagon rings with an empty middle
    4  the same molecules as water and as ice, side by side: ice takes more room; a block floats in a tank
    5  the kitchen: a bottle frozen full bulges and cracks; Ani: don't fill it to the top
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Budi and Ani wave
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import dunia as d
import gerak as g
import pustaka as pk

R = math.radians
BX, BY, BF = 0.0, 1.35, 0.0           # Budi behind the bench
AX, AY, AF = 0.95, 0.3, R(-62)         # Ani in front, to the right
TOP = 0.55
R_BOWL = (R(-50), 0, R(30))
R_GLASS = (R(-56), 0, R(-4))
L_GLASS = (R(-56), 0, R(14))
ES = (200, 232, 250)
SIRUP = (226, 40, 60)


def front(a):
    return Vector((math.sin(a), -math.cos(a), 0))


def hand_point(P, name, arm, rot):
    side = "-1" if arm == "arm_l" else "1"
    P[arm].rotation_euler = rot
    bpy.context.view_layer.update()
    return g.wpos(bpy.data.objects[f"{name}.tangan{side}"]).copy()


def rest(P, arm):
    P[arm].rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()


def es(name, loc, s=0.042, bubbles=0, seed=1, parent=None):
    """An ice cube: a pale see-through block, with tiny white bubbles inside if asked."""
    # opaque: see-through ice vanished inside the see-through drink and tank (Eevee, 17 Dec 2026), so it is a
    # solid pale cube with a dark outline, floating a little high, as a cartoon would draw it
    m = d.mat("es_batu", ES, 0.05, emit=0.35)
    ob = d.box(name, (s, s, s), loc, ES, None, bevel=s * 0.18, line=0.0035)
    ob.data.materials[0] = m
    # d.box applies the location into the mesh (origin at the world origin), so a keyed location moved the
    # cube twice as far, out of the glass and out of frame: put the origin back at the cube's centre
    ob.data.transform(Matrix.Translation(-Vector(loc)))
    ob.location = loc
    rr = random.Random(seed)
    bm = d.mat("gelembung", (255, 255, 255), 0.3, emit=0.4)
    for k in range(bubbles):
        b = d.ball(f"{name}.gelembung{k}", s * rr.uniform(0.08, 0.14),
                   (loc[0] + rr.uniform(-0.3, 0.3) * s, loc[1] + rr.uniform(-0.3, 0.3) * s,
                    loc[2] + rr.uniform(-0.3, 0.3) * s), (255, 255, 255), parent=ob, line=0, seg=8)
        b.data.materials[0] = bm
    if parent:
        d.keep(ob, parent)
    return ob


def gelas(name, loc, r=0.07, h=0.2, fill=0.78, col=SIRUP):
    """A big clear glass with a drink in it; returns (root, surface z)."""
    root = d.empty(name, loc)
    g_ = d.cyl(f"{name}.kaca", r, h, (loc[0], loc[1], loc[2] + h / 2), (230, 240, 250), root, verts=40,
               line=0.003, r2=r * 0.86)
    g_.data.materials[0] = pk.clear("kaca_gelas", (230, 240, 250), 0.18, 0.03)
    hl = h * fill
    liq = d.cyl(f"{name}.isi", r * 0.92, hl, (loc[0], loc[1], loc[2] + 0.006 + hl / 2), col, root, verts=40,
                line=0, r2=r * 0.92 * (1 - 0.14 * fill))
    liq.data.materials[0] = pk.clear(f"{name}.isi_m", col, 0.55, 0.05, emit=0.2)
    return root, loc[2] + 0.006 + hl


def molekul(name, loc, s=1.0, parent=None):
    """A water molecule: a red oxygen and two white hydrogens."""
    root = d.empty(name, loc, parent)
    d.ball(f"{name}.O", 0.05 * s, loc, (230, 70, 60), parent=root, line=0.004, seg=20)
    for k, a in enumerate((R(-52), R(52))):
        d.ball(f"{name}.H{k}", 0.03 * s, (loc[0] + math.sin(a) * 0.06 * s, loc[1] - 0.005, loc[2] - math.cos(a) * 0.06 * s),
               (245, 245, 250), parent=root, line=0.003, seg=16)
    return root


def build(c):
    END = c.last
    for ob in bpy.data.objects:            # no kerupuk and no stove in this story
        if ob.name.startswith(("toples_kerupuk", "mentah", "bakul", "matang", "kompor", "tungku", "dudukan",
                               "api", "wajan", "pegangan", "minyak")):
            ob.hide_render = True
            ob.hide_viewport = True
    budi = d.person("Budi", dict(d.LOOK["warga_b"], shirt=(80, 170, 120), pants=(60, 64, 90)), (BX, BY, 0),
                    facing=BF)
    ani = d.person("Ani", dict(d.LOOK["warga_c"], shirt=(250, 170, 60), pants=(150, 80, 110)), (AX, AY, 0),
                   facing=AF)
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"budi": budi, "ani": ani, "mbah": mbah}
    for P, ph in ((budi, 0.0), (ani, 1.3), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"budi": [], "ani": []}
    # props under his hands
    hb = hand_point(budi, "Budi", "arm_r", R_BOWL)
    hg = hand_point(budi, "Budi", "arm_r", R_GLASS)
    rest(budi, "arm_r")
    hl = hand_point(budi, "Budi", "arm_l", L_GLASS)
    rest(budi, "arm_l")
    c.hb, c.hg, c.hl = hb, hg, hl
    bx, by = hb.x + 0.02, min(1.05, max(0.72, hb.y))
    d.cyl("mangkuk_es", 0.1, 0.07, (bx, by, TOP + 0.035), (90, 150, 210), r2=0.13, bevel=0.01, line=0.004)
    rr = random.Random(2)
    for k in range(7):
        es(f"es_mangkuk{k}", (bx + rr.uniform(-0.06, 0.06), by + rr.uniform(-0.05, 0.05), TOP + 0.085 + 0.01 * (k % 2)),
           s=0.034, bubbles=4, seed=k)
    gx, gy = hg.x, min(1.05, max(0.72, hg.y))
    c.g1, c.surf1 = gelas("gelas1", (gx, gy, TOP))
    c.gxy = (gx, gy)
    g2x, g2y = hl.x, min(1.05, max(0.72, hl.y))
    c.g2, c.surf2 = gelas("gelas2", (g2x, g2y, TOP), r=0.06, h=0.17, col=(170, 210, 240))
    c.g2xy = (g2x, g2y)
    d.box("teko_sirup", (0.09, 0.09, 0.22), (gx - 0.42, gy + 0.12, TOP + 0.11), (226, 40, 60), bevel=0.03,
          line=0.004)
    d.box("teko_sirup.tutup", (0.06, 0.06, 0.04), (gx - 0.42, gy + 0.12, TOP + 0.24), (250, 250, 250), bevel=0.01,
          line=0.003)
    _lab_build(c)
    _buka(c, budi, ani)
    _tebak(c, budi, ani)
    _tebak2(c, budi, ani)
    _jawab(c)
    _jawab2(c)
    _hasil(c, budi, ani)
    g.mbah_part(c, mbah)
    _outro(c, budi, ani, mbah)
    g.blinks(c, {"budi": (budi, 30, 93), "ani": (ani, 18, 81)})


# --- 0 buka: ice in, ice floats --------------------------------------------------------------------------
def _drop(c, P, name, arm, pose, t0, src, dst, sink, float_z, seed, bubbles=4, last=None):
    """The hand goes to src, a cube shows in it, the hand moves over the glass, lets go; the cube falls in,
    dips, comes up and floats (bobbing) until `last`. Returns the floating cube."""
    a = P[arm]
    d.key(a, t0, rotation_euler=(0, 0, 0))
    if src is not None:
        d.key(a, t0 + 6, rotation_euler=R_BOWL)
        d.key(a, t0 + 9, rotation_euler=R_BOWL)
        t1 = t0 + 16
    else:
        t1 = t0 + 7
    d.key(a, t1, rotation_euler=pose)
    d.key(a, t1 + 5, rotation_euler=pose)
    d.key(a, t1 + 12, rotation_euler=(0, 0, 0))
    side = "-1" if arm == "arm_l" else "1"
    who = c.who[id(P)]
    P[arm].rotation_euler = pose
    bpy.context.view_layer.update()
    hp = g.wpos(bpy.data.objects[f"{who}.tangan{side}"]).copy()
    rest(P, arm)
    held = es(f"{name}.dipegang", (hp.x, hp.y, hp.z - 0.05), bubbles=bubbles, seed=seed)
    P[arm].rotation_euler = pose
    bpy.context.view_layer.update()
    d.keep(held, P[arm])
    rest(P, arm)
    g.show(held, [(1, False), ((t0 + 8) if src is not None else t0, True), (t1 + 4, False)])
    cube = es(name, (hp.x, hp.y, hp.z - 0.05), bubbles=bubbles, seed=seed)
    st = Vector((hp.x, hp.y, hp.z - 0.05))
    fin = Vector((dst[0], dst[1], float_z))
    g.show(cube, [(1, False), (t1 + 4, True)] + ([(last, False)] if last else []))
    d.key(cube, t1 + 4, location=tuple(st), rotation_euler=(0, 0, 0))
    d.key(cube, t1 + 9, location=(fin.x, fin.y, sink), rotation_euler=(R(14), R(-10), R(20)))
    d.key(cube, t1 + 15, location=(fin.x, fin.y, float_z + 0.012), rotation_euler=(R(-6), R(4), R(26)))
    d.key(cube, t1 + 20, location=tuple(fin), rotation_euler=(0, 0, R(24)))
    rrb = random.Random(seed)
    f = t1 + 26
    stop = last or c.last
    while f < stop:
        d.key(cube, f, location=(fin.x, fin.y, float_z + rrb.uniform(-0.004, 0.004)),
              rotation_euler=(R(rrb.uniform(-4, 4)), R(rrb.uniform(-4, 4)), R(24)))
        f += 14
    return cube, t1 + 9


def _buka(c, budi, ani):
    f = lambda u: c.at(0, u)
    c.who = {id(budi): "Budi", id(ani): "Ani"}
    gx, gy = c.gxy
    s1 = c.surf1
    fz = s1 + 0.004
    c.cubes = []
    for k, (u, off) in enumerate(((0.04, (-0.026, 0.006)), (0.2, (0.026, 0.014)), (0.36, (0.002, -0.026)))):
        cube, splash = _drop(c, budi, f"es{k}", "arm_r", R_GLASS, f(u), True, (gx + off[0], gy + off[1]),
                             TOP + 0.06, fz, seed=10 + k, last=c.at(5, 0.0) - 8)
        c.cubes.append(cube)
        pk.pop_text(f"plung{k}", "plung!", (gx + 0.09, gy - 0.08, s1 + 0.1), 0.03, (110, 170, 240), splash,
                    splash + 16, cam=(gx + 0.05, gy - 0.48, TOP + 0.5), emit=0.9)
    camg = (gx + 0.05, gy - 0.48, TOP + 0.5)
    pk.pop_text("ngapung", "kok NGAPUNG?", (BX + 0.2, BY - 0.35, 1.95), 0.085, (240, 120, 60), f(0.58), f(0.71),
                cam=(BX + 0.1, BY - 1.75, 1.6), emit=0.9)
    g.scratch_head(budi, f(0.6), f(0.96))
    d.talk(budi, f(0.62), f(0.96), c.fps, 1.0)
    pk.pop_text("beku", "es = air BEKU", (BX, BY - 0.35, 1.95), 0.09, (30, 90, 200), f(0.72), f(1.0) + 4,
                cam=(BX + 0.1, BY - 1.75, 1.6), emit=0.3)
    c.shot("tuang", 1, [(1, (0.15, -2.9, 1.5), (0.1, 0.6, 1.1)),
                        (f(0.18), (0.15, -2.6, 1.5), (0.1, 0.6, 1.1))], 28, 4.0)
    c.shot("gelas", f(0.18), [(f(0.18), camg, (gx, gy, s1 - 0.03)),
                              (f(0.58), (gx + 0.04, gy - 0.42, TOP + 0.47), (gx, gy, s1 - 0.03))], 32, 2.8)
    c.shot("heran", f(0.58), [(f(0.58), (BX + 0.1, BY - 1.75, 1.6), (BX, BY, 1.4)),
                              (f(1.0) + 8, (BX + 0.08, BY - 1.6, 1.6), (BX, BY, 1.42))], 32, 3.0)


# --- 1 tebak: bubbles inside? ----------------------------------------------------------------------------
def _tebak(c, budi, ani):
    f = lambda u: c.at(1, u)
    gx, gy = c.gxy
    d.talk(ani, f(0.02), f(0.32), c.fps, 1.0)
    g.point_at(ani, f(0.04), f(0.3), arm="arm_l")
    camb = (gx + 0.02, gy - 0.3, c.surf1 + 0.24)
    pk.pop_text("gelembung", "gelembung udara?", (gx, gy + 0.02, c.surf1 + 0.12), 0.017, (250, 250, 250),
                f(0.08), f(0.4), cam=camb, emit=1.0)
    # Budi drops a clear cube (no bubbles) into the other glass: it floats too
    g2x, g2y = c.g2xy
    s2 = c.surf2
    cube, splash = _drop(c, budi, "es_bening", "arm_l", L_GLASS, f(0.4), None, (g2x, g2y), TOP + 0.05,
                         s2 + 0.004, seed=40, bubbles=0, last=c.at(5, 0.0) - 8)
    camc = (g2x + 0.08, g2y - 0.48, TOP + 0.48)
    pk.pop_text("bening", "es BENING juga ngapung", (g2x, g2y - 0.04, s2 + 0.17), 0.02, (110, 170, 240),
                splash + 14, f(1.0) + 4, cam=camc, emit=0.9)
    c.shot("tebak", f(0.0) - 6, [(f(0.0) - 6, (0.15, -2.9, 1.5), (0.25, 0.5, 1.15))], 28, 4.0)
    c.shot("gelembung", f(0.1), [(f(0.1), camb, (gx, gy, c.surf1)),
                                 (f(0.4), (gx + 0.02, gy - 0.26, c.surf1 + 0.21), (gx, gy, c.surf1))],
           32, 2.8)
    c.shot("bening", f(0.4), [(f(0.4), camc, (g2x, g2y, s2 - 0.03)),
                              (f(1.0) + 8, (g2x + 0.07, g2y - 0.42, TOP + 0.46), (g2x, g2y, s2 - 0.03))], 32, 2.8)


# --- 2 tebak2: does the ice want to get warm? ------------------------------------------------------------
def _tebak2(c, budi, ani):
    f = lambda u: c.at(2, u)
    gx, gy = c.gxy
    cube = c.cubes[2]
    bpy.context.view_layer.update()
    cl = g.wpos(cube)
    face = d.empty("es_wajah", (cl.x, cl.y - 0.02, cl.z + 0.004), cube)
    for sx in (-1, 1):
        d.ball(f"es_wajah.mata{sx}", 0.006, (cl.x + 0.009 * sx, cl.y - 0.02, cl.z + 0.008), (25, 25, 30),
               parent=face, line=0, seg=10)
    d.box("es_wajah.mulut", (0.012, 0.003, 0.003), (cl.x, cl.y - 0.02, cl.z - 0.003), (25, 25, 30), face,
          bevel=0.001, line=0)
    syal = d.box("es_wajah.syal", (0.04, 0.042, 0.008), (cl.x, cl.y, cl.z - 0.012), (230, 60, 60), face,
                 bevel=0.003, line=0.001)
    g.show(face, [(1, False), (f(0.06), True), (f(0.62), False)])
    # it shivers
    base = face.location.copy()
    for i in range(int((f(0.6) - f(0.08)) / 2)):
        t = f(0.08) + i * 2
        d.key(face, t, location=tuple(base + Vector((0.003 if i % 2 else -0.003, 0, 0))))
    d.key(face, f(0.62), location=tuple(base))
    camf = (gx + 0.02, gy - 0.3, c.surf1 + 0.16)
    pk.pop_text("brr", "brrr...", (cl.x + 0.05, cl.y - 0.03, cl.z + 0.07), 0.015, (150, 200, 250), f(0.1),
                f(0.6), cam=camf, emit=1.0)
    d.talk(ani, f(0.02), f(0.3), c.fps, 1.0)
    g.happy(ani, f(0.02), f(0.32))
    c.hold["ani"].append((f(0.02), f(0.34)))
    g.shake_head(budi, f(0.62), f(0.84))
    d.talk(budi, f(0.62), f(0.96), c.fps, 1.0)
    pk.pop_text("dingin", "es nggak bisa KEDINGINAN", (0.15, 0.2, 1.95), 0.13, (120, 190, 255), f(0.64),
                f(1.0) + 4, cam=(0.15, -2.9, 1.5), emit=0.8, edge=(25, 22, 30))
    g.scratch_head(ani, f(0.7), f(1.0))
    c.shot("menggigil", f(0.0) - 6, [(f(0.0) - 6, camf, (cl.x, cl.y, cl.z)),
                                     (f(0.6), (gx + 0.02, gy - 0.26, c.surf1 + 0.14), (cl.x, cl.y, cl.z))], 32, 2.8)
    c.shot("geleng", f(0.6), [(f(0.6), (0.15, -2.9, 1.5), (0.25, 0.5, 1.15)),
                              (f(1.0) + 8, (0.15, -2.7, 1.5), (0.25, 0.5, 1.15))], 28, 4.0)


# --- the lab -------------------------------------------------------------------------------------------------
HEX = 0.15


def _honeycomb(cx, cz):
    """Ten points of two hexagon rings side by side (shared edge), in the x-z plane."""
    pts = []
    for ring in (-1, 1):
        ox = cx + ring * HEX * math.sqrt(3) / 2
        for k in range(6):
            a = R(30 + 60 * k)
            p = (round(ox + HEX * math.cos(a), 4), round(cz + HEX * math.sin(a), 4))
            if all(abs(p[0] - q[0]) > 1e-3 or abs(p[1] - q[1]) > 1e-3 for q in pts):
                pts.append(p)
    return pts


def _lab_build(c):
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    c.zt = zt
    c.labroot = d.empty("lab_es", (x0, y0, zt))
    c.mol = []
    c.MZ = zt + 0.62
    for k in range(10):
        c.mol.append(molekul(f"molekul{k}", (x0, y0, c.MZ), 1.0, c.labroot))
    c.bonds = d.empty("ikatan", (x0, y0, c.MZ), c.labroot)
    pts = _honeycomb(x0, c.MZ)
    c.hexpts = pts
    seen = set()
    bm = d.mat("ikatan_m", (150, 210, 255), 0.4, emit=1.4)
    for i, p in enumerate(pts):
        for j, q in enumerate(pts):
            if j <= i:
                continue
            dist = math.hypot(p[0] - q[0], p[1] - q[1])
            if abs(dist - HEX) < 0.01:
                a, b = Vector((p[0], y0 + 0.01, p[1])), Vector((q[0], y0 + 0.01, q[1]))
                for t in range(5):
                    m = a.lerp(b, (t + 0.5) / 5)
                    db = d.ball(f"ikatan{i}_{j}_{t}", 0.008, tuple(m), (150, 210, 255), parent=c.bonds, line=0,
                                seg=8)
                    db.data.materials[0] = bm
    g.show(c.labroot, [(1, False), (c.at(3, 0.0) - 8, True), (c.at(5, 0.0) - 8, False)])


def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    zt = c.zt
    cam = (x0, y0 - 1.55, c.MZ + 0.08)
    rr = random.Random(21)
    liquid = []
    for k in range(10):
        a, rad = rr.uniform(0, 6.28), rr.uniform(0.0, 0.13)
        liquid.append((x0 + math.cos(a) * rad * 1.2, c.MZ + math.sin(a) * rad))
    # jostling close together
    for k, M in enumerate(c.mol):
        lx, lz = liquid[k]
        t = 1
        while t < f(0.42):
            d.key(M, t, location=(lx - x0 + rr.uniform(-0.03, 0.03), rr.uniform(-0.03, 0.03),
                                  lz - zt + rr.uniform(-0.03, 0.03)),
                  rotation_euler=(0, rr.uniform(-3, 3), 0))
            t += 5
    pk.pop_text("air", "AIR: rapat, gerak terus", (x0, y0 - 0.1, c.MZ + 0.36), 0.05, (110, 170, 240), f(0.04),
                f(0.38), cam=cam, emit=1.0)
    # freezing: into the honeycomb, the bonds show
    for k, M in enumerate(c.mol):
        px, pz = c.hexpts[k]
        d.key(M, f(0.42) + k, location=(px - x0, 0, pz - zt), rotation_euler=(0, R(30 * (k % 3)), 0))
        d.key(M, f(1.0) + 8, location=(px - x0, 0, pz - zt), rotation_euler=(0, R(30 * (k % 3)), 0))
    g.show(c.bonds, [(1, False), (f(0.5), True)])
    pk.pop_text("beku2", "membeku...", (x0, y0 - 0.1, c.MZ + 0.36), 0.05, (170, 220, 255), f(0.42), f(0.56),
                cam=cam, emit=1.0)
    pk.pop_text("segienam", "pola SEGI ENAM", (x0, y0 - 0.1, c.MZ + 0.36), 0.055, (170, 220, 255), f(0.58),
                f(1.0) + 4, cam=cam, emit=1.0)
    # the empty middles glow
    for k, sx in enumerate((-1, 1)):
        h = d.ball(f"ruang{k}", 0.06, (x0 + sx * HEX * math.sqrt(3) / 2, y0 + 0.02, c.MZ), (255, 236, 140),
                   line=0, seg=20)
        h.data.materials[0] = pk.clear("ruang_m", (255, 236, 140), 0.45, 0.3, emit=2.0)
        g.appear(h, f(0.72), c.at(4, 0.0) - 8)
    pk.pop_text("kosong", "ada RUANG KOSONG", (x0, y0 - 0.1, c.MZ - 0.32), 0.05, (255, 220, 120), f(0.74),
                f(1.0) + 4, cam=cam, emit=1.0)
    c.shot("molekul", f(0.0) - 8, [(f(0.0) - 8, cam, (x0, y0, c.MZ)),
                                   (f(1.0) + 8, (x0, y0 - 1.35, c.MZ + 0.06), (x0, y0, c.MZ))], 32, 5.0)


def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    zt = c.zt
    MZ = c.MZ
    cam = (x0, y0 - 2.4, MZ + 0.05)
    # the ice ring moves right; the same ten as water, packed on the left
    shift = 0.32
    for k, M in enumerate(c.mol):
        px, pz = c.hexpts[k]
        d.key(M, f(0.02), location=(px - x0, 0, pz - zt))
        d.key(M, f(0.12), location=(px - x0 + shift, 0, pz - zt))
        d.key(M, f(0.5), location=(px - x0 + shift, 0, pz - zt))
    d.key(c.bonds, f(0.02), location=(0, 0, MZ - zt))
    d.key(c.bonds, f(0.12), location=(shift, 0, MZ - zt))
    rr = random.Random(5)
    water = d.empty("air_kiri", (x0 - 0.42, y0, MZ))
    for k in range(10):
        col, row = k % 4, k // 4
        loc = (x0 - 0.55 + col * 0.085 + (0.04 if row % 2 else 0), y0, MZ - 0.08 + row * 0.08)
        molekul(f"air_kiri{k}", loc, 0.9, water)
    g.show(water, [(1, False), (f(0.1), True), (f(0.5), False)])
    w = 0.02
    glass = pk.clear("kotak_kaca", (220, 235, 250), 0.12, 0.05)
    for nm, cx, bw, bh in (("kotak_air", x0 - 0.43, 0.38, 0.3), ("kotak_es", x0 + shift, 0.58, 0.44)):
        bx = d.box(nm, (bw, 0.16, bh), (cx, y0, MZ - 0.01), (220, 235, 250), bevel=0.01, line=0.003)
        bx.data.materials[0] = glass
        g.show(bx, [(1, False), (f(0.1), True), (f(0.5), False)])
    pk.pop_text("lbl_air", "AIR", (x0 - 0.43, y0 - 0.1, MZ - 0.28), 0.07, (110, 170, 240), f(0.12), f(0.5),
                cam=cam, emit=1.0)
    pk.pop_text("lbl_es", "ES", (x0 + shift, y0 - 0.1, MZ - 0.32), 0.07, (170, 220, 255), f(0.12), f(0.5),
                cam=cam, emit=1.0)
    pk.pop_text("sama", "berat SAMA, tempat LEBIH LUAS", (x0, y0 - 0.1, MZ + 0.4), 0.075, (255, 220, 120),
                f(0.16), f(0.5), cam=cam, emit=1.0)
    for M in c.mol:
        d.key(M, f(0.5), scale=(1, 1, 1))
        d.key(M, f(0.51), scale=(0, 0, 0))
    d.key(c.bonds, f(0.5), scale=(1, 1, 1))
    d.key(c.bonds, f(0.51), scale=(0, 0, 0))
    # a block of ice in a tank of water floats, mostly under
    tank = d.empty("tangki", (x0, y0 + 0.1, zt))
    tk = d.box("tangki.kaca", (0.9, 0.4, 0.5), (x0, y0 + 0.1, zt + 0.25), (220, 235, 250), tank, bevel=0.01,
               line=0.003)
    tk.data.materials[0] = glass
    wl = zt + 0.4
    wt = d.box("tangki.air", (0.86, 0.36, 0.38), (x0, y0 + 0.1, zt + 0.21), (90, 160, 230), tank, bevel=0, line=0)
    wt.data.materials[0] = pk.clear("air_tangki", (90, 160, 230), 0.4, 0.03, emit=0.15)
    blk = es("es_balok", (x0, y0 + 0.1, wl - 0.05), s=0.2, bubbles=0)
    g.show(tank, [(1, False), (f(0.51), True), (c.at(5, 0.0) - 8, False)])
    g.show(blk, [(1, False), (f(0.51), True), (c.at(5, 0.0) - 8, False)])
    d.key(blk, f(0.53), location=(x0, y0 + 0.1, wl + 0.3), rotation_euler=(0, 0, R(10)))
    d.key(blk, f(0.6), location=(x0, y0 + 0.1, wl - 0.1), rotation_euler=(R(6), 0, R(14)))
    d.key(blk, f(0.66), location=(x0, y0 + 0.1, wl - 0.03), rotation_euler=(R(-3), 0, R(12)))
    d.key(blk, f(0.72), location=(x0, y0 + 0.1, wl - 0.04), rotation_euler=(0, 0, R(12)))
    t = f(0.78)
    while t < c.at(5, 0.0) - 8:
        d.key(blk, t, location=(x0, y0 + 0.1, wl - 0.04 + (0.004 if (t // 12) % 2 else -0.004)),
              rotation_euler=(0, 0, R(12)))
        t += 12
    pk.puff("cipratan", (x0, y0 + 0.05, wl), f(0.6), n=6, s=0.4, seed=3, col=(170, 210, 250), rise=0.3)
    pk.pop_text("ringan", "lebih ringan, jadi MENGAPUNG", (x0, y0 - 0.1, zt + 0.72), 0.045, (255, 220, 120),
                f(0.66), f(1.0) + 4, cam=(x0, y0 - 1.6, zt + 0.5), emit=1.0)
    c.shot("banding", f(0.0) - 6, [(f(0.0) - 6, cam, (x0, y0, MZ)),
                                   (f(0.5), (x0, y0 - 2.25, MZ + 0.04), (x0, y0, MZ))], 28, 5.0)
    c.shot("tangki", f(0.5), [(f(0.5), (x0, y0 - 1.6, zt + 0.5), (x0, y0 + 0.1, zt + 0.32)),
                              (f(1.0) + 8, (x0, y0 - 1.4, zt + 0.48), (x0, y0 + 0.1, zt + 0.32))], 30, 5.0)


# --- 5 hasil: the frozen bottle cracks -------------------------------------------------------------------
def _hasil(c, budi, ani):
    f = lambda u: c.at(5, u)
    gx, gy = c.gxy
    for ob in (c.g1, c.g2):
        g.show(ob, [(f(0.0) - 8, False), (c.at("outro", 0.52), True)])
    bx, by = 0.0, 0.85
    bt = d.empty("botol", (bx, by, TOP))
    bm = pk.clear("botol_m", (190, 220, 250), 0.45, 0.05, emit=0.1)
    body = d.cyl("botol.badan", 0.05, 0.22, (bx, by, TOP + 0.11), (190, 220, 250), bt, verts=32, line=0.003)
    body.data.materials[0] = bm
    neck = d.cyl("botol.leher", 0.05, 0.06, (bx, by, TOP + 0.25), (190, 220, 250), bt, verts=32, line=0.003,
                 r2=0.018)
    neck.data.materials[0] = bm
    d.cyl("botol.tutup", 0.02, 0.025, (bx, by, TOP + 0.29), (40, 120, 220), bt, verts=20, line=0.003)
    frost = es("botol.isi", (bx, by, TOP + 0.13), s=0.088, bubbles=6, seed=8, parent=bt)
    frost.scale = (1, 1, 2.6)
    g.show(bt, [(1, False), (f(0.0) - 8, True), (c.at("outro", 0.52), False)])
    for ob in (body, frost):
        sc = tuple(ob.scale)
        d.key(ob, f(0.16), scale=sc)
        d.key(ob, f(0.36), scale=(sc[0] * 1.22, sc[1] * 1.22, sc[2] * 1.05))
    cracks = d.empty("retak", (bx, by - 0.06, TOP + 0.12), bt)
    for k, (dx, dz, a) in enumerate(((-0.01, 0.03, 25), (0.012, -0.01, -35), (0.0, 0.07, 70), (-0.015, -0.05, -10))):
        d.box(f"retak{k}", (0.004, 0.003, 0.06), (bx + dx, by - 0.062, TOP + 0.12 + dz), (30, 30, 40), cracks,
              bevel=0.001, line=0, rot=(0, R(a), 0))
    cracks.scale = (0, 0, 0)
    d.key(cracks, 1, scale=(0, 0, 0))
    d.key(cracks, f(0.4) - 1, scale=(0, 0, 0))
    d.key(cracks, f(0.4), scale=(1, 1, 1))
    camb = (bx + 0.06, by - 0.6, TOP + 0.42)
    pk.pop_text("penuh", "dibekukan PENUH", (bx, by - 0.12, TOP + 0.36), 0.03, (255, 255, 255), f(0.04), f(0.3),
                cam=camb, emit=1.0)
    pk.pop_text("krak", "KRAK!", (bx + 0.1, by - 0.12, TOP + 0.3), 0.06, (230, 70, 60), f(0.4), f(0.6),
                cam=camb, emit=1.0)
    g.surprise(budi, f(0.42), f(0.46), f(0.62), f(0.68), arms=True)
    c.hold["budi"].append((f(0.42), f(0.7)))
    # Ani: don't fill it to the top
    d.talk(ani, f(0.66), f(0.98), c.fps, 1.0)
    a = ani["arm_r"]
    d.key(a, f(0.64), rotation_euler=(0, 0, 0))
    d.key(a, f(0.68), rotation_euler=(R(-120), 0, R(-10)))
    for i, u in enumerate((0.72, 0.76, 0.8, 0.84)):
        d.key(a, f(u), rotation_euler=(R(-120), 0, R(-10 + (14 if i % 2 else -4))))
    d.key(a, f(0.92), rotation_euler=(R(-120), 0, R(-10)))
    d.key(a, f(1.0) + 6, rotation_euler=(0, 0, 0))
    g.frown(ani, f(0.66), f(0.98))
    c.hold["ani"].append((f(0.64), f(1.0)))
    cama = tuple(Vector((AX, AY, 1.45)) + front(AF) * 1.8 + Vector((0.15, 0, 0.05)))
    # on the camera's line, a little in front of her, short enough to fit the frame (it was cut, 17 Dec 2026)
    pk.pop_text("jangan", "jangan PENUH-PENUH", tuple(Vector((AX, AY, 1.9)) + front(AF) * 0.3), 0.045,
                (255, 110, 90), f(0.68), f(1.0) + 4, cam=cama, emit=0.8, edge=(25, 22, 30))
    c.shot("botol", f(0.0) - 6, [(f(0.0) - 6, camb, (bx, by, TOP + 0.14)),
                                 (f(0.4), (bx + 0.05, by - 0.52, TOP + 0.4), (bx, by, TOP + 0.14))], 32, 2.8)
    c.shot("kaget", f(0.4), [(f(0.4), (0.15, -2.9, 1.5), (0.2, 0.5, 1.15)),
                             (f(0.64), (0.15, -2.75, 1.5), (0.2, 0.5, 1.15))], 28, 4.0)
    c.shot("pesan", f(0.64), [(f(0.64), cama, (AX, AY, 1.35)),
                              (f(1.0) + 8, tuple(Vector(cama) - front(AF) * 0.15), (AX, AY, 1.36))], 32, 3.0)


# --- outro -------------------------------------------------------------------------------------------
def _outro(c, budi, ani, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for P, loc, a in ((budi, (-0.4, 0.15), R(6)), (ani, (0.45, 0.2), R(-8))):
        r_ = P["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.0), rotation_euler=(0, 0, a))
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    g.wave(c, budi, "budi", f(0.54), c.last, arm="arm_r")
    g.wave(c, ani, "ani", f(0.54), c.last, arm="arm_l")
    c.shot("akhir", t, [(t, (0.05, -2.9, 1.5), (0.03, 0.3, 1.1)),
                        (f(1.0) + 12, (0.05, -2.65, 1.48), (0.03, 0.3, 1.1))], 28, 4.0)


def after_smooth(c):
    g.after_smooth(c)
