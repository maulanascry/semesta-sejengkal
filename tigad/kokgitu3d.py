"""Render a 3D "Kok Gitu?" video: someone in the kampung does something that looks plain wrong, everybody is
furious, and it turns out to make sense.

    blender -b --factory-startup -P tigad/kokgitu3d.py -- WAKTU.json OUTDIR W H [FRAMES]

FRAMES: "dari120-480" renders that range (inclusive), "12,300,900" just those stills, empty = everything.

What this format does that the older ones do not:
  * the first frame already shows the odd thing, up close, with no title card, drone shot or name tags;
  * a new picture every 1-3 seconds, cut on the spoken word (Adegan.kata), not on a fraction of the line;
  * the last shot is framed exactly like the first one, so the Short loops without a seam.

Each story has its own module kg_<name>.py with build(c). This file holds what they share: the night rice
village, the villagers, the props people carry, day/night, and the cut helpers.
"""
import importlib
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dunia as d          # noqa: E402
import gerak as g          # noqa: E402
import latar               # noqa: E402
import parodi3d as pd      # noqa: E402
from kenapa3d import Ctx   # noqa: E402

R = math.radians
CERITA = {"burung-hantu": "kg_burunghantu", "nangka-baju": "kg_nangka", "timbangan-kucing": "kg_timbangan",
          "kresek-jeruk": "kg_jeruk"}

NYATA = {"nangka-baju"}                 # stories in the lifelike village (nyata.py)

LOOK = {
    "caping": {"shirt": (240, 128, 40), "pants": (70, 80, 110), "hat": "caping", "woman": False},
    "peci": {"shirt": (70, 130, 220), "pants": (60, 60, 70), "hat": "peci", "woman": False},
    "sanggul": {"shirt": (226, 96, 140), "pants": (120, 70, 60), "hat": "sanggul", "woman": True},
    "kerudung": {"shirt": (120, 190, 110), "pants": (80, 70, 120), "hat": "kerudung", "woman": True},
    # the old farmer: white hair under a black peci, white brows and moustache, spectacles, a plain cream shirt
    "mbah_tani": {"shirt": (238, 224, 190), "pants": (92, 70, 56), "hat": "peci", "woman": False, "tua": True},
    # the neighbourhood head: bald, thick black moustache, khaki safari shirt
    # a mother in a house dress; her son, back from the city; men who gave their shirts away
    "bu_tumi": {"shirt": (244, 170, 60), "pants": (214, 92, 70), "hat": "sanggul", "woman": True},
    "anak": {"shirt": (90, 170, 220), "pants": (60, 70, 110), "hat": "polos", "woman": False},
    "caping_polos": {"shirt": d.SKIN, "pants": (70, 80, 110), "hat": "caping", "woman": False, "tanpa_baju": True},
    "peci_polos": {"shirt": d.SKIN, "pants": (60, 60, 70), "hat": "peci", "woman": False, "tanpa_baju": True},
    "rt_polos": {"shirt": d.SKIN, "pants": (96, 84, 60), "hat": "botak", "woman": False, "tanpa_baju": True},
    "pak_rt": {"shirt": (176, 156, 104), "pants": (96, 84, 60), "hat": "botak", "woman": False},
}

SUASANA = {   # sky colour and glow, sun energy and colour, world colour and strength, front fill
    "malam": dict(sky=(30, 42, 104), sky_s=1.0, sun=1.7, sun_c=(158, 180, 255), bg=(54, 68, 124), bg_s=0.55,
                  fill=620),
    "siang": dict(sky=(118, 190, 250), sky_s=0.95, sun=4.4, sun_c=(255, 236, 205), bg=(176, 200, 226), bg_s=0.6,
                  fill=380),
}


