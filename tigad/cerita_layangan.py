"""Choreography for "Kenapa layangan harus ditarik melawan angin?" (story id layangan-angin).

Lines: 0 buka, 1 tebak, 2 tebak2, 3 jawab, 4 jawab2, 5 hasil, mbah, outro.
    0  windy paddies: Tarno runs along the earth path toward us, pulling the string; the kite climbs.
       He stops and lets the string go slack: the kite tumbles down
    1  "the kite likes running?": the fallen kite grows a happy face and little hearts; Tarno shakes his head
    2  "the string lifts it?": seen from the side, an arrow up the string, then the truth: the string holds it back
    3  the lab: a kite on a stand, tilted; wind hits its face and is turned downward; the kite is pushed up
    4  the same kite tied to a peg stays up; the string is snipped and the kite drifts off with the wind and drops
    5  weak wind: the kite lies flat until Tarno runs; Yuni is amazed, runs with her own kite: two kites up
    mbah   Mbah Wowo on his porch, sage nonsense
    outro  Mbah nods while the meaning is read, then Tarno and Yuni wave with both kites in the sky
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import dunia as d
import gerak as g
import latar
import pustaka as pk

R = math.radians
X = 180.0
TY0, TY1 = 3.3, 0.6                    # Tarno runs along the path at x=X from TY0 to TY1
YX, YY, YF = X + 1.6, 0.9, R(-35)      # Yuni on the next path
UP_R = (R(-128), 0, R(-12))            # holding the string up, right arm
UP_L = (R(-128), 0, R(12))
K_UP = (X + 0.25, 3.4, 3.5)            # Tarno's kite, flying
K_TILT = (R(-30), 0, 0)
G1 = (X + 0.1, 5.6, 0.12)              # Tarno's kite, lying in the paddy before take-off
G_LIE = (R(-80), 0, R(6))
G2 = (X + 0.45, 4.6, 0.13)             # where it lands after the fall
G2_LIE = (R(-82), 0, R(25))


# --- props ------------------------------------------------------------------------------------------
def _tri(name, pts, col, parent, emit=0.25):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new(vs)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(d.mat(name, col, 0.6, emit=emit))
    d.keep(ob, parent)
    return ob


def layangan(name, loc, rot, s=1.0, c1=(230, 60, 60), c2=(250, 210, 60), tail=(70, 130, 230)):
    """A diamond kite, about 0.95 tall at s=1, built at the origin facing -y, then placed.
    Returns a dict: root, bridle (where the string ties on), face (eyes and smile, hidden), tail joints."""
    K = {}
    root = d.empty(name, (0, 0, 0))
    K["root"] = root
    T, B, L_, R_, C = (0, 0, 0.42), (0, 0, -0.52), (-0.36, 0, 0.08), (0.36, 0, 0.08), (0, 0, 0.08)
    for k, (pts, col) in enumerate((((T, L_, C), c1), ((T, C, R_), c2), ((L_, B, C), c2), ((C, B, R_), c1))):
        _tri(f"{name}.sayap{k}", pts, col, root)
    wood = (120, 84, 50)
    d.cyl(f"{name}.tulang", 0.008, 0.95, (0, 0.012, -0.05), wood, root, verts=8, line=0)
    d.cyl(f"{name}.lintang", 0.007, 0.74, (0, 0.014, 0.08), wood, root, verts=8, line=0, rot=(0, R(90), 0))
    for k, (a, b) in enumerate(((T, L_), (L_, B), (B, R_), (R_, T))):        # the edge cord
        va, vb = Vector(a), Vector(b)
        mid, v = (va + vb) / 2, vb - va
        e = d.cyl(f"{name}.tepi{k}", 0.005, v.length, tuple(mid), (60, 40, 30), root, verts=6, line=0)
        e.rotation_euler = v.normalized().to_track_quat("Z", "Y").to_euler()
    K["bridle"] = d.empty(f"{name}.kekang", (0, -0.2, 0.0), root)
    # a face for the daydream (hidden until asked)
    face = d.empty(f"{name}.wajah", (0, -0.02, 0.1), root)
    for sx in (-1, 1):
        d.ball(f"{name}.wajah.mata{sx}", 0.055, (0.12 * sx, -0.02, 0.16), (255, 255, 255), parent=face, line=0.004,
               seg=16)
        d.ball(f"{name}.wajah.pupil{sx}", 0.028, (0.12 * sx, -0.065, 0.15), (25, 25, 30), parent=face, line=0,
               seg=12)
    d.ball(f"{name}.wajah.mulut", 0.07, (0, -0.03, -0.04), (170, 40, 50), (1.3, 0.4, 0.5), face, line=0.003)
    face.scale = (0, 0, 0)
    K["face"] = face
    # the tail: a chain of joints, each with a bow
    K["tail"] = []
    parent, z = root, -0.52
    for k in range(6):
        j = d.empty(f"{name}.ekor{k}", (0, 0, z), parent)
        d.cyl(f"{name}.ekor{k}.tali", 0.004, 0.16, (0, 0, z - 0.08), (60, 40, 30), j, verts=6, line=0)
        for sx in (-1, 1):
            d.ball(f"{name}.ekor{k}.pita{sx}", 0.04, (0.035 * sx, 0, z - 0.15), tail if k % 2 else (250, 250, 250),
                   (1.2, 0.3, 0.55), j, line=0.003, seg=12, rot=(0, R(20 * sx), 0))
        K["tail"].append(j)
        parent, z = j, z - 0.16
    root.scale = (s, s, s)
    root.location = loc
    root.rotation_euler = rot
    d.key(root, 1, location=loc, rotation_euler=rot)
    return K


def tali(name, a_ob, b_ob, col=(70, 56, 44), r=0.007):
    """A taut string between two objects (hooked to both ends)."""
    bpy.context.view_layer.update()
    pa, pb = a_ob.matrix_world.translation.copy(), b_ob.matrix_world.translation.copy()
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 1
    sp = cu.splines.new("POLY")
    sp.points.add(1)
    sp.points[0].co = (pa.x, pa.y, pa.z, 1)
    sp.points[1].co = (pb.x, pb.y, pb.z, 1)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(d.mat(name, col, 0.6, emit=0.15))
    for i, h in enumerate((a_ob, b_ob)):
        m = ob.modifiers.new(f"kait{i}", "HOOK")
        m.object = h
        m.vertex_indices_set([i])
        m.matrix_inverse = Matrix.Translation(h.matrix_world.translation).inverted()   # works while h is scaled to 0
    return ob


def visible(ob, spans, last):
    """hide_render keys: shown only inside the spans [(f0, f1), ...]."""
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=1)
    for a, b in spans:
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=a - 1)
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=a)
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=b)
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=min(b + 1, last + 1))


def hand_end(name, P, who, arm):
    """An empty at a person's hand that moves with it."""
    side = "-1" if arm == "arm_l" else "1"
    hob = bpy.data.objects[f"{who}.tangan{side}"]
    bpy.context.view_layer.update()
    e = d.empty(name, tuple(g.wpos(hob)))
    d.keep(e, hob)
    return e


