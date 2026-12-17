"""Choreography for "Kenapa kipas angin bikin adem padahal udaranya sama?" (story id kipas-adem).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  the kitchen on a hot day: Udin sets a heavy water jug on the table, sweats, switches on the standing
       fan and cools down; two thermometers show the room is just as hot everywhere
    1  "cold air like an AC?": snow blows out of the fan and Udin shivers; a fan has no cooler inside
    2  "cold because it's stirred?": swirls round the fan; a thermometer by the motor creeps up instead
    3  the lab: a slab of skin with sweat drops; heat climbs into the drops and leaves with the vapour
    4  still air: a damp layer sits on the skin and the drops hardly shrink; a little fan blows the damp
       layer away and the drops dry fast
    5  the kitchen: the fan alone in the empty corner does nothing to the thermometer; it cools bodies,
       not rooms; Udin switches it off
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Udin and Euis wave
"""
import math
import random

import bpy
from mathutils import Euler, Vector

import dunia as d
import gerak as g
import pustaka as pk

R = math.radians
UX, UY = -0.35, -0.1                     # where Udin stands by the fan
EX, EY, EF = 0.95, 0.25, R(-62)          # Euis in front, to the right
FX, FY = -1.05, 0.38                     # the standing fan
TOP = 0.55                               # table top
HOLD = (R(-78), 0, 0)
CAM_W = (0.0, -2.9, 1.5)
LOOK_W = (0.0, 0.6, 1.0)
PANAS = (255, 150, 60)


def front(a):
    return Vector((math.sin(a), -math.cos(a), 0))


def hand_point(P, name, arm, rot):
    side = "-1" if arm == "arm_l" else "1"
    P[arm].rotation_euler = rot
    bpy.context.view_layer.update()
    return g.wpos(bpy.data.objects[f"{name}.tangan{side}"]).copy()


# --- props -------------------------------------------------------------------------------------------
def kipas(name, loc, facing, s=1.0, h=1.05):
    """A standing fan facing (sin a, -cos a): round base, pole, motor, wire cage, three blades on a hub.
    Built at the origin with its front along -y, then moved. Returns the root, the hub and the head centre."""
    root = d.empty(name, (0, 0, 0))
    body = (236, 238, 242)
    blue = (90, 160, 220)
    d.cyl(f"{name}.alas", 0.17, 0.04, (0, 0, 0.02), body, root, verts=32, bevel=0.01, line=0.004)
    d.cyl(f"{name}.tiang", 0.017, h, (0, 0, h / 2 + 0.03), (200, 204, 210), root, verts=12, line=0.003, metal=0.3)
    d.box(f"{name}.tombol", (0.07, 0.04, 0.02), (0, -0.12, 0.05), blue, root, bevel=0.005, line=0.002)
    hz = h + 0.1
    d.ball(f"{name}.mesin", 0.07, (0, 0.06, hz), body, (1, 1.35, 1), root, line=0.004, seg=20)
    hub = d.empty(f"{name}.poros", (0, -0.07, hz), root)
    d.ball(f"{name}.tutup_poros", 0.03, (0, -0.08, hz), blue, (1, 0.6, 1), hub, line=0.003, seg=14)
    for k in range(3):
        a = k * 2 * math.pi / 3
        d.ball(f"{name}.baling{k}", 0.09, (math.sin(a) * 0.095, -0.07, hz + math.cos(a) * 0.095), (150, 200, 240),
               (0.55, 0.12, 1.0), hub, line=0.003, seg=16, rot=(0, a, 0))
    for k, (rr, yy) in enumerate(((0.2, -0.04), (0.2, -0.1), (0.13, -0.115), (0.06, -0.12))):
        d.torus(f"{name}.kerangka{k}", rr, 0.004, (0, yy, hz), (210, 214, 220), root, rot=(R(90), 0, 0))
    for k in range(8):
        a = k * math.pi / 4
        d.cyl(f"{name}.jeruji{k}", 0.003, 0.2, (math.sin(a) * 0.1, -0.12, hz + math.cos(a) * 0.1), (210, 214, 220),
              root, rot=(0, a, 0), verts=6, line=0)
    root.location = loc
    root.rotation_euler = (0, 0, facing)
    root.scale = (s, s, s)
    d.key(root, 1, location=loc, rotation_euler=(0, 0, facing))
    d.key(hub, 1, rotation_euler=(0, 0, 0))
    bpy.context.view_layer.update()
    return {"root": root, "hub": hub, "head": g.wpos(hub).copy(), "facing": facing}