class Adegan(Ctx):
    """Ctx plus cuts on spoken words."""

    def __init__(self, timing, sc):
        super().__init__(timing, sc)
        self.words = timing.get("kata") or []
        self.konst, self.hold, self.orang = set(), {}, {}

    def kata(self, seg, word, ke=1, geser=0.0):
        """The frame where `word` (its ke-th time) starts in line seg."""
        a, b = self.seg(seg)
        want = _bersih(word)
        n = 0
        for w, s, _ in self.words:
            if a - 0.05 <= s < b and _bersih(w) == want:
                n += 1
                if n == ke:
                    return self.F(s + geser)
        raise KeyError(f"kata {word!r} ke-{ke} tidak ada di baris {seg}")

    def awal(self, i):
        """First frame of line i (the very first line starts at frame 1)."""
        return 1 if i == 0 else self.F(self.seg(i)[0])

    def akhir(self, i):
        try:
            return self.awal(i + 1) - 1
        except KeyError:
            return self.last

    def lensa(self, nama, f0, f1, dari, ke, lens=30, fstop=4.5):
        """A cut at f0: the camera glides from (position, look) `dari` to `ke` by frame f1."""
        return self.shot(nama, f0, [(f0, *dari), (max(f0 + 1, f1), *ke)], lens, fstop)


def _bersih(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())


# --- visibility and staging ------------------------------------------------------------------------
def tampil(c, ob, spans):
    """Show ob only inside spans [(first, last), ...]; hard switches, never eased."""
    full = tuple(ob.scale)
    d.key(ob, 0, scale=(0, 0, 0))
    for a, b in spans:
        d.key(ob, a, scale=full)
        d.key(ob, b + 1, scale=(0, 0, 0))
    c.konst.add(ob.name)


def taruh(c, P, f, loc, hadap=0.0, sampai=None):
    """Stand a person at loc (x, y[, z]) facing hadap degrees from frame f on; a hard cut, no gliding."""
    z = loc[2] if len(loc) > 2 else 0.0
    r_ = P["root"]
    if f > 1:
        d.key(r_, f - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
    d.key(r_, f, location=(loc[0], loc[1], z), rotation_euler=(0, 0, R(hadap)))
    if sampai:
        d.key(r_, sampai, location=(loc[0], loc[1], z), rotation_euler=(0, 0, R(hadap)))


JAUH = (0.0, -60.0)      # offstage, behind every camera


def pergi(c, P, f):
    taruh(c, P, f, JAUH)


def lengan(P, arm, keys):
    """Key an arm: [(frame, (rx, ry, rz) in degrees), ...]."""
    for f, r in keys:
        d.key(P[arm], f, rotation_euler=tuple(R(v) for v in r))


def teriak(P, f0, f1, seed=0, arm="arm_r", up=(-150, 0, 0), amp=16):
    """Shouting and shaking a raised arm; the free arm punches the air too."""
    lengan(P, arm, [(f0, up)])
    r = random.Random(seed)
    f, i = f0 + 4 + r.randrange(0, 4), 0
    while f < f1 - 3:
        lengan(P, arm, [(f, (up[0] + (amp if i % 2 else -amp), up[1], up[2]))])
        f += 5
        i += 1
    lengan(P, arm, [(f1, up)])


def marah(c, P, nm, f0, f1):
    g.frown(P, f0 + 3, f1 - 4)
    d.talk(P, f0 + 1, f1 - 2, c.fps, 1.2)
    c.hold.setdefault(nm, []).append((f0, f1))


def senyum(c, P, nm, f0, f1):
    g.happy(P, f0 + 3, f1 - 4)
    c.hold.setdefault(nm, []).append((f0, f1))


def kaget(c, P, nm, f0, f1, arms=True):
    g.surprise(P, f0, f0 + 3, max(f0 + 5, f1 - 5), f1, arms)
    c.hold.setdefault(nm, []).append((f0 - 3, f1 + 3))


# --- the village -------------------------------------------------------------------------------------
def helai(name, titik, warna, r, tinggi, bulir=None):
    """Rice as one mesh: a few thin blades per plant, and a drooping golden head when it is ripe."""
    blades, heads = [], []
    for x, y in titik:
        for _ in range(3):
            h = r.uniform(*tinggi)
            blades.append(((x + r.uniform(-0.07, 0.07), y + r.uniform(-0.07, 0.07), h / 2), (0.022, 0.012, h),
                           r.uniform(-0.17, 0.17), r.uniform(0, 3)))
            if bulir:
                heads.append(((x + r.uniform(-0.1, 0.1), y + r.uniform(-0.1, 0.1), h - 0.02), (0.05, 0.05, 0.2),
                              r.uniform(-0.7, 0.7), r.uniform(0, 3)))
    root = d.empty(name)
    for nm, boxes, col in ((name + ".helai", blades, warna), (name + ".bulir", heads, bulir)):
        if not boxes:
            continue
        bm = bmesh.new()
        for cen, s, miring, rz in boxes:
            m = Matrix.Translation(cen) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(miring, 4, "Y") @ \
                Matrix.Diagonal((s[0], s[1], s[2], 1))
            bmesh.ops.create_cube(bm, size=1.0, matrix=m)
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nm, me)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(d.mat(nm, col, 0.85))
        ob.parent = root
    return root


