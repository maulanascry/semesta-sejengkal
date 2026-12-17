"""Test clip in 3D: 'Kenapa kerupuk bisa mengembang?' opening, about 9.5 seconds, three shots.

    blender -b --factory-startup -P tigad/kerupuk_uji.py -- OUTDIR [W H]

A  wide, slow dolly in: Wati at the stove lifts a raw kerupuk, Tarno watches.
B  macro of the wok: the small hard chip drops into the oil and blooms into a big cracker.
C  close-up of Tarno: eyes wide, jaw drops, the camera punches in.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

import dapur  # noqa: E402
import dunia as d  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/b3/anim"
RW, RH = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (720, 1280)
FPS = 24
A0, A1, B1, C1 = 1, 80, 160, 230

sc = d.reset(fps=FPS, w=RW, h=RH)
O = dapur.build()
d.box("plafon", (6, 4, 0.06), (0, 0.4, 3.05), (120, 80, 50), bevel=0, line=0)
for i in range(-3, 4):
    d.box(f"usuk{i}", (0.08, 4, 0.1), (i * 0.7, 0.4, 2.98), (95, 60, 38), bevel=0.01)

wati = d.person("Wati", d.LOOK["warga_d"], (0, 1.35, 0))
tarno = d.person("Tarno", d.LOOK["warga_a"], (0.85, 0.2, 0), facing=math.radians(-66))
d.sun(rot=(55, 0, 160), energy=4.5)
d.area((-2, -3, 3), (0, 1, 1), energy=250, size=4, col=(220, 230, 255))
d.area((2.5, -1.5, 2.2), (0.6, 0.6, 1.4), energy=120, size=2, col=(255, 220, 190))     # warm rim on Tarno

# --- people ------------------------------------------------------------------------------------
d.idle(wati, A0, C1, 0.0, FPS)
d.idle(tarno, A0, C1, 1.7, FPS)
d.blink(wati, (30, 120, 200))
d.blink(tarno, (20, 64, 150))

# Wati's right arm (+x side) lifts a raw chip over the wok
arm = wati["arm_r"]
d.key(arm, A0, rotation_euler=(0, 0, 0))
d.key(arm, 22, rotation_euler=(0, 0, 0))
d.key(arm, 50, rotation_euler=(math.radians(-62), 0, math.radians(-12)))
d.key(arm, A1, rotation_euler=(math.radians(-66), 0, math.radians(-14)))
d.key(arm, 84, rotation_euler=(math.radians(-66), 0, math.radians(-14)))
d.key(arm, 92, rotation_euler=(math.radians(-15), 0, math.radians(-4)))
d.key(arm, 102, rotation_euler=(0, 0, 0))
bpy.context.view_layer.update()
hand = bpy.data.objects["Wati.tangan1"].matrix_world.translation
held = d.cyl("dipegang", 0.055, 0.014, (hand.x, hand.y - 0.09, hand.z - 0.02), (232, 150, 150), line=0.004,
             rot=(math.radians(80), 0, 0))
d.keep(held, arm)
d.key(held, 1, scale=(1, 1, 1))
d.key(held, 82, scale=(1, 1, 1))
d.key(held, 83, scale=(0, 0, 0))          # it is now the chip falling in shot B
# Wati talks a little in shot A
d.talk(wati, 10, 60, FPS, 0.7)
# Tarno turns his head to the wok during A, then the surprise in C
hd = tarno["head"]
d.key(tarno["root"], A0, rotation_euler=(0, 0, math.radians(-66)), location=(0.85, 0.2, 0))
d.key(tarno["root"], 168, rotation_euler=(0, 0, math.radians(-66)), location=(0.85, 0.2, 0))
d.key(tarno["root"], 172, rotation_euler=(0, 0, math.radians(-66)), location=(0.85, 0.2, 0.09))
d.key(tarno["root"], 178, rotation_euler=(0, 0, math.radians(-66)), location=(0.85, 0.2, 0))
for e in tarno["eyes"]:
    d.key(e, 168, scale=(1, 1, 1))
    d.key(e, 173, scale=(1.35, 1.35, 1.5))
    d.key(e, C1, scale=(1.3, 1.3, 1.45))
for b in tarno["brows"]:
    loc = tuple(b.location)
    d.key(b, 168, location=loc)
    d.key(b, 173, location=(loc[0], loc[1], loc[2] + 0.06))
    d.key(b, C1, location=(loc[0], loc[1], loc[2] + 0.055))
m = tarno["mouth"]
d.key(m, 168, scale=(1, 1, 1))
d.key(m, 174, scale=(1.3, 1, 4.2))
d.key(m, C1, scale=(1.25, 1, 3.8))
for s, armk in ((-1, "arm_l"), (1, "arm_r")):          # arms jump out to the sides
    a = tarno[armk]
    d.key(a, 168, rotation_euler=(0, 0, 0))
    d.key(a, 174, rotation_euler=(math.radians(-20), math.radians(-60 * s), 0))
    d.key(a, C1, rotation_euler=(math.radians(-18), math.radians(-55 * s), 0))
for pg in tarno["pupils"]:                              # eyes dart from Wati to the wok and to the camera
    loc = tuple(pg.location)
    d.key(pg, 160, location=loc)
    d.key(pg, 170, location=(loc[0], loc[1], loc[2] + 0.01))

# --- the chip in the wok ----------------------------------------------------------------------
oz = O["oil_z"]
chip, disp, col = dapur.puff_chip("kerupuk", (0.03, 0.92, oz + 0.31), 84, 92, 100, 128)
d.key(chip, 1, location=(0.03, 0.92, oz + 0.5), scale=(0, 0, 0), rotation_euler=(0, 0, 0))
d.key(chip, 82, location=(0.03, 0.92, oz + 0.5), scale=(0, 0, 0), rotation_euler=(0, 0, 0))
d.key(chip, 83, location=(0.03, 0.92, oz + 0.31), scale=(1, 1, 0.22), rotation_euler=(0.6, 0.2, 0))
d.key(chip, 92, location=(0.03, 0.92, oz + 0.008), scale=(1, 1, 0.22), rotation_euler=(0.1, 0, 0.3))
d.key(chip, 100, location=(0.03, 0.92, oz + 0.01), scale=(1.1, 1.1, 0.24), rotation_euler=(0, 0, 0.4))
d.key(chip, 112, location=(0.03, 0.92, oz + 0.02), scale=(1.9, 1.8, 0.45), rotation_euler=(0.05, 0, 0.6))
d.key(chip, 128, location=(0.03, 0.92, oz + 0.03), scale=(2.7, 2.5, 0.62), rotation_euler=(0.04, 0.02, 0.7))
d.key(chip, C1, location=(0.03, 0.92, oz + 0.032), scale=(2.75, 2.55, 0.63), rotation_euler=(0.04, 0.02, 0.85))
disp.strength = 0.0
disp.keyframe_insert("strength", frame=100)
disp.strength = 0.016
disp.keyframe_insert("strength", frame=128)
col.default_value = d.srgb((232, 150, 150))
col.keyframe_insert("default_value", frame=100)
col.default_value = d.srgb((252, 208, 160))
col.keyframe_insert("default_value", frame=126)

# oil bubbles fizz around the chip from the moment it lands
r = random.Random(4)
bub = d.mat("gelembung", (255, 220, 140), rough=0.05)
for i in range(44):
    a = r.uniform(0, 6.3)
    rr = r.uniform(0.03, 0.17)
    b = d.ball(f"gelembung{i}", r.uniform(0.006, 0.014), (0.03 + math.cos(a) * rr, 0.92 + math.sin(a) * rr, oz),
               (255, 220, 140), line=0.002, seg=12)
    b.data.materials[0] = bub
    b.scale = (0, 0, 0)
    b.keyframe_insert("scale", frame=90)
    f = 92 + r.randrange(0, 6)
    while f < C1:
        b.scale = (1, 1, 1)
        b.keyframe_insert("scale", frame=f)
        b.scale = (0, 0, 0)
        b.keyframe_insert("scale", frame=f + r.randrange(4, 9))
        f += r.randrange(6, 12)
# a ring splash where it lands
ring = d.cyl("cincin", 0.05, 0.004, (0.03, 0.92, oz + 0.003), (255, 230, 170), line=0)
ring.data.materials[0] = d.mat("cincin", (255, 214, 130), rough=0.05)
d.key(ring, 91, scale=(0, 0, 1))
d.key(ring, 93, scale=(1.2, 1.2, 1))
d.key(ring, 100, scale=(1.8, 1.8, 1))
d.key(ring, 101, scale=(0, 0, 1))
d.area((0.0, 0.75, oz + 0.9), (0.03, 0.92, oz), energy=18, size=0.6, col=(255, 236, 210))   # soft top light on the wok
# the flame flickers
fl = O["firelight"]
for f in range(1, C1 + 1, 3):
    fl.data.energy = 25 + 8 * math.sin(f * 1.7) + 5 * math.sin(f * 0.6)
    fl.data.keyframe_insert("energy", frame=f)

# --- cameras: one per shot, switched by timeline markers -----------------------------------------
def shot(name, f0, f1, keys, lens, fstop):
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.sensor_width = lens, 36
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(cam)
    tgt = d.empty(name + ".fokus")
    cd.dof.focus_object = tgt
    d.track(cam, tgt)
    for f, pos, look in keys:
        d.key(cam, f, location=pos)
        d.key(tgt, f, location=look)
    mk = sc.timeline_markers.new(name, frame=f0)
    mk.camera = cam
    return cam


shot("lebar", A0, A1, [(A0, (1.0, -3.0, 1.55), (0.15, 0.95, 1.15)),
                       (A1, (0.45, -2.0, 1.45), (0.1, 0.95, 1.1))], 30, 4.0)
shot("wajan", A1 + 1, B1, [(A1 + 1, (0.14, 0.6, oz + 0.62), (0.03, 0.92, oz)),
                           (110, (0.12, 0.66, oz + 0.53), (0.03, 0.92, oz)),
                           (B1, (0.1, 0.7, oz + 0.47), (0.03, 0.92, oz + 0.01))], 35, 2.4)
face = (0.85, 0.2, 1.42)
dirv = (-0.91, -0.41)
far = (face[0] + dirv[0] * 1.6 + 0.2, face[1] + dirv[1] * 1.6 - 0.25, 1.42)
near = (face[0] + dirv[0] * 1.2 + 0.15, face[1] + dirv[1] * 1.2 - 0.18, 1.44)
shot("tarno", B1 + 1, C1, [(B1 + 1, far, face), (170, far, face), (175, near, face),
                           (C1, (near[0] - 0.03, near[1] - 0.02, 1.45), face)], 35, 2.8)
for ob in bpy.data.objects:
    d.smooth_keys(ob)

# Shot B is a cut-in on the wok: Wati's body would fill half the frame from above, so she steps out of it
for ob in bpy.data.objects:
    if ob.name.startswith("Wati") or ob.name == "dipegang":
        for f, h in ((A1, False), (A1 + 1, True), (B1, True), (B1 + 1, False)):
            ob.hide_render = h
            ob.keyframe_insert("hide_render", frame=f)
        for fc in ob.animation_data.action.fcurves:
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"

sc.frame_start, sc.frame_end = A0, C1
os.makedirs(OUT, exist_ok=True)
sc.render.filepath = os.path.join(OUT, "")
if len(argv) > 3 and argv[3].startswith("dari"):     # carry on a render from this frame
    a, _, b = argv[3][4:].partition("-")
    sc.frame_start = int(a)
    if b:
        sc.frame_end = int(b)
    bpy.ops.render.render(animation=True)
elif len(argv) > 3:                       # only some frames, for a quick look
    for f in map(int, argv[3].split(",")):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
