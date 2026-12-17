"""Choreography for "Kenapa daun putri malu menutup kalau disentuh?" (story id putri-malu).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  the yard: a raised brick bed with a putri malu bush; Dodi pokes one leaf, the leaves fold one after
       another; a clock spins and they open again slowly
    1  "is it really shy?": Rina pictures a blushing face in the bush that hides behind its leaves; plants
       don't feel shy
    2  "do the leaves hurt?": a plaster on a leaf, "aduh!"; plants have no nerves
    3  the lab: a big cut-away leaf joint: a cushion full of water cells that holds the leaf up
    4  a spark runs down the leaf, the lower cells let their water out, the leaf drops; the spark runs on
       and the next leaf drops too
    5  the yard: a caterpillar reaches for a leaf, the leaf snaps shut, the caterpillar gives up and leaves;
       the leaves fill with water and open again
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Dodi and Rina wave
"""
import math
import random

import bpy
from mathutils import Vector

import dunia as d
import gerak as g
import pustaka as pk

R = math.radians
DX, DY, DF = 30.0, 1.78, 0.0              # Dodi behind the brick bed
RX, RY, RF = 30.95, 0.35, R(-62)          # Rina in front, to the right
PX, PY = 30.15, 1.05                      # the bush
SZ = 0.45                                 # soil top
POKE = (R(-62), 0, R(-4))
HIJAU = (96, 172, 84)
HIJAU_TUA = (70, 128, 62)
BATANG = (150, 78, 64)
CAM_W = (30.25, -2.7, 1.35)               # the yard two-shot
LOOK_W = (30.35, 0.9, 0.85)
CAM_P = (30.15, 0.6, 1.5)                 # the bush, close, from above so the soil fills the frame
LOOK_P = (30.15, 1.1, 0.68)


def above(cam, look, up=0.3, side=0.0):
    """A point near the look point, shifted toward the top (and side) of the frame: room for a caption."""
    C, L = Vector(cam), Vector(look)
    fw = (L - C).normalized()
    rt = fw.cross(Vector((0, 0, 1))).normalized()
    uv = rt.cross(fw)
    return tuple(L + uv * up + rt * side)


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


def shut(sd):
    """A closed leaflet: folded up over the stalk and swept toward the tip."""
    return (0, -sd * R(80), sd * R(24))


# --- the plant ---------------------------------------------------------------------------------------
def daun(name, base, phi, pitch, s=1.0, pairs=8):
    """One leaf: a short stalk forking into two feathery arms, each with pairs of tiny leaflets on hinges.

    Built at the origin along +y and then moved: phi is the direction in the ground plane (degrees,
    0 = +x, 90 = +y), pitch tilts it up (degrees). Returns a dict with the root and the hinges."""
    root = d.empty(name, (0, 0, 0))
    L1 = 0.07 * s
    d.cyl(f"{name}.tangkai", 0.0045 * s, L1, (0, L1 / 2, 0), HIJAU_TUA, root, rot=(R(90), 0, 0), verts=8,
          line=0.0015)
    pins = []
    for side, ang in (("a", R(16)), ("b", R(-16))):
        pv = d.empty(f"{name}.{side}", (0, 0, 0))
        Lr = 0.2 * s
        d.cyl(f"{name}.{side}.tulang", 0.0034 * s, Lr, (0, Lr / 2, 0), HIJAU_TUA, pv, rot=(R(90), 0, 0), verts=8,
              line=0.0012)
        prs = []
        for i in range(pairs):
            y = Lr * (0.12 + 0.86 * i / (pairs - 1))
            ln = 0.036 * s * (1.0 - 0.45 * abs(i - pairs * 0.45) / pairs)
            pair = []
            for sd in (-1, 1):
                h = d.empty(f"{name}.{side}{i}{'k' if sd < 0 else 'n'}", (0, y, 0), pv)
                d.ball(f"{name}.{side}{i}{'k' if sd < 0 else 'n'}.helai", ln * 0.5, (sd * ln * 0.5, y, 0.002),
                       HIJAU, (1.0, 0.42, 0.14), h, line=0.0012, seg=8)
                pair.append((h, sd))
            prs.append(pair)
        pv.parent = root
        pv.location = (0, L1, 0)
        pv.rotation_euler = (0, 0, ang)
        pins.append((pv, ang, prs))
    yaw = math.atan2(-math.cos(R(phi)), math.sin(R(phi)))
    root.location = base
    root.rotation_euler = (R(pitch), 0, yaw)
    L = {"root": root, "pitch": R(pitch), "yaw": yaw, "pins": pins, "base": Vector(base)}
    d.key(root, 1, rotation_euler=root.rotation_euler)
    for pv, ang, prs in pins:
        d.key(pv, 1, rotation_euler=(0, 0, ang))
        for pair in prs:
            for h, sd in pair:
                d.key(h, 1, rotation_euler=(0, 0, 0))
    return L


def fold(L, t, dur=7, step=1.3, droop=R(38), from_tip=True):
    """The leaflets snap shut pair by pair, the two arms close in and the whole leaf drops."""
    n = 0
    for pv, ang, prs in L["pins"]:
        order = list(reversed(prs)) if from_tip else prs
        for i, pair in enumerate(order):
            ti = t + round(i * step)
            for h, sd in pair:
                d.key(h, ti - 1, rotation_euler=(0, 0, 0))
                d.key(h, ti + dur, rotation_euler=shut(sd))
        n = len(prs)
        end = t + round(n * step) + dur
        d.key(pv, t, rotation_euler=(0, 0, ang))
        d.key(pv, end, rotation_euler=(0, 0, ang * 0.2))
    r = L["root"]
    d.key(r, t + 2, rotation_euler=(L["pitch"], 0, L["yaw"]))
    d.key(r, t + 2 + n + dur, rotation_euler=(L["pitch"] - droop, 0, L["yaw"]))


