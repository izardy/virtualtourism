"""Furnish the enterable buildings with props that match the survey (and, where the survey is silent, typical items of
a 1940s British coastal fort). Writes ONE file that the site map links like any other structure file:
    blender -b --factory-startup --python build_interiors.py -- <out.blend>
        -> site_structures/penang_war_museum_I_interiors.blend  (collection PWM_I_Interiors)

How it works
- Rooms are found from the structure files themselves: every ground/upper floor slab named *_Floor / *Interior_Floor
  gives a room rectangle in its building's local frame (doors are on the local -y side, see pwm_lib.shell()).
- The building (root) name decides the room type -> a layout recipe (ROOM_RECIPES below).
- Every prop is placed with a collision test (BVH overlap) against the building's own walls, partitions and fittings and
  against props already placed, sliding along the wall until it fits; anything that never fits is skipped (and reported).
- Each prop object carries a custom property "source": "survey" (named in museum_survey/penang_war_museum_survey.md)
  or "typical" (assumed period furnishing, no photo) so the twin stays honest about what is evidence.
Props: Poly Haven CC0 models baked by bake_props.py into museum_survey/assets_baked/PH_interior_props.blend, the older
baked props in assets_baked/, plus a few procedural items (mannequin, flags, AC unit, net curtain, log pile, map board,
artillery shells, signs)."""
import bpy, bmesh, math, os, sys, re, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwm_lib import Part, M, NM, palette, collection, text, finish, reset_scene

OUT = sys.argv[sys.argv.index("--") + 1]
HERE = os.path.dirname(os.path.abspath(__file__)); PRJ = os.path.dirname(os.path.dirname(HERE))
SS = os.path.join(PRJ, "site_structures"); AB = os.path.join(PRJ, "museum_survey", "assets_baked")
LINK = {"penang_war_museum_B01_B02_entrance_gate.blend": "WarMuseumEntrance",
        "penang_war_museum_B03_B04_B06_entrance_plaza.blend": "WarMuseumEntrance2"}
SKIP_FILES = ("PB1_pillbox", "PB2_pillbox", "PB3_pillbox", "PB4_pillbox", "_V_vegetation", "_I_interiors")
random.seed(29)
reset_scene()
pal = palette()

# ------------------------------------------------------------------ prop library
LIB = {}
with bpy.data.libraries.load(os.path.join(AB, "PH_interior_props.blend"), link=False) as (s, d):
    d.meshes = [n for n in s.meshes if n.startswith("PH_")]
for m in d.meshes: LIB[m.name[3:]] = m
for f in ("PH_AmmoBox", "PH_OldMilitaryCrate", "PH_WoodenMilitaryCrate", "PH_JerrycanGreen", "PH_VintageBinocular",
          "PH_WoodenLantern01", "PH_MetalTrashCan", "PH_TreeStump01", "PH_SignalFlashlight"):
    p = os.path.join(AB, f + ".blend")
    if os.path.exists(p):
        with bpy.data.libraries.load(p, link=False) as (s, d):
            d.meshes = [n for n in s.meshes if n == f]
        for m in d.meshes: LIB[m.name[3:]] = m
for m in LIB.values(): m.use_fake_user = False


def dims(mesh):
    vs = [v.co for v in mesh.vertices]
    return Vector((max(v.x for v in vs) - min(v.x for v in vs), max(v.y for v in vs) - min(v.y for v in vs), max(v.z for v in vs)))


# procedural props (built once as meshes in local coords, origin bottom-centre)
def proc_mesh(name, build):
    col = bpy.data.collections.get("_proc") or bpy.data.collections.new("_proc")
    parts = build(col)
    bm = bmesh.new(); mats = []
    for o in parts:
        for mt in o.data.materials:
            if mt not in mats: mats.append(mt)
        t = bmesh.new(); t.from_mesh(o.data)
        for fc in t.faces: fc.material_index = mats.index(o.data.materials[fc.material_index])
        tm = bpy.data.meshes.new("t"); t.to_mesh(tm); t.free(); bm.from_mesh(tm); bpy.data.meshes.remove(tm)
        bpy.data.objects.remove(o, do_unlink=True)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
    bm.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))   # bottom-centre origin
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mt in mats: me.materials.append(mt)
    LIB[name] = me
    return me


def _mannequin(col):
    uni = M("JungleGreenUniform", (0.16, 0.2, 0.11), 0.85); skin = M("MannequinSkin", (0.55, 0.42, 0.32), 0.6)
    boot = M("BlackBoots", (0.02, 0.02, 0.02), 0.5); hat = M("JungleHatOlive", (0.2, 0.22, 0.12), 0.8)
    a = Part(col, "mq_uni", uni); a.cyl(0.11, 0.8, (-0.1, 0, 0.5)); a.cyl(0.11, 0.8, (0.1, 0, 0.5)); a.cyl(0.2, 0.62, (0, 0, 1.22), r2=0.17)
    a.rod((-0.24, 0, 1.48), (-0.3, 0.05, 0.95), 0.055); a.rod((0.24, 0, 1.48), (0.3, 0.05, 0.95), 0.055)
    b = Part(col, "mq_skin", skin, smooth=True); b.sphere(0.11, (0, 0, 1.68), (1, 1, 1.15)); b.cyl(0.045, 0.1, (0, 0, 1.56))
    c = Part(col, "mq_boot", boot); c.box((0.12, 0.26, 0.12), (-0.1, -0.04, 0.06)); c.box((0.12, 0.26, 0.12), (0.1, -0.04, 0.06))
    h = Part(col, "mq_hat", hat, smooth=True); h.cyl(0.2, 0.02, (0, 0, 1.77)); h.cyl(0.12, 0.1, (0, 0, 1.82))
    return [a.done(), b.done(), c.done(), h.done()]


def _flag(colors):
    def f(col):
        p = Part(col, "fl_pole", pal["steel"]); p.rod((0, 0, 0), (0, 0, 2.2), 0.015); p.cyl(0.12, 0.04, (0, 0, 0.02))
        out = [p.done()]
        n = len(colors)
        for i, c in enumerate(colors):
            s = Part(col, f"fl_{i}", M("Flag_%02x%02x%02x" % tuple(int(v * 255) for v in c), c, 0.7))
            s.box((0.9, 0.01, 0.6 / n), (0.47, 0, 2.15 - 0.3 / n - i * 0.6 / n)); out.append(s.done())
        return out
    return f


def _ac(col):
    a = Part(col, "ac", M("ACWhite", (0.85, 0.86, 0.84), 0.4)); a.box((0.9, 0.22, 0.3), (0, 0, 0.15)); o1 = a.done()
    g = Part(col, "acg", M("ACGrille", (0.3, 0.3, 0.3), 0.5)); g.box((0.8, 0.01, 0.05), (0, -0.112, 0.06)); return [o1, g.done()]


def _netcurtain(col):
    n = Part(col, "net", M("NetCurtain", (0.9, 0.9, 0.86), 0.9, 0.0, 0.45)); n.box((1.1, 0.01, 2.0), (0, 0, 1.05))
    r = Part(col, "rod", pal["steel"]); r.rod((-0.6, 0, 2.08), (0.6, 0, 2.08), 0.012); return [n.done(), r.done()]


def _logpile(col):
    p = Part(col, "logs", NM("FirewoodBark", (0.18, 0.11, 0.06), (0.4, 0.29, 0.18), 12, 0.6, 0.9), smooth=True)
    for row in range(3):
        for k in range(4 - row): p.cyl(0.09, 1.0, (-0.27 + k * 0.18 + row * 0.09, 0, 0.09 + row * 0.16), (0, math.radians(90), 0), seg=10)
    return [p.done()]