def spin(hub, f0, f1, speed=26.0, ramp=14, start=0.0):
    """Turn the blades: speed in degrees a frame, easing up over `ramp` frames, keyed every 3 frames."""
    ang = start
    d.key(hub, f0, rotation_euler=(0, R(ang), 0))
    f = f0
    while f < f1:
        f += 3
        k = min(1.0, (f - f0) / ramp) if ramp else 1.0
        ang += speed * 3 * k
        d.key(hub, f, rotation_euler=(0, R(ang), 0))
    return ang


def spin_down(hub, f0, f1, speed=26.0, start=0.0):
    ang = start
    f = f0
    while f < f1:
        f += 3
        k = max(0.0, 1 - (f - f0) / (f1 - f0))
        ang += speed * 3 * k
        d.key(hub, f, rotation_euler=(0, R(ang), 0))
    return ang


def hembus(name, src, dst, f0, f1, n=6, col=(255, 255, 255), seed=1, every=15, spread=0.15):
    """Wind: thin pale streaks that leave src and run toward dst, again and again."""
    rr = random.Random(seed)
    m = pk.clear(name, col, 0.45, 0.3, emit=0.8)
    src, dst = Vector(src), Vector(dst)
    dv = dst - src
    yaw = math.atan2(-dv.x, dv.y)
    pit = math.atan2(dv.z, math.hypot(dv.x, dv.y))
    obs = []
    for k in range(n):
        off = Vector((rr.uniform(-1, 1), 0, rr.uniform(-1, 1))) * spread
        off.rotate(Euler((0, 0, yaw)))
        ob = d.ball(f"angin_{name}{k}", 0.012, tuple(src + off), col, (1, 7, 1), line=0, seg=8,
                    rot=(pit, 0, yaw))
        ob.data.materials[0] = m
        full = tuple(ob.scale)
        d.key(ob, 1, scale=(0, 0, 0))
        t = f0 + k * (every // max(1, n // 2))
        while t + every <= f1:
            d.key(ob, t - 1, scale=(0, 0, 0), location=tuple(src + off))
            d.key(ob, t, scale=full, location=tuple(src + off))
            d.key(ob, t + every - 1, scale=full, location=tuple(dst + off * 1.6))
            d.key(ob, t + every, scale=(0, 0, 0), location=tuple(dst + off * 1.6))
            t += every
        obs.append(ob)
    return obs


def termo(name, loc, lvl=0.62, h=0.4):
    """A thermometer standing on a little foot: a glass tube, a red bulb, a red column that can rise."""
    root = d.empty(name, loc)
    x, y, z = loc
    d.box(f"{name}.papan", (0.09, 0.02, h + 0.06), (x, y + 0.02, z + h / 2 + 0.03), (250, 248, 240), root,
          bevel=0.008, line=0.003)
    g_ = d.cyl(f"{name}.kaca", 0.016, h - 0.05, (x, y - 0.005, z + h / 2 + 0.06), (230, 240, 250), root, verts=16,
               line=0.002)
    g_.data.materials[0] = pk.clear("kaca_termo", (230, 240, 250), 0.35, 0.05)
    d.ball(f"{name}.bulb", 0.026, (x, y - 0.005, z + 0.06), (226, 40, 40), parent=root, line=0.002, seg=16)
    col = d.empty(f"{name}.kolom", (x, y - 0.005, z + 0.07), root)
    d.cyl(f"{name}.merah", 0.008, h - 0.09, (x, y - 0.005, z + 0.07 + (h - 0.09) / 2), (226, 40, 40), col,
          verts=12, line=0)
    for k in range(6):
        d.box(f"{name}.garis{k}", (0.018, 0.004, 0.003), (x + 0.025, y - 0.002, z + 0.1 + k * (h - 0.12) / 5),
              (60, 60, 60), root, bevel=0, line=0)
    col.scale = (1, 1, lvl)
    d.key(col, 1, scale=(1, 1, lvl))
    return {"root": root, "col": col}


def galon(name, loc):
    root = d.empty(name, (0, 0, 0))
    b = d.cyl(f"{name}.badan", 0.13, 0.32, (0, 0, 0.16), (120, 190, 240), root, verts=32, bevel=0.03, line=0.004)
    b.data.materials[0] = pk.clear("galon", (120, 190, 240), 0.6, 0.05, emit=0.05)
    for z in (0.09, 0.23):
        d.torus(f"{name}.ring{z}", 0.131, 0.006, (0, 0, z), (100, 170, 230), root)
    d.cyl(f"{name}.leher", 0.05, 0.06, (0, 0, 0.35), (120, 190, 240), root, verts=20, line=0.003)
    d.cyl(f"{name}.tutup", 0.055, 0.03, (0, 0, 0.39), (40, 110, 210), root, verts=20, line=0.003)
    root.location = loc
    return root


def salju(name, loc, s=0.03):
    root = d.empty(name, loc)
    m = d.mat("salju", (255, 255, 255), 0.4, emit=1.2)
    for k in range(3):
        b = d.box(f"{name}.{k}", (s * 0.18, s * 0.1, s * 2), loc, (255, 255, 255), root, bevel=0, line=0,
                  rot=(0, R(60 * k), 0))
        b.data.materials[0] = m
    return root


# --- build -------------------------------------------------------------------------------------------
def build(c):
    END = c.last
    for ob in bpy.data.objects:            # no kerupuk and no stove in this story
        if ob.name.startswith(("toples_kerupuk", "mentah", "bakul", "matang", "kompor", "tungku", "dudukan",
                               "api", "wajan", "pegangan", "minyak")):
            ob.hide_render = True
            ob.hide_viewport = True
    udin = d.person("Udin", dict(d.LOOK["warga_a"], shirt=(240, 200, 70), pants=(70, 80, 110)), (0.3, 0.32, 0),
                    facing=math.pi)
    euis = d.person("Euis", dict(d.LOOK["warga_d"], shirt=(120, 190, 170), pants=(150, 90, 120)), (EX, EY, 0),
                    facing=EF)
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"udin": udin, "euis": euis, "mbah": mbah}
    for P, ph in ((udin, 0.0), (euis, 1.3), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"udin": [], "euis": []}
    d.key(udin["root"], 1, location=(0.3, 0.32, 0), rotation_euler=(0, 0, math.pi))
    c.fan = kipas("kipas", (FX, FY, 0), g.heading(UX - FX, UY - FY))
    c.hand_l = hand_point(udin, "Udin", "arm_l", HOLD)
    c.hand_r = hand_point(udin, "Udin", "arm_r", HOLD)
    udin["arm_l"].rotation_euler = (0, 0, 0)
    udin["arm_r"].rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    c.t1 = termo("termo1", (-0.75, 0.82, TOP))
    c.t2 = termo("termo2", (0.5, 0.86, TOP))
    d.cyl("gelas_air", 0.04, 0.1, (0.05, 0.8, TOP + 0.05), (200, 230, 250), rough=0.1, bevel=0.005, line=0.003)
    _lab_build(c)
    _buka(c, udin, euis)
    _tebak(c, udin, euis)
    _tebak2(c, udin, euis)
    _jawab(c)
    _jawab2(c)
    _hasil(c, udin, euis)
    g.mbah_part(c, mbah)
    _outro(c, udin, euis, mbah)
    g.blinks(c, {"udin": (udin, 30, 91), "euis": (euis, 18, 79)})