def unfold(L, t, dur=48, droop=R(38)):
    """Slowly back open: the leaf rises and the leaflets spread again."""
    r = L["root"]
    d.key(r, t, rotation_euler=(L["pitch"] - droop, 0, L["yaw"]))
    d.key(r, t + dur, rotation_euler=(L["pitch"], 0, L["yaw"]))
    for pv, ang, prs in L["pins"]:
        d.key(pv, t, rotation_euler=(0, 0, ang * 0.2))
        d.key(pv, t + dur, rotation_euler=(0, 0, ang))
        for i, pair in enumerate(prs):
            for h, sd in pair:
                d.key(h, t + i, rotation_euler=shut(sd))
                d.key(h, t + dur, rotation_euler=(0, 0, 0))


def tip(L):
    """World position of the leaf's far end (between the two arms)."""
    bpy.context.view_layer.update()
    pv = L["pins"][0][0]
    last = L["pins"][0][2][-1][0][0]
    return g.wpos(last).copy()


def pompom(name, loc):
    """A pink fluffy flower ball on a short stalk."""
    root = d.empty(name, loc)
    d.cyl(f"{name}.tangkai", 0.0035, 0.09, (loc[0], loc[1], loc[2] - 0.045), BATANG, root, verts=8, line=0.001)
    d.ball(f"{name}.inti", 0.022, loc, (236, 130, 190), parent=root, line=0.0015, seg=12)
    rr = random.Random(len(name))
    m = d.mat("benang_sari", (250, 170, 214), 0.5, emit=0.25)
    for k in range(18):
        a, b = rr.uniform(0, 2 * math.pi), rr.uniform(-1.2, 1.2)
        v = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * 0.03
        t = d.ball(f"{name}.bulu{k}", 0.006, (loc[0] + v.x, loc[1] + v.y, loc[2] + v.z), (250, 170, 214),
                   parent=root, line=0, seg=6)
        t.data.materials[0] = m
    return root


def _bed(c):
    """A raised brick bed with dark soil and the putri malu bush in it."""
    d.box("bedeng", (1.1, 0.8, SZ - 0.01), (PX, PY, (SZ - 0.01) / 2), (176, 84, 62), bevel=0.02, line=0.006)
    for k in range(4):
        z = 0.06 + k * 0.105
        d.box(f"nat{k}", (1.112, 0.812, 0.008), (PX, PY, z), (210, 190, 170), bevel=0, line=0)
    d.box("tanah_bedeng", (1.02, 0.72, 0.03), (PX, PY, SZ - 0.01), (86, 60, 44), bevel=0.01, line=0, rough=1.0)
    rr = random.Random(3)
    for k in range(10):
        d.ball(f"kerikil{k}", rr.uniform(0.012, 0.02), (PX + rr.uniform(-0.45, 0.45), PY + rr.uniform(-0.3, 0.3),
                                                         SZ + 0.005), (150, 140, 130), (1, 1, 0.5), line=0.001)
    for k, (x, y, h, lean) in enumerate(((0.0, 0.0, 0.37, 0.05), (-0.15, -0.1, 0.27, -0.12),
                                         (0.17, 0.07, 0.31, 0.1), (-0.05, 0.2, 0.34, -0.05))):
        d.cyl(f"batang_pm{k}", 0.008, h, (PX + x, PY + y, SZ + h / 2), BATANG, rot=(lean, lean * 0.6, 0), verts=8,
              line=0.0015)
    spec = [((PX, PY - 0.03, 0.80), 270, 18, 1.0),
            ((PX - 0.13, PY - 0.1, 0.70), 222, 12, 0.95),
            ((PX + 0.15, PY + 0.03, 0.74), 312, 14, 1.0),
            ((PX - 0.03, PY - 0.13, 0.58), 265, -4, 0.9),
            ((PX - 0.17, PY, 0.76), 172, 20, 0.95),
            ((PX + 0.18, PY + 0.1, 0.66), 2, 10, 0.95),
            ((PX - 0.05, PY + 0.2, 0.79), 122, 22, 0.9),
            ((PX + 0.1, PY + 0.25, 0.72), 62, 18, 0.9)]
    leaves = [daun(f"daun{k}", b, p, t, s) for k, (b, p, t, s) in enumerate(spec)]
    # the leaf that reaches Dodi's finger
    hp = c.hand
    B = Vector((PX + 0.09, PY + 0.15, 0.70))
    T = hp + Vector((-0.01, -0.03, -0.035))
    D = T - B
    hor = math.hypot(D.x, D.y)
    phi = math.degrees(math.atan2(D.y, D.x))
    pit = math.degrees(math.atan2(D.z, hor))
    s = D.length / (0.07 + 0.2 * 0.98 * math.cos(R(16)))
    leaves.append(daun("daun_colek", tuple(B), phi, pit, s))
    pompom("bunga_pm0", (PX - 0.1, PY + 0.08, 0.88))
    pompom("bunga_pm1", (PX + 0.16, PY - 0.06, 0.84))
    return leaves


def ulat(name, loc):
    """A small green caterpillar along +x: a head with eyes and seven body beads."""
    root = d.empty(name, loc)
    body = []
    for k in range(7):
        r = 0.016 - 0.0012 * abs(k - 2)
        b = d.ball(f"{name}.ruas{k}", r, (loc[0] - 0.022 * (k + 1), loc[1], loc[2]),
                   (150, 210, 80) if k % 2 else (128, 196, 70), parent=root, line=0.0012, seg=10)
        body.append(b)
    head = d.empty(f"{name}.kepala", loc, root)
    d.ball(f"{name}.muka", 0.019, loc, (170, 220, 96), parent=head, line=0.0014, seg=12)
    eyes = []
    for sy in (-1, 1):
        e = d.ball(f"{name}.mata{sy}", 0.006, (loc[0] + 0.012, loc[1] + 0.008 * sy, loc[2] + 0.008),
                   (255, 255, 255), parent=head, line=0, seg=8)
        d.ball(f"{name}.pupil{sy}", 0.0033, (loc[0] + 0.0165, loc[1] + 0.008 * sy, loc[2] + 0.0085), (20, 20, 20),
               parent=e, line=0, seg=6)
        eyes.append(e)
    for sy in (-1, 1):
        d.cyl(f"{name}.antena{sy}", 0.0012, 0.02, (loc[0] + 0.004, loc[1] + 0.007 * sy, loc[2] + 0.024),
              (60, 90, 40), head, rot=(R(20 * sy), 0, 0), verts=6, line=0)
    return {"root": root, "body": body, "head": head, "eyes": eyes}


