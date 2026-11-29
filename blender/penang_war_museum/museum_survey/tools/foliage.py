"""Foliage helpers for distant viewing (used by build_vegetation.py).
boost_leaf_alpha(): keep alpha-card leaves opaque when mipmapping averages them at distance.
add_canopy_fill(): low-poly crown volumes inside a far-LOD tree so the crown reads full from the site-map cameras;
    they fade out within 25 m of the camera (camera View Distance), so up close the tree shows only real leaves."""
import bpy, bmesh, random
from mathutils import Vector

def boost_leaf_alpha(mat, k=3.0):
    """Mipmapping averages leaf-card alpha at distance and dithered transparency then drops most leaves:
    stretch alpha so anything above 1/k is opaque."""
    if not mat or not mat.use_nodes: return False
    nt = mat.node_tree
    for l in list(nt.links):
        if l.to_socket.name == "Alpha" and l.from_node.type == 'TEX_IMAGE' and "alpha" in (l.from_node.image.name.lower() if l.from_node.image else ""):
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.name = "LeafAlphaBoost"; mr.inputs["From Max"].default_value = 1.0 / k; mr.clamp = True
            src, dst = l.from_socket, l.to_socket; nt.links.remove(l)
            nt.links.new(src, mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], dst)
            return True
    return False

def canopy_material():
    m = bpy.data.materials.get("CanopyFill_FarLOD")
    if m: return m
    m = bpy.data.materials.new("CanopyFill_FarLOD"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links.new
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.8
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 14.0; nz.inputs["Detail"].default_value = 6
    L(tc.outputs["Object"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.012, 0.025, 0.008, 1); cr.color_ramp.elements[1].color = (0.06, 0.09, 0.03, 1)
    L(nz.outputs["Fac"], cr.inputs[0]); L(cr.outputs[0], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.0; L(nz.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    # far-LOD only: fade the volumes out as the camera comes close (gone by 25 m), so up close only the real leaf cards
    # and branches show and the crown never looks like green balloons; from the site-map cameras the crown stays full
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    cam = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange"); mr.name = "CanopyFillFade"
    mr.inputs["From Min"].default_value = 15.0; mr.inputs["From Max"].default_value = 25.0; mr.clamp = True
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L(cam.outputs["View Distance"], mr.inputs["Value"]); L(mr.outputs["Result"], mx.inputs["Fac"])
    L(tr.outputs[0], mx.inputs[1]); L(b.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"): m.surface_render_method = 'DITHERED'
    else: m.blend_method = 'HASHED'
    if hasattr(m, "shadow_method"): m.shadow_method = 'HASHED'
    m.diffuse_color = (0.08, 0.13, 0.04, 0.0)   # Solid view draws leaf cards as full quads (crowns look full): hide the volumes there
    return m

def add_canopy_fill(mesh, leaf_idx, k=9, shrink=0.68, seed=3):
    """Cluster the leaf-card centres (k-means) and add one low-poly ellipsoid per cluster inside the crown."""
    rnd = random.Random(seed)
    cs = [p.center.copy() for p in mesh.polygons if p.material_index in leaf_idx]
    if len(cs) < k: return 0
    cent = rnd.sample(cs, k)
    for _ in range(12):
        groups = [[] for _ in range(k)]
        for c in cs: groups[min(range(k), key=lambda i: (c - cent[i]).length_squared)].append(c)
        cent = [sum(g, Vector()) / len(g) if g else cent[i] for i, g in enumerate(groups)]
    mat = canopy_material()
    if mat.name not in [m.name for m in mesh.materials if m]: mesh.materials.append(mat)
    mi = [m.name if m else "" for m in mesh.materials].index(mat.name)
    bm = bmesh.new(); bm.from_mesh(mesh); n = 0
    for g, c in zip(groups, cent):
        if len(g) < 12: continue
        rad = [max(0.25, (sum((p[i] - c[i]) ** 2 for p in g) / len(g)) ** 0.5 * 1.7 * shrink) for i in range(3)]
        r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in r["verts"]:                      # lumpy, not a smooth ball
            j = 1.0 + rnd.uniform(-0.28, 0.22)
            v.co = Vector((c.x + v.co.x * rad[0] * j, c.y + v.co.y * rad[1] * j, c.z + v.co.z * rad[2] * j))
        for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mi; f.smooth = True
        n += 1
    bm.to_mesh(mesh); bm.free()
    return n
