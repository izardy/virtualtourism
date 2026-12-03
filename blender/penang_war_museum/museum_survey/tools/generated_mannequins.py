"""Generated soldier mannequins (Hyper3D Rodin Gen-2.5, 3 Dec 2026) in place of the scripted figures of soldier.py.

Reads museum_survey/assets_generated/<name>_hyper3d_pbr.glb (8000 triangles, one 2048 px PBR material each) and, for each
mannequin, decimates it to TRIS triangles, keeps only the base colour texture, shrunk to TEX px and packed into the plaza file (so a rebuild never needs the
download), drops the generator's square base, scales the figure to HEIGHT m, stands it on the plinth / log stump where the
scripted figure stood, facing the same way, and cuts it at the neck into the body and the head. The head keeps the name
anim_mannequin_head_<n> with its origin at the neck, so the app's Spooky mode can still turn it. The scripted body and head
are kept in PlazaSV_Hidden (restored by plaza_statue_sign.py / plaza_streetview.py, which rebuild them; run this after both).
Prompts and generation ids are in the survey (section 9) and the gaps file (3t).
  Blender -b --factory-startup site_structures/penang_war_museum_B03_B04_B06_entrance_plaza.blend --python generated_mannequins.py -- --save
then ground_pads.py, build_interiors.py and assemble_sitemap.py."""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(os.path.dirname(HERE), "assets_generated")
TEX = 512                                                       # texture size (the phone model's budget is tight)
TRIS = 2500                                                     # triangles per figure (8000 generated; the phone model is at its 20 MB budget)
# name: (scripted body, head node, pivot, feet height in the pivot frame, height in m)
FIG = {
    "statue_soldier": ("Statue_Figure", "anim_mannequin_head_1", "Statue_Pivot", None, 1.8),
    "counter_soldier": ("PlazaSV_CounterMannequin_Body", "anim_mannequin_head_2", "PlazaSV_CounterMannequin_Pivot", 0.42, 1.78),
}
HIDDEN = bpy.data.collections.get("PlazaSV_Hidden") or bpy.data.collections.new("PlazaSV_Hidden")
HIDDEN.use_fake_user = True


def hide(o):
    if HIDDEN in o.users_collection: return
    o["sv_cols"] = "|".join(c.name for c in o.users_collection)
    for c in list(o.users_collection): c.objects.unlink(o)
    HIDDEN.objects.link(o)


