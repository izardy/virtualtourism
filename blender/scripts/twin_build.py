"""Build the web scene from the Penang War Museum digital twin (blender/penang_war_museum, see blender/reproduce.md).

First step of the pipeline (replaced the old sketch-map builder build_muzium.py on 2026-11-27; that was removed 30 Nov). Run in background Blender through
twin_pipeline.py, or inside Blender:
    exec(open("/Users/izardy/Documents/virtualtourism/blender/scripts/twin_build.py").read())

What it does
1. Reads penang_war_museum_sitemap.blend only to learn where each linked structure collection is instanced, and to take
   the calibrated terrain (SRTM + Street View) and the sea plane. The twin's files are never written.
2. Appends the structure collections from site_structures/*.blend (all except the vegetation file and the stand-alone
   pill box files PB1-PB4), applies the instance placement, and turns everything 180 deg about z: the twin's frame
   is x = -E, y = -N (gate front = origin, model built facing -y); the web scene uses x = E (east), y = N (north),
   z up, so glTF stays x east, y up, z south as the viewer expects.
3. Drops the twin's own heavy vegetation (46M triangles) and the baked Poly Haven trees in the entrance plaza (their
   positions are kept for hero trees); decimates the other heavy plaza assets (potted plants, stumps, cannon).
4. Bakes every mesh (modifiers applied, text converted) and merges faces by role and material:
   floor_twin_* = upward faces within 0.6 m of the ground on objects larger than 2 m2 (walkable),
   deco_text_* = sign and plaque lettering, one small mesh each and never decimated, so it stays readable after
   optimize_glb.sh (its simplify error is relative to each mesh's size),
   struct_twin_* = the rest of large objects (colliders), deco_twin_* = small items, signs, flags, plants.
   Procedural twin materials become the scene's Poly Haven materials by name (concrete, brick, timber, zinc, paving,
   soil, grass, camouflage) with box-mapped UVs; others keep their colour (procedural colour ramps flattened for glTF).
5. Terrain -> ground_terrain with the Poly Haven forest-floor material (the Google satellite drape is not shipped).
6. Writes the markers the app needs: spawn (outside the gate), hotspot_<slug> for the 10 stories, loc_<id> for every
   row of the twin's points CSV, the memorial plaque marker (the twin builds the memorial since 2026-11-29), blender/out/hotspots.json, site_points.json and
   fixtures.json (tree exclusion zones and the plaza's tree spots for place_props.py).
"""
import bpy, bmesh, csv, json, math, os, glob
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = "/Users/izardy/Documents/virtualtourism"
TEX = ROOT + "/blender/assets/polyhaven/textures"
TW = ROOT + "/blender/penang_war_museum"
SITEMAP = TW + "/penang_war_museum_sitemap.blend"
CSV = TW + "/museum_survey/penang_war_museum_sitemap_points.csv"
R180 = Matrix.Rotation(math.pi, 4, "Z")

# ---------------------------------------------------------------- 1. instance placements, terrain and sea from the site map
bpy.ops.wm.read_homefile(use_empty=True)
with bpy.data.libraries.load(SITEMAP, link=False) as (src, dst):
    dst.objects = [n for n in src.objects]
INST, TERR, SEA = {}, None, None
for o in dst.objects:
    if o is None: continue
    if o.type == "EMPTY" and o.instance_type == "COLLECTION" and o.instance_collection:
        INST[o.instance_collection.name.split(".")[0]] = o.matrix_basis.copy()      # (matrix_world is stale until linked)
    elif o.name.startswith("PWM_Terrain"): TERR = o
    elif o.name.startswith("Sea_"): SEA = o
for o in list(bpy.data.objects):
    if o not in (TERR, SEA): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for lib in list(bpy.data.libraries): bpy.data.libraries.remove(lib)
SEA_Z = (SEA.matrix_basis.translation.z if SEA else -68.3)
print("instances in the site map:", sorted(INST), "sea z", round(SEA_Z, 2))

scene = bpy.context.scene
scene["twin"] = True; scene["sea_z"] = SEA_Z; scene["layout_rot"] = 0.0
exec(open(ROOT + "/blender/scripts/scene_lib.py").read(), globals())          # MATS, TILE, uv_box

