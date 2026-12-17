"""Choreography for "Kenapa jalan panas kelihatan basah?" (story id aspal-basah).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  noon: Slamet rides to the market down a long hot road; a shiny puddle lies ahead, and it keeps
       sliding away; he stops where it was: dry
    1  Yuni at her stall: "it dries up as the bike comes!"; in her picture the bike hits a puddle and it
       hisses into steam; Slamet shakes his head
    2  Slamet dizzy (stars, sweat, wobbling head): "he hasn't drunk enough"; but Yuni and a passer-by
       see the same puddle and point at it
    3  cut-away: layers of air over a slab of asphalt, hot red at the bottom, cool blue on top; a ray of
       sunlight that should hit the road bends up instead
    4  little Slamet on a little road: light from the blue sky dips to the road and bends up into his
       eye, so the road shows a patch of sky, shiny like water
    5  "FATAMORGANA"; a desert oasis that melts away; Slamet stoops to wash his face on the dry road
       and jumps up off the hot asphalt
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Slamet, Yuni and the passer-by wave
"""
import math
import random

import bpy
from mathutils import Vector

import dunia as d
import gerak as g
import latar
import pustaka as pk

R = math.radians
X = 120.0          # the road set
STOP = 6.2         # where Slamet's scooter comes to rest (y)
AHEAD = 8.5        # the mirage keeps this far ahead of the scooter


clear, ease, face_cam, bez, beam, puff, pop_text = (pk.clear, pk.ease, pk.face_cam, pk.bez, pk.beam, pk.puff,
                                                    pk.pop_text)


