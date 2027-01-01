"""A more lifelike village around the same cartoon people.

perhalus(c) runs after kokgitu3d.desa() and the story: it takes the outlines off the scenery and swaps the plain shapes
for soil with pebbles, grass and rice made of blades, clay roof tiles, leafy trees, palms, hills in haze, a sky with
clouds. Everything is made here from code: no downloaded pictures or models, so there is nothing to license.
The people, animals and props keep their look.
"""
import math
import random
import traceback

import bpy
from mathutils import Matrix, Vector, noise

import dunia as d
import parodi3d as pd

R = math.radians
PI2 = 2 * math.pi


# --- materials from nodes --------------------------------------------------------------------------------
class Bahan:
    """A node material: soil, wood, leaf ... with haze by distance added at the end."""

    def __init__(self, c, name, rough=0.9):
        self.c, self.m = c, bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.b = self.nt.nodes["Principled BSDF"]
        self.b.inputs["Roughness"].default_value = rough
        for nm in ("Specular IOR Level", "Specular"):
            if nm in self.b.inputs:
                self.b.inputs[nm].default_value = 0.25
                break
        self.pos = self.new("ShaderNodeNewGeometry").outputs["Position"]

    def new(self, t, **kw):
        n = self.nt.nodes.new(t)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def sambung(self, a, b):
        self.nt.links.new(a, b)

    def noise(self, scale, detail=5.0, kasar=0.6, tarik=(1, 1, 1), geser=(0, 0, 0)):
        mp = self.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = tarik
        mp.inputs["Location"].default_value = geser
        self.sambung(self.pos, mp.inputs["Vector"])
        n = self.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        n.inputs["Roughness"].default_value = kasar
        self.sambung(mp.outputs["Vector"], n.inputs["Vector"])
        return n.outputs["Fac"]

    def sel(self, scale, tarik=(1, 1, 1)):
        mp = self.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = tarik
        self.sambung(self.pos, mp.inputs["Vector"])
        n = self.new("ShaderNodeTexVoronoi")
        n.inputs["Scale"].default_value = scale
        self.sambung(mp.outputs["Vector"], n.inputs["Vector"])
        return n.outputs["Distance"], n.outputs["Color"]

    def ramp(self, fac, stops):
        n = self.new("ShaderNodeValToRGB")
        e = n.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for el, (p, col) in zip(e, stops):
            el.position, el.color = p, d.srgb(col)
        self.sambung(fac, n.inputs["Fac"])
        return n.outputs["Color"]

    def campur(self, fac, a, b, cara="MIX"):
        n = self.new("ShaderNodeMixRGB", blend_type=cara)
        for i, v in enumerate((fac, a, b)):
            sock = n.inputs[i]
            if isinstance(v, (int, float)):
                sock.default_value = v if i == 0 else (v, v, v, 1)
            elif isinstance(v, tuple):
                sock.default_value = d.srgb(v)
            else:
                self.sambung(v, sock)
        return n.outputs[0]

    def warna(self, out):
        self.sambung(out, self.b.inputs["Base Color"])

    def timbul(self, *tinggi):
        """Bumps: [(height output, strength, distance), ...], chained."""
        normal = None
        for h, kuat, jarak in tinggi:
            n = self.new("ShaderNodeBump")
            n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = kuat, jarak
            self.sambung(h, n.inputs["Height"])
            if normal:
                self.sambung(normal, n.inputs["Normal"])
            normal = n.outputs["Normal"]
        self.sambung(normal, self.b.inputs["Normal"])

    def titik(self):
        """The colour painted on the mesh's points."""
        return self.new("ShaderNodeVertexColor", layer_name="warna").outputs["Color"]

    def selesai(self, tembus=0.0, kabut=(14.0, 70.0, 0.62)):
        """Light through thin leaves, then haze: the further away, the more of the sky's own colour."""
        out = self.nt.nodes["Material Output"]
        sh = self.b.outputs["BSDF"]
        if tembus:
            t = self.new("ShaderNodeBsdfTranslucent")
            src = self.b.inputs["Base Color"].links
            if src:
                self.sambung(src[0].from_socket, t.inputs["Color"])
            mx = self.new("ShaderNodeMixShader")
            mx.inputs[0].default_value = tembus
            self.sambung(sh, mx.inputs[1])
            self.sambung(t.outputs[0], mx.inputs[2])
            sh = mx.outputs[0]
        if kabut:
            cam = self.new("ShaderNodeCameraData")
            mr = self.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = kabut[0], kabut[1]
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, kabut[2]
            self.sambung(cam.outputs["View Distance"], mr.inputs["Value"])
            em = self.new("ShaderNodeEmission")
            self.sambung(siang_malam(self, (196, 220, 238), (30, 40, 88)), em.inputs["Color"])
            mx = self.new("ShaderNodeMixShader")
            self.sambung(mr.outputs[0], mx.inputs[0])
            self.sambung(sh, mx.inputs[1])
            self.sambung(em.outputs[0], mx.inputs[2])
            sh = mx.outputs[0]
        self.sambung(sh, out.inputs["Surface"])
        return self.m


def siang_malam(B, siang, malam):
    """A colour that switches with the story's day and night."""
    v = B.new("ShaderNodeValue")
    for nama, a in getattr(B.c, "waktu_hari", None) or [("siang", 1)]:
        v.outputs[0].default_value = 1.0 if nama == "siang" else 0.0
        v.outputs[0].keyframe_insert("default_value", frame=a)
    return B.campur(v.outputs[0], malam, siang)


