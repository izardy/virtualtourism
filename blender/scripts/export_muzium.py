"""Export the destination's scene to GLB (run inside Blender after twin_build.py and place_props.py).

Writes blender/out/<site>/<site>_raw.glb and saves blender/src/<site>.blend. Optimize afterwards with blender/scripts/optimize_glb.sh.
Excludes: TEMPLATES collection (hidden), preview camera, lights.
"""
import bpy, os

ROOT = "/Users/izardy/Documents/virtualtourism"
exec(open(ROOT + "/blender/scripts/site_config.py").read(), globals())  # SITE, OUT and the site file's settings
GLB = globals().get("EXPORT_OUT", OUT + "/" + SITE + "_raw.glb")   # export_mobile.py sets EXPORT_OUT
SAVE_BLEND = globals().get("SAVE_BLEND", True)
os.makedirs(os.path.dirname(GLB), exist_ok=True)

cam = bpy.data.objects.get("prevcam")
if cam: bpy.data.objects.remove(cam, do_unlink=True)

# make sure templates are hidden so they are not exported
t = bpy.data.collections.get("TEMPLATES")
if t:
    t.hide_viewport = True
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.name == "TEMPLATES": lc.exclude = True

for o in bpy.context.view_layer.objects: o.select_set(False)
kw = dict(filepath=GLB, export_format="GLB", use_visible=True, export_apply=True, export_yup=True,
          export_cameras=False, export_lights=False, export_extras=True,
          export_image_format="JPEG", export_image_quality=82, export_texture_dir="",
          export_materials="EXPORT", export_normals=True, export_texcoords=True)
props = {p.identifier for p in bpy.ops.export_scene.gltf.get_rna_type().properties}
if "export_vertex_color" in props: kw["export_vertex_color"] = "ACTIVE"          # the terrain and walls carry shading in COLOR_0
if "export_active_vertex_color_when_no_material" in props: kw["export_active_vertex_color_when_no_material"] = True
bpy.ops.export_scene.gltf(**kw)
print("exported", GLB, round(os.path.getsize(GLB) / 1e6, 1), "MB")
if SAVE_BLEND:
    os.makedirs(ROOT + "/blender/src", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/blender/src/" + SITE + ".blend")