def hand_at(P, who, arm, rot, loc, facing):
    """World position of a hand for a pose, with the person standing at loc."""
    root = P["root"]
    l0, r0 = tuple(root.location), tuple(root.rotation_euler)
    root.location = (loc[0], loc[1], l0[2])
    root.rotation_euler = (0, 0, facing)
    P[arm].rotation_euler = rot
    side = "-1" if arm == "arm_l" else "1"
    bpy.context.view_layer.update()
    p = g.wpos(bpy.data.objects[f"{who}.tangan{side}"]).copy()
    P[arm].rotation_euler = (0, 0, 0)
    root.location, root.rotation_euler = l0, r0
    bpy.context.view_layer.update()
    return p


def wobble(K, f0, f1, loc, rot, seed, amp=1.0):
    """A flying kite never sits still: small drifts and rocks every few frames."""
    rr = random.Random(seed)
    root = K["root"]
    f = f0
    while f <= f1:
        d.key(root, f, location=(loc[0] + rr.uniform(-0.12, 0.12) * amp, loc[1] + rr.uniform(-0.06, 0.06) * amp,
                                 loc[2] + rr.uniform(-0.1, 0.1) * amp),
              rotation_euler=(rot[0] + R(rr.uniform(-5, 5)) * amp, rot[1], rot[2] + R(rr.uniform(-12, 12)) * amp))
        f += 9


def tail_sway(K, last, seed):
    rr = random.Random(seed)
    for k, j in enumerate(K["tail"]):
        ph = rr.uniform(0, 6)
        for f in range(1, last + 1, 7):
            a = math.sin(f * 0.35 + ph + k * 0.8)
            d.key(j, f, rotation_euler=(R(-14 - 8 * a), R(10 * math.sin(f * 0.21 + k)), 0))


def angin(name, spans, n=12, seed=1, col=(255, 255, 255)):
    """Wind streaks blowing away from us (+y, a little +x) inside the spans [(f0, f1, speed m/s), ...]."""
    rr = random.Random(seed)
    m = pk.clear(name, col, 0.55, 0.3, emit=1.2)
    for k in range(n):
        x, z = X + rr.uniform(-1.6, 2.4), rr.uniform(0.6, 4.2)
        st = Vector((x, rr.uniform(-1.8, 0.5), z))
        b = d.ball(f"{name}{k}", 0.018, tuple(st), col, (1, 16, 1), line=0, seg=8)
        b.data.materials[0] = m
        d.key(b, 1, scale=(0, 0, 0), location=tuple(st))
        for f0, f1, sp in spans:
            per = max(10, int(9.0 / sp * 24))
            t = f0 + rr.randrange(0, per)
            while t + per <= f1:
                a = Vector((x + rr.uniform(-0.3, 0.3), rr.uniform(-1.8, 0.0), z + rr.uniform(-0.3, 0.3)))
                e = a + Vector((1.2, 9.0, 0.3))
                d.key(b, t - 1, scale=(0, 0, 0), location=tuple(a))
                d.key(b, t, scale=(1, 1, 1), location=tuple(a))
                d.key(b, t + per - 1, scale=(1, 1, 1), location=tuple(e))
                d.key(b, t + per, scale=(0, 0, 0), location=tuple(e))
                t += per + rr.randrange(2, 10)


