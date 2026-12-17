import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import dunia as d, dapur
sc = d.reset(w=540, h=960)
O = dapur.build()
W_ = d.person("Wati", d.LOOK["warga_d"], (0, 1.35, 0))
T_ = d.person("Tarno", d.LOOK["warga_a"], (0.85, 0.2, 0), facing=math.radians(-66))
d.sun(rot=(55, 0, 160), energy=3.5)
d.area((-2, -3, 3), (0, 1, 1), energy=400, size=4)
cam, tgt = d.camera(32)
d.track(cam, tgt)
shots = {"lebar": ((0.6, -2.6, 1.55), (0.2, 0.9, 1.2), 30),
         "wajan": ((0.0, 0.2, 1.5), (0, 0.9, 1.08), 40),
         "tarno": ((-0.2, -0.9, 1.35), (0.85, 0.2, 1.25), 50),
         "lebar2": ((0.6, -2.6, 1.55), (0.2, 0.9, 1.2), 30)}
which = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(shots)
for nm in which:
    p, l, lens = shots[nm]
    cam.location = p; tgt.location = l; cam.data.lens = lens
    sc.render.filepath = f"/tmp/b3/out/diam_{nm}.png"
    t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", nm, round(time.time()-t, 1))