def kayu(c, name, col, tarik=(3, 3, 22), rough=0.75):
    """Weathered wood in the given colour; tarik stretches the grain (small along the plank)."""
    B = Bahan(c, name, rough)
    serat, noda = B.noise(3.0, 6, 0.65, tarik), B.noise(1.3, 3)
    gelap, terang = tuple(int(v * 0.5) for v in col), tuple(min(255, int(v * 1.12)) for v in col)
    w = B.ramp(serat, [(0.3, gelap), (0.5, col), (0.72, terang)])
    B.warna(B.campur(B.ramp(noda, [(0.35, (110, 110, 110)), (0.6, (255, 255, 255))]), B.campur(1.0, w, (150, 138, 124), "MULTIPLY"), w))
    B.timbul((serat, 0.5, 0.012))
    return B.selesai()


def plester(c, name, col, z0=0.2):
    """A painted wall: patches, rain streaks, splashed dirt near the ground."""
    B = Bahan(c, name, 0.92)
    halus, garis, tambal = B.noise(28, 4), B.noise(2.2, 5, 0.6, (4, 4, 0.5)), B.noise(1.6, 6, 0.65)
    w = B.campur(B.ramp(tambal, [(0.42, (0, 0, 0)), (0.66, (150, 150, 150))]), col, tuple(int(v * 0.72) for v in col))
    w = B.campur(B.ramp(garis, [(0.5, (0, 0, 0)), (0.75, (120, 120, 120))]), w, (120, 104, 84))
    sep = B.new("ShaderNodeSeparateXYZ")
    B.sambung(B.pos, sep.inputs[0])
    mr = B.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = z0, z0 + 0.55
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.75, 0.0
    B.sambung(sep.outputs["Z"], mr.inputs["Value"])
    B.warna(B.campur(mr.outputs[0], w, (116, 88, 62)))
    B.timbul((tambal, 0.25, 0.02), (halus, 0.25, 0.006))
    return B.selesai()


# --- meshes ----------------------------------------------------------------------------------------------
class Jala:
    """Points, faces and point colours gathered into one mesh."""

    def __init__(self):
        self.v, self.f, self.w = [], [], []

    def titik(self, p, col):
        self.v.append(tuple(p))
        self.w.append(col)
        return len(self.v) - 1

    def helai(self, p, arah, h, lebar, lengkung, c0, c1, ruas=3):
        """One blade: from p up by h, bending towards arah (radians) by lengkung, tapering to a point."""
        ax, ay = math.cos(arah), math.sin(arah)
        sx, sy = -ay * lebar / 2, ax * lebar / 2
        prev = None
        for i in range(ruas + 1):
            u = i / ruas
            q = lengkung * u * u
            x, y, z = p[0] + ax * q, p[1] + ay * q, p[2] + h * (u - 0.22 * abs(lengkung) / max(h, 0.01) * u * u)
            col = tuple(c0[k] + (c1[k] - c0[k]) * u for k in range(3)) + (1,)
            if i == ruas:
                t = self.titik((x, y, z), col)
                self.f.append((prev[0], prev[1], t))
            else:
                k = 1 - 0.55 * u
                now = (self.titik((x - sx * k, y - sy * k, z), col), self.titik((x + sx * k, y + sy * k, z), col))
                if prev:
                    self.f.append((prev[0], prev[1], now[1], now[0]))
                prev = now

    def daun(self, p, arah, naik, pj, lb, col, turun=0.0):
        """One flat leaf from p along arah/naik (radians), folded a little, its tip sinking by turun."""
        ca, sa, cn, sn = math.cos(arah), math.sin(arah), math.cos(naik), math.sin(naik)
        ux, uy, uz = ca * cn, sa * cn, sn
        a = self.titik(p, col)
        m = (p[0] + ux * pj * 0.45, p[1] + uy * pj * 0.45, p[2] + uz * pj * 0.45 - turun * 0.2)
        l_ = self.titik((m[0] - sa * lb / 2, m[1] + ca * lb / 2, m[2] + lb * 0.12), col)
        r_ = self.titik((m[0] + sa * lb / 2, m[1] - ca * lb / 2, m[2] + lb * 0.12), col)
        t = self.titik((p[0] + ux * pj, p[1] + uy * pj, p[2] + uz * pj - turun), col)
        self.f += [(a, r_, t), (a, t, l_)]

    def pipa(self, titik2, jari2, col, sisi=8):
        """A tube through points."""
        prev = None
        for i, (p, r) in enumerate(zip(titik2, jari2)):
            q = Vector(titik2[min(i + 1, len(titik2) - 1)]) - Vector(titik2[max(i - 1, 0)])
            rot = q.to_track_quat("Z", "Y")
            now = [self.titik(Vector(p) + rot @ Vector((math.cos(k * PI2 / sisi) * r, math.sin(k * PI2 / sisi) * r, 0)),
                              col if not callable(col) else col(i)) for k in range(sisi)]
            if prev:
                self.f += [(prev[k], prev[(k + 1) % sisi], now[(k + 1) % sisi], now[k]) for k in range(sisi)]
            prev = now

    def jadi(self, name, m, halus=False):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        at = me.color_attributes.new("warna", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", [x for w in self.w for x in w])
        if halus:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(m)
        me.update()
        return me


def lin(col, r=None, beda=0.0):
    """A 0-255 colour as linear RGB, jittered."""
    k = 1 + (r.uniform(-beda, beda) if r else 0)
    return tuple(v * k for v in d.srgb(col)[:3])


def taruh(name, me, loc=(0, 0, 0), bayang=True):
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.visible_shadow = bayang
    return ob


def petak(name, x0, x1, y0, y1, langkah, tinggi, m):
    """A ground patch whose height is tinggi(x, y)."""
    nx, ny = max(2, round((x1 - x0) / langkah)), max(2, round((y1 - y0) / langkah))
    v = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            v.append((x, y, tinggi(x, y)))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.materials.append(m)
    me.update()
    return taruh(name, me)


def buang(*awalan):
    for ob in [o for o in bpy.data.objects if o.name.startswith(awalan)]:
        bpy.data.objects.remove(ob, do_unlink=True)


def polos(*awalan):
    """Scenery without the cartoon outline."""
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith(awalan):
            md = ob.modifiers.get("garis")
            if md:
                ob.modifiers.remove(md)


def warna_asal(ob):
    b = ob.data.materials[0].node_tree.nodes.get("Principled BSDF")
    return tuple(int(round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))) for v in b.inputs["Base Color"].default_value[:3])


