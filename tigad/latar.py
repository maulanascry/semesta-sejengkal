"""More sets for the 3D world, each far from the kitchen so one camera never sees two sets.

halaman(x0)  a sunny village yard with a bamboo fence, a drying rack and a woven tray (tampah)
lab(x0)      a dark close-up stage for "inside the thing" cutaways, lit warm from below
beranda(x0)  Mbah Wowo's porch: a bamboo bench (bale-bale) against a plank wall
malam(x0)    a house front at night: a terrace, a lit door, a street lamp, the moon and stars
jalan(x0)    a long straight village road at noon: hot asphalt, poles, trees, a roadside stall, a mirage puddle
gurun(x0)    a desert under a white sun with a mirage oasis (a lake and two palms) that can vanish
"""
import math
import random

import bpy

import dunia as d

D = bpy.data


def _emit(ob, col, strength):
    b = ob.data.materials[0].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = d.srgb(col)
    b.inputs["Emission Strength"].default_value = strength


def halaman(x0=30.0, seed=5):
    """Yard set centred on (x0, 0). Returns handy objects and the tray centre."""
    r = random.Random(seed)
    O = {}
    d.box("rumput", (14, 14, 0.1), (x0, 2, -0.05), (110, 170, 70), bevel=0, line=0)
    for i in range(160):                                # tufts so the grass is not a flat colour
        x, y = x0 + r.uniform(-4, 4), r.uniform(-2, 5)
        d.cyl(f"rumput{i}", 0.03, r.uniform(0.06, 0.14), (x, y, 0.04), (80, 150, 60) if i % 2 else (100, 170, 70),
              r2=0.002, line=0, verts=6)
    sky = d.box("langit_h", (30, 0.1, 14), (x0, 12, 4), (150, 200, 240), bevel=0, line=0)
    _emit(sky, (175, 215, 250), 1.6)
    # bamboo fence behind, a house wall to one side
    for i in range(-22, 23):
        x = x0 + i * 0.16
        d.cyl(f"pagar{i}", 0.045, 1.1 + 0.06 * (i % 3), (x, 3.2, 0.55), (196, 170, 96) if i % 2 else (176, 150, 80),
              line=0.004, verts=12)
    for z in (0.35, 0.85):
        d.box(f"palang{z}", (7.2, 0.05, 0.05), (x0, 3.1, z), (150, 120, 60), bevel=0.01)
    d.box("rumah_h", (2.2, 0.3, 2.6), (x0 - 2.6, 1.6, 1.3), (225, 205, 170), bevel=0.02)
    d.box("atap_h", (2.6, 1.6, 0.12), (x0 - 2.6, 1.1, 2.7), (170, 70, 50), bevel=0.02, rot=(math.radians(-18), 0, 0))
    # trees in the back
    for i in range(5):
        x = x0 - 3 + i * 1.6 + r.uniform(-0.3, 0.3)
        y = r.uniform(5, 8)
        d.cyl(f"pohon_h{i}", 0.09, 2.4, (x, y, 1.2), (110, 80, 50), line=0.006)
        d.ball(f"rimbun_h{i}", 0.9, (x, y, 2.8), (70, 140, 70), (1.2, 1.0, 0.9), line=0.01, rough=0.9)
    # drying rack (two trestles and a bamboo top) with a woven tray of raw kerupuk
    for s in (-1, 1):
        for t in (-1, 1):
            d.cyl(f"kaki_rak{s}{t}", 0.03, 0.72, (x0 + 0.45 * s, 0.9 + 0.3 * t, 0.36), (150, 115, 60), line=0.005,
                  rot=(0.12 * t, 0, 0))
    d.box("alas_rak", (1.1, 0.7, 0.04), (x0, 0.9, 0.73), (176, 140, 74), bevel=0.01)
    tray = d.cyl("tampah", 0.42, 0.04, (x0, 0.9, 0.77), (200, 160, 90), verts=48, rough=0.9, bevel=0.015)
    d.restyle(tray, d.stripe_mat("anyaman", (206, 168, 98), (168, 128, 64), 40.0, along="DIAGONAL", width=0.5))
    d.torus("bibir_tampah", 0.42, 0.018, (x0, 0.9, 0.79), (150, 110, 56))
    chips = []
    k = 0
    for ring, n in ((0.0, 1), (0.12, 6), (0.24, 11), (0.34, 15)):
        for j in range(n):
            a = j * 2 * math.pi / n + ring * 3
            c = d.cyl(f"jemur{k}", 0.045, 0.01, (x0 + math.cos(a) * ring, 0.9 + math.sin(a) * ring, 0.8),
                      (232, 150, 150), line=0.003, rot=(r.uniform(-0.1, 0.1), r.uniform(-0.1, 0.1), 0))
            chips.append(c)
            k += 1
    O["chips"] = chips
    O["tray"] = (x0, 0.9, 0.8)
    # strong noon sun only for this set: a bright area light high above
    d.area((x0 + 1.5, -1.0, 5.0), (x0, 0.9, 0.8), energy=900, size=1.2, col=(255, 236, 200))
    return O


