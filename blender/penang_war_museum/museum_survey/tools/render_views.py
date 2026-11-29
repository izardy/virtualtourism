"""Render the site-map cameras and eye-level views inside / at enterable buildings (does not save the .blend).
blender -b penang_war_museum_sitemap.blend --python render_views.py -- <out_dir> [sitemap] [interiors] [furnished]
furnished: one view per furnished room, from the room's front corner at eye height towards the back wall."""
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; what = a[1:] or ["sitemap", "interiors"]
ONLY = [w[5:] for w in what if w.startswith("only=")]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
try: sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    try: sc.render.engine = 'BLENDER_EEVEE'
    except TypeError: pass
sc.render.image_settings.file_format = 'PNG'


def render(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); print("RENDERED", path)


if "sitemap" in what:
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    for cam, fn in (("Cam_Oblique_FromNorthEast", "sitemap3d_terrain_oblique_NE.png"), ("Cam_TopDown_NorthUp", "sitemap3d_terrain_topdown.png"),
                    ("Cam_Oblique_FromSea_SouthEast", "sitemap3d_terrain_from_sea_SE.png")):
        sc.camera = bpy.data.objects[cam]; render(os.path.join(OUT, fn))

if "interiors" in what:
    sc.render.resolution_x, sc.render.resolution_y = 1000, 650
    inst_objs = {o.name: o for inst in sc.objects if inst.instance_type == 'COLLECTION' for o in inst.instance_collection.all_objects}
    cd = bpy.data.cameras.new("EyeCam"); cd.lens = 18; cd.clip_start = 0.05; cam = bpy.data.objects.new("EyeCam", cd); sc.collection.objects.link(cam); sc.camera = cam
    ld = bpy.data.lights.new("RoomLight", 'POINT'); ld.energy = 250; ld.shadow_soft_size = 0.5
    lamp = bpy.data.objects.new("RoomLight", ld); sc.collection.objects.link(lamp)
    # (walls object, camera in the object's local frame, look-at in local frame, file name)
    SHOTS = [("B07_Cafe_Walls", (3.5, 3.4, 1.6), (-2.5, -1.5, 1.2), "interior_B07_cafe_souvenir.png"),
             ("B08_Toilets_Walls", (-2.6, -0.2, 1.6), (-1.8, -2.5, 1.0), "interior_B08_toilets.png"),
             ("B15_Barrack_Walls", (5.0, 2.6, 1.95), (-3.0, -2.0, 1.3), "interior_B15_blue_barrack.png"),
             ("R29_BarrelVault", (1.2, 2.4, 1.6), (0.0, -3.5, 1.1), "interior_R29_ammunition_chamber.png"),
             ("BldgBody_Walls", (7.6, 20.0, 1.6), (3.6, 15.5, 1.1), "interior_B03_ticket_office.png"),
             ("R15_Indian_other_ranks_1_1A_Storey1_Walls", (-5.5, 3.0, 1.6), (-3.0, -1.0, 1.1), "interior_R15_colonnade_barrack.png"),
             ("R01_Pill_box_Body", (0.6, 0.6, 1.4), (2.2, 0.0, 1.3), "interior_R01_pillbox.png"),
             ("S5_ExhibitionHall_Walls", (4.0, 4.5, 1.6), (-4.5, -6.0, 1.1), "interior_S5_hall_placeholder.png"),
             ("B07_Cafe_Walls", (1.0, -15.0, 3.2), (0.0, 1.5, 1.0), "exterior_B07_cafe_on_ground.png"),
             ("R29_BarrelVault", (0.8, -5.0, 1.7), (0.0, 0.0, 1.2), "exterior_R29_tunnel_entrance_from_walkway.png"),
             ("R29_BarrelVault", (0.3, -2.2, 1.6), (0.0, 2.9, 1.3), "interior_R29_chamber_from_door.png"),
             ("R15_Indian_other_ranks_1_1A_Storey1_Walls", (4.0, -11.0, 3.5), (0.0, 0.0, 2.5), "exterior_R15_colonnade_front.png")]
    for nm, cl, ll, fn in SHOTS:
        if ONLY and not any(k in fn for k in ONLY): continue
        o = inst_objs.get(nm)
        if not o: print("MISSING", nm); continue
        M_ = (o.parent.matrix_world if o.parent else o.matrix_world)
        cam.location = M_ @ Vector(cl); tgt = M_ @ Vector(ll)
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        lamp.location = M_ @ Vector((cl[0] * 0.5, cl[1] * 0.5, 2.3)) if not fn.startswith("exterior") else Vector((0, 0, -9999))
        render(os.path.join(OUT, fn))

