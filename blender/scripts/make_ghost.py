"""Web asset for Spooky mode's apparition: app/static/models/ghost_sentinel.glb (not part of any site's model).

Source: "The Headless Sentinel", generated with Hyper3D Rodin Gen-2.5 from a text prompt (3 Dec 2026, generation
56d4fc4e-af33-4dba-b3bb-191d8e17e055; prompt in app/static/images/CREDITS.md). The download (8000 triangles, 2048 px PBR,
about 10 MB) is a raw asset and stays out of git, next to the twin's other generated models.
This script drops the generator's square base, decimates the figure to TRIS triangles, keeps only the base colour at TEX px,
stands it with its feet at the origin, facing +z in glTF (the viewer turns it toward the visitor), 1.85 m tall, and writes
blender/out/ghost_sentinel_raw.glb. Then compress it:
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/scripts/make_ghost.py
  npx --yes @gltf-transform/cli webp blender/out/ghost_sentinel_raw.glb /tmp/ghost_w.glb
  npx --yes @gltf-transform/cli draco /tmp/ghost_w.glb app/static/models/ghost_sentinel.glb
The look (see-through, faint glow, mist) is made in the browser by Haunting.js, not baked here."""
import bpy, bmesh, os

SRC = os.path.expanduser("~/Desktop/blender/penang_war_museum/museum_survey/assets_generated/headless_sentinel_hyper3d_pbr.glb")
OUT = "/Users/izardy/Documents/virtualtourism/blender/out/ghost_sentinel_raw.glb"
TRIS, TEX, HEIGHT = 3000, 512, 1.85

bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
ob = next(o for o in bpy.data.objects if o.type == 'MESH')
me = bpy.data.meshes.new_from_object(ob); me.transform(ob.matrix_world)
src_mat = ob.data.materials[0]
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

bm = bmesh.new(); bm.from_mesh(me)
z0 = min(v.co.z for v in bm.verts); seen = set(); dead = []
for f in bm.faces:                                               # the generator's flat base: islands in the lowest 11 cm
    if f in seen: continue
    stack, isl = [f], []
    while stack:
        g = stack.pop()
        if g in seen: continue
        seen.add(g); isl.append(g); stack += [h for e in g.edges for h in e.link_faces if h not in seen]
    if max(v.co.z for g in isl for v in g.verts) < z0 + 0.11: dead += isl
bmesh.ops.delete(bm, geom=list(set(dead)), context='FACES')
lo = [min(v.co[i] for v in bm.verts) for i in range(3)]; hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
k = HEIGHT / (hi[2] - lo[2]); cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
for v in bm.verts: v.co = ((v.co.x - cx) * k, (v.co.y - cy) * k, (v.co.z - lo[2]) * k)
bm.to_mesh(me); bm.free()

ob = bpy.data.objects.new("ghost_sentinel", me); bpy.context.scene.collection.objects.link(ob)
md = ob.modifiers.new("d", "DECIMATE"); md.ratio = min(1.0, TRIS / sum(len(p.vertices) - 2 for p in me.polygons))
img = next((n.image for n in src_mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "diffuse" in n.image.name.lower()), None)
img.scale(TEX, TEX); img.name = "ghost_sentinel_basecolor"
m = bpy.data.materials.new("ghost_sentinel"); m.use_nodes = True; nt = m.node_tree
b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
me.materials.clear(); me.materials.append(m)
for p in me.polygons: p.use_smooth = True
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=False, export_apply=True, export_image_format='JPEG')
print("ghost written", OUT, "triangles", sum(len(p.vertices) - 2 for p in bpy.data.objects["ghost_sentinel"].evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons))
