"""One-off patch of the two hand-modelled entrance files (made interactively with Blender MCP):
 - B03 ticket counter / museum office (BldgBody) and the gate's left pier (guard post) become enterable shells with real doorways
 - entrance 2 root is lifted to the plaza ground height inside its own file (assemble_sitemap.py no longer lifts it)
blender -b <file.blend> --python patch_entrances.py -- <out.blend>"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwm_lib import hollow_box_object, Part, door_leaf, M, _wall_run
from terrain import z_model
OUT = sys.argv[sys.argv.index("--") + 1]
if os.path.exists(OUT): raise SystemExit("REFUSING to overwrite " + OUT)
ob = bpy.data.objects
if "BldgBody" in ob:                                     # entrance plaza file
    rt = ob["WarMuseumEntrance2_Root"]; rt.location.z = round(z_model(-2.0, 18.0), 3)
    body = ob["BldgBody"]; par = body.parent; col = body.users_collection[0]; body_mat = body.data.materials[0]
    # BldgBody: x 3.6..8.6, y 10..27; front (west, -x) face carries the door at y 17.3 -> W openings measured along +y from centre y 18.5
    hollow_box_object(body, {"W": [(-1.2, 1.0, 2.0, 0.0)], "E": [(-5.0, 1.0, 1.0, 1.1), (0.0, 1.0, 1.0, 1.1), (5.0, 1.0, 1.0, 1.1)]},
                      remove=("BldgDoor",))
    d = Part(col, "BldgDoor_Open", M("Timber2Door", (0.25, 0.15, 0.08), 0.7), par)
    door_leaf(d, (3.82, 16.8), 1.0, 2.0, 90, -80); d.done()
    fit = Part(col, "Bldg_Interior_TicketCounter_Office", M("OfficeTimber", (0.35, 0.24, 0.14), 0.7), par)
    fit.boxz((0.6, 3.0, 1.05), (4.6, 14.0, 0)); fit.boxz((1.4, 0.7, 0.75), (7.4, 20.5, 0)); fit.boxz((0.4, 2.5, 1.9), (8.2, 23.5, 0))
    fit.done()
    pw = Part(col, "Bldg_Interior_Partitions", body_mat, par)                            # three rooms linked by inner doorways
    for yy in (12.6, 21.0):
        for u0, u1, z0, z1 in _wall_run(4.6, [(0.4, 0.9, 2.1, 0.0)], 2.8):
            pw.box((u1 - u0, 0.12, z1 - z0), (6.1 + (u0 + u1) / 2, yy, (z0 + z1) / 2))
    pw.done()
    print("patched entrance plaza: ticket office enterable, root z", rt.location.z)
if "LeftPier" in ob:                                     # entrance gate file
    lp = ob["LeftPier"]; par = lp.parent; col = lp.users_collection[0]
    # LeftPier: x -4.6..-2.0, y 0..2.6; side opening faces the gate passage (+x face) at y 1.2; window on the road (-y) face at x -2.75
    hollow_box_object(lp, {"E": [(-0.1, 0.8, 2.0, 0.0)], "S": [(0.55, 0.5, 0.8, 1.2)]}, remove=("LeftPierSideOpening", "LeftPierWindow"))
    print("patched entrance gate: left pier guard room enterable")
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)

# ---- second patch (28 Nov 2026): close the gap between the 2.8 m walls and the sloping zinc roof of the ticket office.
# Runs on an already-patched plaza file (guarded, so running it again does nothing).
import bmesh
from mathutils import Vector
if "BldgZincRoof" in ob and "BldgBody_RoofInfill" not in ob and "BldgBody_Walls" in ob:
    roof = ob["BldgZincRoof"]; walls = ob["BldgBody_Walls"]; par = walls.parent; col = walls.users_collection[0]
    rv = [roof.matrix_local @ v.co for v in roof.data.vertices]
    # plane through the roof quad: z = a*x + b*y + c (least squares over its 4 corners)
    import numpy as np
    A = np.array([[v.x, v.y, 1.0] for v in rv]); zz = np.array([v.z for v in rv]); a_, b_, c_ = np.linalg.lstsq(A, zz, rcond=None)[0]
    def zroof(x, y): return a_ * x + b_ * y + c_ - 0.01
    wv = [walls.matrix_local @ v.co for v in walls.data.vertices]
    X0, X1 = min(v.x for v in wv), max(v.x for v in wv); Y0, Y1 = min(v.y for v in wv), max(v.y for v in wv); ZT = max(v.z for v in wv)
    t = 0.2; bm = bmesh.new()
    def slab(p0, p1, inward):
        """wall strip from (p0, p1) at the wall top up to the roof, `t` thick towards `inward`."""
        q = [Vector((p0.x, p0.y, ZT)), Vector((p1.x, p1.y, ZT)), Vector((p1.x, p1.y, zroof(p1.x, p1.y))), Vector((p0.x, p0.y, zroof(p0.x, p0.y)))]
        if max(v.z - ZT for v in q) < 0.02: return
        vs = [bm.verts.new(v) for v in q] + [bm.verts.new(v + inward * t) for v in q]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)): bm.faces.new([vs[i] for i in f])
    slab(Vector((X0, Y0, 0)), Vector((X0, Y1, 0)), Vector((1, 0, 0)))     # front (west) wall
    slab(Vector((X1, Y0, 0)), Vector((X1, Y1, 0)), Vector((-1, 0, 0)))    # back (east) wall, highest gap
    slab(Vector((X0, Y0, 0)), Vector((X1, Y0, 0)), Vector((0, 1, 0)))     # north end
    slab(Vector((X0, Y1, 0)), Vector((X1, Y1, 0)), Vector((0, -1, 0)))    # south end
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("BldgBody_RoofInfill"); bm.to_mesh(me); bm.free(); me.materials.append(walls.data.materials[0])
    o = bpy.data.objects.new("BldgBody_RoofInfill", me); col.objects.link(o); o.parent = par
    print("patched ticket office: walls closed up to the roof (gap at back wall %.2f m)" % (zroof(X1, Y0) - ZT))
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT)

# ---- third patch (28 Nov 2026): the hollowed gate pier (guard room) lost the top of its solid box -> give it a roof slab
if "LeftPier_Walls" in ob and "LeftPier_Roof" not in ob:
    w = ob["LeftPier_Walls"]; par = w.parent; col = w.users_collection[0]
    wv = [w.matrix_local @ v.co for v in w.data.vertices]
    X0, X1 = min(v.x for v in wv), max(v.x for v in wv); Y0, Y1 = min(v.y for v in wv), max(v.y for v in wv); ZT = max(v.z for v in wv)
    rp = Part(col, "LeftPier_Roof", w.data.materials[0], par)
    rp.box((X1 - X0 + 0.04, Y1 - Y0 + 0.04, 0.15), ((X0 + X1) / 2, (Y0 + Y1) / 2, ZT - 0.075)); rp.done()
    print("patched entrance gate: guard room roof slab at %.2f m" % ZT)
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT)

# ---- third patch (28 Nov 2026): the gate was modelled on flat ground, but the plaza behind it is 1.16 m higher, so the
# terrain fitting buried the passage posts and kerbs. The drive now climbs from just inside the gate (y 0.6) to the
# plaza (y 8.5); the passage posts stand on the ramp and the passage roof beyond the gate deck (y > 3.0) steps up with it
# (2.2 m head room at the top). The drive is tagged ground_surface so ground_pads.py makes the terrain follow its slope.
# The plaza's four garden lamps were modelled 34 cm below the paving: each is seated on the surface under it.
from mathutils import Vector
sc0 = bpy.context.scene
if "Driveway" in ob and "LogRail" in ob and not sc0.get("pwm_patch_ramp"):
    ZP = 1.159                                   # plaza root height (first patch: z_model(-2, 18))
    Y0R, Y1R, YR = 0.6, 8.5, 3.0
    def ramp(y): return ZP * max(0.0, min(1.0, (y - Y0R) / (Y1R - Y0R)))
    def lift(y): return max(0.0, ramp(y) - ramp(YR)) if y > YR else 0.0
    def edit(name, cuts=(), clear_above=None, fn=None):
        o = ob[name]; assert tuple(o.rotation_euler) == (0, 0, 0) and tuple(o.scale) == (1, 1, 1)
        L = o.matrix_world.translation; bm = bmesh.new(); bm.from_mesh(o.data)
        for yy in cuts:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, yy - L.y, 0), plane_no=(0, 1, 0))
        if clear_above is not None:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, clear_above - L.y, 0), plane_no=(0, 1, 0), clear_outer=True)
            bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
        for v in bm.verts:
            w = v.co + L; v.co.z = fn(w) - L.z
        bm.normal_update(); bm.to_mesh(o.data); bm.free(); o.data.update()
    edit("Driveway", (Y0R,), Y1R, lambda w: w.z + ramp(w.y)); ob["Driveway"]["ground_surface"] = 1
    for k in ("KerbL", "KerbR"): edit(k, (Y0R,), None, lambda w: w.z + ramp(w.y))
    for k in ("GreenPost3", "GreenPost5"): edit(k, (), None, lambda w: ramp(w.y) if w.z < 0.05 else w.z)
    edit("Roof_PassagePosts", (), None, lambda w: ramp(w.y) if w.z < 0.05 else w.z + lift(w.y))
    for k in ("PassageRoofSheet", "Roof_Purlins", "Roof_Rafters", "Roof_Truss"): edit(k, (YR,), None, lambda w: w.z + lift(w.y))
    sc0["pwm_patch_ramp"] = 1
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT, "gate drive ramp")
if "GardenLamp0" in ob and not sc0.get("pwm_patch_lamps"):
    dg = bpy.context.evaluated_depsgraph_get()
    for k in range(4):
        Lp = ob[f"GardenLamp{k}"]; ws = [Lp.matrix_world @ v.co for v in Lp.data.vertices]
        zb = min(w.z for w in ws); low = [w for w in ws if w.z < zb + 0.05]
        cx = sum(w.x for w in low) / len(low); cy = sum(w.y for w in low) / len(low)
        keep = Lp.location.copy(); Lp.location.z += 100; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        ok, hit, *_ , hob, _m = sc0.ray_cast(dg, Vector((cx, cy, zb + 1.5)), Vector((0, 0, -1)))
        Lp.location = keep
        if ok and "Tree" not in hob.name:
            Lp.location.z += hit.z - zb; print(f"seated GardenLamp{k} on {hob.name}: +{hit.z - zb:.2f} m")
    sc0["pwm_patch_lamps"] = 1
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT, "lamps seated")

# ---- fourth patch (28 Nov 2026): the plaza model's back planting bed runs under the surveyed cafe (B07, built by
# build_structures.py amenities). With the cafe now at plaza level, ferns and a garden lamp stood inside its rooms: remove
# the plaza's loose planting and lamps whose base lies inside the cafe walls (the flat bed stays, hidden under the floor).
if "GardenLamp0" in ob and not sc0.get("pwm_patch_cafe_clear"):
    am = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "site_structures",
                      "penang_war_museum_B07_B08_amenities.blend")
    with bpy.data.libraries.load(am, link=True) as (src, dst):
        dst.objects = [n for n in src.objects if n in ("B07_Cafe_Walls", "B07_Cafe_Souvenir_Root")]
    cw = next(o for o in dst.objects if o and o.name == "B07_Cafe_Walls"); rt7 = next(o for o in dst.objects if o and o.name.startswith("B07_Cafe_Souvenir"))
    M7 = rt7.matrix_basis @ cw.matrix_basis                  # (linked objects are not in the scene: build the matrix by hand)
    ws = [M7 @ v.co for v in cw.data.vertices]
    x0, x1, y0, y1 = min(w.x for w in ws), max(w.x for w in ws), min(w.y for w in ws), max(w.y for w in ws)
    gone = []
    for o in list(ob):
        if o.type != 'MESH' or not any(o.name.startswith(k) for k in ("Fern", "GardenLamp", "PottedPlant", "PachiraShrub", "BedShrub")): continue
        vs = [o.matrix_world @ v.co for v in o.data.vertices]; z0 = min(w.z for w in vs); base = [w for w in vs if w.z < z0 + 0.1]
        cx = sum(w.x for w in base) / len(base); cy = sum(w.y for w in base) / len(base)
        if x0 < cx < x1 and y0 < cy < y1: gone.append(o.name); bpy.data.objects.remove(o, do_unlink=True)
    for lib in list(bpy.data.libraries): bpy.data.libraries.remove(lib)
    print("removed inside the cafe", x0, x1, y0, y1, gone)
    sc0["pwm_patch_cafe_clear"] = 1
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT, "cafe cleared")

# ---- fifth patch (28 Nov 2026): the two gate lamp posts were modelled at road level with their 25 cm base inside the
# 18 cm red kerb, so the post seemed to rise out of the kerb (sunk). Each lamp (base, post, head, cap) is seated on the
# kerb top under it.
if "LampPost1" in ob and "LogRail" in ob and not sc0.get("pwm_patch_gate_lamps"):
    for s_ in ("-1", "1"):
        parts = [ob[n + s_] for n in ("LampBase", "LampPost", "LampHead", "LampCap") if n + s_ in ob]
        b_ = ob["LampBase" + s_]; ws = [b_.matrix_world @ v.co for v in b_.data.vertices]
        cx = sum(w.x for w in ws) / len(ws); cy = sum(w.y for w in ws) / len(ws); z0 = min(w.z for w in ws)
        kerb = ob["KerbL" if cx < 0 else "KerbR"]; kv = [kerb.matrix_world @ v.co for v in kerb.data.vertices]
        near = [w.z for w in kv if abs(w.y - cy) < 0.7]       # kerb top around the lamp (the kerb ramps up further in)
        top = max(near) if near else z0
        for p_ in parts: p_.location.z += top - z0
        print(f"gate lamp {s_}: lifted {top - z0:+.2f} m onto the kerb")
    sc0["pwm_patch_gate_lamps"] = 1
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT, "gate lamps seated")

# ---- sixth patch (28 Nov 2026): the plaza "garden lamps" are Poly Haven street_lamp_02, a WALL-MOUNTED lantern on a
# scroll bracket. They stood on the bracket's wall plate with no post, so the lantern hung at knee height and the bracket
# ran into the paving (it looked sunk). Each lamp now sits on a cast-iron post: post from the paving to the wall plate,
# lamp lifted 1.2 m (lantern at about 3.1-4.1 m), with a small fluted base.
if "GardenLamp0" in ob and not sc0.get("pwm_patch_lamp_posts"):
    LIFT = 1.2; iron = M("CastIronBlack", (0.03, 0.03, 0.03), 0.45, 0.6)
    for k in range(4):
        Lp = ob.get(f"GardenLamp{k}")
        if not Lp: continue
        ws = [Lp.matrix_world @ v.co for v in Lp.data.vertices]; z0 = min(w.z for w in ws)
        plate = [w for w in ws if w.z < z0 + 0.2]                 # the bracket's wall plate (its lowest part, below the scroll)
        px = sum(w.x for w in plate) / len(plate); py = sum(w.y for w in plate) / len(plate)
        Lp.location.z += LIFT
        rt_ = Lp.parent; R0 = rt_.matrix_world.translation if rt_ else Vector((0, 0, 0))
        top = z0 + LIFT + 0.6                                      # post reaches the top of the wall plate
        p = Part(Lp.users_collection[0], f"GardenLampPost{k}", iron, rt_, smooth=True)
        p.cyl(0.05, top - z0, (px - R0.x, py - R0.y, (z0 + top) / 2 - R0.z), seg=16)
        p.cyl(0.11, 0.35, (px - R0.x, py - R0.y, z0 + 0.175 - R0.z), seg=16, r2=0.06)
        p.done(); print(f"GardenLamp{k}: post {top - z0:.2f} m at ({px:.2f}, {py:.2f}), lamp lifted {LIFT} m")
    sc0["pwm_patch_lamp_posts"] = 1
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT, "lamp posts")