# --- the lab model ---------------------------------------------------------------------------------
def _lab_build(c):
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    c.zt = zt
    yb = y0 + 0.1
    d.cyl("pot_lab", 0.15, 0.12, (x0 - 0.22, yb, zt + 0.06), (190, 96, 66), r2=0.12, bevel=0.01, line=0.004)
    d.cyl("tanah_lab", 0.13, 0.01, (x0 - 0.22, yb, zt + 0.12), (86, 60, 44), line=0)
    d.cyl("batang_lab", 0.03, 0.9, (x0 - 0.22, yb, zt + 0.57), (128, 150, 74), verts=16, line=0.004)
    # leaf 1: a see-through cushion on the right side, the stalk pivots at its outer end
    C1 = Vector((x0 - 0.1, yb, zt + 0.5))
    pul = d.ball("bantalan", 0.1, tuple(C1), (150, 220, 140), (1.35, 0.85, 0.85), line=0.004, seg=24)
    pul.data.materials[0] = pk.clear("bantalan", (150, 220, 140), 0.22, 0.2, emit=0.15)
    cells = {"atas": [], "bawah": []}
    mc = pk.clear("dinding_sel", (190, 240, 170), 0.35, 0.3, emit=0.1)
    mw = d.mat("air_sel", (80, 160, 240), 0.2, emit=0.35)
    for row, dz in (("atas", 0.036), ("bawah", -0.036)):
        for dx in (-0.075, -0.025, 0.025, 0.075):
            cl = Vector((C1.x + dx, yb - 0.02, C1.z + dz))
            cw = d.ball(f"sel_{row}{dx}", 0.03, tuple(cl), (190, 240, 170), (1, 1, 1), line=0.0015, seg=14)
            cw.data.materials[0] = mc
            w = d.ball(f"air_{row}{dx}", 0.023, tuple(cl), (80, 160, 240), parent=cw, line=0, seg=12)
            w.data.materials[0] = mw
            cells[row].append((cw, w))
    c.cells = cells
    c.C1 = C1
    H1 = d.empty("engsel1", (x0 + 0.02, yb, zt + 0.5))
    d.cyl("tangkai_lab", 0.016, 0.32, (x0 + 0.18, yb, zt + 0.5), HIJAU_TUA, H1, rot=(0, R(90), 0), verts=12,
          line=0.003)
    hinges1 = []
    for k in range(4):
        x = x0 + 0.24 + k * 0.075
        for sy in (-1, 1):
            h = d.empty(f"lab_helai{k}{sy}", (x, yb, zt + 0.5), H1)
            d.ball(f"lab_helai{k}{sy}.daun", 0.052, (x, yb + sy * 0.05, zt + 0.505), HIJAU, (0.42, 1.0, 0.14), h,
                   line=0.003, seg=16)
            hinges1.append((h, sy))
    c.H1, c.hinges1 = H1, hinges1
    # the spark that will run down leaf 1 rides on its hinge
    m_sp = d.mat("percik", (255, 230, 90), 0.3, emit=4.0)
    sp1 = d.ball("percik1", 0.018, (x0 + 0.5, yb - 0.03, zt + 0.52), (255, 230, 90), parent=H1, line=0, seg=12)
    sp1.data.materials[0] = m_sp
    c.sp1 = sp1
    # leaf 2: higher up on the left, a smaller cushion
    C2 = Vector((x0 - 0.34, yb, zt + 0.78))
    p2 = d.ball("bantalan2", 0.06, tuple(C2), (150, 220, 140), (1.4, 0.9, 0.9), line=0.003, seg=20)
    p2.data.materials[0] = pk.clear("bantalan2", (150, 220, 140), 0.45, 0.3, emit=0.1)
    H2 = d.empty("engsel2", (x0 - 0.42, yb, zt + 0.78))
    d.cyl("tangkai_lab2", 0.013, 0.24, (x0 - 0.54, yb, zt + 0.78), HIJAU_TUA, H2, rot=(0, R(90), 0), verts=12,
          line=0.003)
    hinges2 = []
    for k in range(3):
        x = x0 - 0.6 - k * 0.07
        for sy in (-1, 1):
            h = d.empty(f"lab2_helai{k}{sy}", (x, yb, zt + 0.78), H2)
            d.ball(f"lab2_helai{k}{sy}.daun", 0.045, (x, yb + sy * 0.045, zt + 0.785), HIJAU, (0.42, 1.0, 0.14),
                   h, line=0.003, seg=16)
            hinges2.append((h, sy))
    c.H2, c.hinges2 = H2, hinges2
    for H, ang in ((H1, R(-6)), (H2, R(10))):
        d.key(H, 1, rotation_euler=(0, ang, 0))
    for h, sy in hinges1 + hinges2:
        d.key(h, 1, rotation_euler=(0, 0, 0))


def build(c):
    END = c.last
    for ob in bpy.data.objects:            # no drying rack in the yard for this story
        if ob.name.startswith(("tampah", "bibir_tampah", "jemur", "alas_rak", "kaki_rak")):
            ob.hide_render = True
            ob.hide_viewport = True
    dodi = d.person("Dodi", dict(d.LOOK["warga_a"], shirt=(70, 120, 200), pants=(70, 70, 80)), (DX, DY, 0),
                    facing=DF)
    rina = d.person("Rina", dict(d.LOOK["warga_d"], shirt=(240, 120, 150), pants=(80, 90, 140)), (RX, RY, 0),
                    facing=RF)
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"dodi": dodi, "rina": rina, "mbah": mbah}
    for P, ph in ((dodi, 0.0), (rina, 1.3), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"dodi": [], "rina": []}
    c.hand = hand_point(dodi, "Dodi", "arm_r", POKE)
    rest(dodi, "arm_r")
    c.leaves = _bed(c)
    _lab_build(c)
    _buka(c, dodi, rina)
    _tebak(c, dodi, rina)
    _tebak2(c, dodi, rina)
    _jawab(c)
    _jawab2(c)
    _hasil(c, dodi, rina)
    g.mbah_part(c, mbah)
    _outro(c, dodi, rina, mbah)
    g.blinks(c, {"dodi": (dodi, 30, 93), "rina": (rina, 18, 81)})