def panah(name, p0, p1, col, r=0.03):
    """An arrow from p0 to p1 (shaft and head), hidden until shown."""
    p0, p1 = Vector(p0), Vector(p1)
    v = p1 - p0
    root = d.empty(name, tuple(p0))
    m = d.mat(name, col, 0.4, emit=1.2)
    sh = d.cyl(f"{name}.batang", r, v.length * 0.78, tuple(p0 + v * 0.39), col, root, verts=16, line=0.004)
    hd = d.cyl(f"{name}.kepala", r * 2.6, v.length * 0.24, tuple(p0 + v * 0.88), col, root, verts=20, line=0.004,
               r2=0.0)
    q = v.normalized().to_track_quat("Z", "Y").to_euler()
    for ob in (sh, hd):
        ob.rotation_euler = q
        ob.data.materials[0] = m
    return root


# --- the story ------------------------------------------------------------------------------------------
def build(c):
    END = c.last
    c.S = latar.sawah(X)
    tarno = d.person("Tarno", dict(d.LOOK["warga_b"], shirt=(60, 150, 200), pants=(70, 60, 50)), (X, TY0, 0.11),
                     facing=0.0)
    yuni = d.person("Yuni", dict(d.LOOK["warga_c"], shirt=(240, 140, 170), pants=(110, 80, 130)), (YX, YY, 0.11),
                    facing=YF)
    mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.people = {"tarno": tarno, "yuni": yuni, "mbah": mbah}
    for P, ph in ((tarno, 0.0), (yuni, 1.4), (mbah, 0.9)):
        d.idle(P, 1, END, ph, fps=c.fps)
    for P in (tarno, yuni):
        d.key(P["root"], 1, rotation_euler=tuple(P["root"].rotation_euler))
    c.hold = {"tarno": [], "yuni": []}
    # kites and strings
    c.K1 = layangan("layangan1", G1, G_LIE, 1.0)
    c.K2 = layangan("layangan2", (YX + 0.15, 5.6, 0.12), G_LIE, 0.9, c1=(70, 160, 90), c2=(250, 250, 240),
                    tail=(240, 120, 40))
    c.K2["root"].scale = (0.9, 0.9, 0.9)
    tail_sway(c.K1, END, 3)
    tail_sway(c.K2, END, 8)
    h1 = hand_end("tali1.tangan", tarno, "Tarno", "arm_r")
    c.str1 = tali("tali1", h1, c.K1["bridle"])
    h2 = hand_end("tali2.tangan", yuni, "Yuni", "arm_l")
    c.str2 = tali("tali2", h2, c.K2["bridle"])
    # the scarecrow's strips flap all along
    for k, s in enumerate(c.S["pita"]):
        for f in range(1, END + 1, 6):
            d.key(s, f, rotation_euler=(R(-30 - 14 * math.sin(f * 0.5 + k)), 0, R(6 * math.sin(f * 0.3 + k))))
    _lab_build(c)
    _buka(c, tarno, yuni)
    _tebak(c, tarno, yuni)
    _tebak2(c, tarno, yuni)
    _jawab(c)
    _jawab2(c)
    _hasil(c, tarno, yuni)
    g.mbah_part(c, mbah)
    _outro(c, tarno, yuni, mbah)
    # where the field shows, the strings show: Tarno's from the start, Yuni's once she has her kite
    visible(c.str1, [(1, c.at(3, 0.0) - 9), (c.at(5, 0.0) - 6, c.at("mbah", 0.0) - 7),
                     (c.at("outro", 0.52), END)], END)
    visible(c.str2, [(c.at(5, 0.61), c.at("mbah", 0.0) - 7), (c.at("outro", 0.52), END)], END)
    g.blinks(c, {"tarno": (tarno, 26, 91), "yuni": (yuni, 14, 79)})
    angin("angin", [(1, c.at(3, 0.0) - 8, 6.0), (c.at(5, 0.0) - 6, c.at(5, 0.2), 1.6),
                    (c.at(5, 0.2), c.at("mbah", 0.0) - 7, 6.0), (c.at("outro", 0.5), END, 4.0)])


def _lab_build(c):
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    c.LK = Vector((x0, y0 + 0.15, zt + 1.0))
    c.labroot = d.empty("lab_angin", (x0, y0, zt))
    d.cyl("lab_angin.tiang", 0.012, 0.86, (x0 + 0.02, y0 + 0.2, zt + 0.43), (150, 150, 160), c.labroot, verts=10,
          line=0.003)
    d.cyl("lab_angin.kaki", 0.1, 0.02, (x0 + 0.02, y0 + 0.2, zt + 0.01), (120, 120, 130), c.labroot, verts=24,
          line=0.003)
    c.K3 = layangan("layangan_lab", tuple(c.LK), (R(-30), 0, R(-60)), 0.62)
    tail_sway(c.K3, c.last, 5)
    g.show(c.labroot, [(1, False), (c.at(3, 0.0) - 8, True), (c.at(5, 0.0) - 8, False)])
    g.show(c.K3["root"], [(1, False), (c.at(3, 0.0) - 8, True), (c.at(5, 0.0) - 8, False)])


