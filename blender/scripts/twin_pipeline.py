"""Whole web-model build for one destination, from its digital twin, in background Blender (never touches a file open in
the Blender UI):

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/scripts/twin_pipeline.py -- --site muzium_perang
    VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh && VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh mobile

--site picks blender/sites/<site>.py (default muzium_perang; VT_SITE works too).
Steps: twin_build.py (scene from the twin) -> place_props.py (Poly Haven trees, understory, rocks) -> export_muzium.py
(desktop GLB) -> build_tour_paths.py (guided-tour routes -> app/static/data/<site>_tour.json) -> export_mobile.py
(phone GLB), then the map points are copied to app/static/data/<site>_points.json.
"""
import os, shutil, sys, time, bpy
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--site" in args: os.environ["VT_SITE"] = args[args.index("--site") + 1]
SITE = os.environ.setdefault("VT_SITE", "muzium_perang")
bpy.context.preferences.filepaths.save_version = 0   # no 400 MB <site>.blend1 backup on every build
ROOT = "/Users/izardy/Documents/virtualtourism"
R = ROOT + "/blender/scripts/"
for f in ("twin_build.py", "place_props.py", "export_muzium.py", "build_tour_paths.py", "export_mobile.py"):
    t = time.time()
    print("=" * 20, f, flush=True)
    exec(open(R + f).read(), {"__name__": "__main__", "__file__": R + f})
    print("=" * 20, f, "done in", round(time.time() - t), "s", flush=True)
shutil.copyfile(ROOT + "/blender/out/" + SITE + "/site_points.json", ROOT + "/app/static/data/" + SITE + "_points.json")
print("site:", SITE, "-> now run: VT_SITE=" + SITE + " sh blender/scripts/optimize_glb.sh (and ... mobile)")
