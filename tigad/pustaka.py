"""Props that more than one story can use, each built at the origin and then placed:

motor(name, loc, ...)   a scooter (motor matic); wheels turn, the headlight switches, the engine can glow
kucing(name, loc, ...)  a village cat with poses (berdiri, tidur, duduk) and moves (jalan, lompat, napas)
termal(...)             colour sets that turn a motor or a cat into a thermal-camera picture
beam, puff, pop_text    effects: a dotted ray of light, a puff of steam, a word that pops up facing the camera

Heading: a prop's local +x is its front; facing=a turns it so the front points along (cos a, sin a).
"""
import math
import random

import bpy
from mathutils import Vector

import dunia as d
import gerak as g

R = math.radians

TERMAL_PANAS = {"body": ((255, 120, 40), 1.4), "seat": ((240, 70, 50), 1.2), "engine": ((255, 246, 190), 3.0),
                "metal": ((200, 40, 110), 0.8), "wheel": ((110, 30, 150), 0.6), "dark": ((140, 30, 140), 0.7),
                "light": ((255, 160, 60), 1.0), "tail": ((255, 120, 40), 1.0)}
TERMAL_DINGIN = {"body": ((40, 70, 200), 0.6), "seat": ((50, 60, 190), 0.6), "engine": ((60, 110, 220), 0.7),
                 "metal": ((40, 50, 170), 0.5), "wheel": ((30, 30, 140), 0.4), "dark": ((30, 30, 140), 0.4),
                 "light": ((60, 90, 210), 0.5), "tail": ((50, 70, 200), 0.5)}
KUCING_TERMAL = {"fur": ((255, 236, 140), 2.2), "stripe": ((255, 190, 80), 2.2), "belly": ((255, 250, 200), 2.6),
                 "ear": ((255, 150, 60), 1.6), "dark": ((200, 60, 60), 1.0)}


def _m(pal, part, name, col, rough=0.5, metal=0.0):
    """The material for a part: the normal colour, or the palette's emissive colour."""
    if pal and part in pal:
        pc, em = pal[part]
        return d.mat(f"{name}.{part}", pc, 0.6, emit=em)
    return d.mat(f"{name}.{part}", col, rough, metal=metal)


def _paint(ob, m):
    d.restyle(ob, m)
    return ob


def _place(root, loc, facing, s):
    root.location = loc
    root.rotation_euler = (0, 0, facing)
    root.scale = (s, s, s)