# --- 0 buka: the run, the climb, the fall ------------------------------------------------------------------
def _buka(c, tarno, yuni):
    f = lambda u: c.at(0, u)
    root = c.K1["root"]
    ar = tarno["arm_r"]
    d.key(ar, f(0.02), rotation_euler=(0, 0, 0))
    d.key(ar, f(0.06), rotation_euler=UP_R)
    g.walk(tarno, f(0.08), f(0.44), (X, TY0), (X, TY1), step=5, turn=2, arms=False)
    d.key(ar, f(0.56), rotation_euler=UP_R)
    d.key(ar, f(0.6), rotation_euler=(R(-25), 0, R(-6)))
    # the kite climbs, flies a moment, then tumbles down
    d.key(root, f(0.1), location=G1, rotation_euler=G_LIE)
    for u, loc, rot in ((0.18, (X + 0.05, 5.0, 0.9), (R(-50), 0, R(8))),
                        (0.26, (X + 0.2, 4.4, 1.9), (R(-38), 0, R(-6))),
                        (0.36, (X + 0.3, 3.8, 2.9), (R(-32), 0, R(5))),
                        (0.46, K_UP, K_TILT)):
        d.key(root, f(u), location=loc, rotation_euler=rot)
    wobble(c.K1, f(0.47) + 3, f(0.56), K_UP, K_TILT, 4)
    d.key(root, f(0.58), location=K_UP, rotation_euler=K_TILT)
    for u, loc, rot in ((0.63, (X + 0.35, 3.8, 3.1), (R(-10), 0, R(30))),
                        (0.69, (X + 0.5, 4.2, 1.8), (R(40), 0, R(-40))),
                        (0.75, (X + 0.45, 4.5, 0.6), (R(-20), R(30), R(60))),
                        (0.8, G2, G2_LIE)):
        d.key(root, f(u), location=loc, rotation_euler=rot)
    cam_w = (X + 0.9, -3.4, 1.2)
    pk.pop_text("naik", "NAIK!", (X + 0.9, 3.0, 4.3), 0.6, (235, 140, 0), f(0.3), f(0.54), cam=cam_w, emit=0.3)
    cam_j = (X + 0.8, -3.2, 1.5)
    pk.pop_text("kendor", "benang DILEPAS", (X - 0.35, 1.2, 2.55), 0.3, (30, 90, 200), f(0.58), f(0.74),
                cam=cam_j, emit=0.3)
    pk.pop_text("jatuh", "JATUH!", (X + 0.6, 4.0, 2.75), 0.45, (220, 50, 40), f(0.76), f(1.0) + 4, cam=cam_j,
                emit=0.3)
    pk.puff("debu_jatuh", (G2[0], G2[1], 0.1), f(0.8), n=6, s=0.7, seed=6, col=(200, 230, 230), rise=0.4)
    g.surprise(tarno, f(0.66), f(0.7), f(0.9), f(0.96), arms=False)
    g.surprise(yuni, f(0.68), f(0.72), f(0.92), f(0.98), arms=True)
    c.hold["tarno"].append((f(0.66), f(0.98)))
    c.hold["yuni"].append((f(0.68), f(1.0)))
    c.shot("sawah", 1, [(1, cam_w, (X + 0.15, 1.8, 2.3)),
                        (f(0.55), (X + 0.75, -3.0, 1.25), (X + 0.15, 1.8, 2.35))], 20, 6.0)
    c.shot("jatuh", f(0.55), [(f(0.55), cam_j, (X + 0.6, 1.6, 1.75)),
                              (f(1.0) + 8, (X + 0.75, -2.9, 1.5), (X + 0.6, 1.8, 1.6))], 24, 6.0)