def ganti(ob, m):
    for i in range(len(ob.data.materials)):
        ob.data.materials[i] = m


# --- the village -----------------------------------------------------------------------------------------
def tanah(c, sawah):
    r = random.Random(21)
    B = Bahan(c, "nyata_tanah", 0.95)
    besar, sedang, halus = B.noise(0.55, 4), B.noise(3.2, 8, 0.66), B.noise(42, 4, 0.7)
    batu, bw = B.sel(38)
    retak = B.noise(9, 10, 0.78)
    w = B.ramp(sedang, [(0.3, (136, 96, 62)), (0.5, (176, 130, 88)), (0.7, (206, 164, 118))])
    w = B.campur(B.ramp(besar, [(0.4, (0, 0, 0)), (0.66, (170, 170, 170))]), w, (112, 78, 52))
    w = B.campur(B.ramp(halus, [(0.35, (90, 90, 90)), (0.6, (0, 0, 0))]), w, (78, 54, 36))
    w = B.campur(B.ramp(retak, [(0.38, (150, 150, 150)), (0.47, (0, 0, 0))]), w, (70, 47, 32))
    w = B.campur(B.ramp(batu, [(0.1, (120, 120, 120)), (0.2, (0, 0, 0))]), w, (206, 184, 152))
    B.warna(w)
    B.timbul((retak, 0.75, 0.035), (batu, 0.3, 0.01), (halus, 0.6, 0.01))
    tn = B.selesai()

    def tinggi(x, y):
        tepi = max(0.0, abs(x) - 1.35) * 0.05
        return 0.004 + 0.016 * noise.noise((x * 1.3, y * 1.3, 0)) + 0.007 * noise.noise((x * 6, y * 6, 3)) - tepi
    buang("halaman", "kerikil")
    petak("nyata_halaman", -2.0, 2.0, -5.4, 11.0, 0.06, tinggi, tn)

    G = Bahan(c, "nyata_rumput_dasar", 0.95)
    a, b_ = G.noise(0.35, 5), G.noise(7, 6, 0.7)
    w = G.ramp(b_, [(0.3, (44, 66, 24)), (0.52, (86, 118, 44)), (0.75, (134, 150, 70))])
    G.warna(G.campur(G.ramp(a, [(0.42, (0, 0, 0)), (0.62, (170, 170, 170))]), w, (132, 112, 66)))
    G.timbul((b_, 0.7, 0.06))
    polos("tanah")
    ganti(bpy.data.objects["tanah"], G.selesai())

    S = Bahan(c, "nyata_batu", 0.85)
    S.warna(S.campur(0.5, S.titik(), S.ramp(S.noise(30, 4), [(0.3, (90, 80, 70)), (0.7, (190, 178, 160))])))
    J = Jala()
    for _ in range(900):
        x, y = r.uniform(-1.95, 1.95), r.uniform(-4.5, 9)
        s = r.choice((0.008, 0.01, 0.013, 0.018)) * r.uniform(0.7, 1.6) * (1.5 if abs(x) > 1.5 else 1)
        col = lin(r.choice(((150, 136, 118), (122, 110, 98), (168, 146, 120))), r, 0.25) + (1,)
        m = Matrix.Translation((x, y, tinggi(x, y) + s * 0.2)) @ Matrix.Rotation(r.uniform(0, 6), 4, "Z") @ Matrix.Diagonal((s * r.uniform(1, 1.7), s, s * 0.7, 1))
        awal = len(J.v)
        for z, k, n in ((-1, 0.5, 5), (0.1, 1.0, 5), (0.85, 0.55, 5)):
            for i in range(n):
                q = i * PI2 / n + z
                J.titik(m @ Vector((math.cos(q) * k * r.uniform(0.85, 1.1), math.sin(q) * k, z)), col)
        for j in range(2):
            J.f += [(awal + j * 5 + i, awal + j * 5 + (i + 1) % 5, awal + j * 5 + 5 + (i + 1) % 5, awal + j * 5 + 5 + i) for i in range(5)]
        J.f.append(tuple(awal + 10 + i for i in range(5)))
    taruh("nyata_kerikil", J.jadi("nyata_kerikil", S.selesai(), True))
    return tinggi


def rumput(c, tinggi, sawah):
    r = random.Random(5)
    B = Bahan(c, "nyata_rumput", 0.7)
    B.warna(B.titik())
    m = B.selesai(tembus=0.35)
    c.daun_mat = m
    J = Jala()

    def rumpun(x, y, z, n, h):
        for _ in range(n):
            g_ = r.choice(((96, 138, 44), (74, 118, 38), (126, 150, 60), (150, 146, 78)))
            J.helai((x + r.uniform(-0.05, 0.05), y + r.uniform(-0.05, 0.05), z - 0.01), r.uniform(0, PI2), h * r.uniform(0.6, 1.25), r.uniform(0.008, 0.016),
                    h * r.uniform(0.2, 0.8), lin((40, 62, 22)), lin(g_, r, 0.2), 2)
    for s in (-1, 1):
        for _ in range(2600):                        # thick along the edge of the yard, a few strays further in
            x = s * (1.95 - abs(r.gauss(0, 0.17)))
            y = r.uniform(-4.6, 9.5)
            rumpun(x, y, tinggi(x, y), 5, 0.11 if r.random() < 0.8 else 0.19)
        if sawah:
            for _ in range(900):                     # the bank
                x, y = s * (1.98 + r.uniform(-0.16, 0.16)), r.uniform(-0.9, 8.0)
                rumpun(x, y, 0.1, 5, 0.12)
        for _ in range(2600 if not sawah else 1100):
            x = s * (1.95 + abs(r.gauss(0, 1.9))) if not sawah else s * r.uniform(1.95, 6)
            y = r.uniform(-4.5, 9) if not sawah else r.choice((r.uniform(-4.6, -0.8), r.uniform(8, 12)))
            rumpun(x, y, -0.02, 5, r.uniform(0.1, 0.22))
    taruh("nyata_rumput", J.jadi("nyata_rumput", m), bayang=False)


