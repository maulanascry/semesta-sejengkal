"""The things a Parodi Pulau story can put in a yard, one 3D model per emoji in tetangga.BENDA.

    root = benda3d.buat("🍉", "nama")      # an empty at the origin; the model stands on z = 0, about 0.2-0.6 tall

Every model is built around the origin (bottom on the floor) and parented to its root, so moving, turning or
scaling the root moves the whole thing. Shapes are simple and a little oversized, like a cartoon, so they read
in a wide shot. BESAR lists the models that need a back slot of the yard (tall or long things).
"""
import math
import random

import bpy

import dunia as d

R = math.radians
BESAR = {"🛶", "🛏️", "🌴", "🪜", "🛞", "🐐", "🏮", "☂️", "🧹", "🪵"}


def _root(name):
    return d.empty(name, (0, 0, 0))


def _ball(n, r, loc, col, root, sc=(1, 1, 1), line=0.008, rough=0.55, seg=24):
    return d.ball(n, r, loc, col, sc, root, rough=rough, line=line, seg=seg)


def _cyl(n, r, h, loc, col, root, rot=(0, 0, 0), r2=None, line=0.006, verts=24, bevel=0.0):
    return d.cyl(n, r, h, loc, col, root, rot=rot, r2=r2, line=line, verts=verts, bevel=bevel)


def _box(n, size, loc, col, root, rot=(0, 0, 0), bevel=0.01, line=0.006):
    return d.box(n, size, loc, col, root, bevel=bevel, line=line, rot=rot)


def _eyes(n, root, x, y, z, gap, r=0.022, look=(0, -1)):
    for s in (-1, 1):
        _ball(f"{n}.mata{s}", r, (x + gap * s, y, z), (255, 255, 255), root, line=0.004, seg=12)
        _ball(f"{n}.biji{s}", r * 0.55, (x + gap * s + look[0] * r * 0.3, y - r * 0.7, z), (25, 20, 24), root,
              line=0, seg=10)


# --- food and plants ----------------------------------------------------------------------------------
def semangka(n):
    rt = _root(n)
    b = _ball(f"{n}.kulit", 0.2, (0, 0, 0.17), (60, 140, 60), rt, (1.25, 1, 0.85))
    b.data.materials[0] = d.stripe_mat("semangka_belang", (70, 150, 64), (30, 90, 40), 7.0, along="X", width=0.45)
    return rt


def kelapa(n):
    rt = _root(n)
    _ball(f"{n}.buah", 0.14, (0, 0, 0.13), (110, 80, 50), rt, (1, 1, 0.95), rough=0.9)
    for k in range(3):
        a = k * 2 * math.pi / 3
        _ball(f"{n}.titik{k}", 0.016, (0.035 * math.cos(a), -0.05 + 0.035 * math.sin(a) * 0.3, 0.24),
              (50, 34, 24), rt, line=0, seg=8)
    return rt


def pisang(n):
    rt = _root(n)
    for k in range(3):
        b = _cyl(f"{n}.buah{k}", 0.03, 0.26, (-0.05 + 0.05 * k, 0, 0.12), (250, 214, 70), rt,
                 rot=(0, R(70 - 10 * k), R(-10 + 10 * k)), r2=0.018)
    _cyl(f"{n}.tangkai", 0.018, 0.08, (-0.12, 0, 0.17), (110, 90, 40), rt, rot=(0, R(70), 0))
    return rt


def mangga(n):
    rt = _root(n)
    _ball(f"{n}.buah", 0.11, (0, 0, 0.1), (250, 170, 50), rt, (1.25, 0.95, 0.9))
    _ball(f"{n}.semu", 0.07, (0.06, -0.03, 0.15), (150, 190, 70), rt, (1, 0.7, 0.5), line=0)
    _cyl(f"{n}.tangkai", 0.01, 0.05, (-0.1, 0, 0.2), (90, 70, 40), rt)
    return rt