# ---------------------------------------------------------------- 2. append the structure collections
SKIP_FILES = ("_V_vegetation", "_PB1_", "_PB2_", "_PB3_", "_PB4_")   # PB3/PB4: stand-alone copies; the map's pillboxes are in R_sketch_relics
STRUCT_OBJS = []
for path in sorted(glob.glob(TW + "/site_structures/*.blend")):
    if any(k in path for k in SKIP_FILES): continue
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        names = [n for n in src.collections if n.split(".")[0] in INST]
        dst.collections = names
    for c in dst.collections:
        M = R180 @ INST.get(c.name.split(".")[0], Matrix())
        scene.collection.children.link(c)
        for o in c.all_objects:
            if o.parent is None: o.matrix_basis = M @ o.matrix_basis
            STRUCT_OBJS.append(o)
    print("appended", os.path.basename(path), [c.name for c in dst.collections])
for o in (TERR, SEA):
    if o:
        scene.collection.objects.link(o); o.matrix_basis = R180 @ o.matrix_basis
bpy.context.view_layer.update()

# root empties of every structure group: their positions include the twin's own corrections (relic_offsets.json,
# hand moves within survey accuracy), so markers and hotspots use them rather than the raw CSV rows
ROOTS, ROOT_MATS = {}, {}
for o in STRUCT_OBJS:
    if o.type == "EMPTY" and o.parent is None:
        ROOTS[o.name] = o.matrix_basis.translation.copy(); ROOT_MATS[o.name] = o.matrix_basis.copy()
ESCAPE_POS = None
# the escape route: inside the #29 ammunition chamber, beside the "Escape route to top" sign and the escape passage
_esc = next((o for o in STRUCT_OBJS if o.name.startswith("R29_UG_Chamber_Floor")), None)
if _esc is not None:
    _vs = [_esc.matrix_world @ v.co for v in _esc.data.vertices] if _esc.type == "MESH" else []
    if _vs: ESCAPE_POS = (sum(v.x for v in _vs) / len(_vs), sum(v.y for v in _vs) / len(_vs), max(v.z for v in _vs))
# the #29 doorway is about 0.8 m wide and the passage behind it turns, so the tour is routed through it by hand:
# 1.4 m in front of the threshold, the threshold, 1.4 m inside (direction from the threshold to the passage floor)
def _centroid(prefix):
    o = next((o for o in STRUCT_OBJS if o.name.startswith(prefix) and o.type == "MESH"), None)
    if o is None or not o.data.vertices: return None
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    return Vector((sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs), max(v.z for v in vs)))
ESCAPE_APPROACH = None
_th, _pf = _centroid("R29_Threshold_OpenCut"), _centroid("R29_UG_Passage_Floor")
if _th is not None and _pf is not None:
    _d = (_pf - _th); _d.z = 0; _d.normalize()
    ESCAPE_APPROACH = [[round(v, 2) for v in (_th - _d * 1.4)[:2]], [round(v, 2) for v in _th[:2]], [round(v, 2) for v in (_th + _d * 1.4)[:2]]]
print("roots:", len(ROOTS), sorted(ROOTS)[:200])

# movement aids for the viewer: crawl passages (floors named *Crawl*_Floor: the visitor crouches inside) and ladders
# (objects named *Ladder*: the visitor climbs). Read here, while the twin's objects still exist; written as empties later.
CRAWL_SEGS, LADDER_BOXES = [], []
for o in STRUCT_OBJS:
    if o.type != "MESH" or not o.data.vertices: continue
    nl = o.name.split(".")[0].lower()
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    if "crawl" in nl and nl.endswith("_floor"):
        cx, cy = sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs)
        sxx = sum((v.x - cx) ** 2 for v in vs); syy = sum((v.y - cy) ** 2 for v in vs); sxy = sum((v.x - cx) * (v.y - cy) for v in vs)
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy); dx, dy = math.cos(ang), math.sin(ang)   # the passage's long axis
        ts = [(v.x - cx) * dx + (v.y - cy) * dy for v in vs]; zt = max(v.z for v in vs)
        CRAWL_SEGS.append(((cx + dx * min(ts), cy + dy * min(ts), zt), (cx + dx * max(ts), cy + dy * max(ts), zt)))
    elif "ladder" in nl and "laddershaft" not in nl:                   # the ladder itself, not the shaft walls around it
        LADDER_BOXES.append((sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs), min(v.z for v in vs), max(v.z for v in vs), o.name))