def ripple(c, t, start, skip=(), gap=70):
    """Fold every leaf, the nearest to `start` first."""
    for L in c.leaves:
        if L["root"].name in skip:
            continue
        dist = (L["base"] - start).length
        fold(L, t + round(dist * gap))


# --- 0 buka: poke, fold, wait, open ---------------------------------------------------------------
def _buka(c, dodi, rina):
    f = lambda u: c.at(0, u)
    arm = dodi["arm_r"]
    touch = f(0.33)
    d.key(arm, 1, rotation_euler=(0, 0, 0))
    d.key(arm, f(0.25), rotation_euler=(0, 0, 0))
    d.key(arm, touch - 3, rotation_euler=(POKE[0] + R(6), 0, POKE[2]))
    d.key(arm, touch, rotation_euler=POKE)
    d.key(arm, touch + 3, rotation_euler=(POKE[0] + R(8), 0, POKE[2]))
    d.key(arm, f(0.48), rotation_euler=(POKE[0] + R(8), 0, POKE[2]))
    d.key(arm, f(0.56), rotation_euler=(0, 0, 0))
    hd = dodi["head"]
    g.calm(hd, f(0.24), f(0.6))
    d.key(hd, f(0.24), rotation_euler=(0, 0, 0))
    d.key(hd, f(0.3), rotation_euler=(R(24), 0, R(-8)))
    d.key(hd, f(0.56), rotation_euler=(R(24), 0, R(-8)))
    d.key(hd, f(0.6), rotation_euler=(0, 0, 0))
    colek = c.leaves[-1]
    ripple(c, touch, colek["base"])
    cam_t = (29.55, 0.25, 1.6)
    pk.pop_text("sret", "sret!", (c.hand.x - 0.1, c.hand.y - 0.2, c.hand.z + 0.16), 0.09, (255, 255, 255),
                touch + 1, touch + 22, cam=cam_t, emit=0.8)
    g.surprise(dodi, f(0.5), f(0.54), f(0.6), f(0.64), arms=False)
    c.hold["dodi"].append((f(0.5), f(0.64)))
    # a few minutes later: a spinning clock, then the leaves open again slowly
    jx, jy, jz = above(CAM_P, LOOK_P, up=0.17, side=0.19)
    ck = d.empty("jam", (jx, jy, jz))
    d.cyl("jam.muka", 0.05, 0.012, (jx, jy, jz), (255, 250, 240), ck, rot=(R(90), 0, 0), line=0.003)
    d.torus("jam.bingkai", 0.05, 0.007, (jx, jy, jz), (240, 120, 60), ck, rot=(R(90), 0, 0))
    hands = []
    for k, ln in enumerate((0.036, 0.026)):
        pv = d.empty(f"jam.jarum{k}", (jx, jy - 0.008, jz), ck)
        d.box(f"jam.jarum{k}.b", (0.005, 0.003, ln), (jx, jy - 0.01, jz + ln / 2), (40, 40, 40), pv, bevel=0,
              line=0)
        hands.append(pv)
    tilt = math.atan2(CAM_P[2] - LOOK_P[2], LOOK_P[1] - CAM_P[1])
    ck.rotation_euler = (-tilt, 0, 0)
    a, b = f(0.64), f(0.98)
    for k, pv in enumerate(hands):
        d.key(pv, a, rotation_euler=(0, 0, 0))
        d.key(pv, b, rotation_euler=(0, R(-360 * (4 if k == 0 else 1)), 0))
        for fc in pv.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    ck.scale = (1, 1, 1)
    g.appear(ck, a, f(1.0) + 4)
    pk.pop_text("menit", "5 menit kemudian...", above(CAM_P, LOOK_P, up=0.36, side=-0.04), 0.036, (255, 255, 255), a + 2,
                f(1.0) + 4, cam=CAM_P, emit=0.8)
    for L in c.leaves:
        unfold(L, f(0.7) + random.Random(L["root"].name).randint(0, 10), dur=round(f(0.97) - f(0.72)))
    g.scratch_head(dodi, f(0.86), f(1.0) + 4)
    # cameras
    c.shot("halaman", 1, [(1, CAM_W, LOOK_W),
                          (f(0.24), (30.22, -2.45, 1.33), LOOK_W)], 28, 5.0)
    c.shot("colek", f(0.24), [(f(0.24), cam_t, (30.15, 1.3, 0.85)),
                              (f(0.4), (29.62, 0.35, 1.55), (30.15, 1.25, 0.8))], 30, 4.0)
    c.shot("lipat", f(0.4), [(f(0.4), (30.2, 0.62, 1.48), LOOK_P),
                             (f(0.5), (30.18, 0.66, 1.46), LOOK_P)], 30, 4.0)
    c.shot("kaget", f(0.5), [(f(0.5), (30.1, 0.2, 1.55), (DX, DY, 1.55)),
                             (f(0.62), (30.08, 0.28, 1.55), (DX, DY, 1.56))], 30, 4.0)
    c.shot("menit", f(0.62), [(f(0.62), CAM_P, LOOK_P),
                              (f(1.0) + 6, (30.15, 0.66, 1.46), LOOK_P)], 30, 5.0)


