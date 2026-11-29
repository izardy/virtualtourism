"""Patch (29 Nov 2026): lengthen every octagonal pillbox's gun ledge from 0.5 m to 1.2 m per side in an existing
sketch-relics file, to match build_structures.py (a rifle could not rest on a 0.5 m ledge and hung in the air).
Guarded: a ledge already 1.2 m long is left alone.
blender -b penang_war_museum_R_sketch_relics.blend --python patch_gun_shelves.py -- <out.blend>"""
import bpy, os, sys
import numpy as np
OUT = sys.argv[sys.argv.index("--") + 1]
if os.path.exists(OUT): raise SystemExit("REFUSING to overwrite " + OUT)
n = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.name.split(".")[0].endswith("_GunShelf"): continue
    me = o.data; V = len(me.vertices)
    if V % 8: raise SystemExit("unexpected GunShelf mesh " + o.name)
    co = np.empty(V * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 8, 3)
    for b in co:
        c = b.mean(0); e = b - c
        w, vec = np.linalg.eigh(np.cov(e[:, :2].T)); ax = np.array([*vec[:, -1], 0.0])   # long side of the box (principal axis)
        L = float(np.ptp(e @ ax))
        if L > 1.0: continue                                         # already long
        along = e @ ax
        b[:] = c + e + np.outer(along * (1.2 / L - 1.0), ax)
    me.vertices.foreach_set("co", co.ravel()); me.update(); n += 1
print("patched GunShelf objects:", n)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT)
