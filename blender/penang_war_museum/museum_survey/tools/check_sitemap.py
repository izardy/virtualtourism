"""Automatic quality checks of the assembled site map (run after assemble_sitemap.py; does not modify the file).
blender -b penang_war_museum_sitemap.blend --python check_sitemap.py
 1 FLOATING  every structure's lowest vertices vs the terrain under them (> 15 cm gap = floating)
 2 FLOORS    terrain must not poke through any ground-floor slab (*_Floor objects), sampled inside each floor outline
 3 DOORWAYS  ground just outside every door leaf / tunnel portal must not be > 35 cm above the floor (blocked entrance)
 4 FRONTS    colonnade verandah fronts, observation post and pillbox doors: at least half of the front must be clear
 5 INTRUSIONS nothing from another model inside a room, up to its own roof (interior props excepted)
 6 DOOR PATHS the first 1.4 m inside every door / portal is free of interior props
 7 ROOFS     straight up from every room hits the building's own roof
 8 WALL GAPS no daylight between wall tops and roof (horizontal rays above door height)
 9 OPENINGS  no terrain inside any door / portal opening (horizontal rays through it)
 10 STAIRS   risers <= 0.32 m, treads >= 0.12 m, 1.9 m head room, a landing at both ends
 11 SUNK     small standing things (posts, lamps, signs, boards, props) stand ON the ground: not buried > 15 cm all round
 12 FEET     every slender upright part (post, pillar, column, leg; each loose piece of a mesh) meets what is under it:
             the surface beside its foot is not > 12 cm above it all round (buried in ground, kerb, plinth or slab) or
             > 12 cm below it all round (floating). Hanging, window and roof-frame pieces and set-in posts are named exceptions
 13 PROPS    every standing interior prop rests on what is under it (floor, rug, table top, crate lid, shelf, ground):
             not > 3 cm into it, not > 3 cm above it however high (nothing under it at all also counts as floating), and
             at least half of its base on it (not hanging off a table edge). Wall-mounted and hanging items are skipped
 14 WALLS    no interior prop reaches > 3 cm into a wall, partition, vault or slab: for its extreme points, the segment
             from the prop's centre to the point must not pass through the building
 15 OVERLAP  no two pieces of furniture pass through each other (interior props, and props vs furniture modelled in the
             buildings): where meshes cross, the deepest vertex of one inside the other must be <= 3 cm (resting contact is
             fine), and no prop may sit wholly inside another
 16 WINDOWS  no interior prop stands in front of a window or hangs over one (a wall opening whose sill is > 0.35 m above the floor):
             horizontal rays from inside the room to each wall, at 0.15 m steps up to the ceiling; where a ray leaves
             through a window, it must not meet a prop in the last 1.1 m before the wall. Window frames, louvres,
             screens, grilles and door leaves don't count as wall. Reports windows more than 25 % covered
Prints one summary line per check and the offenders."""
import bpy, math, re
from mathutils import Vector
from mathutils.bvhtree import BVHTree

dg = bpy.context.evaluated_depsgraph_get()
TER = next(o for o in bpy.data.objects if o.name.startswith("PWM_Terrain"))
bvh = BVHTree.FromObject(TER, dg)


def tz(x, y):
    h = bvh.ray_cast(Vector((x, y, 1000)), Vector((0, 0, -1)))
    return h[0].z if h[0] else None


def top_root(o):
    while o.parent: o = o.parent
    return o


groups = {}
for inst in [o for o in bpy.context.scene.objects if o.instance_type == 'COLLECTION']:
    if "Vegetation" in inst.name or "Interiors" in inst.name: continue
    for o in inst.instance_collection.all_objects:
        if o.type == 'MESH': groups.setdefault(top_root(o), []).append(o)

def _hull2(pts):
    pts = sorted(set((round(x, 4), round(y, 4)) for x, y in pts))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _inside(x, y, h, margin=0.0):
    """inside convex hull h (counter-clockwise) by at least `margin`"""
    for (ax, ay), (bx, by) in zip(h, h[1:] + h[:1]):
        L = math.hypot(bx - ax, by - ay) or 1e-9
        if ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / L < margin: return False
    return True