def lab(x0=60.0):
    """Dark stage for a cut-away close-up. Returns the centre point."""
    back = d.ball("latar_lab", 6.0, (x0, 3.0, 0.5), (60, 34, 30), (1, 0.4, 1), line=0, rough=1.0)
    back.data.materials[0].use_backface_culling = False
    _emit(back, (70, 36, 32), 0.6)
    d.box("meja_lab", (3, 3, 0.1), (x0, 0.6, -0.42), (90, 52, 40), bevel=0.02, line=0)
    d.area((x0 - 1.4, -1.6, 1.4), (x0, 0, 0), energy=160, size=1.5, col=(220, 230, 255))
    d.area((x0 + 1.6, -0.6, 0.9), (x0, 0, 0), energy=90, size=1.0, col=(255, 210, 170))
    return (x0, 0.0, 0.0)


def beranda(x0=-30.0, seed=9):
    """Mbah Wowo's porch: plank wall, a window with a curtain, a bamboo bench and a potted plant."""
    r = random.Random(seed)
    d.box("lantai_b", (8, 8, 0.1), (x0, 1, -0.05), (150, 112, 80), bevel=0, line=0)
    for i in range(-16, 17):
        d.box(f"papan{i}", (0.2, 0.06, 3.2), (x0 + i * 0.21, 1.4, 1.6), (150, 100, 60) if i % 2 else (138, 92, 56),
              bevel=0.008, line=0.004)
    d.box("jendela_b", (1.0, 0.05, 0.8), (x0 + 1.2, 1.36, 1.7), (40, 60, 70), bevel=0.01)
    d.box("tirai_b", (0.5, 0.04, 0.8), (x0 + 0.95, 1.33, 1.7), (200, 90, 70), bevel=0.01, line=0.004)
    # bale-bale: slatted bamboo top on four legs
    for i in range(9):
        d.cyl(f"bilah{i}", 0.035, 1.6, (x0, 0.55 + i * 0.075, 0.46), (204, 176, 100), line=0.004,
              rot=(0, math.radians(90), 0), verts=12)
    for s in (-1, 1):
        for y in (0.52, 1.18):
            d.cyl(f"kaki_bale{s}{y}", 0.04, 0.44, (x0 + 0.72 * s, y, 0.22), (170, 140, 70), line=0.005, verts=12)
    d.cyl("pot_b", 0.16, 0.28, (x0 - 1.25, 0.9, 0.14), (180, 90, 60), r2=0.12, bevel=0.01)
    for k in range(7):
        a = k * 0.9
        d.ball(f"daun_b{k}", 0.16, (x0 - 1.25 + math.cos(a) * 0.1, 0.9 + math.sin(a) * 0.1, 0.42 + k * 0.03),
               (70, 150, 80), (1.6, 0.5, 0.2), line=0.005, rot=(0, -0.6, a))
    d.cyl("gelas_teh", 0.05, 0.11, (x0 + 0.55, 0.7, 0.54), (190, 120, 60), rough=0.1, bevel=0.005)
    d.area((x0 - 1.5, -2.5, 2.6), (x0, 0.8, 1.0), energy=260, size=3, col=(230, 235, 255))
    d.area((x0 + 2.2, -0.8, 1.8), (x0, 0.8, 1.0), energy=110, size=1.5, col=(255, 210, 170))
    return (x0, 0.85, 0.5)


