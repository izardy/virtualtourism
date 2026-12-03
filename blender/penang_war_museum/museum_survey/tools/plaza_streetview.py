"""Entrance plaza (B03 / B04 / B06, hand-made file) fixes from the Street View comparison of Dec 2026 (P03, P04, P04b 2013;
P18, P18b, P18c 2016):
- P04 / P04b: the soldier statue, the "MALAYA Border Check Point" board and the big WAR MUSEUM sign stood 1-2 m in front of
  the P04 camera. The photos put the cluster 8-10 m away to the east-south-east, at the foot of the big shade tree (P18c),
  next to the CSV's B06 point. The three pivots move there; plants under the new spots are taken out of the scene.
- P04b: the statue is a camouflage-green soldier, not pale grey.
- P18c: a green "WAR MUSEUM" banner hangs under the shade tree.
- P18b: the open pavilion (CamoKiosk) has camouflage-painted walls (the timber "WAR MUSEUM" plaque on the back wall was already there), timber tables with
  the stump stools and terracotta pots along the front. (The 2013 photo P04b shows a red-yellow-black songket zigzag fascia
  on the same hut; the 2016 camouflage scheme is kept.)
- P04b: a hip-roofed gazebo with a brown shingle roof behind the pavilion, and a white gravel bed with a small black
  sculpture on a plinth.
- P04: the ticket counter has a translucent corrugated canopy, a red-painted floor, posters on the wall behind it and a
  soldier mannequin in white tropical uniform with a pith helmet behind the counter.
- P18: a small red-brick kiosk with a dark timber window and timber eaves at the plaza's north-east corner, two green
  wheelie bins and a concrete bin beside it, a potted palm at its corner.
- P03: a brick building with large dark windows, timber louvre panels and a drainpipe right of the drive just inside the
  gate (between the gate and the ticket building). Its south-east corner is the brick pier seen left of the gate in P18.
P18 is a user photo sphere whose GPS can be 5-10 m off; P04 / P04b (Google car) fix the positions where they disagree.
Edits the file in place (back it up first). Re-runnable: it removes its own PlazaSV_* parts, restores moved pivots from their
stored origin and relinks the plants it hid before building again.
  Blender -b --factory-startup site_structures/penang_war_museum_B03_B04_B06_entrance_plaza.blend --python plaza_streetview.py -- --save
then re-run ground_pads.py, build_interiors.py and assemble_sitemap.py."""
import bpy, math, random, sys, os
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwm_lib import Part, M, NM, palette, face_text, load_font, camo
from sv_props import poster, _face_rect

R = math.radians
pal = palette()
BOLD = load_font("Arial Bold.ttf")
ROOT = bpy.data.objects["WarMuseumEntrance2_Root"]          # at plaza level (z 1.16); local x = -E, y = -N
HIDDEN = bpy.data.collections.get("PlazaSV_Hidden") or bpy.data.collections.new("PlazaSV_Hidden")   # not linked to the scene
HIDDEN.use_fake_user = True

# ---- re-run safety
for o in [o for o in bpy.data.objects if o.name.startswith("PlazaSV_")]:
    me = o.data; bpy.data.objects.remove(o)
    if me and me.users == 0: bpy.data.meshes.remove(me)
for o in list(HIDDEN.objects):
    for cn in o.get("sv_cols", "").split("|"):
        c = bpy.data.collections.get(cn)
        if c and o.name not in c.objects: c.objects.link(o)
    HIDDEN.objects.unlink(o)
bpy.context.view_layer.update()


def L(E, N): return (-E, -N)