# --- scooter ---------------------------------------------------------------------------------------
def motor(name, loc, col=(200, 45, 55), facing=0.0, s=1.0, pal=None):
    """A scooter about 1.8 long at s=1, seat top at 0.74*s. Returns a dict of handy parts:
    root, wheels (two empties that turn about y), seat (object), seat_top (local z), engine (object),
    lamp (point light), lamp_bulb, horn (local point by the handlebar), gap (local point by the engine)."""
    M = {}
    root = d.empty(name, (0, 0, 0))
    M["root"] = root
    body = _m(pal, "body", name, col, 0.35)
    stripe = _m(pal, "body", name + "s", (245, 245, 240), 0.35) if not pal else body
    dark = _m(pal, "dark", name, (36, 36, 40), 0.6)
    metal = _m(pal, "metal", name, (190, 194, 200), 0.25, metal=0.6)
    tyre = _m(pal, "wheel", name, (28, 28, 30), 0.8)
    M["wheels"] = []
    for k, wx in (("depan", 0.62), ("belakang", -0.6)):
        w = d.empty(f"{name}.roda_{k}", (wx, 0, 0.21), root)
        _paint(d.torus(f"{name}.ban_{k}", 0.16, 0.055, (wx, 0, 0.21), (28, 28, 30), w, rot=(R(90), 0, 0)), tyre)
        _paint(d.cyl(f"{name}.velg_{k}", 0.11, 0.07, (wx, 0, 0.21), (190, 194, 200), w, rot=(R(90), 0, 0),
                     verts=24, line=0.004), metal)
        for j in range(3):                       # spokes, so you can see it turn
            _paint(d.box(f"{name}.jari_{k}{j}", (0.2, 0.08, 0.025), (wx, 0, 0.21), (60, 60, 64), w, bevel=0.005,
                         line=0.002, rot=(0, R(60 * j), 0)), dark)
        M["wheels"].append(w)
    # front: fender, fork, leg shield, nose with headlight, handlebar
    _paint(d.dome(f"{name}.spakbor", 0.2, (0.62, 0, 0.26), col, (1.1, 0.5, 0.8), root), body)
    _paint(d.cyl(f"{name}.garpu", 0.03, 0.78, (0.54, 0, 0.58), (190, 194, 200), root, rot=(0, R(-13), 0), verts=12,
                 line=0.004), metal)
    _paint(d.ball(f"{name}.tameng", 0.4, (0.36, 0, 0.62), col, (0.28, 0.62, 1.05), root, line=0.007, rough=0.35,
                  rot=(0, R(-14), 0)), body)
    _paint(d.ball(f"{name}.list", 0.4, (0.355, 0, 0.62), (245, 245, 240), (0.25, 0.64, 0.08), root, line=0.004,
                  rot=(0, R(-14), 0)), stripe)
    _paint(d.ball(f"{name}.batok", 0.16, (0.46, 0, 1.04), col, (1.05, 1.4, 0.72), root, line=0.006, rough=0.35),
           body)
    lamp_m = _m(pal, "light", name + "lampu", (255, 250, 220), 0.2)
    bulb = d.ball(f"{name}.lampu", 0.075, (0.6, 0, 1.03), (255, 250, 220), (0.5, 1.3, 0.8), root, line=0.004)
    _paint(bulb, lamp_m)
    M["lamp_bulb"] = bulb
    _paint(d.cyl(f"{name}.stang", 0.022, 0.74, (0.43, 0, 1.13), (60, 60, 64), root, rot=(R(90), 0, 0), verts=12,
                 line=0.004), dark)
    for sy in (-1, 1):
        _paint(d.cyl(f"{name}.grip{sy}", 0.032, 0.13, (0.43, 0.34 * sy, 1.13), (30, 30, 32), root, rot=(R(90), 0, 0),
                     verts=12, line=0.004), dark)
        _paint(d.cyl(f"{name}.tangkai_spion{sy}", 0.008, 0.12, (0.42, 0.2 * sy, 1.2), (60, 60, 64), root,
                     rot=(R(-20 * sy), 0, 0), verts=8, line=0.002), dark)
        _paint(d.ball(f"{name}.spion{sy}", 0.04, (0.42, 0.23 * sy, 1.27), (60, 60, 64), (0.35, 1.0, 0.7), root,
                      line=0.004), dark)
    M["horn"] = (0.47, -0.22, 1.15)
    # floorboard, rear body, seat, tail light
    _paint(d.box(f"{name}.dek", (0.5, 0.36, 0.07), (0.05, 0, 0.27), (40, 40, 44), root, bevel=0.02, line=0.005),
           dark)
    _paint(d.ball(f"{name}.bodi", 0.4, (-0.42, 0, 0.5), col, (1.12, 0.52, 0.5), root, line=0.008, rough=0.35), body)
    _paint(d.ball(f"{name}.list2", 0.4, (-0.42, 0, 0.47), (245, 245, 240), (1.08, 0.53, 0.06), root, line=0.004),
           stripe)
    seat = d.box(f"{name}.jok", (0.7, 0.34, 0.12), (-0.34, 0, 0.72), (44, 40, 42), root, bevel=0.055, line=0.007,
                 rough=0.7)
    _paint(seat, _m(pal, "seat", name, (44, 40, 42), 0.7))
    M["seat"] = seat
    M["seat_top"] = 0.78
    tail = d.box(f"{name}.stop", (0.06, 0.2, 0.07), (-0.8, 0, 0.62), (220, 40, 40), root, bevel=0.02, line=0.004)
    _paint(tail, _m(pal, "tail", name + "stop", (230, 40, 40), 0.3))
    # the engine sits low on the camera side of the rear wheel, with the exhaust on the far side
    eng = d.box(f"{name}.mesin", (0.48, 0.12, 0.2), (-0.38, -0.2, 0.25), (150, 154, 160), root, bevel=0.05,
                line=0.006, rough=0.4)
    _paint(eng, _m(pal, "engine", name + "mesin", (150, 154, 160), 0.4, metal=0.3))
    M["engine"] = eng
    for j in range(4):                             # cooling fins
        _paint(d.box(f"{name}.sirip{j}", (0.025, 0.02, 0.16), (-0.24 - j * 0.06, -0.265, 0.26), (120, 124, 130),
                     root, bevel=0.005, line=0.002), _m(pal, "engine", name + "mesin", (120, 124, 130), 0.4))
    _paint(d.cyl(f"{name}.knalpot", 0.055, 0.42, (-0.55, 0.22, 0.24), (120, 120, 126), root, rot=(0, R(90), 0),
                 verts=16, line=0.004, metal=0.5), metal)
    M["gap"] = (-0.15, -0.24, 0.32)
    if not pal:
        lamp = d.point((0.75, 0, 0.92), energy=0, col=(255, 244, 210), radius=0.05, name=f"{name}.sorot")
        d.keep(lamp, root)
        M["lamp"] = lamp
    _place(root, loc, facing, s)
    return M