def _lab_build(c):
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    c.zt = zt
    yb = y0 + 0.2
    c.skin_top = zt + 0.14
    d.box("kulit", (0.95, 0.5, 0.14), (x0, yb, zt + 0.07), (232, 168, 130), bevel=0.03, line=0.005)
    d.box("kulit.dalam", (0.95, 0.02, 0.1), (x0, yb - 0.25, zt + 0.06), (220, 120, 110), bevel=0.005, line=0)
    rr = random.Random(4)
    for k in range(14):
        d.cyl(f"pori{k}", 0.008, 0.004, (x0 + rr.uniform(-0.42, 0.42), yb + rr.uniform(-0.2, 0.2), zt + 0.141),
              (170, 110, 90), verts=10, line=0)
    m = pk.clear("keringat_lab", (150, 210, 250), 0.55, 0.03, emit=0.15)
    c.drops, c.drops2 = [], []
    for lst, tag in ((c.drops, "a"), (c.drops2, "b")):
        for k, (dx, dy, r) in enumerate(((-0.32, -0.06, 0.05), (-0.14, 0.05, 0.06), (0.04, -0.08, 0.055),
                                         (0.2, 0.06, 0.05), (0.35, -0.05, 0.045))):
            dr = d.dome(f"keringat_{tag}{k}", r, (x0 + dx, yb + dy, c.skin_top), (150, 210, 250),
                        (1, 1, 0.75), line=0.003, seg=24)
            dr.data.materials[0] = m
            lst.append(dr)
    for dr in c.drops:
        dr.scale = (1, 1, 0.75)
        g.show(dr, [(1, True), (c.at(4, 0.0) - 8, False)])
    for dr in c.drops2:
        dr.scale = (1, 1, 0.75)
        g.appear(dr, c.at(4, 0.0) - 8, c.at(5, 0.0) - 8)
    # a little fan for the second half
    c.labfan = kipas("kipas_lab", (x0 - 0.8, yb, zt), g.heading(1.0, 0.0), s=0.55, h=0.55)
    c.labfan["root"].scale = (0.55, 0.55, 0.55)
    g.appear(c.labfan["root"], c.at(4, 0.4), c.at(5, 0.0) - 8)
    d.key(c.labfan["root"], c.at(4, 0.4) - 1, scale=(0, 0, 0))


