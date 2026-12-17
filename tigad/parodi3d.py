"""Render a 3D "Parodi Pulau" video's frames in Blender, timed to the narration.

    blender -b --factory-startup -P tigad/parodi3d.py -- TIMING.json OUTDIR W H [FRAMES]

Unlike "Kenapa Ya?", every parodi story is new (Gemini writes one for each upload), so nothing here is written
for one story. The story itself rides in TIMING.json ("cerita") and one generic choreography plays it:
two neighbours' houses side by side, A on the left and B on the right, the things each beat lists standing in
their yards (one 3D model per emoji, benda3d.py), the weather each beat asks for, and the same eight acts:

    buka    drone shot down onto the two houses, name tags over the neighbours
    a       A walks into the yard and works on the odd idea, proud; B watches over the fence
    b       the same for B's sensible idea; A watches
    ejek    B laughs at his phone (the teasing message is an overlay); A reads it and frowns
    tengah  B shows off, A droops (the camera pans from B's yard to A's)
    twist   a shaken camera, both jump; the camera turns to the yard where it goes wrong
    hasil   the winner hops for joy, the loser droops ("seri": both droop, then shrug)
    mbah    Mbah Wowo on his porch, sage nonsense; outro: he nods, then both neighbours wave

FRAMES is optional: "dari120-480" renders that range (inclusive), "12,300,900" renders just those stills.
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benda3d        # noqa: E402
import dunia as d     # noqa: E402
import gerak as g     # noqa: E402
import latar          # noqa: E402
import pustaka as pk  # noqa: E402
from kenapa3d import Ctx  # noqa: E402

R = math.radians
JENIS = ["buka", "a", "b", "ejek", "tengah", "twist", "hasil"]
SIDE = {"a": -1, "b": 1}
HOME = {"a": (-1.3, 0.1), "b": (1.3, 0.1)}
FACE = {"a": R(18), "b": R(-18)}
FENCE = {"a": (-0.55, 0.85), "b": (0.55, 0.85)}       # where a neighbour leans to watch the other yard
HX, HY, HW, HD, HH = 2.75, 3.6, 2.7, 1.9, 1.9          # house centre |x|, y, width, depth, wall height
# yard slots, x for B's side (A's side mirrors it); small things in front, tall or long things at the back
SMALL = [(2.35, 0.05), (3.1, 0.7), (1.95, 1.0), (3.55, -0.3), (2.75, 1.45), (1.0, 1.25)]
BIG = [(3.45, 1.85), (1.75, 1.95)]
CLUSTER = [(0, 0), (0.34, 0.24), (-0.32, 0.27)]
SCALE = {"🐐": 1.3, "🛞": 1.25, "🏮": 1.15, "🪵": 1.3, "🛶": 0.95, "🛏️": 0.95, "🌴": 0.9, "🪜": 0.9, "🧹": 1.2,
         "☂️": 1.0, "💥": 1.9}

WEATHER = {   # sky colour and glow, sun energy and colour, world colour and strength, front fill, grass colour
    "": dict(sky=(110, 180, 250), sky_s=0.9, sun=4.6, sun_c=(255, 236, 210), bg=(150, 180, 215), bg_s=0.42,
             fill=150, grass=(104, 168, 70)),
    "malam": dict(sky=(16, 22, 58), sky_s=1.0, sun=1.1, sun_c=(150, 170, 255), bg=(30, 40, 82), bg_s=0.34,
                  fill=420, grass=(58, 96, 62)),
    "kemarau": dict(sky=(160, 205, 245), sky_s=0.95, sun=6.0, sun_c=(255, 222, 170), bg=(205, 200, 185),
                    bg_s=0.42, fill=140, grass=(204, 178, 88)),
    "angin": dict(sky=(140, 190, 240), sky_s=0.9, sun=3.8, sun_c=(255, 240, 220), bg=(150, 175, 205), bg_s=0.42,
                  fill=150, grass=(100, 164, 76)),
    "badai": dict(sky=(60, 66, 84), sky_s=1.0, sun=1.8, sun_c=(190, 200, 230), bg=(80, 88, 106), bg_s=0.4,
                  fill=340, grass=(76, 118, 62)),
    "banjir": dict(sky=(118, 134, 152), sky_s=1.05, sun=1.7, sun_c=(220, 228, 240), bg=(110, 125, 142), bg_s=0.42,
                   fill=260, grass=(88, 128, 70)),
}


# --- small builders ----------------------------------------------------------------------------------
def _mesh(name, verts, faces, col, line=0.01, emit=0.0, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    d.finish(ob, d.mat(name, col, 0.7, emit=emit), line=line, subdiv=0, smooth=False)
    if parent:
        d.keep(ob, parent)
    return ob


def _boxes_mesh(name, boxes, mat):
    """Many boxes in one mesh (rain, leaves): boxes = [(centre, (sx, sy, sz), rot_z), ...]."""
    bm = bmesh.new()
    for c, s, rz in boxes:
        m = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((s[0], s[1], s[2], 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    return ob


def _glow_mat(name, col, strength, alpha=1.0):
    """A material lit only by its own glow (keyable: Emission Color / Strength on its Principled BSDF)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = d.srgb(col)
    b.inputs["Emission Strength"].default_value = strength
    for nm in ("Specular IOR Level", "Specular"):
        if nm in b.inputs:
            b.inputs[nm].default_value = 0.0
            break
    if alpha < 1:
        m.blend_method = "BLEND"
        b.inputs["Alpha"].default_value = alpha
    return m


def _bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]


