"""Dresses the seven framed boards on the ticket building's side wall (BldgBoard0-6, entrance plaza file, B03) as notice
boards like the glazed boards at the ticket counter in screenshots/P04 (2013): pinned paper sheets in white and pastel,
photo prints, grey print lines (no invented wording) and push pins. What really hangs on this wall is not photographed.
The plaza is a hand-made file with no builder, so this edits it in place (back it up first). Re-runnable: it removes its own
BldgBoard*_Notices / _PrintLines / _Pins objects first.
  Blender -b --factory-startup site_structures/penang_war_museum_B03_B04_B06_entrance_plaza.blend --python plaza_boards.py -- --save
then re-run assemble_sitemap.py."""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pwm_lib as L

for o in [o for o in bpy.data.objects if o.name.startswith("BldgBoard") and o.name.split("_")[-1] in ("Notices", "PrintLines", "Pins")]:
    me = o.data; bpy.data.objects.remove(o)
    if me.users == 0: bpy.data.meshes.remove(me)

root = bpy.data.objects["WarMuseumEntrance2_Root"]
PAPERS = [L.M("NoticeSheetWhite", (0.86, 0.86, 0.83), 0.8), L.M("NoticeSheetCream", (0.90, 0.84, 0.62), 0.8),
          L.M("NoticeSheetPink", (0.90, 0.66, 0.70), 0.8), L.M("NoticeSheetGreen", (0.66, 0.82, 0.62), 0.8),
          L.M("NoticeSheetBlue", (0.62, 0.76, 0.90), 0.8)]
PHOTOS = [L.M("NoticePhotoSepia", (0.36, 0.27, 0.18), 0.5), L.M("NoticePhotoGrey", (0.24, 0.25, 0.25), 0.5),
          L.M("NoticePhotoOlive", (0.22, 0.26, 0.15), 0.5), L.M("NoticePhotoSky", (0.30, 0.40, 0.48), 0.5)]
INK = L.M("NoticeInkGrey", (0.18, 0.18, 0.19), 0.7)
HEAD = L.M("NoticeInkDark", (0.05, 0.05, 0.06), 0.6)
PIN = [L.M("NoticePinRed", (0.75, 0.05, 0.04), 0.3), L.M("NoticePinYellow", (0.85, 0.7, 0.05), 0.3)]

def new_obj(name, bm, mats, col):
    for f in bm.faces:
        if f.normal.x > 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    ob.parent = root; ob.matrix_parent_inverse = root.matrix_world.inverted()
    return ob