def build(c):
    END = c.last
    c.X = X
    c.J = latar.jalan(X)
    c.G = latar.gurun(150.0)
    c.M = pk.motor("motor_slamet", (X, -6.0, 0), col=(40, 150, 110), facing=R(90), s=1.0)
    slamet = d.person("Slamet", dict(d.LOOK["warga_b"], shirt=(240, 186, 56), pants=(64, 70, 96)),
                      (X, -6.0 - 0.12, 0.35), facing=math.pi)
    yuni = d.person("Yuni", dict(d.LOOK["warga_d"], shirt=(70, 168, 182), pants=(96, 70, 132)),
                    (X + 1.85, 6.8, 0), facing=R(-45))
    for part in ("kerudung", "jilbab"):
        g.recolor(f"Yuni.{part}", (236, 140, 64), "kerudung_yuni")
    darto = d.person("Darto", dict(d.LOOK["warga_a"], shirt=(200, 70, 60), pants=(70, 80, 110)),
                     (X - 2.6, -1.5, 0), facing=math.pi)
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"slamet": slamet, "yuni": yuni, "darto": darto, "mbah": mbah}
    for P, ph in ((slamet, 0.0), (yuni, 1.7), (darto, 2.4), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    c.hold = {"slamet": [], "yuni": [], "darto": []}
    _shimmer(c, END)

    _buka(c, slamet)
    _tebak(c, slamet, yuni)
    _tebak2(c, slamet, yuni, darto)
    _jawab(c)
    _jawab2(c)
    _hasil(c, slamet, yuni, darto)
    g.mbah_part(c, mbah)
    _outro(c, slamet, yuni, darto, mbah)
    g.blinks(c, {"slamet": (slamet, 30, 97), "yuni": (yuni, 20, 83), "darto": (darto, 44, 101)})


def _shimmer(c, END):
    """The mirage never sits still: its sheen wobbles and its glints flicker."""
    air, kil = c.J["genangan_air"], c.J["genangan_kilau"]
    sx, sy = air.scale[0], air.scale[1]
    fr, i = 1, 0
    while fr < END:
        w = 1.0 + (0.08 if i % 2 else -0.04)
        d.key(air, fr, scale=(sx * w, sy * (2.0 - w), 1))
        d.key(kil, fr, scale=(1.0 + (0.15 if i % 3 == 0 else 0.0), 1, 1),
              location=(0.04 * (1 if i % 2 else -1), 0, 0.004))
        fr += 7
        i += 1


def motor_y(fr, f0, f1, y0, y1):
    if f1 <= f0:
        return y1
    return y0 + (y1 - y0) * ease((fr - f0) / (f1 - f0))


# --- 0 buka: the puddle that keeps running away ---------------------------------------------------
def _buka(c, slamet):
    f = lambda u: c.at(0, u)
    M = c.M
    root = slamet["root"]
    g.ride_pose(slamet, 1, True)
    a, b = 1, f(0.62)
    pk.ride(M, a, b, (X, -6.0), (X, STOP), extra=[(root, (0, -0.12))])
    mir = c.J["genangan"]
    d.key(mir, a, location=(X, -6.0 + AHEAD, 0.026))
    d.key(mir, b, location=(X, STOP + AHEAD, 0.026))
    c.my = lambda fr: motor_y(fr, a, b, -6.0, STOP)
    # he stops, puts his feet down, looks at the dry road, then ahead again
    for k in ("leg_l", "leg_r"):
        d.key(slamet[k], b - 4, rotation_euler=(R(-78), 0, 0))
        d.key(slamet[k], b + 4, rotation_euler=(R(-40), 0, R(14 if k == "leg_l" else -14)))
    hd = slamet["head"]
    g.calm(hd, b, f(0.8))
    d.key(hd, b, rotation_euler=(0, 0, 0))
    d.key(hd, b + 6, rotation_euler=(R(26), 0, 0))
    d.key(hd, f(0.73), rotation_euler=(R(26), 0, R(10)))
    d.key(hd, f(0.78), rotation_euler=(0, 0, 0))
    puff("debu_rem", (X, STOP - 0.3, 0.05), b - 2, n=6, s=0.8, seed=5, col=(214, 196, 160), rise=0.25)
    g.shrug(slamet, f(0.8), f(1.0) + 6)
    c.hold["slamet"].append((f(0.8), f(1.0) + 6))
    for e in slamet["eyes"]:
        d.key(e, f(0.8), scale=(1, 1, 1))
        d.key(e, f(0.83), scale=(1.25, 1.25, 1.35))
        d.key(e, f(1.0) + 4, scale=(1.2, 1.2, 1.3))
        d.key(e, f(1.0) + 8, scale=(1, 1, 1))
    # cameras
    my = c.my
    c.shot("terik", 1, [(1, (X + 1.3, -10.8, 2.0), (X, 4.0, 0.3)),
                        (f(0.2), (X + 1.2, -10.0, 2.0), (X, 6.0, 0.3))], 30, 5.0)
    f2, f3 = f(0.2), f(0.46)
    c.shot("kejar", f2, [(f2, (X + 1.0, my(f2) - 2.6, 2.0), (X - 0.1, my(f2) + AHEAD, 0.1)),
                         (f3, (X + 0.95, my(f3) - 2.5, 1.95), (X - 0.1, my(f3) + AHEAD, 0.1))], 30, 5.0)
    c.shot("kering", f3, [(f3, (X + 0.75, STOP + 3.6, 0.3), (X, STOP, 0.5)),
                          (f(0.8), (X + 0.7, STOP + 3.2, 0.32), (X, STOP, 0.55))], 30, 3.5)
    c.shot("heran", f(0.8), [(f(0.8), (X - 0.95, STOP + 2.3, 1.35), (X, STOP - 0.1, 1.05)),
                             (f(1.0) + 8, (X - 0.85, STOP + 2.05, 1.35), (X, STOP - 0.1, 1.08))], 30, 3.5)


# --- 1 tebak: "it steams away when the bike comes" ------------------------------------------------
def _tebak(c, slamet, yuni):
    f = lambda u: c.at(1, u)
    M = c.M
    root = slamet["root"]
    d.talk(yuni, f(0.0), f(0.3), c.fps, 1.0)
    g.point_at(yuni, f(0.05), f(0.3), arm="arm_l")
    g.happy(yuni, f(0.08), f(0.28))
    c.hold["yuni"].append((f(0.06), f(0.3)))
    # her picture: back down the road, a puddle just ahead, the bike rolls in and it hisses away
    mr = M["root"]
    t0, t1 = f(0.32), f(0.76)
    for ob, off in ((mr, 0.0), (root, -0.12)):
        z = ob.location.z
        d.key(ob, t0 - 1, location=(X, STOP + off, z))
        d.key(ob, t0, location=(X, 0.6 + off, z))
    for w in M["wheels"]:
        d.key(w, t0 - 1, rotation_euler=tuple(w.rotation_euler))
        d.key(w, t0, rotation_euler=(0, 0, 0))
    pk.ride(M, f(0.36), f(0.56), (X, 0.6), (X, 5.6), extra=[(root, (0, -0.12))])
    for ob, off in ((mr, 0.0), (root, -0.12)):
        z = ob.location.z
        d.key(ob, t1 - 1, location=(X, 5.6 + off, z))
        d.key(ob, t1, location=(X, STOP + off, z))
    for w in M["wheels"]:
        d.key(w, t1, rotation_euler=tuple(w.rotation_euler))
    mir = c.J["genangan"]
    g.show(mir, [(t0, False), (t1, True)])
    kh = d.empty("khayal", (X, 4.2, 0.027))
    pool = d.cyl("khayal.air", 0.75, 0.006, (X, 4.2, 0.027), (110, 170, 230), kh, verts=40, line=0)
    pool.scale = (1, 1.6, 1)
    pool.data.materials[0] = clear("air_khayal", (110, 170, 230), 0.85, 0.02, emit=0.4)
    d.key(kh, 1, scale=(0, 0, 0))
    d.key(kh, t0 - 1, scale=(0, 0, 0))
    d.key(kh, t0, scale=(1, 1, 1))
    hit = f(0.47)
    d.key(kh, hit, scale=(1, 1, 1))
    d.key(kh, hit + 6, scale=(0.05, 0.05, 1))
    d.key(kh, hit + 7, scale=(0, 0, 0))
    puff("uap_khayal", (X, 4.2, 0.05), hit - 2, n=12, s=1.2, seed=8)
    cam = (X + 1.25, -2.2, 2.2)
    cam_t = (X + 1.2, -0.6, 2.1)
    pop_text("fsss", "fsss!", (X + 0.8, 4.4, 1.0), 0.42, (255, 255, 255), hit + 2, t1 - 2, cam=cam_t, emit=0.8)
    pop_text("cepat", "secepat itu?", (X + 0.1, 5.4, 2.55), 0.36, (220, 90, 0), f(0.6), t1 - 2, cam=cam_t, emit=0.3)
    # back to now: Slamet shakes his head, Yuni pouts
    g.shake_head(slamet, f(0.78), f(1.0), n=4, ang=20)
    g.frown(yuni, f(0.8), f(1.0) + 6)
    # cameras
    c.shot("yuni", f(0.0), [(f(0.0), (X + 0.55, 4.9, 1.35), (X + 1.85, 6.8, 1.15)),
                            (t0, (X + 0.65, 5.05, 1.35), (X + 1.85, 6.8, 1.17))], 30, 3.0)
    c.shot("khayal", t0, [(t0, cam, (X + 0.1, 3.4, 0.5)),
                          (f(0.36), cam, (X + 0.1, 3.4, 0.5)),
                          (f(0.47), (X + 1.22, -1.2, 2.15), (X + 0.1, 4.2, 0.6)),
                          (f(0.56), cam_t, (X + 0.1, 5.0, 0.8)),
                          (t1, cam_t, (X + 0.1, 5.1, 0.85))], 28, 5.0)
    c.shot("nggak", t1, [(t1, (X - 1.25, STOP + 3.15, 1.5), (X + 0.35, STOP + 0.1, 1.15)),
                         (f(1.0) + 8, (X - 1.15, STOP + 2.95, 1.5), (X + 0.35, STOP + 0.1, 1.17))], 28, 4.0)


# --- 2 tebak2: dizzy Slamet? everyone sees it ------------------------------------------------------
def _tebak2(c, slamet, yuni, darto):
    f = lambda u: c.at(2, u)
    # dizzy: stars round his head, a wobbling head, rolling eyes, sweat
    hd = slamet["head"]
    top = g.wpos(bpy.data.objects["Slamet.kepala"])
    ring = d.empty("bintang_pusing", (top.x, top.y, top.z + 0.42), hd)
    sm = d.mat("bintang_pusing", (255, 220, 80), 0.4, emit=1.8)
    for k in range(4):
        a = k * math.pi / 2
        st = d.ball(f"bintang_pusing{k}", 0.045, (top.x + math.cos(a) * 0.32, top.y + math.sin(a) * 0.32,
                                                    top.z + 0.42), (255, 220, 80), (1, 1, 0.5), ring, line=0.003,
                    seg=12)
        st.data.materials[0] = sm
    g.appear(ring, f(0.02), f(0.48))
    for k in range(8):
        d.key(ring, f(0.02) + k * 10, rotation_euler=(0, 0, k * R(90)))
    g.calm(hd, f(0.0), f(0.5))
    for i in range(8):
        d.key(hd, f(0.02) + i * 9, rotation_euler=(R(6), R(14 if i % 2 else -14), R(8 if i % 2 else -8)))
    d.key(hd, f(0.5), rotation_euler=(0, 0, 0))
    for e in slamet["eyes"]:
        d.key(e, f(0.0), scale=(1, 1, 1))
        for i in range(6):
            d.key(e, f(0.03) + i * 11, scale=(1.2, 1.2, 0.5) if i % 2 else (0.9, 0.9, 1.25))
        d.key(e, f(0.5), scale=(1, 1, 1))
    c.hold["slamet"].append((f(0.0), f(0.5)))
    g.sweat(slamet, "Slamet", f(0.02), f(0.5), seed=6)
    # Yuni: "poor Slamet", worried brows
    for s_, bw in zip((-1, 1), yuni["brows"]):
        d.key(bw, f(0.42), rotation_euler=(0, 0, 0))
        d.key(bw, f(0.46), rotation_euler=(0, R(20 * s_), 0))
        d.key(bw, f(0.6), rotation_euler=(0, R(20 * s_), 0))
        d.key(bw, f(0.64), rotation_euler=(0, 0, 0))
    d.talk(yuni, f(0.42), f(0.58), c.fps, 0.7)
    # Darto walks up the verge; then all three see the puddle ahead and point at it
    g.walk(darto, f(0.3), f(0.6), (X - 2.6, -1.5), (X - 1.0, STOP - 0.2))
    g.turn(darto, f(0.6), f(0.63), math.pi)
    g.turn(yuni, f(0.58), f(0.62), R(-160))
    for P, arm in ((yuni, "arm_r"), (darto, "arm_r"), (slamet, "arm_r")):
        a_ = P[arm]
        d.key(a_, f(0.64), rotation_euler=(0, 0, 0) if P is not slamet else (R(-62), 0, 0))
        d.key(a_, f(0.68), rotation_euler=(R(-95), 0, R(8)))
        d.key(a_, f(1.0) + 4, rotation_euler=(R(-95), 0, R(8)))
        d.key(a_, f(1.0) + 10, rotation_euler=(0, 0, 0) if P is not slamet else (R(-62), 0, 0))
    mark = []
    for k, P in enumerate((yuni, darto, slamet)):
        hp = g.wpos(P["root"])
        t = pop_text(f"seru{k}", "!", (hp.x, hp.y + 0.1, 1.95 if P is not slamet else 2.2), 0.3,
                     (255, 200, 60), f(0.7) + k * 4, f(1.0) + 6, emit=0.8)
        t.rotation_euler = (R(90), 0, math.pi)          # the camera is behind them
        mark.append(t)
    # cameras
    c.shot("halu", f(0.0), [(f(0.0), (X - 0.75, STOP + 2.2, 1.45), (X, STOP - 0.12, 1.3)),
                            (f(0.42), (X - 0.7, STOP + 2.0, 1.45), (X, STOP - 0.12, 1.32))], 30, 3.0)
    c.shot("kasihan", f(0.42), [(f(0.42), (X + 0.95, 10.9, 1.6), (X + 0.75, 6.4, 1.05)),
                                (f(0.64), (X + 0.9, 10.4, 1.55), (X + 0.7, 6.4, 1.05))], 28, 4.0)
    c.shot("sama", f(0.64), [(f(0.64), (X + 0.55, 0.4, 2.7), (X + 0.2, 13.0, 0.5)),
                             (f(1.0) + 8, (X + 0.5, 0.9, 2.65), (X + 0.2, 13.0, 0.5))], 26, 6.0)


# --- 3 jawab: hot air at the bottom, cool on top, and the light bends ----------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    yy = y0 + 0.3
    slab = d.box("aspal_potong", (1.6, 0.7, 0.1), (x0, yy, zt + 0.05), (64, 64, 70), bevel=0.01, line=0.006,
                 rough=0.85)
    for i in range(3):
        d.box(f"aspal_garis{i}", (0.26, 0.08, 0.006), (x0 - 0.55 + i * 0.55, yy - 0.1, zt + 0.103), (240, 236, 220),
              bevel=0, line=0)
    cols = ((255, 70, 40), (255, 130, 60), (255, 196, 110), (190, 216, 240), (120, 172, 255))
    for i, col in enumerate(cols):
        L = d.box(f"lapisan{i}", (1.6, 0.66, 0.26), (x0, yy, zt + 0.1 + 0.13 + i * 0.265), col, bevel=0.01,
                  line=0)
        L.data.materials[0] = clear(f"lapisan{i}", col, 0.3 if i < 3 else 0.22, 0.4, emit=0.5)
        g.appear(L, f(0.04) + i * 8)
    hot = pop_text("label_panas", "PANAS", (x0 + 0.42, yy - 0.4, zt + 0.2), 0.1, (255, 120, 60), f(0.2),
                   emit=1.0)
    cool = pop_text("label_sejuk", "SEJUK", (x0 + 0.42, yy - 0.4, zt + 1.28), 0.1, (150, 200, 255), f(0.28),
                    emit=1.0)
    # heat rising off the asphalt
    hm = d.mat("panas_naik", (255, 150, 70), 0.4, emit=2.0)
    rr = random.Random(21)
    for k in range(14):
        st = (x0 + rr.uniform(-0.7, 0.7), yy + rr.uniform(-0.2, 0.2), zt + 0.12)
        b = d.ball(f"panas_naik{k}", 0.014, st, (255, 150, 70), line=0, seg=8)
        b.data.materials[0] = hm
        d.key(b, 1, scale=(0, 0, 0), location=st)
        fr = f(0.1) + rr.randrange(0, 30)
        while fr + 30 < f(1.0) + 8:
            d.key(b, fr, scale=(1, 1, 1), location=st)
            d.key(b, fr + 28, scale=(0.3, 0.3, 0.3), location=(st[0] + rr.uniform(-0.05, 0.05), st[1],
                                                               st[2] + 0.45))
            d.key(b, fr + 29, scale=(0, 0, 0), location=st)
            fr += 32
    # the sun up on the left, and its light
    sun = d.ball("matahari_kecil", 0.13, (x0 - 0.6, yy, zt + 1.75), (255, 220, 90), line=0.004)
    sun.data.materials[0] = d.mat("matahari_kecil", (255, 220, 90), 0.4, emit=3.0)
    for k in range(8):
        a = k * math.pi / 4
        rb = d.box(f"sinar_kecil{k}", (0.08, 0.018, 0.018), (x0 - 0.6 + math.cos(a) * 0.21, yy,
                                                           zt + 1.75 + math.sin(a) * 0.21), (255, 220, 90), sun,
                   bevel=0, line=0, rot=(0, -a, 0))
        rb.data.materials[0] = sun.data.materials[0]
    g.appear(sun, f(0.36))
    p0 = (x0 - 0.55, yy - 0.05, zt + 1.62)
    # first a grey dashed guess: straight down into the road...
    straight = lambda u: (p0[0] + (0.1 - p0[0] + x0) * u, p0[1], p0[2] + (zt + 0.12 - p0[2]) * u)
    beam("lurus", straight, f(0.42), f(0.52), n=12, col=(200, 200, 210), r=0.016, emit=0.8, photon=False,
         end_frame=f(0.6))
    # ...but the real ray bends up through the hot layers
    p1 = (x0 + 0.0, yy - 0.05, zt - 0.55)
    p2 = (x0 + 0.6, yy - 0.05, zt + 1.25)
    beam("belok", lambda u: bez(p0, p1, p2, u), f(0.6), f(0.84), n=26, end_frame=f(1.0) + 8)
    # cameras
    c.shot("lapisan", f(0.0) - 8, [(f(0.0) - 8, (x0 + 0.1, yy - 2.9, zt + 0.95), (x0, yy, zt + 0.8)),
                                   (f(0.4), (x0 + 0.05, yy - 2.65, zt + 0.95), (x0, yy, zt + 0.82))], 28, 5.0)
    c.shot("belok", f(0.4), [(f(0.4), (x0 - 0.2, yy - 2.7, zt + 0.95), (x0, yy, zt + 0.82)),
                             (f(1.0) + 8, (x0 + 0.15, yy - 2.55, zt + 0.95), (x0 + 0.05, yy, zt + 0.82))], 28, 5.0)


# --- 4 jawab2: the road shows a bit of sky ---------------------------------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    y0 -= 3.0          # in front of the lab's curved backdrop, which comes forward at the sides
    x1 = x0 + 4.0
    zt = -0.37
    d.box("panggung2", (3.6, 3.2, 0.1), (x1, y0 + 0.9, zt - 0.05), (64, 46, 40), bevel=0.02, line=0)
    d.ball("latar2", 4.0, (x1, y0 + 4.2, 0.5), (70, 40, 36), (1, 0.3, 1), line=0, rough=1.0)
    d.area((x1 - 1.2, y0 - 2.0, 1.6), (x1, y0, 0.0), energy=260, size=2.0, col=(230, 235, 255))
    d.area((x1 + 1.5, y0 - 0.8, 0.8), (x1, y0, 0.0), energy=90, size=1.2, col=(255, 210, 170))
    # a little road going away, a little Slamet on a little scooter at its near end
    rx = x1 + 0.15
    d.box("jalan_kecil", (0.62, 2.6, 0.02), (rx, y0 + 1.0, zt + 0.01), (74, 74, 80), bevel=0, line=0)
    for i in range(5):
        d.box(f"jalan_kecil.garis{i}", (0.03, 0.22, 0.004), (rx, y0 - 0.1 + i * 0.5, zt + 0.022), (240, 236, 220),
              bevel=0, line=0)
    Mk = pk.motor("motor_kecil", (rx, y0 - 0.05, zt), col=(40, 150, 110), facing=R(90), s=0.34)
    mini = d.person("SlametKecil", dict(d.LOOK["warga_b"], shirt=(240, 186, 56), pants=(64, 70, 96)),
                    (rx, y0 - 0.05 - 0.04, zt + 0.12), facing=math.pi, size=0.42)
    g.ride_pose(mini, 1, True)
    # the blue sky at the back, with a cloud
    sky = d.box("langit_kecil", (1.5, 0.06, 0.95), (rx + 0.2, y0 + 2.45, zt + 1.0), (120, 180, 250), bevel=0.04,
                line=0.006)
    sky.data.materials[0] = d.mat("langit_kecil", (120, 180, 250), 0.5, emit=1.2)
    cm = d.mat("awan_kecil", (255, 255, 255), 0.5, emit=1.2)
    for k, (ox, oz, r_) in enumerate(((-0.15, 0.05, 0.12), (0.0, 0.1, 0.15), (0.16, 0.04, 0.11))):
        cb = d.ball(f"awan_kecil{k}", r_, (rx + 0.25 + ox, y0 + 2.4, zt + 1.05 + oz), (255, 255, 255),
                    (1.3, 0.4, 0.9), line=0.004)
        cb.data.materials[0] = cm
    # light from the sky dips to the road and bends up into his eye
    eye = g.wpos(bpy.data.objects["SlametKecil.kepala"])
    p0 = (rx + 0.2, y0 + 2.35, zt + 0.85)
    p1 = (rx + 0.1, y0 + 0.9, zt - 0.32)
    p2 = (eye.x + 0.02, eye.y + 0.12, eye.z + 0.02)
    beam("ke_mata", lambda u: bez(p0, p1, p2, u), f(0.06), f(0.36), n=26, end_frame=f(1.0) + 8)
    for e in mini["eyes"]:
        d.key(e, f(0.34), scale=(1, 1, 1))
        d.key(e, f(0.38), scale=(1.35, 1.35, 1.45))
        d.key(e, f(1.0), scale=(1.3, 1.3, 1.4))
    # so the road shows a patch of sky: blue, shiny, with the cloud upside down in it
    gy = y0 + 1.05
    pr = d.empty("genangan_kecil", (rx, gy, zt + 0.024))
    pool = d.cyl("genangan_kecil.air", 0.26, 0.004, (rx, gy, zt + 0.024), (150, 200, 250), pr, verts=40, line=0)
    pool.scale = (1, 1.9, 1)
    pool.data.materials[0] = clear("genangan_kecil", (150, 200, 250), 0.85, 0.02, emit=1.4)
    for k, (ox, oy, r_) in enumerate(((-0.06, 0.0, 0.05), (0.02, 0.05, 0.06), (0.08, -0.02, 0.045))):
        cb = d.ball(f"awan_terbalik{k}", r_, (rx + ox, gy + oy, zt + 0.03), (255, 255, 255), (1.3, 0.9, 0.12), pr,
                    line=0)
        cb.data.materials[0] = cm
    d.key(pr, 1, scale=(0, 0, 0))
    d.key(pr, f(0.5) - 1, scale=(0, 0, 0))
    d.key(pr, f(0.5) + 6, scale=(1.1, 1.1, 1))
    d.key(pr, f(0.5) + 10, scale=(1, 1, 1))
    for i in range(10):
        d.key(pool, f(0.56) + i * 8, scale=(1.06 if i % 2 else 0.97, 1.9, 1))
    cam2 = (rx + 0.75, y0 - 0.6, zt + 0.75)
    pop_text("bayangan", "bayangan langit", (rx - 0.05, gy + 0.35, zt + 0.4), 0.07, (255, 255, 255), f(0.6),
             cam=cam2, emit=1.0)
    # cameras
    c.shot("langit", f(0.0) - 8, [(f(0.0) - 8, (rx + 0.9, y0 - 1.7, zt + 0.95), (rx + 0.1, y0 + 1.2, zt + 0.45)),
                                  (f(0.48), (rx + 0.8, y0 - 1.55, zt + 0.95), (rx + 0.1, y0 + 1.2, zt + 0.45))], 28, 5.0)
    c.shot("bayangan", f(0.48), [(f(0.48), cam2, (rx, gy, zt + 0.12)),
                                 (f(1.0) + 8, (rx + 0.7, y0 - 0.5, zt + 0.72), (rx, gy, zt + 0.14))],
           30, 4.0)


# --- 5 hasil: fatamorgana, the desert, and the face wash -----------------------------------------
def _hasil(c, slamet, yuni, darto):
    f = lambda u: c.at(5, u)
    cam1 = (X + 0.5, 0.6, 2.6)
    pop_text("fatamorgana", "FATAMORGANA", (X + 0.3, 11.0, 2.3), 0.5, (255, 190, 40), f(0.04), f(0.3), cam=cam1,
             emit=1.0)
    # the desert oasis melts away
    oa = c.G["oasis"]
    d.key(oa, f(0.3), scale=(1, 1, 1))
    d.key(oa, f(0.56), scale=(1, 1, 1))
    d.key(oa, f(0.64), scale=(1.4, 1.4, 0.0))
    for i in range(10):
        d.key(c.G["danau"], f(0.3) + i * 6, scale=(2.2 * (1.05 if i % 2 else 0.97), 1.0, 1))
    # Slamet gets off and stoops to splash his face from the "puddle", then jumps off the hot road
    root = slamet["root"]
    sp = (X - 0.2, 9.0)
    camw = (X + 1.45, 7.35, 0.85)
    t0 = f(0.66)
    d.key(root, t0 - 1, location=tuple(root.location), rotation_euler=tuple(root.rotation_euler))
    d.key(root, t0, location=(sp[0], sp[1], 0.0), rotation_euler=(0, 0, g.heading(camw[0] - sp[0], camw[1] - sp[1])))
    for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
        d.key(slamet[k], t0, rotation_euler=(0, 0, 0))
    a1, a2 = f(0.7), f(0.76)
    d.key(root, a1, location=(sp[0], sp[1], 0.0))
    d.key(root, a2, location=(sp[0], sp[1], -0.24))
    for k in ("leg_l", "leg_r"):
        d.key(slamet[k], a1, rotation_euler=(0, 0, 0))
        d.key(slamet[k], a2, rotation_euler=(R(-82), 0, 0))
    for k in ("arm_l", "arm_r"):
        d.key(slamet[k], a1, rotation_euler=(0, 0, 0))
        d.key(slamet[k], a2, rotation_euler=(R(-38), 0, 0))
        d.key(slamet[k], a2 + 6, rotation_euler=(R(-30), 0, 0))
    hd = slamet["head"]
    g.calm(hd, a1, f(0.82))
    d.key(hd, a1, rotation_euler=(0, 0, 0))
    d.key(hd, a2, rotation_euler=(R(22), 0, 0))
    j = f(0.82)
    d.key(root, j - 2, location=(sp[0], sp[1], -0.24))
    d.key(root, j + 4, location=(sp[0], sp[1], 0.22))
    d.key(root, j + 9, location=(sp[0], sp[1], 0.0))
    for k in ("leg_l", "leg_r"):
        d.key(slamet[k], j - 2, rotation_euler=(R(-82), 0, 0))
        d.key(slamet[k], j + 4, rotation_euler=(0, 0, 0))
    d.key(hd, j, rotation_euler=(0, 0, 0))
    g.surprise(slamet, j - 1, j + 3, f(1.0), f(1.0) + 8)
    c.hold["slamet"].append((j - 2, f(1.0) + 8))
    puff("uap_aspal", (sp[0] + 0.15, sp[1] - 0.1, 0.05), j - 4, n=8, s=0.6, seed=12)
    pop_text("panas_teks", "PANAS!", (sp[0] + 0.5, sp[1], 2.1), 0.2, (255, 110, 40), j, f(1.0) + 8, cam=camw,
             emit=0.8)
    g.happy(yuni, f(0.86), f(1.0) + 6)
    c.hold["yuni"].append((f(0.84), f(1.0) + 6))
    # cameras
    c.shot("nama", f(0.0), [(f(0.0), cam1, (X + 0.3, 11.0, 1.6)),
                            (f(0.3), (X + 0.55, 1.4, 2.6), (X + 0.3, 11.0, 1.62))], 28, 6.0)
    c.shot("gurun", f(0.3), [(f(0.3), (150.0, 4.0, 2.4), (150.0, 12.3, 0.9)),
                             (t0, (150.0, 5.0, 2.3), (150.0, 12.3, 0.9))], 32, 6.0)
    c.shot("cuci", t0, [(t0, (X + 1.75, 7.1, 0.95), (sp[0], sp[1], 0.6)),
                        (f(1.0) + 8, (X + 1.7, 7.2, 1.0), (sp[0], sp[1], 0.9))], 28, 4.0)


# --- outro -----------------------------------------------------------------------------------------
def _outro(c, slamet, yuni, darto, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for P, loc in ((slamet, (X + 0.55, 5.4)), (yuni, (X + 1.45, 5.75)), (darto, (X - 0.45, 5.6))):
        r_ = P["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.0), rotation_euler=(0, 0, R(-6)))
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    g.wave(c, slamet, "slamet", f(0.54), c.last, arm="arm_r")
    g.wave(c, yuni, "yuni", f(0.54), c.last, arm="arm_l")
    g.wave(c, darto, "darto", f(0.56), c.last, arm="arm_r")
    c.shot("akhir", t, [(t, (X + 0.5, 2.0, 1.45), (X + 0.5, 6.0, 1.0)),
                        (f(1.0) + 12, (X + 0.5, 2.25, 1.43), (X + 0.5, 6.0, 1.0))], 24, 5.0)


def after_smooth(c):
    g.after_smooth(c)