def malam(x0=90.0, seed=11):
    """A village house front at night, centred on (x0, 0): cement yard, a tiled terrace under a lit door,
    a glowing window, a street lamp at the left, the moon and stars. Stories that use it dim the sun
    (gerak.night). Returns handy points."""
    r = random.Random(seed)
    O = {}
    d.box("halaman_m", (14, 14, 0.1), (x0, 2, -0.05), (96, 94, 100), bevel=0, line=0)
    for i in range(10):                                  # cracks and joints in the cement
        d.box(f"nat_m{i}", (0.02, 6, 0.004), (x0 - 4.5 + i, 0.4, 0.002), (70, 68, 74), bevel=0, line=0)
    sky = d.box("langit_m", (30, 0.1, 14), (x0, 12, 4), (20, 28, 60), bevel=0, line=0)
    _emit(sky, (24, 34, 78), 0.9)
    moon = d.ball("bulan", 0.55, (x0 - 3.2, 11.8, 5.4), (250, 245, 220), line=0, seg=32)
    _emit(moon, (255, 246, 214), 4.0)
    for i in range(46):
        s = d.ball(f"bintang{i}", r.uniform(0.02, 0.05), (x0 + r.uniform(-9, 9), 11.85, r.uniform(2.5, 9.5)),
                   (255, 255, 240), line=0, seg=8)
        _emit(s, (255, 252, 230), r.uniform(2.0, 5.0))
    # the house: wall, door, window, roof overhang, terrace
    d.box("dinding_m", (6.4, 0.3, 2.9), (x0, 2.5, 1.45), (222, 206, 178), bevel=0.02, line=0.008)
    d.box("pintu_m", (0.9, 0.06, 2.0), (x0 + 0.9, 2.33, 1.12), (128, 80, 48), bevel=0.02, line=0.006)
    for i in range(2):
        d.box(f"panel_pintu{i}", (0.6, 0.02, 0.7), (x0 + 0.9, 2.295, 0.62 + i * 0.95), (110, 68, 40), bevel=0.01,
              line=0.003)
    d.ball("gagang_pintu", 0.035, (x0 + 1.22, 2.28, 1.1), (220, 190, 90), line=0.003)
    win = d.box("jendela_m", (1.1, 0.05, 0.85), (x0 - 1.0, 2.33, 1.55), (255, 214, 150), bevel=0.01, line=0.006)
    _emit(win, (255, 206, 140), 1.4)
    for i in (-1, 0, 1):
        d.box(f"kusen_v{i}", (0.05, 0.07, 0.9), (x0 - 1.0 + i * 0.55, 2.3, 1.55), (120, 80, 50), bevel=0.01,
              line=0.003)
    d.box("kusen_h", (1.15, 0.07, 0.05), (x0 - 1.0, 2.3, 1.55), (120, 80, 50), bevel=0.01, line=0.003)
    d.box("tirai_m", (0.5, 0.03, 0.8), (x0 - 1.28, 2.29, 1.56), (200, 110, 120), bevel=0.01, line=0.003)
    d.box("atap_m", (6.8, 1.5, 0.12), (x0, 1.95, 2.95), (165, 72, 52), bevel=0.02, line=0.008,
          rot=(math.radians(-12), 0, 0))
    d.box("teras_m", (6.4, 1.1, 0.14), (x0, 1.85, 0.07), (205, 196, 178), bevel=0.01, line=0.005)
    for sx in (-3.0, 3.0):
        d.cyl(f"tiang_teras{sx}", 0.06, 2.8, (x0 + sx, 1.4, 1.4), (230, 225, 210), verts=16, line=0.005)
    for k, px in enumerate((x0 + 1.75, x0 - 2.1)):        # potted plants by the door and the window
        d.cyl(f"pot_m{k}", 0.15, 0.3, (px, 1.95, 0.29), (176, 92, 58), r2=0.11, bevel=0.01, line=0.005)
        for j in range(6):
            a = j * 1.05
            d.ball(f"daun_m{k}{j}", 0.15, (px + math.cos(a) * 0.09, 1.95 + math.sin(a) * 0.09, 0.56 + j * 0.03),
                   (56, 130, 70), (1.6, 0.5, 0.2), line=0.004, rot=(0, -0.6, a))
    # a lamp over the door
    d.box("lampu_pintu.dudukan", (0.12, 0.08, 0.12), (x0 + 0.9, 2.3, 2.35), (60, 60, 60), bevel=0.01, line=0.003)
    bulb = d.ball("lampu_pintu", 0.07, (x0 + 0.9, 2.22, 2.3), (255, 230, 170), line=0.003)
    _emit(bulb, (255, 226, 160), 6.0)
    d.point((x0 + 0.9, 2.05, 2.25), energy=160, col=(255, 200, 130), radius=0.15, name="lampu_teras")
    # a street lamp on the left
    lx = x0 - 2.6
    d.cyl("tiang_lampu", 0.05, 3.0, (lx, 0.8, 1.5), (90, 96, 104), verts=16, line=0.006)
    d.cyl("lengan_lampu", 0.03, 0.6, (lx + 0.28, 0.8, 2.95), (90, 96, 104), rot=(0, math.radians(90), 0), verts=12,
          line=0.004)
    d.cyl("kap_lampu", 0.16, 0.1, (lx + 0.55, 0.8, 2.92), (70, 76, 84), r2=0.06, verts=24, line=0.004,
          rot=(math.radians(180), 0, 0))
    lb = d.ball("bohlam_jalan", 0.07, (lx + 0.55, 0.8, 2.84), (255, 230, 170), line=0)
    _emit(lb, (255, 220, 150), 8.0)
    d.point((lx + 0.55, 0.8, 2.7), energy=420, col=(255, 196, 120), radius=0.2, name="lampu_jalan")
    # bushes at the sides
    for k in range(7):
        bx = x0 + 3.2 + r.uniform(-0.2, 0.6)
        d.ball(f"semak_m{k}", r.uniform(0.3, 0.45), (bx, 0.8 + k * 0.25, 0.25), (40, 96, 56), (1.2, 1, 0.8),
               line=0.006, rough=0.9)
    # moonlight
    d.area((x0 - 2.5, -3.5, 5.0), (x0, 1.0, 0.5), energy=420, size=5, col=(140, 165, 255))
    d.area((x0, -2.6, 1.9), (x0, 1.0, 1.0), energy=230, size=3, col=(255, 214, 170))   # soft fill on faces
    O["pintu"] = (x0 + 0.9, 1.75)
    O["parkir"] = (x0 - 0.2, 0.75)
    O["teras"] = (x0 - 1.4, 1.75)
    return O



