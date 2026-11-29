"""Final ground height of the site map (pure Python): calibrated terrain (terrain.z_model) fitted to every structure.
site_height(x, y) : terrain.z_model, flattened to each structure's root height inside its real footprint (ground_pads.json,
                    written by ground_pads.py) with a smooth blend outside. Used by assemble_sitemap.py (terrain mesh) and
                    build_vegetation.py (tree seating), so trees, buildings and terrain all agree.
in_footprint(x, y, margin) : True if the point is within `margin` m of any structure footprint."""
import json, math, os
from terrain import z_model

HERE = os.path.dirname(os.path.abspath(__file__))
_P = os.path.join(HERE, "ground_pads.json")
DATA = json.load(open(_P)) if os.path.exists(_P) else {"pads": [], "cuts": []}
MARGIN = 3.0      # flat apron around each footprint (m); must exceed the terrain grid diagonal (2 m grid -> 2.83 m)
GRID_DIAG = 2.9   # terrain grid diagonal (2 m grid): zones narrower than this are not resolved by the mesh
BLEND = 6.0       # distance over which the flat pad blends back into the natural slope (m)


def _prep(items):
    out = []
    for it in items:
        h = it["hull"]
        xs = [p[0] for p in h]; ys = [p[1] for p in h]
        out.append((min(xs), max(xs), min(ys), max(ys), it.get("quads") or [h], it["z"], it["name"]))
    return out


APPROACH = [(q, it["z"], it["name"]) for it in DATA["pads"] for q in it.get("approaches", [])]

# underground covers (ground_pads.py): the terrain must stay COVER_DEPTH above every *_UG_* part's top, within COVER_R of it,
# fading out over COVER_BLEND; never in front of the portal facade (front["back"] plane, normal pointing out of the hill)
COVER_DEPTH, COVER_R, COVER_BLEND = 0.5, 2.6, 3.0
COVERS = []
for c in DATA.get("covers", []):
    xs = [p[0] for p in c["pts"]]; ys = [p[1] for p in c["pts"]]
    COVERS.append((min(xs), max(xs), min(ys), max(ys), c["pts"], c.get("front")))


PADS = _prep(DATA["pads"]); CUTS = _prep(DATA["cuts"])
# sloped ground surfaces modelled with a structure (ground_pads.py, objects tagged ground_surface): terrain follows them
SURFS = []
for sf in DATA.get("surfaces", []):
    xs = [p[0] for p in sf["hull"]]; ys = [p[1] for p in sf["hull"]]
    SURFS.append((min(xs), max(xs), min(ys), max(ys), sf["hull"], sf["tris"], sf["name"]))


def _surf_z(x, y, tris):
    """Height of the surface at (x, y): the triangle containing the point, else the nearest vertex."""
    best, bd = None, 1e9
    for (ax, ay, az), (bx, by, bz), (cx, cy, cz) in tris:
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) > 1e-12:
            l1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den; l2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
            if l1 >= -1e-6 and l2 >= -1e-6 and l1 + l2 <= 1 + 1e-6: return l1 * az + l2 * bz + (1 - l1 - l2) * cz
        for px, py, pz in ((ax, ay, az), (bx, by, bz), (cx, cy, cz)):
            d = (x - px) ** 2 + (y - py) ** 2
            if d < bd: bd, best = d, pz
    return best

# the covered walkway is draped on the natural terrain (pwm_lib.drape), so keep the natural height along its corridor
import csv
_CSV = os.path.join(os.path.dirname(HERE), "penang_war_museum_sitemap_points.csv")
WALK = [(float(r["model_x"]), float(r["model_y"])) for r in csv.DictReader(open(_CSV, encoding="utf-8")) if r["id"].startswith("B09_")] if os.path.exists(_CSV) else []
WALK_HALF = 2.2


def walk_dist(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(WALK, WALK[1:]):
        vx, vy = bx - ax, by - ay; L2 = vx * vx + vy * vy or 1e-12
        t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / L2))
        best = min(best, math.hypot(x - ax - t * vx, y - ay - t * vy))
    return best


def poly_dist(x, y, h):
    """Distance from (x, y) to polygon h; 0 inside."""
    inside = False; best = 1e9; n = len(h)
    for i in range(n):
        ax, ay = h[i]; bx, by = h[(i + 1) % n]
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / ((by - ay) or 1e-12) + ax: inside = not inside
        vx, vy = bx - ax, by - ay; L2 = vx * vx + vy * vy or 1e-12
        t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / L2))
        best = min(best, math.hypot(x - ax - t * vx, y - ay - t * vy))
    return 0.0 if inside and n >= 3 else best


def foot_dist(x, y, quads):
    return min(poly_dist(x, y, q) for q in quads)