# --- 0 buka: the jug, the heat, the fan ------------------------------------------------------------
def _buka(c, udin, euis):
    f = lambda u: c.at(0, u)
    root = udin["root"]
    # he lowers the heavy jug onto the table
    hm = (c.hand_l + c.hand_r) / 2
    gl = galon("galon", (hm.x, hm.y + 0.12, hm.z - 0.2))
    d.key(gl, 1, location=(hm.x, hm.y + 0.12, hm.z - 0.2))
    d.key(gl, f(0.06), location=(hm.x, hm.y + 0.12, hm.z - 0.2))
    d.key(gl, f(0.16), location=(hm.x, 0.82, TOP))
    for arm in ("arm_l", "arm_r"):
        d.key(udin[arm], 1, rotation_euler=HOLD)
        d.key(udin[arm], f(0.06), rotation_euler=HOLD)
        d.key(udin[arm], f(0.15), rotation_euler=(R(-60), 0, 0))
        d.key(udin[arm], f(0.2), rotation_euler=(0, 0, 0))
    pk.pop_text("berat", "hhh... berat!", (0.05, -0.6, 1.9), 0.06, (255, 255, 255), f(0.04), f(0.2),
                cam=(-0.25, -1.75, 1.5), emit=0.8, edge=(25, 22, 30))
    # hot: he turns round, wipes his brow, walks to the fan
    g.turn(udin, f(0.2), f(0.24), 0.0)
    g.sweat(udin, "Udin", f(0.22), f(0.56), seed=3)
    g.scratch_head(udin, f(0.25), f(0.33), arm="arm_r")
    g.frown(udin, f(0.22), f(0.46))
    c.hold["udin"].append((f(0.22), f(0.46)))
    pk.pop_text("gerah", "panas bangeet...", (0.2, 0.0, 1.78), 0.08, PANAS, f(0.25), f(0.4),
                cam=(0.0, -1.3, 1.45), emit=0.9)
    g.walk(udin, f(0.33), f(0.42), (0.3, 0.32), (UX, UY))
    g.turn(udin, f(0.42), f(0.45), R(-25))
    # the fan goes on
    g.point_at(udin, f(0.44), f(0.48), arm="arm_l")
    on = f(0.47)
    pk.pop_text("klik", "klik!", (FX + 0.05, FY - 0.15, 0.3), 0.07, (255, 255, 255), on, on + 14,
                cam=(-0.5, -1.85, 1.35), emit=0.8)
    hub = c.fan["hub"]
    d.key(hub, 1, rotation_euler=(0, 0, 0))
    c.ang = spin(hub, on, c.at(5, 0.72))
    head = c.fan["head"]
    tgt = (UX + 0.05, UY, 1.15)
    hembus("kipas_buka", tuple(head + Vector((0.05, -0.02, 0))), tgt, on + 4, f(1.0) + 6, n=7, seed=2)
    g.happy(udin, f(0.52), f(0.68))
    c.hold["udin"].append((f(0.5), f(0.7)))
    pk.pop_text("adem", "adeeem~", (UX + 0.15, UY - 0.2, 1.72), 0.1, (150, 210, 255), f(0.52), f(0.68),
                cam=(-0.5, -1.85, 1.35), emit=0.9)
    # but the air is just as hot on both sides of the room
    pk.pop_text("suhu0", "sini 33°, sana 33°", (0.0, -0.3, 2.25), 0.11, (255, 90, 70), f(0.7), f(1.0) + 4,
                cam=CAM_W, emit=0.8, edge=(25, 22, 30))
    pk.pop_text("sama", "udaranya SAMA panasnya", (0.0, -0.3, 2.45), 0.12, (255, 230, 120), f(0.78), f(1.0) + 4,
                cam=CAM_W, emit=0.9)
    g.scratch_head(euis, f(0.8), f(0.96), arm="arm_l")
    c.shot("galon", 1, [(1, (-0.25, -1.75, 1.5), (0.35, 0.55, 1.05)),
                        (f(0.2), (-0.2, -1.6, 1.5), (0.35, 0.55, 1.05))], 28, 4.0)
    c.shot("gerah", f(0.2), [(f(0.2), (0.25, -1.3, 1.45), (0.28, 0.32, 1.35)),
                             (f(0.42), (-0.3, -1.65, 1.45), (UX, UY, 1.35))], 26, 3.5)
    c.shot("kipas", f(0.42), [(f(0.42), (-0.5, -1.85, 1.35), (-0.7, 0.15, 1.0)),
                              (f(0.7), (-0.55, -1.7, 1.35), (-0.7, 0.15, 1.02))], 28, 4.0)
    c.shot("termo", f(0.7), [(f(0.7), CAM_W, LOOK_W),
                             (f(1.0) + 6, (0.0, -2.7, 1.48), LOOK_W)], 26, 5.0)