# --- the kampung -------------------------------------------------------------------------------------
def rumah(name, side, r, c):
    """A village house facing the camera: plinth, plank walls, a tiled gable roof, door, two windows."""
    cx, cy = HX * side, HY
    walls = [(232, 214, 176), (206, 226, 214), (240, 206, 180), (214, 210, 236), (246, 230, 160)]
    roofs = [(176, 72, 52), (150, 90, 60), (120, 64, 56), (190, 100, 60)]
    wall, roof = r.choice(walls), r.choice(roofs)
    d.box(name + ".alas", (HW + 0.16, HD + 0.16, 0.22), (cx, cy, 0.11), (150, 140, 130), bevel=0.02)
    body = d.box(name + ".dinding", (HW, HD, HH), (cx, cy, 0.22 + HH / 2), wall, bevel=0.02)
    for i in range(1, 9):                           # plank lines on the front wall
        d.box(f"{name}.papan{i}", (HW, 0.012, 0.018), (cx, cy - HD / 2 - 0.006, 0.22 + i * HH / 9),
              d.lighten(wall, -0.12), bevel=0, line=0)
    for s in (-1, 1):                               # corner posts
        d.box(f"{name}.tiang{s}", (0.12, 0.12, HH + 0.05), (cx + s * HW / 2, cy - HD / 2, 0.22 + HH / 2),
              (120, 84, 56), bevel=0.01)
    a = R(32)
    top = 0.22 + HH
    hr = HD / 2 * math.tan(a)
    # roof slabs run front to back over the ridge: the ridge runs left-right along x
    span = HD / 2 / math.cos(a) + 0.42
    for s, th in ((-1, a), (1, -a)):
        yc = cy + s * (HD / 4 + 0.16)
        zc = top + hr / 2 - 0.1
        sl = d.box(f"{name}.atap{s}", (HW + 0.5, span, 0.1), (cx, yc, zc), roof, bevel=0.02, rot=(th, 0, 0))
        sl.data.materials[0] = d.stripe_mat(f"genteng{name}", roof, d.lighten(roof, -0.2), 9.0, along="Y",
                                            width=0.18)
    d.cyl(name + ".bubungan", 0.07, HW + 0.55, (cx, cy, top + hr - 0.04), d.lighten(roof, -0.25),
          rot=(0, R(90), 0), verts=12)
    # side gable triangles (the house is seen a little from the side)
    for s in (-1, 1):
        x = cx + s * HW / 2
        _mesh(f"{name}.segitiga{s}", [(x, cy - HD / 2, top), (x, cy + HD / 2, top), (x, cy, top + hr)],
              [(0, 1, 2)], wall, line=0.008)
    front = cy - HD / 2 - 0.03
    dx = -0.45 * side                               # the door sits toward the shared fence
    d.box(name + ".pintu", (0.55, 0.06, 1.15), (cx + dx, front, 0.22 + 0.575), (120, 78, 50), bevel=0.02)
    d.box(name + ".kusen", (0.66, 0.04, 1.22), (cx + dx, front + 0.02, 0.22 + 0.6), (90, 60, 40), bevel=0.01)
    d.ball(name + ".gagang", 0.03, (cx + dx + 0.18, front - 0.04, 0.22 + 0.58), (230, 190, 80), line=0.004)
    d.box(name + ".tangga", (0.8, 0.35, 0.12), (cx + dx, front - 0.2, 0.06), (160, 150, 140), bevel=0.02)
    glass = _glow_mat(name + ".kaca", (255, 214, 140), 0.0)
    _bsdf(glass).inputs["Base Color"].default_value = d.srgb((60, 80, 96))
    c.windows.append(glass)
    wx = cx + 0.55 * side
    for k, ox in enumerate((0.0,)):
        w = d.box(f"{name}.jendela{k}", (0.6, 0.05, 0.55), (wx + ox, front - 0.005, 0.22 + 1.15), (60, 80, 96),
                  bevel=0.01, line=0.004)
        w.data.materials[0] = glass
        d.box(f"{name}.bingkai{k}", (0.7, 0.04, 0.64), (wx + ox, front + 0.015, 0.22 + 1.15), (240, 240, 230),
              bevel=0.01)
        d.box(f"{name}.silang{k}", (0.04, 0.07, 0.55), (wx + ox, front - 0.02, 0.22 + 1.15), (240, 240, 230),
              bevel=0, line=0.003)
        for s in (-1, 1):
            d.box(f"{name}.daunjendela{k}{s}", (0.18, 0.04, 0.6), (wx + ox + s * 0.44, front - 0.01, 0.22 + 1.15),
                  d.lighten(roof, 0.1), bevel=0.01)
    # a lamp by the door, lit at night
    lamp = d.point((cx + dx + 0.45 * side, front - 0.35, 1.55), energy=0, col=(255, 190, 110), radius=0.1,
                   name=name + ".lampu")
    c.lamps.append(lamp)
    d.ball(name + ".bohlam", 0.06, (cx + dx + 0.45 * side, front - 0.06, 1.6), (255, 226, 160), line=0.004)
    return body