def _smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def site_height(x, y):
    h = z_model(x, y); bw, bz, bd = 0.0, h, 1e9
    R_ = MARGIN + BLEND
    inside = None; near = None
    cands = [(x0, x1, y0, y1, quads, z, None) for x0, x1, y0, y1, quads, z, _ in PADS] + \
            [(x0, x1, y0, y1, [hl], None, tris) for x0, x1, y0, y1, hl, tris, _ in SURFS]
    for x0, x1, y0, y1, quads, z, tris in cands:
        if x < x0 - R_ or x > x1 + R_ or y < y0 - R_ or y > y1 + R_: continue
        d = foot_dist(x, y, quads)
        if tris is not None: z = _surf_z(x, y, tris)
        # 1) under a model's own ground-touching parts its own level wins (highest, where two overlap), so nothing
        #    sinks into a neighbour's apron; 2) in the aprons: higher level within one grid cell of a base, else the
        #    models' levels blended by distance (a slope between two levels); 3) beyond the aprons the strongest blend wins
        if d <= 0.0:
            if inside is None or z > inside: inside = z
        else:
            near = (near or []) + [(d, z, 1.0 if d <= MARGIN else _smooth(1 - (d - MARGIN) / BLEND))]
    if inside is not None: bw, bz, bd = 1.0, inside, 0.0
    elif near:
        # within one terrain cell of a base the HIGHER level wins (the 2 m grid would otherwise smear the step under the
        # higher model's edge and leave it floating); further out the levels of the models around blend by distance
        # (and by their apron weight), so the ground slopes between two models instead of stepping
        close = [z for d, z, w in near if d <= GRID_DIAG]
        if close: bw, bz = 1.0, max(close)
        else:
            ws_ = [(w / (d * d), z) for d, z, w in near if w > 0]
            if ws_: bz = sum(a_ * z for a_, z in ws_) / sum(a_ for a_, _ in ws_); bw = max(w for d, z, w in near)
        bd = 0.0
    if bw >= 1.0:                                    # doorway approach: level with its own floor unless inside another model
        for q, z, nm in APPROACH:
            if poly_dist(x, y, q) <= 0.0:
                if not any(n2 != nm and foot_dist(x, y, q2) <= GRID_DIAG for x0, x1, y0, y1, q2, z2, n2 in PADS
                           if x0 - 3 <= x <= x1 + 3 and y0 - 3 <= y <= y1 + 3):     # keep clear of other models' bases
                    bz = z
                break
    h_cov = None
    if WALK and bw > 0:
        wc = _smooth(1 - (walk_dist(x, y) - WALK_HALF) / 3.0)
        if wc >= 1.0 and bw >= 1.0:
            # walkway meets a model: inside that model's own footprint the higher wins (no floating deck); a neighbour's
            # flat apron must not rise over the draped deck (it buried the walkway beside #29 and the toilet block)
            bz = max(bz, h) if inside is not None else min(bz, h)
        elif wc > bw: bw, bz = wc, h                        # walkway corridor: natural ground under the draped deck
    out = h + (bz - h) * bw
    RR = COVER_R + COVER_BLEND
    for x0, x1, y0, y1, pts, front in COVERS:
        if x < x0 - RR or x > x1 + RR or y < y0 - RR or y > y1 + RR: continue
        if front and (x - front["back"][0]) * front["n"][0] + (y - front["back"][1]) * front["n"][1] > 1e-6: continue
        need = None
        for px, py, pz in pts:
            d = math.hypot(x - px, y - py)
            if d > RR: continue
            w = 1.0 if d <= COVER_R else 1.0 - (d - COVER_R) / COVER_BLEND
            req = pz + COVER_DEPTH
            if req > out:
                cand = out + (req - out) * w
                need = cand if need is None else max(need, cand)
        if need is not None and need > out: out = need
    if WALK and inside is None and walk_dist(x, y) <= WALK_HALF:
        out = min(out, h)                                   # nothing (apron, earth cover) rises over the walkway deck
    return out


def in_footprint(x, y, margin=0.0):
    for x0, x1, y0, y1, quads, z, _ in PADS:
        if x < x0 - margin or x > x1 + margin or y < y0 - margin or y > y1 + margin: continue
        if foot_dist(x, y, quads) <= margin: return True
    return False


# the site map samples site_height on a 2 m grid (assemble_sitemap.py X0=-450, Y0=-250, STEP=2); between grid points the
# terrain MESH is a pair of triangles whose split Blender chooses, so this returns the HIGHER of the two possible splits:
# anything seated at mesh_height (grass, board pedestals) is never under the visible ground
GX0, GY0, GS = -450.0, -250.0, 2.0


def mesh_height(x, y):
    i, j = math.floor((x - GX0) / GS), math.floor((y - GY0) / GS); fx, fy = (x - GX0) / GS - i, (y - GY0) / GS - j
    z00, z10 = site_height(GX0 + i * GS, GY0 + j * GS), site_height(GX0 + (i + 1) * GS, GY0 + j * GS)
    z01, z11 = site_height(GX0 + i * GS, GY0 + (j + 1) * GS), site_height(GX0 + (i + 1) * GS, GY0 + (j + 1) * GS)
    a_ = z00 + (z10 - z00) * fx + (z11 - z10) * fy if fx >= fy else z00 + (z11 - z01) * fx + (z01 - z00) * fy     # split 00-11
    b_ = z11 + (z01 - z11) * (1 - fx) + (z10 - z11) * (1 - fy) if fx + fy >= 1 else z00 + (z10 - z00) * fx + (z01 - z00) * fy   # split 10-01
    return max(a_, b_)