# --- 1 tebak: snow out of the fan ------------------------------------------------------------------
def _tebak(c, udin, euis):
    f = lambda u: c.at(1, u)
    d.talk(euis, f(0.0), f(0.28), c.fps, 1.0)
    g.point_at(euis, f(0.03), f(0.28), arm="arm_l")
    g.happy(euis, f(0.05), f(0.28))
    c.hold["euis"].append((f(0.03), f(0.3)))
    head = c.fan["head"]
    a, b = f(0.3), f(0.62)
    rr = random.Random(7)
    for k in range(14):
        s = salju(f"salju{k}", tuple(head))
        t0 = a + k * 2
        st = head + Vector((rr.uniform(0.02, 0.08), rr.uniform(-0.05, 0.05), rr.uniform(-0.08, 0.08)))
        en = Vector((UX + rr.uniform(-0.15, 0.25), UY + rr.uniform(-0.3, 0.1), rr.uniform(0.9, 1.5)))
        s.scale = (1, 1, 1)
        g.appear(s, t0, b)
        d.key(s, t0, location=tuple(st), rotation_euler=(0, 0, 0))
        d.key(s, b - 1, location=tuple(en), rotation_euler=(0, R(rr.uniform(180, 400)), 0))
    # Udin shivers, arms wrapped round himself
    for arm, sz in (("arm_l", -1), ("arm_r", 1)):
        d.key(udin[arm], a + 4, rotation_euler=(0, 0, 0))
        d.key(udin[arm], a + 10, rotation_euler=(R(-70), 0, R(-55 * sz)))
        d.key(udin[arm], b - 2, rotation_euler=(R(-70), 0, R(-55 * sz)))
        d.key(udin[arm], b + 6, rotation_euler=(0, 0, 0))
    g.shake_head(udin, a + 8, b - 4, n=12, ang=6)
    pk.pop_text("brrr", "brrr...", (UX + 0.2, UY - 0.2, 1.72), 0.09, (170, 220, 255), a + 6, b,
                cam=(-0.5, -1.6, 1.3), emit=0.9)
    pk.pop_text("ac", "kayak AC?", (FX + 0.1, FY - 0.1, 1.5), 0.08, (170, 220, 255), a + 14, b,
                cam=(-0.5, -1.6, 1.3), emit=0.9)
    pk.pop_text("pendingin", "kipas nggak punya PENDINGIN", (0.0, -0.3, 2.5), 0.12, (255, 230, 120), f(0.66),
                f(1.0) + 4, cam=CAM_W, emit=0.9)
    pk.pop_text("baling", "cuma baling-baling + mesin", (0.0, -0.3, 2.3), 0.095, (255, 255, 255), f(0.76),
                f(1.0) + 4, cam=CAM_W, emit=0.9)
    g.shake_head(udin, f(0.68), f(0.9), n=4, ang=18)
    g.frown(euis, f(0.68), f(1.0) + 4)
    came = (EX - 0.5, EY - 1.5, 1.45)
    c.shot("euis", f(0.0) - 6, [(f(0.0) - 6, came, (EX, EY, 1.35)),
                                (f(0.3), (EX - 0.45, EY - 1.4, 1.45), (EX, EY, 1.35))], 30, 3.5)
    c.shot("salju", f(0.3), [(f(0.3), (-0.5, -1.6, 1.3), (-0.7, 0.15, 1.1)),
                             (f(0.64), (-0.55, -1.5, 1.3), (-0.7, 0.15, 1.1))], 28, 4.0)
    c.shot("bukan_ac", f(0.64), [(f(0.64), CAM_W, LOOK_W),
                                 (f(1.0) + 6, (0.0, -2.7, 1.48), LOOK_W)], 26, 5.0)