def nanas(n):
    rt = _root(n)
    b = _ball(f"{n}.buah", 0.1, (0, 0, 0.13), (230, 170, 50), rt, (1, 1, 1.35))
    b.data.materials[0] = d.stripe_mat("nanas_sisik", (236, 176, 56), (170, 110, 30), 30.0, along="DIAGONAL", width=0.3)
    for k in range(6):
        a = k * math.pi / 3
        _cyl(f"{n}.daun{k}", 0.025, 0.16, (0.03 * math.cos(a), 0.03 * math.sin(a), 0.32), (70, 150, 60), rt,
             rot=(R(25) * math.sin(a), R(25) * math.cos(a), 0), r2=0.002, verts=6)
    return rt


def jagung(n):
    rt = _root(n)
    _ball(f"{n}.biji", 0.05, (0, 0, 0.16), (250, 210, 60), rt, (1, 1, 3.0))
    for s in (-1, 1):
        _ball(f"{n}.klobot{s}", 0.045, (0.04 * s, 0, 0.12), (120, 180, 70), rt, (0.5, 1, 2.6))
    return rt


def cabai(n):
    rt = _root(n)
    for k in range(2):
        _cyl(f"{n}.buah{k}", 0.03, 0.2, (-0.04 + 0.08 * k, 0, 0.04), (220, 40, 30), rt,
             rot=(0, R(90), R(20 * k)), r2=0.004)
        _cyl(f"{n}.tangkai{k}", 0.01, 0.05, (-0.14 + 0.08 * k, 0, 0.05), (70, 130, 50), rt, rot=(0, R(90), 0))
    return rt


def kentang(n):
    rt = _root(n)
    r = random.Random(len(n))
    for k in range(3):
        _ball(f"{n}.umbi{k}", 0.07, (-0.08 + 0.08 * k, r.uniform(-0.03, 0.03), 0.06), (170, 130, 80), rt,
              (1.3, 1, 0.85), rough=0.9)
    return rt


def labu(n):
    rt = _root(n)
    b = _ball(f"{n}.buah", 0.17, (0, 0, 0.15), (240, 130, 40), rt, (1.2, 1.2, 0.9))
    b.data.materials[0] = d.stripe_mat("labu_alur", (244, 140, 46), (200, 96, 24), 9.0, along="X", width=0.25)
    _cyl(f"{n}.tangkai", 0.02, 0.07, (0, 0, 0.32), (90, 110, 50), rt)
    return rt


def nasi(n):
    rt = _root(n)
    _cyl(f"{n}.piring", 0.15, 0.02, (0, 0, 0.01), (240, 240, 235), rt, verts=32)
    _ball(f"{n}.nasi", 0.1, (0, 0, 0.04), (250, 250, 245), rt, (1, 1, 0.8))
    return rt


def donat(n):
    rt = _root(n)
    t = d.torus(f"{n}.roti", 0.07, 0.04, (0, 0, 0.04), (210, 150, 80), rt)
    d.restyle(t, d.mat(f"{n}.roti_m", (210, 150, 80), 0.6))
    t2 = d.torus(f"{n}.gula", 0.07, 0.036, (0, 0, 0.055), (240, 120, 170), rt)
    d.restyle(t2, d.mat(f"{n}.gula_m", (245, 130, 175), 0.4))
    return rt


def telur(n):
    rt = _root(n)
    _ball(f"{n}.cangkang", 0.07, (0, 0, 0.09), (250, 245, 230), rt, (1, 1, 1.3))
    return rt


def wajan_telur(n):
    rt = _root(n)
    _cyl(f"{n}.wajan", 0.17, 0.05, (0, 0, 0.025), (50, 50, 56), rt, r2=0.12, verts=32)
    _cyl(f"{n}.gagang", 0.02, 0.22, (0.26, 0, 0.05), (40, 30, 26), rt, rot=(0, R(90), 0))
    _ball(f"{n}.putih", 0.09, (0, 0, 0.055), (250, 250, 248), rt, (1.1, 1, 0.15), line=0)
    _ball(f"{n}.kuning", 0.035, (0.01, 0, 0.07), (250, 190, 40), rt, (1, 1, 0.6), line=0)
    return rt