def _mapboard(col):
    b = Part(col, "mapb", NM("WallMapPaper", (0.62, 0.58, 0.45), (0.3, 0.45, 0.35), 3, 0.0, 0.8)); b.box((1.4, 0.02, 1.0), (0, 0, 1.6))
    f = Part(col, "mapf", pal["timber"]); f.box((1.5, 0.03, 0.06), (0, 0.01, 2.13)); f.box((1.5, 0.03, 0.06), (0, 0.01, 1.07))
    return [b.done(), f.done()]


def _shells(col):
    s = Part(col, "sh", M("ShellBrass", (0.55, 0.42, 0.15), 0.35, 0.9), smooth=True); n = Part(col, "shn", pal["shell_red"], smooth=True)
    for k in range(3):
        x = -0.25 + k * 0.25; s.cyl(0.075, 0.55, (x, 0, 0.275), seg=16); n.cyl(0.075, 0.22, (x, 0, 0.66), seg=16, r2=0.01)
    return [s.done(), n.done()]


def _sign(label, color):
    def f(col):
        s = Part(col, "sg", M("Sign_" + label[:10], color, 0.5)); s.box((0.9, 0.02, 0.3), (0, 0, 2.0)); o = s.done()
        t = text(col, "sgt", label, 0.09, (0, -0.012, 2.0), (math.radians(90), 0, 0), pal["white"] if color[0] < 0.6 or color[2] > 0.4 else pal["dark"], None, 0.002)
        me = t.to_mesh().copy(); ob = bpy.data.objects.new("sgtm", me); col.objects.link(ob); ob.matrix_world = t.matrix_basis.copy()   # matrix_world not evaluated yet
        for v in ob.data.vertices: v.co = ob.matrix_world @ v.co
        ob.matrix_world = Matrix(); ob.data.materials.clear(); ob.data.materials.append(t.active_material or pal["white"])
        bpy.data.objects.remove(t, do_unlink=True)
        return [o, ob]
    return f


def _chair(col):      # plain timber camp chair (the Poly Haven chair has a scale error in its source file)
    t = Part(col, "ch", NM("ChairTeak", (0.2, 0.12, 0.06), (0.35, 0.22, 0.12), 8, 0.2, 0.7, stretch=(1, 1, 4)))
    for x in (-0.2, 0.2):
        for y in (-0.19, 0.19): t.boxz((0.04, 0.04, 0.45), (x, y, 0))
        t.boxz((0.04, 0.04, 0.5), (x, 0.19, 0.45))
    t.box((0.46, 0.44, 0.03), (0, 0, 0.46)); t.box((0.44, 0.03, 0.22), (0, 0.19, 0.78)); return [t.done()]


def _notice_board(col):  # cork board with pinned orders / notices
    b = Part(col, "nb", NM("Cork", (0.45, 0.3, 0.16), (0.6, 0.42, 0.24), 30, 0.2, 0.9)); b.box((1.0, 0.025, 0.7), (0, 0, 0.35))
    f = Part(col, "nbf", pal["timber"]); f.box((1.06, 0.03, 0.04), (0, 0.005, 0.71)); f.box((1.06, 0.03, 0.04), (0, 0.005, -0.01))
    pp = Part(col, "nbp", pal["sign_paper"])
    for k, (x, z, w, h) in enumerate(((-0.3, 0.42, 0.21, 0.29), (0.0, 0.38, 0.21, 0.29), (0.3, 0.45, 0.18, 0.24), (-0.15, 0.12, 0.3, 0.16), (0.25, 0.13, 0.21, 0.17))):
        pp.box((w, 0.005, h), (x, -0.015, z))
    return [b.done(), f.done(), pp.done()]


def _rice_sacks(col):    # stacked jute sacks of rice / flour
    s = Part(col, "sk", NM("Jute", (0.48, 0.38, 0.24), (0.62, 0.52, 0.34), 40, 0.4, 0.95), smooth=True)
    for k, (x, y, z) in enumerate(((-0.3, 0, 0.16), (0.3, 0, 0.16), (0.0, 0, 0.45))): s.sphere(0.32, (x, y, z), (1.0, 0.7, 0.5), 2)
    return [s.done()]


def _flat_map(col):      # map spread on a table
    m = Part(col, "fm", NM("MapSheet", (0.68, 0.64, 0.5), (0.35, 0.5, 0.38), 4, 0.0, 0.8)); m.box((1.2, 0.85, 0.004), (0, 0, 0.002)); return [m.done()]


def _sheet_table(col):   # mortuary slab with a white sheet (respectful, no figure)
    t = Part(col, "slab", pal["concrete"]); t.boxz((2.0, 0.8, 0.85), (0, 0, 0)); o = t.done()
    c = Part(col, "sheet", M("WhiteSheet", (0.85, 0.85, 0.82), 0.9), smooth=True); c.box((1.9, 0.82, 0.04), (0, 0, 0.87)); return [o, c.done()]


for nm, fn in (("mannequin", _mannequin), ("flag_MY", _flag([(0.75, 0.05, 0.05), (0.9, 0.9, 0.9), (0.75, 0.05, 0.05), (0.9, 0.9, 0.9)])),
               ("flag_US", _flag([(0.7, 0.07, 0.1), (0.92, 0.92, 0.92), (0.1, 0.15, 0.4)])), ("flag_UK", _flag([(0.05, 0.12, 0.45), (0.85, 0.1, 0.12), (0.05, 0.12, 0.45)])),
               ("ac_unit", _ac), ("net_curtain", _netcurtain), ("log_pile", _logpile), ("map_board", _mapboard), ("shells", _shells),
               ("sign_counter", _sign("COUNTER", (0.85, 0.65, 0.05))), ("sign_hoist", _sign("AMMUNITION HOIST", (0.6, 0.05, 0.05))),
               ("sheet_table", _sheet_table), ("chair", _chair), ("notice_board", _notice_board), ("rice_sacks", _rice_sacks),
               ("flat_map", _flat_map)):
    proc_mesh(nm, fn)
DIM = {k: dims(m) for k, m in LIB.items()}
print("PROPS", len(LIB), sorted(LIB))

# ------------------------------------------------------------------ find rooms in the structure files
def world(o):
    m = o.matrix_basis.copy()
    while o.parent:
        m = o.parent.matrix_basis @ o.matrix_parent_inverse @ m; o = o.parent
    return m


def top_root(o):
    while o.parent: o = o.parent
    return o


groups = {}
for f in sorted(os.listdir(SS)):
    if not f.endswith(".blend") or any(s in f for s in SKIP_FILES): continue
    with bpy.data.libraries.load(os.path.join(SS, f), link=True) as (src, dst):
        dst.collections = [LINK[f]] if f in LINK else [c for c in src.collections if c.startswith("PWM_")]
    for c in dst.collections:
        for o in c.all_objects:
            if o.type == 'MESH': groups.setdefault(top_root(o).name, []).append(o)

rooms = []      # (root name, floor object, local frame matrix, x0, x1, y0, y1, z_top)
for rn, objs in groups.items():
    for o in objs:
        if o.name.split(".")[0].endswith("_Floor") or "Interior_Floor" in o.name:     # .001: repeated relics (coastal pillboxes)
            vs = [v.co for v in o.data.vertices]
            rooms.append((rn, o, world(o), min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), max(v.z for v in vs), objs))
print("ROOMS", len(rooms))