# --- 2 tebak2: stirred air is not cold air ---------------------------------------------------------
def _tebak2(c, udin, euis):
    f = lambda u: c.at(2, u)
    d.talk(udin, f(0.0), f(0.26), c.fps, 1.0)
    g.scratch_head(udin, f(0.03), f(0.26), arm="arm_r")
    head = c.fan["head"]
    a, b = f(0.28), f(0.56)
    m = d.mat("pusaran", (200, 230, 255), 0.4, emit=1.0)
    for k in range(3):
        pv = d.empty(f"pusaran{k}", tuple(head + Vector((0.18 + 0.14 * k, 0.03, 0))))
        t = d.torus(f"pusaran{k}.cincin", 0.09 + 0.03 * k, 0.006, tuple(pv.location), (200, 230, 255), pv,
                    rot=(0, R(90), R(20)))
        t.data.materials[0] = m
        pv.scale = (1, 1, 1)
        g.appear(pv, a + k * 4, b)
        d.key(pv, a + k * 4, rotation_euler=(0, 0, 0))
        d.key(pv, b - 1, rotation_euler=(R(720), 0, 0))
    pk.pop_text("putar", "diputar = dingin?", (FX, FY - 0.15, 1.5), 0.05, (170, 220, 255), a + 4, b,
                cam=(-1.05, -0.85, 1.35), emit=0.8, edge=(25, 22, 30))
    # a thermometer right behind the motor creeps up instead
    t3 = termo("termo3", (FX - 0.2, FY + 0.07, 0.9), lvl=0.62, h=0.36)
    d.cyl("rak_termo3", 0.05, 0.9, (FX - 0.2, FY + 0.07, 0.45), (120, 80, 50), verts=12, line=0.003)
    col = t3["col"]
    d.key(col, b, scale=(1, 1, 0.62))
    d.key(col, f(0.8), scale=(1, 1, 0.74))
    lo = t3["root"].location
    pk.pop_text("suhu_motor", "33° jadi 34°", (lo.x + 0.04, lo.y - 0.05, 1.38), 0.05, (255, 90, 70), b + 6,
                f(1.0) + 4, cam=(-1.05, -0.85, 1.35), emit=0.8, edge=(25, 22, 30))
    pk.pop_text("hangat", "mesin malah bikin", (FX - 0.02, FY - 0.15, 1.6), 0.045,
                (255, 255, 255), f(0.64), f(1.0) + 4, cam=(-1.05, -0.85, 1.35), emit=0.8, edge=(25, 22, 30))
    pk.pop_text("hangat2", "sedikit HANGAT", (FX - 0.02, FY - 0.15, 1.52), 0.055,
                (255, 160, 60), f(0.68), f(1.0) + 4, cam=(-1.05, -0.85, 1.35), emit=0.8, edge=(25, 22, 30))
    g.shake_head(euis, f(0.62), f(0.84), n=4, ang=18)
    camu = (UX + 0.15, UY - 1.4, 1.42)
    c.shot("udin", f(0.0) - 6, [(f(0.0) - 6, camu, (UX, UY, 1.45)),
                                (f(0.28), (UX + 0.2, UY - 1.3, 1.42), (UX, UY, 1.45))], 28, 3.5)
    c.shot("pusaran", f(0.28), [(f(0.28), (-1.05, -0.85, 1.35), (FX, FY - 0.05, 1.1)),
                                (f(1.0) + 6, (-1.05, -0.78, 1.35), (FX, FY - 0.05, 1.1))], 30, 4.0)


# --- 3 jawab: sweat carries the heat away -----------------------------------------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    zt, yb = c.zt, y0 + 0.2
    cam = (x0, y0 - 1.45, zt + 0.7)
    look = (x0, yb, zt + 0.25)
    camu2 = (x0 - 0.05, y0 - 1.15, zt + 0.6)
    pk.pop_text("keringat_t", "badan buang panas lewat KERINGAT", (x0, yb - 0.1, zt + 0.72), 0.052,
                (255, 230, 120), f(0.04), f(0.4), cam=cam, emit=0.9)
    # heat: orange sparks climb from the skin into each drop
    mh = d.mat("panas_lab", PANAS, 0.4, emit=2.5)
    rr = random.Random(5)
    for k, dr in enumerate(c.drops):
        p = dr.location
        for j in range(3):
            h = d.ball(f"panas{k}{j}", 0.012, (p.x, p.y, zt + 0.04), PANAS, line=0, seg=8)
            h.data.materials[0] = mh
            t0 = f(0.1) + k * 4 + j * 9
            h.scale = (1, 1, 1)
            g.appear(h, t0, f(0.62) + j * 4)
            d.key(h, t0, location=(p.x + rr.uniform(-0.02, 0.02), p.y, zt + 0.06))
            d.key(h, t0 + 16, location=(p.x + rr.uniform(-0.015, 0.015), p.y, c.skin_top + 0.02))
            d.key(h, f(0.42) + j * 4, location=(p.x, p.y, c.skin_top + 0.025))
            d.key(h, f(0.62) + j * 4 - 1, location=(p.x + rr.uniform(-0.05, 0.05), p.y, c.skin_top + 0.4))
    # the drops dry up into vapour, and the heat goes with it
    t1 = f(0.42)
    for k, dr in enumerate(c.drops):
        d.key(dr, t1 + k * 3, scale=(1, 1, 0.75))
        d.key(dr, f(0.75) + k * 3, scale=(0.35, 0.35, 0.2))
        pk.puff(f"uap_lab{k}", (dr.location.x, dr.location.y, c.skin_top + 0.03), t1 + 4 + k * 3, n=5, s=0.45,
                seed=k, rise=0.35)
    pk.pop_text("menguap", "keringat MENGUAP", (x0 - 0.05, yb - 0.1, zt + 0.66), 0.06, (150, 210, 255), t1 + 4,
                f(0.7), cam=camu2, emit=0.9)
    pk.pop_text("bawa", "membawa PANAS pergi", (x0 - 0.05, yb - 0.1, zt + 0.66), 0.06, PANAS, f(0.72), f(1.0) + 6,
                cam=camu2, emit=0.9)
    c.shot("kulit", f(0.0) - 8, [(f(0.0) - 8, cam, look),
                                 (f(0.4), (x0 + 0.05, y0 - 1.3, zt + 0.66), look)], 30, 4.0)
    c.shot("uap", f(0.4), [(f(0.4), camu2, (x0 - 0.05, yb, zt + 0.28)),
                           (f(1.0) + 6, (x0 - 0.05, y0 - 1.25, zt + 0.62), (x0 - 0.05, yb, zt + 0.3))], 30, 3.5)