# --- 1 tebak: does the kite like running? -------------------------------------------------------------------
def _tebak(c, tarno, yuni):
    f = lambda u: c.at(1, u)
    d.talk(yuni, f(0.02), f(0.4), c.fps, 1.0)
    face = c.K1["face"]
    d.key(face, f(0.06), scale=(0, 0, 0))
    d.key(face, f(0.1), scale=(1.2, 1.2, 1.2))
    d.key(face, f(0.13), scale=(1, 1, 1))
    d.key(face, f(0.56), scale=(1, 1, 1))
    d.key(face, f(0.6), scale=(0, 0, 0))
    root = c.K1["root"]
    d.key(root, f(0.12), location=G2, rotation_euler=G2_LIE)
    for i, u in enumerate((0.18, 0.26, 0.34, 0.42)):            # it hops with joy
        d.key(root, f(u), location=(G2[0], G2[1], G2[2] + (0.12 if i % 2 == 0 else 0.0)),
              rotation_euler=(G2_LIE[0], 0, G2_LIE[2] + R(10 if i % 2 else -10)))
    d.key(root, f(0.5), location=G2, rotation_euler=G2_LIE)
    camk = (X + 0.6, 3.05, 0.62)
    for k in range(4):
        h = pk.heart(f"hati{k}", (G2[0] - 0.3 + k * 0.2, G2[1] - 0.25, 0.55 + 0.08 * (k % 2)), s=0.9)
        h.rotation_euler = (0, 0, pk.face_cam(tuple(h.location), camk))
        g.appear(h, f(0.16) + k * 4, f(0.52))
    pk.pop_text("senang", "senang diajak lari?", (G2[0], G2[1] - 0.3, 0.8), 0.07, (255, 120, 170), f(0.14),
                f(0.52), cam=camk, emit=0.8, edge=(25, 22, 30))
    # Tarno: a kite has no feelings
    g.shake_head(tarno, f(0.6), f(0.82))
    d.talk(tarno, f(0.6), f(0.96), c.fps, 1.0)
    g.frown(tarno, f(0.58), f(0.98))
    c.hold["tarno"].append((f(0.58), f(1.0)))
    camt = (X + 0.3, TY1 - 1.25, 1.62)
    pk.pop_text("perasaan", "nggak punya PERASAAN", (X, TY1 - 0.25, 2.2), 0.075, (230, 90, 70), f(0.62),
                f(1.0) + 4, cam=camt, emit=0.9)
    c.shot("lamunan", f(0.0) - 6, [(f(0.0) - 6, camk, (G2[0], G2[1], 0.3)),
                                   (f(0.56), (X + 0.58, 3.25, 0.6), (G2[0], G2[1], 0.3))], 30, 3.5)
    c.shot("perasaan", f(0.56), [(f(0.56), camt, (X, TY1, 1.45)),
                                 (f(1.0) + 8, (X + 0.25, TY1 - 1.1, 1.62), (X, TY1, 1.47))], 32, 3.0)


# --- 2 tebak2: does the string lift it? -----------------------------------------------------------------------
def _tebak2(c, tarno, yuni):
    f = lambda u: c.at(2, u)
    root = c.K1["root"]
    ar = tarno["arm_r"]
    d.key(ar, f(0.0) - 7, rotation_euler=(R(-25), 0, R(-6)))
    d.key(ar, f(0.0) - 6, rotation_euler=UP_R)
    d.key(root, f(0.0) - 7, location=G2, rotation_euler=G2_LIE)
    d.key(root, f(0.0) - 6, location=K_UP, rotation_euler=K_TILT)
    wobble(c.K1, f(0.0) + 3, f(1.0), K_UP, K_TILT, 9, amp=0.6)
    d.key(ar, f(1.0) + 4, rotation_euler=UP_R)
    hp = hand_at(tarno, "Tarno", "arm_r", UP_R, (X, TY1), 0.0)
    kb = Vector(K_UP) + Vector((0, -0.17, 0.1))
    v = kb - hp
    side = Vector((0.18, 0, 0.12))
    a0, a1 = hp + v * 0.22 + side, hp + v * 0.72 + side
    up = panah("panah_naik", tuple(a0), tuple(a1), (250, 200, 60))
    dn = panah("panah_tahan", tuple(a1), tuple(a0), (230, 70, 60))
    g.appear(up, f(0.1), f(0.44))
    g.appear(dn, f(0.46))
    d.key(dn, c.at(3, 0.0) - 8, scale=(1, 1, 1))
    d.key(dn, c.at(3, 0.0) - 7, scale=(0, 0, 0))
    cam = (X + 4.6, 1.9, 1.9)
    mid = hp + v * 0.5
    pk.pop_text("ngangkat", "benang ngangkat?", (mid.x + 0.3, mid.y - 0.3, mid.z + 0.7), 0.24, (230, 120, 0),
                f(0.12), f(0.44), cam=cam, emit=0.3)
    pk.pop_text("menahan", "benang MENAHAN", (mid.x + 0.3, mid.y - 0.3, mid.z + 0.7), 0.22, (230, 70, 60), f(0.48),
                f(1.0) + 4, cam=cam, emit=1.0)
    pk.pop_text("kabur", "biar nggak kabur", (mid.x + 0.3, mid.y - 0.3, mid.z + 0.38), 0.17, (40, 60, 150),
                f(0.62), f(1.0) + 4, cam=cam, emit=1.0)
    c.shot("samping", f(0.0) - 6, [(f(0.0) - 6, cam, (X, 1.95, 2.05)),
                                   (f(1.0) + 8, (X + 4.3, 1.95, 1.95), (X, 1.95, 2.1))], 22, 6.0)