def _clear(name, col, alpha, emit=0.0, rough=0.08):
    m = d.mat(name, col, rough, emit=emit)
    m.blend_method = "BLEND"
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


def _sky_ring(name, x0, col, strength):
    """Glowing sky walls on all four sides, tall enough for an upward look, so no grey void shows."""
    # four walls and a lid: a wide lens tilted up looked over the walls into the grey world (17 Dec 2026)
    # the sets stand 30 m apart, so a ring wider than that showed its neighbour's paler wall as a slab in the sky
    for k, (size, loc) in enumerate((((29, 0.1, 70), (x0, 58, 20)), ((29, 0.1, 70), (x0, -30, 20)),
                                     ((0.1, 100, 70), (x0 - 14.5, 14, 20)), ((0.1, 100, 70), (x0 + 14.5, 14, 20)),
                                     ((29, 100, 0.1), (x0, 14, 54.9)))):
        sky = d.box(f"{name}{k}", size, loc, col, bevel=0, line=0)
        _emit(sky, col, strength)
        # light only from its own glow: lit by the sun, each wall took a different shade and the corner where
        # two walls meet showed as a pale slab in the sky
        b = sky.data.materials[0].node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        if "Specular IOR Level" in b.inputs:
            b.inputs["Specular IOR Level"].default_value = 0.0
        b.inputs["Emission Strength"].default_value = strength * 1.25
        sky.visible_shadow = False