# --- 4 jawab2: damp still air, then a breeze --------------------------------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    zt, yb = c.zt, y0 + 0.2
    cam = (x0 - 0.3, y0 - 1.7, zt + 0.75)
    look = (x0 - 0.3, yb, zt + 0.25)
    lembap = d.box("udara_lembap", (0.95, 0.5, 0.16), (x0, yb, c.skin_top + 0.09), (210, 230, 250), bevel=0.06,
                   line=0)
    lembap.data.materials[0] = pk.clear("lembap", (210, 230, 250), 0.35, 0.5, emit=0.3)
    lembap.scale = (1, 1, 1)
    g.appear(lembap, f(0.06), f(0.75))
    pk.pop_text("lembap_t", "udara LEMBAP nempel di kulit", (x0, yb - 0.1, zt + 0.72), 0.06, (200, 225, 255),
                f(0.08), f(0.4), cam=cam, emit=0.9)
    for k, dr in enumerate(c.drops2):
        d.key(dr, f(0.1), scale=(1, 1, 0.75))
        d.key(dr, f(0.45), scale=(0.94, 0.94, 0.7))
    pk.pop_text("susah", "keringat SUSAH menguap", (x0, yb - 0.1, zt + 0.62), 0.055, (255, 255, 255), f(0.2),
                f(0.4), cam=cam, emit=0.9)
    # a little fan blows the damp air off
    fan = c.labfan
    on = f(0.45)
    d.key(fan["hub"], 1, rotation_euler=(0, 0, 0))
    spin(fan["hub"], on, f(1.0) + 6, speed=30)
    hembus("lab", tuple(fan["head"] + Vector((0.1, 0, -0.08))), (x0 + 0.55, yb, c.skin_top + 0.08), on + 4,
           f(1.0) + 6, n=8, seed=4, every=16, spread=0.08)
    d.key(lembap, on + 6, location=(x0, yb, c.skin_top + 0.09), scale=(1, 1, 1))
    d.key(lembap, f(0.74), location=(x0 + 0.75, yb, c.skin_top + 0.14), scale=(0.2, 0.9, 0.8))
    for k, dr in enumerate(c.drops2):
        d.key(dr, on + 10 + k * 3, scale=(0.94, 0.94, 0.7))
        d.key(dr, f(0.8) + k * 2, scale=(0.25, 0.25, 0.15))
        pk.puff(f"uap_lab2_{k}", (dr.location.x, dr.location.y, c.skin_top + 0.03), on + 12 + k * 3, n=5,
                s=0.45, seed=10 + k, rise=0.3)
    pk.pop_text("pergi", "kipas meniup udara lembap PERGI", (x0 - 0.3, yb - 0.1, zt + 0.72), 0.07, (255, 230, 120),
                on + 6, f(0.75), cam=cam, emit=0.9)
    pk.pop_text("cepat", "keringat cepat menguap = ADEM", (x0 - 0.3, yb - 0.1, zt + 0.72), 0.07, (150, 210, 255),
                f(0.77), f(1.0) + 6, cam=cam, emit=0.9)
    c.shot("lembap", f(0.0) - 8, [(f(0.0) - 8, (x0, y0 - 1.3, zt + 0.66), (x0, yb, zt + 0.25)),
                                  (f(0.42), (x0, y0 - 1.2, zt + 0.62), (x0, yb, zt + 0.25))], 30, 4.0)
    c.shot("tiup", f(0.42), [(f(0.42), cam, look),
                             (f(1.0) + 6, (x0 - 0.28, y0 - 1.6, zt + 0.73), look)], 26, 5.0)