def ride(M, f0, f1, p0, p1, extra=()):
    """Roll the scooter from p0 to p1 (world x, y), easing in to a stop; wheels turn with the distance.
    extra: other roots (the rider) that move with it by the same offset."""
    root = M["root"]
    s = root.scale[0]
    z = root.location.z
    d.key(root, f0, location=(p0[0], p0[1], z))
    d.key(root, f1, location=(p1[0], p1[1], z))
    dist = math.dist(p0, p1)
    for w in M["wheels"]:
        d.key(w, f0, rotation_euler=(0, 0, 0))
        d.key(w, f1, rotation_euler=(0, dist / (0.21 * s), 0))
    for ob, off in extra:
        oz = ob.location.z
        d.key(ob, f0, location=(p0[0] + off[0], p0[1] + off[1], oz))
        d.key(ob, f1, location=(p1[0] + off[0], p1[1] + off[1], oz))


def lamp(M, f, on, energy=60):
    """Switch the headlight at frame f."""
    if "lamp" not in M:
        return
    li = M["lamp"].data
    li.energy = 0 if on else energy
    li.keyframe_insert("energy", frame=f - 1)
    li.energy = energy if on else 0
    li.keyframe_insert("energy", frame=f)
    node = M["lamp_bulb"].data.materials[0].node_tree.nodes["Principled BSDF"]
    node.inputs["Emission Color"].default_value = d.srgb((255, 244, 200))
    inp = node.inputs["Emission Strength"]
    inp.default_value = 0.0 if on else 4.0
    inp.keyframe_insert("default_value", frame=f - 1)
    inp.default_value = 4.0 if on else 0.0
    inp.keyframe_insert("default_value", frame=f)


def glow(ob, col, keys):
    """Animate an object's emission: keys [(frame, strength), ...]. Gives the object its own material."""
    m = ob.data.materials[0].copy()
    m.name = ob.name + ".nyala"
    ob.data.materials[0] = m
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Emission Color"].default_value = d.srgb(col)
    inp = node.inputs["Emission Strength"]
    for f, v in keys:
        inp.default_value = v
        inp.keyframe_insert("default_value", frame=f)
    return m


def world_point(M, local):
    """A point given in the prop's local frame, in world space."""
    from mathutils import Vector
    bpy.context.view_layer.update()
    return M["root"].matrix_world @ Vector(local)