def kampung(c, seed):
    r = random.Random(seed)
    c.windows, c.lamps = [], []
    ground = d.box("tanah_p", (44, 44, 0.1), (0, 8, -0.05), WEATHER[""]["grass"], bevel=0, line=0, rough=0.95)
    gm = bpy.data.materials.new("rumput_p")
    gm.use_nodes = True
    _bsdf(gm).inputs["Base Color"].default_value = d.srgb(WEATHER[""]["grass"])
    _bsdf(gm).inputs["Roughness"].default_value = 0.95
    ground.data.materials[0] = gm
    c.grass = gm
    tufts = []
    for i in range(240):
        x, y = r.uniform(-6, 6), r.uniform(-2.4, 3.0)
        if abs(x) < 0.12:
            continue
        h = r.uniform(0.05, 0.13)
        tufts.append(((x, y, h / 2), (0.03, 0.03, h), r.uniform(0, 3)))
    tm = d.mat("rumput_tuft", (78, 140, 58), 0.9)
    _boxes_mesh("rumput_p", tufts, tm).visible_shadow = True
    d.box("jalan_p", (40, 1.1, 0.03), (0, -1.55, 0.0), (214, 190, 140), bevel=0, line=0, rough=0.95)
    for i in range(14):
        x = -6 + i * 0.9 + r.uniform(-0.2, 0.2)
        d.ball(f"kerikil{i}", r.uniform(0.04, 0.08), (x, -1.55 + r.uniform(-0.4, 0.4), 0.02), (170, 160, 150),
               (1.3, 1, 0.5), line=0.003, seg=10)
    # the bamboo fence between the two yards
    for i in range(18):
        y = -0.7 + i * 0.18
        d.cyl(f"pagar_p{i}", 0.045, 0.78 + 0.05 * (i % 3), (0, y, 0.4), (196, 170, 96) if i % 2 else (176, 150, 80),
              line=0.004, verts=10)
    for z in (0.25, 0.6):
        d.box(f"palang_p{z}", (0.05, 3.3, 0.05), (0, 0.85, z), (150, 120, 60), bevel=0.01)
    # the two houses
    c.rumah = {k: rumah(f"rumah_{k}", SIDE[k], r, c) for k in ("a", "b")}
    # behind: trees, palms that sway in the wind, the sea and the hills
    c.sway = []
    for i, (x, y) in enumerate(((-6.2, 2.2), (6.0, 1.6), (-4.6, 6.2), (4.6, 6.8), (0.3, 7.6), (-8.5, 7.0),
                                (8.8, 6.0))):
        rt = d.empty(f"palem_akar{i}", (x, y, 0))
        latar._palm(f"palem_p{i}", x, y, h=r.uniform(2.6, 3.4), lean=r.uniform(-0.18, 0.18), parent=rt)
        c.sway.append(rt)
    for i in range(7):
        x = -7 + i * 2.3 + r.uniform(-0.4, 0.4)
        y = r.uniform(8.5, 11)
        rt = d.empty(f"pohon_akar{i}", (x, y, 0))
        d.cyl(f"pohon_p{i}", 0.12, 2.6, (x, y, 1.3), (110, 80, 50), rt, line=0.006, verts=10)
        d.ball(f"rimbun_p{i}", 1.1, (x, y, 3.0), (64, 134, 66) if i % 2 else (78, 148, 72), (1.2, 1.0, 0.9), rt,
               line=0.01, rough=0.9)
        c.sway.append(rt)
    sea = d.box("laut_p", (80, 10, 0.05), (0, 19, 0.02), (60, 140, 190), bevel=0, line=0, rough=0.15)
    _bsdf(sea.data.materials[0]).inputs["Emission Color"].default_value = d.srgb((70, 150, 200))
    _bsdf(sea.data.materials[0]).inputs["Emission Strength"].default_value = 0.25
    d.box("pasir_p", (80, 2.2, 0.04), (0, 13.6, 0.01), (232, 214, 170), bevel=0, line=0)
    for i, (x, rr, col) in enumerate(((-14, 9, (96, 150, 110)), (-2, 7, (110, 160, 120)), (12, 10, (92, 140, 108)))):
        d.ball(f"bukit_p{i}", rr, (x, 33, -rr * 0.35), col, (1.4, 0.6, 0.7), line=0, rough=0.95)


def langit(c):
    """The sky dome, sun disc, moon and stars, keyed by the weather later."""
    sm = _glow_mat("langit_p", WEATHER[""]["sky"], WEATHER[""]["sky_s"])
    sky = d.ball("langit_p", 42, (0, 6, 0), (0, 0, 0), line=0, seg=40)
    sky.data.materials[0] = sm
    sm.use_backface_culling = False
    sky.visible_shadow = False
    c.sky = sm
    c.sun = d.sun(rot=(52, 0, -28), energy=WEATHER[""]["sun"], col=WEATHER[""]["sun_c"])
    c.fill = d.area((0, -8, 6), (0, 1.2, 1.0), energy=WEATHER[""]["fill"], size=8, col=(225, 232, 255))
    disc = d.ball("matahari_bulat", 1.3, (-11, 34, 17), (255, 240, 200), line=0, seg=24)
    disc.data.materials[0] = _glow_mat("matahari_bulat", (255, 200, 90), 2.6)
    disc.visible_shadow = False
    c.disc = disc
    moon = d.ball("bulan_p", 1.5, (10, 34, 15), (240, 240, 255), line=0, seg=24)
    moon.data.materials[0] = _glow_mat("bulan_p", (236, 240, 255), 3.0)
    moon.visible_shadow = False
    c.moon = moon
    r = random.Random(4)
    stars = []
    for i in range(110):
        a, e = r.uniform(-1.2, 1.2), r.uniform(0.18, 1.1)
        p = (math.sin(a) * 38 * math.cos(e), 6 + math.cos(a) * 38 * math.cos(e), 38 * math.sin(e))
        s = r.uniform(0.06, 0.14)
        stars.append((p, (s, s, s), 0))
    c.stars = _boxes_mesh("bintang_p", stars, _glow_mat("bintang_p", (255, 255, 240), 6.0))