# --- 5 hasil: a fan cools people, not rooms ---------------------------------------------------------
def _hasil(c, udin, euis):
    f = lambda u: c.at(5, u)
    # the fan alone in its corner: the thermometer beside it does not move
    t4 = termo("termo4", (FX + 0.42, FY - 0.08, 0.0), lvl=0.62, h=0.42)
    t4["root"].scale = (1, 1, 1)
    g.appear(t4["root"], f(0.0) - 8, f(0.4))
    lo = t4["root"].location
    camk = (FX + 0.3, FY - 1.7, 1.05)
    pk.pop_text("kosong", "kamar kosong: tetap 33°", (FX + 0.3, FY - 0.15, 1.68), 0.06, (255, 230, 120), f(0.06),
                f(0.38), cam=camk, emit=0.8, edge=(25, 22, 30))
    hembus("hasil", tuple(c.fan["head"] + Vector((0.05, -0.02, 0))), (FX + 0.9, FY + 0.2, 1.0), f(0.0) - 8,
           f(0.4), n=6, seed=9)
    # it cools bodies; Udin has stepped back from the fan while we were in the lab
    r_ = udin["root"]
    t = c.at(3, 0.0)
    d.key(r_, t - 1, location=(UX, UY, 0.0), rotation_euler=(0, 0, R(-25)))
    d.key(r_, t, location=(0.35, 0.3, 0.0), rotation_euler=(0, 0, 0))
    d.key(r_, f(0.6) - 4, location=(0.35, 0.3, 0.0), rotation_euler=(0, 0, 0))
    g.point_at(udin, f(0.42), f(0.58), arm="arm_r")
    d.talk(udin, f(0.42), f(0.6), c.fps, 0.9)
    pk.pop_text("badan", "yang didinginkan itu BADAN kamu", (0.0, -0.3, 2.45), 0.1, (255, 230, 120), f(0.44),
                f(0.62), cam=CAM_W, emit=0.9)
    g.nod(euis, f(0.48), f(0.62), n=2)
    # Udin walks back and switches it off; the blades run down
    g.walk(udin, f(0.6), f(0.68), (0.35, 0.3), (UX, UY))
    g.turn(udin, f(0.68), f(0.71), R(-25))
    g.point_at(udin, f(0.7), f(0.76), arm="arm_l")
    off = c.at(5, 0.72)
    pk.pop_text("klik2", "klik!", (FX + 0.05, FY - 0.15, 0.3), 0.07, (255, 255, 255), off, off + 14,
                cam=(-0.5, -1.85, 1.35), emit=0.8)
    spin_down(c.fan["hub"], off, off + 30, start=c.ang)
    pk.pop_text("matikan", "matikan kalau keluar kamar", (-0.55, -0.2, 2.25), 0.09, (255, 230, 120), off + 6,
                f(1.0) + 4, cam=(-0.5, -2.4, 1.5), emit=0.8, edge=(25, 22, 30))
    pk.pop_text("hemat", "hemat listrik!", (-0.55, -0.2, 2.08), 0.1, (150, 240, 150), f(0.84), f(1.0) + 4,
                cam=(-0.5, -2.4, 1.5), emit=0.8, edge=(25, 22, 30))
    g.proud(euis, f(0.84), f(1.0) + 4)
    c.shot("kosong", f(0.0) - 8, [(f(0.0) - 8, camk, (FX + 0.3, FY + 0.1, 0.98)),
                                  (f(0.4), (FX + 0.3, FY - 1.6, 1.05), (FX + 0.3, FY + 0.1, 1.0))], 28, 4.0)
    c.shot("badanmu", f(0.4), [(f(0.4), CAM_W, LOOK_W),
                               (f(0.62), (0.0, -2.75, 1.48), LOOK_W)], 26, 5.0)
    c.shot("matikan", f(0.62), [(f(0.62), (-0.5, -2.4, 1.5), (-0.6, 0.15, 1.2)),
                                (f(1.0) + 6, (-0.45, -2.55, 1.52), (-0.55, 0.15, 1.22))], 26, 4.0)


# --- outro -------------------------------------------------------------------------------------------
def _outro(c, udin, euis, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for P, loc, a in ((udin, (-0.35, 0.15), R(6)), (euis, (0.45, 0.2), R(-8))):
        r_ = P["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.0), rotation_euler=(0, 0, a))
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    g.wave(c, udin, "udin", f(0.54), c.last, arm="arm_r")
    g.wave(c, euis, "euis", f(0.54), c.last, arm="arm_l")
    c.shot("akhir", t, [(t, (0.05, -2.9, 1.5), (0.03, 0.3, 1.1)),
                        (f(1.0) + 12, (0.05, -2.65, 1.48), (0.03, 0.3, 1.1))], 28, 4.0)


def after_smooth(c):
    g.after_smooth(c)
    for ob in bpy.data.objects:            # blades and wind run at an even pace
        if ob.name.endswith(".poros") or ob.name.startswith("angin_"):
            ad = ob.animation_data
            if ad and ad.action:
                for fc in ad.action.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