def padi(c):
    r = random.Random(9)
    m = c.daun_mat
    Lm = Bahan(c, "nyata_lumpur", 0.35)
    n1, n2 = Lm.noise(1.1, 5), Lm.noise(12, 5)
    Lm.warna(Lm.ramp(n2, [(0.3, (44, 32, 22)), (0.7, (96, 74, 52))]))
    Lm.sambung(Lm.ramp(n1, [(0.42, (14, 14, 14)), (0.6, (190, 190, 190))]), Lm.b.inputs["Roughness"])
    Lm.timbul((n2, 0.4, 0.03))
    lumpur = Lm.selesai()
    for s in (-1, 1):
        ganti(bpy.data.objects[f"petak{s}"], lumpur)
    buang("galengan")
    gal = bpy.data.materials["nyata_tanah"]
    for s in (-1, 1):
        a, b_ = sorted((1.72 * s, 2.3 * s))
        petak(f"nyata_galengan{s}", a, b_, -0.9, 8.1, 0.06,
              lambda x, y, s=s: min(1.0, (y + 0.9) * 2.2, (8.1 - y) * 2.2) * 0.12 * max(0.0, 1 - ((abs(x) - 2.0) / 0.29) ** 2) - (0.05 if y < -0.8 or y > 8.0 else 0) + 0.012 * noise.noise((x * 7, y * 7, 1)) - 0.01, gal)
    jenis = {"padi_muda-1": ((-1,), (62, 100, 30), (132, 176, 62), (0.44, 0.68), 13, False), "padi_muda1": ((1,), (62, 100, 30), (132, 176, 62), (0.44, 0.68), 13, False),
             "padi_panen": ((-1,), (120, 112, 40), (222, 186, 82), (0.6, 0.88), 13, True), "padi_rusak": ((1,), (92, 74, 42), (172, 146, 92), (0.05, 0.2), 6, False)}
    for nm, ((s,), c0, c1, h, n, bulir) in jenis.items():
        ob = bpy.data.objects.get(nm + ".helai")
        if not ob:
            continue
        J = Jala()
        for i in range(19):
            for j in range(29):
                if nm == "padi_rusak" and r.random() < 0.55:
                    continue
                x, y = s * (2.38 + i * 0.24) + r.uniform(-0.05, 0.05), -0.5 + j * 0.27 + r.uniform(-0.05, 0.05)
                for _ in range(n):
                    t = r.uniform(*h)
                    J.helai((x + r.uniform(-0.03, 0.03), y + r.uniform(-0.03, 0.03), 0), r.uniform(0, PI2), t, r.uniform(0.012, 0.02), t * r.uniform(0.12, 0.55), lin(c0, r, 0.15),
                            lin(c1, r, 0.22), 3)
                for _ in range(4 if bulir else 0):   # a drooping ear, grain by grain
                    q, t = r.uniform(0, PI2), r.uniform(0.66, 0.84)
                    for k in range(12):
                        u = k / 11
                        px, py, pz = x + math.cos(q) * 0.24 * u ** 0.8, y + math.sin(q) * 0.24 * u ** 0.8, t + 0.06 * math.sin(u * 2.2) - 0.2 * u * u
                        J.daun((px, py, pz), q + r.uniform(-0.9, 0.9), r.uniform(-1.2, 0.2), 0.045, 0.02, lin((236, 190, 74), r, 0.2) + (1,))
        ob.data = J.jadi("nyata_" + nm, m)
    buang("padi_panen.bulir")


def atap_genteng(c, r):
    B = Bahan(c, "nyata_genteng", 0.82)
    lumut = B.noise(1.7, 6, 0.65)
    w = B.campur(B.ramp(lumut, [(0.6, (0, 0, 0)), (0.8, (110, 110, 110))]), B.titik(), (92, 78, 52))
    B.warna(B.campur(B.ramp(B.noise(24, 4), [(0.25, (90, 90, 90)), (0.42, (0, 0, 0))]), w, (110, 52, 36)))
    B.timbul((B.noise(50, 3), 0.25, 0.006))
    m = B.selesai()
    for ob in [o for o in bpy.data.objects if o.name.startswith("rumah_") and ".atap" in o.name]:
        xs, ys = [v.co.x for v in ob.data.vertices], [v.co.y for v in ob.data.vertices]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        depan = ob.name.endswith("-1")               # the front slab climbs along +y, the back one along -y
        J = Jala()
        lb, pj = 0.19, 0.25
        nx, ny = round((x1 - x0) / lb), round((y1 - y0) / pj)
        for j in range(ny + 1):
            for i in range(nx):
                x, u = x0 + (i + 0.5) * (x1 - x0) / nx, j * pj
                col = lin(r.choice(((216, 104, 62), (196, 86, 54), (228, 124, 76), (172, 78, 52))), r, 0.18) + (1,)
                miring = r.uniform(-0.006, 0.006)
                baris = []
                for uu, zz in ((u - 0.03, 0.075), (u + pj, 0.052)):
                    yy = y0 + uu if depan else y1 - uu
                    baris.append([J.titik((x + (k / 6 - 0.5) * lb * 1.08, yy, zz + miring + 0.032 * math.sin(k / 6 * math.pi * 1.6 - 0.3)), col) for k in range(7)])
                bawah = [J.titik((J.v[p][0], J.v[p][1], J.v[p][2] - 0.018), tuple(v * 0.5 for v in col[:3]) + (1,)) for p in baris[0]]
                for k in range(6):
                    J.f.append((baris[0][k], baris[0][k + 1], baris[1][k + 1], baris[1][k]))
                    J.f.append((bawah[k], bawah[k + 1], baris[0][k + 1], baris[0][k]))
        g_ = taruh("nyata_genteng_" + ob.name, J.jadi("nyata_genteng", m))
        g_.matrix_world = ob.matrix_world.copy()
        ganti(ob, kayu(c, "nyata_reng", (96, 68, 46), (20, 3, 3)))