# --- cat -------------------------------------------------------------------------------------------
def kucing(name, loc, facing=0.0, s=1.0, fur=(236, 150, 66), stripe=(196, 104, 36), belly=(252, 238, 218),
           pal=None, seed=3):
    """A chibi village cat, about 0.46 long and 0.45 to the ear tips at s=1. Returns a dict:
    root, body (pivot for the whole body), head, eyes, pupils, lids (eye scale), legs [fl, fr, bl, br],
    tail [segments], mouth."""
    K = {}
    root = d.empty(name, (0, 0, 0))
    K["root"] = root
    bg = d.empty(name + ".badang", (0, 0, 0.2), root)
    K["body"] = bg
    furm = _m(pal, "fur", name, fur, 0.9)
    if not pal:
        furm = d.stripe_mat(name + ".loreng", fur, stripe, 30.0, along="X", width=0.42)
    bellym = _m(pal, "belly", name, belly, 0.9)
    dark = _m(pal, "dark", name, (40, 26, 22), 0.4)
    earin = _m(pal, "ear", name + "telinga", (240, 160, 160), 0.8)
    _paint(d.ball(name + ".badan", 0.12, (0, 0, 0.2), fur, (1.65, 1.0, 0.92), bg, rough=0.9, line=0.006), furm)
    _paint(d.ball(name + ".dada", 0.075, (0.12, 0, 0.17), belly, (0.8, 1.0, 1.1), bg, rough=0.9, line=0.004),
           bellym)
    # legs: pivots at the top, a leg and a white paw hang below
    K["legs"] = []
    for nm, lx, ly in (("dk", 0.12, -0.055), ("dka", 0.12, 0.055), ("bk", -0.12, -0.06), ("bka", -0.12, 0.06)):
        lg = d.empty(f"{name}.kaki_{nm}", (lx, ly, 0.17), bg)
        _paint(d.cyl(f"{name}.betis_{nm}", 0.032, 0.14, (lx, ly, 0.1), fur, lg, verts=12, line=0.004), furm)
        _paint(d.ball(f"{name}.telapak_{nm}", 0.036, (lx + 0.01, ly, 0.03), belly, (1.2, 1.0, 0.7), lg,
                      line=0.004), bellym)
        K["legs"].append(lg)
    # head
    hd = d.empty(name + ".leher", (0.17, 0, 0.27), bg)
    K["head"] = hd
    _paint(d.ball(name + ".kepala", 0.11, (0.23, 0, 0.33), fur, (0.95, 1.08, 0.9), hd, rough=0.9, line=0.006),
           furm)
    _paint(d.ball(name + ".moncong", 0.05, (0.31, 0, 0.3), belly, (0.7, 1.2, 0.75), hd, rough=0.9, line=0.004),
           bellym)
    for sy in (-1, 1):
        _paint(d.cyl(f"{name}.telinga{sy}", 0.048, 0.08, (0.21, 0.065 * sy, 0.43), fur, hd, r2=0.004, verts=16,
                     line=0.005, rot=(R(-14 * sy), R(-8), 0)), furm)
        _paint(d.cyl(f"{name}.telinga_dalam{sy}", 0.028, 0.05, (0.225, 0.064 * sy, 0.42), (240, 160, 160), hd,
                     r2=0.003, verts=12, line=0, rot=(R(-14 * sy), R(-8), 0)), earin)
    K["eyes"], K["pupils"] = [], []
    for sy in (-1, 1):
        eg = d.empty(f"{name}.mata{sy}", (0.31, 0.045 * sy, 0.35), hd)
        _paint(d.ball(f"{name}.putih{sy}", 0.03, (0.31, 0.045 * sy, 0.35), (215, 230, 120), (0.5, 1.0, 1.15), eg,
                      line=0.004, rough=0.2), _m(pal, "fur", name + "mata", (215, 230, 120), 0.2))
        pg = d.empty(f"{name}.biji{sy}", (0.325, 0.045 * sy, 0.35), eg)
        _paint(d.ball(f"{name}.pupil{sy}", 0.022, (0.325, 0.045 * sy, 0.35), (20, 18, 16), (0.4, 0.45, 1.15), pg,
                      line=0, rough=0.1), dark)
        d.ball(f"{name}.kilau{sy}", 0.007, (0.334, 0.045 * sy + 0.008, 0.365), (255, 255, 255), parent=pg,
               line=0, rough=0.05)
        K["eyes"].append(eg)
        K["pupils"].append(pg)
    _paint(d.ball(name + ".hidung", 0.014, (0.345, 0, 0.318), (230, 120, 130), (0.8, 1.2, 0.8), hd, line=0.002),
           earin)
    mg = d.empty(name + ".mulutg", (0.335, 0, 0.29), hd)
    _paint(d.ball(name + ".mulut", 0.012, (0.335, 0, 0.29), (90, 30, 34), (0.5, 1.4, 0.5), mg, line=0.002), dark)
    K["mouth"] = mg
    wm = d.mat("kumis_kucing", (250, 250, 245), 0.5)
    for sy in (-1, 1):
        for j in (-1, 0, 1):
            wk = d.cyl(f"{name}.kumis{sy}{j}", 0.0025, 0.12, (0.33, 0.085 * sy, 0.305 + j * 0.012), (250, 250, 245),
                       hd, rot=(R(90), R(8 * j), 0), verts=6, line=0)
            d.restyle(wk, wm)
    # tail: a chain of pivots so it can curl round the body
    K["tail"] = []
    parent = bg
    n, L = 7, 0.05
    for i in range(n):
        x = -0.18 - L * i
        tg = d.empty(f"{name}.ekor{i}", (x, 0, 0.23), parent)
        _paint(d.ball(f"{name}.ruas{i}", 0.03 * (1 - i * 0.05), (x - L / 2, 0, 0.23), fur, (1.1, 1, 1), tg,
                      line=0.004, seg=16), furm)
        K["tail"].append(tg)
        parent = tg
    _place(root, loc, facing, s)
    pose(K, 1, "berdiri")
    return K