# --- 1 tebak: a shy face in the bush ---------------------------------------------------------------
def _tebak(c, dodi, rina):
    f = lambda u: c.at(1, u)
    d.talk(rina, f(0.0), f(0.3), c.fps, 1.0)
    g.point_at(rina, f(0.03), f(0.3), arm="arm_l")
    g.happy(rina, f(0.05), f(0.3))
    c.hold["rina"].append((f(0.03), f(0.32)))
    # her picture: a face with rosy cheeks peeks from the bush and hides behind its leaves
    fz = 0.93
    face = d.empty("muka_pm", (PX, 0.9, fz))
    for sx in (-1, 1):
        e = d.ball(f"muka_pm.mata{sx}", 0.02, (PX + 0.045 * sx, 0.9, fz), (255, 255, 255), (1, 0.6, 1.15), face,
                   line=0.0015, seg=12)
        d.ball(f"muka_pm.pupil{sx}", 0.011, (PX + 0.045 * sx, 0.885, fz - 0.003), (30, 30, 30), (1, 0.6, 1.1), e,
               line=0, seg=10)
        ch = d.ball(f"muka_pm.pipi{sx}", 0.02, (PX + 0.075 * sx, 0.895, fz - 0.035), (255, 120, 150),
                    (1.3, 0.4, 0.7), face, line=0, seg=12)
        ch.data.materials[0] = d.mat("pipi_merah", (255, 110, 140), 0.5, emit=0.6)
    d.torus("muka_pm.mulut", 0.012, 0.003, (PX, 0.895, fz - 0.045), (120, 40, 40), face, rot=(R(90), 0, 0))
    a, b = f(0.33), f(0.62)
    face.scale = (1, 1, 1)
    g.appear(face, a, b)
    hearts = []
    for k, (dx, dz) in enumerate(((-0.17, 0.06), (0.2, 0.1), (-0.05, 0.15))):
        h = pk.heart(f"hati_pm{k}", (PX + dx, 0.86, fz + dz), s=0.25)
        h.scale = (1, 1, 1)
        g.appear(h, a + 8 + k * 5, b)
        d.key(h, b - 1, location=(PX + dx, 0.86, fz + dz + 0.06))
    front_leaves = [c.leaves[k] for k in (0, 1, 2)]
    for k, L in enumerate(front_leaves):
        fold(L, f(0.42) + k * 3, droop=R(10))
        unfold(L, f(0.6) + k * 2, dur=12, droop=R(10))
    cam_m, look_m = (PX, 0.38, 1.45), (PX, 0.92, 0.84)
    pk.pop_text("malu", "ih... malu~", above(cam_m, look_m, up=0.33), 0.05, (255, 130, 170), f(0.38), b,
                cam=cam_m, emit=0.8)
    pk.pop_text("tak_malu", "tanaman nggak punya rasa MALU", (30.35, 0.6, 2.3), 0.13, (235, 130, 0),
                f(0.66), f(1.0) + 4, cam=CAM_W, emit=0.3)
    g.shake_head(dodi, f(0.66), f(0.9), n=4, ang=18)
    g.frown(rina, f(0.68), f(1.0) + 4)
    camr = tuple(Vector((RX, RY, 1.35)) + front(RF) * 1.6)
    c.shot("rina", f(0.0) - 6, [(f(0.0) - 6, camr, (RX, RY, 1.25)),
                                (f(0.32), tuple(Vector(camr) + Vector((0.1, 0.05, 0))), (RX, RY, 1.25))], 32, 3.5)
    c.shot("muka", f(0.32), [(f(0.32), cam_m, look_m),
                             (f(0.64), (PX, 0.43, 1.42), look_m)], 30, 4.0)
    c.shot("geleng", f(0.64), [(f(0.64), CAM_W, LOOK_W),
                               (f(1.0) + 6, (30.24, -2.5, 1.34), LOOK_W)], 28, 5.0)


# --- 2 tebak2: does it hurt? -----------------------------------------------------------------------
def _tebak2(c, dodi, rina):
    f = lambda u: c.at(2, u)
    d.talk(dodi, f(0.0), f(0.26), c.fps, 1.0)
    g.scratch_head(dodi, f(0.04), f(0.26))
    L = c.leaves[0]
    pv = L["pins"][0][0]
    mid = L["pins"][0][2][4][0][0]
    bpy.context.view_layer.update()
    m = g.wpos(mid)
    pl = d.empty("plester", (m.x, m.y, m.z + 0.012))
    d.box("plester.kain", (0.075, 0.026, 0.004), (m.x, m.y, m.z + 0.012), (236, 196, 150), pl, bevel=0.003,
          line=0.001)
    d.box("plester.kasa", (0.026, 0.02, 0.005), (m.x, m.y, m.z + 0.013), (255, 250, 245), pl, bevel=0.002, line=0)
    d.keep(pl, pv)
    a, b = f(0.3), f(0.62)
    pl.scale = (1, 1, 1)
    g.appear(pl, a, b)
    cam_a, look_a = (PX + 0.03, 0.42, 1.45), (PX, 0.95, 0.74)
    pk.pop_text("aduh", "aduh!", above(cam_a, look_a, up=0.3, side=0.08), 0.06, (255, 110, 90), a + 6, b,
                cam=cam_a, emit=0.8)
    # it sags and trembles in her picture
    r = L["root"]
    for i in range(8):
        d.key(r, a + 4 + i * 4, rotation_euler=(L["pitch"] - R(8) + (R(4) if i % 2 else -R(4)), 0, L["yaw"]))
    d.key(r, b, rotation_euler=(L["pitch"], 0, L["yaw"]))
    sw = d.ball("tetes_sakit", 0.008, (PX - 0.06, 0.82, 0.95), (120, 190, 250), (0.8, 0.8, 1.3), line=0)
    sw.scale = (0.8, 0.8, 1.3)
    g.appear(sw, a + 10, b)
    d.key(sw, a + 10, location=(PX - 0.06, 0.82, 0.95))
    d.key(sw, b - 2, location=(PX - 0.06, 0.82, 0.86))
    pk.pop_text("saraf", "nggak punya SARAF", (30.35, 0.6, 2.42), 0.16, (235, 130, 0), f(0.64),
                f(1.0) + 4, cam=CAM_W, emit=0.3)
    pk.pop_text("sakit", "jadi nggak merasa sakit", (30.35, 0.6, 2.2), 0.11, (40, 60, 150), f(0.74),
                f(1.0) + 4, cam=CAM_W, emit=0.3)
    g.shake_head(rina, f(0.64), f(0.86), n=4, ang=18)
    g.nod(dodi, f(0.8), f(0.96), n=2)
    camd = (DX + 0.05, DY - 1.55, 1.42)
    c.shot("dodi", f(0.0) - 6, [(f(0.0) - 6, camd, (DX, DY, 1.25)),
                                (f(0.3), (DX + 0.1, DY - 1.45, 1.42), (DX, DY, 1.25))], 32, 3.5)
    c.shot("plester", f(0.3), [(f(0.3), cam_a, look_a),
                               (f(0.62), (PX + 0.02, 0.47, 1.42), look_a)], 30, 4.0)
    c.shot("saraf", f(0.62), [(f(0.62), CAM_W, LOOK_W),
                              (f(1.0) + 6, (30.24, -2.5, 1.34), LOOK_W)], 28, 5.0)