def rumah(c):
    r = random.Random(31)
    polos("rumah_")
    atap_genteng(c, r)
    kusam = kayu(c, "nyata_kayu_tua", (112, 78, 52), (9, 9, 1.0))
    for ob in [o for o in bpy.data.objects if o.name.startswith("rumah_") and o.type == "MESH"]:
        bag = ob.name.split(".")[1]
        if bag.startswith(("dinding", "segitiga")):
            ganti(ob, plester(c, "nyata_" + ob.name, warna_asal(ob)))
        elif bag.startswith("papan"):
            ob.hide_render = True
        elif bag.startswith(("alas", "tangga")):
            ganti(ob, plester(c, "nyata_" + ob.name, (150, 142, 130), -0.1))
        elif bag.startswith(("pintu", "kusen", "tiang")):
            ganti(ob, kusam)
        elif bag.startswith(("bingkai", "silang", "daunjendela")):
            ganti(ob, kayu(c, "nyata_" + ob.name, warna_asal(ob), (9, 9, 1.0)))
        elif bag.startswith("bubungan"):
            ganti(ob, bpy.data.materials["nyata_genteng_bubung"] if "nyata_genteng_bubung" in bpy.data.materials else kayu(c, "nyata_genteng_bubung", (150, 70, 46), (8, 3, 3), 0.85))


def pohon(c):
    r = random.Random(13)
    m = c.daun_mat
    batang = kayu(c, "nyata_batang", (132, 108, 82), (3, 3, 26), 0.9)
    # palms: the same places, real fronds
    tempat = []
    for ob in bpy.data.objects:
        if ob.name.startswith("palem") and ob.name.endswith(".batang"):
            pj = ob.dimensions.z
            tempat.append((ob.matrix_world.copy(), pj))
    buang("palem")
    for i, (mw, _) in enumerate(tempat):
        cx, cy, cz = mw.translation
        h = 2 * cz * r.uniform(1.15, 1.4)
        x0, lean = cx, r.uniform(-0.5, 0.5)
        pts = [(x0 + lean * (k / 9) ** 2, cy, h * k / 9) for k in range(10)]
        J = Jala()
        J.pipa(pts, [0.13 - 0.06 * (k / 9) + (0.05 if k == 0 else 0) for k in range(10)], lin((132, 112, 86)) + (1,), 10)
        taruh(f"nyata_palem_batang{i}", J.jadi("nyata_palem_batang", batang, True))
        J, top = Jala(), pts[-1]
        for k in range(17):
            q, naik, pj = k * 2.4 + r.uniform(-0.2, 0.2), r.uniform(-0.15, 1.15), r.uniform(1.5, 2.0)
            sp = []
            for u_ in range(13):
                u = u_ / 12
                hz = pj * (math.cos(naik) * u + 0.1 * u)
                sp.append((top[0] + math.cos(q) * hz, top[1] + math.sin(q) * hz, top[2] + pj * math.sin(naik) * u - 1.0 * u * u))
            tua = r.random() < 0.15
            J.pipa(sp, [0.018 * (1 - 0.8 * a / 12) for a in range(13)], lin((136, 140, 60)) + (1,), 4)
            for a in range(1, 13):
                for b_ in (0, 0.5):
                    u = (a + b_ - 0.5) / 12
                    p0 = sp[min(12, int(u * 12))]
                    p1 = sp[min(12, int(u * 12) + 1)]
                    t = u * 12 - int(u * 12)
                    p = tuple(p0[z] + (p1[z] - p0[z]) * t for z in range(3))
                    l_ = 0.5 * math.sin(math.pi * min(1, 0.15 + 0.85 * u)) + 0.08
                    for s in (-1, 1):
                        J.daun(p, q + s * r.uniform(0.85, 1.1), r.uniform(-0.25, 0.1), l_, 0.045, lin((150, 128, 62) if tua else (78, 122, 42), r, 0.25) + (1,), turun=l_ * 0.55)
        for k in range(5):
            q = k * 1.3
            J.pipa([(top[0] + math.cos(q) * 0.14, top[1] + math.sin(q) * 0.14, top[2] - 0.28 + z) for z in (0, 0.05, 0.13, 0.2, 0.24)], [0.03, 0.09, 0.11, 0.08, 0.02], lin((112, 128, 50), r, 0.2) + (1,), 8)
        taruh(f"nyata_palem_daun{i}", J.jadi("nyata_palem_daun", m))
    # leafy trees and hedges where the green balls were
    J = Jala()
    gumpal = [(r.uniform(-1.0, 1.0), r.uniform(-0.6, 0.6), r.uniform(0.7, 2.3), r.uniform(0.6, 1.0)) for _ in range(9)]
    for gx, gy, gz, gr in gumpal:
        for _ in range(620):
            n = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            q = gr * r.uniform(0.72, 1.05)
            tl = 0.5 + 0.5 * n.z
            col = tuple(a * (0.4 + 0.75 * tl) for a in lin(r.choice(((70, 108, 38), (92, 130, 48), (54, 92, 36))), r, 0.25)) + (1,)
            J.daun((gx + n.x * q, gy + n.y * q, gz + n.z * q * 0.85), r.uniform(0, PI2), r.uniform(-0.7, 0.9), r.uniform(0.16, 0.26), r.uniform(0.08, 0.13), col, 0.04)
    me = J.jadi("nyata_pohon", m)
    gelap = Bahan(c, "nyata_dalam_daun", 1.0)
    gelap.b.inputs["Base Color"].default_value = d.srgb((26, 42, 18))
    gelap = gelap.selesai()
    K = Jala()
    K.pipa([(0, 0, 0), (0.05, 0, 0.6), (0, 0, 1.4)], [0.2, 0.14, 0.1], lin((110, 88, 66)) + (1,), 8)
    me_b = K.jadi("nyata_pohon_batang", batang, True)
    letak = [o.location.copy() for o in bpy.data.objects if o.name.startswith("rimbun")]
    buang("rimbun")
    for i, p in enumerate(letak + [Vector((-5.6, 12.6, 0)), Vector((5.4, 13.2, 0)), Vector((1.6, 14.0, 0)), Vector((-2.9, 14.6, 0))]):
        k = r.uniform(1.1, 1.75)
        for nm, me_ in (("daun", me), ("batang", me_b)):
            ob = taruh(f"nyata_pohon_{nm}{i}", me_, (p.x + r.uniform(-0.5, 0.5), p.y, -0.1))
            ob.scale, ob.rotation_euler = (k, k, k * r.uniform(0.9, 1.25)), (0, 0, r.uniform(0, 6))
        for j, (gx, gy, gz, gr) in enumerate(gumpal):
            pass
        inti = taruh(f"nyata_pohon_inti{i}", bola(gelap), (ob.location.x, ob.location.y, 1.5 * k))
        inti.scale = (1.05 * k, 0.75 * k, 0.95 * k)
    pisang(c, r, m)