def tunas(n):
    rt = _root(n)
    _cyl(f"{n}.tanah", 0.1, 0.05, (0, 0, 0.025), (100, 70, 45), rt, r2=0.08)
    _cyl(f"{n}.batang", 0.01, 0.16, (0, 0, 0.13), (90, 160, 60), rt)
    for s in (-1, 1):
        _ball(f"{n}.daun{s}", 0.045, (0.045 * s, 0, 0.2), (100, 190, 70), rt, (1.3, 0.5, 0.35),
              line=0.004)
    return rt


def palem(n):
    rt = _root(n)
    for k in range(6):
        _cyl(f"{n}.batang{k}", 0.07 - 0.005 * k, 0.4, (0.02 * k, 0, 0.2 + 0.38 * k), (140, 100, 60), rt,
             rot=(0, R(3), 0), r2=0.06 - 0.005 * k)
    top = (0.12, 0, 2.3)
    for k in range(7):
        a = k * 2 * math.pi / 7
        _ball(f"{n}.daun{k}", 0.5, (top[0] + 0.38 * math.cos(a), 0.38 * math.sin(a), top[2] - 0.08),
              (60, 150, 60), rt, (1.0, 0.18, 0.05), line=0.006).rotation_euler = (R(-15), 0, a)
    for k in range(3):
        _ball(f"{n}.kelapa{k}", 0.06, (top[0] + 0.07 * math.cos(k * 2.1), 0.07 * math.sin(k * 2.1), top[2] - 0.12),
              (110, 80, 50), rt, line=0.004)
    return rt


def kayu(n):
    rt = _root(n)
    for k, (y, z) in enumerate(((-0.1, 0.07), (0.1, 0.07), (0, 0.2))):
        _cyl(f"{n}.batang{k}", 0.07, 0.6, (0, y, z), (150, 100, 60), rt, rot=(0, R(90), 0))
        _cyl(f"{n}.ujung{k}", 0.06, 0.005, (0.3, y, z), (220, 180, 120), rt, rot=(0, R(90), 0), line=0)
    return rt


def batu(n):
    rt = _root(n)
    _ball(f"{n}.batu", 0.18, (0, 0, 0.12), (130, 128, 125), rt, (1.3, 1, 0.75), rough=0.95, seg=10)
    return rt


# --- tools and household things -----------------------------------------------------------------------
def ember(n):
    rt = _root(n)
    _cyl(f"{n}.badan", 0.14, 0.24, (0, 0, 0.12), (60, 130, 220), rt, r2=0.11, verts=28)
    _cyl(f"{n}.air", 0.125, 0.005, (0, 0, 0.22), (120, 190, 240), rt, line=0, verts=28)
    d.torus(f"{n}.gagang", 0.13, 0.008, (0, 0, 0.26), (80, 80, 90), rt, rot=(R(90), 0, 0))
    return rt


def cangkul(n):
    rt = _root(n)
    _cyl(f"{n}.gagang", 0.018, 0.75, (0, 0, 0.38), (150, 110, 60), rt, rot=(R(-14), 0, 0))
    _box(f"{n}.mata", (0.16, 0.03, 0.14), (0, -0.1, 0.74), (150, 150, 160), rt, rot=(R(-14), 0, 0))
    return rt


def layangan(n):
    rt = _root(n)
    k = _box(f"{n}.badan", (0.34, 0.01, 0.34), (0, 0, 0.55), (230, 60, 60), rt, rot=(0, R(45), 0))
    k.data.materials[0] = d.stripe_mat("layang_belah", (240, 70, 60), (250, 210, 60), 3.0, along="X", width=0.5)
    _cyl(f"{n}.ekor", 0.01, 0.35, (0, 0, 0.17), (70, 130, 230), rt, line=0)
    _cyl(f"{n}.tiang", 0.008, 0.5, (0.04, 0.02, 0.25), (150, 110, 60), rt, line=0)
    return rt


def tali(n):
    rt = _root(n)
    for k in range(4):
        t = d.torus(f"{n}.lilit{k}", 0.12 - 0.01 * k, 0.014, (0, 0, 0.02 + 0.026 * k), (200, 160, 100), rt)
        d.restyle(t, d.mat("tali_m", (200, 160, 100), 0.9))
    return rt