POSES = {
    # body (loc, rot, scale), head rot, legs (rot y, scale z), tail [(rot y, rot z)...], eyes scale z
    "berdiri": ((0, 0, 0), (0, 0, 0), (1, 1, 1), (0, 0, 0), (0, 1.0),
                [(R(45), 0), (R(12), 0), (R(10), 0), (R(8), 0), (R(-6), 0), (R(-10), 0), (R(-14), 0)], 1.0),
    "duduk": ((0.04, 0, 0.0), (0, R(-28), 0), (1, 1, 1), (0, R(26), 0), (0, 1.0),
              [(R(-30), R(-30)), (0, R(-30)), (0, R(-30)), (0, R(-30)), (0, R(-25)), (0, R(-25)), (0, R(-20))], 1.0),
    "tidur": ((0, 0, -0.105), (0, 0, 0), (0.98, 1.18, 0.8), (R(-18), R(30), R(-55)), (0, 0.12),
              [(R(-20), R(-22)), (0, R(-30)), (0, R(-30)), (0, R(-30)), (0, R(-28)), (0, R(-25)), (0, R(-20))], 0.12),
    "rebah": ((0, 0, -0.1), (0, 0, 0), (1.0, 1.15, 0.8), (0, R(10), R(-25)), (0, 0.12),
              [(R(-20), R(-22)), (0, R(-30)), (0, R(-30)), (0, R(-30)), (0, R(-28)), (0, R(-25)), (0, R(-20))], 1.0),
}


def pose(K, f, name, legs=True):
    """Key a whole pose at frame f."""
    bl, br, bs, hr, (lr, ls), tail, eye = POSES[name]
    bg = K["body"]
    d.key(bg, f, location=(bl[0], bl[1], 0.2 + bl[2]), rotation_euler=br, scale=bs)
    d.key(K["head"], f, rotation_euler=hr)
    if legs:
        for i, lg in enumerate(K["legs"]):
            back = i >= 2
            d.key(lg, f, rotation_euler=(0, lr if back else 0, 0), scale=(1, 1, ls if (back or name != "duduk") else 1))
    for tg, (ry, rz) in zip(K["tail"], tail):
        d.key(tg, f, rotation_euler=(0, ry, rz))
    for e in K["eyes"]:
        d.key(e, f, scale=(1, 1, eye))