def quad(bm, xf, cs, ct, w, h, ang, mi, to_world):
    """rectangle on the board plane: cs = rightward (as seen by the visitor), ct = up; ang in degrees."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    vs = []
    for du, dv in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        u, v = cs + du * c - dv * s, ct + du * s + dv * c
        vs.append(bm.verts.new(to_world(xf, u, v)))
    f = bm.faces.new(vs); f.normal_update(); f.material_index = mi
    return f

boards = sorted((o for o in bpy.data.objects if o.name.startswith("BldgBoard") and o.name[9:].isdigit()), key=lambda o: o.name)
for b in boards:
    rnd = random.Random(int(b.name[9:]) * 7919 + 13)
    bb = [b.matrix_world @ Vector(v) for v in b.bound_box]
    xf = min(p.x for p in bb)                       # front face (the boards face -x, towards the drive)
    y0, y1 = min(p.y for p in bb), max(p.y for p in bb); z0, z1 = min(p.z for p in bb), max(p.z for p in bb)
    yc, zc = (y0 + y1) / 2, (z0 + z1) / 2
    W, H = y1 - y0, z1 - z0
    to_world = lambda x, u, v: (x, yc - u, zc + v)  # visitor's right = -y
    col = b.users_collection[0]
    bm_n, bm_l, bm_p = bmesh.new(), bmesh.new(), bmesh.new()
    # sheets on a loose grid with jitter: portrait A4-ish and some landscape, photo prints between them
    cols, rows = max(2, round(W / 0.34)), max(2, round(H / 0.36))
    cw, ch = (W - 0.08) / cols, (H - 0.08) / rows
    for r in range(rows):
        for c in range(cols):
            if rnd.random() < 0.12: continue                      # a gap, as on a real board
            cu = -W / 2 + 0.04 + cw * (c + 0.5) + rnd.uniform(-0.03, 0.03)
            cv = H / 2 - 0.04 - ch * (r + 0.5) + rnd.uniform(-0.03, 0.03)
            ang = rnd.uniform(-3.5, 3.5)
            if rnd.random() < 0.22:                               # photo print with a white border
                pw, ph = min(cw * 0.85, 0.2), min(ch * 0.62, 0.15)
                quad(bm_n, xf - 0.0025, cu, cv, pw, ph, ang, 0, to_world)
                quad(bm_n, xf - 0.0032, cu, cv, pw - 0.02, ph - 0.02, ang, 1 + len(PAPERS) + rnd.randrange(len(PHOTOS)), to_world)
                pin_at = [(cu, cv + ph / 2 - 0.015)]
            else:
                land = rnd.random() < 0.3
                pw, ph = (min(cw * 0.9, 0.3), min(ch * 0.7, 0.21)) if land else (min(cw * 0.78, 0.21), min(ch * 0.88, 0.3))
                k = rnd.choices(range(len(PAPERS)), weights=(5, 2, 1, 1, 1))[0]
                quad(bm_n, xf - 0.0025, cu, cv, pw, ph, ang, 1 + k, to_world)
                # heading bar, then print lines (left aligned, ragged right), maybe a small picture block
                a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
                def on_sheet(du, dv): return cu + du * ca - dv * sa, cv + du * sa + dv * ca
                hu, hv = on_sheet(-pw * 0.1, ph / 2 - 0.035)
                quad(bm_l, xf - 0.0036, hu, hv, pw * 0.6, 0.018, ang, 1, to_world)
                top = ph / 2 - 0.065; left = -pw / 2 + 0.02
                if rnd.random() < 0.35:
                    bw, bh = pw * 0.38, ph * 0.28
                    pu, pv = on_sheet(pw / 2 - 0.02 - bw / 2, top - bh / 2)
                    quad(bm_n, xf - 0.0034, pu, pv, bw, bh, ang, 1 + len(PAPERS) + rnd.randrange(len(PHOTOS)), to_world)
                n = int((top - (-ph / 2 + 0.025)) / 0.017)
                for i in range(n):
                    full = pw - 0.04
                    w = full * (0.6 + 0.4 * rnd.random()) if (i + 1) % 6 else full * 0.35
                    lu, lv = on_sheet(left + w / 2, top - i * 0.017)
                    quad(bm_l, xf - 0.0036, lu, lv, w, 0.0065, ang, 0, to_world)
                pin_at = [on_sheet(-pw / 2 + 0.015, ph / 2 - 0.015), on_sheet(pw / 2 - 0.015, ph / 2 - 0.015)]
            for pu, pv in pin_at:
                res = bmesh.ops.create_cone(bm_p, cap_ends=True, segments=8, radius1=0.007, radius2=0.007, depth=0.008)
                for v in res["verts"]: v.co = Vector(to_world(xf - 0.007 + v.co.z, pu + v.co.x, pv + v.co.y))
                mi = rnd.randrange(2)
                for f in {f for v in res["verts"] for f in v.link_faces}: f.material_index = mi
    new_obj(b.name + "_Notices", bm_n, [PAPERS[0]] + PAPERS + PHOTOS, col)
    new_obj(b.name + "_PrintLines", bm_l, [INK, HEAD], col)
    new_obj(b.name + "_Pins", bm_p, PIN, col)
print("dressed", len(boards), "boards")
if "--save" in sys.argv:
    bpy.ops.wm.save_mainfile(); print("saved", bpy.data.filepath)
