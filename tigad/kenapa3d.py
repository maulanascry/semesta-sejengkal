"""Render a 3D "Kenapa Ya?" video's frames in Blender, timed to the narration.

    blender -b --factory-startup -P tigad/kenapa3d.py -- TIMING.json OUTDIR W H [FRAMES]

TIMING.json comes from waktu.py (estimated) or from the narrator audio (kenapa3d_run.py). FRAMES is
optional: "dari120-480" renders that range (inclusive), "12,300,900" renders just those stills.
Each story has its own choreography module (cerita_<name>.py) that builds its shots on the shared world:
the village kitchen, the yard, the cut-away stage and Mbah Wowo's porch.
"""
import importlib
import json
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dapur          # noqa: E402
import dunia as d     # noqa: E402
import latar          # noqa: E402

CERITA = {"kerupuk-mengembang": "cerita_kerupuk", "bawang-nangis": "cerita_bawang",
          "es-teh-berkeringat": "cerita_esteh", "kucing-motor": "cerita_kucing",
          "aspal-basah": "cerita_aspal", "sambal-air": "cerita_sambal", "nasi-semalam": "cerita_nasi", "nyamuk-pilih": "cerita_nyamuk", "ayam-kokok": "cerita_ayam", "telur-asin": "cerita_telur", "layangan-angin": "cerita_layangan", "es-batu-mengapung": "cerita_esbatu", "putri-malu": "cerita_putri", "kipas-adem": "cerita_kipas"}


class Ctx:
    """What a choreography module gets: timing helpers, the world, and a camera-shot maker."""

    def __init__(self, timing, sc):
        self.fps = timing["fps"]
        self.sc = sc
        self.segs = {str(s["seg"]): s for s in timing["segs"]}
        self.total = timing["total"]
        self.last = self.F(self.total)
        self.d = d

    def F(self, t):
        return 1 + int(round(t * self.fps))

    def seg(self, k):
        s = self.segs[str(k)]
        return s["start"], s["end"]

    def at(self, k, u):
        """Frame at fraction u (0..1, may go past) of a narration line."""
        a, b = self.seg(k)
        return self.F(a + (b - a) * u)

    def after(self, k, sec):
        return self.F(self.seg(k)[0] + sec)

    def shot(self, name, f0, keys, lens=35, fstop=2.8):
        """A camera that takes over at frame f0. keys: [(frame, position, look_at), ...]."""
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
        mk = self.sc.timeline_markers.new(name, frame=f0)
        mk.camera = cam
        return cam


def build(timing):
    sc = d.reset(fps=timing["fps"])
    ctx = Ctx(timing, sc)
    # the shared world
    ctx.O = dapur.build()
    d.box("plafon", (6, 4, 0.06), (0, 0.4, 3.05), (120, 80, 50), bevel=0, line=0)
    for i in range(-3, 4):
        d.box(f"usuk{i}", (0.08, 4, 0.1), (i * 0.7, 0.4, 2.98), (95, 60, 38), bevel=0.01)
    d.sun(rot=(55, 0, 160), energy=4.5)
    d.area((-2, -3, 3), (0, 1, 1), energy=250, size=4, col=(220, 230, 255))
    d.area((2.5, -1.5, 2.2), (0.6, 0.6, 1.4), energy=120, size=2, col=(255, 220, 190))
    ctx.halaman = latar.halaman(30.0)
    ctx.lab = latar.lab(60.0)
    ctx.beranda = latar.beranda(-30.0)
    mod = importlib.import_module(CERITA[timing["story"]])
    mod.build(ctx)
    for ob in bpy.data.objects:
        d.smooth_keys(ob)
    if hasattr(mod, "after_smooth"):
        mod.after_smooth(ctx)
    sc.frame_start, sc.frame_end = 1, ctx.last
    return ctx


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    with open(argv[0], encoding="utf-8") as f:
        timing = json.load(f)
    out = argv[1]
    w, h = int(argv[2]), int(argv[3])
    ctx = build(timing)
    sc = ctx.sc
    sc.render.resolution_x, sc.render.resolution_y = w, h
    os.makedirs(out, exist_ok=True)
    pick = argv[4] if len(argv) > 4 else ""
    if pick.startswith("dari"):
        a, _, b = pick[4:].partition("-")
        sc.frame_start = int(a)
        if b:
            sc.frame_end = min(int(b), ctx.last)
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