def desa(c, seed=3, sawah=True, rumah=(3.1, 10.5)):
    """A dirt yard between two rice fields (or, with sawah=False, a lane with houses close by), palms behind, one sky
    for night and day.
    Fields: x from 2.0 to 6 on both sides, y from -0.6 to 7. Yard: |x| < 1.8."""
    r = random.Random(seed)
    d.box("tanah", (60, 60, 0.1), (0, 16, -0.07), (92, 138, 70), bevel=0, line=0, rough=0.95)
    d.box("halaman", (3.9, 16, 0.06), (0, 2.5, -0.03), (176, 138, 96), bevel=0.02, line=0, rough=0.95)
    for s in (-1, 1) if sawah else ():
        d.box(f"petak{s}", (5.4, 8.6, 0.04), (4.75 * s, 3.6, -0.012), (96, 78, 52), bevel=0, line=0, rough=0.9)
        d.box(f"galengan{s}", (0.34, 9.0, 0.16), (1.98 * s, 3.6, 0.03), (120, 148, 66), bevel=0.05, line=0.004,
              rough=0.95)
    for i in range(16):
        d.ball(f"kerikil{i}", r.uniform(0.03, 0.06), (r.uniform(-1.6, 1.6), r.uniform(-1.4, 5), 0.01),
               (150, 128, 104), (1.3, 1, 0.5), line=0.003, seg=8)
    c.padi = {}
    if sawah:
        titik = {s: [(s * (2.35 + i * 0.27) + r.uniform(-0.06, 0.06), -0.5 + j * 0.3 + r.uniform(-0.06, 0.06))
                     for i in range(17) for j in range(26)] for s in (-1, 1)}
        c.padi = {("muda", s): helai(f"padi_muda{s}", titik[s], (86, 158, 74), r, (0.42, 0.66)) for s in (-1, 1)}
        c.padi["panen", -1] = helai("padi_panen", titik[-1], (196, 176, 70), r, (0.62, 0.9), bulir=(244, 196, 60))
        c.padi["rusak", 1] = helai("padi_rusak", titik[1][::3], (150, 128, 84), r, (0.06, 0.2))
    # houses and trees behind the fields
    c.windows, c.lamps = [], []
    pd.HX, pd.HY = rumah
    c.rumah = {k: pd.rumah(f"rumah_{k}", pd.SIDE[k], r, c) for k in ("a", "b")}
    for i, (x, y) in enumerate(((-6.4, 9.0), (6.6, 9.4), (0.2, 12.5), (-1.3, 13.5), (8.6, 12.0), (-8.8, 12.5))):
        latar._palm(f"palem{i}", x, y, h=r.uniform(3.0, 4.2), lean=r.uniform(-0.18, 0.18))
    for i in range(7):
        x = -9 + i * 3.0
        d.ball(f"rimbun{i}", 1.5, (x, 15 + (i % 2), 0.9), (58, 122, 66) if i % 2 else (70, 136, 72), (1.3, 1, 0.9),
               line=0.01, rough=0.9)
    for i, (x, rr) in enumerate(((-13, 8), (0, 6.5), (13, 9))):
        d.ball(f"bukit{i}", rr, (x, 32, -rr * 0.4), (84, 132, 104), (1.5, 0.6, 0.7), line=0, rough=0.95)
    pd.langit(c)
    # Eevee ignores visible_shadow: without this the sky dome keeps the sun and the moonlight out
    for m in bpy.data.materials:
        if m.name.startswith(("langit_p", "matahari_bulat", "bulan_p", "bintang")):
            m.shadow_method = "NONE"