def _palm(name, x, y, h=2.6, lean=0.15, parent=None):
    """A coconut palm: a leaning ringed trunk and a crown of long drooping fronds."""
    d.cyl(name + ".batang", 0.09, h, (x + lean * h / 2, y, h / 2), (150, 112, 72), parent, verts=12, line=0.005,
          r2=0.06, rot=(0, lean, 0))
    top = (x + lean * h, y, h)
    for k in range(7):
        a = k * 2 * math.pi / 7
        d.ball(f"{name}.pelepah{k}", 0.55, (top[0] + math.cos(a) * 0.45, top[1] + math.sin(a) * 0.45, top[2] - 0.1),
               (64, 140, 64) if k % 2 else (80, 156, 70), (1.0, 0.18, 0.05), parent, line=0.004,
               rot=(0, 0.45, a))
    d.ball(name + ".kelapa", 0.14, (top[0], top[1], top[2] - 0.12), (120, 90, 40), (1, 1, 0.8), parent, line=0.004)


def jalan(x0=120.0, seed=13):
    """A long straight village road at noon, running away from the camera along +y, centred on x0.
    Returns handy points and the mirage puddle (a root to show or hide, with a shimmering child)."""
    r = random.Random(seed)
    O = {}
    d.box("tanah_j", (60, 80, 0.1), (x0, 20, -0.06), (178, 170, 98), bevel=0, line=0)
    for s in (-1, 1):
        d.box(f"bahu_j{s}", (0.6, 68, 0.02), (x0 + 1.6 * s, 20, 0.0), (196, 176, 130), bevel=0, line=0)
    d.box("aspal", (2.6, 68, 0.04), (x0, 20, 0.0), (74, 74, 80), bevel=0, line=0, rough=0.8)
    for s in (-1, 1):
        d.box(f"garis_tepi{s}", (0.06, 68, 0.005), (x0 + 1.18 * s, 20, 0.022), (236, 236, 230), bevel=0, line=0)
    for i in range(30):
        d.box(f"garis_tengah{i}", (0.08, 1.0, 0.005), (x0, -12 + i * 2.2, 0.022), (240, 236, 220), bevel=0, line=0)
    for i in range(140):                                  # dry grass tufts by the road
        x = x0 + r.choice((-1, 1)) * r.uniform(2.0, 7.0)
        y = r.uniform(-10, 30)
        d.cyl(f"rumput_j{i}", 0.03, r.uniform(0.06, 0.16), (x, y, 0.0), (150, 150, 70) if i % 2 else (170, 160, 80),
              r2=0.002, line=0, verts=6)
    _sky_ring("langit_j", x0, (160, 212, 252), 1.7)
    for k in range(6):                                    # far blue hills on the horizon
        d.ball(f"bukit_j{k}", r.uniform(5, 9), (x0 - 24 + k * 10 + r.uniform(-2, 2), 54, -1.5), (110, 150, 150),
               (1.6, 0.4, 0.45), line=0, rough=1.0)
    for k in range(4):
        cl = d.ball(f"awan_j{k}", 1.0, (x0 - 12 + k * 8, 57, 9 + r.uniform(-1, 2)), (255, 255, 255),
                    (2.4, 0.4, 0.7), line=0)
        _emit(cl, (255, 255, 255), 1.4)
    # power poles along the left, with two wires
    for i in range(9):
        y = -8 + i * 7
        d.cyl(f"tiang_j{i}", 0.06, 3.4, (x0 - 2.1, y, 1.7), (110, 100, 90), verts=12, line=0.005)
        d.box(f"palang_j{i}", (0.7, 0.05, 0.05), (x0 - 2.1, y, 3.2), (100, 90, 80), bevel=0.01, line=0.003)
    for s in (-1, 1):
        d.cyl(f"kabel_j{s}", 0.008, 60, (x0 - 2.1 + 0.28 * s, 20, 3.18), (40, 40, 44), verts=6, line=0,
              rot=(math.radians(90), 0, 0))
    # trees and a few palms along both sides
    for i in range(24):
        sd = -1 if i % 2 else 1
        x = x0 + sd * r.uniform(3.4, 6.5)
        y = -9 + i * 2.5 + r.uniform(-0.6, 0.6)
        if i % 5 == 2:
            _palm(f"nyiur_j{i}", x, y, h=r.uniform(2.6, 3.4), lean=0.12 * sd)
            continue
        h = r.uniform(1.6, 2.4)
        d.cyl(f"pohon_j{i}", 0.1, h, (x, y, h / 2), (110, 80, 50), verts=12, line=0.006)
        d.ball(f"rimbun_j{i}", r.uniform(0.8, 1.2), (x, y, h + 0.5), (76, 140, 66) if i % 3 else (96, 150, 70),
               (1.2, 1.1, 0.9), line=0.008, rough=0.9)
    # a roadside stall on the right: counter, posts, a tin roof, jars of drinks, a sign
    wx, wy = x0 + 2.75, 7.2
    d.box("warung_meja", (1.5, 0.6, 0.86), (wx, wy, 0.43), (196, 140, 80), bevel=0.02, line=0.006)
    d.box("warung_papan", (1.5, 0.04, 0.32), (wx, wy - 0.32, 0.6), (236, 200, 90), bevel=0.01, line=0.004)
    for sx in (-0.72, 0.72):
        for sy in (-0.35, 0.45):
            d.cyl(f"warung_tiang{sx}{sy}", 0.04, 2.1, (wx + sx, wy + sy, 1.05), (150, 110, 64), verts=10,
                  line=0.004)
    d.box("warung_atap", (1.9, 1.3, 0.06), (wx, wy + 0.05, 2.12), (70, 130, 170), bevel=0.01, line=0.006,
          rot=(math.radians(-10), 0, 0))
    for k, col in enumerate(((230, 110, 60), (120, 190, 90), (240, 200, 80), (210, 80, 120))):
        jar = d.cyl(f"warung_toples{k}", 0.09, 0.24, (wx - 0.5 + k * 0.33, wy + 0.05, 0.98), col, verts=20,
                    line=0.004, rough=0.2, bevel=0.01)
        jar.data.materials[0] = _clear(f"toples{k}", col, 0.75, emit=0.2)
    sign = d.box("warung_plang", (1.2, 0.05, 0.3), (wx, wy - 0.6, 2.3), (250, 240, 220), bevel=0.01, line=0.004)
    cu = bpy.data.curves.new("tulisan_warung", "FONT")
    cu.body = "ES DAWET"
    cu.size, cu.extrude = 0.17, 0.01
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    t = bpy.data.objects.new("tulisan_warung", cu)
    bpy.context.collection.objects.link(t)
    t.location = (wx, wy - 0.64, 2.29)
    t.rotation_euler = (math.radians(90), 0, 0)
    t.data.materials.append(d.mat("tulisan_warung", (200, 60, 50), 0.5))
    # the mirage: a bright sky-blue sheen on the asphalt, always a little ahead
    root = d.empty("genangan", (x0, 14.7, 0.026))
    air = d.cyl("genangan.air", 1.0, 0.004, (x0, 14.7, 0.026), (170, 210, 250), root, verts=48, line=0)
    air.scale = (1.05, 3.4, 1)
    air.data.materials[0] = _clear("fatamorgana", (176, 214, 252), 0.82, emit=1.3, rough=0.02)
    kil = d.empty("genangan.kilau", (x0, 14.7, 0.03), root)
    km = _clear("kilau_air", (255, 255, 255), 0.7, emit=2.5)
    for k in range(4):
        b = d.box(f"genangan.kilau{k}", (r.uniform(0.6, 1.2), 0.05, 0.004),
                  (x0 + r.uniform(-0.3, 0.3), 14.7 + r.uniform(-2.0, 2.0), 0.03), (255, 255, 255), kil, bevel=0,
                  line=0)
        b.data.materials[0] = km
    O["genangan"] = root
    O["genangan_air"] = air
    O["genangan_kilau"] = kil
    O["warung"] = (wx, wy)
    # strong noon light for this set
    d.area((x0 + 2.0, -2.0, 6.0), (x0, 6.0, 0.5), energy=1400, size=2.0, col=(255, 240, 210))
    d.area((x0 - 3.0, 2.0, 2.5), (x0, 6.0, 1.0), energy=260, size=3.0, col=(210, 225, 255))
    return O