_bola = {}


def bola(m):
    if m.name not in _bola:
        J = Jala()
        J.pipa([(0, 0, math.sin(a) * 1.0) for a in (-1.5, -1, -0.5, 0, 0.5, 1, 1.5)], [math.cos(a) for a in (-1.5, -1, -0.5, 0, 0.5, 1, 1.5)], (0, 0, 0, 1), 12)
        _bola[m.name] = J.jadi("nyata_inti", m, True)
    return _bola[m.name]


def pisang(c, r, m):
    """Banana plants by the houses."""
    for i, (x, y) in enumerate(((-pd.HX + 2.0, pd.HY - 0.6), (pd.HX + 1.95, pd.HY - 1.0), (-pd.HX - 2.2, pd.HY - 1.2))):
        J = Jala()
        for a in range(2):
            px, py, h = x + r.uniform(-0.3, 0.3), y + 0.35 * a, r.uniform(1.3, 1.9)
            J.pipa([(px, py, 0), (px, py, h * 0.5), (px, py, h)], [0.12, 0.1, 0.05], lin((132, 146, 74)) + (1,), 8)
            for k in range(7):
                q, naik, pj = k * 2.4 + r.uniform(-0.3, 0.3), r.uniform(0.5, 1.25), r.uniform(1.1, 1.6)
                prev = None
                for u_ in range(9):
                    u = u_ / 8
                    hz, z = pj * math.cos(naik) * u * 1.2, h + pj * math.sin(naik) * u - 0.95 * u * u * pj
                    lb = 0.2 * math.sin(math.pi * min(1, 0.06 + 0.92 * u)) ** 0.6
                    col = tuple(v * (0.9 + 0.2 * (u_ % 2)) for v in lin((104, 150, 52), r, 0.08)) + (1,)
                    tg = (px + math.cos(q) * hz, py + math.sin(q) * hz, z)
                    now = [J.titik((tg[0] - math.sin(q) * lb * s, tg[1] + math.cos(q) * lb * s, z - abs(s) * 0.05), col) for s in (-1, 0, 1)]
                    if prev:
                        J.f += [(prev[0], prev[1], now[1], now[0]), (prev[1], prev[2], now[2], now[1])]
                    prev = now
        taruh(f"nyata_pisang{i}", J.jadi("nyata_pisang", m, True))


def pagar(c):
    """A bamboo fence behind the fields, or the story's own fence in real bamboo."""
    r = random.Random(3)
    if "pagar0" in bpy.data.objects:
        polos("pagar", "palang")
        for ob in [o for o in bpy.data.objects if o.name.startswith(("pagar", "palang")) and o.type == "MESH"]:
            tegak = ob.name.startswith("pagar")
            ganti(ob, kayu(c, "nyata_" + ob.name, tuple(int(v * r.uniform(0.82, 1.02)) for v in warna_asal(ob)), (9, 9, 1.0) if tegak else (1.0, 9, 9)))
            if tegak:
                ob.rotation_euler = (R(r.uniform(-2, 2)), R(r.uniform(-2, 2)), 0)
        return
    B = Bahan(c, "nyata_bambu", 0.6)
    B.warna(B.campur(B.ramp(B.noise(4, 5, 0.6, (6, 6, 0.6)), [(0.4, (0, 0, 0)), (0.7, (150, 150, 150))]), B.titik(), (112, 92, 56)))
    m, J, y = B.selesai(), Jala(), pd.HY - 2.35
    x = -9.0
    while x < 9.0:
        if abs(x) > 1.2:
            h = r.uniform(0.72, 0.9)
            q = (x + r.uniform(-0.01, 0.01), y + r.uniform(-0.015, 0.015))
            J.pipa([(q[0], q[1], 0), (q[0] + r.uniform(-0.03, 0.03), q[1], h)], [0.026, 0.024], lin(r.choice(((196, 176, 110), (176, 158, 96), (206, 190, 130))), r, 0.15) + (1,), 7)
        x += 0.105
    for z in (0.25, 0.62):
        for a, b_ in ((-9, -1.2), (1.2, 9)):
            J.pipa([(a, y - 0.04, z), (b_, y - 0.04, z + 0.02)], [0.024, 0.024], lin((170, 150, 92)) + (1,), 7)
    taruh("nyata_pagar", J.jadi("nyata_pagar", m, True))


