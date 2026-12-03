"""Loads the destination's site file (blender/sites/<site>.py) into the calling build script's globals.

    exec(open(ROOT + "/blender/scripts/site_config.py").read(), globals())

The site comes from the VT_SITE environment variable (twin_pipeline.py sets it from `--site <name>`), default
muzium_perang. Defines SITE, TW (the twin folder), OUT (blender/out/<site>/, the build's working files) and everything
the site file defines; missing optional hooks become no-ops.
"""
import os as _os

ROOT = "/Users/izardy/Documents/virtualtourism"
SITE = _os.environ.get("VT_SITE", "muzium_perang")
_site_file = ROOT + "/blender/sites/" + SITE + ".py"
if not _os.path.isfile(_site_file):
    raise SystemExit("no site file " + _site_file + " (copy blender/sites/muzium_perang.py and edit it)")
exec(open(_site_file).read(), globals())
TW = ROOT + "/blender/" + TWIN_DIR
OUT = ROOT + "/blender/out/" + SITE
_os.makedirs(OUT, exist_ok=True)
for _hook in ("site_scan", "site_markers"):
    if _hook not in globals(): globals()[_hook] = lambda: None
if "hotspot_at" not in globals():
    def hotspot_at(slug): raise KeyError("HOTSPOTS[%r] is None but the site file has no hotspot_at()" % slug)
if "hotspot_extra" not in globals():
    def hotspot_extra(slug, rec): pass
for _k, _v in (("PROVISIONAL", set()), ("HOT_AT", {}), ("SEA_PREFIX", "Sea_"), ("SKIP_FILES", ("_V_vegetation",)),
               ("SPAWN_KEEP_CLEAR", None), ("ANCHOR_TREES", [])):
    globals().setdefault(_k, _v)
print("site:", SITE, "twin:", TW)