print("crawls:", len(CRAWL_SEGS), "ladder parts:", [b[4] for b in LADDER_BOXES])
def root_pos(pid):
    for nm, p in ROOTS.items():
        if nm.startswith(pid + "_") or nm.startswith(pid + " "): return p
    return None

# ---------------------------------------------------------------- terrain: raycast helper and the walkable ground
dg = bpy.context.evaluated_depsgraph_get()
TERR.data.transform(TERR.matrix_world); TERR.matrix_world = Matrix()
tbm = bmesh.new(); tbm.from_mesh(TERR.data); TBVH = BVHTree.FromBMesh(tbm)
def ground(x, y):
    """Terrain height, or None where the twin cut the terrain away (under floors, in pits)."""
    hit = TBVH.ray_cast(Vector((x, y, 500.0)), Vector((0, 0, -1)), 2000.0)
    return hit[0].z if hit[0] else None
def ground_or(x, y, default):
    g = ground(x, y); return default if g is None else g
uv_box(tbm, TILE["ground"])
tbm.to_mesh(TERR.data); tbm.free()
TERR.data.materials.clear(); TERR.data.materials.append(MATS["ground"]); TERR.name = "ground_terrain"
for p in TERR.data.polygons: p.use_smooth = True
if SEA:
    SEA.name = "sea_water"; SEA.data.materials.clear(); SEA.data.materials.append(MATS["water"])
    SEA.scale = (4.0, 4.0, 1.0)                                         # a wider sea out to the fog
xs = [v.co.x for v in TERR.data.vertices]; ys = [v.co.y for v in TERR.data.vertices]
scene["bounds"] = [min(xs), min(ys), max(xs), max(ys)]

# ---------------------------------------------------------------- 3. vegetation in the plaza: keep spots, drop the meshes
TREE_SPOTS = []
for o in list(STRUCT_OBJS):
    if o.type == "MESH" and any(m and m.name.startswith("island_tree") for m in o.data.materials):
        p = o.matrix_world.translation; TREE_SPOTS.append([round(p.x, 2), round(p.y, 2)])
        STRUCT_OBJS.remove(o); bpy.data.objects.remove(o, do_unlink=True)
print("plaza trees replaced by hero-tree spots:", len(TREE_SPOTS))

# ---------------------------------------------------------------- 4. bake and merge
MATMAP = [  # (substring in the twin material name, lower case) -> scene material; first match wins
    ("weatheredconcrete", "conc_w"), ("greyconcrete", "conc_w"), ("concretepavement", "floor"), ("concrete", "conc_w"),
    ("facebrick", "redbrick"), ("brick", "redbrick"), ("rubble", "rock"), ("stone", "rock"),
    ("weatheredtimber", "wood"), ("darktimber", "wood"), ("timber", "wood"), ("logbark", "wood"), ("driftwood", "wood"),
    ("corrugatedzinc", "roof"), ("zincroof", "roof"), ("zinc", "roof"), ("rustyroof", "roof"),
    ("paving", "floor"), ("asphalt", "asphalt"), ("soil", "soil"), ("grass", "ground"), ("camo", "camo"),
]
KEEP_COLOUR = ("red", "teal", "green", "blue", "white", "black", "sign", "poster", "pennant", "banner", "notice")
def scene_mat(m):
    if m is None: return "conc_w"
    n = m.name.lower().split(".")[0]
    if any(k in n for k in ("_diff", "polyhaven")) or any(nd.type == "TEX_IMAGE" for nd in (m.node_tree.nodes if m.node_tree else [])):
        return m                                                       # Poly Haven asset with image textures: keep
    if "redpaving" in n: return m
    for k, v in MATMAP:
        if k in n: return v
    return m