# --- 3 jawab: tilted, the wind is turned down, the kite is pushed up ---------------------------------------------
def _jawab(c):
    f = lambda u: c.at(3, u)
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    LK = c.LK
    cam = (x0 + 0.1, y0 - 2.0, zt + 0.86)
    wobble(c.K3, f(0.0), c.at(4, 0.55), tuple(LK), (R(-30), 0, R(-60)), 2, amp=0.15)
    pk.pop_text("miring", "layangan dipasang MIRING", (x0, LK.y - 0.2, zt + 1.62), 0.075, (250, 220, 120),
                f(0.04), f(0.3), cam=cam, emit=1.0)
    for k in range(5):
        dz = -0.16 + k * 0.08
        p0 = (x0 - 1.2, LK.y - 0.05, LK.z + dz + 0.1)
        p1 = (x0 - 0.12, LK.y - 0.05, LK.z + dz * 0.6)
        p2 = (x0 + 0.75, LK.y - 0.05, LK.z + dz * 0.4 - 0.6)
        pk.beam(f"angin_lab{k}", lambda u, p0=p0, p1=p1, p2=p2: pk.bez(p0, p1, p2, u), f(0.2) + k * 3,
                f(0.5) + k * 3, n=18, col=(120, 190, 255), r=0.012, emit=2.0, photon=True, end_frame=c.at(4, 0.5))
    pk.pop_text("tabrak", "angin menabrak", (x0 - 0.55, LK.y - 0.2, LK.z + 0.38), 0.06, (140, 200, 255),
                f(0.22), f(0.5), cam=cam, emit=1.0)
    pk.pop_text("bawah", "dibelokkan ke BAWAH", (x0 + 0.25, LK.y - 0.2, zt + 0.22), 0.06, (140, 200, 255),
                f(0.5), f(1.0) + 4, cam=cam, emit=1.0)
    lift = panah("panah_angkat", (LK.x, LK.y - 0.1, LK.z + 0.25), (LK.x, LK.y - 0.1, LK.z + 0.72), (90, 220, 110),
                 r=0.028)
    g.appear(lift, f(0.62), c.at(4, 0.55))
    pk.pop_text("ke_atas", "terdorong ke ATAS", (x0, LK.y - 0.2, zt + 1.86), 0.08, (110, 230, 130), f(0.64),
                f(1.0) + 4, cam=cam, emit=1.0)
    c.shot("lab", f(0.0) - 8, [(f(0.0) - 8, cam, (x0, LK.y, zt + 0.95)),
                               (f(1.0) + 8, (x0 + 0.05, y0 - 1.8, zt + 0.86), (x0, LK.y, zt + 0.97))], 24, 6.0)