def pose_body_loc(K, name):
    bl = POSES[name][0]
    return (bl[0], bl[1], 0.2 + bl[2])


def breathe(K, f0, f1, name="tidur", rate=36):
    """Slow sleepy breathing: the body swells a little, the tail tip twitches now and then."""
    bs = POSES[name][2]
    bl = pose_body_loc(K, name)
    f, i = f0, 0
    while f <= f1:
        k = 1.0 + (0.035 if i % 2 else 0.0)
        d.key(K["body"], f, scale=(bs[0], bs[1] * k, bs[2] * k), location=bl)
        f += rate // 2
        i += 1
    tip = K["tail"][-1]
    rz = POSES[name][5][-1][1]
    f = f0 + 20
    while f + 12 < f1:
        d.key(tip, f, rotation_euler=(0, 0, rz))
        d.key(tip, f + 5, rotation_euler=(R(25), 0, rz + R(15)))
        d.key(tip, f + 12, rotation_euler=(0, 0, rz))
        f += 70


def face(K, f, heading):
    d.key(K["root"], f, rotation_euler=(0, 0, heading))


def walk(K, f0, f1, p0, p1, step=5, z=None):
    """Trot from p0 to p1 (world x, y): legs in diagonal pairs, a little bob, tail up."""
    root = K["root"]
    z = root.location.z if z is None else z
    hd = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    d.key(root, f0, location=(p0[0], p0[1], z), rotation_euler=(0, 0, hd))
    d.key(root, f1, location=(p1[0], p1[1], z), rotation_euler=(0, 0, hd))
    pose(K, f0, "berdiri")
    f, i = f0 + step, 0
    while f < f1:
        a = R(28 if i % 2 else -28)
        for j, lg in enumerate(K["legs"]):
            sgn = 1 if j in (0, 3) else -1
            d.key(lg, f, rotation_euler=(0, a * sgn, 0), scale=(1, 1, 1))
        d.key(K["body"], f, location=(0, 0, 0.2 + (0.012 if i % 2 else 0)))
        f += step
        i += 1
    pose(K, f1, "berdiri")
    return hd


def leap(K, f0, f1, p0, p1, h=0.35):
    """Jump from p0 to p1 (world x, y, z) in an arc, legs stretched then tucked."""
    root = K["root"]
    hd = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, max(p0[2], p1[2]) + h)
    fm = (f0 + f1) // 2
    d.key(root, f0, location=p0, rotation_euler=(0, 0, hd))
    d.key(root, fm, location=mid)
    d.key(root, f1, location=p1, rotation_euler=(0, 0, hd))
    bg = K["body"]
    d.key(bg, f0 - 3, location=(0, 0, 0.2), rotation_euler=(0, 0, 0))
    d.key(bg, f0, location=(0, 0, 0.17), rotation_euler=(0, R(-18), 0))      # crouch, nose up
    d.key(bg, fm, location=(0, 0, 0.2), rotation_euler=(0, 0, 0))
    d.key(bg, f1, location=(0, 0, 0.18), rotation_euler=(0, R(10), 0))
    d.key(bg, f1 + 4, location=(0, 0, 0.2), rotation_euler=(0, 0, 0))
    for j, lg in enumerate(K["legs"]):
        front = j < 2
        d.key(lg, f0, rotation_euler=(0, R(-40) if front else R(40), 0))
        d.key(lg, fm, rotation_euler=(0, R(40) if front else R(-30), 0))
        d.key(lg, f1, rotation_euler=(0, 0, 0))