def suasana(c, spans):
    """Day and night: spans [(name, first frame), ...] in order."""
    sky, world = pd._bsdf(c.sky), bpy.context.scene.world.node_tree.nodes["Background"]
    sun = c.sun.data
    c.waktu_hari = list(spans)
    malam, siang = [], []
    for i, (nama, a) in enumerate(spans):
        b = spans[i + 1][1] - 1 if i + 1 < len(spans) else c.last + 2
        S = SUASANA[nama]
        for sock, v in ((sky.inputs["Emission Color"], d.srgb(S["sky"])), (sky.inputs["Emission Strength"], S["sky_s"]),
                        (world.inputs[0], d.srgb(S["bg"])), (world.inputs[1], S["bg_s"])):
            sock.default_value = v
            sock.keyframe_insert("default_value", frame=a)
        sun.energy, sun.color = S["sun"], d.srgb(S["sun_c"])[:3]
        sun.keyframe_insert("energy", frame=a)
        sun.keyframe_insert("color", frame=a)
        c.fill.data.energy = S["fill"]
        c.fill.data.keyframe_insert("energy", frame=a)
        for m in c.windows:
            bs = pd._bsdf(m).inputs["Emission Strength"]
            bs.default_value = 2.4 if nama == "malam" else 0.0
            bs.keyframe_insert("default_value", frame=a)
        for lp in c.lamps:
            lp.data.energy = 70 if nama == "malam" else 0
            lp.data.keyframe_insert("energy", frame=a)
        (malam if nama == "malam" else siang).append((a, b))
    tampil(c, c.stars, malam)
    tampil(c, c.moon, malam)
    tampil(c, c.disc, siang)


# --- people and what they carry ----------------------------------------------------------------------
def orang(c, nm, rupa, fase=0.0):
    P = d.person(nm, LOOK[rupa], (0, 0, 0), 0.0)
    if rupa == "mbah_tani":
        g.recolor(nm + ".rambut", (236, 234, 228), "uban")
    if LOOK[rupa]["hat"] == "polos":                 # short black hair with a fringe
        k = g.wpos(P["skull"])
        d.ball(nm + ".rambut", 0.37, tuple(k + _v(0, 0.05, 0.07)), (30, 24, 22), (1.03, 0.98, 0.94), P["head"], line=0.008)
        for i in range(5):
            d.ball(f"{nm}.poni{i}", 0.085, tuple(k + _v(-0.2 + 0.1 * i, -0.27 + 0.025 * abs(i - 2), 0.235)), (30, 24, 22),
                   (1.0, 0.6, 1.1), P["head"], line=0, seg=16)
    if LOOK[rupa].get("tanpa_baju"):
        for i in range(3):
            bpy.data.objects[f"{nm}.kancing{i}"].hide_render = True
    if rupa in ("pak_rt", "rt_polos"):
        for s in (-1, 1):
            d.ball(f"{nm}.kumis{s}", 0.075, tuple(g.wpos(P["mouth"]) + _v(0.075 * s, -0.03, 0.065)), (34, 26, 24),
                   (1.25, 0.5, 0.42), P["head"], rough=0.9, line=0.005, rot=(0, R(-14 * s), 0))
    d.idle(P, 1, c.last, fase, fps=c.fps)
    c.orang[nm] = P
    return P


def _v(x, y, z):
    from mathutils import Vector
    return Vector((x, y, z))


def tangan(nm, s=1):
    return g.wpos(bpy.data.objects[f"{nm}.tangan{s}"])


def obor(c, nm, spans, s=1):
    """A bamboo torch held along the arm, so a raised arm holds it up."""
    P = c.orang[nm]
    h = tangan(nm, s)
    rt = d.empty(nm + ".obor", tuple(h), P["arm_r" if s > 0 else "arm_l"])
    d.cyl(nm + ".obor.batang", 0.035, 0.62, (h.x, h.y - 0.02, h.z - 0.2), (150, 112, 60), rt, verts=12, line=0.005)
    api = d.empty(nm + ".obor.api", (h.x, h.y - 0.02, h.z - 0.5), rt)       # it flickers as one, from the wick up
    luar, dalam = pd._glow_mat("api_luar", (255, 106, 10), 1.7), pd._glow_mat("api_dalam", (255, 214, 70), 2.2)
    x, y, z = h.x, h.y - 0.02, h.z - 0.6
    for bag, m, ob in (("bola", luar, d.ball(nm + ".api.bola", 0.12, (x, y, z), (255, 150, 40), (1, 1, 1.05), api, line=0, seg=16)),
                       ("lidah", luar, d.cyl(nm + ".api.lidah", 0.113, 0.26, (x, y, z - 0.16), (255, 150, 40), api, rot=(R(180), 0, 0), r2=0.004,
                                             verts=16, line=0)),
                       ("inti1", dalam, d.ball(nm + ".api.inti1", 0.072, (x, y - 0.07, z + 0.01), (255, 240, 170), (0.9, 0.9, 1.3), api, line=0, seg=12)),
                       ("inti2", dalam, d.ball(nm + ".api.inti2", 0.072, (x, y + 0.07, z + 0.01), (255, 240, 170), (0.9, 0.9, 1.3), api, line=0, seg=12))):
        ob.data.materials[0] = m
        m.shadow_method = "NONE"
    full = tuple(api.scale)
    r = random.Random(nm)
    for a, b in spans:
        for f in range(a, b + 1, 3):
            k = r.uniform(0.8, 1.25)
            d.key(api, f, scale=(full[0] * r.uniform(0.9, 1.1), full[1], full[2] * k))
    tampil(c, rt, spans)
    return rt