def flatten(m):
    """glTF keeps only image textures: give a procedural base colour its colour-ramp average and unlink it."""
    if not m.node_tree: return
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf: return
    for sn in ("Base Color", "Roughness", "Normal"):
        s = bsdf.inputs.get(sn)
        if not s or not s.is_linked or s.links[0].from_node.type == "TEX_IMAGE": continue
        if sn == "Base Color":
            ramp = next((n for n in m.node_tree.nodes if n.type == "VALTORGB"), None)
            if ramp:
                els = ramp.color_ramp.elements; s.default_value = [sum(e.color[i] for e in els) / len(els) for i in range(3)] + [1]
        for l in list(s.links): m.node_tree.links.remove(l)

WALK_WORDS = ("floor", "stair", "steps", "step_", "landing", "flight", "plinth", "deck", "apron", "pitfloor", "driveway",
              "paving", "court", "opencut", "threshold", "verandah", "ramp", "kerb")
DECO_WORDS = ("flag", "sign", "board", "banner", "poster", "text", "letter", "pennant", "plaque", "lantern", "mannequin",
              "net", "vine", "bamboo", "plant", "fern", "shrub", "calathea", "anthurium", "pachira", "rock_moss", "lamp",
              "rope", "statue", "flashlight", "binocular", "crate", "box", "barrel", "jerrycan", "bench", "stool", "shell")
BUCKETS = {}
def bucket(role, key):
    k = (role, key)
    if k not in BUCKETS: BUCKETS[k] = bmesh.new()
    return BUCKETS[k]
def add_faces(src_bm, faces, dst_bm):
    uv_s = src_bm.loops.layers.uv.active; uv_d = dst_bm.loops.layers.uv.verify(); vmap = {}
    for f in faces:
        vs = []
        for v in f.verts:
            nv = vmap.get(v)
            if nv is None: nv = dst_bm.verts.new(v.co); vmap[v] = nv
            vs.append(nv)
        try: nf = dst_bm.faces.new(vs)
        except ValueError: continue
        nf.smooth = f.smooth
        if uv_s:
            for ls, ld in zip(f.loops, nf.loops): ld[uv_d].uv = ls[uv_s].uv

for m in {s.material for o in STRUCT_OBJS for s in getattr(o, "material_slots", []) if s.material}:
    if not isinstance(scene_mat(m), str): flatten(m)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def decimated(me, target):
    """Collapse-decimate a mesh to about `target` triangles (repeated, since thin tube furniture stops early)."""
    for _ in range(4):
        n = sum(len(p.vertices) - 2 for p in me.polygons)
        if n <= target * 1.5: break
        tmp = bpy.data.objects.new("_dec", me); scene.collection.objects.link(tmp)
        md = tmp.modifiers.new("d", "DECIMATE"); md.ratio = max(0.02, target / n); md.use_collapse_triangulate = True
        bpy.context.view_layer.update()
        me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp, do_unlink=True)
        if sum(len(p.vertices) - 2 for p in me2.polygons) >= n * 0.95: bpy.data.meshes.remove(me2); break
        bpy.data.meshes.remove(me); me = me2
    return me

# furniture from build_interiors.py (INT_*): many copies of the same Poly Haven prop, so each source mesh is decimated
# once and the copies stay linked duplicates (gltf-transform turns them into GPU instances, and the viewer culls them
# by distance with the other instanced props)
INT_MESH, INT_DONE, n_int = {}, set(), 0
for o in STRUCT_OBJS:
    if o.type == "MESH" and o.name.lower().startswith("int_") and not o.hide_render:
        key = o.data.name
        if key not in INT_MESH:
            INT_MESH[key] = decimated(bpy.data.meshes.new_from_object(o.evaluated_get(dg)), 700)
            INT_MESH[key].name = "int_" + key.split(".")[0]
        ob = bpy.data.objects.new("deco_int_" + key.split(".")[0][:40], INT_MESH[key]); ob.matrix_world = o.matrix_world.copy()
        scene.collection.objects.link(ob); INT_DONE.add(o.name); n_int += 1
print("interior props:", n_int, "copies of", len(INT_MESH), "meshes, triangles per set",
      sum(sum(len(p.vertices) - 2 for p in m.polygons) for m in INT_MESH.values()))

