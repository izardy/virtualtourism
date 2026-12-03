"""Space apart sketch-map relic placeholders that overlap each other or surveyed buildings.
python3 separate_relics.py        (after ground_pads.py; then rebuild sketch_relics, ground_pads, vegetation, site map)
Sketch-map positions are only good to +-30 m, so overlapping placeholders are an artefact of the fit, not of the site.
Each relic (root name contains "(approx. sketch position)") is pushed out of every other footprint, keeping CLEAR metres
between outlines; surveyed/satellite structures never move. A shift is capped at MAX_SHIFT. Writes relic_offsets.json
({relic name: [dx, dy]}), which build_structures.py sketch_relics() adds to the fitted position."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "ground_pads.json")))
OFF_P = os.path.join(HERE, "relic_offsets.json")
OLD = json.load(open(OFF_P)) if os.path.exists(OFF_P) else {}
CLEAR, MAX_SHIFT, TAG = 3.0, 15.0, " (approx. sketch position)"
# Placeholders whose builder sets the position itself (build_structures.py sketch_relics: the VIP car park fills the strip in
# front of the gate). An offset would never be applied, and re-running would push the same footprint again on every run,
# so they stay fixed like surveyed structures.
FIXED = {"F_VIP_car_park"}


def hull(pts):
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


items = []
for p in D["pads"]:
    nm = p["name"]; key = nm.replace(TAG, "")
    relic = TAG in nm and key not in FIXED
    prev = OLD.get(key, [0.0, 0.0]) if relic else [0.0, 0.0]          # footprints were measured with the previous offsets
    pts = [(x - prev[0], y - prev[1]) for q in p["quads"] + p.get("approaches", []) for x, y in q]   # keep doorways clear too
    items.append({"key": key, "relic": relic, "hull": hull(pts), "t": [0.0, 0.0]})
for k in D.get("keepouts", []):                        # surveyed paths (the jungle trail): fixed, relics keep clear
    items.append({"key": k["name"], "relic": False, "hull": hull(k["hull"]), "t": [0.0, 0.0]})


def mtv(a, b):
    """Minimal translation (for a) that separates convex hulls a and b by CLEAR, or None if already apart."""
    A = [(x + a["t"][0], y + a["t"][1]) for x, y in a["hull"]]; B = [(x + b["t"][0], y + b["t"][1]) for x, y in b["hull"]]
    best = None
    for P in (A, B):
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            nx, ny = y1 - y0, -(x1 - x0); L = math.hypot(nx, ny)
            if L < 1e-6: continue
            nx, ny = nx / L, ny / L
            pa = [x * nx + y * ny for x, y in A]; pb = [x * nx + y * ny for x, y in B]
            o1 = max(pb) - min(pa) + CLEAR          # push a along +n
            o2 = max(pa) - min(pb) + CLEAR          # push a along -n
            if o1 <= 0 or o2 <= 0: return None
            o, s = (o1, 1) if o1 < o2 else (o2, -1)
            if best is None or o < best[0]: best = (o, nx * s, ny * s)
    return best


for it in range(300):
    moved = 0
    for i, a in enumerate(items):
        if not a["relic"]: continue
        for j, b in enumerate(items):
            if i == j: continue
            m = mtv(a, b)
            if not m: continue
            o, nx, ny = m; k = 0.5 if b["relic"] else 1.0
            a["t"][0] += nx * o * k * 0.5; a["t"][1] += ny * o * k * 0.5; moved += 1
            L = math.hypot(*a["t"])
            if L > MAX_SHIFT: a["t"] = [a["t"][0] * MAX_SHIFT / L, a["t"][1] * MAX_SHIFT / L]
    if not moved: break
left = [(a["key"], b["key"]) for a in items if a["relic"] for b in items if b is not a and mtv(a, b)]
out = {a["key"]: [round(a["t"][0], 2), round(a["t"][1], 2)] for a in items if a["relic"] and math.hypot(*a["t"]) > 0.05}
json.dump(out, open(OFF_P, "w"), indent=1)
print("iterations", it + 1, "relics moved", len(out), "max shift %.1f m" % max([math.hypot(*v) for v in out.values()] or [0]))
for k, v in out.items(): print(f"  {k[:45]:45s} dx {v[0]:6.2f} dy {v[1]:6.2f}  ({math.hypot(*v):.1f} m)")
print("still too close (shift cap reached):", left)