def load(name):
    path = os.path.join(GEN, name + "_hyper3d_pbr.glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    me_o = next(o for o in new if o.type == 'MESH')
    me = bpy.data.meshes.new_from_object(me_o)                   # plain mesh in the importer's world space (z up)
    me.transform(me_o.matrix_world)
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    return me


def base_colour_material(me, mname):
    """one material with only the base colour image, shrunk and packed"""
    src = me.materials[0]
    img = next((n.image for n in src.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "diffuse" in n.image.name.lower()),
               None) or next(n.image for n in src.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image)
    im = img.copy(); im.name = mname + "_basecolor"; im.scale(TEX, TEX); im.pack()
    for d in (bpy.data.materials,):
        if d.get(mname): d.remove(d[mname])
    m = bpy.data.materials.new(mname); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Roughness"].default_value = 0.75
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    me.materials.clear(); me.materials.append(m)


def drop_base(bm):
    """remove the generator's flat square base: faces whose whole island lies in the lowest 6 cm and spans the full width"""
    z0 = min(v.co.z for v in bm.verts)
    islands, seen = [], set()
    for f in bm.faces:
        if f in seen: continue
        stack, isl = [f], []
        while stack:
            g = stack.pop()
            if g in seen: continue
            seen.add(g); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: stack.append(h)
        islands.append(isl)
    dead = [isl for isl in islands if max(v.co.z for g in isl for v in g.verts) < z0 + 0.06 * 1.9]
    for isl in dead: bmesh.ops.delete(bm, geom=isl, context='FACES')
    return len(dead)


def neck_height(bm, top):
    """the narrowest horizontal slice between 80 % and 90 % of the height (the neck, under the helmet)"""
    best, bz = 1e9, top * 0.85
    for k in range(21):
        z = top * (0.80 + 0.005 * k)
        xs = [v.co.x for v in bm.verts if abs(v.co.z - z) < 0.01]; ys = [v.co.y for v in bm.verts if abs(v.co.z - z) < 0.01]
        if len(xs) < 6: continue
        w = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if w < best: best, bz = w, z
    return bz


for name, (body_n, head_n, piv_n, feet, height) in FIG.items():
    piv = bpy.data.objects[piv_n]
    old_b = bpy.data.objects.get(body_n)
    if feet is None:                                             # the statue stands on its plinth
        pl = bpy.data.objects["StatuePlinth"]; feet = pl.location.z + pl.dimensions.z / 2
    col = piv.users_collection[0]                                # the pivot's own collection (SignsAndStatue, TicketBooth)
    for o in [o for o in bpy.data.objects if o.get("generated") == name]:   # re-run safety: this script's own objects
        me_ = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me_ and me_.users == 0: bpy.data.meshes.remove(me_)
    old_h = bpy.data.objects.get(head_n) or bpy.data.objects.get(head_n + "_scripted")    # the scripted head
    me = load(name); base_colour_material(me, "Gen_" + name)
    bm = bmesh.new(); bm.from_mesh(me)
    print(name, "base islands removed:", drop_base(bm))
    bm.to_mesh(me); bm.free()
    tmp = bpy.data.objects.new("_dec", me); bpy.context.scene.collection.objects.link(tmp)
    md = tmp.modifiers.new("d", "DECIMATE"); md.ratio = min(1.0, TRIS / max(1, sum(len(p.vertices) - 2 for p in me.polygons)))
    bpy.context.view_layer.update(); me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True); me2.materials.clear(); me2.materials.append(me.materials[0]); bpy.data.meshes.remove(me); me = me2
    bm = bmesh.new(); bm.from_mesh(me)
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)]); hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    k = height / (hi.z - lo.z); cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    # glTF import: the generator's front (+z in glTF) becomes Blender -y, the same way the scripted figures face
    for v in bm.verts: v.co = Vector(((v.co.x - cx) * k, (v.co.y - cy) * k, (v.co.z - lo.z) * k + feet))
    top = max(v.co.z for v in bm.verts) - feet; nz = feet + neck_height(bm, top)
    hbm = bm.copy()
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, nz), plane_no=(0, 0, 1), clear_outer=True)
    bmesh.ops.bisect_plane(hbm, geom=hbm.verts[:] + hbm.edges[:] + hbm.faces[:], plane_co=(0, 0, nz), plane_no=(0, 0, 1), clear_inner=True)
    nx = sum(v.co.x for v in hbm.verts) / len(hbm.verts); ny = sum(v.co.y for v in hbm.verts) / len(hbm.verts)
    for v in hbm.verts: v.co -= Vector((nx, ny, nz))             # head origin at the neck
    bme = bpy.data.meshes.new(name + "_Body"); bm.to_mesh(bme); bm.free()
    hme = bpy.data.meshes.new(head_n); hbm.to_mesh(hme); hbm.free()
    for m_ in (bme, hme):
        m_.materials.append(me.materials[0])
        for p in m_.polygons: p.use_smooth = True
    bpy.data.meshes.remove(me)
    if old_b: hide(old_b)
    if old_h: old_h.name = head_n + "_scripted"; hide(old_h)
    bo = bpy.data.objects.new(name + "_Body", bme); col.objects.link(bo); bo.parent = piv; bo["generated"] = name
    ho = bpy.data.objects.new(head_n, hme); col.objects.link(ho); ho.parent = piv; ho.location = (nx, ny, nz); ho["generated"] = name
    assert ho.name == head_n and bo.name == name + "_Body", (ho.name, bo.name)
    print(name, "height", round(height, 2), "neck at", round(nz - feet, 2), "tris", len(bme.polygons) + len(hme.polygons))

for o in [o for o in bpy.data.objects if o.name.startswith("anim_mannequin_head_") and "_scripted." in o.name]:
    me_ = o.data; bpy.data.objects.remove(o, do_unlink=True)            # duplicates (plaza_streetview.py rebuilds the scripted head)
    if me_ and me_.users == 0: bpy.data.meshes.remove(me_)
for o in [o for o in bpy.data.objects if o.name.endswith("_scripted")]:
    hide(o)                                                            # restored to the scene by plaza_streetview.py's re-run safety
print("generated mannequins placed")
if "--save" in sys.argv:
    bpy.ops.wm.save_mainfile(); print("SAVED", bpy.data.filepath)