TWO_STOREY = {o.name.lower().split("_storey2")[0] for o in STRUCT_OBJS if "_storey2" in o.name.lower()}
ZONES, n_parts, heavy, n_text = [], 0, 0, 0
LETTER_WORDS = ("lettering", "_text", "signtext", "_board_no", "_board_rule", "plaquerule", "graffiti", "_symbol", "printlines")
for o in STRUCT_OBJS:
    if o.name in INT_DONE: continue
    if o.type not in ("MESH", "FONT", "CURVE") or o.hide_render or o.display_type in ("WIRE", "BOUNDS"): continue
    _nl = o.name.lower()
    if "opencut" in _nl and ("mouth" in _nl or "shaft" in _nl): continue   # marks where the twin cuts the terrain over a shaft: a hole, not a floor
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    nm = o.name.lower()
    if o.type == "FONT" or any(w in nm for w in LETTER_WORDS):
        # sign and plaque lettering: never decimated, and kept as its own small mesh, because optimize_glb.sh simplifies
        # with an error relative to each mesh's size (inside a site-wide deco mesh that is ~0.3 m and shreds the letters)
        me.transform(o.matrix_world)
        if me.polygons:
            ob = bpy.data.objects.new("deco_text_" + "".join(c if c.isalnum() else "_" for c in nm)[:50], me); scene.collection.objects.link(ob); n_text += 1
        else: bpy.data.meshes.remove(me)
        continue
    ntri = sum(len(p.vertices) - 2 for p in me.polygons)
    if ntri > 8000: me = decimated(me, 2500); heavy += 1                # heavy Poly Haven asset in the plaza
    me.transform(o.matrix_world)
    bm = bmesh.new(); bm.from_mesh(me)
    bm.normal_update()
    if not bm.verts: bm.free(); bpy.data.meshes.remove(me); continue
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)]); hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    size = hi - lo; area = size.x * size.y
    nm = o.name.lower()
    small = max(size.x, size.y) < 1.2 or size.z < 0.25
    walk = any(w in nm for w in WALK_WORDS) and not any(w in nm for w in ("handrail", "rail", "railing"))
    roofish = "roof" in nm or "ceiling" in nm         # RoofSlab_Floors: upper verandah floor + roof; only its lowest faces
    if roofish and nm.split("_roofslab")[0] not in TWO_STOREY: walk = False   # single storey: the slab is only a roof
    if nm.startswith("int_") or "door_open" in nm or "handrail" in nm:
        role = "deco"                                                  # furniture (build_interiors.py), open door leaves
    elif walk:
        role = "walk"                                                  # floors, stairs, landings, plinths, cut thresholds
    else:
        role = "deco" if (small or any(w in nm for w in DECO_WORDS) or o.type == "FONT") else "struct"
        if role == "struct" and size.z < 0.9 and area > 2.0: role = "flat"
    if role in ("struct", "flat", "walk") and area > 4.0:
        c = (lo + hi) / 2; ZONES.append([round(c.x, 2), round(c.y, 2), round(0.5 * math.hypot(size.x, size.y) + 2.0, 2)])
    groups = {}
    for f in bm.faces:
        mat = me.materials[f.material_index] if f.material_index < len(me.materials) else None
        key = scene_mat(mat)
        r = "deco" if role == "deco" else "struct"
        if role == "walk" and f.normal.z > 0.5 and (not roofish or f.calc_center_median().z < lo.z + 0.45): r = "floor"
        elif role in ("struct", "flat") and area > 2.0 and f.normal.z > 0.7:
            cz = f.calc_center_median()
            if cz.z - ground_or(cz.x, cz.y, lo.z) < 0.6: r = "floor"
        if role in ("flat", "walk") and r == "struct": r = "deco"        # slab edges and stair sides: walk on top, do not block
        groups.setdefault((r, key), []).append(f)
    for (r, key), fs in groups.items(): add_faces(bm, fs, bucket(r, key))
    bm.free(); bpy.data.meshes.remove(me); n_parts += 1

# remove the appended source objects and collections
for c in list(scene.collection.children): scene.collection.children.unlink(c)
for o in STRUCT_OBJS:
    try: bpy.data.objects.remove(o, do_unlink=True)
    except ReferenceError: pass