def settle(K, f0, f1, h0, end, name="tidur"):
    """Turn round once on the spot from heading h0, then curl up facing `end` (the circle before sleep).
    Returns the final heading (end plus whole turns), to key later headings from."""
    root = K["root"]
    fin = end
    while fin - h0 < R(250):
        fin += 2 * math.pi
    fm = (f0 + f1) // 2
    d.key(root, f0, rotation_euler=(0, 0, h0))
    d.key(root, fm, rotation_euler=(0, 0, (h0 + fin) / 2))
    d.key(root, f1 - 6, rotation_euler=(0, 0, fin))
    for k in range(3):
        fr = f0 + k * (fm - f0) // 3
        for j, lg in enumerate(K["legs"]):
            d.key(lg, fr, rotation_euler=(0, R(18 if (j + k) % 2 else -18), 0))
    pose(K, fm + 2, "berdiri")
    pose(K, f1, name)
    return fin


def zzz(name, at, f0, f1, s=1.0, col=(230, 235, 255)):
    """Little Z letters that float up from a sleeper, one after another."""
    m = d.mat("huruf_z", col, 0.5, emit=1.2)
    obs = []
    for k in range(3):
        cu = bpy.data.curves.new(f"{name}{k}", "FONT")
        cu.body = "z" if k < 2 else "Z"
        cu.size, cu.extrude = 0.07 * s * (1 + k * 0.35), 0.006
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        ob = bpy.data.objects.new(f"{name}{k}", cu)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(m)
        ob.rotation_euler = (R(90), 0, 0)
        home = (at[0], at[1], at[2])
        ob.location = home
        ob.scale = (0, 0, 0)
        d.key(ob, 1, scale=(0, 0, 0), location=home)
        fr = f0 + k * 14
        while fr + 40 <= f1:
            d.key(ob, fr, scale=(0, 0, 0), location=home)
            d.key(ob, fr + 6, scale=(1, 1, 1), location=(home[0] + 0.03 * s, home[1], home[2] + 0.06 * s))
            d.key(ob, fr + 34, scale=(1, 1, 1), location=(home[0] + 0.1 * s, home[1], home[2] + 0.3 * s))
            d.key(ob, fr + 40, scale=(0, 0, 0), location=(home[0] + 0.12 * s, home[1], home[2] + 0.34 * s))
            fr += 42
        obs.append(ob)
    return obs


