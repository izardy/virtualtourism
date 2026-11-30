"""Measure the real footprint of every structure so the site-map terrain fits the models exactly.
blender -b --factory-startup --python ground_pads.py
Reads every site_structures/*.blend (same files assemble_sitemap.py links), groups meshes by their root empty and writes
ground_pads.json next to this script:
  pads : {name, z, hull, quads}   terrain inside the footprint (+ margin) is set to the root height z (cut and fill) -> no floating
         or buried bases. The footprint is the union of each object's ground-level outline (quads); hull is only for quick bbox tests.
  cuts : {name, z, hull}   terrain faces inside the hull are removed so below-ground parts (gun pits, AA pits) stay open and
         no terrain can poke through a ground-floor slab (every object named *_Floor / *Interior_Floor is cut out)
  approaches (inside each pad): small level areas in front of every doorway (door leaves, tunnel portals, colonnade
         verandah fronts, pillbox doors) at the building's floor height, so a neighbour's apron can never block an entrance.
Hulls are 2-D convex hulls in the model frame (x, y)."""
import math
import bpy, os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(os.path.dirname(HERE))
SS = os.path.join(PRJ, "site_structures")
LINK = {"penang_war_museum_B01_B02_entrance_gate.blend": "WarMuseumEntrance",
        "penang_war_museum_B03_B04_B06_entrance_plaza.blend": "WarMuseumEntrance2"}
SKIP_FILES = ("PB1_pillbox", "PB2_pillbox", "PB3_pillbox", "PB4_pillbox", "_V_vegetation", "_I_interiors")
SKIP_ROOTS = ("(site_coords)", "(draped)", "JungleTrail")   # walkway, clearings, trails: follow the natural slope, no flat pad
# objects that never define a footprint: soft earth, nets, overhead banners and flags
UG = re.compile(r"(^|_)UG_")      # underground parts: no footprint, no floor cut; the terrain must COVER them instead
EXCL = re.compile(r"(Mound|EarthCover|EarthRim|Boulder|Netting|Vine|"
                  r"Banner|Pennant|Flag|Lamp|Lantern|Rock\d|_Board_|_Sign_|_Plaque_|_Rope|Kerb)", re.I)   # boards, signs, kerbs sit on the ground, never shape it
SUNKEN_DEPTH = 0.35   # an upward-facing floor deeper than this below the root height (a pit floor) -> cut the terrain open there
NO_CUT = re.compile(r"(Jetty|Slipway)", re.I)   # over water / shoreline: never cut


def hull(pts):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    if len(pts) < 3: return [list(p) for p in pts]
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return [list(p) for p in lo[:-1] + up[:-1]]


def world(o):
    """World matrix from the parent chain (linked objects outside a scene have no evaluated matrix_world)."""
    m = o.matrix_basis.copy()
    while o.parent:
        m = o.parent.matrix_basis @ o.matrix_parent_inverse @ m
        o = o.parent
    return m


def top_root(o):
    while o.parent: o = o.parent
    return o


