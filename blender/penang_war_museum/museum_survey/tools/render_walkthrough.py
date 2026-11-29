"""Eye-level walk-through renders along a route, with cameras given in a structure root's LOCAL frame.
    blender -b penang_war_museum_sitemap.blend --python render_walkthrough.py -- <out_dir>
Edit ROUTES for a new site: (root name prefix, [(label, eye_local, target_local, lens), ...]). Does not save the .blend."""
import bpy, sys, os
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
try: sc.render.engine = 'BLENDER_EEVEE'
except TypeError: pass
try: sc.eevee.taa_render_samples = 32
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1000, 650
sc.render.image_settings.file_format = 'PNG'
cd = bpy.data.cameras.new("WalkCam"); cam = bpy.data.objects.new("WalkCam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.clip_start = 0.03; cd.clip_end = 2000

roots = {}
for inst in sc.objects:
    if inst.instance_type == 'COLLECTION':
        for o in inst.instance_collection.all_objects:
            if o.parent is None and o.type == 'EMPTY': roots[o.name] = o

ROUTES = [
    ("R29_AmmunitionTunnelEntrance_Root", [
        ("01_walkway_to_tunnel_door", (0.8, -5.2, 1.6), (0.0, -2.9, 1.2), 22),
        ("02_passage_from_door", (0.15, -2.4, 1.6), (0.0, 7.0, 1.2), 18),
        ("03_under_hill_road_shaft", (0.0, 4.2, 1.5), (0.0, 5.3, 4.5), 16),
        ("04_chamber_from_passage", (0.3, 7.4, 1.6), (0.0, 12.8, 1.0), 16),
        ("05_chamber_back_wall_escape_and_hoist", (-0.4, 8.6, 1.6), (0.0, 12.85, 1.1), 16),
        ("06_hoist_chute_looking_up", (-1.3, 12.2, 1.0), (-1.3, 16.5, 3.9), 18),
        ("07_escape_shaft_stair_up", (1.3, 13.4, 1.6), (1.3, 17.8, 3.8), 16),
        ("08_rock_cutting_from_shaft_top", (1.3, 15.6, 5.1), (1.3, 21.0, 5.0), 18),
        ("09_rock_cutting_from_surface", (1.3, 22.5, 6.9), (1.3, 15.5, 3.6), 20),
        ("10_hill_road_shaft_enclosure", (3.5, 2.0, 4.6), (0.0, 5.2, 3.2), 22),
        ("11_hillside_overview", (9.0, -4.0, 11.0), (0.0, 11.0, 3.0), 24),
    ]),
    ("R08_Underground_communication_centre", [
        ("12_R08_portal_to_corridor_grille", (0.3, -1.3, 1.6), (0.0, 5.0, 1.1), 18),
    ]),
]
for prefix, shots in ROUTES:
    rt = next((r for n, r in roots.items() if n.startswith(prefix)), None)
    if rt is None: print("MISSING root", prefix); continue
    M = rt.matrix_world
    for label, eye, tgt, lens in shots:
        e, t = M @ Vector(eye), M @ Vector(tgt)
        cam.location = e; cam.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
        sc.render.filepath = os.path.join(OUT, label + ".png"); bpy.ops.render.render(write_still=True); print("RENDERED", label, flush=True)