def perahu(n):
    rt = _root(n)
    hull = _ball(f"{n}.lambung", 0.6, (0, 0, 0.2), (200, 70, 50), rt, (1.0, 0.32, 0.28), line=0.01)
    _box(f"{n}.dek", (1.0, 0.3, 0.03), (0, 0, 0.27), (170, 120, 70), rt)
    _ball(f"{n}.garis", 0.6, (0, 0, 0.23), (250, 240, 220), rt, (1.01, 0.325, 0.08), line=0)
    _cyl(f"{n}.dayung", 0.012, 0.8, (0.1, -0.12, 0.42), (150, 110, 60), rt, rot=(R(70), 0, R(20)))
    return rt


def bata(n):
    rt = _root(n)
    for k, (x, z, a) in enumerate(((-0.11, 0.045, 0), (0.11, 0.045, 0), (0, 0.135, 12))):
        _box(f"{n}.bata{k}", (0.2, 0.1, 0.09), (x, 0, z), (190, 80, 50), rt, rot=(0, 0, R(a)))
    return rt


def garam(n):
    rt = _root(n)
    _cyl(f"{n}.toples", 0.09, 0.2, (0, 0, 0.1), (240, 240, 245), rt, verts=24)
    _cyl(f"{n}.tutup", 0.095, 0.04, (0, 0, 0.22), (220, 60, 60), rt, verts=24)
    _box(f"{n}.label", (0.14, 0.005, 0.07), (0, -0.09, 0.1), (60, 120, 220), rt, line=0)
    return rt


def panci(n):
    rt = _root(n)
    _cyl(f"{n}.badan", 0.17, 0.18, (0, 0, 0.09), (170, 170, 180), rt, verts=32)
    _cyl(f"{n}.tutup", 0.175, 0.02, (0, 0, 0.19), (150, 150, 160), rt, verts=32)
    _ball(f"{n}.pegangan", 0.03, (0, 0, 0.22), (40, 30, 26), rt, line=0.004)
    for s in (-1, 1):
        _box(f"{n}.kuping{s}", (0.07, 0.03, 0.025), (0.2 * s, 0, 0.15), (40, 30, 26), rt)
    return rt


def pancing(n):
    rt = _root(n)
    _cyl(f"{n}.joran", 0.012, 1.0, (0.1, 0, 0.45), (120, 80, 40), rt, rot=(0, R(25), 0), r2=0.004)
    _cyl(f"{n}.gulungan", 0.04, 0.04, (-0.06, -0.03, 0.12), (60, 60, 70), rt, rot=(R(90), 0, 0))
    _cyl(f"{n}.senar", 0.002, 0.5, (0.32, 0, 0.66), (240, 240, 240), rt, line=0)
    return rt


def kasur(n):
    rt = _root(n)
    _box(f"{n}.kasur", (0.95, 0.6, 0.16), (0, 0, 0.08), (240, 240, 250), rt, bevel=0.04)
    s = _box(f"{n}.sprei", (0.96, 0.61, 0.05), (0, 0, 0.15), (120, 170, 230), rt, bevel=0.02, line=0)
    s.data.materials[0] = d.stripe_mat("sprei_m", (130, 180, 236), (240, 240, 250), 12.0, along="X", width=0.4)
    _ball(f"{n}.bantal", 0.15, (-0.32, 0, 0.21), (250, 250, 250), rt, (0.7, 1.4, 0.4))
    return rt


def es(n):
    rt = _root(n)
    for k, (x, y, z) in enumerate(((-0.07, 0, 0.06), (0.07, 0.02, 0.06), (0, 0, 0.18))):
        _box(f"{n}.balok{k}", (0.12, 0.12, 0.12), (x, y, z), (200, 235, 250), rt, rot=(0, 0, R(10 * k)), bevel=0.02)
    return rt


def guci(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.17, (0, 0, 0.18), (170, 90, 50), rt, (1, 1, 1.1))
    _cyl(f"{n}.leher", 0.08, 0.1, (0, 0, 0.36), (170, 90, 50), rt, r2=0.1)
    _cyl(f"{n}.motif", 0.172, 0.03, (0, 0, 0.2), (230, 200, 120), rt, line=0)
    return rt


