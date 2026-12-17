"""Building blocks for the 3D Kampung Sawah, made in Blender from code (run inside Blender's Python).

Look: soft clay-toy 3D with thick dark outlines, like a cartoon film. Every shape is a smooth primitive
with an inverted-hull outline; materials are flat-ish Principled colours with a little sheen, lit by a warm
sun and a cool fill, rendered in Eevee with soft shadows, ambient occlusion, bloom and depth of field.

People are built from parts parented to empties, so a scene animates them by rotating joints:
    p = person("Wati", LOOK["warga_d"])  ->  dict with root, hips, chest, head, arm_l, arm_r, eyes, ...
"""
import math

import bpy
from mathutils import Vector

C = bpy.context
D = bpy.data

INK = (0.035, 0.025, 0.03, 1)


def srgb(c):
    """0-255 sRGB colour to linear RGBA for Blender."""
    def f(v):
        v = v / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1)


# --- scene, materials ------------------------------------------------------
def reset(fps=24, w=1080, h=1920):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = C.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.fps = fps
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    ee = sc.eevee
    ee.taa_render_samples = 8
    ee.use_gtao = True
    ee.gtao_distance = 0.6
    ee.gtao_factor = 1.2
    ee.use_bloom = True
    ee.bloom_intensity = 0.04
    ee.bloom_threshold = 0.9
    ee.use_soft_shadows = True
    ee.shadow_cube_size = "1024"
    ee.shadow_cascade_size = "2048"
    ee.use_ssr = False
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        sc.view_settings.view_transform = "Filmic"
        sc.view_settings.look = "Medium High Contrast"
    world = D.worlds.new("dunia")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = srgb((150, 175, 205))
    bg.inputs[1].default_value = 0.55
    return sc


_mats = {}