# --- 3 jawab: the water cushion ------------------------------------------------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    zt, yb = c.zt, y0 + 0.1
    cam = (x0 - 0.06, y0 - 1.85, zt + 0.78)
    look = (x0 - 0.06, yb, zt + 0.6)
    pk.pop_text("bantalan_t", "BANTALAN daun", (x0 - 0.1, yb - 0.1, zt + 1.12), 0.09, (255, 230, 120), f(0.05),
                f(0.45), cam=cam, emit=0.8)
    ar = d.cyl("panah_bantal", 0.008, 0.36, (x0 - 0.1, yb - 0.08, zt + 0.82), (255, 230, 120), verts=8, line=0)
    d.cyl("panah_bantal.ujung", 0.025, 0.06, (x0 - 0.1, yb - 0.08, zt + 0.63), (255, 230, 120), ar,
          rot=(R(180), 0, 0), verts=12, line=0)
    ar.scale = (1, 1, 1)
    g.appear(ar, f(0.08), f(0.42))
    # water climbs the stem and fills the cells
    mw = d.mat("air_naik", (80, 160, 240), 0.2, emit=0.6)
    for k in range(8):
        w = d.ball(f"air_naik{k}", 0.014, (x0 - 0.22, yb - 0.035, zt + 0.14), (80, 160, 240), line=0, seg=10)
        w.data.materials[0] = mw
        t0 = f(0.22) + k * 7
        w.scale = (1, 1, 1)
        g.appear(w, t0, t0 + 26)
        d.key(w, t0, location=(x0 - 0.22, yb - 0.035, zt + 0.14))
        d.key(w, t0 + 16, location=(x0 - 0.22, yb - 0.035, zt + 0.48))
        d.key(w, t0 + 26, location=(c.C1.x + (k % 4 - 1.5) * 0.05, yb - 0.04, c.C1.z + (0.036 if k % 2 else -0.036)))
    for row in ("atas", "bawah"):
        for cw, w in c.cells[row]:
            d.key(w, 1, scale=(0.6, 0.6, 0.6))
            d.key(w, f(0.28), scale=(0.6, 0.6, 0.6))
            d.key(w, f(0.5), scale=(1.12, 1.12, 1.12))
            d.key(w, f(0.56), scale=(1, 1, 1))
    pk.pop_text("sel_air", "sel penuh AIR", (c.C1.x + 0.02, yb - 0.1, zt + 0.66), 0.033, (120, 200, 255), f(0.42),
                f(0.72), cam=(x0 - 0.08, y0 - 0.6, zt + 0.6), emit=1.0)
    # the full cushion holds the leaf up
    H1 = c.H1
    d.key(H1, f(0.62), rotation_euler=(0, R(-6), 0))
    d.key(H1, f(0.76), rotation_euler=(0, R(-26), 0))
    pk.pop_text("tegak", "bikin daun TEGAK", (x0 + 0.02, yb - 0.1, zt + 1.12), 0.085, (255, 230, 120), f(0.66),
                f(1.0) + 6, cam=cam, emit=0.8)
    c.shot("model", f(0.0) - 8, [(f(0.0) - 8, cam, look),
                                 (f(0.3), (x0 - 0.06, y0 - 1.7, zt + 0.78), look)], 30, 5.0)
    c.shot("sel", f(0.3), [(f(0.3), (x0 - 0.08, y0 - 0.6, zt + 0.6), (c.C1.x + 0.02, yb, c.C1.z)),
                           (f(0.62), (x0 - 0.06, y0 - 0.55, zt + 0.6), (c.C1.x + 0.02, yb, c.C1.z))], 32, 3.5)
    c.shot("tegak", f(0.62), [(f(0.62), (x0 + 0.05, y0 - 1.5, zt + 0.82), (x0 + 0.05, yb, zt + 0.62)),
                              (f(1.0) + 6, (x0 + 0.05, y0 - 1.4, zt + 0.82), (x0 + 0.05, yb, zt + 0.62))], 30, 4.0)