pads, cuts, covers, surfaces, keepouts = [], [], [], [], []
for f in sorted(os.listdir(SS)):
    if not f.endswith(".blend") or any(s in f for s in SKIP_FILES): continue
    with bpy.data.libraries.load(os.path.join(SS, f), link=True) as (src, dst):
        dst.collections = [LINK[f]] if f in LINK else [c for c in src.collections if c.startswith("PWM_")]
    for col in dst.collections:
        groups = {}; ug = {}
        for o in col.all_objects:
            if o.type != 'MESH': continue
            rt = top_root(o)
            k = 0                                   # test only the part name, not the shared structure prefix
            while k < min(len(o.name), len(rt.name)) and o.name[k] == rt.name[k]: k += 1
            if UG.search(o.name[k:]):
                ug.setdefault(rt, []).append(o)
            elif not EXCL.search(o.name[k:]):
                groups.setdefault(rt, []).append(o)
        for rt, objs in groups.items():
            if any(s in rt.name for s in SKIP_ROOTS):        # no pad for draped groups, but their open cuts still count
                if "JungleTrail" in rt.name:                 # surveyed trail: relic placeholders keep clear of it
                    for o in objs:
                        mw = world(o); kq = hull([((mw @ v.co).x, (mw @ v.co).y) for v in o.data.vertices])
                        if len(kq) >= 3: keepouts.append({"name": o.name, "file": f, "hull": kq})
                for o in objs:
                    if "OpenCut" in o.name:
                        mw = world(o); fq = hull([((mw @ v.co).x, (mw @ v.co).y) for v in o.data.vertices])
                        if len(fq) >= 3: cuts.append({"name": o.name, "file": f, "z": 0.0, "hull": fq})
                continue
            rz = world(rt).translation.z
            contact, sunken, quads = [], [], []
            for o in objs:
                mw = world(o); vs = o.data.vertices
                bb = [mw @ Vector(c) for c in o.bound_box]
                if o.get("no_footprint"): continue          # furniture standing out on a neighbour's ground (cafe tables on the plaza)
                step = max(1, len(vs) // 3000); oc = []
                for i in range(0, len(vs), step):
                    w = mw @ vs[i].co
                    if w.z < rz + 0.6: contact.append((w.x, w.y)); oc.append((w.x, w.y))
                if o.get("ground_surface"):                 # sloped ground modelled with the structure (gate drive ramp)
                    tris = []
                    for pg in o.data.polygons:
                        if (mw.to_3x3() @ pg.normal).normalized().z < 0.5: continue
                        P = [mw @ vs[k].co for k in pg.vertices]
                        for k in range(1, len(P) - 1):
                            tris.append([[round(a.x, 3), round(a.y, 3), round(a.z - 0.04, 3)] for a in (P[0], P[k], P[k + 1])])
                    surfaces.append({"name": o.name, "file": f, "hull": hull([(t[0], t[1]) for tr in tris for t in tr]), "tris": tris})
                    continue
                if len(oc) >= 3:                            # object reaches the ground: the outline of the part TOUCHING the
                    q = hull(oc)                            # ground is footprint (a tree's canopy box is not)
                    if len(q) >= 3: quads.append(q)
                if NO_CUT.search(o.name): continue
                if "OpenCut" in o.name:                         # shaft mouths, rock cuttings: open the terrain to this outline
                    fq = hull([((mw @ v.co).x, (mw @ v.co).y) for v in o.data.vertices])
                    if len(fq) >= 3: cuts.append({"name": o.name, "file": f, "z": round(rz, 3), "hull": fq})
                    continue
                if (o.name.split(".")[0].endswith("_Floor") or "Interior_Floor" in o.name) and min(c.z for c in bb) < rz + 0.5:
                    fq = hull([((mw @ v.co).x, (mw @ v.co).y) for v in o.data.vertices])   # real outline, not the bounding box
                    if len(fq) >= 3: cuts.append({"name": o.name, "file": f, "z": round(rz, 3), "hull": fq})
                    continue
                nmat = mw.to_3x3()
                for pg in o.data.polygons:          # pit floors / steps: faces looking up, below ground
                    n = (nmat @ pg.normal).normalized()
                    if n.z > 0.7:
                        c = mw @ pg.center
                        if c.z < rz - SUNKEN_DEPTH:
                            sunken += [((mw @ vs[k].co).x, (mw @ vs[k].co).y) for k in pg.vertices]
            # doorway approaches (2 m deep, level with the floor)
            R0 = world(rt); c0 = R0.translation; appr = []
            def rect(cx, cy, ux, uy, along, across):
                vx, vy = -uy, ux
                return [[cx + ux * a + vx * b, cy + uy * a + vy * b] for a, b in ((-along / 2, -across / 2), (along / 2, -across / 2), (along / 2, across / 2), (-along / 2, across / 2))]
            for o in objs:
                mw = world(o); bb = [mw @ Vector(c) for c in o.bound_box]; cb = sum(bb, Vector()) / 8
                n_ = o.name
                if "Door" in n_ and "Open" in n_:                              # door leaf: outward = from building centre through the door
                    u = Vector((cb.x - c0.x, cb.y - c0.y)); L_ = u.length or 1; u /= L_
                    appr.append(rect(cb.x + u.x * 2.0, cb.y + u.y * 2.0, u.x, u.y, 3.6, 3.0))
                elif n_.endswith("_ConcretePortal") or n_.endswith("R29_FrontFacade"):   # opening faces local -y
                    u = (mw.to_3x3() @ Vector((0, -1, 0))); u.z = 0; u.normalize()
                    appr.append(rect(cb.x + u.x * 2.0, cb.y + u.y * 2.0, u.x, u.y, 3.6, 4.2))
                elif n_.endswith("_RoofSlab_Floors"):                            # colonnade verandah front (local -y edge)
                    lv = [v.co for v in o.data.vertices]; y0 = min(v.y for v in lv); xa, xb = min(v.x for v in lv), max(v.x for v in lv)
                    a_ = mw @ Vector((xa, y0 - 1.1, 0)); b_ = mw @ Vector((xb, y0 - 1.1, 0))
                    u = (mw.to_3x3() @ Vector((0, -1, 0))); u.z = 0; u.normalize()
                    appr.append(rect((a_.x + b_.x) / 2, (a_.y + b_.y) / 2, u.x, u.y, 2.2, (b_ - a_).length))
                elif re.search(r"Pill_box.*_Body$", n_.split(".")[0]):                                # doorway on the 315 deg side
                    u = (mw.to_3x3() @ Vector((math.cos(math.radians(315)), math.sin(math.radians(315)), 0))); u.z = 0; u.normalize()
                    appr.append(rect(c0.x + u.x * 3.2, c0.y + u.y * 3.2, u.x, u.y, 2.0, 1.6))
                elif n_.endswith("ObservationTower_Walls"):
                    u = (mw.to_3x3() @ Vector((0, -1, 0))); u.z = 0; u.normalize()
                    appr.append(rect(c0.x + u.x * 2.5, c0.y + u.y * 2.5, u.x, u.y, 2.0, 1.6))
            if len(sunken) >= 3:                    # pits (gun pit, AA pit): open the terrain over their sunken floors
                h = hull(sunken)
                area = 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(h, h[1:] + h[:1])))
                if area > 4.0:                      # ignore post footings etc.
                    cuts.append({"name": rt.name, "file": f, "z": round(rz, 3), "hull": h})
            if len(contact) >= 3:
                pads.append({"name": rt.name, "file": f, "z": round(rz, 3), "hull": hull(contact), "quads": quads, "approaches": appr})
        # underground covers: top-surface samples of every *_UG_* part (except *_NoCover); plus the portal plane, so the
        # cover never spills in front of the facade (the terrain steps up exactly inside the facade's thickness)
        for rt, uobjs in ug.items():
            pts = {}
            for o in uobjs:
                if "NoCover" in o.name: continue
                mw = world(o)
                for v in o.data.vertices:
                    w = mw @ v.co; key = (round(w.x * 2) / 2, round(w.y * 2) / 2)
                    pts[key] = max(pts.get(key, -1e9), w.z)
            if not pts: continue
            front = None
            fac = next((o for o in groups.get(rt, []) + uobjs if o.name.endswith("_FrontFacade")), None)
            if fac:
                fw = world(fac); lv = [v.co for v in fac.data.vertices]
                xa, xb = min(v.x for v in lv), max(v.x for v in lv); ya, yb = min(v.y for v in lv), max(v.y for v in lv)
                pb = fw @ Vector(((xa + xb) / 2, yb, 0)); pf = fw @ Vector(((xa + xb) / 2, ya, 0))
                n = (fw.to_3x3() @ Vector((0, -1, 0))); n.z = 0; n.normalize()
                front = {"back": [pb.x, pb.y], "front": [pf.x, pf.y], "n": [n.x, n.y], "half": (xb - xa) / 2 + 4.0}
            covers.append({"name": rt.name, "pts": [[k[0], k[1], round(z_, 3)] for k, z_ in pts.items()], "front": front})
json.dump({"pads": pads, "cuts": cuts, "covers": covers, "surfaces": surfaces, "keepouts": keepouts}, open(os.path.join(HERE, "ground_pads.json"), "w"), indent=0)
print("PADS", len(pads), "SURFACES", [x["name"] for x in surfaces], "CUTS", [c["name"] for c in cuts], "COVERS", [(c["name"], len(c["pts"])) for c in covers])