# ------------------------------------------------------------------ placement with collision tests
top = collection("PWM_I_Interiors")
placed_boxes = []        # world-space BVHs of placed props
skipped = []


def box_bvh(mw, d, shrink=0.02, lift=0.03):
    s_ = mw.to_scale().x or 1.0; d = d / s_                 # mw carries the scale; build the box in unscaled local units
    hx, hy = max(0.01, d.x / 2 - shrink / s_), max(0.01, d.y / 2 - shrink / s_)
    z0, z1 = lift / s_, max((lift + 0.02) / s_, d.z - shrink / s_)
    vs = [mw @ Vector((sx * hx, sy * hy, z)) for z in (z0, z1) for sy in (-1, 1) for sx in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return BVHTree.FromPolygons([tuple(v) for v in vs], fs)


def group_bvh(objs, skip):
    vs, fs = [], []
    for o in objs:
        if o is skip or o.type != 'MESH': continue
        mw = world(o); base = len(vs)
        vs += [tuple(mw @ v.co) for v in o.data.vertices]
        fs += [tuple(base + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs) if fs else None


SCALE = {"vintage_oil_lamp": 0.55}      # Poly Haven lamp is 0.8 m tall; a table hurricane lamp is ~0.45 m


placed_aabb = []          # world AABBs (lifted 3 cm, shrunk 1 cm): catches thin flat props whose boxes only touch edge-on
placed_mesh = []          # (object, world BVH of its real mesh, lo, hi): what stacked props settle onto


def _aabb(mw, d, shrink=0.01, lift=0.03):
    s_ = mw.to_scale().x or 1.0; dd = d / s_
    cs = [mw @ Vector((sx * dd.x / 2, sy * dd.y / 2, z)) for z in (lift / s_, dd.z) for sx in (-1, 1) for sy in (-1, 1)]
    lo = Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))) + Vector((shrink, shrink, 0))
    hi = Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs))) - Vector((shrink, shrink, shrink))
    return lo, hi


def _hits_aabb(lo, hi, on=None):
    skip = [l for oo, b, l, h in placed_mesh if oo is on] if on is not None else []    # the table an item stands on
    return any(lo.x < h.x and hi.x > l.x and lo.y < h.y and hi.y > l.y and lo.z < h.z and hi.z > l.z
               for l, h in placed_aabb if not any(l is k for k in skip))


def _register(o):
    ws = [o.matrix_world @ v.co for v in o.data.vertices]
    bv = BVHTree.FromPolygons([tuple(w) for w in ws], [tuple(p.vertices) for p in o.data.polygons])
    lo = Vector((min(w.x for w in ws), min(w.y for w in ws), min(w.z for w in ws))); hi = Vector((max(w.x for w in ws), max(w.y for w in ws), max(w.z for w in ws)))
    placed_mesh.append((o, bv, lo, hi)); return lo, hi


def mesh_hits(o, on=None, shrink=0.015):
    """True if the prop's real mesh passes through another placed prop's mesh (not the one it stands on). The mesh is
    shrunk by `shrink` towards its centre first, so resting contact is not a hit. Box tests miss identical items side by
    side (their faces are coplanar, so no triangles cross): two flags 0.7 m apart, cloth through the other's pole."""
    ws = [o.matrix_world @ v.co for v in o.data.vertices]
    lo = Vector((min(w.x for w in ws), min(w.y for w in ws), min(w.z for w in ws))); hi = Vector((max(w.x for w in ws), max(w.y for w in ws), max(w.z for w in ws)))
    c = (lo + hi) / 2; sz = hi - lo
    f = Vector(tuple(max(0.0, 1 - 2 * shrink / max(sz[i], 1e-4)) for i in range(3)))
    bv = BVHTree.FromPolygons([tuple(c + Vector(((w - c).x * f.x, (w - c).y * f.y, (w - c).z * f.z))) for w in ws],
                              [tuple(p.vertices) for p in o.data.polygons])
    for oo, b, l, h in placed_mesh:
        if oo is o or oo is on: continue
        if l.x < hi.x and h.x > lo.x and l.y < hi.y and h.y > lo.y and l.z < hi.z and h.z > lo.z and bv.overlap(b): return True
    return False


def blocks_window(o, room):
    """True if the prop stands in front of a window: from its wall-side faces (within 1.1 m of a wall), horizontal rays
    toward the wall pass out of the building through an opening whose bottom is above 0.35 m, and the prop rises more than
    0.3 m above that sill (a bed head just over a barrack window sill or a rifle on a loophole ledge is fine) (a window; an opening reaching the floor is a door, kept clear by KEEPOUT). Frames, louvres and screens in the
    opening don't count as wall (OPEN). check_sitemap.py check 16 tests the same from the room side."""
    bv = OPEN[0]
    if bv is None: return False
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    Fi = F.inverted(); lv = [Fi @ (o.matrix_world @ v.co) for v in o.data.vertices]
    a0, a1 = min(v.x for v in lv), max(v.x for v in lv); b0, b1 = min(v.y for v in lv), max(v.y for v in lv)
    top = max(v.z for v in lv) - zt
    if top < 0.45: return False
    R3 = F.to_3x3(); hits = 0
    for side, gap, n, u0, u1, fixed in (("N", y1 - b1, (0, 1), a0, a1, b1), ("S", b0 - y0, (0, -1), a0, a1, b0),
                                        ("E", x1 - a1, (1, 0), b0, b1, a1), ("W", a0 - x0, (-1, 0), b0, b1, a0)):
        if gap > 1.1: continue
        d = (R3 @ Vector((n[0], n[1], 0))).normalized()
        for k in range(max(1, int((u1 - u0) / 0.1))):
            u = u0 + (k + 0.5) * (u1 - u0) / max(1, int((u1 - u0) / 0.1))
            lp = lambda z: Vector((fixed + 0.02 * n[0], u, zt + z)) if n[0] else Vector((u, fixed + 0.02 * n[1], zt + z))
            if bv.ray_cast(F @ lp(0.15), d, gap + 0.6)[0] is None: continue          # door / open side: not a window
            opn = [z for z in [0.4 + 0.15 * j for j in range(14)] if bv.ray_cast(F @ lp(z), d, gap + 0.6)[0] is None]
            if opn and top > min(opn) + 0.3: hits += sum(1 for z in opn if z < top)   # rises > 0.3 m above the sill
    return hits > 2


WALL_HUNG = re.compile(r"(picture_frame|notice_board|map_board|wall_clock|ac_unit)", re.I)


def over_opening(o, room):
    """True if a wall-hung item covers part of a window (or any opening): rays from a 6 x 4 grid over its back face,
    straight into the nearest wall, must all hit wall within 0.4 m (frames and louvres don't count as wall). Only the
    centre was tested before, and on_wall() not at all: R11's map board hung right over its window."""
    bv = OPEN[0]
    if bv is None: return False
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    Fi = F.inverted(); lv = [Fi @ (o.matrix_world @ v.co) for v in o.data.vertices]
    a0, a1 = min(v.x for v in lv), max(v.x for v in lv); b0, b1 = min(v.y for v in lv), max(v.y for v in lv)
    c0, c1 = min(v.z for v in lv), max(v.z for v in lv)
    side = min((("N", y1 - b1), ("S", b0 - y0), ("E", x1 - a1), ("W", a0 - x0)), key=lambda t: t[1])[0]
    n = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}[side]; d = (F.to_3x3() @ Vector((n[0], n[1], 0))).normalized()
    u0, u1, f = (b0, b1, a1 if n[0] > 0 else a0) if n[0] else (a0, a1, b1 if n[1] > 0 else b0)
    for i in range(6):
        u = u0 + (u1 - u0) * (i + 0.5) / 6
        for j in range(4):
            z = c0 + (c1 - c0) * (j + 0.5) / 4
            q = Vector((f - 0.03 * n[0], u, z)) if n[0] else Vector((u, f - 0.03 * n[1], z))
            if bv.ray_cast(F @ q, d, 0.45)[0] is None: return True
    return False