for c in list(bpy.data.collections): bpy.data.collections.remove(c)

n_obj = 0
for (role, key), bm in BUCKETS.items():
    if not bm.faces: bm.free(); continue
    mname = key if isinstance(key, str) else key.name.split(".")[0]
    name = {"floor": "floor_twin_", "struct": "struct_twin_", "deco": "deco_twin_"}[role] + mname.lower()
    bm.normal_update()
    if isinstance(key, str): uv_box(bm, TILE.get(key, 3.0))
    me = bpy.data.meshes.new(name + "_mesh"); bm.to_mesh(me); bm.free()
    me.materials.append(MATS[key] if isinstance(key, str) else key)
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); n_obj += 1
print("twin baked:", n_parts, "parts ->", n_obj, "objects;", heavy, "heavy assets decimated;", n_text, "lettering meshes kept whole")

# ---------------------------------------------------------------- 6. markers
# walkable surfaces as baked above (floors, stairs, decks, terrain): markers and pins sit on the floor actually under them
_wb = bmesh.new()
for _o in scene.collection.objects:
    if _o.type == "MESH" and (_o.name.startswith("floor_") or _o.name == "ground_terrain"):
        _me = _o.data.copy(); _me.transform(_o.matrix_world); _wb.from_mesh(_me); bpy.data.meshes.remove(_me)
WALK_BVH = BVHTree.FromBMesh(_wb); _wb.free()
def walk_z(x, y, from_z, reach=40.0):
    """Highest walkable surface below from_z at (x, y); a miss looks 0.3 m around (doorway gaps), as the viewer does."""
    best = None
    for k, (dx, dy) in enumerate(((0, 0), (0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3))):
        h = WALK_BVH.ray_cast(Vector((x + dx, y + dy, from_z)), Vector((0, 0, -1)), reach)
        if h[0] is None: continue
        if k == 0: return h[0].z
        best = h[0].z if best is None else max(best, h[0].z)
    return best
def on_floor(x, y, z_root):
    """Floor under a structure's root: cast from 2 m above it (under the roof or the earth cover of a tunnel, and above a
    floor raised on a plinth), and keep the root height if nothing is found within 2.5 m of it."""
    w = walk_z(x, y, z_root + 2.0)
    return w if w is not None and abs(w - z_root) < 2.5 else z_root
def nearest_walk(x, y, z):
    """Pins of solid placeholders (no floor) or of pits without a walkable bottom: the nearest walkable spot within
    12 m and 3 m of the height, so the Places list can still take the visitor there."""
    for rr in range(1, 13):
        for k in range(16):
            a = k * math.pi / 8; px, py = x + rr * math.cos(a), y + rr * math.sin(a)
            w = walk_z(px, py, z + 3.0)
            if w is not None and abs(w - z) < 3.0: return px, py, w
    return x, y, z
def _norm(s): return "".join(c for c in s.lower() if c.isalnum())
def f_roots(name):
    """Twin roots of a named sketch feature (F rows), e.g. the four 'F_Pill_box_(coast) ...' copies."""
    n = _norm(name)
    return sorted(k for k in ROOTS if k.startswith("F_") and _norm(k[2:]).startswith(n))
ROWS = list(csv.DictReader(open(CSV)))
def slug(s): return "".join(c.lower() if c.isalnum() else "_" for c in s).strip("_")[:40]
NODES = []
def node(name, x, y, z, **props):
    e = bpy.data.objects.new(name, None); e.empty_display_type = "PLAIN_AXES"; e.location = (x, y, z)
    for k, v in props.items(): e[k] = v
    scene.collection.objects.link(e); NODES.append((name, x, y, z, props)); return e