def keranjang(n):
    rt = _root(n)
    b = _cyl(f"{n}.badan", 0.18, 0.18, (0, 0, 0.09), (190, 150, 80), rt, r2=0.15, verts=28)
    b.data.materials[0] = d.stripe_mat("anyaman_k", (200, 160, 90), (150, 110, 56), 30.0, along="DIAGONAL", width=0.5)
    d.torus(f"{n}.gagang", 0.15, 0.012, (0, 0, 0.2), (150, 110, 56), rt, rot=(R(90), 0, 0))
    return rt


def payung(n):
    rt = _root(n)
    top = d.dome(f"{n}.kain", 0.45, (0, 0, 1.0), (230, 60, 70), (1, 1, 0.55), rt)
    top.data.materials[0] = d.stripe_mat("payung_m", (236, 70, 70), (250, 240, 240), 4.0, along="X", width=0.5)
    _cyl(f"{n}.gagang", 0.012, 1.0, (0, 0, 0.5), (60, 50, 50), rt)
    return rt


def sapu(n):
    rt = _root(n)
    _cyl(f"{n}.gagang", 0.016, 0.9, (0, 0, 0.6), (190, 150, 90), rt, rot=(R(-8), 0, 0))
    _cyl(f"{n}.lidi", 0.14, 0.22, (0, 0.02, 0.11), (200, 170, 90), rt, r2=0.025, verts=16)
    return rt


def tangga(n):
    rt = _root(n)
    for s in (-1, 1):
        _cyl(f"{n}.tiang{s}", 0.025, 1.5, (0.2 * s, 0, 0.75), (180, 140, 80), rt, rot=(R(-10), 0, 0))
    for k in range(5):
        z = 0.2 + 0.28 * k
        _cyl(f"{n}.anak{k}", 0.018, 0.42, (0, -0.0 + z * math.tan(R(10)) * -1, z), (170, 130, 70), rt,
             rot=(0, R(90), 0))
    return rt


def senter(n):
    rt = _root(n)
    _cyl(f"{n}.badan", 0.04, 0.2, (0, 0, 0.04), (60, 60, 70), rt, rot=(0, R(90), 0))
    _cyl(f"{n}.kepala", 0.055, 0.06, (0.12, 0, 0.055), (230, 200, 60), rt, rot=(0, R(90), 0), r2=0.045)
    _cyl(f"{n}.lampu", 0.045, 0.005, (0.155, 0, 0.055), (255, 250, 200), rt, rot=(0, R(90), 0), line=0)
    return rt


def lilin(n):
    rt = _root(n)
    _cyl(f"{n}.tatakan", 0.08, 0.02, (0, 0, 0.01), (200, 170, 80), rt)
    _cyl(f"{n}.batang", 0.035, 0.2, (0, 0, 0.12), (250, 245, 230), rt)
    f = _ball(f"{n}.api", 0.025, (0, 0, 0.25), (255, 190, 60), rt, (1, 1, 1.8), line=0)
    f.data.materials[0] = d.mat("api_lilin", (255, 190, 60), 0.5, emit=4.0)
    return rt


def radio(n):
    rt = _root(n)
    _box(f"{n}.badan", (0.32, 0.12, 0.2), (0, 0, 0.1), (170, 60, 50), rt, bevel=0.02)
    _cyl(f"{n}.speaker", 0.06, 0.01, (-0.07, -0.062, 0.1), (60, 50, 50), rt, rot=(R(90), 0, 0))
    _box(f"{n}.tombol", (0.08, 0.01, 0.05), (0.08, -0.062, 0.12), (230, 220, 180), rt, line=0)
    _cyl(f"{n}.antena", 0.005, 0.3, (0.12, 0, 0.32), (180, 180, 190), rt, rot=(0, R(-20), 0), line=0)
    return rt


def benang(n):
    rt = _root(n)
    b = _ball(f"{n}.gulung", 0.1, (0, 0, 0.1), (230, 90, 140), rt)
    b.data.materials[0] = d.stripe_mat("benang_m", (236, 96, 146), (190, 60, 110), 20.0, along="DIAGONAL", width=0.4)
    _cyl(f"{n}.jarum", 0.004, 0.24, (0.03, 0, 0.16), (200, 200, 210), rt, rot=(0, R(40), 0), line=0)
    return rt