# 1 floating bases
fl = []
for rt, objs in groups.items():
    vs = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    if not vs: continue
    mz = min(v.z for v in vs); base = [v for v in vs if v.z < mz + 0.05]
    g = [v.z - t for v in base[::max(1, len(base) // 400)] if (t := tz(v.x, v.y)) is not None]
    if g and max(g) > 0.15: fl.append((max(g), rt.name))
print(f"1 FLOATING  {len(fl)} of {len(groups)} structures float > 15 cm"); [print(f"   {g:5.2f} m  {n}") for g, n in sorted(fl, reverse=True)]

# 2 terrain through floors
nf, pk = 0, []
for rt, objs in groups.items():
    for o in objs:
        if not (o.name.split(".")[0].endswith("_Floor") or "Interior_Floor" in o.name): continue
        mw = o.matrix_world; lv = [v.co for v in o.data.vertices]
        x0, x1 = min(v.x for v in lv), max(v.x for v in lv); y0, y1 = min(v.y for v in lv), max(v.y for v in lv); zt = max(v.z for v in lv)
        if (mw @ Vector((0, 0, zt))).z > rt.matrix_world.translation.z + 0.6: continue      # upper storeys
        if "_UG_" in o.name: continue                         # underground: the hill is meant to be above it (checks 5 and 7 cover it)
        w = -9
        hl = _hull2([(v.x, v.y) for v in lv])                  # real outline (octagonal pillbox floors are not their box)
        for i in range(9):
            for j in range(9):
                lx_, ly_ = x0 + 0.15 + (x1 - x0 - 0.3) * i / 8, y0 + 0.15 + (y1 - y0 - 0.3) * j / 8
                if not _inside(lx_, ly_, hl, 0.15): continue
                p = mw @ Vector((lx_, ly_, zt))
                t = tz(p.x, p.y)
                if t is not None: w = max(w, t - p.z)
        nf += 1
        if w > 0.02: pk.append((w, o.name))
print(f"2 FLOORS    {len(pk)} of {nf} ground floors have terrain poking through"); [print(f"   {w:5.2f} m  {n}") for w, n in sorted(pk, reverse=True)]

# 3 doorways
nd, bl = 0, []
for rt, objs in groups.items():
    rz = rt.matrix_world.translation.z; c0 = rt.matrix_world.translation
    for o in objs:
        leaf = "Door" in o.name and "Open" in o.name
        portal = o.name.endswith("_ConcretePortal") or o.name.endswith("R29_FrontFacade")
        if not (leaf or portal): continue
        mw = o.matrix_world; c = sum((mw @ Vector(b) for b in o.bound_box), Vector()) / 8
        if portal: out = mw.to_3x3() @ Vector((0, -1, 0))
        else: out = Vector((c.x - c0.x, c.y - c0.y, 0))
        out.z = 0; out.normalize(); side = Vector((-out.y, out.x, 0))
        dists = (0.6, 1.0, 1.5) if portal else (1.2, 1.6, 2.1)    # a door leaf swings ~1 m into the room: start outside the opening
        w = max(((tz(q.x, q.y) or -99) - rz for d in dists for s in (-0.4, 0, 0.4) for q in [c + out * d + side * s]))
        nd += 1
        if w > 0.35: bl.append((w, o.name))
print(f"3 DOORWAYS  {len(bl)} of {nd} doorways blocked by ground"); [print(f"   {w:5.2f} m  {n}") for w, n in sorted(bl, reverse=True)]

# 4 building fronts without door leaves
nfr, fb = 0, []
for rt, objs in groups.items():
    rz = rt.matrix_world.translation.z; M_ = rt.matrix_world
    for o in objs:
        lv = [v.co for v in o.data.vertices]
        if o.name.endswith("_Storey1_Walls") or o.name.endswith("ObservationTower_Walls"):
            slab = next((x for x in objs if x.name.endswith("_RoofSlab_Floors") and x.parent == o.parent), None)
            y0 = min(v.co.y for v in slab.data.vertices) if slab else min(v.y for v in lv)
            xa, xb = min(v.x for v in lv), max(v.x for v in lv)
            cols = [[M_ @ Vector((xa + 0.8 + k, y0 - d, 0)) for d in (0.6, 1.2)] for k in range(int(xb - xa - 1.6) + 1)]
        elif re.search(r"Pill_box.*_Body$", o.name.split(".")[0]):
            a = math.radians(315); cols = [[M_ @ Vector((math.cos(a) * d, math.sin(a) * d, 0)) for d in (2.6, 3.2)]]
        else:
            continue
        ok = sum(1 for col in cols if max((tz(p.x, p.y) or -99) - rz for p in col) < 0.35)
        nfr += 1
        if ok < max(1, len(cols) // 2): fb.append((rt.name, ok, len(cols)))
print(f"4 FRONTS    {len(fb)} of {nfr} building fronts mostly blocked"); [print(f"   {n}: {a}/{b} clear") for n, a, b in fb]

# 5 intrusions: nothing from another model (walkway, trees, neighbours) inside an enterable room, up to its own roof
sc = bpy.context.scene
owner = {}
for rt, objs in groups.items():
    for o in objs: owner[o.name] = rt.name
ni, intr = 0, []
for rt, objs in groups.items():
    for o in objs:
        if not (o.name.split(".")[0].endswith("_Floor") or "Interior_Floor" in o.name): continue
        mw = o.matrix_world; lv = [v.co for v in o.data.vertices]
        x0, x1 = min(v.x for v in lv), max(v.x for v in lv); y0, y1 = min(v.y for v in lv), max(v.y for v in lv); zt = max(v.z for v in lv)
        hits = set(); hl = _hull2([(v.x, v.y) for v in lv])     # sample inside the real outline (round rooms)
        for i in range(5):
            for j in range(5):
                lx_, ly_ = x0 + 0.3 + (x1 - x0 - 0.6) * i / 4, y0 + 0.3 + (y1 - y0 - 0.6) * j / 4
                if not _inside(lx_, ly_, hl, 0.2): continue
                p = mw @ Vector((lx_, ly_, zt + 0.05))
                ok, loc, nrm, idx, ob, m_ = sc.ray_cast(dg, p, Vector((0, 0, 1)), distance=6.0)      # first thing above must be the room's own roof
                if ok and owner.get(ob.name) != rt.name and not ob.name.startswith("INT_"): hits.add(ob.name)   # furniture belongs in rooms
        ni += 1
        if hits: intr.append((o.name, sorted(hits)[:4]))
print(f"5 INTRUSIONS {len(intr)} of {ni} rooms have other models' geometry inside (below their own roof)"); [print(f"   {n}: {h}") for n, h in intr]

# 6 furniture never blocks a doorway: the first 1.4 m inside every door / portal must be free of interior props
nd6, blk = 0, []
for rt, objs in groups.items():
    c0 = rt.matrix_world.translation
    for o in objs:
        leaf = "Door" in o.name and "Open" in o.name
        portal = o.name.endswith("_ConcretePortal") or o.name.endswith("R29_FrontFacade")
        if not (leaf or portal): continue
        mw = o.matrix_world; c = sum((mw @ Vector(b) for b in o.bound_box), Vector()) / 8
        inward = (mw.to_3x3() @ Vector((0, 1, 0))) if portal else Vector((c0.x - c.x, c0.y - c.y, 0))
        inward.z = 0; inward.normalize(); side = Vector((-inward.y, inward.x, 0))
        hit = None
        for d in (0.4, 0.8, 1.2):
            for s_ in (-0.3, 0.0, 0.3):
                q = c + inward * d + side * s_; q.z = rt.matrix_world.translation.z + 1.9
                ok, loc, nrm, idx, ob, m_ = sc.ray_cast(dg, q, Vector((0, 0, -1)), distance=2.0)
                if ok and ob.name.startswith("INT_"): hit = ob.name
        nd6 += 1
        if hit: blk.append((o.name, hit))
print(f"6 DOOR PATHS {len(blk)} of {nd6} doorways have furniture in the way"); [print(f"   {n}: {h}") for n, h in blk]

# 7 roofs: from every room, straight up must hit the building's own roof / upper floor (not open sky)
# 8 wall gaps: above the tallest door (2.4 m) and below the ceiling, horizontal rays from the room centre must hit the
#   building's own wall in every direction (a miss = daylight gap between wall top and roof, like the old ticket office)
n7, open_roof, n8, gaps = 0, [], 0, []


def cast_skip_props(p, d, dist):
    """ray_cast that passes through interior props (INT_*), so furniture and lamps don't count as walls or ceilings."""
    travelled = 0.0
    while travelled < dist:
        ok, loc, nrm, idx, ob, m_ = sc.ray_cast(dg, p, d, distance=dist - travelled)
        if not ok or not ob.name.startswith("INT_"): return ok, loc, ob
        travelled += (loc - p).length + 0.01; p = loc + d * 0.01
    return False, None, None

for rt, objs in groups.items():
    for o in objs:
        if not (o.name.split(".")[0].endswith("_Floor") or "Interior_Floor" in o.name): continue
        if "Trench" in o.name: continue                       # open-air trench floors are meant to be open
        mw = o.matrix_world; lv = [v.co for v in o.data.vertices]
        x0, x1 = min(v.x for v in lv), max(v.x for v in lv); y0, y1 = min(v.y for v in lv), max(v.y for v in lv); zt = max(v.z for v in lv)
        up = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
        miss = 0; ceil = []; hl = _hull2([(v.x, v.y) for v in lv])
        for i in range(4):
            for j in range(4):
                lx_, ly_ = x0 + 0.4 + (x1 - x0 - 0.8) * i / 3, y0 + 0.4 + (y1 - y0 - 0.8) * j / 3
                if not _inside(lx_, ly_, hl, 0.2): continue
                p = mw @ Vector((lx_, ly_, zt + 0.1))
                ok, loc, ob = cast_skip_props(p, up, 12.0)
                if not ok or owner.get(ob.name) != rt.name: miss += 1
                elif ok: ceil.append((loc - p).length)
        n7 += 1
        if miss: open_roof.append((o.name, miss))
        if not ceil: continue
        hc = min(ceil)
        if hc < 2.6: continue                                   # low rooms: doors reach the ceiling, nothing to test
        n8 += 1
        c = mw @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, zt + 0.1))
        bad = 0
        for z in (2.45, (2.45 + hc) / 2, hc - 0.05):
            if z >= hc: continue
            for k in range(16):
                a = 2 * math.pi * k / 16
                d = (mw.to_3x3() @ Vector((math.cos(a), math.sin(a), 0))).normalized()
                ok, loc, ob = cast_skip_props(c + up * z, d, 40.0)
                if not ok or owner.get(ob.name) != rt.name: bad += 1
        if bad: gaps.append((o.name, bad))
print(f"7 ROOFS     {len(open_roof)} of {n7} rooms open to the sky somewhere"); [print(f"   {n}: {m}/16 rays escape") for n, m in open_roof]
print(f"8 WALL GAPS {len(gaps)} of {n8} rooms with daylight between wall top and roof"); [print(f"   {n}: {b} rays escape") for n, b in gaps]

# 9 door openings: horizontal rays through every door / portal opening (0.4, 1.0, 1.7 m) must not hit the terrain inside it
n9, plug = 0, []
for rt, objs in groups.items():
    rz = rt.matrix_world.translation.z; c0 = rt.matrix_world.translation
    for o in objs:
        leaf = "Door" in o.name and "Open" in o.name
        portal = o.name.endswith("_ConcretePortal") or o.name.endswith("R29_FrontFacade")
        if not (leaf or portal): continue
        mw = o.matrix_world; c = sum((mw @ Vector(b) for b in o.bound_box), Vector()) / 8
        out = (mw.to_3x3() @ Vector((0, -1, 0))) if portal else Vector((c.x - c0.x, c.y - c0.y, 0))
        out.z = 0; out.normalize()
        bad = False
        for h in (0.4, 1.0, 1.7):
            p = Vector((c.x, c.y, rz + h)) + out * 2.2
            ok, loc, nrm, idx, ob, m_ = sc.ray_cast(dg, p, -out, distance=3.5)
            if ok and ob.name.startswith("PWM_Terrain"): bad = True
        n9 += 1
        if bad: plug.append(o.name)
print(f"9 OPENINGS  {len(plug)} of {n9} door / portal openings have terrain inside them"); [print(f"   {n}") for n in plug]

# 10 stairs: every stair / step run must be walkable: each riser <= 0.32 m, tread >= 0.18 m, 1.9 m head room above every
#    tread (handrails, railings and rungs ignored), and something to step onto at both ends (within 0.9 m horizontally and
#    0.35 m vertically of the first / last tread: ground, floor, landing or deck)
STAIR = ("Stair", "Steps")
IGN = ("Handrail", "Railing", "Rungs", "Cable", "INT_", "Tree", "Shrub", "Bamboo", "Plant", "Canopy", "Vine", "Netting", "Pennant", "Flag")
n10, bad10 = 0, []
for rt, objs in groups.items():
    for o in objs:
        if not any(k in o.name for k in STAIR) or "Rungs" in o.name: continue
        mw = o.matrix_world; n3 = mw.to_3x3()
        treads = []
        for pg in o.data.polygons:
            nn = (n3 @ pg.normal).normalized()
            if nn.z > 0.9 and pg.area > 0.02: treads.append(mw @ pg.center)
        if len(treads) < 3: continue
        # order along the run's main horizontal direction
        xs = [t.x for t in treads]; ys = [t.y for t in treads]
        ax = Vector((max(xs) - min(xs), max(ys) - min(ys), 0))
        lo = min(treads, key=lambda t: t.z); hi = max(treads, key=lambda t: t.z)
        d = Vector((hi.x - lo.x, hi.y - lo.y, 0))
        if d.length < 0.1: continue
        d.normalize()
        # merge treads at the same height (wide treads made of several faces)
        levels = {}
        for t in treads: levels.setdefault(round(t.z / 0.05), []).append(t)
        seq = sorted((sum((p for p in v), Vector()) / len(v) for v in levels.values()), key=lambda t: t.z)
        problems = []
        for a_, b_ in zip(seq, seq[1:]):
            rise = b_.z - a_.z; run = abs((b_ - a_).dot(d))
            if rise > 0.32: problems.append(f"riser {rise:.2f} m")
            if rise > 0.05 and run < 0.12: problems.append(f"tread {run:.2f} m")
        for t in seq:
            ok, loc, ob = cast_skip_props(t + Vector((0, 0, 0.05)), Vector((0, 0, 1)), 1.9)
            while ok and any(k in ob.name for k in IGN):
                ok, loc, ob = cast_skip_props(loc + Vector((0, 0, 0.02)), Vector((0, 0, 1)), max(0.01, 1.95 - (loc.z - t.z)))
            if ok: problems.append(f"head room {loc.z - t.z:.2f} m under {ob.name[:30]}")
        for end, sgn in ((seq[0], -1), (seq[-1], 1)):
            found = False
            for dist in (0.3, 0.6, 0.9):
                q = end + d * sgn * dist + Vector((0, 0, 0.6))
                ok, loc, nrm, idx, ob, m_ = sc.ray_cast(dg, q, Vector((0, 0, -1)), distance=1.3)
                if ok and abs(loc.z - end.z) <= 0.35 and ob != o: found = True; break
            if not found: problems.append(("no landing at the bottom" if sgn < 0 else "no landing at the top"))
        n10 += 1
        if problems: bad10.append((o.name, sorted(set(problems))[:4]))
print(f"10 STAIRS   {len(bad10)} of {n10} stair runs not walkable"); [print(f"   {n}: {p}") for n, p in bad10]

# 11 sunk: small standing things must stand on the ground, not in it. Ground-shaped parts (floors, walls, kerbs, paths,
# beds, pits, earthworks, underground parts) and planting are skipped: they are meant to meet or enter the ground.
import re as _re
SKIP11 = _re.compile(r"(UG_|Floor|Wall|Found|Plinth|Earth|Mound|Cut|Trench|Pit|Ring|Step|Stair|Slab|Pad|Drive|Path|Kerb|Bed|"
                     r"Grass|Clearing|Boulder|Rock|Fern|Shrub|Tree|Plant|Anthurium|Calathea|Bamboo|Log|Root|Spike|Stake|Apron|"
                     r"Parapet|Chute|Shaft|Collar|Cover|Tank|Slipway|Deck|Pile|Gravel|Moss|Drain|Bund|Sandbag)", _re.I)
bad11, n11 = [], 0
for inst in [o for o in bpy.context.scene.objects if o.instance_type == 'COLLECTION']:
    if "Vegetation" in inst.name or "Interiors" in inst.name: continue
    for o in inst.instance_collection.all_objects:
        if o.type != 'MESH' or not o.data.vertices or SKIP11.search(o.name): continue
        M = inst.matrix_world @ o.matrix_world; ws = [M @ v.co for v in o.data.vertices]
        xs = [w.x for w in ws]; ys = [w.y for w in ws]; zs = [w.z for w in ws]
        if max(max(xs) - min(xs), max(ys) - min(ys)) > 1.6 or max(zs) - min(zs) < 0.3: continue
        z0 = min(zs); base = [w for w in ws if w.z < z0 + 0.05]; base = base[::max(1, len(base) // 12)]
        g = [tz(w.x, w.y) for w in base]; g = [v for v in g if v is not None]
        if not g or min(g) < z0 - 0.5: continue          # not standing on the terrain (on a floor, a deck, in a cut)
        n11 += 1
        if max(g) >= max(zs) - 0.1: continue           # wholly below the terrain: an underground part, not a sunk one
        if min(g) - z0 > 0.15: bad11.append((min(g) - z0, o.name))     # buried all round (on a slope the uphill side may be in)
print(f"11 SUNK     {len(bad11)} of {n11} small standing objects buried > 15 cm"); [print(f"   {d:5.2f} m  {n}") for d, n in sorted(bad11, reverse=True)]

# 12 feet: slender upright parts must meet what is under them (catches posts hidden in a kerb or plinth, not just in terrain)
import bmesh as _bm
OK12 = _re.compile(r"(Rope|Noose|CellBars|Bars|Truss|Rafter|Purlin|Pennant|LampPost|Shrub|Bamboo|Anthurium|Fern|Plant|Stake|"
                   r"FencePosts|Pergola|GreenPost|InfoBoard|Flag|Banner|Lantern|Bulb|Cable|Rung|Ladder|Winch|ArchedFrame|Chute|UG_|WallChains)", _re.I)   # chains hang from wall brackets
PLANT12 = _re.compile(r"(Fern|Anthurium|Calathea|Shrub|Plant|Pachira|Bamboo|Tree|Grass|Vine)", _re.I)
bad12, n12 = [], 0
for inst in [o for o in bpy.context.scene.objects if o.instance_type == 'COLLECTION']:
    if "Vegetation" in inst.name or "Interiors" in inst.name: continue
    for o in inst.instance_collection.all_objects:
        if o.type != 'MESH' or len(o.data.vertices) > 20000 or OK12.search(o.name): continue
        M = inst.matrix_world @ o.matrix_world; b = _bm.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); seen = set()
        for v0 in b.verts:
            if v0.index in seen: continue
            comp, st = [], [v0]; seen.add(v0.index)
            while st:
                v = st.pop(); comp.append(v)
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w.index not in seen: seen.add(w.index); st.append(w)
            ws = [M @ v.co for v in comp]; xs = [w.x for w in ws]; ys = [w.y for w in ws]; zs = [w.z for w in ws]
            wd = max(max(xs) - min(xs), max(ys) - min(ys)); h = max(zs) - min(zs)
            if not (0.03 < wd < 0.7 and h > 0.8 and h > 3 * wd): continue
            z0 = min(zs); bot = [w for w in ws if w.z < z0 + 0.05]; top = [w for w in ws if w.z > max(zs) - 0.05]
            cb = sum(bot, Vector()) / len(bot); ct = sum(top, Vector()) / len(top)
            if Vector((ct.x - cb.x, ct.y - cb.y)).length > 0.3 * h: continue
            n12 += 1; r_ = wd / 2 + 0.04; sz = []
            for dx, dy in ((r_, 0), (-r_, 0), (0, r_), (0, -r_)):
                p_ = Vector((cb.x + dx, cb.y + dy, z0 + 0.6))
                for _k in range(6):                     # look through planting (leaves beside a post are not ground)
                    ok, loc, nr_, ix_, hob, mm_ = sc.ray_cast(dg, p_, Vector((0, 0, -1)), distance=3.0)
                    if not ok or not PLANT12.search(hob.name): break
                    p_ = loc - Vector((0, 0, 0.01))
                if ok: sz.append(loc.z)
            if not sz: continue
            if min(sz) > z0 + 0.12: bad12.append((min(sz) - z0, "buried", o.name))
            elif max(sz) < z0 - 0.12 and len(sz) == 4: bad12.append((z0 - max(sz), "floating", o.name))
        b.free()
print(f"12 FEET     {len(bad12)} of {n12} slender upright parts buried or floating > 12 cm"); [print(f"   {d:5.2f} m {k:8s} {n}") for d, k, n in sorted(bad12, reverse=True)]

# 13 props: interior props stand on the real surface under them (each tested against its neighbours' own meshes, so a foot
# that sits exactly on a floor face is "touching", and a prop never measures against itself)
import numpy as _np
from mathutils.bvhtree import BVHTree as _BVH
def _wco(M, me):
    co = _np.empty(len(me.vertices) * 3, dtype=_np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    return (_np.c_[co, _np.ones(len(co))] @ _np.array(M).T)[:, :3]
_objs = []
for inst in [o for o in bpy.context.scene.objects if o.instance_type == 'COLLECTION']:
    if "Vegetation" in inst.name: continue
    pf = "Interiors" in inst.name
    for o in inst.instance_collection.all_objects:
        if o.type != 'MESH' or not o.data.polygons or o.name.startswith("PWM_Terrain"): continue
        co = _wco(inst.matrix_world @ o.matrix_world, o.data); lo, hi = co.min(0), co.max(0)
        if not pf and (hi - lo).max() > 60: continue
        bv = _BVH.FromPolygons([tuple(v) for v in co], [tuple(p.vertices) for p in o.data.polygons])
        z0 = float(lo[2]); base = co[co[:, 2] < z0 + 0.01]
        _objs.append((o.name, pf, bv, lo, hi, z0, base[:: max(1, len(base) // 8)][:8]))
bad13, n13, wall13 = [], 0, 0
WALL13 = _re.compile(r"(picture_frame|notice_board|map_board|wall_clock|ac_unit|hanging_|sign_hoist|net_curtain)", _re.I)   # hung, not standing
for name, pf, bv, lo, hi, z0, base in _objs:
    if not pf: continue
    if WALL13.search(name): wall13 += 1; n13 += 1; continue
    near = [b for b in _objs if b[0] != name and (b[3] <= hi + 0.5).all() and (b[4] >= lo - 0.5).all()]
    sf = []
    for p in base:
        best = None
        for nm, _, bv2, *_r in near + [("terrain", None, bvh)]:
            for st in (z0 + 0.25, z0 + 0.01):
                loc = bv2.ray_cast(Vector((p[0], p[1], st)), Vector((0, 0, -1)), 100.0)[0]
                if loc is not None and (best is None or loc.z > best[0]): best = (loc.z, nm); break
        sf.append(best)
    n13 += 1
    got = [b for b in sf if b]
    if not got: bad13.append((99.0, "floating", name + "  (nothing under it)")); continue
    tp = max(z for z, _ in got)
    if tp > z0 + 0.03: bad13.append((tp - z0, "sunk", name))
    elif tp < z0 - 0.03: bad13.append((z0 - tp, "floating", name))
    elif sum(1 for b in sf if b and abs(b[0] - tp) < 0.03) < 0.5 * len(sf): bad13.append((0.0, "overhang", name))
print(f"13 PROPS    {len(bad13)} of {n13 - wall13} standing interior props sunk or floating > 3 cm"); [print(f"   {d:5.2f} m {k:8s} {n}") for d, k, n in sorted(bad13, reverse=True)]

# 14 walls: no interior prop reaches into the building (segment from the prop's centre to each extreme point)
_D14 = _np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)] +
                 [(math.cos(a), math.sin(a), 0) for a in _np.radians(_np.arange(0, 360, 15))], dtype=float)
_bld = [b for b in _objs if not b[1]]
bad14, n14 = [], 0
for inst in [o for o in bpy.context.scene.objects if o.instance_type == 'COLLECTION' and "Interiors" in o.name]:
    for o in inst.instance_collection.all_objects:
        if o.type != 'MESH' or not o.data.vertices: continue
        co = _wco(inst.matrix_world @ o.matrix_world, o.data); lo, hi = co.min(0), co.max(0)
        near = [b for b in _bld if (b[3] <= hi + 0.3).all() and (b[4] >= lo - 0.3).all()]
        n14 += 1
        if not near: continue
        c = Vector((lo + hi) / 2); worst = (0.0, None)
        for i in set(_np.argmax(co @ _D14.T, axis=0).tolist()):
            dv = Vector(co[i]) - c; L = dv.length
            if L < 1e-4: continue
            for nm, _, bv2, *_r in near:
                h = bv2.ray_cast(c, dv / L, L)
                if h[0] is not None and L - h[3] > worst[0]: worst = (L - h[3], nm)
        if worst[0] > 0.03: bad14.append((worst[0], o.name, worst[1]))
print(f"14 WALLS    {len(bad14)} of {n14} interior props reach > 3 cm into the building"); [print(f"   {d:5.2f} m  {n}  into {w}") for d, n, w in sorted(bad14, reverse=True)]

# 15 overlap: furniture passing through furniture. Box tests miss identical items side by side (coplanar faces), so this
# works on the real meshes: triangles that cross, then how deep the deepest vertex of either lies inside the other
FURN15 = _re.compile(r"(table|chair|bench|stool|bed|bunk|desk|crate|box|locker|cabinet|shelf|shelv|rack|cupboard|chest|barrel|"
                     r"drum|trunk|counter|cot|stretcher|seat|wardrobe|case|pot|basket|sack|jerrycan|radio|interior_)", _re.I)
_o15 = []
for inst in [o for o in bpy.context.scene.objects if o.instance_type == 'COLLECTION' and "Vegetation" not in o.name]:
    pf = "Interiors" in inst.name
    for o in inst.instance_collection.all_objects:
        if o.type != 'MESH' or not o.data.polygons or (not pf and not FURN15.search(o.name)): continue
        co = _wco(inst.matrix_world @ o.matrix_world, o.data); lo, hi = co.min(0), co.max(0)
        if not pf and (hi - lo).max() > 8: continue
        _o15.append((o.name, pf, _BVH.FromPolygons([tuple(v) for v in co], [tuple(p.vertices) for p in o.data.polygons]), lo, hi, co))
def _inside15(co, bv, lo, hi):
    m = ((co >= lo - 0.01) & (co <= hi + 0.01)).all(1); best = 0.0
    for v in co[m][:: max(1, int(m.sum()) // 400)]:
        loc, nrm, _i, d = bv.find_nearest(Vector(v))
        if loc is not None and (Vector(v) - loc).dot(nrm) < 0: best = max(best, d)
    return best
bad15, n15 = [], 0
for i, a in enumerate(_o15):
    for b in _o15[i + 1:]:
        if not (a[1] or b[1]) or not ((a[3] < b[4]).all() and (b[3] < a[4]).all()): continue
        n15 += 1
        if a[2].overlap(b[2]):
            d = min(max(_inside15(a[5], b[2], b[3], b[4]), _inside15(b[5], a[2], a[3], a[4])), float(min((a[4] - a[3]).min(), (b[4] - b[3]).min())))
            if d > 0.03: bad15.append((d, a[0], b[0]))
        else:
            sm, bg = (a, b) if _np.prod(a[4] - a[3]) < _np.prod(b[4] - b[3]) else (b, a)
            if (sm[3] >= bg[3] - 0.01).all() and (sm[4] <= bg[4] + 0.01).all():
                c = Vector((sm[3] + sm[4]) / 2); loc, nrm, _i, _d = bg[2].find_nearest(c)
                if loc is not None and (c - loc).dot(nrm) < 0: bad15.append((9.0, sm[0] + " (wholly inside)", bg[0]))
print(f"15 OVERLAP  {len(bad15)} of {n15} neighbouring furniture pairs pass through each other > 3 cm"); [print(f"   {d:5.2f} m  {x}  <->  {y}") for d, x, y in sorted(bad15, reverse=True)]

# 16 windows: furniture must not stand in front of windows. Windows are found geometrically: from inside the room,
# horizontal rays to points along every wall (edges of the floor's outline); a ray that leaves the building is an opening.
# Columns open down to 0.35 m are doors (or the open verandah side); the rest, grouped along the wall, are windows.
LAMP16 = _re.compile(r"(hanging_|lamp)", _re.I)                    # ceiling lamps hang in the room, not on the window
SKIP16 = _re.compile(r"(Window|Frame|Louvre|Screen|Shutter|Glass|Grille|Bars|Door|Gate|Curtain|Blind|Sill)", _re.I)
def cast16(p, d, dist):
    """first hit of the building itself (skipping props and window dressing) and the first prop on the way"""
    travelled, prop = 0.0, None
    while travelled < dist:
        ok, loc, nrm, idx, ob, m_ = sc.ray_cast(dg, p, d, distance=dist - travelled)
        if not ok: return None, prop
        t = travelled + (loc - p).length
        if ob.name.startswith("INT_"):
            if prop is None and not LAMP16.search(ob.name): prop = (ob.name, t)   # wall-hung boards count: they cover it too
        elif not SKIP16.search(ob.name): return (ob, t), prop
        travelled = t + 0.01; p = loc + d * 0.01
    return None, prop
bad16, n16 = [], 0
for rt, objs in groups.items():
    for o in objs:
        if not (o.name.split(".")[0].endswith("_Floor") or "Interior_Floor" in o.name) or "Trench" in o.name: continue
        mw = o.matrix_world; R3 = mw.to_3x3(); lv = [v.co for v in o.data.vertices]
        zt = max(v.z for v in lv); hl = _hull2([(v.x, v.y) for v in lv])
        if len(hl) < 3: continue
        ctr = Vector((sum(x for x, _ in hl) / len(hl), sum(y for _, y in hl) / len(hl)))
        upv = R3 @ Vector((0, 0, 1)); okc, locc, _ob = cast_skip_props(mw @ Vector((ctr.x, ctr.y, zt + 0.1)), upv.normalized(), 12.0)
        hc = (locc - (mw @ Vector((ctr.x, ctr.y, zt + 0.1)))).length if okc else 3.0
        rows = [0.2 + 0.15 * k for k in range(20) if 0.2 + 0.15 * k < hc - 0.1]
        # origins: the centre and points along the long axis, so partitions don't hide the walls of a long room
        ex = max(x for x, _ in hl) - min(x for x, _ in hl); ey = max(y for _, y in hl) - min(y for _, y in hl)
        ax = Vector((1, 0)) if ex >= ey else Vector((0, 1)); Lh = max(ex, ey) / 2
        origins = [ctr + ax * f * Lh for f in (-0.7, -0.35, 0.0, 0.35, 0.7) if _inside(*(ctr + ax * f * Lh), hl, 0.3)] or [ctr]
        for (ax_, ay_), (bx_, by_) in zip(hl, hl[1:] + hl[:1]):
            L = math.hypot(bx_ - ax_, by_ - ay_)
            if L < 0.6: continue
            cols = []
            for k in range(int((L - 0.4) / 0.1) + 1):
                f = (0.2 + k * 0.1) / L; sp = Vector((ax_ + (bx_ - ax_) * f, ay_ + (by_ - ay_) * f))
                org = min(origins, key=lambda q: (q - sp).length); dl = sp - org; D = dl.length
                if D < 0.5: cols.append(None); continue
                dw = (R3 @ Vector((dl.x / D, dl.y / D, 0))).normalized(); col = []
                for z in rows:
                    wall, prop = cast16(mw @ Vector((org.x, org.y, zt + z)), dw, D + 0.6)
                    opened = wall is None or wall[0].name not in {x.name for x in objs}
                    col.append((opened, prop is not None and prop[1] > D - 1.1, prop[0] if prop else None))
                cols.append(col)
            # windows: runs of columns open somewhere but closed at the bottom rows (sill > 0.35 m)
            run = []
            for col in cols + [None]:
                win = col is not None and any(c[0] for c in col) and not any(c[0] for c, z in zip(col, rows) if z <= 0.35)
                if win: run.append(col); continue
                if run:
                    cells = [c for cc in run for c in cc if c[0]]
                    blocked = [c for c in cells if c[1]]
                    n16 += 1
                    if len(blocked) > 0.25 * len(cells):
                        bad16.append((len(blocked) / len(cells), o.name, sorted({c[2] for c in blocked})[:3]))
                    run = []
print(f"16 WINDOWS  {len(bad16)} of {n16} windows more than 25 % covered by furniture"); [print(f"   {f:4.0%}  {n}: {p}") for f, n, p in sorted(bad16, reverse=True)]