def col_(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.data.collections["WarMuseumEntrance2"].children.link(c)
    return c


def hide_in(E0, E1, N0, N1, pat=("Shrub", "Fern", "Rock", "Calathea", "Anthurium", "Pachira", "Potted", "Crate", "Plastic")):
    """take plants and small props whose centre lies in the rectangle out of the scene (kept in PlazaSV_Hidden)"""
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not any(p in o.name for p in pat) or o.name.startswith("PlazaSV_") or HIDDEN in o.users_collection: continue
        w = o.matrix_world; bb = [w @ Vector(c) for c in o.bound_box]
        E = -sum(v.x for v in bb) / 8; N = -sum(v.y for v in bb) / 8
        if E0 <= E <= E1 and N0 <= N <= N1 and o.users_collection:
            o["sv_cols"] = "|".join(c.name for c in o.users_collection)
            for c in list(o.users_collection): c.objects.unlink(o)
            HIDDEN.objects.link(o); print("hidden", o.name)


# ---- 1. statue, check-point board and big sign to the foot of the shade tree (trunk at E 10.5, N -21.5)
MOVE = {"Statue_Pivot": (9.6, -19.9), "WelcomeSign_Pivot": (9.0, -21.3), "BigSign_Pivot": (12.0, -23.0)}
for n, (E, N) in MOVE.items():
    p = bpy.data.objects[n]
    if "sv_orig" not in p: p["sv_orig"] = list(p.location)
    p.location = (*L(E, N), p["sv_orig"][2])
c1 = bpy.data.objects.get("Calathea1")                       # the plant at the statue's foot goes with it
if c1:
    if "sv_orig" not in c1: c1["sv_orig"] = list(c1.location)
    c1.location = (c1["sv_orig"][0] - 5.5, c1["sv_orig"][1] + 2.0, c1["sv_orig"][2])
bpy.context.view_layer.update()
# the cafe (B07) moved 5 m south on 3 Dec 2026 (CSV); the plaza's TreeSouth trunk now stood inside it: it moves 5 m west
ts = bpy.data.objects.get("TreeSouth")
if ts:
    if "sv_orig" not in ts: ts["sv_orig"] = list(ts.location)
    ts.location = (ts["sv_orig"][0] + 5.0, ts["sv_orig"][1], ts["sv_orig"][2])
te = bpy.data.objects.get("TreeSE")                       # its low branch reached into the cafe at E 6, N -29.6
if te:
    if "sv_orig" not in te: te["sv_orig"] = list(te.location)
    te.location = (te["sv_orig"][0] - 3.0, te["sv_orig"][1] - 4.0, te["sv_orig"][2])
hide_in(8.3, 10.6, -22.4, -19.0, pat=("Shrub", "Fern", "Rock", "Anthurium", "Pachira", "Potted", "Crate", "Plastic")); hide_in(11.0, 13.2, -24.2, -21.9)
fig = bpy.data.objects["Statue_Figure"]
cm = camo("StatueCamo"); helm = M("StatueHelmetOlive", (0.12, 0.16, 0.08), 0.6)
for i, m in enumerate(fig.data.materials):
    if m and m.name in ("StatueShirtOliveGrey", "StatueTrousersOlive"): fig.data.materials[i] = cm
    elif m and m.name == "StatueHelmetWhite": fig.data.materials[i] = helm

# ---- 2. green WAR MUSEUM banner hung from the shade tree, facing the plaza (north-west)
sg = col_("SignsAndStatue")
bf = Matrix.Translation((*L(12.2, -19.6), 2.15)) @ Matrix.Rotation(R(45), 4, 'Z')
bn = Part(sg, "PlazaSV_TreeBanner", M("BannerGreen", (0.05, 0.3, 0.12), 0.9), ROOT)
for s in (1, -1):
    vs = [bf @ Vector((u, 0.004 * s, v)) for u, v in ((-1.4, -0.35), (1.4, -0.35), (1.4, 0.35), (-1.4, 0.35))]
    bn.bm.faces.new([bn.bm.verts.new(v) for v in (vs if s > 0 else list(reversed(vs)))])
bn.done(recalc=False)
for th in (0.0, math.pi):
    face_text(sg, ROOT, f"PlazaSV_TreeBannerText{int(th)}", bf @ Matrix.Rotation(th, 4, 'Z') @ Matrix.Translation((0, -0.005, 0)),
              [("WAR MUSEUM", 0.36, (0, 0), 'CENTER', BOLD, 2.5)], pal["white"], res=4)
rp = Part(sg, "PlazaSV_TreeBannerRopes", pal["rope"], ROOT)
for u in (-1.35, 1.35):
    a = bf @ Vector((u, 0, 0.35)); rp.rod(a, a + Vector((0, 0, 3.0)), 0.012)
rp.done()

# ---- 3. camouflage pavilion: walls, lettering, tables, pots
PIV = bpy.data.objects["CamoKiosk_Pivot"]; ck = bpy.data.collections["CamoKiosk"]
for n in ("KioskBackWall", "KioskSideWallL"):
    o = bpy.data.objects[n]; o.data.materials[0] = pal["camo"]
bw = bpy.data.objects["KioskBackWall"]; Mb = bw.matrix_local.copy()
c_ = Mb.translation.copy(); ny = (Mb.to_3x3() @ Vector((0, 1, 0))).normalized()
pl = bpy.data.objects["KioskPlatform"]; P0 = pl.matrix_local.translation.copy(); ztop = P0.z + 0.08
dd = P0 - c_; dd.z = 0
side = 1 if dd.dot(ny) > 0 else -1                             # +1: the open pavilion lies on the wall's +y side
# lettering frame: -y out of the face must point into the pavilion
fr = Mb @ Matrix.Translation((0, 0.05 * side, 0.45)) @ (Matrix.Rotation(math.pi, 4, 'Z') if side > 0 else Matrix())
# (the back wall already carries the timber "WAR MUSEUM" plaque, PlaqueBoard / PlaqueTxt)
into = ny * side                                               # from the back wall towards the front
ax = (Mb.to_3x3() @ Vector((1, 0, 0))).normalized()
tb = Part(ck, "PlazaSV_PavilionTables", bpy.data.materials["Timber2"], PIV)
for k in (-1, 1):
    q = c_ + into * 1.6 + ax * (1.15 * k); q.z = ztop
    ang = math.atan2(ax.y, ax.x)
    tb.boxz((1.4, 0.75, 0.05), (q.x, q.y, ztop + 0.7), (0, 0, ang))
    for du in (-0.6, 0.6):
        for dv in (-0.3, 0.3):
            f_ = q + ax * du + into * dv; tb.boxz((0.07, 0.07, 0.7), (f_.x, f_.y, ztop), (0, 0, ang))
tb.done()
pots = Part(ck, "PlazaSV_PavilionPots", NM("Terracotta", (0.45, 0.17, 0.08), (0.6, 0.27, 0.13), 8, 0.2, 0.85), PIV, smooth=True)
pp = Part(ck, "PlazaSV_PavilionPotPlants", pal["leaves"], PIV)   # leaves arching out of each pot (were faceted balls, Dec 2026)
import random as _rnd; from pwm_lib import leaf_spray
_r = _rnd.Random(138)
for k in range(5):
    q = c_ + into * 3.3 + ax * (-2.2 + 1.1 * k)
    pots.lathe([(0, 0), (0.16, 0), (0.24, 0.32), (0.26, 0.36), (0, 0.36)], (q.x, q.y, ztop))
    leaf_spray(pp, _r, (q.x, q.y, ztop + 0.34), 22, length=(0.3, 0.5), width=0.32, elev=(35, 80), droop=0.3)
pots.done(); pp.done(recalc=False)

# ---- 4. shingle gazebo behind the pavilion, white gravel bed with a sculpture
gz = col_("PlazaSV_Gazebo"); gE, gN = 14.0, -23.4
hide_in(12.4, 15.6, -25.0, -21.8)
gx, gy = L(gE, gN)
gp = Part(gz, "PlazaSV_GazeboFrame", bpy.data.materials["Timber2"], ROOT)
for dx in (-1.3, 1.3):
    for dy in (-1.3, 1.3): gp.boxz((0.14, 0.14, 2.4), (gx + dx, gy + dy, 0.05))
for s in (-1, 1):
    gp.box((2.8, 0.12, 0.16), (gx, gy + s * 1.3, 2.45)); gp.box((0.12, 2.8, 0.16), (gx + s * 1.3, gy, 2.45))
gp.boxz((2.2, 0.4, 0.05), (gx, gy + 0.9, 0.45)); gp.boxz((2.2, 0.4, 0.05), (gx, gy - 0.9, 0.45))
for dx in (-1.0, 1.0):
    for dy in (-0.9, 0.9): gp.boxz((0.06, 0.06, 0.45), (gx + dx, gy + dy, 0.0))
gp.boxz((2.8, 2.8, 0.08), (gx, gy, 0.0))
gp.done()
rf = Part(gz, "PlazaSV_GazeboRoof", bpy.data.materials.get("Shingle") or pal["roof_brown"], ROOT)
ap = rf.bm.verts.new((gx, gy, 3.6))
cn = [rf.bm.verts.new((gx + sx * 1.75, gy + sy * 1.75, 2.5)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for i in range(4): rf.bm.faces.new((cn[i], cn[(i + 1) % 4], ap))
rf.bm.faces.new(list(reversed(cn)))
rf.done()
gvE, gvN = 7.4, -23.2
hide_in(5.8, 9.0, -24.3, -22.1)
gv = Part(gz, "PlazaSV_WhiteGravelBed", NM("WhiteGravel", (0.72, 0.71, 0.68), (0.92, 0.91, 0.88), 45, 0.4, 0.95), ROOT)
gv.boxz((3.0, 1.8, 0.07), (*L(gvE, gvN), 0.02), (0, 0, R(10))); gv.done()
pk = Part(gz, "PlazaSV_GravelBedEdge", bpy.data.materials.get("GreyConcrete") or pal["concrete"], ROOT)
for (u, v, w_, h_) in ((0, 0.95, 3.2, 0.1), (0, -0.95, 3.2, 0.1), (1.55, 0, 0.1, 1.8), (-1.55, 0, 0.1, 1.8)):
    q = Matrix.Translation((*L(gvE, gvN), 0)) @ Matrix.Rotation(R(10), 4, 'Z') @ Vector((u, v, 0))
    pk.boxz((w_, h_, 0.12), (q.x, q.y, 0.0), (0, 0, R(10)))
pk.boxz((0.45, 0.45, 0.55), (*L(gvE, gvN), 0.05))
pk.done()
sc = Part(gz, "PlazaSV_GravelBedSculpture", pal["steel"], ROOT, smooth=True)
x_, y_ = L(gvE, gvN)
sc.cyl(0.12, 0.5, (x_, y_, 0.85), seg=12, r2=0.06); sc.sphere(0.16, (x_ + 0.05, y_, 1.18), (1, 0.8, 1.2), 2)
sc.beam((x_ - 0.2, y_, 0.7), (x_ + 0.15, y_, 1.0), 0.05, 0.05)
sc.done()

# ---- 5. ticket counter: translucent canopy, red floor, posters, mannequin
BP = bpy.data.objects["TicketBooth_Pivot"]; bk = bpy.data.collections["TicketBooth"]
bpy.data.objects["BoothCanopy"].data.materials[0] = pal["translucent"]
rfl = Part(bk, "PlazaSV_BoothRedFloor", bpy.data.materials.get("RedPaving") or pal["sign_red"], BP)
rfl.boxz((3.4, 2.6, 0.02), (0.0, -0.05, 0.005)); rfl.done()
wall = Matrix.Translation((1.69, 0, 0)) @ Matrix.Rotation(R(-90), 4, 'Z')    # facade face at local x 1.7, faces -x
for k, (u, t) in enumerate(((-0.75, "HISTORY"), (0.0, "TICKETS"), (0.75, "PHOTOS"))):
    poster(bk, BP, f"PlazaSV_BoothPoster{k}", wall @ Matrix.Translation((u, 0, 1.75)), 0.6, 0.8, t,
           bar=((0.6, 0.05, 0.05), (0.05, 0.2, 0.45), (0.1, 0.3, 0.12))[k], ground=(0.85, 0.82, 0.72), photos=2)
mx, my = 1.1, 0.7                                             # behind the counter (staff side), south end
uni = M("UniformWhite", (0.82, 0.8, 0.72), 0.8); skin = M("MannequinSkin", (0.55, 0.4, 0.3), 0.6)
mq = Part(bk, "PlazaSV_BoothMannequin_Uniform", uni, BP)
for s in (-1, 1): mq.boxz((0.13, 0.15, 0.85), (mx, my + s * 0.1, 0.0))
mq.boxz((0.26, 0.42, 0.62), (mx, my, 0.85))
for s in (-1, 1): mq.beam((mx, my + s * 0.25, 1.45), (mx - 0.05, my + s * 0.27, 0.95), 0.09, 0.09)
mq.done()
hd = Part(bk, "PlazaSV_BoothMannequin_Head", skin, BP, smooth=True); hd.sphere(0.11, (mx, my, 1.62), (1, 1, 1.15), 2); hd.done()
ph = Part(bk, "PlazaSV_BoothMannequin_PithHelmet", M("PithHelmetKhaki", (0.7, 0.63, 0.45), 0.7), BP, smooth=True)
ph.sphere(0.14, (mx, my, 1.72), (1, 1.1, 0.75), 2); ph.cyl(0.21, 0.02, (mx, my, 1.69), seg=20); ph.done()

# ---- 6. brick gatehouse east of the portico (2013 inside photo, user flaw "entrance_inside_view", Dec 2026): a red-brick
#      room right against the passage, its front to the plaza with a dark timber window and a glass door, a red-painted
#      plinth and a mono-pitch roof falling away from the portico. P18 (2016 photo sphere, GPS 5-10 m off) put it 3 m further
#      east-south-east as a small kiosk; the bins, the concrete bin and the potted palm stay at its south-east corner.
kz = col_("PlazaSV_BrickKiosk")
hide_in(9.4, 12.6, -11.6, -8.8); hide_in(3.4, 9.2, -8.8, -3.0)
gx0, gx1, gy0, gy1 = -9.0, -3.5, 3.1, 8.6                      # local x (= -E) and y (= -N)
gcx, gcy, GW, GD = (gx0 + gx1) / 2, (gy0 + gy1) / 2, gx1 - gx0, gy1 - gy0
GB, GE = -1.25, 2.8                                            # wall bases below the gate-level ground at the north end, eave
br = Part(kz, "PlazaSV_BrickKiosk_Walls", pal["brick"], ROOT)
br.boxz((0.25, GD, GE - GB), (gx0 + 0.125, gcy, GB)); br.boxz((0.25, GD, GE - GB), (gx1 - 0.125, gcy, GB))
br.boxz((GW, 0.25, GE - GB), (gcx, gy0 + 0.125, GB))           # north wall (towards the gate)
for (u0, u1, z0, z1) in ((gx0, -8.3, GB, GE), (-7.2, -6.4, GB, GE), (-4.4, gx1, GB, GE),     # south wall round the openings
                         (-6.4, -4.4, GB, 0.85), (-6.4, -4.4, 2.15, GE), (-8.3, -7.2, 2.2, GE)):
    br.boxz((u1 - u0, 0.25, z1 - z0), ((u0 + u1) / 2, gy1 - 0.125, z0))
br.done()
wf = Part(kz, "PlazaSV_BrickKiosk_TimberWindow", bpy.data.materials["Timber2"], ROOT)
for xx in (-6.4, -5.4, -4.4): wf.box((0.08, 0.3, 1.3), (xx, gy1 - 0.05, 1.5))
for zz in (0.85, 1.5, 2.15): wf.box((2.08, 0.3, 0.08), (-5.4, gy1 - 0.05, zz))
for xx in (-8.3, -7.2): wf.box((0.08, 0.3, 2.2), (xx, gy1 - 0.05, 1.1))      # door frame
wf.box((1.18, 0.3, 0.08), (-7.75, gy1 - 0.05, 2.2)); wf.box((0.06, 0.06, 2.1), (-7.75, gy1 - 0.02, 1.08))
wf.done()
gl = Part(kz, "PlazaSV_BrickKiosk_DarkGlass", M("DarkGlass", (0.02, 0.03, 0.035), 0.1), ROOT)
gl.box((1.95, 0.02, 1.25), (-5.4, gy1 - 0.12, 1.5)); gl.box((1.05, 0.02, 2.1), (-7.75, gy1 - 0.12, 1.08)); gl.done()
pl = Part(kz, "PlazaSV_BrickKiosk_RedPlinth", M("PlinthRedPaint", (0.45, 0.07, 0.05), 0.8), ROOT)
pl.box((GW + 0.04, 0.04, 0.3), (gcx, gy1 + 0.005, 0.15)); pl.box((0.04, GD, 0.3), (gx0 - 0.005, gcy, 0.15)); pl.done()
ev = Part(kz, "PlazaSV_BrickKiosk_TimberEaves", pal["timber_light"], ROOT)
ev.box((0.08, GD + 0.8, 0.22), (gx0 - 0.45, gcy, GE - 0.05)); ev.box((GW + 0.6, 0.08, 0.22), (gcx, gy1 + 0.4, GE + 0.4)); ev.done()
kr = Part(kz, "PlazaSV_BrickKiosk_Roof", pal["zinc"], ROOT)       # mono-pitch, high at the portico, falling to the east
kr.prism([(gx0 - 0.5, GE), (gx1 + 0.15, GE + 0.9), (gx1 + 0.15, GE + 0.96), (gx0 - 0.5, GE + 0.06)], GD + 0.8, (0, gcy, 0))
kr.done()
kc = Part(kz, "PlazaSV_BrickKiosk_Ceiling", pal["concrete_dark"], ROOT); kc.boxz((GW - 0.1, GD - 0.1, 0.1), (gcx, gcy, GE - 0.1)); kc.done()

# ---- 6b. painted concrete either side of the drive under the portico (2013 inside photo: red on the west, pale green on
#      the east, with a kerb to the drive). Solid platforms, so the falling ground at the gate end never shows beneath them.
pw = Part(kz, "PlazaSV_PaintedKerbPlatform_Red", bpy.data.materials.get("RedPaving") or M("RedPaving", (0.45, 0.12, 0.09), 0.85), ROOT)
pw.boxz((1.5, 5.5, 1.27), (2.85, 5.75, -1.25)); pw.boxz((5.0, 2.6, 1.27), (6.1, 4.3, -1.25)); pw.done()
pg = Part(kz, "PlazaSV_PaintedKerbPlatform_Green", M("PaleGreenPaintedConcrete", (0.42, 0.52, 0.44), 0.85), ROOT)
pg.boxz((1.4, 5.5, 1.27), (-2.8, 5.75, -1.25)); pg.boxz((6.9, 1.4, 0.05), (-5.55, 9.3, 0.0)); pg.done()

bins = Part(kz, "PlazaSV_WheelieBins", M("BinGreen", (0.05, 0.28, 0.1), 0.6), ROOT)
for N_ in (-11.8, -12.5):
    bx, by = L(9.2, N_); bins.boxz((0.55, 0.6, 1.0), (bx, by, 0.0)); bins.box((0.62, 0.68, 0.05), (bx, by, 1.03))
bins.done()
cb = Part(kz, "PlazaSV_ConcreteBin", pal["concrete"], ROOT); cb.cyl(0.32, 0.8, (*L(9.0, -9.3), 0.4), seg=16); cb.done()
pt = Part(kz, "PlazaSV_PalmPot", NM("Terracotta", (0.45, 0.17, 0.08), (0.6, 0.27, 0.13), 8, 0.2, 0.85), ROOT, smooth=True)
px_, py_ = L(9.4, -11.6)
pt.lathe([(0, 0), (0.22, 0), (0.32, 0.45), (0.34, 0.5), (0, 0.5)], (px_, py_, 0.0)); pt.done()
pm = Part(kz, "PlazaSV_PalmPlant", pal["leaves"], ROOT)
pm.cyl(0.05, 1.0, (px_, py_, 0.95), seg=8)
for k in range(9):
    a = 2 * math.pi * k / 9; r_ = 0.75
    pm.beam((px_, py_, 1.4), (px_ + r_ * math.cos(a), py_ + r_ * math.sin(a), 1.15 + 0.25 * (k % 2)), 0.16, 0.02)
pm.done()

# ---- 7. brick building with dark windows right of the drive just inside the gate (P03)
ax_ = col_("PlazaSV_BrickAnnex"); E0, E1, N0, N1 = -8.6, -3.6, -9.8, -5.6
x0, x1 = -E1, -E0; y0, y1 = -N1, -N0                           # local x 3.6..8.6, y 5.6..9.8
cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; Wx, Wy = x1 - x0, y1 - y0
ZB, ZE = -1.2, 2.9                                             # bases below the falling ground, eave
an = Part(ax_, "PlazaSV_BrickAnnex_Walls", pal["brick"], ROOT)
an.boxz((0.25, Wy, ZE - ZB), (x0 + 0.125, cy, ZB)); an.boxz((0.25, Wy, ZE - ZB), (x1 - 0.125, cy, ZB))
an.boxz((Wx, 0.25, ZE - ZB), (cx, y0 + 0.125, ZB)); an.boxz((Wx, 0.25, ZE - ZB), (cx, y1 - 0.125, ZB))
an.done()
dw = Part(ax_, "PlazaSV_BrickAnnex_DarkWindows", M("DarkGlass", (0.02, 0.03, 0.035), 0.1), ROOT)
lv = Part(ax_, "PlazaSV_BrickAnnex_TimberLouvres", bpy.data.materials["Timber2"], ROOT)
for yy in (cy - 1.0, cy + 1.0):                               # east face (towards the drive, x0), two big windows
    dw.box((0.02, 1.3, 1.5), (x0 - 0.005, yy, 1.45))
    yo = yy + (0.88 if yy > cy else -0.88)                     # louvre panel beside each window
    for k in range(8): lv.box((0.05, 0.42, 0.04), (x0 - 0.03, yo, 0.8 + k * 0.18), (R(30), 0, 0))
for xx in (cx - 1.2, cx + 1.2):                               # north face (towards the gate, y0)
    dw.box((1.2, 0.02, 1.3), (xx, y0 - 0.005, 1.5))
dw.done(); lv.done()
dp = Part(ax_, "PlazaSV_BrickAnnex_Drainpipe", M("DrainpipeGrey", (0.35, 0.36, 0.36), 0.5), ROOT)
dp.cyl(0.05, ZE - 0.1, (x0 - 0.08, y0 + 0.2, (ZE - 0.1) / 2), seg=8); dp.done()
ar = Part(ax_, "PlazaSV_BrickAnnex_Roof", pal["zinc"], ROOT)          # mono-pitch, falling to the drive
ar.prism([(x0 - 0.4, ZE), (x1 + 0.3, ZE + 0.8), (x1 + 0.3, ZE + 0.86), (x0 - 0.4, ZE + 0.06)], Wy + 0.6, (0, cy, 0))
ar.done()
ac = Part(ax_, "PlazaSV_BrickAnnex_Ceiling", pal["concrete_dark"], ROOT); ac.boxz((Wx, Wy, 0.1), (cx, cy, ZE - 0.1)); ac.done()

# ---- 7b. timber shopfront on the annex's drive face (2013 inside photo, left): a dark timber door under a sign board
#      ("PACIFIC STYLE HOLIDAYS S/B", the tenant in 2013) and potted plants on the red platform
sd = Part(ax_, "PlazaSV_BrickAnnex_ShopDoor", bpy.data.materials["Timber2"], ROOT)
sd.box((0.06, 1.0, 2.15), (x0 - 0.03, cy, 1.08)); sd.box((0.1, 1.2, 0.1), (x0 - 0.05, cy, 2.2)); sd.done()
sg = Part(ax_, "PlazaSV_BrickAnnex_Sign_Board", pal["timber"], ROOT); sg.box((0.05, 2.2, 0.32), (x0 - 0.06, cy, 2.5)); sg.done()
face_text(ax_, ROOT, "PlazaSV_BrickAnnex_Sign_Text", Matrix.Translation((x0 - 0.09, cy, 2.5)) @ Matrix.Rotation(R(-90), 4, 'Z'),
          [("PACIFIC STYLE HOLIDAYS S/B", 0.12, (0, 0), 'CENTER', BOLD, 2.0)], M("SignCreamLettering", (0.8, 0.72, 0.5), 0.6), res=4)
_pp = bpy.data.objects.get("PottedPlant00")
if _pp:
    for k, yy in enumerate((cy - 0.85, cy + 0.85)):
        o = _pp.copy(); o.name = f"PlazaSV_BrickAnnex_PottedPlant{k}"; ax_.objects.link(o)
        o.parent = ROOT; o.matrix_parent_inverse.identity(); o.location = (x0 - 0.45, yy, 0.02)

print("PLAZA STREETVIEW built")
if "--save" in sys.argv:
    bpy.ops.file.pack_all(); bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