def text(name, body, loc, size, col, emit=0.6, rot=(R(90), 0, 0), edge=None):
    """A short 3D word (an onomatopoeia or a number) facing the -y camera. edge: a dark rim colour behind it,
    so the word reads on a busy or pale background."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size, cu.extrude = size, size * 0.08
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(d.mat(name, col, 0.5, emit=emit))
    if edge:
        cu2 = bpy.data.curves.new(name + ".tepi", "FONT")
        cu2.body = body
        cu2.size, cu2.extrude, cu2.offset = size, 0.0, size * 0.07
        cu2.align_x, cu2.align_y = "CENTER", "CENTER"
        rim = bpy.data.objects.new(name + ".tepi", cu2)
        bpy.context.collection.objects.link(rim)
        rim.parent = ob
        rim.location = (0, 0, -size * 0.12)
        rim.data.materials.append(d.mat(name + ".tepi", edge, 0.9, emit=0.0))
    return ob


def heart(name, loc, s=1.0, col=(240, 70, 110)):
    """A plump red heart: two balls and a cone, facing -y."""
    root = d.empty(name, loc)
    m = d.mat("hati", col, 0.35, emit=0.5)
    for sx in (-1, 1):
        _paint(d.ball(f"{name}.b{sx}", 0.05 * s, (loc[0] + 0.035 * s * sx, loc[1], loc[2] + 0.02 * s), col,
                      parent=root, line=0.004, seg=16), m)
    _paint(d.cyl(f"{name}.ujung", 0.075 * s, 0.09 * s, (loc[0], loc[1], loc[2] - 0.045 * s), col, root, r2=0.004,
                 verts=16, line=0.004, rot=(R(180), 0, 0)), m)
    return root


# --- effects any story can use -------------------------------------------------------------------
def clear(name, col, alpha, rough=0.08, emit=0.0):
    m = d.mat(name, col, rough, emit=emit)
    m.blend_method = "BLEND"
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def face_cam(loc, cam):
    """z rotation that turns a -y facing word toward a camera position."""
    return g.heading(cam[0] - loc[0], cam[1] - loc[1])


def bez(p0, p1, p2, t):
    a = (1 - t) * (1 - t)
    b = 2 * (1 - t) * t
    c = t * t
    return tuple(a * p0[i] + b * p1[i] + c * p2[i] for i in range(3))


def beam(name, path, f0, f1, n=22, col=(255, 236, 140), r=0.022, emit=3.0, photon=True, end_frame=None):
    """A dotted ray of light drawn along path(u), u 0..1, from f0 to f1; a bright photon then runs along it."""
    m = d.mat(name, col, 0.3, emit=emit)
    dots = []
    for i in range(n):
        u = i / (n - 1)
        b = d.ball(f"{name}.{i}", r, path(u), col, line=0, seg=10)
        b.data.materials[0] = m
        g.appear(b, int(f0 + (f1 - f0) * u), end_frame)
        dots.append(b)
    # an arrow head at the end, pointing along the ray
    tip, pre = Vector(path(1.0)), Vector(path(0.96))
    v = (tip - pre).normalized()
    head = d.cyl(f"{name}.ujung", r * 2.6, r * 5, tuple(tip + v * r * 2), col, verts=16, line=0, r2=0.0)
    head.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    head.data.materials[0] = m
    g.appear(head, f1, end_frame)
    if photon:
        ph = d.ball(name + ".foton", r * 2.4, path(0.0), (255, 255, 230), line=0, seg=16)
        ph.data.materials[0] = d.mat(name + ".foton", (255, 255, 235), 0.2, emit=6.0)
        g.appear(ph, f1, end_frame)
        run = max(24, int((f1 - f0) * 0.8))
        fr = f1
        stop = end_frame or (f1 + 3 * run)
        while fr + run <= stop:
            for k in range(7):
                d.key(ph, fr + run * k // 6, location=path(k / 6))
            fr += run + 4
    return dots


def puff(name, loc, f0, n=8, s=1.0, seed=3, col=(250, 250, 255), rise=0.6):
    """Steam: soft white balls that swell, rise and fade."""
    rr = random.Random(seed)
    m = clear(name, col, 0.7, 0.5, emit=0.6)
    for k in range(n):
        st = (loc[0] + rr.uniform(-0.25, 0.25) * s, loc[1] + rr.uniform(-0.2, 0.2) * s, loc[2])
        b = d.ball(f"{name}{k}", 0.08 * s, st, col, line=0, seg=16)
        b.data.materials[0] = m
        a = f0 + rr.randrange(0, 8)
        d.key(b, 1, scale=(0, 0, 0), location=st)
        d.key(b, a, scale=(0, 0, 0), location=st)
        d.key(b, a + 3, scale=(1, 1, 1), location=st)
        d.key(b, a + 22, scale=(2.2, 2.2, 2.2),
              location=(st[0] + rr.uniform(-0.15, 0.15), st[1], st[2] + rise * s * rr.uniform(0.7, 1.2)))
        d.key(b, a + 26, scale=(0, 0, 0), location=(st[0], st[1], st[2] + rise * s * 1.3))


def pop_text(name, body, loc, size, col, f0, f1=None, cam=None, emit=0.5, edge=None):
    rot = (R(90), 0, face_cam(loc, cam) if cam else 0)
    t = text(name, body, loc, size, col, emit=emit, rot=rot, edge=edge)
    d.key(t, 1, scale=(0, 0, 0))
    d.key(t, f0 - 1, scale=(0, 0, 0))
    d.key(t, f0 + 3, scale=(1.25, 1.25, 1.25))
    d.key(t, f0 + 6, scale=(1, 1, 1))
    if f1:
        d.key(t, f1, scale=(1, 1, 1))
        d.key(t, f1 + 3, scale=(0, 0, 0))
    return t
