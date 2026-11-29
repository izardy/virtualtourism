"""Visual review of EVERY structure: two exterior views (front 3/4 = door side, back 3/4) and one view inside every room,
labelled and tiled into contact sheets for a person (or agent) to inspect. Does not modify the .blend.
    blender -b penang_war_museum_sitemap.blend --python review_buildings.py -- <out_dir> [name_filter ...]
Writes <out_dir>/tiles/*.png and <out_dir>/sheet_NN.png (4 x 3 tiles each) + index.txt.
Automated checks (check_sitemap.py) catch measurable flaws; this catches what only eyes see: odd shapes, missing roofs
seen from outside, overlapping surfaces, wrong materials, unreadable layouts."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; FILT = a[1:]
TD = os.path.join(OUT, "tiles"); os.makedirs(TD, exist_ok=True)
sc = bpy.context.scene
try: sc.render.engine = 'BLENDER_EEVEE'
except TypeError: pass
try: sc.eevee.taa_render_samples = 8
except Exception: pass
W, H = 640, 420
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = 'PNG'
sc.render.use_stamp = True
for k in ("use_stamp_date", "use_stamp_time", "use_stamp_render_time", "use_stamp_frame", "use_stamp_camera", "use_stamp_lens",
          "use_stamp_scene", "use_stamp_filename", "use_stamp_memory", "use_stamp_hostname", "use_stamp_marker", "use_stamp_sequencer_strip"):
    if hasattr(sc.render, k): setattr(sc.render, k, False)
sc.render.use_stamp_note = True; sc.render.stamp_font_size = 13

cd = bpy.data.cameras.new("ReviewCam"); cam = bpy.data.objects.new("ReviewCam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_start = 0.05; cd.clip_end = 2000
ld = bpy.data.lights.new("ReviewLamp", 'POINT'); ld.energy = 300; ld.shadow_soft_size = 0.6
lamp = bpy.data.objects.new("ReviewLamp", ld); sc.collection.objects.link(lamp)
veg = [o for o in sc.objects if o.instance_type == 'COLLECTION' and "Vegetation" in o.name]
insts = [o for o in sc.objects if o.instance_type == 'COLLECTION']
owner_inst = {}


def top_root(o):
    while o.parent: o = o.parent
    return o


groups = {}
for inst in sc.objects:
    if inst.instance_type != 'COLLECTION' or "Vegetation" in inst.name or "Interiors" in inst.name: continue
    for o in inst.instance_collection.all_objects:
        if o.type == 'MESH': groups.setdefault(top_root(o), []).append(o); owner_inst[top_root(o)] = inst

tiles = []


def shoot(label, eye, tgt, lens, inside, keep=None):
    cam.location = eye; cam.rotation_euler = (tgt - eye).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    lamp.location = eye + (tgt - eye) * 0.4 + Vector((0, 0, 0.6)) if inside else Vector((0, 0, -9999))
    for v in insts:      # outside: show only this building's own file (no trees, no neighbours); inside: everything
        v.hide_render = (not inside) and v is not keep
    sc.render.stamp_note_text = label
    fn = os.path.join(TD, f"{len(tiles):03d}.png"); sc.render.filepath = fn
    bpy.ops.render.render(write_still=True); tiles.append((fn, label)); print("TILE", len(tiles) - 1, label, flush=True)


for rt, objs in sorted(groups.items(), key=lambda kv: kv[0].name):
    nm = rt.name.replace(" (approx. sketch position)", "").replace(" (placeholder)", "")
    if FILT and not any(f in nm for f in FILT): continue
    if "(site_coords)" in rt.name or "(draped)" in rt.name:
        # long draped things: review from the middle of their extent
        pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    else:
        pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2; rad = max(2.5, (hi - lo).length / 2)
    R = rt.matrix_world.to_3x3()
    for side, d in (("front", Vector((0.75, -1.0, 0.6))), ("back", Vector((-0.75, 1.0, 0.6))),
                    ("left", Vector((-1.0, -0.45, 0.55))), ("right", Vector((1.0, 0.45, 0.55)))):
        dd = (R @ d).normalized()
        shoot(f"{nm} | outside {side}", ctr + dd * rad * 2.1, ctr, 30, False, owner_inst.get(rt))
    for o in objs:
        if not (o.name.endswith("_Floor") or "Interior_Floor" in o.name) or "Trench" in o.name: continue
        lv = [v.co for v in o.data.vertices]; x0, x1 = min(v.x for v in lv), max(v.x for v in lv); y0, y1 = min(v.y for v in lv), max(v.y for v in lv); zt = max(v.z for v in lv)
        M = o.matrix_world; span = min(x1 - x0, 7.0)
        eye = M @ Vector((x0 + 0.3, y0 + 0.3, zt + 1.6)); tgt = M @ Vector((x0 + span * 0.7, y1, zt + 0.8))
        eye2 = M @ Vector((x1 - 0.3, y1 - 0.3, zt + 1.6)); tgt2 = M @ Vector((x1 - span * 0.7, y0, zt + 0.8))     # opposite corner
        if (x1 - x0) * (y1 - y0) < 16 or "Pill" in o.name:      # small / round rooms: stand in the middle, look both ways
            cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
            eye = M @ Vector((cx_, cy_ - 0.3, zt + 1.5)); tgt = M @ Vector((cx_ + 0.6, y1, zt + 0.6))
            eye2 = M @ Vector((cx_, cy_ + 0.3, zt + 1.5)); tgt2 = M @ Vector((cx_ - 0.6, y0, zt + 0.6))
        lab = o.name.replace(rt.name.split(' ')[0], '').strip('_') or o.name
        shoot(f"{nm} | inside {lab} A", eye, tgt, 16, True); shoot(f"{nm} | inside {lab} B", eye2, tgt2, 16, True)

# contact sheets 4 x 3
cols, rows = 4, 3
for s in range(0, len(tiles), cols * rows):
    sheet = np.ones((rows * H, cols * W, 4), dtype=np.float32)
    for k, (fn, label) in enumerate(tiles[s:s + cols * rows]):
        img = bpy.data.images.load(fn); px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
        r, c = divmod(k, cols); y0 = (rows - 1 - r) * H
        sheet[y0:y0 + img.size[1], c * W:c * W + img.size[0]] = px[:H, :W]; bpy.data.images.remove(img)
    out = bpy.data.images.new("sheet", cols * W, rows * H, alpha=True); out.pixels = sheet.ravel()
    out.filepath_raw = os.path.join(OUT, f"sheet_{s // (cols * rows):02d}.png"); out.file_format = 'PNG'; out.save(); bpy.data.images.remove(out)
with open(os.path.join(OUT, "index.txt"), "w") as f:
    for i, (fn, label) in enumerate(tiles): f.write(f"sheet_{i // (cols * rows):02d} tile {i % (cols * rows):2d} (row {i % (cols * rows) // cols}, col {i % cols}): {label}\n")
print("SHEETS", (len(tiles) + cols * rows - 1) // (cols * rows), "TILES", len(tiles))
