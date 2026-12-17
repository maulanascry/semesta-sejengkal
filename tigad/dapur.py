"""The kampung kitchen set in 3D: a half-open dapur with a woven bamboo wall, a window onto the paddy,
a wooden bench, a gas stove with a wok of hot oil, a jar of raw kerupuk and a basket of fried ones.

build() returns a dict of the objects a scene animates (wok, oil, flame light, raw chips, ...).
"""
import math
import random

import bmesh
import bpy

import dunia as d

C, D = bpy.context, bpy.data


def bowl(name, r, depth, loc, col, thick=0.012, metal=0.6, rough=0.35):
    """A wok: the bottom cap of a sphere of radius r, depth deep, its lowest point at loc."""
    me = D.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, -r + depth), plane_no=(0, 0, 1), clear_outer=True)
    bm.to_mesh(me)
    bm.free()
    ob = D.objects.new(name, me)
    C.collection.objects.link(ob)
    ob.location = (loc[0], loc[1], loc[2] + r)
    so = ob.modifiers.new("tebal", "SOLIDIFY")
    so.thickness = thick
    d.finish(ob, d.mat(name, col, rough, metal=metal), line=0.01, subdiv=1)
    return ob


def build(seed=3):
    r = random.Random(seed)
    O = {}
    # floor: terracotta tiles
    d.box("lantai", (8, 8, 0.1), (0, 1, -0.05), (176, 98, 70), bevel=0, line=0)
    for i in range(-6, 7):
        d.box(f"nat_x{i}", (8, 0.012, 0.004), (0, 1 + i * 0.5, 0.001), (130, 70, 52), bevel=0, line=0)
        d.box(f"nat_y{i}", (0.012, 8, 0.004), (i * 0.5, 1, 0.001), (130, 70, 52), bevel=0, line=0)
    # back wall: woven bamboo (gedek) panels on a wooden frame, a window cut into it
    wall_y = 1.6
    for i in range(-14, 15):
        x = i * 0.16
        if -0.95 < x < 0.95:          # window gap from 1.25 to 2.25 m high
            d.box(f"gedek_bawah{i}", (0.15, 0.05, 1.25), (x, wall_y, 0.625), (200, 165, 110) if i % 2 else
                  (184, 148, 96), bevel=0.01, line=0.004)
            d.box(f"gedek_atas{i}", (0.15, 0.05, 0.75), (x, wall_y, 2.625), (200, 165, 110) if i % 2 else
                  (184, 148, 96), bevel=0.01, line=0.004)
        else:
            d.box(f"gedek{i}", (0.15, 0.05, 3.0), (x, wall_y, 1.5), (200, 165, 110) if i % 2 else (184, 148, 96),
                  bevel=0.01, line=0.004)
    for z in (0.02, 1.25, 2.25, 2.98):
        d.box(f"balok{z}", (4.8, 0.09, 0.09), (0, wall_y - 0.04, z), (110, 72, 44), bevel=0.015)
    for x in (-0.98, 0.98, -2.3, 2.3):
        d.box(f"tiang{x}", (0.1, 0.1, 3.0), (x, wall_y - 0.05, 1.5), (110, 72, 44), bevel=0.015)
    # outside the window: sky, distant palms and paddy
    d.box("langit", (12, 0.1, 6), (0, 7, 2), (150, 200, 240), bevel=0, line=0)
    D.materials["langit"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = \
        d.srgb((170, 210, 245))
    D.materials["langit"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.4
    d.box("sawah", (12, 5, 0.1), (0, 4.5, 0.6), (120, 180, 70), bevel=0, line=0)
    for i in range(7):
        x = -2.2 + i * 0.75 + r.uniform(-0.2, 0.2)
        y = r.uniform(3.2, 5.5)
        d.cyl(f"batang{i}", 0.05, 2.2, (x, y, 1.7), (120, 90, 60), line=0.006)
        for k in range(6):
            a = k * math.pi / 3 + r.uniform(0, 0.4)
            d.ball(f"daun{i}.{k}", 0.35, (x + math.cos(a) * 0.35, y + math.sin(a) * 0.35, 2.8),
                   (60, 140, 70), (1.6, 0.5, 0.18), line=0.006, rot=(0, -0.3, a))
    # bench (amben) along the wall with jars
    d.box("meja", (2.6, 0.6, 0.08), (0, 0.9, 0.51), (150, 100, 62), bevel=0.02)
    for x in (-1.2, 1.2):
        for y in (0.65, 1.15):
            d.box(f"kakimeja{x}{y}", (0.07, 0.07, 0.51), (x, y, 0.255), (120, 80, 50), bevel=0.01)
    # shelf with jars and a lamp
    d.box("rak", (1.6, 0.28, 0.05), (-1.6, 1.45, 1.75), (120, 80, 50), bevel=0.01)
    for i, col in enumerate(((210, 120, 60), (90, 150, 190), (230, 210, 140), (180, 80, 70))):
        d.cyl(f"toples{i}", 0.09, 0.26, (-2.1 + i * 0.32, 1.45, 1.9), col, rough=0.25, bevel=0.02)
        d.cyl(f"tutup{i}", 0.095, 0.04, (-2.1 + i * 0.32, 1.45, 2.04), (200, 60, 50), bevel=0.01)
    # gas stove on the bench, wok on top
    d.box("kompor", (0.62, 0.42, 0.12), (0, 0.9, 0.61), (70, 70, 76), bevel=0.03, rough=0.3)
    d.cyl("tungku", 0.12, 0.04, (0, 0.9, 0.69), (40, 40, 44), metal=0.5)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        d.box(f"dudukan{k}", (0.03, 0.18, 0.04), (math.cos(a) * 0.12, 0.9 + math.sin(a) * 0.12, 0.72),
              (30, 30, 34), bevel=0.005, rot=(0, 0, a + math.pi / 2))
    # blue gas flame ring
    flames = []
    for k in range(14):
        a = k * 2 * math.pi / 14
        f = d.cyl(f"api{k}", 0.018, 0.07, (math.cos(a) * 0.1, 0.9 + math.sin(a) * 0.1, 0.72), (80, 140, 255),
                  r2=0.002, line=0)
        m = d.mat("apibiru", (80, 140, 255), emit=6)
        f.data.materials[0] = m
        flames.append(f)
    O["flames"] = flames
    O["firelight"] = d.point((0, 0.62, 0.73), energy=25, col=(255, 160, 80), radius=0.15)
    wok = bowl("wajan", 0.34, 0.13, (0, 0.9, 0.73), (40, 38, 40), metal=0.7, rough=0.3)
    O["wok"] = wok
    for s in (-1, 1):
        d.box(f"pegangan{s}", (0.14, 0.04, 0.035), (0.31 * s, 0.9, 0.85), (30, 26, 24), bevel=0.01)
    oil_r = math.sqrt(0.34 ** 2 - (0.34 - 0.065) ** 2)
    oil = d.cyl("minyak", oil_r, 0.006, (0, 0.9, 0.795), (240, 170, 50), line=0, rough=0.05)
    oil.data.materials[0] = d.mat("minyak", (200, 120, 30), rough=0.04)
    O["oil"] = oil
    O["oil_z"] = 0.80
    # a bowl of raw kerupuk (small, hard, pinkish) and a basket of fried ones
    jar = d.cyl("toples_kerupuk", 0.15, 0.24, (-0.7, 0.85, 0.67), (210, 230, 240), rough=0.08, bevel=0.02)
    jar.data.materials[0].blend_method = "BLEND"
    jar.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
    raw = []
    for i in range(10):
        a = r.uniform(0, 6.3)
        rr = r.uniform(0, 0.1)
        raw.append(d.cyl(f"mentah{i}", 0.045, 0.012, (-0.7 + math.cos(a) * rr, 0.85 + math.sin(a) * rr,
                                                       0.57 + i * 0.018), (232, 150, 150), line=0.004,
                         rot=(r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 0)))
    O["raw"] = raw
    basket = d.cyl("bakul", 0.26, 0.16, (0.75, 0.85, 0.63), (200, 160, 90), r2=0.2, rough=0.9, bevel=0.02)
    for i in range(7):
        a = r.uniform(0, 6.3)
        rr = r.uniform(0, 0.14)
        d.ball(f"matang{i}", 0.12, (0.75 + math.cos(a) * rr, 0.85 + math.sin(a) * rr, 0.73 + i * 0.012),
               (250, 236, 200), (1, 1, 0.3), rough=0.8, rot=(r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), 0))
    O["basket"] = basket
    return O


def puff_chip(name, loc, f_drop, f_land, f_puff0, f_puff1):
    """One kerupuk: small and hard, dropped into the oil, then it blooms into a big bumpy cracker."""
    ob = d.ball(name, 0.05, loc, (232, 150, 150), (1, 1, 0.22), rough=0.6, line=0.0025, seg=48)
    ob.modifiers["halus"].levels = ob.modifiers["halus"].render_levels = 2
    tex = D.textures.new(name + ".tek", "CLOUDS")
    tex.noise_scale = 0.022
    tex.noise_depth = 1
    tex.noise_basis = "ORIGINAL_PERLIN"
    dp = ob.modifiers.new("gelembung", "DISPLACE")
    dp.texture = tex
    dp.texture_coords = "LOCAL"
    dp.strength = 0.0
    ob.modifiers.move(len(ob.modifiers) - 1, 1)       # bumps before the outline
    m = ob.data.materials[0]
    bsdf = m.node_tree.nodes["Principled BSDF"]
    col = bsdf.inputs["Base Color"]
    return ob, dp, col
