"""Bake downloaded Poly Haven models into ONE props library of plain meshes (no rigs, no modifiers, no node groups).
Loading many Poly Haven files in one Blender process crashed Blender 5.3, so each asset is baked in its own process:

  for id in <ids>: blender -b --factory-startup --python bake_props.py -- one   <download_dir> <id> <tmp_dir>/<id>.blend
                   blender -b --factory-startup --python bake_props.py -- merge <tmp_dir> <out.blend>

<download_dir>/<id>/<id>.blend (+ textures), as fetched from api.polyhaven.com/files/<id> (format "blend", resolution 1k).
Each asset becomes mesh "PH_<id>" with its origin at the bottom centre, so builders can stand it on a floor.
Check the printed dimensions: some source files hold several variants side by side (ONLY picks one) or have a wrong
scale (SKIP them and use something else)."""
import bpy, bmesh, os, sys
from mathutils import Matrix
ONLY = {"vintage_suitcase": "_01"}          # file holds two suitcases side by side: keep variant 01
SKIP = {"WoodenChair_01"}                    # source mesh is 2.27 m tall (scale error): replaced by a procedural chair
a = sys.argv[sys.argv.index("--") + 1:]; mode = a[0]
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

if mode == "one":
    DL, aid, OUT = a[1], a[2], a[3]
    if aid in SKIP: raise SystemExit("SKIPPED " + aid)
    with bpy.data.libraries.load(os.path.join(DL, aid, aid + ".blend"), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if aid not in ONLY or ONLY[aid] in n]
    objs = [o for o in dst.objects if o]
    for o in objs: sc.collection.objects.link(o)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new(); mats = []
    for o in objs:
        if o.type != 'MESH': continue
        me = o.evaluated_get(dg).to_mesh()
        remap = []
        for i in range(max(1, len(o.material_slots))):
            m = o.material_slots[i].material if i < len(o.material_slots) else None   # Poly Haven links materials to the OBJECT
            if m is None and i < len(me.materials): m = me.materials[i]
            if m not in mats: mats.append(m)
            remap.append(mats.index(m))
        t = bmesh.new(); t.from_mesh(me); t.transform(o.matrix_world)
        for fc in t.faces: fc.material_index = remap[fc.material_index] if remap else 0
        tm = bpy.data.meshes.new("t"); t.to_mesh(tm); t.free(); bm.from_mesh(tm); bpy.data.meshes.remove(tm)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
    bm.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
    me = bpy.data.meshes.new("PH_" + aid); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    me.use_fake_user = True
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_recursive=True)
    for img in bpy.data.images:                 # pack every texture explicitly and fail loudly if one is missing
        if img.source == 'FILE' and not img.packed_file:
            img.filepath = bpy.path.abspath(img.filepath, library=img.library); img.pack()
    print("TEXTURES", aid, sum(1 for i in bpy.data.images if i.packed_file), "packed,",
          "materials", [m.name if m else None for m in mats])
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("BAKED PH_%s dims %.2f x %.2f x %.2f m faces %d" % (aid, max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs), len(me.polygons)))

elif mode == "merge":
    D, OUT = a[1], a[2]
    if os.path.exists(OUT): raise SystemExit("REFUSING to overwrite " + OUT)
    for f in sorted(os.listdir(D)):
        if not f.endswith(".blend"): continue
        with bpy.data.libraries.load(os.path.join(D, f), link=False) as (src, dst):
            dst.meshes = [n for n in src.meshes if n.startswith("PH_")]
        for m in dst.meshes: m.use_fake_user = True
    for lib in list(bpy.data.libraries): bpy.data.libraries.remove(lib)
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("SAVED", OUT, len([m for m in bpy.data.meshes if m.name.startswith("PH_")]), "props")