def lampion(n):
    rt = _root(n)
    _cyl(f"{n}.tiang", 0.015, 1.3, (0, 0, 0.65), (110, 80, 50), rt)
    l = _ball(f"{n}.lampion", 0.13, (0.12, 0, 1.12), (230, 50, 40), rt, (1, 1, 1.25))
    l.data.materials[0] = d.mat("lampion_m", (235, 60, 45), 0.5, emit=1.2)
    _box(f"{n}.lengan", (0.14, 0.02, 0.02), (0.06, 0, 1.3), (110, 80, 50), rt)
    return rt


def ban(n):
    rt = _root(n)
    t = d.torus(f"{n}.ban", 0.2, 0.08, (0, 0, 0.28), (40, 40, 44), rt, rot=(R(90), 0, 0))
    d.restyle(t, d.mat("ban_m", (40, 40, 44), 0.9))
    _cyl(f"{n}.velg", 0.13, 0.05, (0, 0, 0.28), (180, 180, 190), rt, rot=(R(90), 0, 0))
    return rt


def balon(n):
    rt = _root(n)
    r = random.Random(len(n) * 3)
    cols = ((240, 70, 80), (250, 200, 50), (80, 160, 240))
    for k in range(3):
        _ball(f"{n}.balon{k}", 0.1, (-0.1 + 0.1 * k, r.uniform(-0.03, 0.03), 0.75 + 0.08 * (k % 2)), cols[k], rt,
              (1, 1, 1.2), rough=0.25)
        _cyl(f"{n}.tali{k}", 0.003, 0.65, (-0.05 + 0.05 * k, 0, 0.33), (240, 240, 240), rt,
             rot=(0, R(-8 + 8 * k), 0), line=0)
    return rt


def ledakan(n):
    """💥: a spiky yellow-orange burst."""
    rt = _root(n)
    _ball(f"{n}.inti", 0.12, (0, 0, 0.25), (255, 220, 60), rt, line=0.006)
    for k in range(10):
        a = k * 2 * math.pi / 10
        c = (250, 120, 40) if k % 2 else (255, 200, 60)
        _cyl(f"{n}.duri{k}", 0.06, 0.22, (0.15 * math.cos(a), 0, 0.25 + 0.15 * math.sin(a)), c, rt,
             rot=(0, -a + R(90), 0), r2=0.002, verts=6)
    return rt


def tetes(n):
    rt = _root(n)
    _ball(f"{n}.bawah", 0.07, (0, 0, 0.08), (90, 170, 240), rt, line=0.006)
    _cyl(f"{n}.atas", 0.068, 0.12, (0, 0, 0.17), (90, 170, 240), rt, r2=0.002, line=0.006)
    return rt


def kerang(n):
    rt = _root(n)
    s = d.dome(f"{n}.cangkang", 0.12, (0, 0, 0.0), (250, 200, 180), (1, 0.9, 0.6), rt)
    s.data.materials[0] = d.stripe_mat("kerang_m", (252, 210, 190), (230, 150, 130), 14.0, along="X", width=0.3)
    return rt


# --- animals: round bodies, dot eyes ------------------------------------------------------------------
def ayam(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.13, (0, 0, 0.2), (250, 250, 245), rt, (1.1, 0.9, 0.95))
    _ball(f"{n}.kepala", 0.08, (0.08, -0.02, 0.36), (250, 250, 245), rt)
    _ball(f"{n}.jengger", 0.035, (0.08, -0.02, 0.45), (230, 40, 40), rt, (0.6, 1.3, 1))
    _cyl(f"{n}.paruh", 0.022, 0.05, (0.08, -0.1, 0.35), (250, 180, 40), rt, rot=(R(90), 0, 0), r2=0.002)
    _ball(f"{n}.ekor", 0.07, (-0.13, 0, 0.28), (240, 240, 235), rt, (0.6, 0.7, 1.2))
    for s in (-1, 1):
        _cyl(f"{n}.kaki{s}", 0.012, 0.1, (0.02 * s, 0, 0.05), (250, 170, 40), rt)
    _eyes(n, rt, 0.08, -0.06, 0.38, 0.035, 0.016)
    return rt