def mat(name, col, rough=0.55, sheen=0.0, emit=0.0, metal=0.0, spec=0.35):
    key = (name, tuple(col), rough, emit)
    if key in _mats:
        return _mats[key]
    m = D.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(col) if max(col) > 1 else tuple(col) + (1,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for nm in ("Specular IOR Level", "Specular"):
        if nm in b.inputs:
            b.inputs[nm].default_value = spec
            break
    if sheen and "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = srgb(col)
        b.inputs["Emission Strength"].default_value = emit
    _mats[key] = m
    return m


def outline_mat():
    if "garis" in D.materials:
        return D.materials["garis"]
    m = D.materials.new("garis")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = INK
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    m.use_backface_culling = True
    return m


def finish(ob, m, line=0.012, subdiv=1, smooth=True):
    """Material, smooth shading, subdivision and the inverted-hull outline."""
    ob.data.materials.append(m)
    if smooth and ob.type == "MESH":
        for p in ob.data.polygons:
            p.use_smooth = True
    if subdiv:
        s = ob.modifiers.new("halus", "SUBSURF")
        s.levels = s.render_levels = subdiv
    if line:
        ob.data.materials.append(outline_mat())
        so = ob.modifiers.new("garis", "SOLIDIFY")
        so.thickness = -line
        so.use_flip_normals = True
        so.use_rim = False
        so.material_offset = 1
        so.offset = 1.0
    return ob


def _new(op, **kw):
    op(**kw)
    return C.active_object


def ball(name, r, loc, col, scale=(1, 1, 1), parent=None, rough=0.55, line=0.012, seg=32, rot=(0, 0, 0)):
    ob = _new(bpy.ops.mesh.primitive_uv_sphere_add, segments=seg, ring_count=seg // 2, radius=r,
              location=loc, rotation=rot)
    ob.name = name
    ob.scale = scale
    finish(ob, mat(name, col, rough), line, subdiv=1)
    if parent:
        keep(ob, parent)
    return ob


def box(name, size, loc, col, parent=None, bevel=0.04, line=0.01, rough=0.6, rot=(0, 0, 0)):
    ob = _new(bpy.ops.mesh.primitive_cube_add, size=1, location=loc, rotation=rot)
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = ob.modifiers.new("tumpul", "BEVEL")
        b.width = bevel
        b.segments = 3
    finish(ob, mat(name, col, rough), line, subdiv=0, smooth=bool(bevel))
    if parent:
        keep(ob, parent)
    return ob


def cyl(name, r, depth, loc, col, parent=None, rot=(0, 0, 0), verts=40, line=0.01, rough=0.55, bevel=0.0,
        r2=None, metal=0.0):
    if r2 is None:
        ob = _new(bpy.ops.mesh.primitive_cylinder_add, vertices=verts, radius=r, depth=depth, location=loc,
                  rotation=rot)
    else:
        ob = _new(bpy.ops.mesh.primitive_cone_add, vertices=verts, radius1=r, radius2=r2, depth=depth,
                  location=loc, rotation=rot)
    ob.name = name
    if bevel:
        b = ob.modifiers.new("tumpul", "BEVEL")
        b.width = bevel
        b.segments = 3
    finish(ob, mat(name, col, rough, metal=metal), line, subdiv=0)
    if parent:
        keep(ob, parent)
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    """An empty at a world position (a joint pivot); with a parent it keeps that world position."""
    ob = D.objects.new(name, None)
    C.collection.objects.link(ob)
    ob.location = loc
    if parent:
        keep(ob, parent)
    return ob


def keep(ob, parent):
    """Parent while keeping the world position (scale and rotation included)."""
    C.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = parent
    ob.matrix_world = mw


def key(ob, frame, **props):
    """Keyframe attributes: key(ob, 10, location=(..), rotation_euler=(..), scale=(..))."""
    for k, v in props.items():
        setattr(ob, k, v)
        ob.keyframe_insert(k, frame=frame)


def smooth_keys(ob, interp="BEZIER"):
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.easing = "AUTO"


# --- people ----------------------------------------------------------------
SKIN = (196, 140, 98)
LOOK = {
    "warga_a": {"shirt": (240, 128, 40), "pants": (70, 80, 110), "hat": "caping", "woman": False},
    "warga_b": {"shirt": (70, 130, 220), "pants": (60, 60, 70), "hat": "peci", "woman": False},
    "warga_c": {"shirt": (220, 120, 150), "pants": (120, 70, 60), "hat": "sanggul", "woman": True},
    "warga_d": {"shirt": (120, 190, 110), "pants": (80, 70, 120), "hat": "kerudung", "woman": True},
    # Mbah Wowo: blangkon, round spectacles, white brows and moustache, lurik shirt, batik sarong
    "mbah": {"shirt": (150, 112, 70), "pants": (120, 60, 50), "hat": "blangkon", "woman": True, "tua": True,
             "stripe": (96, 66, 40), "batik": (214, 170, 90)},
}


def stripe_mat(name, c1, c2, scale=18.0, along="X", width=0.5):
    """Lurik / batik look: bands of c2 over c1 from a wave texture in object space."""
    key = ("stripe", name)
    if key in _mats:
        return _mats[key]
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.8
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = along
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = srgb(c1)
    ramp.color_ramp.elements[1].position = width
    ramp.color_ramp.elements[1].color = srgb(c2)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    _mats[key] = m
    return m


def dome(name, r, loc, col, scale=(1, 1, 1), parent=None, rough=0.55, line=0.012, seg=48):
    """The top half of a sphere, its flat side at loc: caps and hats that sit on a head."""
    import bmesh
    ob = _new(bpy.ops.mesh.primitive_uv_sphere_add, segments=seg, ring_count=seg // 2, radius=r, location=loc)
    ob.name = name
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.scale = scale
    finish(ob, mat(name, col, rough), line, subdiv=1)
    so = ob.modifiers.new("tebal", "SOLIDIFY")        # some thickness, so the open rim never shows a gap
    so.thickness = 0.02
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    if parent:
        keep(ob, parent)
    return ob


def restyle(ob, m):
    """Swap an object's own colour material (slot 0) for another, keeping the outline slot."""
    ob.data.materials[0] = m


def torus(name, r, thick, loc, col, parent=None, rot=(0, 0, 0)):
    ob = _new(bpy.ops.mesh.primitive_torus_add, major_radius=r, minor_radius=thick, major_segments=32,
              minor_segments=8, location=loc, rotation=rot)
    ob.name = name
    finish(ob, mat(name, col, 0.3, metal=0.4), 0, subdiv=0)
    if parent:
        keep(ob, parent)
    return ob


def person(name, look, loc=(0, 0, 0), facing=0.0, size=1.22):
    """A chibi villager, about 1.55 tall. Joints: hips, chest, neck/head, shoulders, elbows-free arms."""
    P = {}
    root = empty(name, (0, 0, 0))          # built at the origin, moved into place at the end
    P["root"] = root
    woman = look["woman"]
    shirt, pants = look["shirt"], look["pants"]
    hips = empty(name + ".hips", (0, 0, 0.42), root)
    P["hips"] = hips
    # legs and feet
    for s in (-1, 1):
        leg = empty(f"{name}.leg{s}", (0.1 * s, 0, 0.42), root)
        P["leg_l" if s < 0 else "leg_r"] = leg
        if woman:
            pass
        else:
            ball(f"{name}.paha{s}", 0.085, (0.1 * s, 0, 0.24), pants, (1, 1, 2.1), leg)
        ball(f"{name}.kaki{s}", 0.075, (0.1 * s, 0.05, 0.04), (60, 44, 36), (1, 1.6, 0.6), leg)
    if woman:   # long skirt
        cyl(name + ".rok", 0.25, 0.42, (0, 0, 0.25), pants, hips, r2=0.17, bevel=0.03)
    chest = empty(name + ".chest", (0, 0, 0.42), hips)
    P["chest"] = chest
    ball(name + ".badan", 0.23, (0, 0, 0.66), shirt, (1.0, 0.82, 1.12), chest, rough=0.8)
    # buttons / collar detail
    for i in range(3):
        ball(f"{name}.kancing{i}", 0.018, (0, -0.19, 0.74 - i * 0.09), (250, 240, 220), parent=chest, line=0.004)
    # arms: shoulder empties swing, a sleeve, forearm and hand hang under them
    for s in (-1, 1):
        sh = empty(f"{name}.bahu{s}", (0.24 * s, 0, 0.8), chest)
        P["arm_l" if s < 0 else "arm_r"] = sh
        ball(f"{name}.lengan{s}", 0.075, (0.27 * s, 0, 0.7), shirt, (1, 1, 1.6), sh, rough=0.8)
        ball(f"{name}.tangan{s}", 0.07, (0.29 * s, -0.01, 0.53), SKIN, (1, 1, 1.1), sh)
    # head
    neck = empty(name + ".neck", (0, 0, 0.88), chest)
    P["head"] = neck
    head = ball(name + ".kepala", 0.3, (0, 0, 1.15), SKIN, (1.0, 0.94, 0.98), neck, seg=48)
    P["skull"] = head
    for s in (-1, 1):
        ball(f"{name}.telinga{s}", 0.065, (0.29 * s, 0.02, 1.14), SKIN, (0.5, 0.8, 1), neck)
    ball(name + ".hidung", 0.045, (0, -0.3, 1.12), lighten(SKIN, -0.08), (1.1, 0.9, 0.9), neck, line=0.005)
    # cheeks
    for s in (-1, 1):
        ball(f"{name}.pipi{s}", 0.05, (0.16 * s, -0.245, 1.08), (235, 130, 120), (1, 0.4, 0.7), neck,
             line=0, rough=0.9)
    # eyes: white, iris, pupil, glint; lids are the scale-z keys of the eye group
    P["eyes"] = []
    P["pupils"] = []
    for s in (-1, 1):
        eg = empty(f"{name}.mata{s}", (0.11 * s, -0.25, 1.2), neck)
        ball(f"{name}.putih{s}", 0.075, (0.11 * s, -0.25, 1.2), (250, 250, 248), (1, 0.6, 1.15), eg, rough=0.2,
             line=0.008)
        pg = empty(f"{name}.biji{s}", (0.11 * s, -0.29, 1.19), eg)
        ball(f"{name}.iris{s}", 0.045, (0.11 * s, -0.29, 1.19), (60, 36, 24), (1, 0.5, 1.1), pg, rough=0.15,
             line=0)
        ball(f"{name}.kilau{s}", 0.014, (0.11 * s + 0.015, -0.315, 1.215), (255, 255, 255), (1, 0.5, 1), pg,
             line=0, rough=0.05)
        P["eyes"].append(eg)
        P["pupils"].append(pg)
    # brows
    P["brows"] = []
    for s in (-1, 1):
        bw = empty(f"{name}.alisg{s}", (0.11 * s, -0.275, 1.31), neck)
        ball(f"{name}.alis{s}", 0.06, (0.11 * s, -0.275, 1.31), (40, 28, 22), (1.1, 0.35, 0.25), bw, line=0)
        P["brows"].append(bw)
    # mouth: a dark ellipsoid whose z-scale opens it
    mg = empty(name + ".mulutg", (0, -0.27, 1.0), neck)
    ball(name + ".mulut", 0.06, (0, -0.27, 1.0), (90, 30, 34), (1.2, 0.4, 0.35), mg, line=0.006)
    P["mouth"] = mg
    hat = look["hat"]
    if hat == "caping":
        cap = cyl(name + ".caping", 0.52, 0.24, (0, 0, 1.47), (214, 180, 110), neck, r2=0.04, verts=48,
                  line=0.012, rough=0.9)
        cap.rotation_euler = (math.radians(-6), 0, 0)
        for i in range(10):    # woven rings
            a = 0.12 + i * 0.05
            cyl(f"{name}.anyam{i}", 0.5 * (1 - i / 11), 0.01, (0, 0, 1.36 + i * 0.023), (170, 132, 70), neck,
                verts=48, line=0)
        ball(name + ".rambut", 0.3, (0, 0.06, 1.25), (30, 24, 22), (1.03, 0.98, 0.86), neck, line=0)
    elif hat == "peci":
        cyl(name + ".peci", 0.25, 0.16, (0, 0.02, 1.43), (30, 30, 34), neck, verts=48, bevel=0.02)
        ball(name + ".rambut", 0.3, (0, 0.03, 1.19), (30, 24, 22), (1.02, 0.98, 0.92), neck, line=0)
    elif hat == "kerudung":
        col = (60, 150, 100)
        # a hood around the face, open at the front, falling over the shoulders
        # a hood that sits behind the face: the face pokes out of it, so there is no cut edge to flicker
        ball(name + ".kerudung", 0.345, (0, 0.13, 1.18), col, (1.0, 0.95, 1.05), neck, rough=0.85, seg=48)
        cyl(name + ".jilbab", 0.36, 0.3, (0, 0.02, 0.83), col, chest, r2=0.2, rough=0.85, bevel=0.03)
    elif hat == "blangkon":
        base = (64, 42, 30)
        cap = dome(name + ".blangkon", 0.31, (0, 0.03, 1.3), base, (1.03, 1.0, 0.62), neck, rough=0.7)
        restyle(cap, stripe_mat("blangkon.batik", base, (176, 124, 64), scale=9.0, along="X", width=0.85))
        cyl(name + ".blangkon.ikat", 0.318, 0.045, (0, 0.03, 1.315), (110, 74, 44), neck, verts=48, line=0.008)
        ball(name + ".mondolan", 0.1, (0, 0.29, 1.24), base, (1.1, 0.8, 1.0), neck, rough=0.7)
    elif hat == "sanggul":
        ball(name + ".rambut", 0.31, (0, 0.03, 1.2), (30, 24, 22), (1.02, 1.0, 0.95), neck)
        ball(name + ".sanggul", 0.14, (0, 0.27, 1.33), (30, 24, 22), parent=neck)
    if look.get("tua"):
        white = (238, 236, 230)
        for bw in P["brows"]:                 # bushy white brows
            for ch in bw.children:
                ch.scale = (1.35, 0.5, 0.42)
                restyle(ch, mat("alis.putih", white, 0.9))
        # a drooping white moustache over the mouth
        for s in (-1, 1):
            ball(f"{name}.kumis{s}", 0.07, (0.06 * s, -0.285, 1.055), white, (1.15, 0.45, 0.38), neck, rough=0.9,
                 line=0.006, rot=(0, math.radians(-18 * s), 0))
        # round spectacles
        for s in (-1, 1):
            torus(f"{name}.kacamata{s}", 0.085, 0.011, (0.11 * s, -0.315, 1.2), (74, 56, 40), neck,
                  rot=(math.radians(90), 0, 0))
        cyl(name + ".kacamata.jembatan", 0.008, 0.06, (0, -0.32, 1.215), (74, 56, 40), neck,
            rot=(0, math.radians(90), 0), verts=8, line=0)
        if look.get("stripe"):
            restyle(bpy.data.objects[name + ".badan"], stripe_mat("lurik", look["shirt"], look["stripe"], 26.0))
            for s in (-1, 1):
                restyle(bpy.data.objects[f"{name}.lengan{s}"], stripe_mat("lurik", look["shirt"], look["stripe"]))
        if look.get("batik"):
            restyle(bpy.data.objects[name + ".rok"],
                    stripe_mat("batik.sarung", look["pants"], look["batik"], 14.0, along="DIAGONAL", width=0.8))
    root.location = loc
    root.rotation_euler = (0, 0, facing)
    root.scale = (size, size, size)
    return P


def lighten(c, t):
    return tuple(max(0, min(255, int(v + 255 * t if t > 0 else v * (1 + t)))) for v in c)


# --- person actions --------------------------------------------------------
def blink(P, frames):
    for f in frames:
        for e in P["eyes"]:
            key(e, f - 2, scale=(1, 1, 1))
            key(e, f, scale=(1, 1, 0.08))
            key(e, f + 2, scale=(1, 1, 1))


def talk(P, f0, f1, fps=24, amp=1.0):
    """Mouth flaps for speech between two frames."""
    m = P["mouth"]
    f = f0
    i = 0
    while f < f1:
        o = (0.6 + 0.6 * ((i * 7) % 5) / 4) * amp
        key(m, f, scale=(1, 1, 1.0 + 2.2 * o))
        key(m, f + 2, scale=(1, 1, 0.8))
        f += 4 + (i % 3)
        i += 1
    key(m, f1, scale=(1, 1, 1))


def idle(P, f0, f1, phase=0.0, fps=24):
    """Breathing and a little sway so nobody stands frozen."""
    ch, hd = P["chest"], P["head"]
    f = f0
    while f <= f1:
        t = (f / fps) + phase
        key(ch, f, scale=(1, 1, 1 + 0.015 * math.sin(t * 2.4)), rotation_euler=(0, 0.02 * math.sin(t * 1.1), 0))
        key(hd, f, rotation_euler=(0.04 * math.sin(t * 1.3 + 1), 0, 0.05 * math.sin(t * 0.8)))
        f += 6


# --- lights, camera --------------------------------------------------------
def sun(rot=(50, 0, 30), energy=3.2, col=(255, 228, 190), angle=4):
    l = D.lights.new("matahari", "SUN")
    l.energy = energy
    l.color = srgb(col)[:3]
    l.angle = math.radians(angle)
    ob = D.objects.new("matahari", l)
    C.collection.objects.link(ob)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def area(loc, look_at, energy=150, size=3, col=(190, 215, 255)):
    l = D.lights.new("isi", "AREA")
    l.energy = energy
    l.size = size
    l.color = srgb(col)[:3]
    ob = D.objects.new("isi", l)
    C.collection.objects.link(ob)
    ob.location = loc
    aim(ob, look_at)
    return ob


def point(loc, energy=80, col=(255, 150, 60), radius=0.1, name="api"):
    l = D.lights.new(name, "POINT")
    l.energy = energy
    l.color = srgb(col)[:3]
    l.shadow_soft_size = radius
    ob = D.objects.new(name, l)
    C.collection.objects.link(ob)
    ob.location = loc
    return ob


def aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(lens=35):
    cd = D.cameras.new("kamera")
    cd.lens = lens
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.8
    cam = D.objects.new("kamera", cd)
    C.collection.objects.link(cam)
    C.scene.camera = cam
    tgt = empty("fokus")
    cd.dof.focus_object = tgt
    return cam, tgt


def cam_key(cam, tgt, frame, pos, look, lens=None, fstop=None):
    """Camera keyframe: position, the point it looks at (also the focus), lens and aperture."""
    key(cam, frame, location=pos)
    key(tgt, frame, location=look)
    if lens:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=frame)
    if fstop:
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.keyframe_insert("aperture_fstop", frame=frame)


def track(cam, tgt):
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