def palu(c, nm, spans):
    P = c.orang[nm]
    h = tangan(nm)
    rt = d.empty(nm + ".palu", tuple(h), P["arm_r"])
    d.cyl(nm + ".palu.gagang", 0.024, 0.42, (h.x, h.y - 0.14, h.z), (170, 120, 70), rt, rot=(R(90), 0, 0), verts=12,
          line=0.004)
    d.box(nm + ".palu.kepala", (0.09, 0.1, 0.24), (h.x, h.y - 0.34, h.z), (120, 124, 134), rt, bevel=0.015, line=0.005)
    tampil(c, rt, spans)
    return rt


def linggis(c, nm, spans):
    P = c.orang[nm]
    h = tangan(nm)
    rt = d.empty(nm + ".linggis", tuple(h), P["arm_r"])
    d.cyl(nm + ".linggis.batang", 0.026, 0.95, (h.x, h.y - 0.2, h.z), (196, 60, 48), rt, rot=(R(90), 0, 0), verts=12,
          line=0.004)
    d.box(nm + ".linggis.ujung", (0.06, 0.12, 0.16), (h.x, h.y - 0.66, h.z + 0.05), (196, 60, 48), rt, bevel=0.01,
          line=0.004)
    tampil(c, rt, spans)
    return rt


def papan(c, nm, spans):
    """A plank carried in front with both arms."""
    P = c.orang[nm]
    h = tangan(nm)
    rt = d.empty(nm + ".papan", tuple(h), P["chest"])
    c0 = g.wpos(P["chest"])
    for k in range(3):
        d.box(f"{nm}.papan{k}", (0.85, 0.07, 0.17), (c0.x, c0.y - 0.42 - 0.02 * k, c0.z + 0.2 + 0.18 * k),
              ((200, 156, 98), (184, 140, 84), (212, 170, 110))[k], rt, bevel=0.01, line=0.005)
    tampil(c, rt, spans)
    return rt


# --- finishing ---------------------------------------------------------------------------------------
def rapikan(c):
    g.blinks(c, {nm: (P, 17 + 13 * i, 71 + 7 * i) for i, (nm, P) in enumerate(c.orang.items())})
    for ob in bpy.data.objects:
        d.smooth_keys(ob)
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if ob.name in c.konst and ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path == "scale":
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
    # a person's place switches where taruh() put two keys next to each other; everything else may ease
    for P in c.orang.values():
        ad = P["root"].animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    blocks = [m.node_tree for m in bpy.data.materials if m.node_tree] + list(bpy.data.lights) + \
        [bpy.context.scene.world.node_tree]
    for blk in blocks:
        ad = blk.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def build(timing):
    sc = d.reset(fps=timing["fps"])
    c = Adegan(timing, sc)
    importlib.import_module(CERITA[timing["story"]]).build(c)
    rapikan(c)
    if timing["story"] in NYATA:
        import nyata
        nyata.perhalus(c)
    sc.frame_start, sc.frame_end = 1, c.last
    return c


AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def depan(isi, no, out, w, h):
    """A cut-out for a front picture (thumbnail), on a transparent ground. isi: cerita, frame, kamera, lihat, lensa,
    hanya [name prefixes to keep, children included] or adegan true (the whole set), buang [prefixes to drop], geser {name: [dx, dy, dz, turn]}, lampu (energy of a light by the camera)."""
    with open(os.path.join(AKAR, "data", "depan", isi["cerita"] + ".json"), encoding="utf-8") as f:
        c = build(json.load(f))
    sc = c.sc
    sc.timeline_markers.clear()
    sc.frame_set(isi["frame"])
    for nm, (dx, dy, dz, rz) in isi.get("geser", {}).items():
        ob = bpy.data.objects[nm]
        lo, ro = tuple(ob.location), tuple(ob.rotation_euler)
        ob.animation_data_clear()                    # or the render puts it back
        ob.location = (lo[0] + dx, lo[1] + dy, lo[2] + dz)
        ob.rotation_euler = (ro[0], ro[1], ro[2] + math.radians(rz))
    for nm, r_ in isi.get("putar", {}).items():      # absolute turn of one joint, in degrees
        ob = bpy.data.objects[nm]
        ob.animation_data_clear()
        ob.rotation_euler = tuple(R(v) for v in r_)
    for nm, k in isi.get("skala", {}).items():
        ob = bpy.data.objects[nm]
        ob.animation_data_clear()
        ob.scale = tuple(v * k for v in ob.scale)
    for nm, (r1, g1, b1, kuat) in isi.get("nyala", {}).items():     # these glow: a name prefix, a colour, a strength
        m = pd._glow_mat("nyala_" + nm, (r1, g1, b1), kuat)
        for ob in bpy.data.objects:
            if ob.type == "MESH" and ob.name.startswith(nm):
                ob.data.materials.clear()
                ob.data.materials.append(m)
    for (x, y, z), jarak, r_ in isi.get("mata", []):  # two cat eyes glowing in the dark
        for s_ in (-1, 1):
            e = d.ball(f"mata_gelap{s_}", r_, (x + jarak / 2 * s_, y, z), (0, 0, 0), (1.15, 0.4, 0.95), line=0, rot=(0, R(-14 * s_), 0))
            e.data.materials[0] = pd._glow_mat("mata_gelap", (255, 196, 20), 2.6)
            b_ = d.ball(f"mata_celah{s_}", r_ * 0.9, (x + jarak / 2 * s_, y - r_ * 0.3, z), (4, 4, 4), (0.24, 0.4, 0.95), line=0)
            b_.data.materials[0] = d.mat("celah", (3, 3, 3), 1.0, spec=0.0)
    adegan = isi.get("adegan", False)                # True: the whole set stays, only "buang" goes
    hanya, buang = tuple(isi.get("hanya", [""])), tuple(isi.get("buang", ["-"]))
    for ob in list(bpy.data.objects):
        if ob.type in ("LIGHT", "CAMERA", "EMPTY"):
            continue
        q, ada, tolak = ob, False, False
        while q:
            ada, tolak = ada or q.name.startswith(hanya), tolak or q.name.startswith(buang)
            q = q.parent
        if tolak or not (ada or adegan):
            sembunyi = ob.animation_data and any(f.data_path == "hide_render" for f in (ob.animation_data.action.fcurves if ob.animation_data.action else ()))
            if sembunyi:
                ob.animation_data_clear()
            ob.hide_render = True
    if "redup" in isi:                               # the story's own light, turned down
        k = isi["redup"]
        for li in bpy.data.lights:
            li.animation_data_clear()
            li.energy *= k
        nt = sc.world.node_tree
        nt.animation_data_clear()
        nt.nodes["Background"].inputs[1].default_value *= k
        for ob in (c.sky,):
            for m in ([ob] if hasattr(ob, "node_tree") else ob.data.materials):
                m.node_tree.animation_data_clear()
                pd._bsdf(m).inputs["Emission Strength"].default_value *= isi.get("langit", k)
    for jenis, di, ke, energi, warna, ukuran in isi.get("cahaya", []):
        if jenis == "titik":
            d.point(tuple(di), energy=energi, col=tuple(warna), radius=ukuran)
        else:
            d.area(tuple(di), tuple(ke), energy=energi, size=ukuran, col=tuple(warna))
    if isi.get("pijar") and hasattr(sc, "eevee") and hasattr(sc.eevee, "use_bloom"):
        sc.eevee.use_bloom, sc.eevee.bloom_intensity, sc.eevee.bloom_radius = True, isi["pijar"], 6.0
    at, look = Vector(isi["kamera"]), Vector(isi["lihat"])
    cam = bpy.data.cameras.new("depan")
    cam.lens = isi["lensa"]
    ob = bpy.data.objects.new("depan", cam)
    sc.collection.objects.link(ob)
    ob.location = at
    ob.rotation_euler = (look - at).to_track_quat("-Z", "Y").to_euler()
    if isi.get("lampu"):
        d.area((at.x - 0.6, at.y - 0.3, at.z + 0.9), tuple(look), energy=isi["lampu"], size=1.6, col=(255, 248, 236))
    sc.camera = ob
    sc.render.film_transparent = not adegan
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.resolution_x, sc.render.resolution_y = w, h
    os.makedirs(out, exist_ok=True)
    if "diafragma" in isi:                           # a blurred distance, like a real lens
        cam.dof.use_dof, cam.dof.focus_distance, cam.dof.aperture_fstop = True, (look - at).length, isi["diafragma"]
    if isi.get("banding"):
        return banding(c, isi, no, out)
    sc.render.filepath = os.path.join(out, f"{9000 + no:04d}.png")
    bpy.ops.render.render(write_still=True)