# --- 4 jawab2: the spark, the water out, the drop, the next leaf -----------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    zt, yb = c.zt, y0 + 0.1
    H1, H2 = c.H1, c.H2
    cam = (x0 - 0.06, y0 - 1.85, zt + 0.78)
    look = (x0 - 0.06, yb, zt + 0.6)
    # the spark rides leaf 1 from its tip to its hinge (local to the hinge)
    sp1 = c.sp1
    hl = H1.location
    a, b = f(0.05), f(0.24)
    sp1.scale = (1, 1, 1)
    g.appear(sp1, a, b + 4)
    d.key(sp1, a, location=(x0 + 0.5 - hl.x, -0.03, 0.02))
    d.key(sp1, b, location=(0.0, -0.03, 0.0))
    pk.pop_text("listrik", "sinyal LISTRIK", (x0 + 0.1, yb - 0.1, zt + 1.12), 0.085, (255, 230, 90), a + 4,
                f(0.32), cam=cam, emit=1.0)
    m_sp = d.mat("percik", (255, 230, 90), 0.3, emit=4.0)
    sp2 = d.ball("percik2", 0.018, (x0 + 0.02, yb - 0.03, zt + 0.5), (255, 230, 90), line=0, seg=12)
    sp2.data.materials[0] = m_sp
    sp2.scale = (1, 1, 1)
    g.appear(sp2, b + 2, f(0.32))
    d.key(sp2, b + 2, location=(x0 + 0.02, yb - 0.06, zt + 0.5))
    d.key(sp2, f(0.32) - 2, location=(c.C1.x, yb - 0.06, c.C1.z - 0.036))
    # the lower cells let their water out, the leaf drops
    t0 = f(0.32)
    for i, (cw, w) in enumerate(c.cells["bawah"]):
        d.key(w, t0 + i * 2, scale=(1, 1, 1))
        d.key(w, t0 + 18 + i * 2, scale=(0.3, 0.3, 0.3))
        d.key(cw, t0 + i * 2, scale=(1, 1, 1))
        d.key(cw, t0 + 18 + i * 2, scale=(0.8, 0.8, 0.72))
        p = g.wpos(cw)
        dr = d.ball(f"air_keluar{i}", 0.012, (p.x, p.y - 0.02, p.z), (80, 160, 240), line=0, seg=10)
        dr.data.materials[0] = d.mat("air_naik", (80, 160, 240), 0.2, emit=0.6)
        dr.scale = (1, 1, 1)
        g.appear(dr, t0 + 4 + i * 2, t0 + 34 + i * 2)
        d.key(dr, t0 + 4 + i * 2, location=(p.x, p.y - 0.02, p.z))
        d.key(dr, t0 + 34 + i * 2, location=(p.x + (i - 1.5) * 0.05, p.y - 0.06, p.z - 0.2))
    pk.pop_text("keluar", "sel membuang AIR", (c.C1.x + 0.02, yb - 0.1, zt + 0.66), 0.029, (120, 200, 255), t0 + 4,
                f(0.56), cam=(x0 - 0.08, y0 - 0.6, zt + 0.6), emit=1.0)
    t1 = f(0.5)
    d.key(H1, t1, rotation_euler=(0, R(-26), 0))
    d.key(H1, t1 + 10, rotation_euler=(0, R(42), 0))
    for i, (h, sy) in enumerate(c.hinges1):
        d.key(h, t1 - 2 + i, rotation_euler=(0, 0, 0))
        d.key(h, t1 + 8 + i, rotation_euler=(sy * R(78), 0, 0))
    pk.pop_text("lipat_lab", "daun TERLIPAT", (x0 + 0.15, yb - 0.1, zt + 1.12), 0.085, (255, 230, 120), t1 + 4,
                f(0.66), cam=cam, emit=0.8)
    # the signal runs up the stem to the next leaf, which drops too
    sp3 = d.ball("percik3", 0.018, (x0 - 0.22, yb - 0.04, zt + 0.5), (255, 230, 90), line=0, seg=12)
    sp3.data.materials[0] = m_sp
    sp3.scale = (1, 1, 1)
    a3, b3 = f(0.64), f(0.78)
    g.appear(sp3, a3, b3 + 2)
    d.key(sp3, a3, location=(x0 - 0.22, yb - 0.045, zt + 0.5))
    d.key(sp3, a3 + round((b3 - a3) * 0.6), location=(x0 - 0.22, yb - 0.045, zt + 0.78))
    d.key(sp3, b3, location=(x0 - 0.4, yb - 0.04, zt + 0.78))
    d.key(H2, b3, rotation_euler=(0, R(10), 0))
    d.key(H2, b3 + 10, rotation_euler=(0, R(-42), 0))
    for i, (h, sy) in enumerate(c.hinges2):
        d.key(h, b3 - 2 + i, rotation_euler=(0, 0, 0))
        d.key(h, b3 + 8 + i, rotation_euler=(sy * R(78), 0, 0))
    pk.pop_text("sebelah", "merambat ke daun SEBELAH", (x0 - 0.12, yb - 0.1, zt + 1.12), 0.07, (255, 230, 120),
                a3 + 4, f(1.0) + 6, cam=cam, emit=0.8)
    c.shot("percik", f(0.0) - 6, [(f(0.0) - 6, (x0 + 0.15, y0 - 1.2, zt + 0.75), (x0 + 0.18, yb, zt + 0.6)),
                                  (f(0.3), (x0 + 0.1, y0 - 1.1, zt + 0.72), (x0 + 0.1, yb, zt + 0.58))], 30, 4.0)
    c.shot("buang", f(0.3), [(f(0.3), (x0 - 0.08, y0 - 0.6, zt + 0.6), (c.C1.x + 0.02, yb, c.C1.z - 0.02)),
                             (f(0.48), (x0 - 0.06, y0 - 0.66, zt + 0.6), (c.C1.x + 0.03, yb, c.C1.z - 0.02))],
           32, 3.5)
    c.shot("jatuh", f(0.48), [(f(0.48), (x0 + 0.05, y0 - 1.5, zt + 0.82), (x0 + 0.05, yb, zt + 0.6)),
                              (f(0.62), (x0 + 0.03, y0 - 1.55, zt + 0.82), (x0 + 0.03, yb, zt + 0.6))], 30, 4.0)
    c.shot("sebelah", f(0.62), [(f(0.62), cam, look),
                                (f(1.0) + 6, (x0 - 0.1, y0 - 1.75, zt + 0.8), (x0 - 0.1, yb, zt + 0.62))], 30, 5.0)