# --- 4 jawab2: held by the string it stays up; cut free it drifts and drops -------------------------------------
def _jawab2(c):
    f = lambda u: c.at(4, u)
    x0, y0, z0 = c.lab
    zt = z0 - 0.37
    LK = c.LK
    cam = (x0 + 0.25, y0 - 2.1, zt + 0.86)
    peg = d.empty("pasak", (x0 - 0.7, LK.y, zt + 0.04))
    d.cyl("pasak.kayu", 0.025, 0.1, (x0 - 0.7, LK.y, zt + 0.05), (150, 110, 70), peg, verts=10, line=0.003)
    g.show(peg, [(1, False), (c.at(3, 0.0) - 8, True), (c.at(5, 0.0) - 8, False)])
    s3 = tali("tali_lab", peg, c.K3["bridle"])
    visible(s3, [(f(0.0) - 4, f(0.56))], c.last)
    for k in range(4):
        dz = -0.12 + k * 0.08
        p0 = (x0 - 1.2, LK.y - 0.05, LK.z + dz + 0.1)
        p1 = (x0 - 0.12, LK.y - 0.05, LK.z + dz * 0.6)
        p2 = (x0 + 0.75, LK.y - 0.05, LK.z + dz * 0.4 - 0.6)
        pk.beam(f"angin_lab2_{k}", lambda u, p0=p0, p1=p1, p2=p2: pk.bez(p0, p1, p2, u), f(0.5) + k * 2,
                f(0.6) + k * 2, n=14, col=(120, 190, 255), r=0.012, emit=2.0, photon=False,
                end_frame=c.at(5, 0.0) - 8)
    pk.pop_text("ditahan", "DITAHAN benang", (x0 - 0.35, LK.y - 0.2, zt + 0.25), 0.065, (250, 220, 120), f(0.06),
                f(0.44), cam=cam, emit=1.0)
    pk.pop_text("melawan", "melawan arah angin", (x0, LK.y - 0.2, zt + 1.95), 0.07, (140, 200, 255), f(0.1),
                f(0.44), cam=cam, emit=1.0)
    # scissors snip the string
    sc = d.empty("gunting", (x0 - 0.35, LK.y - 0.05, zt + 0.42))
    for s, col in ((-1, (200, 204, 214)), (1, (200, 204, 214))):
        bl = d.box(f"gunting.bilah{s}", (0.2, 0.012, 0.025), (x0 - 0.35, LK.y - 0.05, zt + 0.42), col, sc,
                   bevel=0.006, line=0.003, rot=(0, R(30 * s), 0))
        bl.data.materials[0] = d.mat("gunting_besi", col, 0.2, metal=0.8)
        d.torus(f"gunting.cincin{s}", 0.035, 0.009, (x0 - 0.35 - 0.12, LK.y - 0.05, zt + 0.42 + 0.07 * s),
                (220, 60, 60), sc, rot=(R(90), 0, 0))
    g.appear(sc, f(0.46), f(0.66))
    d.key(sc, f(0.5), rotation_euler=(0, 0, 0))
    d.key(sc, f(0.54), rotation_euler=(0, R(12), 0))
    d.key(sc, f(0.56), rotation_euler=(0, R(-6), 0))
    pk.pop_text("kres", "kres!", (x0 - 0.3, LK.y - 0.2, zt + 0.62), 0.07, (250, 250, 250), f(0.55), f(0.68),
                cam=cam, emit=1.0)
    root = c.K3["root"]
    d.key(root, f(0.57), location=tuple(LK), rotation_euler=(R(-30), 0, R(-60)))
    for u, loc, rot in ((0.64, (LK.x + 0.35, LK.y, LK.z + 0.12), (R(10), R(20), R(-90))),
                        (0.72, (LK.x + 0.65, LK.y + 0.05, LK.z - 0.1), (R(60), R(-30), R(-140))),
                        (0.8, (LK.x + 0.8, LK.y + 0.1, zt + 0.35), (R(90), R(30), R(-200))),
                        (0.86, (LK.x + 0.82, LK.y + 0.12, zt + 0.06), (R(88), 0, R(-230)))):
        d.key(root, f(u), location=loc, rotation_euler=rot)
    pk.pop_text("ikut", "ikut angin...", (x0 + 0.2, LK.y - 0.2, zt + 1.62), 0.07, (140, 200, 255), f(0.62),
                f(0.8), cam=cam, emit=1.0)
    pk.pop_text("jatuh2", "lalu JATUH", (x0 + 0.2, LK.y - 0.2, zt + 1.62), 0.085, (230, 70, 60), f(0.82),
                f(1.0) + 4, cam=cam, emit=1.0)
    c.shot("tahan", f(0.0) - 6, [(f(0.0) - 6, cam, (x0 - 0.1, LK.y, zt + 0.85)),
                                 (f(0.6), (x0 + 0.2, y0 - 1.9, zt + 0.86), (x0 - 0.05, LK.y, zt + 0.86)),
                                 (f(1.0) + 8, (x0 + 0.35, y0 - 2.0, zt + 0.76), (x0 + 0.25, LK.y, zt + 0.6))],
           24, 6.0)