def bebek(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.13, (0, 0, 0.14), (250, 250, 250), rt, (1.25, 0.9, 0.85))
    _ball(f"{n}.kepala", 0.08, (0.12, -0.02, 0.3), (250, 250, 250), rt)
    _ball(f"{n}.paruh", 0.04, (0.12, -0.1, 0.28), (250, 160, 40), rt, (0.9, 1.3, 0.4))
    _eyes(n, rt, 0.12, -0.06, 0.32, 0.035, 0.016)
    return rt


def kambing(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.22, (0, 0, 0.42), (240, 236, 225), rt, (1.35, 0.85, 0.85))
    _ball(f"{n}.kepala", 0.11, (0.3, -0.02, 0.6), (240, 236, 225), rt, (1.1, 0.9, 0.95))
    for s in (-1, 1):
        _cyl(f"{n}.tanduk{s}", 0.02, 0.12, (0.27, 0.04 * s, 0.72), (150, 130, 110), rt, rot=(0, R(-30), 0),
             r2=0.004)
        for t in (-1, 1):
            _cyl(f"{n}.kaki{s}{t}", 0.03, 0.3, (0.18 * t, 0.08 * s, 0.15), (220, 214, 200), rt)
    _ball(f"{n}.jenggot", 0.03, (0.37, -0.04, 0.5), (200, 196, 186), rt, (0.7, 0.7, 1.4), line=0)
    _eyes(n, rt, 0.34, -0.1, 0.64, 0.045, 0.02)
    return rt


def ikan(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.13, (0, 0, 0.08), (110, 160, 210), rt, (1.5, 0.45, 0.7))
    _cyl(f"{n}.ekor", 0.08, 0.08, (-0.22, 0, 0.08), (90, 140, 200), rt, rot=(0, R(90), 0), r2=0.002, verts=4)
    _ball(f"{n}.mata", 0.02, (0.13, -0.05, 0.1), (255, 255, 255), rt, line=0.004, seg=10)
    _ball(f"{n}.biji", 0.011, (0.135, -0.065, 0.1), (25, 20, 24), rt, line=0, seg=8)
    return rt


def kepiting(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.13, (0, 0, 0.09), (230, 80, 50), rt, (1.3, 1, 0.55))
    for s in (-1, 1):
        _ball(f"{n}.capit{s}", 0.055, (0.2 * s, -0.08, 0.12), (230, 80, 50), rt, (1.2, 0.8, 0.8))
        for k in range(3):
            _cyl(f"{n}.kaki{s}{k}", 0.01, 0.12, (0.14 * s, 0.05 - 0.05 * k, 0.04), (210, 70, 40), rt,
                 rot=(0, R(60 * s), 0), line=0.003)
        _cyl(f"{n}.tangkai{s}", 0.008, 0.07, (0.04 * s, -0.08, 0.17), (210, 70, 40), rt, line=0)
    _eyes(n, rt, 0.0, -0.08, 0.2, 0.04, 0.018)
    return rt


def katak(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.12, (0, 0, 0.09), (90, 180, 70), rt, (1.1, 1, 0.75))
    for s in (-1, 1):
        _ball(f"{n}.matabulat{s}", 0.04, (0.05 * s, -0.04, 0.17), (90, 180, 70), rt, line=0.004)
        _ball(f"{n}.kaki{s}", 0.05, (0.1 * s, 0.03, 0.03), (80, 160, 60), rt, (1, 1.4, 0.5), line=0.004)
    _eyes(n, rt, 0.0, -0.07, 0.19, 0.05, 0.022)
    _ball(f"{n}.mulut", 0.06, (0, -0.1, 0.09), (60, 120, 50), rt, (1.2, 0.2, 0.15), line=0)
    return rt


def cacing(n):
    rt = _root(n)
    for k in range(6):
        _ball(f"{n}.ruas{k}", 0.03, (-0.12 + 0.05 * k, 0.03 * math.sin(k), 0.03), (230, 140, 150), rt,
              line=0.003, seg=10)
    return rt