def gurun(x0=150.0, seed=17):
    """Desert under a white sun. The oasis (a blue lake and two palms) hangs off one root, so it can vanish."""
    r = random.Random(seed)
    O = {}
    d.box("pasir", (70, 90, 0.1), (x0, 25, -0.05), (236, 200, 140), bevel=0, line=0, rough=0.9)
    for k in range(16):
        d.ball(f"bukit_pasir{k}", r.uniform(2.0, 5.0), (x0 + r.uniform(-14, 14), r.uniform(4, 42), -0.4),
               (228, 188, 126) if k % 2 else (240, 206, 146), (1.6, 1.0, 0.28), line=0.008, rough=0.95)
    _sky_ring("langit_g", x0, (196, 226, 252), 1.8)
    sun = d.ball("matahari_g", 1.4, (x0 + 6, 56, 11), (255, 246, 210), line=0)
    _emit(sun, (255, 246, 210), 8.0)
    root = d.empty("oasis", (x0, 12.0, 0.03))
    lake = d.cyl("oasis.danau", 1.0, 0.004, (x0, 12.0, 0.03), (150, 200, 245), root, verts=48, line=0)
    lake.scale = (2.2, 1.0, 1)
    lake.data.materials[0] = _clear("danau_semu", (150, 200, 245), 0.85, emit=1.3, rough=0.02)
    _palm("oasis.nyiur1", x0 - 1.9, 12.8, h=2.8, lean=-0.15, parent=root)
    _palm("oasis.nyiur2", x0 + 1.6, 13.1, h=2.4, lean=0.18, parent=root)
    O["oasis"] = root
    O["danau"] = lake
    d.area((x0 + 3.0, -3.0, 7.0), (x0, 8.0, 0.0), energy=1500, size=3.0, col=(255, 244, 220))
    d.area((x0 - 3.0, -1.0, 3.0), (x0, 6.0, 1.0), energy=300, size=3.0, col=(220, 230, 255))
    return O


