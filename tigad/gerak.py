"""Moves and shots that every 3D "Kenapa Ya?" story shares: Mbah Wowo's part, the wave at the end,
surprise, crying, sweating, pointing. New story modules use these; the first two stories keep their own copies.
"""
import math
import random

import bpy

import dunia as d

R = math.radians


def wpos(ob):
    bpy.context.view_layer.update()
    return ob.matrix_world.translation.copy()


def show(ob, frames_vis):
    """Visibility by scale: frames_vis is [(frame, visible), ...]; each change is a one-frame pop.
    Call it before keying the object's first frame to zero."""
    full = tuple(ob.scale)
    for f, vis in frames_vis:
        d.key(ob, f - 1, scale=(0, 0, 0) if vis else full)
        d.key(ob, f, scale=full if vis else (0, 0, 0))


def appear(ob, f_on, f_off=None):
    """Hidden until f_on, shown until f_off."""
    vis = [(f_on, True)] + ([(f_off, False)] if f_off else [])
    show(ob, vis)
    ob.scale = (0, 0, 0)
    d.key(ob, 1, scale=(0, 0, 0))


def recolor(ob_name, col, mat_name):
    ob = bpy.data.objects.get(ob_name)
    if ob:
        d.restyle(ob, d.mat(mat_name, col, 0.8))


def surprise(P, f0, f1, hold_to, back, arms=True):
    """Eyes pop, brows jump, mouth drops, arms fly out; then all of it relaxes again."""
    for e in P["eyes"]:
        d.key(e, f0, scale=(1, 1, 1))
        d.key(e, f1, scale=(1.35, 1.35, 1.5))
        d.key(e, hold_to, scale=(1.3, 1.3, 1.45))
        d.key(e, back, scale=(1, 1, 1))
    for bw in P["brows"]:
        loc = tuple(bw.location)
        d.key(bw, f0, location=loc)
        d.key(bw, f1, location=(loc[0], loc[1], loc[2] + 0.06))
        d.key(bw, hold_to, location=(loc[0], loc[1], loc[2] + 0.055))
        d.key(bw, back, location=loc)
    m = P["mouth"]
    d.key(m, f0, scale=(1, 1, 1))
    d.key(m, f1 + 1, scale=(1.3, 1, 4.2))
    d.key(m, hold_to, scale=(1.25, 1, 3.8))
    d.key(m, back, scale=(1, 1, 1))
    if arms:
        for s, armk in ((-1, "arm_l"), (1, "arm_r")):
            a = P[armk]
            d.key(a, f0, rotation_euler=(0, 0, 0))
            d.key(a, f1 + 1, rotation_euler=(R(-20), R(-60 * s), 0))
            d.key(a, hold_to, rotation_euler=(R(-18), R(-55 * s), 0))
            d.key(a, back, rotation_euler=(0, 0, 0))


def happy(P, f0, f1):
    """Closed smiling eyes and an open grin."""
    for e in P["eyes"]:
        d.key(e, f0 - 3, scale=(1, 1, 1))
        d.key(e, f0, scale=(1.1, 1, 0.16))
        d.key(e, f1, scale=(1.1, 1, 0.16))
        d.key(e, f1 + 4, scale=(1, 1, 1))
    m = P["mouth"]
    d.key(m, f0 - 3, scale=(1, 1, 1))
    d.key(m, f0, scale=(1.7, 1, 1.8))
    d.key(m, f1, scale=(1.7, 1, 1.8))
    d.key(m, f1 + 4, scale=(1, 1, 1))


def frown(P, f0, f1):
    """Brows pulled down and in: suspicious, accusing."""
    for s, bw in zip((-1, 1), P["brows"]):
        loc = tuple(bw.location)
        d.key(bw, f0 - 3, rotation_euler=(0, 0, 0), location=loc)
        d.key(bw, f0, rotation_euler=(0, R(-22 * s), 0), location=(loc[0], loc[1], loc[2] - 0.02))
        d.key(bw, f1, rotation_euler=(0, R(-22 * s), 0), location=(loc[0], loc[1], loc[2] - 0.02))
        d.key(bw, f1 + 4, rotation_euler=(0, 0, 0), location=loc)


def calm(ob, f0, f1, path="rotation_euler"):
    """Drop the idle sway keys between f0 and f1, so a deliberate head move is not fought every 6 frames."""
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    for fc in ad.action.fcurves:
        if fc.data_path != path:
            continue
        while True:
            hit = [i for i, k in enumerate(fc.keyframe_points) if f0 < k.co.x < f1]
            if not hit:
                break
            fc.keyframe_points.remove(fc.keyframe_points[hit[0]])