POS = {}
for r in ROWS:
    if r["type"] == "path": continue
    key = r["id"] if r["id"] != "F" else "F_" + slug(r["name"])
    base = f"loc_{slug(key)}_{slug(r['name'])}"
    if r["id"] == "F":
        # sketch features: the twin places (and spaces apart) its own copies, so use their roots, one pin per copy;
        # the CSV point and the terrain height are only a fallback (the terrain is cut away under the copies)
        fr = f_roots(r["name"])
        places = [(ROOTS[k].x, ROOTS[k].y, ROOTS[k].z) for k in fr]
        if not places:
            x, y = float(r["E_m"]), float(r["N_m"]); places = [(x, y, ground_or(x, y, 0.0))]
    else:
        rp = root_pos(r["id"])
        note = r.get("sketch_match", "") or ""
        if rp is None and "same structure" in note:                     # e.g. R07: "B15 (same structure; not modelled separately)"
            rp = root_pos(note.split()[0])
        x, y = (rp.x, rp.y) if rp is not None else (float(r["E_m"]), float(r["N_m"]))
        places = [(x, y, rp.z if rp is not None else ground_or(x, y, 0.0))]   # a structure's root sits at its floor level
    for k, (x, y, z) in enumerate(places):
        z = on_floor(x, y, z)
        if walk_z(x, y, z + 0.8, 6.0) is None: x, y, z = nearest_walk(x, y, z)
        if k == 0: POS[r["id"]] = (x, y, z)
        many = len(places) > 1
        node(base + (f"_{k + 1}" if many else ""), x, y, z, label=r["name"] + (f" {k + 1}" if many else ""),
             source=r["source"], accuracy=r["accuracy"])

POS["R29_escape"] = ESCAPE_POS or POS["B12"]
# memorial "To Our Glorious Dead": built by the twin since 2026-11-29 (tools/memorial.py, root F_War_Memorial_...), at the
# spot this script used to place its own blockout (between the guillotine R34 and the theatre R05). The marker stands on
# the paving 2.2 m in front of the plaque, so the hotspot and the Places pin face the wording.
_mem = next((m for n, m in ROOT_MATS.items() if n.startswith("F_War_Memorial")), None)   # (objects are baked away by now)
if _mem is not None:
    _p = _mem @ Vector((0.0, -1.1, 0.0))
    mx, my = _p.x, _p.y; mz = on_floor(mx, my, _mem.translation.z)
else:                                                                  # older twin without the memorial: provisional spot
    mx, my = (POS["R34"][0] + POS["R05"][0]) / 2 + 6.0, (POS["R34"][1] + POS["R05"][1]) / 2
    mz = ground_or(mx, my, POS["R34"][2])
node("loc_memorial_plaque", mx, my, mz, label="To Our Glorious Dead (provisional location)")

# movement aids as empties: crawl_<n>_a/_b (the passage's two ends, on its floor) and ladder_<n>_bottom/_top/_exit
def _aid(name, p):
    e = bpy.data.objects.new(name, None); e.empty_display_type = "PLAIN_AXES"; e.location = p; scene.collection.objects.link(e)
for k, (a, b) in enumerate(CRAWL_SEGS):
    _aid(f"crawl_{k + 1}_a", a); _aid(f"crawl_{k + 1}_b", b)
n_lad = 0
for (cx, cy, z0, z1, nm) in LADDER_BOXES:
    fl = None                                                          # the floor the ladder stands on (its foot, or the shaft's)
    for rr in (0.0, 0.4, 0.8, 1.2):
        for kk in range(1 if rr == 0 else 8):
            a = kk * math.pi / 4; w = walk_z(cx + rr * math.cos(a), cy + rr * math.sin(a), z0 + 0.5, 2.0)
            if w is not None and abs(w - z0) < 0.6 and (fl is None or w > fl): fl = w
        if fl is not None: break
    if fl is None: print("ladder skipped (no floor at its foot):", nm); continue   # e.g. rungs that start high on a shaft wall
    ex = None                                                          # where the visitor steps off at the top (the hillside)
    for rr in [0.8 + 0.3 * i for i in range(10)]:
        for kk in range(16):
            a = kk * math.pi / 8; px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
            w = walk_z(px, py, z1 + 2.0, 6.0)
            if w is not None and fl + 2.0 < w < z1 + 1.5: ex = (px, py, w); break
        if ex: break
    if ex is None: print("ladder skipped (no way off at the top):", nm); continue
    n_lad += 1
    _aid(f"ladder_{n_lad}_bottom", (cx, cy, fl)); _aid(f"ladder_{n_lad}_top", (cx, cy, ex[2])); _aid(f"ladder_{n_lad}_exit", ex)
    print("ladder", n_lad, nm, "floor", round(fl, 2), "top", round(ex[2], 2), "exit", [round(v, 2) for v in ex])