def cuaca_fx(c):
    """Rain, flying leaves and dust, lightning, flood water and dry cracks: built once, shown per beat."""
    r = random.Random(7)
    # rain: two stacked tiles of streaks that fall one tile height per cycle
    drops = []
    for tile in (0, 1):
        for i in range(520):
            drops.append(((r.uniform(-7, 7), r.uniform(-3.5, 7), r.uniform(0, 7) + tile * 7), (0.012, 0.012, 0.32),
                          0))
    c.rain_root = d.empty("hujan_akar", (0, 0, 0))
    rain = _boxes_mesh("hujan_p", drops, _glow_mat("hujan_p", (200, 215, 240), 1.2, alpha=0.55))
    rain.parent = c.rain_root
    rain.rotation_euler = (0, R(-8), 0)
    c.rain = rain
    # wind: leaves and white streaks blown left to right in two tiles
    leaves, dust = [], []
    for tile in (0, 1):
        for i in range(70):
            leaves.append(((r.uniform(-7, 7) + tile * 14, r.uniform(-1.5, 6), r.uniform(0.3, 3.8)),
                           (0.16, 0.09, 0.015), r.uniform(0, 3)))
        for i in range(14):
            dust.append(((r.uniform(-7, 7) + tile * 14, r.uniform(2.5, 8), r.uniform(1.2, 4.0)),
                         (0.45, 0.01, 0.01), 0))
    c.wind_root = d.empty("angin_akar", (0, 0, 0))
    lv = _boxes_mesh("daun_terbang", leaves, d.mat("daun_terbang", (120, 176, 70), 0.7))
    lv.parent = c.wind_root
    ds = _boxes_mesh("garis_angin", dust, _glow_mat("garis_angin", (255, 255, 255), 0.6, alpha=0.25))
    ds.parent = c.wind_root
    c.leaves, c.dust = lv, ds
    # lightning bolt high in the sky
    pts, x, z = [], -4.0, 16.0
    bolt = []
    while z > 7:
        nx, nz = x + r.uniform(-0.9, 0.9), z - r.uniform(0.9, 1.6)
        mx, mz = (x + nx) / 2, (z + nz) / 2
        ln = math.hypot(nx - x, nz - z)
        bolt.append(((mx, 24, mz), (0.12, 0.12, ln), -math.atan2(nx - x, z - nz)))
        x, z = nx, nz
    bm = bmesh.new()
    for cen, s, a in bolt:
        m = Matrix.Translation(cen) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Diagonal((s[0], s[1], s[2], 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    me = bpy.data.meshes.new("petir_p")
    bm.to_mesh(me)
    bm.free()
    c.bolt = bpy.data.objects.new("petir_p", me)
    bpy.context.collection.objects.link(c.bolt)
    c.bolt.data.materials.append(_glow_mat("petir_p", (230, 236, 255), 14.0))
    c.bolt.visible_shadow = False
    # flood water
    wm = d.mat("air_banjir", (88, 130, 150), 0.05, emit=0.12)
    wm.blend_method = "BLEND"
    _bsdf(wm).inputs["Alpha"].default_value = 0.78
    c.water = d.box("air_banjir", (30, 16, 0.04), (0, 4, 0), (88, 130, 150), bevel=0, line=0)
    c.water.data.materials[0] = wm
    c.water.location = (0, 0, -0.4)
    # dry cracks in both yards
    cracks = []
    for i in range(46):
        x, y = r.uniform(-4.3, 4.3), r.uniform(-1.0, 2.3)
        if abs(x) < 0.3:
            continue
        cracks.append(((x, y, 0.004), (r.uniform(0.25, 0.6), 0.025, 0.006), r.uniform(0, 3.1)))
    c.cracks = _boxes_mesh("retak_p", cracks, d.mat("retak_p", (96, 72, 46), 0.95))


# --- timing helpers ----------------------------------------------------------------------------------
def spans(c):
    """First frame of each beat (0-6), the porch, the outro and the cut back to the kampung in the outro."""
    b = [1] + [c.F(c.seg(i)[0]) for i in range(1, 7)]
    c.B = b + [c.F(c.seg("mbah")[0]), c.F(c.seg("outro")[0])]
    c.OK = c.at("outro", 0.46)
    c.END = c.last


def beat_end(c, i):
    return c.B[i + 1] - 1


def toggle(c, ob, on):
    """Show ob only inside the frame spans in on: [(first, last), ...]; switches, never eases."""
    full = tuple(ob.scale)
    d.key(ob, 1, scale=(0, 0, 0))
    for a, b in on:
        d.key(ob, a, scale=full)
        d.key(ob, b + 1, scale=(0, 0, 0))
    c.const.add(ob.name)


def weather_spans(c, st):
    """[(state, first frame, last frame)] over the whole video: beats, then clear day for Mbah and the outro."""
    out = []
    for i in range(7):
        out.append((st["beats"][i]["cuaca"], c.B[i], beat_end(c, i)))
    out.append(("", c.B[7], c.OK - 1))
    last = st["beats"][6]["cuaca"]
    out.append((last if last in ("", "malam", "kemarau", "angin") else "", c.OK, c.END))
    return out


def merge(fr):
    """Frame spans that touch become one."""
    out = []
    for a, b in sorted(fr):
        if out and a <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def key_weather(c, st):
    ws = weather_spans(c, st)
    c.wspans = ws
    sky = _bsdf(c.sky)
    world = bpy.context.scene.world.node_tree.nodes["Background"]
    sun = c.sun.data
    grass = _bsdf(c.grass)
    disc = _bsdf(c.disc.data.materials[0])
    r = random.Random(11)

    def put(f, W, flash=False):
        sky.inputs["Emission Color"].default_value = d.srgb((215, 222, 255) if flash else W["sky"])
        sky.inputs["Emission Strength"].default_value = W["sky_s"] * (2.2 if flash else 1)
        sky.inputs["Emission Color"].keyframe_insert("default_value", frame=f)
        sky.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        sun.energy = 7.5 if flash else W["sun"]
        sun.color = d.srgb((220, 230, 255) if flash else W["sun_c"])[:3]
        sun.keyframe_insert("energy", frame=f)
        sun.keyframe_insert("color", frame=f)
        world.inputs[0].default_value = d.srgb(W["bg"])
        world.inputs[1].default_value = W["bg_s"]
        world.inputs[0].keyframe_insert("default_value", frame=f)
        world.inputs[1].keyframe_insert("default_value", frame=f)
        c.fill.data.energy = W["fill"]
        c.fill.data.keyframe_insert("energy", frame=f)
        grass.inputs["Base Color"].default_value = d.srgb(W["grass"])
        grass.inputs["Base Color"].keyframe_insert("default_value", frame=f)

    for state, a, b in ws:
        W = WEATHER[state]
        put(a, W)
        if state == "badai":                        # lightning: a flash every couple of seconds
            f = a + 10 + r.randrange(0, 20)
            while f + 4 < b:
                put(f, W, True)
                put(f + 3, W)
                c.flashes.append((f, f + 2))
                f += 40 + r.randrange(0, 30)
        night = state == "malam"
        for m in c.windows:
            bs = _bsdf(m)
            bs.inputs["Emission Strength"].default_value = 2.6 if night else 0.0
            bs.inputs["Emission Strength"].keyframe_insert("default_value", frame=a)
        for lp in c.lamps:
            lp.data.energy = 60 if night else 0
            lp.data.keyframe_insert("energy", frame=a)
        disc.inputs["Emission Strength"].default_value = 4.0 if state == "kemarau" else 2.6
        disc.inputs["Emission Strength"].keyframe_insert("default_value", frame=a)
    # objects that only show in some weather
    by = lambda names: merge([(a, b) for s, a, b in ws if s in names])
    toggle(c, c.stars, by(("malam",)))
    toggle(c, c.moon, by(("malam",)))
    toggle(c, c.disc, by(("", "kemarau", "angin")))
    toggle(c, c.rain_root, by(("badai", "banjir")))
    toggle(c, c.wind_root, by(("angin", "badai")))
    toggle(c, c.cracks, by(("kemarau",)))
    toggle(c, c.bolt, c.flashes)
    # the rain falls one tile per 9 frames, the wind blows one tile per 70 frames (cycled in after_smooth)
    d.key(c.rain, 0, location=(0, 0, 0))
    d.key(c.rain, 9, location=(0, 0, -7))
    d.key(c.leaves, 0, location=(-14, 0, 0))
    d.key(c.leaves, 70, location=(0, 0, 0))
    d.key(c.dust, 0, location=(-14, 0, 0))
    d.key(c.dust, 26, location=(0, 0, 0))
    c.cycle |= {c.rain.name, c.leaves.name, c.dust.name}
    # flood water rises during a banjir span, and is gone otherwise
    wz = c.water
    d.key(wz, 1, location=(0, 0, -0.4))
    for state, a, b in ws:
        if state == "banjir":
            prev = next((s for s, a2, b2 in ws if b2 == a - 1), "")
            d.key(wz, a, location=(0, 0, 0.3 if prev == "banjir" else -0.05))
            d.key(wz, min(b, a + 60), location=(0, 0, 0.3))
            d.key(wz, b, location=(0, 0, 0.32))
            d.key(wz, b + 1, location=(0, 0, -0.4))
    # palms and trees sway in wind and storm
    for k, rt in enumerate(c.sway):
        d.key(rt, 1, rotation_euler=(0, 0, 0))
        for state, a, b in ws:
            amp = {"angin": 5, "badai": 9}.get(state)
            if not amp:
                d.key(rt, a, rotation_euler=(0, 0, 0))
                continue
            f, i = a, k % 2
            while f <= b:
                d.key(rt, f, rotation_euler=(R(amp * 0.3 * (1 if i % 2 else -1)), R(amp * (1 if i % 2 else 0.2)), 0))
                f += 12 + k % 3
                i += 1
            d.key(rt, b, rotation_euler=(0, 0, 0))


# --- the things in the yards -------------------------------------------------------------------------
def parse(lst):
    out = []
    for p in lst or []:
        ch, _, n = str(p).partition("*")
        out.append((ch, max(1, min(3, int(n))) if n.isdigit() else 1))
    return out


def props(c, st):
    """Each yard's things per beat: what stays from one beat to the next stays put, new things pop in."""
    states = [st["beats"][i] for i in range(7)]
    c.slots = {"a": {}, "b": {}}
    c.first_spot = {}
    for side, keyname in (("a", "kiri"), ("b", "kanan")):
        sg = SIDE[side]
        live = {}                                   # ch -> (slot, [copies], n shown)
        free_s, free_b = list(range(len(SMALL))), list(range(len(BIG)))
        shown = {}                                  # copy name -> [frame spans]
        built = {}
        for i in range(8):
            want = dict(parse(states[min(i, 6)][keyname]))
            a = c.B[i] if i < 7 else c.B[7]
            b = beat_end(c, i) if i < 6 else c.END
            if i == 7:
                break
            for ch in list(live):
                if ch not in want:                  # gone: free its slot
                    big, k = live.pop(ch)
                    (free_b if big else free_s).append(k)
            for ch, n in want.items():
                if ch not in live:
                    big = ch in benda3d.BESAR
                    pool = free_b if big else free_s
                    if not pool:
                        pool = free_s if big else free_b
                        big = not big
                    if not pool:
                        continue
                    pool.sort()
                    live[ch] = (big, pool.pop(0))
                big, k = live[ch]
                sx, sy = (BIG if big else SMALL)[k]
                x0, y0 = sx * sg, sy
                if (side, i) not in c.first_spot:
                    c.first_spot[(side, i)] = (x0, y0)
                for j in range(n):
                    nm = f"{side}.{ch}.{k}.{j}"
                    if nm not in built:
                        ox, oy = CLUSTER[j]
                        s = SCALE.get(ch, 1.0 if big else 1.75)
                        if big:
                            ox, oy = ox * 2.2, oy * 1.2
                        rt = benda3d.buat(ch, "bd_" + nm)
                        rt.location = (x0 + ox * s * sg, y0 + oy * s, 0)
                        rt.rotation_euler = (0, 0, R(random.Random(nm).uniform(-25, 25)) + (0 if sg < 0 else 0))
                        rt.scale = (s, s, s)
                        built[nm] = (rt, ch)
                    shown.setdefault(nm, []).append((a, b))
            c.slots[side][i] = {ch: live[ch] for ch in want if ch in live}
        for nm, (rt, ch) in built.items():
            sp = merge(shown[nm])
            full = tuple(rt.scale)
            d.key(rt, 1, scale=(0, 0, 0))
            for a, b in sp:
                if a > 1:
                    d.key(rt, a - 1, scale=(0, 0, 0))
                    d.key(rt, a + 4, scale=tuple(v * 1.18 for v in full))
                    d.key(rt, a + 8, scale=full)
                else:
                    d.key(rt, a, scale=full)
                d.key(rt, b, scale=full)
                d.key(rt, b + 1, scale=(0, 0, 0))
            if ch in benda3d.HEWAN:                 # animals hop now and then
                z0 = rt.location.z
                f = 3 + hash(nm) % 9
                while f < c.END:
                    rt.location.z = z0
                    rt.keyframe_insert("location", index=2, frame=f)
                    rt.location.z = z0 + 0.09
                    rt.keyframe_insert("location", index=2, frame=f + 4)
                    rt.location.z = z0
                    rt.keyframe_insert("location", index=2, frame=f + 8)
                    f += 22 + hash(nm + str(f)) % 14
            if ch == "💥":                          # bursts spin and pulse
                f = 1
                while f < c.END:
                    rt.rotation_euler.z += R(40)
                    rt.keyframe_insert("rotation_euler", index=2, frame=f)
                    f += 6


def spot(c, side, i):
    """Where a neighbour stands to work in beat i: beside the first thing in his yard that beat, on the fence
    side, so he works side-on to the camera and his face shows."""
    p = c.first_spot.get((side, i))
    if not p:
        return HOME[side]
    sg = SIDE[side]
    x = p[0] - 0.75 * sg
    if abs(x) < 0.65:
        x = 0.65 * sg
    return (x, min(2.15, p[1] + 0.45))


# --- people ------------------------------------------------------------------------------------------
def place(P, f, loc, ang):
    r_ = P["root"]
    d.key(r_, f - 1, location=tuple(r_.location), rotation_euler=tuple(r_.rotation_euler))
    d.key(r_, f, location=(loc[0], loc[1], 0), rotation_euler=(0, 0, ang))


def kerja(P, f0, f1):
    """Working the yard: bend down and swing both arms, over and over (digging, planting, lining up)."""
    ch = P["chest"]
    g.calm(ch, f0 - 1, f1 + 8)
    f = f0
    while f + 12 <= f1:
        d.key(ch, f, rotation_euler=(R(6), 0, 0))
        d.key(ch, f + 6, rotation_euler=(R(30), 0, 0))
        for k in ("arm_l", "arm_r"):
            d.key(P[k], f, rotation_euler=(R(-105), 0, 0))
            d.key(P[k], f + 6, rotation_euler=(R(-30), 0, 0))
        f += 12
    d.key(ch, f1 + 6, rotation_euler=(0, 0, 0))
    for k in ("arm_l", "arm_r"):
        d.key(P[k], f1 + 6, rotation_euler=(0, 0, 0))


def laugh(c, P, nm, f0, f1):
    """Holding the phone up and laughing: closed eyes, wide grin, shoulders bouncing."""
    g.happy(P, f0, f1)
    c.hold[nm].append((f0, f1 + 6))
    ch = P["chest"]
    g.calm(ch, f0 - 1, f1 + 6)
    f, i = f0, 0
    while f < f1:
        d.key(ch, f, rotation_euler=(R(-7 if i % 2 else 3), 0, R(2 if i % 2 else -2)))
        f += 4
        i += 1
    d.key(ch, f1 + 5, rotation_euler=(0, 0, 0))
    m = P["mouth"]
    d.key(m, f1, scale=(1.7, 1, 1.6))
    d.key(m, f1 + 5, scale=(1, 1, 1))


def hop(c, P, nm, f0, f1):
    """Jumping for joy with both arms up."""
    r_ = P["root"]
    z0 = 0.0
    loc = tuple(r_.location)
    f = f0
    while f + 10 <= f1:
        d.key(r_, f, location=(loc[0], loc[1], z0))
        d.key(r_, f + 5, location=(loc[0], loc[1], z0 + 0.28))
        d.key(r_, f + 10, location=(loc[0], loc[1], z0))
        f += 10
    for s, k in ((-1, "arm_l"), (1, "arm_r")):
        d.key(P[k], f0, rotation_euler=(0, 0, 0))
        d.key(P[k], f0 + 4, rotation_euler=(R(-20), R(-150 * s), 0))
        d.key(P[k], f1, rotation_euler=(R(-20), R(-150 * s), 0))
        d.key(P[k], f1 + 6, rotation_euler=(0, 0, 0))
    g.happy(P, f0, f1)
    c.hold[nm].append((f0, f1 + 6))


def say_hi(c, P, nm, f0, f1, arm="arm_r"):
    """A short wave to the camera."""
    a = P[arm]
    s = 1 if arm == "arm_r" else -1
    d.key(a, f0, rotation_euler=(0, 0, 0))
    f, i = f0 + 5, 0
    while f < f1:
        d.key(a, f, rotation_euler=(R(-15), R((-150 if i % 2 else -125) * s), 0))
        f += 6
        i += 1
    d.key(a, f1 + 5, rotation_euler=(0, 0, 0))


def phone(c, P, nm):
    """A phone in the right hand; hidden until keyed in."""
    bpy.context.view_layer.update()
    hand = g.wpos(bpy.data.objects[f"{nm}.tangan1"])
    root = d.empty(nm + ".hp", (hand.x, hand.y - 0.06, hand.z - 0.02), P["arm_r"])
    d.box(nm + ".hp.badan", (0.11, 0.025, 0.2), (hand.x, hand.y - 0.06, hand.z - 0.04), (40, 40, 48), root,
          bevel=0.01, line=0.004)
    scr = d.box(nm + ".hp.layar", (0.09, 0.01, 0.16), (hand.x, hand.y - 0.075, hand.z - 0.04), (120, 220, 200),
                root, bevel=0.0, line=0)
    scr.data.materials[0] = _glow_mat(nm + ".hp.layar", (150, 230, 210), 1.6)
    return root


def hold_phone(P, ph, f0, f1):
    a = P["arm_r"]
    d.key(a, f0 - 1, rotation_euler=(0, 0, 0))
    d.key(a, f0 + 4, rotation_euler=(R(-118), 0, R(22)))
    d.key(a, f1, rotation_euler=(R(-118), 0, R(22)))
    d.key(a, f1 + 5, rotation_euler=(0, 0, 0))
    full = (1, 1, 1)
    d.key(ph, 1, scale=(0, 0, 0))
    d.key(ph, f0 - 1, scale=(0, 0, 0))
    d.key(ph, f0 + 3, scale=full)
    d.key(ph, f1 + 2, scale=full)
    d.key(ph, f1 + 4, scale=(0, 0, 0))


# --- the eight acts ----------------------------------------------------------------------------------
def choreo(c, st):
    A, B = c.P["a"], c.P["b"]
    nm = {"a": "Ta", "b": "Tb"}
    menang = st.get("menang") if st.get("menang") in ("a", "b", "seri") else "a"
    kalah = {"a": "b", "b": "a", "seri": "b"}[menang]
    F = lambda i, u: c.at(i, u)
    for k in ("a", "b"):
        place(c.P[k], 2, HOME[k], FACE[k])
    # 0 buka: the drone comes down onto the two houses; name tags
    f0, f1 = c.B[0], beat_end(c, 0)
    cam0 = (0.0, -7.0, 2.4)
    c.shot("buka", f0, [(f0, (0.4, -13.5, 7.5), (0.0, 2.2, 1.4)), (F(0, 0.55), (0.1, -8.4, 3.0), (0.0, 1.2, 1.15)),
                        (f1, cam0, (0.0, 1.0, 1.1))], 24, 5.6)
    for k in ("a", "b"):
        x, y = HOME[k]
        col = d.lighten(d.LOOK[st[k]["rupa"]]["shirt"], 0.15)
        pk.pop_text(f"label_{k}", st[k]["nama"], (x, y, 2.55), 0.3, col, F(0, 0.22 if k == "a" else 0.34), f1 - 2,
                    cam=cam0, emit=0.9, edge=(25, 22, 30))
    say_hi(c, A, nm["a"], F(0, 0.24), F(0, 0.48), "arm_l")
    say_hi(c, B, nm["b"], F(0, 0.36), F(0, 0.6))
    # 1 a / 2 b: one works in the yard, the other watches over the fence
    for i, who, other in ((1, "a", "b"), (2, "b", "a")):
        P, O = c.P[who], c.P[other]
        sg = SIDE[who]
        f0, f1 = c.B[i], beat_end(c, i)
        sp = spot(c, who, i)
        place(P, f0, HOME[who], FACE[who])
        fence = FENCE[other]
        place(O, f0, fence, g.heading(sp[0] - fence[0], sp[1] - fence[1]))
        w0, w1 = F(i, 0.03), F(i, 0.2)
        if math.dist(sp, HOME[who]) > 0.2:
            g.walk(P, w0, w1, HOME[who], sp)
        p = c.first_spot.get((who, i))
        look = g.heading(p[0] - sp[0], p[1] - sp[1]) if p else FACE[who]
        g.turn(P, w1 + 1, w1 + 6, look)
        kerja(P, w1 + 6, F(i, 0.62))
        g.turn(P, F(i, 0.64), F(i, 0.7), R(-8 * sg))
        g.proud(P, F(i, 0.7), F(i, 0.97))
        c.hold[nm[who]].append((F(i, 0.7), F(i, 0.97) + 6))
        if i == 1:
            g.shrug(O, F(i, 0.4), F(i, 0.75))
        else:
            g.shake_head(O, F(i, 0.4), F(i, 0.72))
            g.frown(O, F(i, 0.38), F(i, 0.75))
        q = (fence[0], fence[1], 2.5)
        cam = (sp[0] + 0.7 * sg, sp[1] - 3.3, 1.85)
        pk.pop_text(f"tanya{i}", "?", q, 0.42, (255, 214, 40), F(i, 0.42), F(i, 0.8), cam=cam, emit=0.9,
                    edge=(25, 22, 30))
        look0 = ((sp[0] + fence[0]) / 2 + 0.3 * sg, sp[1] + 0.6, 0.95)
        c.shot(f"babak{i}", f0, [(f0, (sp[0] + 0.2 * sg, sp[1] - 4.6, 2.3), look0),
                                 (F(i, 0.6), cam, (sp[0] + 0.4 * sg, sp[1] + 0.3, 0.95)),
                                 (f1, (sp[0] + 0.3 * sg, sp[1] - 2.9, 1.7), (sp[0], sp[1] + 0.1, 1.3))], 30, 3.2)
    # 3 ejek: B laughs at his phone, then A reads it
    i = 3
    f0, f1 = c.B[i], beat_end(c, i)
    for k in ("a", "b"):
        place(c.P[k], f0, HOME[k], FACE[k] * 0.4)
    hold_phone(B, c.hp["b"], f0 + 2, F(i, 0.55))
    laugh(c, B, nm["b"], F(i, 0.06), F(i, 0.52))
    hold_phone(A, c.hp["a"], F(i, 0.5), f1 - 2)
    g.frown(A, F(i, 0.62), f1 - 2)
    g.shake_head(A, F(i, 0.7), f1 - 4)
    hb, ha = (HOME["b"][0], HOME["b"][1], 1.7), (HOME["a"][0], HOME["a"][1], 1.7)
    c.shot("ejek_b", f0, [(f0, (HOME["b"][0] - 0.5, -2.6, 1.85), hb), (F(i, 0.5), (HOME["b"][0] - 0.35, -2.2, 1.8), hb)],
           34, 2.8)
    c.shot("ejek_a", F(i, 0.5), [(F(i, 0.5), (HOME["a"][0] + 0.5, -2.6, 1.85), ha),
                                 (f1, (HOME["a"][0] + 0.35, -2.15, 1.8), ha)], 34, 2.8)
    # 4 tengah: B shows off, A droops; the camera slides from B's yard to A's
    i = 4
    f0, f1 = c.B[i], beat_end(c, i)
    win_mid, lose_mid = "b", "a"
    for k in ("a", "b"):
        place(c.P[k], f0, HOME[k], FACE[k])
    g.proud(c.P[win_mid], F(i, 0.05), F(i, 0.55))
    c.hold[nm[win_mid]].append((F(i, 0.05), F(i, 0.55) + 6))
    g.slump(c.P[lose_mid], F(i, 0.5), f1 - 4)
    c.shot("tengah", f0, [(f0, (2.6, -4.9, 2.0), (1.6, 1.0, 1.0)), (F(i, 0.45), (1.6, -5.2, 2.0), (1.0, 0.9, 1.0)),
                          (f1, (-2.0, -4.6, 1.85), (-1.4, 0.7, 1.05))], 28, 3.5)
    # 5 twist: a shaken camera, both jump, then the camera turns to the yard where it goes wrong
    i = 5
    f0, f1 = c.B[i], beat_end(c, i)
    for k in ("a", "b"):
        place(c.P[k], f0, HOME[k], FACE[k] * 0.5)
        g.surprise(c.P[k], F(i, 0.06), F(i, 0.1), F(i, 0.42), F(i, 0.5))
        c.hold[nm[k]].append((F(i, 0.06), F(i, 0.5)))
    fx = HX * SIDE[kalah] * 0.75
    for k in ("a", "b"):
        g.turn(c.P[k], F(i, 0.45), F(i, 0.52), g.heading(fx - HOME[k][0], 1.2 - HOME[k][1]))
    pk.pop_text("seru_a", "!!", (HOME["a"][0] + 0.25, HOME["a"][1], 2.3), 0.36, (255, 90, 80), F(i, 0.08), F(i, 0.45),
                cam=(0, -5, 1.9), emit=0.9, edge=(25, 22, 30))
    pk.pop_text("seru_b", "!!", (HOME["b"][0] - 0.25, HOME["b"][1], 2.3), 0.36, (255, 90, 80), F(i, 0.1), F(i, 0.45),
                cam=(0, -5, 1.9), emit=0.9, edge=(25, 22, 30))
    tw = c.shot("twist", f0, [(f0, (0.0, -5.6, 2.0), (0.0, 0.8, 1.35)), (F(i, 0.45), (0.0, -4.4, 1.8), (0.0, 0.6, 1.4)),
                              (F(i, 0.55), (fx * 0.55, -4.2, 2.2), (fx, 1.2, 0.7)),
                              (f1, (fx * 0.75, -3.5, 2.0), (fx, 1.3, 0.7))], 28, 4.0)
    rr = random.Random(5)
    for f in range(f0 + 1, F(i, 0.4), 2):          # camera shake
        p = tw.location.copy()
        d.key(tw, f, location=(p.x + rr.uniform(-0.06, 0.06), p.y, p.z + rr.uniform(-0.05, 0.05)))
    for k, (ch, (big, slot)) in enumerate(c.slots[kalah].get(5, {}).items()):
        sx, sy = (BIG if big else SMALL)[slot]
        pk.puff(f"asap_twist{k}", (sx * SIDE[kalah], sy, 0.3), F(i, 0.52) + k * 3, n=8, s=1.6, seed=k + 3,
                col=(240, 236, 230), rise=0.9)
    # 6 hasil: the winner hops, the loser droops
    i = 6
    f0, f1 = c.B[i], beat_end(c, i)
    for k in ("a", "b"):
        place(c.P[k], f0, (0.7 * SIDE[k], -0.2) if menang == "seri" else HOME[k],
              R(-8 * SIDE[k]) if menang == "seri" else FACE[k])
    if menang == "seri":
        for k in ("a", "b"):
            g.slump(c.P[k], F(i, 0.08), F(i, 0.6))
            g.shrug(c.P[k], F(i, 0.66), F(i, 0.95))
        wx = 0.0
    else:
        hop(c, c.P[menang], nm[menang], F(i, 0.08), F(i, 0.62))
        g.proud(c.P[menang], F(i, 0.66), f1 - 4)
        c.hold[nm[menang]].append((F(i, 0.66), f1 + 2))
        g.slump(c.P[kalah], F(i, 0.1), F(i, 0.6))
        g.scratch_head(c.P[kalah], F(i, 0.64), F(i, 0.95))
        wx = HOME[menang][0]
    near = (0.0, -4.3, 1.85) if menang == "seri" else (wx * 0.8 + 0.4, -3.2, 1.75)
    c.shot("hasil", f0, [(f0, near, (wx, 0.3, 1.25)),
                         (F(i, 0.6), (wx * 0.6, -4.4, 1.95), (wx * 0.7, 0.5, 1.15)),
                         (f1, (0.0, -7.2, 2.6), (0.0, 1.0, 1.15))], 30, 4.5)
    # sweat on hot days
    for state, a, b in c.wspans:
        if state == "kemarau" and b < c.B[7]:
            for k in ("a", "b"):
                g.sweat(c.P[k], nm[k], a + 4, b, seed=a + SIDE[k])
    # mbah and the outro
    g.mbah_part(c, c.mbah)
    g.mbah_outro(c, c.mbah)
    t = c.OK
    for k, x in (("a", -0.55), ("b", 0.55)):
        P = c.P[k]
        place(P, t, (x, -0.35), R(-8 * SIDE[k]))
        say_hi(c, P, nm[k], t + 4, c.END, "arm_l" if k == "a" else "arm_r")
        g.happy(P, t + 4, c.END)
        c.hold[nm[k]].append((t + 4, c.END))
    c.shot("akhir", t, [(t, (0.0, -4.4, 1.9), (0.0, 0.6, 1.4)), (c.END, (0.0, -3.7, 1.75), (0.0, 0.6, 1.45))], 28, 4.0)


# --- build -------------------------------------------------------------------------------------------
def build(timing):
    st = timing["cerita"]
    sc = d.reset(fps=timing["fps"])
    c = Ctx(timing, sc)
    spans(c)
    c.const, c.cycle, c.flashes = set(), set(), []
    seed = sum(map(ord, st["id"]))
    kampung(c, seed)
    langit(c)
    cuaca_fx(c)
    c.beranda = latar.beranda(-30.0)
    c.P = {k: d.person(f"T{k}", d.LOOK[st[k]["rupa"]], (*HOME[k], 0), FACE[k]) for k in ("a", "b")}
    c.mbah = d.person("Mbah", d.LOOK["mbah"], (c.beranda[0], 0.88, 0.4))
    c.hp = {k: phone(c, c.P[k], f"T{k}") for k in ("a", "b")}
    for P, ph in ((c.P["a"], 0.0), (c.P["b"], 1.7), (c.mbah, 0.9)):
        d.idle(P, 1, c.last, ph, fps=c.fps)
    c.hold = {"Ta": [], "Tb": []}
    props(c, st)
    key_weather(c, st)
    choreo(c, st)
    g.blinks(c, {"Ta": (c.P["a"], 19, 83), "Tb": (c.P["b"], 43, 97)})
    for ob in bpy.data.objects:
        d.smooth_keys(ob)
    after_smooth(c)
    sc.frame_start, sc.frame_end = 1, c.last
    return c


def after_smooth(c):
    g.after_smooth(c)
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if not (ad and ad.action):
            continue
        for fc in ad.action.fcurves:
            if ob.name in c.const and fc.data_path == "scale":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
            elif ob.name in c.cycle and fc.data_path == "location":
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                fc.modifiers.new("CYCLES")
    # material, light and world keys switch at the cuts
    blocks = [m.node_tree for m in bpy.data.materials if m.node_tree] + list(bpy.data.lights) + \
        [bpy.context.scene.world.node_tree]
    for blk in blocks:
        ad = blk.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    with open(argv[0], encoding="utf-8") as f:
        timing = json.load(f)
    out = argv[1]
    w, h = int(argv[2]), int(argv[3])
    c = build(timing)
    sc = c.sc
    sc.render.resolution_x, sc.render.resolution_y = w, h
    os.makedirs(out, exist_ok=True)
    pick = argv[4] if len(argv) > 4 else ""
    if pick.startswith("dari"):
        a, _, b = pick[4:].partition("-")
        sc.frame_start = int(a)
        if b:
            sc.frame_end = min(int(b), c.last)
        sc.render.filepath = os.path.join(out, "")
        bpy.ops.render.render(animation=True)
    elif pick:
        for fr in map(int, pick.split(",")):
            sc.frame_set(fr)
            sc.render.filepath = os.path.join(out, f"{fr:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = os.path.join(out, "")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