def shake_head(P, f0, f1, n=4, ang=18):
    hd = P["head"]
    calm(hd, f0 - 1, f1 + 1)
    d.key(hd, f0, rotation_euler=(0, 0, 0))
    for i in range(n):
        d.key(hd, f0 + (f1 - f0) * (i + 1) // (n + 1), rotation_euler=(0, 0, R(ang if i % 2 else -ang)))
    d.key(hd, f1, rotation_euler=(0, 0, 0))


def nod(P, f0, f1, n=3):
    hd = P["head"]
    calm(hd, f0 - 1, f1 + 1)
    d.key(hd, f0, rotation_euler=(0, 0, 0))
    for i in range(n * 2):
        d.key(hd, f0 + (f1 - f0) * (i + 1) // (n * 2 + 1), rotation_euler=(R(14 if i % 2 == 0 else -2), 0, 0))
    d.key(hd, f1, rotation_euler=(0, 0, 0))


def scratch_head(P, f0, f1, arm="arm_r"):
    a = P[arm]
    s = 1 if arm == "arm_r" else -1
    d.key(a, f0, rotation_euler=(0, 0, 0))
    d.key(a, f0 + 6, rotation_euler=(R(-35), R(-140 * s), 0))
    f, i = f0 + 10, 0
    while f < f1 - 6:
        d.key(a, f, rotation_euler=(R(-35), R(-140 * s), R(12 if i % 2 else -12)))
        f += 4
        i += 1
    d.key(a, f1, rotation_euler=(0, 0, 0))


def sweat(P, name, f0, f1, seed=1):
    """Beads of sweat roll down the forehead and temples."""
    head = P["head"]
    rr = random.Random(seed)
    sm = d.mat("keringat", (170, 220, 255), rough=0.05, emit=0.4)
    sk = wpos(bpy.data.objects[name + ".kepala"])
    for k in range(5):
        a = rr.uniform(-1.1, 1.1)
        st = (sk.x + math.sin(a) * 0.3, sk.y - math.cos(a) * 0.28, sk.z + 0.18)
        t = d.ball(f"{name}.keringat{k}", 0.02, st, (170, 220, 255), (0.8, 0.8, 1.2), head, line=0.003, seg=12)
        t.data.materials[0] = sm
        home = tuple(t.location)
        sc0 = tuple(t.scale)
        d.key(t, 1, scale=(0, 0, 0), location=home)
        f = f0 + k * 5
        while f + 22 < f1:
            d.key(t, f, scale=(0, 0, 0), location=home)
            d.key(t, f + 2, scale=sc0, location=home)
            d.key(t, f + 20, scale=sc0, location=(home[0], home[1], home[2] - 0.17))
            d.key(t, f + 21, scale=(0, 0, 0), location=home)
            f += 24 + rr.randrange(0, 6)


def blinks(c, people):
    """Blink everyone now and then, except where an expression owns the eyes (c.hold)."""
    for nm, (P, start, step) in people.items():
        d.blink(P, [f for f in range(start, c.last, step)
                    if all(not (a - 4 <= f <= b + 4) for a, b in c.hold.get(nm, []))])


def mbah_part(c, mbah):
    """Mbah Wowo on his porch: sage nonsense with half-closed eyes and a wagging hand."""
    f = lambda u: c.at("mbah", u)
    x0 = c.beranda[0]
    d.talk(mbah, f(0.02), f(0.98), c.fps, 1.0)
    for e in mbah["eyes"]:
        d.key(e, f(0.0) - 6, scale=(1, 1, 0.35))
        d.key(e, f(1.0), scale=(1, 1, 0.35))
    arm = mbah["arm_r"]
    d.key(arm, f(0.0) - 6, rotation_euler=(0, 0, 0))
    d.key(arm, f(0.15), rotation_euler=(R(-35), R(-140), 0))
    for i, u in enumerate((0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85)):
        d.key(arm, f(u), rotation_euler=(R(-35), R(-140), R(18 if i % 2 else -18)))
    d.key(arm, f(0.97), rotation_euler=(0, 0, 0))
    head = (x0, 0.88, 1.8)
    c.shot("mbah", f(0.0) - 6, [(f(0.0) - 6, (x0 + 0.5, 0.88 - 1.7, 1.65), head),
                                (f(1.0), (x0 + 0.35, 0.88 - 1.35, 1.7), head)], 38, 3.5)


def mbah_outro(c, mbah):
    """Mbah opens his eyes and nods while the meaning is read."""
    f = lambda u: c.at("outro", u)
    x0 = c.beranda[0]
    for e in mbah["eyes"]:
        d.key(e, f(0.0), scale=(1, 1, 0.35))
        d.key(e, f(0.06), scale=(1, 1, 1))
    hd = mbah["head"]
    calm(hd, f(0.08), f(0.3))
    for i, u in enumerate((0.1, 0.16, 0.22, 0.28)):
        d.key(hd, f(u), rotation_euler=(R(10 if i % 2 == 0 else -2), 0, 0))
    head = (x0, 0.88, 1.8)
    c.shot("mbah2", f(0.0), [(f(0.0), (x0 - 0.45, 0.88 - 1.5, 1.75), head),
                             (f(0.5), (x0 - 0.3, 0.88 - 1.25, 1.78), head)], 40, 3.5)


def wave(c, P, nm, f0, f1, arm="arm_r"):
    """A happy wave to the camera until the end."""
    a = P[arm]
    s = 1 if arm == "arm_r" else -1
    d.key(a, f0 - 2, rotation_euler=(0, 0, 0))
    f, i = f0 + 6, 0
    while f < f1:
        d.key(a, f, rotation_euler=(R(-15), R((-150 if i % 2 else -125) * s), 0))
        f += 6
        i += 1
    for e in P["eyes"]:
        d.key(e, f0, scale=(1, 1, 1))
        d.key(e, f0 + 4, scale=(1.1, 1, 0.16))
    m = P["mouth"]
    d.key(m, f0, scale=(1, 1, 1))
    d.key(m, f0 + 4, scale=(1.7, 1, 1.6))
    c.hold.setdefault(nm, []).append((f0, c.last))


def after_smooth(c):
    """Visibility keys must switch, not ease."""
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path == "hide_render":
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


# --- scene library: moving about, sitting, night ----------------------------------------------------
def heading(dx, dy):
    """The facing angle that turns a person toward (dx, dy). A person's front is (sin a, -cos a)."""
    return math.atan2(dx, -dy)


def walk(P, f0, f1, p0, p1, step=7, turn=4, arms=True):
    """Walk from p0 to p1 (world x, y): turn toward the goal, swing legs and arms, a small bob."""
    root = P["root"]
    z = root.location.z
    a = heading(p1[0] - p0[0], p1[1] - p0[1])
    d.key(root, f0 - turn, location=(p0[0], p0[1], z))
    d.key(root, f0, location=(p0[0], p0[1], z), rotation_euler=(0, 0, a))
    d.key(root, f1, location=(p1[0], p1[1], z), rotation_euler=(0, 0, a))
    hips = P["hips"]
    hz = hips.location.z
    f, i = f0, 0
    while f < f1:
        sw = R(26 if i % 2 else -26)
        d.key(P["leg_l"], f, rotation_euler=(sw, 0, 0))
        d.key(P["leg_r"], f, rotation_euler=(-sw, 0, 0))
        if arms:
            d.key(P["arm_l"], f, rotation_euler=(-sw * 0.8, 0, 0))
            d.key(P["arm_r"], f, rotation_euler=(sw * 0.8, 0, 0))
        d.key(hips, f + step // 2, location=(hips.location.x, hips.location.y, hz + 0.02))
        d.key(hips, f + step, location=(hips.location.x, hips.location.y, hz))
        f += step
        i += 1
    for k in ("leg_l", "leg_r") + (("arm_l", "arm_r") if arms else ()):
        d.key(P[k], f1 + 3, rotation_euler=(0, 0, 0))
    return a


def turn(P, f0, f1, angle):
    """Turn on the spot to a facing angle (radians)."""
    root = P["root"]
    d.key(root, f0, rotation_euler=tuple(root.rotation_euler))
    d.key(root, f1, rotation_euler=(0, 0, angle))


def ride_pose(P, f, on=True):
    """Sitting astride a seat: thighs forward, hands forward on a handlebar."""
    leg = R(-78) if on else 0
    arm = R(-62) if on else 0
    for k in ("leg_l", "leg_r"):
        d.key(P[k], f, rotation_euler=(leg, 0, 0))
    for k in ("arm_l", "arm_r"):
        d.key(P[k], f, rotation_euler=(arm, 0, 0))


def shrug(P, f0, f1):
    """Palms up, head tilted: "why?"."""
    for s, k in ((-1, "arm_l"), (1, "arm_r")):
        a = P[k]
        d.key(a, f0, rotation_euler=(0, 0, 0))
        d.key(a, f0 + 6, rotation_euler=(R(-50), R(-38 * s), R(-30 * s)))
        d.key(a, f1 - 6, rotation_euler=(R(-50), R(-38 * s), R(-30 * s)))
        d.key(a, f1, rotation_euler=(0, 0, 0))
    hd = P["head"]
    calm(hd, f0 - 1, f1 + 1)
    d.key(hd, f0, rotation_euler=(0, 0, 0))
    d.key(hd, f0 + 6, rotation_euler=(0, R(14), 0))
    d.key(hd, f1 - 4, rotation_euler=(0, R(14), 0))
    d.key(hd, f1, rotation_euler=(0, 0, 0))
    for s, bw in zip((-1, 1), P["brows"]):
        d.key(bw, f0, rotation_euler=(0, 0, 0))
        d.key(bw, f0 + 5, rotation_euler=(0, R(18 * s), 0))
        d.key(bw, f1 - 4, rotation_euler=(0, R(18 * s), 0))
        d.key(bw, f1, rotation_euler=(0, 0, 0))


def proud(P, f0, f1):
    """Hands on hips, chest out, a big grin."""
    for s, k in ((-1, "arm_l"), (1, "arm_r")):
        a = P[k]
        d.key(a, f0, rotation_euler=(0, 0, 0))
        d.key(a, f0 + 5, rotation_euler=(R(-10), R(-35 * s), R(40 * s)))
        d.key(a, f1, rotation_euler=(R(-10), R(-35 * s), R(40 * s)))
        d.key(a, f1 + 5, rotation_euler=(0, 0, 0))
    happy(P, f0 + 2, f1)


def slump(P, f0, f1):
    """Disappointed: head and shoulders drop, worried brows."""
    hd = P["head"]
    calm(hd, f0 - 1, f1 + 1)
    d.key(hd, f0, rotation_euler=(0, 0, 0))
    d.key(hd, f0 + 6, rotation_euler=(R(18), 0, 0))
    d.key(hd, f1, rotation_euler=(R(16), 0, 0))
    d.key(hd, f1 + 6, rotation_euler=(0, 0, 0))
    ch = P["chest"]
    calm(ch, f0 - 1, f1 + 7)
    d.key(ch, f0, rotation_euler=(0, 0, 0))
    d.key(ch, f0 + 6, rotation_euler=(R(8), 0, 0))
    d.key(ch, f1, rotation_euler=(R(8), 0, 0))
    d.key(ch, f1 + 6, rotation_euler=(0, 0, 0))
    for s, bw in zip((-1, 1), P["brows"]):
        d.key(bw, f0, rotation_euler=(0, 0, 0))
        d.key(bw, f0 + 5, rotation_euler=(0, R(20 * s), 0))
        d.key(bw, f1, rotation_euler=(0, R(20 * s), 0))
        d.key(bw, f1 + 5, rotation_euler=(0, 0, 0))


def point_at(P, f0, f1, arm="arm_r"):
    """Arm straight out forward-sideways, as if pointing at something beside them."""
    s = 1 if arm == "arm_r" else -1
    a = P[arm]
    d.key(a, f0, rotation_euler=(0, 0, 0))
    d.key(a, f0 + 5, rotation_euler=(R(-84), 0, R(42 * s)))
    d.key(a, f1, rotation_euler=(R(-84), 0, R(42 * s)))
    d.key(a, f1 + 6, rotation_euler=(0, 0, 0))


def night(c, day_spans, night_sun=0.12, day_sun=4.5):
    """Dim the shared sun and sky for a night set, and bring the day back for day shots
    (Mbah's porch). day_spans: [(first frame, last frame), ...] that should look like day."""
    sun = bpy.data.objects["matahari"].data
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    col = bg.inputs[0].default_value[:]

    def setk(f, day):
        sun.energy = day_sun if day else night_sun
        sun.keyframe_insert("energy", frame=f)
        bg.inputs[0].default_value = col if day else d.srgb((40, 52, 96))
        bg.inputs[0].keyframe_insert("default_value", frame=f)
        bg.inputs[1].default_value = 0.55 if day else 0.22
        bg.inputs[1].keyframe_insert("default_value", frame=f)

    setk(1, False)
    for a, b in day_spans:
        setk(a - 1, False)
        setk(a, True)
        setk(b, True)
        setk(b + 1, False)
    for fc in list((sun.animation_data.action.fcurves if sun.animation_data else [])) + \
            list((bpy.context.scene.world.node_tree.animation_data.action.fcurves
                  if bpy.context.scene.world.node_tree.animation_data else [])):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