if "furnished" in what:
    sc.render.resolution_x, sc.render.resolution_y = 1000, 650
    inst_objs = {o.name: o for inst in sc.objects if inst.instance_type == 'COLLECTION' for o in inst.instance_collection.all_objects}
    cam = bpy.data.objects.get("EyeCam")
    if cam is None:
        cd = bpy.data.cameras.new("EyeCam"); cd.lens = 16; cd.clip_start = 0.05; cam = bpy.data.objects.new("EyeCam", cd); sc.collection.objects.link(cam)
    sc.camera = cam
    lamp = bpy.data.objects.get("RoomLight")
    if lamp is None:
        ld = bpy.data.lights.new("RoomLight", 'POINT'); ld.energy = 300; ld.shadow_soft_size = 0.6
        lamp = bpy.data.objects.new("RoomLight", ld); sc.collection.objects.link(lamp)
    ROOMS = [("BldgBody_Floor", "B03_ticket_office_counter", (8.0, 20.6, 1.6), (4.0, 13.0, 1.0)),
             ("BldgBody_Floor", "B03_ticket_office_flags", (4.2, 12.3, 1.6), (8.4, 10.5, 1.0)),
             ("BldgBody_Floor", "B03_ticket_office_office", (4.1, 21.4, 1.6), (8.0, 26.6, 1.0)), ("B07_Cafe_Floor", "B07_cafe"), ("B15_Barrack_Floor", "B15_blue_barrack"),
             ("R29_UG_Chamber_Floor", "R29_ammunition_chamber"), ("R12_Cook_house_Storey1_Floor", "R12_cook_house"),
             ("R11_Intelligence_room_Storey1_Floor", "R11_intelligence_room"), ("R09_Medical_infirmary_store_dressing_Storey1_Floor", "R09_infirmary"),
             ("R10_British_officer_1_2_dining_Storey1_Floor", "R10_officers_dining"), ("R15_Indian_other_ranks_1_1A_Storey1_Floor", "R15_barrack_ground"),
             ("R15_Indian_other_ranks_1_1A_Storey2_Floor", "R15_barrack_upper"), ("R35_Armoury_Floor", "R35_armoury"),
             ("R01_Pill_box_Floor", "R01_pillbox"), ("S5_ExhibitionHall_Floor", "S5_exhibition_hall"), ("R08_Underground_communication_centre_Tunnel_Floor", "R08_comms_tunnel")]
    for entry in ROOMS:
        fn_, label = entry[0], entry[1]
        o = inst_objs.get(fn_)
        if not o: print("MISSING", fn_); continue
        lv = [v.co for v in o.data.vertices]; x0, x1 = min(v.x for v in lv), max(v.x for v in lv); y0, y1 = min(v.y for v in lv), max(v.y for v in lv)
        zt = max(v.z for v in lv); M_ = o.matrix_world
        span = min(x1 - x0, 7.0)
        cam.location = M_ @ Vector((x0 + 0.35, y0 + 0.35, zt + 1.6))
        tgt = M_ @ Vector((x0 + span * 0.65, y1, zt + 0.7))
        if len(entry) == 4: cam.location, tgt = M_ @ Vector(entry[2]), M_ @ Vector(entry[3])
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        lamp.location = M_ @ Vector((x0 + span * 0.5, (y0 + y1) / 2, zt + 2.3))
        render(os.path.join(OUT, f"furnished_{label}.png"))