def pohon_cerita(c):
    """A tree the story built from balls: real bark, and a crown of leaves where the balls were."""
    r = random.Random(17)
    polos("pohon")
    kulit = kayu(c, "nyata_kulit_kayu", (126, 98, 70), (7, 7, 1.6), 0.95)
    for ob in [o for o in bpy.data.objects if o.name.startswith("pohon") and any(k in o.name for k in (".batang", ".dahan", ".akar"))]:
        ganti(ob, kulit)
    bola2 = [o for o in bpy.data.objects if o.name.startswith("pohon") and ".daun" in o.name]
    if not bola2:
        return
    J = Jala()
    gelap = Bahan(c, "nyata_dalam_tajuk", 1.0)
    gelap.b.inputs["Base Color"].default_value = d.srgb((24, 38, 16))
    gelap = gelap.selesai(kabut=None)
    for ob in bola2:
        p, q0 = ob.matrix_world.translation.copy(), ob.dimensions.x / 2
        for _ in range(330):
            n = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            q = q0 * r.uniform(0.7, 1.12)
            tl = 0.5 + 0.5 * n.z
            col = tuple(a * (0.5 + 0.65 * tl) for a in lin(r.choice(((66, 110, 40), (88, 134, 46), (52, 92, 36), (120, 150, 60))), r, 0.22)) + (1,)
            J.daun((p.x + n.x * q, p.y + n.y * q * 0.9, p.z + n.z * q * 0.68), r.uniform(0, PI2), r.uniform(-0.9, 0.6), r.uniform(0.15, 0.22), r.uniform(0.075, 0.11), col, 0.05)
        ganti(ob, gelap)
        ob.scale = tuple(v * 0.8 for v in ob.scale)
    taruh("nyata_tajuk", J.jadi("nyata_tajuk", c.daun_mat))


def meja_kayu(c):
    polos("meja", "kaki_meja")
    for ob in [o for o in bpy.data.objects if o.name == "meja" or o.name.startswith("kaki_meja")]:
        ganti(ob, kayu(c, "nyata_" + ob.name, warna_asal(ob), (1.2, 8, 8) if ob.name == "meja" else (9, 9, 1.4)))


def angin(c):
    """Wind: grass, rice, palm fronds, leaves and banana leaves sway in a wave that runs across the village, clouds drift.
    Two shape keys a quarter turn apart, blended by sin and cos, give a travelling wave for the price of two."""
    w = PI2 / (2.7 * c.fps)
    sudah = set()

    def goyang(ob, geser, k=0.9):
        me = ob.data
        if me.name in sudah:
            return
        sudah.add(me.name)
        n = len(me.vertices)
        co = [0.0] * (3 * n)
        me.vertices.foreach_get("co", co)
        a, b = co[:], co[:]
        for i in range(n):
            x, y, z = co[3 * i:3 * i + 3]
            gx, gy, gz, kecil = geser(x, y, z)
            if not (gx or gy or gz):
                continue
            f = k * (x + 0.45 * y) + 1.8 * noise.noise((x * 0.5, y * 0.5, 7.0)) + kecil
            sf, cf = math.sin(f), math.cos(f)
            for j, g_ in enumerate((gx, gy, gz)):
                a[3 * i + j] += g_ * cf
                b[3 * i + j] -= g_ * sf
        ob.shape_key_add(name="diam", from_mix=False)
        for nm, arr, fn in (("angin_a", a, "sin"), ("angin_b", b, "cos")):
            kb = ob.shape_key_add(name=nm, from_mix=False)
            kb.data.foreach_set("co", arr)
            kb.slider_min, kb.slider_max = -2.0, 2.0
            dr = kb.driver_add("value").driver
            dr.type = "SCRIPTED"
            dr.expression = f"(1 + 0.35 * sin(frame * {w * 0.27:.5f})) * {fn}(frame * {w:.5f})"

    def rumput_(x, y, z):
        h = max(0.0, z - 0.03)
        return 0.24 * h, 0.08 * h, 0.0, 0.0

    def padi_(x, y, z):
        h = max(0.0, z) ** 1.6
        return 0.16 * h, 0.05 * h, -0.03 * h, 0.0

    def daun_(x, y, z):
        return 0.022, 0.01, 0.02, 9.0 * noise.noise((x * 2.3, y * 2.3, z * 2.3))

    def pisang_(x, y, z):
        h = max(0.0, z - 0.7)
        return 0.05 * h, 0.02 * h, 0.035 * h, 2.0 * noise.noise((x, y, z))
    for ob in list(bpy.data.objects):
        n = ob.name
        if ob.type != "MESH":
            continue
        if n == "nyata_rumput":
            goyang(ob, rumput_)
        elif ob.data.name.startswith("nyata_padi"):
            goyang(ob, padi_)
        elif n.startswith(("nyata_pohon_daun", "nyata_tajuk")):
            goyang(ob, daun_)
        elif n.startswith("nyata_pisang"):
            goyang(ob, pisang_)
        elif n.startswith("nyata_palem_daun"):
            v = ob.data.vertices                     # the crown's heart: the middle of its box
            cx, cy = ((min(q.co[j] for q in v) + max(q.co[j] for q in v)) / 2 for j in (0, 1))

            def palem_(x, y, z, cx=cx, cy=cy):
                q = min(2.0, math.hypot(x - cx, y - cy)) ** 1.5
                return 0.03 + 0.04 * q, 0.015 * q, 0.045 * q, 1.2 * math.atan2(y - cy, x - cx)
            goyang(ob, palem_)
    for mp in getattr(c, "awan", []):                # the sky
        dr = mp.inputs["Location"].driver_add("default_value", 0).driver
        dr.type = "SCRIPTED"
        dr.expression = f"{mp.inputs['Location'].default_value[0]:.3f} + frame * {0.014 / c.fps:.6f}"