def sawah(x0=180.0, seed=19):
    """Rice paddies on a windy afternoon. Raised earth paths (pematang) run along y at x0 and x0+1.6, with
    cross paths along x; flooded paddies with rows of young rice between; a hut, palms and hills behind.
    Returns handy points and the scarecrow's cloth strips (to flap in the wind)."""
    r = random.Random(seed)
    O = {}
    d.box("tanah_s", (70, 90, 0.1), (x0, 25, -0.12), (110, 96, 60), bevel=0, line=0)
    air = d.box("air_sawah", (40, 50, 0.02), (x0, 18, -0.03), (120, 170, 160), bevel=0, line=0, rough=0.05)
    air.data.materials[0] = d.mat("air_sawah", (120, 168, 150), 0.04, emit=0.05)
    paths = []
    for k, px in enumerate((x0 - 3.2, x0, x0 + 1.6, x0 + 4.8)):
        d.box(f"pematang_y{k}", (0.5, 40, 0.16), (px, 14, 0.04), (128, 104, 66), bevel=0.06, line=0.004,
              rough=0.95)
        d.box(f"pematang_y{k}.rumput", (0.42, 40, 0.012), (px, 14, 0.125), (104, 150, 70), bevel=0, line=0,
              rough=0.95)
        paths.append(px)
    for k, py in enumerate((-0.9, 4.6, 10.0, 16.0)):
        d.box(f"pematang_x{k}", (16, 0.42, 0.15), (x0 + 0.8, py, 0.035), (128, 104, 66), bevel=0.06, line=0.004,
              rough=0.95)
    O["pematang"] = paths
    # young rice in rows: small green tufts (no outline, few faces)
    greens = ((84, 160, 70), (104, 176, 76), (70, 140, 60))
    n = 0
    for gx in range(-14, 20):
        x = x0 + gx * 0.34
        if any(abs(x - px) < 0.42 for px in paths):
            continue
        for gy in range(-4, 32):
            y = -2.4 + gy * 0.45 + r.uniform(-0.05, 0.05)
            if any(abs(y - py) < 0.35 for py in (-0.9, 4.6, 10.0, 16.0)):
                continue
            if abs(x - x0) > 3.6 and gy % 2:            # thinner far out, to keep the scene light
                continue
            d.cyl(f"padi{n}", 0.07, r.uniform(0.22, 0.34), (x + r.uniform(-0.04, 0.04), y, 0.1),
                  greens[n % 3], r2=0.004, line=0, verts=5, rough=0.9)
            n += 1
    _sky_ring("langit_s", x0, (170, 214, 250), 1.7)
    for k in range(7):
        d.ball(f"bukit_s{k}", r.uniform(5, 9), (x0 - 26 + k * 9 + r.uniform(-2, 2), 52, -1.5), (96, 150, 110),
               (1.6, 0.4, 0.5), line=0, rough=1.0)
    for k in range(6):
        cl = d.ball(f"awan_s{k}", 1.0, (x0 - 16 + k * 7 + r.uniform(-1, 1), 50, 7 + r.uniform(-1, 3)),
                    (255, 255, 255), (2.2, 0.4, 0.7), line=0)
        _emit(cl, (255, 255, 255), 1.4)
    for i in range(10):
        _palm(f"nyiur_s{i}", x0 - 9 + i * 2.3 + r.uniform(-0.6, 0.6), 21 + r.uniform(-2, 3),
              h=r.uniform(2.8, 3.8), lean=r.uniform(-0.18, 0.18))
    # a bamboo hut (gubuk) at the far end of the path
    hx, hy = x0 + 3.4, 12.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.cyl(f"gubuk.tiang{sx}{sy}", 0.05, 1.9, (hx + 0.8 * sx, hy + 0.6 * sy, 0.95), (160, 130, 80), verts=8,
                  line=0.004)
    d.box("gubuk.lantai", (1.8, 1.4, 0.08), (hx, hy, 0.55), (176, 146, 92), bevel=0.02, line=0.004)
    for sx in (-1, 1):
        d.box(f"gubuk.atap{sx}", (1.0, 1.7, 0.06), (hx + 0.45 * sx, hy, 2.08), (150, 120, 70), bevel=0.02,
              line=0.005, rot=(0, math.radians(32 * sx), 0))
    # a scarecrow with cloth strips
    sx_, sy_ = x0 - 1.4, 6.2
    d.cyl("orang2an.tiang", 0.035, 1.7, (sx_, sy_, 0.85), (140, 110, 70), verts=8, line=0.004)
    d.cyl("orang2an.palang", 0.03, 1.2, (sx_, sy_, 1.35), (140, 110, 70), verts=8, line=0.004,
          rot=(0, math.radians(90), 0))
    d.ball("orang2an.kepala", 0.15, (sx_, sy_, 1.78), (220, 200, 140), line=0.005)
    d.cyl("orang2an.caping", 0.3, 0.14, (sx_, sy_, 1.93), (214, 184, 110), r2=0.02, verts=24, line=0.005)
    d.box("orang2an.baju", (0.5, 0.12, 0.5), (sx_, sy_, 1.2), (190, 60, 50), bevel=0.04, line=0.004)
    strips = []
    for k in range(5):
        h = d.empty(f"orang2an.pita{k}", (sx_ - 0.55 + k * 0.275, sy_, 1.35))
        d.box(f"orang2an.pita{k}.kain", (0.05, 0.01, 0.34), (sx_ - 0.55 + k * 0.275, sy_, 1.18),
              (240, 220, 60) if k % 2 else (230, 90, 70), h, bevel=0.005, line=0.002)
        strips.append(h)
    O["pita"] = strips
    # afternoon light for this set
    d.area((x0 + 3.0, -3.0, 7.0), (x0, 6.0, 0.5), energy=1500, size=3.0, col=(255, 236, 200))
    d.area((x0 - 3.0, -1.0, 3.0), (x0, 6.0, 1.0), energy=280, size=3.0, col=(210, 225, 255))
    return O