# --- 5 hasil: weak wind, so run; Yuni flies hers too ------------------------------------------------------------
def _hasil(c, tarno, yuni):
    f = lambda u: c.at(5, u)
    root = c.K1["root"]
    tr = tarno["root"]
    ar = tarno["arm_r"]
    # back to the start of the path, the kite lying in the paddy
    d.key(tr, f(0.0) - 7, location=(X, TY1, 0.11), rotation_euler=(0, 0, 0))
    d.key(tr, f(0.0) - 6, location=(X, TY0, 0.11), rotation_euler=(0, 0, 0))
    d.key(root, f(0.0) - 7, location=K_UP, rotation_euler=K_TILT)
    d.key(root, f(0.0) - 6, location=G1, rotation_euler=G_LIE)
    d.key(ar, f(0.0) - 6, rotation_euler=UP_R)
    d.key(root, f(0.14), location=G1, rotation_euler=G_LIE)
    cam_w = (X + 0.9, -3.4, 1.2)
    pk.pop_text("lemah", "angin LEMAH", (X + 0.8, 2.5, 3.9), 0.45, (30, 90, 200), f(0.02), f(0.2), cam=cam_w,
                emit=0.3)
    g.walk(tarno, f(0.16), f(0.5), (X, TY0), (X, TY1), step=4, turn=2, arms=False)
    for u, loc, rot in ((0.22, (X + 0.05, 5.0, 0.9), (R(-50), 0, R(8))),
                        (0.32, (X + 0.2, 4.4, 1.9), (R(-38), 0, R(-6))),
                        (0.42, (X + 0.3, 3.8, 2.9), (R(-32), 0, R(5))),
                        (0.52, K_UP, K_TILT)):
        d.key(root, f(u), location=loc, rotation_euler=rot)
    wobble(c.K1, f(0.53) + 3, c.at("mbah", 0.0) - 8, K_UP, K_TILT, 12)
    pk.pop_text("lari", "LARI = angin makin KENCANG", (X + 0.4, 2.5, 4.3), 0.38, (255, 170, 60), f(0.22), f(0.5),
                cam=cam_w, emit=0.8, edge=(25, 22, 30))
    # Yuni is amazed
    camy = (YX - 0.95, YY - 1.4, 1.62)
    g.surprise(yuni, f(0.52), f(0.55), f(0.6), f(0.62), arms=True)
    d.talk(yuni, f(0.53), f(0.6), c.fps, 1.0)
    c.hold["yuni"].append((f(0.5), f(0.64)))
    pk.pop_text("wah", "wah!", (YX - 0.2, YY - 0.25, 2.2), 0.12, (240, 120, 160), f(0.53), f(0.61), cam=camy,
                emit=1.0)
    # ... and runs with her own kite on the next path
    yr = yuni["root"]
    d.key(yr, f(0.6), location=(YX, YY, 0.11), rotation_euler=(0, 0, YF))
    d.key(yr, f(0.61), location=(YX, TY0 + 0.3, 0.11), rotation_euler=(0, 0, 0))
    al = yuni["arm_l"]
    d.key(al, f(0.6), rotation_euler=(0, 0, 0))
    d.key(al, f(0.61), rotation_euler=UP_L)
    g.walk(yuni, f(0.64), f(0.92), (YX, TY0 + 0.3), (YX, 1.3), step=4, turn=2, arms=False)
    d.key(al, f(1.0) + 6, rotation_euler=UP_L)
    k2 = c.K2["root"]
    g.show(k2, [(1, False), (f(0.61), True), (c.at("mbah", 0.0) - 8, False), (c.at("outro", 0.52), True)])
    G3 = (YX + 0.15, 5.9, 0.12)
    K2_UP = (YX + 0.35, 4.3, 3.0)
    d.key(k2, f(0.6), location=G3, rotation_euler=G_LIE)
    d.key(k2, f(0.66), location=G3, rotation_euler=G_LIE)
    for u, loc, rot in ((0.74, (YX + 0.2, 5.3, 1.0), (R(-48), 0, R(-8))),
                        (0.84, (YX + 0.3, 4.7, 2.2), (R(-36), 0, R(6))),
                        (0.94, K2_UP, K_TILT)):
        d.key(k2, f(u), location=loc, rotation_euler=rot)
    wobble(c.K2, f(0.95) + 3, c.at("mbah", 0.0) - 8, K2_UP, K_TILT, 14)
    g.happy(tarno, f(0.7), f(1.0) + 4)
    c.hold["tarno"].append((f(0.7), f(1.0) + 6))
    cam_d = (X + 1.0, -3.6, 1.3)
    pk.pop_text("dua", "dua-duanya NAIK!", (X + 1.0, 3.2, 4.6), 0.26, (250, 200, 60), f(0.9), f(1.0) + 4,
                cam=cam_d, emit=1.0)
    c.shot("lemah", f(0.0) - 6, [(f(0.0) - 6, cam_w, (X + 0.15, 1.8, 2.2)),
                                 (f(0.5), (X + 0.75, -3.0, 1.25), (X + 0.15, 1.8, 2.35))], 20, 6.0)
    c.shot("wah", f(0.5), [(f(0.5), camy, (YX, YY, 1.45)),
                           (f(0.61) - 1, (YX - 0.85, YY - 1.25, 1.62), (YX, YY, 1.46))], 32, 3.0)
    c.shot("dua", f(0.61), [(f(0.61), cam_d, (X + 0.9, 2.2, 2.4)),
                            (f(1.0) + 8, (X + 1.0, -3.3, 1.3), (X + 0.9, 2.2, 2.5))], 20, 6.0)


# --- outro -------------------------------------------------------------------------------------------
def _outro(c, tarno, yuni, mbah):
    f = lambda u: c.at("outro", u)
    g.mbah_outro(c, mbah)
    t = f(0.52)
    for P, loc, a in ((tarno, (X - 0.45, -0.9), R(6)), (yuni, (X + 0.45, -0.9), R(-8))):
        r_ = P["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=(loc[0], loc[1], 0.1), rotation_euler=(0, 0, a))
        for k in ("leg_l", "leg_r"):
            d.key(P[k], t, rotation_euler=(0, 0, 0))
    d.key(tarno["arm_r"], t, rotation_euler=UP_R)
    d.key(yuni["arm_l"], t, rotation_euler=UP_L)
    d.key(tarno["arm_r"], c.last, rotation_euler=UP_R)
    d.key(yuni["arm_l"], c.last, rotation_euler=UP_L)
    for K, loc, s in ((c.K1, (X - 0.35, 2.3, 3.4), 20), (c.K2, (X + 0.95, 2.8, 3.0), 21)):
        r_ = K["root"]
        d.key(r_, t - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
        d.key(r_, t, location=loc, rotation_euler=K_TILT)
        wobble(K, t + 6, c.last, loc, K_TILT, s, amp=0.7)
    g.wave(c, tarno, "tarno", f(0.54), c.last, arm="arm_l")
    g.wave(c, yuni, "yuni", f(0.54), c.last, arm="arm_r")
    c.shot("akhir", t, [(t, (X, -3.9, 1.6), (X + 0.1, 0.6, 2.1)),
                        (f(1.0) + 12, (X, -3.6, 1.6), (X + 0.1, 0.6, 2.15))], 24, 5.0)


def after_smooth(c):
    g.after_smooth(c)