def gunung(c):
    buang("bukit")
    for i, (y, puncak, lebar, skala, hijau, kabut) in enumerate(((26, 3.4, 60, 0.16, (70, 104, 58), 0.45), (34, 7.5, 76, 0.09, (70, 104, 88), 0.72))):
        B = Bahan(c, f"nyata_gunung{i}", 1.0)
        n = B.noise(1.6, 8, 0.7)
        B.warna(B.ramp(n, [(0.3, tuple(int(v * 0.55) for v in hijau)), (0.65, hijau)]))
        B.timbul((n, 0.8, 0.5))
        m = B.selesai(kabut=(0.0, 1.0, kabut))

        def tinggi(x, yy, y=y, puncak=puncak, skala=skala, i=i):
            u = max(0.0, 1 - abs(yy - y) / 5.0)
            h = puncak * (0.55 + 0.5 * noise.noise((x * skala, i * 9.1, 0)) + 0.14 * noise.noise((x * skala * 4, yy * 0.3, i)))
            if i == 1:                               # one tall volcano off to the side
                h += 5.2 * max(0.0, 1 - abs(x + 8) / 11.0) ** 1.5 + 2.6 * max(0.0, 1 - abs(x - 13) / 10.0) ** 1.5
            return h * u ** 0.8 - 0.3
        petak(f"nyata_gunung{i}", -lebar / 2, lebar / 2, y - 5, y + 1, 0.5, tinggi, m).visible_shadow = False


def langit(c):
    """A sky that pales towards the horizon, with drifting clouds by day; the night keeps its blue."""
    m = c.sky
    nt = m.node_tree
    B = Bahan.__new__(Bahan)
    B.c, B.m, B.nt, B.b = c, m, nt, nt.nodes["Principled BSDF"]
    geo = B.new("ShaderNodeNewGeometry")
    vm = B.new("ShaderNodeVectorMath", operation="SUBTRACT")
    vm.inputs[1].default_value = (0, 6, 0)
    nt.links.new(geo.outputs["Position"], vm.inputs[0])
    nr = B.new("ShaderNodeVectorMath", operation="NORMALIZE")
    nt.links.new(vm.outputs[0], nr.inputs[0])
    B.pos = nr.outputs[0]
    sep = B.new("ShaderNodeSeparateXYZ")
    nt.links.new(nr.outputs[0], sep.inputs[0])
    z = sep.outputs["Z"]
    biru = B.ramp(z, [(0.0, (222, 236, 244)), (0.14, (160, 206, 240)), (0.5, (60, 132, 216))])
    awan = B.noise(2.6, 9, 0.6, (1, 1, 2.6), (0.3, 0, 0.2))
    tebal = B.noise(6.5, 7, 0.6, (1, 1, 2.4), (2.3, 0, 0))
    c.awan = [n for n in nt.nodes if n.type == "MAPPING"]
    putih = B.ramp(tebal, [(0.3, (206, 216, 230)), (0.6, (255, 255, 255))])
    siang = B.campur(B.ramp(awan, [(0.5, (0, 0, 0)), (0.64, (235, 235, 235))]), biru, putih)
    malam = B.ramp(z, [(0.0, (48, 62, 128)), (0.35, (22, 30, 84))])
    v = B.new("ShaderNodeValue")
    for nama, a in getattr(c, "waktu_hari", None) or [("siang", 1)]:
        v.outputs[0].default_value = 1.0 if nama == "siang" else 0.0
        v.outputs[0].keyframe_insert("default_value", frame=a)
    nt.links.new(B.campur(v.outputs[0], malam, siang), B.b.inputs["Emission Color"])
    c.disc.hide_render = True


def perabot(c):
    """Wooden things people handle keep their outline but get a grain."""
    for ob in bpy.data.objects:
        n = ob.name
        if ob.type != "MESH" or not ob.data.materials:
            continue
        if n.startswith(("tangga.", "tiang")) or (n.startswith(("kotak.", "kos")) and not any(k in n for k in ("dalam", "papan", "tulisan", "atap", "mata"))):
            ob.data.materials[0] = kayu(c, "nyata_" + n, warna_asal(ob), (9, 9, 1.4) if "alas" not in n and "teras" not in n else (1.4, 9, 9))


def cahaya(c):
    """Sunlight with a direction: a warmer, harder sun and less flat light from the front."""
    def kali(data, k):
        ad = data.animation_data
        for fc in (ad.action.fcurves if ad and ad.action else ()):
            if fc.data_path == "energy":
                for kp in fc.keyframe_points:
                    kp.co.y *= k
                    kp.handle_left.y *= k
                    kp.handle_right.y *= k
                fc.update()
        data.energy *= k
    kali(c.fill.data, 0.62)
    kali(c.sun.data, 1.45)
    c.sc.view_settings.exposure = 0.3
    c.sun.data.angle = R(1.6)
    ee = c.sc.eevee
    ee.gtao_distance, ee.gtao_factor = 0.9, 1.5
    ee.use_ssr = False


def perhalus(c):
    if getattr(c, "nyata", False):
        return
    c.nyata = True
    sawah = "petak1" in bpy.data.objects
    bpy.context.view_layer.update()
    t = tanah(c, sawah)
    rumput(c, t, sawah)
    for bagian in ((padi,) if sawah else ()) + (rumah, pohon, pohon_cerita, meja_kayu, pagar, gunung, langit, perabot, cahaya, angin):
        try:
            bagian(c)
        except Exception:                            # one part failing must not cost the picture
            print("GAGAL", bagian.__name__, traceback.format_exc()[-900:], flush=True)
    for nt in [m.node_tree for m in bpy.data.materials if m.node_tree]:       # day and night switch, never fade
        if nt.animation_data and nt.animation_data.action:
            for fc in nt.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