# spawn: on the approach, 2 m in front of the gate (the gate faces north, toward the road), looking south through it.
# Not further out: since the 2026-11-29 twin the VIP car park pad (north of y 3.5) sits 1.7 m below the gate behind a
# ~40 deg terrain bank that a walker cannot climb.
sp = bpy.data.objects.new("spawn", None); sp.empty_display_type = "ARROWS"
sp.location = (0.0, 2.0, ground_or(0.0, 2.0, 0.0) + 0.1); sp.rotation_euler = (0, 0, 0); scene.collection.objects.link(sp)

HOT = {                                    # story -> twin point (see blender/reproduce.md and the survey)
    "main-entrance": "B03", "weapons-display": "B17", "lookout-point": "B05", "japanese-tunnel": "R26",   # B05: the survey's "timber lookout tower"
    "escape-route": "R29_escape", "observation-tower": "R24", "command-centre": "R11", "underground-bunker": "R08",
    "prison-area": "R19", "memorial-zone": None,
}
PROVISIONAL = {"memorial-zone", "escape-route", "japanese-tunnel", "underground-bunker", "observation-tower",
               "command-centre", "prison-area"}
# where the root of a structure is not where a visitor should look: the Main Entrance story starts at the ticket booth,
# so its marker stands in front of the booth counter (the B03 root lies on the office's east wall)
HOT_AT = {"main-entrance": (-1.9, -19.6)}
hot_out = {}
for s, pid in HOT.items():
    x, y, z0 = POS[pid] if pid else (mx, my, mz)
    if s in HOT_AT: x, y = HOT_AT[s]; z0 = on_floor(x, y, z0)
    z = z0 + 1.6
    e = bpy.data.objects.new("hotspot_" + s, None); e.empty_display_type = "SPHERE"; e.location = (x, y, z)
    e["provisional"] = s in PROVISIONAL; e["twin_point"] = pid or "memorial"; scene.collection.objects.link(e)
    hot_out[s] = {"blender_xyz": [round(x, 2), round(y, 2), round(z, 2)], "gltf_xyz": [round(x, 2), round(z, 2), round(-y, 2)],
                  "provisional": s in PROVISIONAL, "twin_point": pid or "memorial"}
    if s == "escape-route" and ESCAPE_APPROACH: hot_out[s]["approach"] = ESCAPE_APPROACH
    if s == "memorial-zone" and _mem is not None:                     # the plaque's front: the tour stands on this side to read it
        _f = (_mem.to_3x3() @ Vector((0.0, -1.0, 0.0))); _f.z = 0; _f.normalize()
        hot_out[s]["face"] = [round(_f.x, 3), round(_f.y, 3)]
os.makedirs(ROOT + "/blender/out", exist_ok=True)
json.dump(hot_out, open(ROOT + "/blender/out/hotspots.json", "w"), indent=1)
json.dump({n: {"label": p.get("label"), "gltf_xyz": [round(x, 2), round(z, 2), round(-y, 2)]} for (n, x, y, z, p) in NODES},
          open(ROOT + "/blender/out/site_points.json", "w"), indent=1)
ZONES.append([0.0, -4.0, 14.0])                                       # the gate and its passage
json.dump({"lamps": [], "doors": [], "zones": ZONES, "tree_spots": TREE_SPOTS}, open(ROOT + "/blender/out/fixtures.json", "w"))

# textures of the twin's own props (image-textured Poly Haven materials kept as they are): prefix prop_ so that
# optimize_glb.sh can cap them at 512 px without touching the building and ground materials
_scene_imgs = {n.image for m in MATS.values() if m.node_tree for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
for img in bpy.data.images:
    if img.users and img not in _scene_imgs and not img.name.startswith("prop_"): img.name = "prop_" + img.name

sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.0; so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(50), 0, math.radians(30)); scene.collection.objects.link(so)
scene.unit_settings.system = "METRIC"
print("objects:", len(bpy.data.objects), "zones:", len(ZONES), "terrain bounds:", [round(v) for v in scene["bounds"]],
      "sea z:", round(SEA_Z, 1))