def tikus(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.09, (0, 0, 0.08), (150, 150, 160), rt, (1.4, 0.9, 0.8))
    _ball(f"{n}.kepala", 0.06, (0.12, -0.01, 0.1), (150, 150, 160), rt, (1.2, 1, 0.9))
    for s in (-1, 1):
        _ball(f"{n}.kuping{s}", 0.035, (0.1, 0.04 * s, 0.16), (240, 170, 180), rt, (0.4, 1, 1), line=0.003)
    _cyl(f"{n}.ekor", 0.006, 0.2, (-0.2, 0, 0.06), (240, 170, 180), rt, rot=(0, R(70), 0), line=0)
    _eyes(n, rt, 0.16, -0.04, 0.12, 0.025, 0.012)
    return rt


def lebah(n):
    rt = _root(n)
    b = _ball(f"{n}.badan", 0.07, (0, 0, 0.3), (250, 200, 40), rt, (1.3, 1, 1))
    b.data.materials[0] = d.stripe_mat("lebah_m", (250, 200, 40), (40, 30, 30), 14.0, along="X", width=0.45)
    for s in (-1, 1):
        w = _ball(f"{n}.sayap{s}", 0.05, (0, 0.06 * s, 0.38), (230, 240, 255), rt, (0.8, 0.6, 0.2), line=0.003)
    _eyes(n, rt, 0.08, -0.04, 0.32, 0.025, 0.012)
    return rt


def jangkrik(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.06, (0, 0, 0.06), (90, 70, 40), rt, (1.8, 0.8, 0.7))
    for s in (-1, 1):
        _cyl(f"{n}.kaki{s}", 0.01, 0.14, (-0.04, 0.05 * s, 0.08), (80, 60, 36), rt, rot=(0, R(-50), 0), line=0.003)
        _cyl(f"{n}.antena{s}", 0.003, 0.16, (0.15, 0.02 * s, 0.1), (80, 60, 36), rt, rot=(0, R(70), 0), line=0)
    return rt


def siput(n):
    rt = _root(n)
    _ball(f"{n}.badan", 0.05, (0, 0, 0.03), (200, 190, 150), rt, (2.4, 0.8, 0.6))
    c = _ball(f"{n}.rumah", 0.08, (-0.02, 0, 0.11), (190, 120, 70), rt, (1, 0.7, 1))
    c.data.materials[0] = d.stripe_mat("siput_m", (196, 126, 76), (130, 80, 44), 16.0, along="X", width=0.3)
    _eyes(n, rt, 0.11, -0.02, 0.1, 0.02, 0.012)
    return rt


TABEL = {
    "🍉": semangka, "🪣": ember, "⛏️": cangkul, "🪁": layangan, "🪢": tali, "🥥": kelapa, "🐔": ayam,
    "🛶": perahu, "🧱": bata, "🧂": garam, "🥘": panci, "🍩": donat, "🎣": pancing, "🪱": cacing,
    "🦀": kepiting, "🐸": katak, "🛏️": kasur, "🐟": ikan, "🧊": es, "🌱": tunas, "🏺": guci, "💥": ledakan,
    "💧": tetes, "🍌": pisang, "🥚": telur, "🐭": tikus, "🐐": kambing, "🦆": bebek, "🌴": palem, "🪵": kayu,
    "🎈": balon, "🧺": keranjang, "🌽": jagung, "🍚": nasi, "🥭": mangga, "🐚": kerang, "☂️": payung,
    "🧹": sapu, "🪜": tangga, "🔦": senter, "🕯️": lilin, "📻": radio, "🍳": wajan_telur, "🧶": benang,
    "🐝": lebah, "🦗": jangkrik, "🐌": siput, "🌶️": cabai, "🍍": nanas, "🥔": kentang, "🎃": labu,
    "🏮": lampion, "🪨": batu, "🛞": ban,
}
HEWAN = {"🐔", "🦀", "🐸", "🐟", "🐭", "🐐", "🦆", "🐝", "🦗", "🐌", "🪱"}


def buat(ch, name):
    """Build the model for one emoji; unknown emoji fall back to a wooden crate."""
    f = TABEL.get(ch)
    if f is None:
        rt = _root(name)
        _box(f"{name}.peti", (0.3, 0.3, 0.3), (0, 0, 0.15), (170, 120, 70), rt)
        return rt
    return f(name)