def settle(o, gb, reach=0.35):
    """Drop (or lift) a stacked prop onto the real surface under its base: the building, or another prop's actual mesh
    (a table's top, a crate's lid), not an assumed height. Moves at most `reach` m."""
    ws = [o.matrix_world @ v.co for v in o.data.vertices]; z0 = min(w.z for w in ws)
    base = [w for w in ws if w.z < z0 + 0.01]; base = base[::max(1, len(base) // 48)][:48]   # dense: catches a raised object on a table top
    lo = Vector((min(w.x for w in ws), min(w.y for w in ws))); hi = Vector((max(w.x for w in ws), max(w.y for w in ws)))
    under = [gb] + [b for oo, b, l, h in placed_mesh if oo is not o and l.x <= hi.x and h.x >= lo.x and l.y <= hi.y and h.y >= lo.y]
    best = None; hits = []
    for p in base:
        hz = None
        for bv in under:
            if bv is None: continue
            loc = bv.ray_cast(Vector((p.x, p.y, z0 + reach)), Vector((0, 0, -1)), 2 * reach)[0]
            if loc is not None and (hz is None or loc.z > hz): hz = loc.z
        hits.append(hz)
        if hz is not None and (best is None or hz > best): best = hz
    if best is None: return 0.0                     # nothing within reach: it would hang in the air
    if abs(best - z0) > 0.003:
        o.matrix_world = Matrix.Translation((0, 0, best - z0)) @ o.matrix_world
    return sum(1 for h in hits if h is not None and best - h < 0.03) / len(hits)   # share of the base that rests on it


_DIRS = [Vector((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)] + \
        [Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) for a in range(0, 360, 15)]


def poke(o, gb):
    """How far the prop reaches into the building: for its extreme points, the part of the segment from the prop's centre
    to the point that lies beyond the first building surface. Returns (depth, push direction) - the push is horizontal."""
    if gb is None: return 0.0, None
    import numpy as np
    co = np.empty(len(o.data.vertices) * 3, dtype=np.float32); o.data.vertices.foreach_get("co", co)
    co = (np.c_[co.reshape(-1, 3), np.ones(len(co) // 3)] @ np.array(o.matrix_world).T)[:, :3]
    c = Vector((co.min(0) + co.max(0)) / 2)
    ext = set(np.argmax(co @ np.array([tuple(d) for d in _DIRS]).T, axis=0).tolist())
    best = (0.0, None)
    for i in ext:
        dv = Vector(co[i]) - c; L = dv.length
        if L < 1e-4: continue
        hit = gb.ray_cast(c, dv / L, L)
        if hit[0] is not None and L - hit[3] > best[0]:
            h = Vector((dv.x, dv.y, 0))
            best = (L - hit[3], -h.normalized() if h.length > 1e-6 else None)
    return best


def unpoke(o, gb, tol=0.01):
    """Slide a prop back out of the walls it reaches into (beds against partitions); False if it can't be freed."""
    for _ in range(3):
        d, push = poke(o, gb)
        if d <= tol: return True
        if push is None: return False
        o.matrix_world = Matrix.Translation(push * (d + 0.005)) @ o.matrix_world
    return poke(o, gb)[0] <= tol


def put(room, key, lx, ly, rz_deg=0.0, src="typical", lz=0.0, label=None, tries=10, step=0.3, slide=(1, 0), scale=None, stack=None, on=None, support=True):
    """Place prop `key` at room-local (lx, ly) (on the floor + lz), rotated rz_deg about z; slide along `slide` if it collides.
    A prop placed above the floor (lz > 0) is settled onto the real surface under it, unless stack=False (wall items,
    hanging lamps). A settled prop must rest on something (>= 60 % of its base) or the spot is rejected, unless
    support=False (props on bare ground, which the building BVH does not contain); `on` = the furniture it stands on."""
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    me = LIB.get(key)
    if me is None: skipped.append((rn, key, "missing")); return None
    sc_ = scale or SCALE.get(key, 1.0); d = DIM[key] * sc_
    why = "?"; whys = []
    for k in range(tries):
        sgn = 1 if k % 2 == 0 else -1; off = ((k + 1) // 2) * step * sgn
        px, py = lx + slide[0] * off, ly + slide[1] * off
        r = math.radians(rz_deg); ex = abs(d.x / 2 * math.cos(r)) + abs(d.y / 2 * math.sin(r)); ey = abs(d.x / 2 * math.sin(r)) + abs(d.y / 2 * math.cos(r))
        if px - ex < x0 + 0.01 or px + ex > x1 - 0.01 or py - ey < y0 + 0.01 or py + ey > y1 - 0.01: why = "outside room"; whys.append(why); continue
        mw = F @ Matrix.Translation((px, py, zt + lz)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(sc_, 4)
        b = box_bvh(mw, d)
        if gb and b.overlap(gb): why = "hits building"; whys.append(why); continue
        if any(b.overlap(p) for p in placed_boxes): why = "hits prop"; whys.append(why); continue
        if any(b.overlap(k_) for k_ in KEEPOUT): why = "door path"; whys.append(why); continue
        alo, ahi = _aabb(mw, d)
        if (max(d) < 0.5 or min(d) < 0.08) and _hits_aabb(alo, ahi, on): why = "hits prop"; whys.append(why); continue   # small / flat items:
        # the box test above only sees intersecting faces, so it misses binoculars wholly inside a crate or two frames
        # meeting edge-on; furniture may still tuck in (chairs under tables)
        o = bpy.data.objects.new(f"INT_{rn.split(' ')[0][:24]}_{label or key}", me); top.objects.link(o)
        o.matrix_world = mw; o["source"] = src; o["room"] = rn
        if (stack if stack is not None else lz > 0.05) and settle(o, gb) < 0.6 and support:    # floating, or hanging off a table edge
            bpy.data.objects.remove(o, do_unlink=True); why = "nothing under it"; whys.append(why); continue
        if not unpoke(o, gb):
            bpy.data.objects.remove(o, do_unlink=True); why = "pokes into wall"; whys.append(why); continue
        if mesh_hits(o, on):
            bpy.data.objects.remove(o, do_unlink=True); why = "hits prop (mesh)"; whys.append(why); continue
        if stack is not False and blocks_window(o, room):
            bpy.data.objects.remove(o, do_unlink=True); why = "blocks window"; whys.append(why); continue
        if WALL_HUNG.search(key) and over_opening(o, room):                # hung over a window
            bpy.data.objects.remove(o, do_unlink=True); why = "over window"; whys.append(why); continue
        placed_boxes.append(box_bvh(o.matrix_world, d)); placed_aabb.append(_register(o))
        return o
    skipped.append((rn, key, " / ".join(dict.fromkeys(whys)) or why)); return None


def on_top(room, t, key, dx=0.0, dy=0.0, rz_deg=0.0, src="typical", tries=3, scale=None):
    """Stand `key` on the top of furniture `t` (the object put() returned, wherever it ended up), at (dx, dy) from the
    top's centre, kept 3 cm inside its edges. Nothing is placed if `t` was not placed."""
    if t is None or key not in DIM: return None
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    # the top is the largest level surface seen from above (an asset's highest point may be a chair back or a lamp)
    Fi = F.inverted(); lv = [Fi @ (t.matrix_world @ v.co) for v in t.data.vertices]
    bv = BVHTree.FromPolygons([tuple(v) for v in lv], [tuple(p.vertices) for p in t.data.polygons])
    g0, g1 = min(v.x for v in lv), max(v.x for v in lv); h0, h1 = min(v.y for v in lv), max(v.y for v in lv); zz = max(v.z for v in lv) + 0.1
    hit = []
    for i in range(24):
        for j in range(24):
            x, y = g0 + (g1 - g0) * (i + 0.5) / 24, h0 + (h1 - h0) * (j + 0.5) / 24
            loc, nrm = bv.ray_cast(Vector((x, y, zz)), Vector((0, 0, -1)), 5.0)[:2]
            if loc is not None and abs(nrm.z) > 0.9 and loc.z > zt + 0.3: hit.append((x, y, round(loc.z / 0.02)))
    if not hit: return None
    from collections import Counter
    lvl = Counter(h[2] for h in hit).most_common(1)[0][0]; top = [h for h in hit if abs(h[2] - lvl) <= 1]
    tz = max(h[2] for h in top) * 0.02
    a0, a1 = min(h[0] for h in top), max(h[0] for h in top); b0, b1 = min(h[1] for h in top), max(h[1] for h in top)
    d = DIM[key] * (scale or SCALE.get(key, 1.0)); r = math.radians(rz_deg)
    ex = abs(d.x / 2 * math.cos(r)) + abs(d.y / 2 * math.sin(r)) + 0.03; ey = abs(d.x / 2 * math.sin(r)) + abs(d.y / 2 * math.cos(r)) + 0.03
    cx, cy = (a0 + a1) / 2 + dx, (b0 + b1) / 2 + dy
    px = (a0 + a1) / 2 if a1 - a0 < 2 * ex else min(max(cx, a0 + ex), a1 - ex)
    py = (b0 + b1) / 2 if b1 - b0 < 2 * ey else min(max(cy, b0 + ey), b1 - ey)
    return put(room, key, px, py, rz_deg, src, lz=tz - zt + 0.01, tries=tries, step=0.12, scale=scale, stack=True, on=t)


def along(room, keys, wall="N", src="typical", gap=0.25, start=0.3, rz=None):
    """Line items up along a wall (N = back wall, local +y, away from the doors; E/W = end walls)."""
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    cur = (x0 if wall == "N" else y1) + start
    for key in keys:
        if key not in DIM: skipped.append((rn, key, "missing")); continue
        d = DIM[key]
        if wall == "N":
            w = d.x; put(room, key, cur + w / 2, y1 - d.y / 2 - 0.08, 180 if rz is None else rz, src, slide=(1, 0)); cur += w + gap
        elif wall in ("E", "W"):
            w = d.x; xx = (x1 - d.y / 2 - 0.08) if wall == "E" else (x0 + d.y / 2 + 0.08)
            put(room, key, xx, cur - w / 2, (90 if wall == "E" else -90) if rz is None else rz, src, slide=(0, 1)); cur -= w + gap


def on_wall(room, key, lx, height, src="typical", tries=14):    # many tries: the wall has windows to avoid
    """Hang a flat item (frame, clock, AC unit, sign, map) on the back wall (local +y) at `height` above the floor."""
    d = DIM.get(key)
    if d is None: skipped.append((room[0], key, "missing")); return None
    return put(room, key, lx, room[6] - d.y / 2 - 0.015, 180, src, lz=height, tries=tries, step=0.4, stack=False)


def wall_item(room, key, lx, height, wall="N", src="typical"):
    """Hang something on a wall at a height (picture frame, clock, map board placed with its own z)."""
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    d = DIM.get(key)
    if d is None: return None
    if wall == "N": return put(room, key, lx, y1 - d.y / 2 - 0.03, 180, src, lz=height, stack=False)
    return None


# ------------------------------------------------------------------ recipes (S = survey-confirmed items)
def R_cafe(r):        # B07: book & postcard rack, unit pennants (S); souvenirs typical
    along(r, ["painted_wooden_shelves" if "painted_wooden_shelves" in DIM else "steel_frame_shelves_01", "wicker_basket_01", "vintage_suitcase"], "W")
    t = put(r, "WoodenTable_03", r[3] + 2.7, r[5] + 1.6, 0, "typical", tries=8)      # souvenir display table
    on_top(r, t, "VintageBinocular", 0.3, 0.0, 0); on_top(r, t, "AmmoBox", -0.3, 0.05, 30)
    put(r, "JerrycanGreen", r[4] - 0.6, r[6] - 0.5, 0)


def R_ticket(r):      # B03 office (S): flags, AC unit, soldier mannequin, COUNTER sign; desk & cabinet typical
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    put(r, "flag_MY", x1 - 0.6, y0 + 1.0, 90, "survey", slide=(0, 1)); put(r, "flag_US", x1 - 0.6, y0 + 3.6, 90, "survey", slide=(0, 1), tries=16)   # middle room: no space beside MY, nor in front of the window
    put(r, "mannequin", x0 + 1.2, y1 - 0.7, 180, "survey")
    put(r, "metal_office_desk", (x0 + x1) / 2 + 0.6, y1 - 0.6, 180); put(r, "chair", (x0 + x1) / 2 + 0.6, y1 - 1.5, 0)
    put(r, "painted_wooden_cabinet", x0 + 0.8, (y0 + y1) / 2 + 3.0, 90, slide=(0, 1)); on_wall(r, "wall_clock", (x0 + x1) / 2 - 0.8, 2.0)
    on_wall(r, "ac_unit", x0 + 1.5, 2.15, "survey")
    put(r, "sign_counter", 4.6, 14.0, 90, "survey", lz=1.05, tries=8, step=0.25, slide=(1, 0))    # stands on the ticket counter


def R_barrack(r, beds=True):   # typical: iron bedsteads with a kit box at the foot, rifle, lamp
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    if beds and "old_bed_frame" in DIM:
        d = DIM["old_bed_frame"]; long_ = max(d.x, d.y); rz = 90 if d.x > d.y else 0
        x = x0 + 0.5
        while x < x1 - 0.5:
            o = put(r, "old_bed_frame", x + 0.5, y1 - long_ / 2 - 0.05, rz, "typical", tries=4, step=0.15)
            if o:                                   # kit box at the foot of the bed, where the bed actually landed
                bl = F.inverted() @ o.matrix_world.translation
                put(r, "vintage_suitcase", bl.x, y1 - long_ - 0.2, 0, "typical", tries=5, step=0.12)
            x += 1.4
    put(r, "bolt_action_rifle_7_62", x0 + 0.3, (y0 + y1) / 2, 90, "typical", lz=0.0, tries=6)
    put(r, "vintage_oil_lamp", x1 - 0.5, y1 - 0.4, 0, "typical")
    put(r, "JerrycanGreen", x1 - 0.4, (y0 + y1) / 2, 0)


def R_cook(r):        # S: net-curtained doorway and logs (G008); typical: wood-fired stove, pots, barrels, basket
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    put(r, "net_curtain", x0 + 1.8, y0 + 0.12, 0, "survey", tries=1)
    put(r, "log_pile", x1 - 0.8, y1 - 0.35, 0, "survey")
    along(r, ["barrel_stove", "pot_enamel_01", "ceramic_pot", "wicker_basket_01", "ceramic_pot"], "N")   # (no red hazard drums: modern)
    t = put(r, "WoodenTable_03", (x0 + x1) / 2, (y0 + y1) / 2, 0); on_top(r, t, "pot_enamel_01")


def R_office(r, radio=False):   # typical: desk, chair, cabinet, papers, clock, map (radio for intelligence/comms)
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    t = put(r, "metal_office_desk", x0 + 1.4, y1 - 0.55, 180); put(r, "chair", x0 + 1.4, y1 - 1.35, 0)
    if radio: on_top(r, t, "vintage_radio_transceiver", -0.2, 0.1, 180)
    on_top(r, t, "clipboard", 0.4, -0.05, 160); on_top(r, t, "binder_notebook", -0.5, 0.05, 200)
    along(r, ["painted_wooden_cabinet", "steel_frame_shelves_01"], "E")
    on_wall(r, "map_board", (x0 + x1) / 2 + 1.2, 1.1)
    on_wall(r, "wall_clock", x0 + 0.6, 2.0)


def R_infirmary(r):
    R_barrack(r); put(r, "medical_box", (r[3] + r[4]) / 2, (r[5] + r[6]) / 2, 0); put(r, "vintage_cabinet_01", r[4] - 0.5, r[6] - 0.5, 180)


def R_officers(r):    # #10 British officers' quarters + dining
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    t = put(r, "dining_table", (x0 + x1) / 2, (y0 + y1) / 2 + 0.3, 0)
    for dx in (-0.7, 0.7):
        put(r, "chair", (x0 + x1) / 2 + dx, (y0 + y1) / 2 - 0.5, 0); put(r, "chair", (x0 + x1) / 2 + dx, (y0 + y1) / 2 + 1.1, 180)
    along(r, ["vintage_cabinet_01", "painted_wooden_cabinet"], "N", start=0.4); on_wall(r, "wall_clock", (x0 + x1) / 2, 2.0)
    on_top(r, t, "vintage_oil_lamp")


def R_mortuary(r):
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    put(r, "sheet_table", (x0 + x1) / 2 - 1.3, y1 - 0.9, 0); put(r, "sheet_table", (x0 + x1) / 2 + 1.3, y1 - 0.9, 0)
    put(r, "medical_box", x1 - 0.5, (y0 + y1) / 2, 0)


def R_lockup(r):      # interrogation room with table and chairs (video sample5); the cage, chains and graffiti are in the structure
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    cx, cy = (x0 + x1) / 2 - 0.8, (y0 + y1) / 2 - 0.1
    t = put(r, "WoodenTable_03", cx, cy, 0, src="survey")
    put(r, "chair", cx, cy - 0.85, 0, src="survey"); put(r, "chair", cx, cy + 0.85, 180, src="survey")
    if t: on_top(r, t, "vintage_oil_lamp", 0.2, 0.0, 0)
    put(r, "folding_wooden_stool", x0 + 0.6, y1 - 0.6, 0)


def R_armoury(r):     # rifles on the racks, crates and ammunition boxes
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    # rifles stand upright in the open racks (build_structures.py: butt trough 0.15 m high, notched top rail 1.15-1.21 m
    # on the wall side), leaning 8 degrees back against the rail
    me = LIB.get("bolt_action_rifle_7_62"); L = DIM["bolt_action_rifle_7_62"].x if me else 0
    for sx in ((-1.45, 1.45) if me else ()):
        s = 1 if sx > 0 else -1; t = math.radians(8)
        ex = Vector((s * math.sin(t), 0, math.cos(t))); ez = Vector((-s * math.cos(t), 0, math.sin(t))); ey = ez.cross(ex)
        Rm = Matrix((ex, ey, ez)).transposed().to_4x4()
        for k in (1, 4, 7, 10, 13):
            p0 = Vector((sx + s * 0.02, -0.85 + k * 0.21, 0.15)) + ex * (L / 2)        # butt on the trough (0.15 m)
            o = bpy.data.objects.new(f"INT_{rn.split(' ')[0][:24]}_bolt_action_rifle_7_62", me); top.objects.link(o)
            o.matrix_world = F @ Matrix.Translation(p0) @ Rm; o["source"] = "typical"; o["room"] = rn
            placed_aabb.append(_register(o))
    put(r, "WoodenMilitaryCrate", (x0 + x1) / 2, y1 - 0.6, 0); put(r, "AmmoBox", (x0 + x1) / 2 + 0.6, y1 - 1.2, 20); put(r, "AmmoBox", (x0 + x1) / 2 - 0.6, y1 - 1.2, -15)


def R_pillbox(r):     # rifle on the gun ledge, ammunition boxes, stool (PB3 hill / PB4 round coastal, pillboxes.py)
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    round_ = "coast" in rn                                        # PB4 (the #1/#2/#37 ruins have no floor room, so no props)
    a, d = (60.0, 1.08) if round_ else (15.0, 1.575)          # along the ledge under a rifle loophole (ledge top 1.0 m, below the sill)
    put(r, "bolt_action_rifle_7_62", d * math.cos(math.radians(a)), d * math.sin(math.radians(a)), a + 90, lz=1.05, tries=3)
    put(r, "AmmoBox", 0.0, -0.9, 0); put(r, "folding_wooden_stool", -0.2, 0.6, 0)
    if round_: put(r, "AmmoBox", 0.55, -0.6, 35, tries=3)         # a second box (six to eight men served the post)


def R_tunnel(r, kind):   # props against the side walls: the back wall now opens into the corridor
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    cy = (y0 + y1) / 2
    if kind == "comms":
        t = put(r, "WoodenTable_03", x1 - 0.35, cy, 90, slide=(0, 1)); on_top(r, t, "vintage_radio_transceiver", 0, 0, 270)
        put(r, "metal_stool_01", x1 - 0.35, cy + 0.95, 0, tries=4, slide=(0, 1))          # beside the radio table, out of the path
    elif kind == "generator":
        put(r, "JerrycanGreen", x0 + 0.3, cy - 0.3, 90, slide=(0, 1)); put(r, "JerrycanGreen", x0 + 0.3, cy + 0.2, 90, slide=(0, 1))
        put(r, "metal_toolbox", x1 - 0.3, cy, 90, slide=(0, 1))
    else:
        put(r, "OldMilitaryCrate", x0 + 0.45, cy, 90, slide=(0, 1))
    put(r, "vintage_oil_lamp", x1 - 0.25, y0 + 0.5, 0)


def R_chamber(r):     # #29 (S): gallery chamber already has benches, stools, frames, bulbs; add hoist sign + ammunition boxes
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    # (AMMUNITION HOIST / ESCAPE ROUTE signs are modelled with the openings in build_structures.bunker())
    put(r, "AmmoBox", x0 + 0.5, y1 - 0.5, 10); put(r, "AmmoBox", x0 + 0.5, y1 - 0.9, -10); put(r, "shells", x1 - 0.5, y1 - 0.4, 180)


def R_exhibit(r):     # S2 / S5: exhibition room (typical displays: shells, ammunition, uniforms, framed photos)
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    put(r, "mannequin", x0 + 1.0, y1 - 0.8, 180); put(r, "flag_UK", x0 + 2.0, y1 - 0.4, 180)
    tb = [put(r, key, (x0 + x1) / 2 + (k - 0.5) * 3.0, (y0 + y1) / 2 + 0.5, 0) for k, key in enumerate(["dining_table", "WoodenTable_03"])]
    on_top(r, tb[0], "shells"); on_top(r, tb[1], "AmmoBox", 0.25, 0.0); on_top(r, tb[1], "VintageBinocular", -0.3, -0.1)
    for k in range(3): on_wall(r, "hanging_picture_frame_01", x0 + 2.2 + k * 1.6, 1.3)
    put(r, "bolt_action_rifle_7_62", x1 - 0.5, (y0 + y1) / 2, 90)


def R_store(r):
    along(r, ["steel_frame_shelves_01", "WoodenMilitaryCrate", "OldMilitaryCrate", "JerrycanGreen", "JerrycanGreen", "metal_toolbox"], "N")   # (no modern red hazard drums)


def R_hut(r):
    put(r, "folding_wooden_stool", r[4] - 0.45, r[6] - 0.45, 0, tries=6, slide=(1, 0)); put(r, "wicker_basket_01", r[3] + 0.4, r[6] - 0.35, 0)


def R_guard(r):
    put(r, "folding_wooden_stool", (r[3] + r[4]) / 2, (r[5] + r[6]) / 2, 0); put(r, "vintage_oil_lamp", r[3] + 0.4, r[6] - 0.4, 0)


def R_obspost(r):     # ground floor: stores; upper floor (3.4 m) handled below
    put(r, "AmmoBox", r[3] + 0.5, r[6] - 0.5, 0)


def R_blue(r):        # B15 already has bunks + table: add kit, lamp, rifle
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = r
    put(r, "vintage_oil_lamp", -1.5, -1.2, 0, lz=0.75); put(r, "bolt_action_rifle_7_62", x1 - 0.3, 0.0, 90)
    for xx in (-5.0, -3.0, -1.0, 2.0, 4.0): put(r, "vintage_suitcase", xx, 1.0, 0, tries=2, step=0.1)


def recipe(rn, floor_name):
    m = re.match(r"R(\d\d)_", rn); no = int(m.group(1)) if m else 0
    if rn.startswith("B07"): return R_cafe
    if rn.startswith("B15"): return R_blue
    if rn.startswith("WarMuseumEntrance2") and floor_name.startswith("BldgBody"): return R_ticket
    if rn.startswith("WarMuseumEntrance_") and floor_name.startswith("LeftPier"): return R_guard
    if rn.startswith("R29"): return R_chamber if "Chamber" in floor_name else None
    if no in (6, 13, 14, 15, 16, 18, 20, 21, 22): return R_barrack
    if no in (12, 17): return R_cook
    if no == 3: return R_office
    if no == 11: return lambda r: R_office(r, radio=True)
    if no == 9: return R_infirmary
    if no == 10: return R_officers
    if no == 4: return R_mortuary
    if no == 19: return R_lockup
    if no == 35 or "Armoury" in rn: return R_armoury
    if no in (1, 2, 37) or "Pill_box" in rn: return R_pillbox
    if no == 24: return R_obspost
    if "Corridor" in floor_name: return None                    # portal corridors stay clear up to the grille
    if no == 8: return lambda r: R_tunnel(r, "comms")
    if no == 26 or no == 23: return lambda r: R_tunnel(r, "store")
    if "torture" in rn.lower() or "Generator" in rn: return lambda r: R_tunnel(r, "generator")
    if rn.startswith(("S2_", "S5_")): return R_exhibit
    if rn.startswith(("S5b", "S6")): return R_store
    if rn.startswith(("S3", "S4")): return R_hut
    return None


KEEPOUT = []          # entry zones inside the current building's doors / portals (never furnished)
OPEN = [None]         # the current building without window dressing / door leaves: rays through it find wall openings
SKIP_OPEN = re.compile(r"(Window|Frame|Louvre|Screen|Shutter|Glass|Grille|Bars|Door|Gate|Curtain|Blind|Sill)", re.I)


def door_keepouts(objs):
    out = []
    rts = {top_root(o) for o in objs}
    for o in objs:
        leaf = "Door" in o.name and "Open" in o.name
        portal = o.name.endswith("_ConcretePortal") or o.name.endswith("R29_FrontFacade")
        if not (leaf or portal): continue
        mw = world(o); c = sum((mw @ Vector(b) for b in o.bound_box), Vector()) / 8; c0 = world(top_root(o)).translation
        inward = (mw.to_3x3() @ Vector((0, 1, 0))) if portal else Vector((c0.x - c.x, c0.y - c.y, 0))
        inward.z = 0; inward.normalize(); side = Vector((-inward.y, inward.x, 0))
        z0 = c0.z - 0.5
        ring = [c + side * sx + inward * dy for dy in (-0.2, 1.6) for sx in (-0.55, 0.55)]
        vs = [tuple((p.x, p.y, z)) for z in (z0, z0 + 3.0) for p in ring]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        out.append(BVHTree.FromPolygons(vs, fs))
    return out


def kind_of(rn, floor_name):
    m = re.match(r"R(\d\d)_", rn); no = int(m.group(1)) if m else 0
    if no in (6, 13, 14, 15, 16, 18, 20, 21, 22) or rn.startswith("B15"): return "barrack"
    if no in (12, 17): return "cook"
    if no in (3, 11): return "office"
    if no == 9: return "infirmary"
    if no == 10: return "officers"
    if rn.startswith(("S2_", "S5_")): return "exhibit"
    if rn.startswith(("S5b", "S6")): return "store"
    if rn.startswith("B07"): return "cafe"
    if rn.startswith("WarMuseumEntrance2"): return "office_plaza"
    return None


def ceiling(room, lx, ly):
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    p = F @ Vector((lx, ly, zt + 0.3)); hit = gb.ray_cast(p, (F.to_3x3() @ Vector((0, 0, 1))).normalized(), 8.0) if gb else (None,)
    return (F.inverted() @ hit[0]).z if hit[0] is not None else None


def wall_behind(room, lx, ly, lz, direction):
    """True if there is solid wall within 0.2 m behind (lx, ly) at height lz (so nothing hangs over a window opening)."""
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    p = F @ Vector((lx, ly, zt + lz)); d = (F.to_3x3() @ Vector(direction)).normalized()
    hit = gb.ray_cast(p, d, 0.35) if gb else (None,)
    return hit[0] is not None


def decorate_wall(room, key, lx, height, wall="N", src="typical"):
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    d = DIM.get(key)
    if d is None: return None
    for k in range(5):
        off = ((k + 1) // 2) * 0.6 * (1 if k % 2 == 0 else -1)
        if wall == "N":
            px, py, rz, dirv = lx + off, y1 - d.y / 2 - 0.015, 180, (0, 1, 0)
        elif wall == "E":
            px, py, rz, dirv = x1 - d.y / 2 - 0.015, lx + off, 90, (1, 0, 0)
        else:
            px, py, rz, dirv = x0 + d.y / 2 + 0.015, lx + off, -90, (-1, 0, 0)
        if all(wall_behind(room, px, py, height + d.z * f, dirv) for f in (0.1, 0.9)):
            o = put(room, key, px, py, rz, src, lz=height, tries=1, stack=False)
            if o: return o
    skipped.append((rn, key, "no wall")); return None


def fill(room, kind):
    """Second pass for larger rooms: ceiling lamps, wall notices / frames, and furniture in the middle of the room."""
    rn, fl, F, x0, x1, y0, y1, zt, objs, gb = room
    L_, W_ = x1 - x0, y1 - y0
    if kind is None or L_ * W_ < 18: return
    cy = (y0 + y1) / 2
    # ceiling lamps every ~4.5 m along the centre line
    if "hanging_industrial_lamp" in DIM:
        n = max(1, int(L_ / 4.5))
        for i in range(n):
            lx = x0 + L_ * (i + 0.5) / n; c = ceiling(room, lx, cy)
            if c is not None and c - zt > 2.4:
                h = DIM["hanging_industrial_lamp"].z * 0.75
                put(room, "hanging_industrial_lamp", lx, cy, 0, lz=c - zt - h - 0.01, tries=3, step=0.4, scale=0.75, stack=False)
    # notices on the end walls, frames on the back wall between the furniture
    decorate_wall(room, "notice_board", cy, 1.2, "E"); decorate_wall(room, "notice_board", cy, 1.2, "W")
    for k in range(max(1, int(L_ / 5))):
        decorate_wall(room, "hanging_picture_frame_01", x0 + L_ * (k + 0.5) / max(1, int(L_ / 5)), 1.45)
    if kind in ("barrack", "infirmary"):
        if "old_bed_frame" in DIM:            # second row of beds along the front wall (doors are kept clear by KEEPOUT)
            d = DIM["old_bed_frame"]; x = x0 + 0.6
            while x < x1 - 0.6:
                put(room, "old_bed_frame", x + 0.45, y0 + d.y / 2 + 0.08, 180, tries=3, step=0.2); x += 1.5
        for k in range(max(1, int(L_ / 7))):    # mess tables with stools down the middle
            tx = x0 + L_ * (k + 0.5) / max(1, int(L_ / 7))
            t = put(room, "dining_table", tx, cy, 0, tries=6, step=0.5)
            if t:
                tx = (room[2].inverted() @ t.matrix_world.translation).x          # where the table actually went
                for dx in (-0.6, 0.6):
                    for dy in (-0.95, 0.95): put(room, "folding_wooden_stool", tx + dx, cy + dy, 0, tries=2, step=0.15)
                on_top(room, t, "vintage_oil_lamp")
        if kind == "infirmary": put(room, "medical_box", x1 - 1.5, cy, 0, lz=0.0)
    elif kind == "cook":
        for k in range(max(1, int(L_ / 6))):
            tx = x0 + L_ * (k + 0.5) / max(1, int(L_ / 6))
            t = put(room, "dining_table", tx, cy, 90, tries=6, step=0.5)
            if t:
                on_top(room, t, "pot_enamel_01", -0.3, 0.2); on_top(room, t, "pot_enamel_01", 0.25, 0.5, 40)
                on_top(room, t, "wicker_basket_01", -0.25, -0.2)   # clear of the small raised item at the table's far end
        put(room, "rice_sacks", x1 - 0.7, y1 - 1.6, 0, tries=6); put(room, "rice_sacks", x0 + 0.8, y1 - 1.8, 20, tries=6)
        for k in range(2): put(room, "ceramic_pot", x1 - 0.5, cy - 0.6 + k * 0.8, 0, tries=4, scale=1.3)
        put(room, "steel_frame_shelves_01", x0 + 0.35, cy, 90, tries=6, slide=(0, 1))
    elif kind in ("office", "office_plaza"):
        t = put(room, "dining_table", (x0 + x1) / 2 + 0.8, cy, 0, tries=6, step=0.5)
        if t:
            tx = (room[2].inverted() @ t.matrix_world.translation).x; on_top(room, t, "flat_map", 0, 0, 5)
            for dx in (-0.7, 0.7): put(room, "chair", tx + dx, cy - 1.0, 0, tries=2, step=0.15)
        ck = "vintage_cabinet_01" if kind == "office" else "steel_frame_shelves_01"; dd = DIM[ck].y / 2 + 0.06
        (put(room, ck, x1 - 0.5, y1 - 0.5, 180, tries=14, step=0.4)             # back wall; if it is all windows,
         or put(room, ck, x1 - dd, cy, 90, tries=10, step=0.4, slide=(0, 1))   # then the end walls
         or put(room, ck, x0 + dd, cy, -90, tries=10, step=0.4, slide=(0, 1)))
    elif kind == "exhibit":
        for k in range(2):
            tx = x0 + L_ * (0.3 + 0.4 * k)
            t = put(room, "WoodenTable_03", tx, cy - 1.5, 0, tries=4, step=0.5)
            on_top(room, t, "AmmoBox", -0.3, 0.0); on_top(room, t, "binder_notebook", 0.35, 0.0, 10)
        put(room, "mannequin", x1 - 1.0, y1 - 0.8, 180, tries=12, step=0.4); put(room, "WoodenMilitaryCrate", x1 - 1.0, cy, 0, tries=4)
    elif kind == "store":
        pitch = max(1.2, DIM["WoodenMilitaryCrate"].x + 0.15)        # stacks a hand's width apart, whatever the crate size
        for k in range(3):
            o = put(room, "WoodenMilitaryCrate", (x0 + x1) / 2 + (k - 1) * pitch, cy, 0, tries=4, step=0.3)
            on_top(room, o, "OldMilitaryCrate")                         # on the crate where it actually went


done = 0
for rn, fl, F, x0, x1, y0, y1, zt, objs in rooms:
    fn = recipe(rn, fl.name)
    if fn is None or fl.name.startswith("B08"): continue
    gb = group_bvh(objs, fl); KEEPOUT[:] = door_keepouts(objs)
    OPEN[:] = [group_bvh([x for x in objs if not SKIP_OPEN.search(x.name)], fl)]
    fn((rn, fl, F, x0, x1, y0, y1, zt, objs, gb)); done += 1
    fill((rn, fl, F, x0, x1, y0, y1, zt, objs, gb), kind_of(rn, fl.name))

# R05 open theatre (teal shed has no floor slab): survey items = earthen jars, wooden bed, board, motorcycle (jars/bed exist
# as simple shapes); add real jars and a bedstead beside them
OPEN[:] = [None]      # R05 shed / R24 view slits: no window test (binoculars belong at the slits)
for rn, objs in groups.items():
    if rn.startswith("R05_"):
        rt = next(o for o in objs if o.parent is None) if any(o.parent is None for o in objs) else objs[0].parent
        while rt.parent: rt = rt.parent
        F = world(rt); room = (rn, None, F, -2.8, 2.8, -2.3, 2.3, 0.0, objs, group_bvh(objs, None))
        for x, y in ((-2.2, -1.6), (-1.5, -1.9), (2.2, 1.5)): put(room, "ceramic_pot", x, y, random.uniform(0, 360), "survey", tries=4, step=0.2, scale=1.6, stack=True, support=False)   # "large earthen jars"
        # (the survey's wooden bed and board are already modelled in the shed itself)
    if rn.startswith("R24_"):   # observation post upper floor (+3.48): binoculars and a stool at the view slits
        fl = next((o for o in objs if o.name.endswith("ObservationTower_Floor")), None)
        if fl:
            F = world(fl); room = (rn, fl, F, -1.3, 1.3, -1.3, 1.3, 3.48, objs, group_bvh(objs, fl))
            put(room, "VintageBinocular", 0.6, 1.0, 180, lz=0.0, tries=3, stack=True); put(room, "folding_wooden_stool", 0.6, 0.6, 0, tries=3, stack=True)   # floor height given by hand: settle onto the real slab

print("FURNISHED rooms", done, "props", len(top.objects))
from collections import Counter
print("BY SOURCE", Counter(o["source"] for o in top.objects))
for s in skipped: print("SKIPPED", s)
for lib in list(bpy.data.libraries): bpy.data.libraries.remove(lib)
pc = bpy.data.collections.get("_proc")
if pc: bpy.data.collections.remove(pc)
finish(top, OUT, "Interior props: survey-confirmed items + typical 1940s fort furnishings (Poly Haven CC0 + procedural)")
