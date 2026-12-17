"""More sets for the 3D world, each far from the kitchen so one camera never sees two sets.

halaman(x0)  a sunny village yard with a bamboo fence, a drying rack and a woven tray (tampah)
lab(x0)      a dark close-up stage for "inside the thing" cutaways, lit warm from below
beranda(x0)  Mbah Wowo's porch: a bamboo bench (bale-bale) against a plank wall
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