# --- 5 hasil: the caterpillar gives up -----------------------------------------------------------
def _hasil(c, dodi, rina):
    f = lambda u: c.at(5, u)
    L = c.leaves[3]
    tp = tip(L)
    ry, rz = PY - 0.38, SZ + 0.006
    U = ulat("ulat", (29.72, ry, rz + 0.016))
    root = U["root"]
    x_end = tp.x - 0.01
    z0 = rz + 0.016
    P0, P1 = (29.72, ry, z0), (x_end, ry, z0)
    d.key(root, 1, location=P0, rotation_euler=(0, 0, 0))
    d.key(root, f(0.02), location=P0)
    d.key(root, f(0.2), location=P1)
    for k, b in enumerate(U["body"]):
        bx, by, bz = tuple(b.location)
        fr, i = f(0.02), 0
        while fr < f(0.2):
            d.key(b, fr + k, location=(bx, by, bz + (0.01 if i % 2 else 0.0)))
            fr += 6
            i += 1
        d.key(b, f(0.2) + k, location=(bx, by, bz))
    hd = U["head"]
    bite = f(0.3)
    d.key(hd, 1, rotation_euler=(0, 0, 0), location=tuple(hd.location))
    d.key(hd, f(0.22), rotation_euler=(0, 0, 0), location=tuple(hd.location))
    up = Vector(hd.location) + Vector((0.004, 0, max(0.0, tp.z - 0.02 - (rz + 0.016))))
    d.key(hd, bite - 2, rotation_euler=(0, R(-40), 0), location=tuple(up))
    d.key(hd, bite + 1, rotation_euler=(0, R(-40), 0), location=tuple(up))
    # the leaf snaps shut and drops away from the mouth; the neighbours follow
    fold(L, bite, dur=5, step=0.8, droop=R(45))
    for k in (0, 1, 2):
        fold(c.leaves[k], bite + 8 + 5 * k, droop=R(30))
    # startled: a hop, big eyes, a "!"
    d.key(hd, bite + 4, rotation_euler=(0, R(10), 0), location=(0, 0, 0))
    d.key(root, bite + 3, location=P1)
    d.key(root, bite + 7, location=(P1[0], P1[1], z0 + 0.04))
    d.key(root, bite + 11, location=P1)
    for e in U["eyes"]:
        d.key(e, 1, scale=(1, 1, 1))
        d.key(e, bite + 2, scale=(1, 1, 1))
        d.key(e, bite + 5, scale=(1.6, 1.6, 1.6))
        d.key(e, f(0.56), scale=(1.6, 1.6, 1.6))
        d.key(e, f(0.6), scale=(1, 1, 1))
    camc = (29.95, 0.3, 1.2)
    lookc = (30.0, 0.78, 0.5)
    pk.pop_text("kaget_ulat", "!", (x_end - 0.03, ry, rz + 0.12), 0.07, (255, 200, 60), bite + 4, f(0.52),
                cam=camc, emit=0.9)
    pk.pop_text("batal", "kaget, BATAL makan", above(camc, lookc, up=0.36, side=-0.04), 0.034, (255, 230, 120), f(0.4), f(0.6),
                cam=camc, emit=0.8, edge=(25, 22, 30))
    # it turns round and crawls off along the brick edge
    t2 = f(0.46)
    d.key(root, t2, location=P1, rotation_euler=(0, 0, 0))
    d.key(root, t2 + 10, location=P1, rotation_euler=(0, 0, math.pi))
    d.key(root, f(0.74), location=(P1[0] - 0.6, ry, z0), rotation_euler=(0, 0, math.pi))
    for k, b in enumerate(U["body"]):
        bx, by, bz = tuple(b.location)
        fr, i = t2 + 12, 0
        while fr < f(0.74):
            d.key(b, fr + k, location=(bx, by, bz + (0.01 if i % 2 else 0.0)))
            fr += 6
            i += 1
        d.key(b, f(0.74) + k, location=(bx, by, bz))
    # Rina: smart way to keep safe; the leaves fill with water and open again
    g.happy(rina, f(0.62), f(0.84))
    d.talk(rina, f(0.62), f(0.8), c.fps, 0.8)
    g.point_at(rina, f(0.62), f(0.8), arm="arm_l")
    c.hold["rina"].append((f(0.6), f(0.86)))
    g.nod(dodi, f(0.66), f(0.82), n=2)
    pk.pop_text("jaga", "cara dia JAGA DIRI", (30.35, 0.6, 2.35), 0.16, (235, 130, 0), f(0.64), f(0.84),
                cam=CAM_W, emit=0.3)
    t3 = f(0.84)
    for k in (0, 1, 2, 3):
        unfold(c.leaves[k], t3 + k * 2, dur=round(f(1.0) - t3), droop=R(45) if k == 3 else R(30))
    pk.pop_text("terisi", "air terisi lagi", above(CAM_P, LOOK_P, up=0.45), 0.045, (170, 220, 255), t3 + 4,
                f(1.0) + 4, cam=CAM_P, emit=0.9, edge=(25, 22, 30))
    pk.pop_text("terbuka_t", "daun TERBUKA", above(CAM_P, LOOK_P, up=0.33), 0.05, (255, 230, 120), t3 + 12,
                f(1.0) + 4, cam=CAM_P, emit=0.9, edge=(25, 22, 30))
    c.shot("ulat", f(0.0) - 6, [(f(0.0) - 6, camc, lookc),
                                (f(0.6), (29.96, 0.36, 1.17), lookc)], 30, 3.0)
    c.shot("jaga", f(0.6), [(f(0.6), CAM_W, LOOK_W),
                            (f(0.84), (30.24, -2.5, 1.34), LOOK_W)], 28, 5.0)
    c.shot("terbuka", f(0.84), [(f(0.84), CAM_P, LOOK_P),
                                (f(1.0) + 6, (30.15, 0.66, 1.46), LOOK_P)], 30, 5.0)


# --- outro ---------------------------------------------------------------------------------------------
def _outro(c, dodi, rina, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for P, loc, a in ((dodi, (29.45, 0.25), R(6)), (rina, (30.85, 0.25), R(-8))):
        r_ = P["root"]
        d.key(r_, 1, rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.0), rotation_euler=(0, 0, a))
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    g.wave(c, dodi, "dodi", f(0.54), c.last, arm="arm_r")
    g.wave(c, rina, "rina", f(0.54), c.last, arm="arm_l")
    c.shot("akhir", t, [(t, (30.15, -2.9, 1.4), (30.15, 0.5, 1.0)),
                        (f(1.0) + 12, (30.15, -2.65, 1.38), (30.15, 0.5, 1.0))], 28, 4.0)


def after_smooth(c):
    g.after_smooth(c)