def banding(c, isi, no, out):
    """The same picture with the plain village and with the lifelike one (nyata.py), and what each costs in time."""
    import time
    import nyata
    sc = c.sc

    def jepret(nm):
        t, lama = time.time(), []
        for i in range(3):                           # the first one also compiles; the next two show the true cost
            sc.frame_set(isi["frame"] + (i if "geser" not in isi else 0))
            sc.render.filepath = os.path.join(out, nm) if i == 0 else os.path.join("/tmp", f"uji{i}.png")
            bpy.ops.render.render(write_still=True)
            lama.append(round(time.time() - t, 1))
            t = time.time()
        sc.frame_set(isi["frame"])
        return lama
    a = jepret(f"{9000 + no:04d}.png")
    t = time.time()
    nyata.perhalus(c)
    siap = round(time.time() - t, 1)
    if "contoh" in isi:
        sc.eevee.taa_render_samples = isi["contoh"]
    b = jepret(f"{9100 + no:04d}.png")
    print(f"WAKTU sudut {no}: polos {a} | nyata siap {siap} gambar {b}", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    with open(argv[0], encoding="utf-8") as f:
        timing = json.load(f)
    out, w, h = argv[1], int(argv[2]), int(argv[3])
    if len(argv) > 4 and argv[4].startswith("sudut"):
        with open(os.path.join(AKAR, "uji.json"), encoding="utf-8") as f:
            isi = json.load(f)["sudut"][int(argv[4][5:])]
        if isinstance(isi, dict):
            return depan(isi, int(argv[4][5:]), out, w, h)
    c = build(timing)
    sc = c.sc
    sc.render.resolution_x, sc.render.resolution_y = w, h
    os.makedirs(out, exist_ok=True)
    pick = argv[4] if len(argv) > 4 else ""
    if pick.startswith("sudut"):                    # a picture from its own camera: uji.json "sudut" [frame, place, look, lens]
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uji.json"), encoding="utf-8") as f:
            fr, at, look, lens = json.load(f)["sudut"][int(pick[5:])]
        cam = bpy.data.cameras.new("sudut")
        cam.lens = lens
        ob = bpy.data.objects.new("sudut", cam)
        sc.collection.objects.link(ob)
        ob.location = at
        ob.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        sc.timeline_markers.clear()                 # or the story's own cuts take the camera back
        sc.frame_set(fr)
        sc.camera = ob
        sc.render.filepath = os.path.join(out, f"{9000 + int(pick[5:]):04d}.png")
        bpy.ops.render.render(write_still=True)
        return
    if pick and not pick.startswith("dari"):
        for fr in map(int, pick.split(",")):
            sc.frame_set(min(fr, c.last))
            sc.render.filepath = os.path.join(out, f"{fr:04d}.png")
            bpy.ops.render.render(write_still=True)
        return
    if pick:
        a, _, b = pick[4:].partition("-")
        sc.frame_start = int(a)
        if b:
            sc.frame_end = min(int(b), c.last)
    sc.render.filepath = os.path.join(out, "")
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
