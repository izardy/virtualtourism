"""Entrance plaza (B03 / B04 / B06, hand-made file) fixes from the Street View comparison of Dec 2026 (P03, P04, P04b 2013;
P18, P18b, P18c 2016):
- P04 / P04b: the soldier statue, the "MALAYA Border Check Point" board and the big WAR MUSEUM sign stood 1-2 m in front of
  the P04 camera. The photos put the cluster 8-10 m away to the east-south-east, at the foot of the big shade tree (P18c),
  next to the CSV's B06 point. The three pivots move there; plants under the new spots are taken out of the scene.
- P04b (user's screenshot, Dec 2026): the statue has a pale olive-grey shirt and a white helmet (plaza_statue_sign.py
  colours); the camouflage soldier with a red armband is a second mannequin, on a log stump at the end of the ticket counter
  (P04: beside the counter's front end; P04b: right of the path). Both heads are separate objects anim_mannequin_head_<n>
  (soldier.py), so the app can turn them.
- P04b / P18c: a big green jungle-art billboard, red "WAR / MUSEUM" with a white edge, "WWII WAR RELICS", "PENANG ·
  MALAYSIA" and a picture strip with "See History Comes Alive", stands above the statue at the foot of the shade tree
  (on two timber posts: in the photos it is fixed to the tree, which the app does not carry). It replaces the
  plain green banner and the blank BigSign board (kept in PlazaSV_Hidden). The art is drawn here, not copied.
- P04 / P04b: a Union Jack flies on a pole behind the check-point board; a carved timber owl with red eyes sits on a stump
  beside the pavilion.
- P04b layout (user's reference prompt, Dec 2026): from the P04b camera the shade tree's trunk is the anchor, the statue on
  two black log rounds in front of a dark timber stand with a small roof, crowded by potted plants, just right of the
  pavilion; the check-point board in its green steel gate frame in the middle; the Union Jack hanging behind and right; the
  camouflage mannequin far right before the cafe; two weathered white boards high up over the cafe corner; the billboard
  above the statue, held by the tree. Every piece faces the camera (face_cam).
- P18b: the open pavilion (CamoKiosk) has camouflage-painted walls (the timber "WAR MUSEUM" plaque on the back wall was already there), timber tables with
  the stump stools and terracotta pots along the front. (The 2013 photo P04b shows a red-yellow-black songket zigzag fascia
  on the same hut; the 2016 camouflage scheme is kept.)
- P04b: a hip-roofed gazebo with a brown shingle roof behind the pavilion, and a white gravel bed with a black tree-stump
  sculpture: roots splayed in the gravel, a flat round top and a long root arm. (The photo shows the bed in front of the
  pavilion, where the 2016 tables now stand; it stays at its approximate spot.)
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
import bpy, bmesh, math, random, sys, os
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
import soldier
soldier.remove(["anim_mannequin_head_2"])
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
# P04b layout (user's reference prompt, Dec 2026): seen from the P04b camera (E 2.8, N -17.4) the statue stands just right of
# the pavilion's south-west post, the shade tree's trunk behind it, the check-point board in the middle of the view, the
# Union Jack behind and right of the board, the camouflage mannequin far right in front of the cafe; each piece faces the
# camera. (The first placement put the statue behind the pavilion post and the flag left of the board.)
CAM = (2.8, -17.4)
TRUNK = (9.37, -23.11)                                        # the shade tree; the app plants a hero tree exactly here
MOVE = {"Statue_Pivot": (8.84, -21.32), "WelcomeSign_Pivot": (8.05, -22.47), "BigSign_Pivot": (9.66, -21.52)}
def face_cam(E, N):
    """z rotation (deg) that turns a pivot's -y (its front) toward the P04b camera"""
    dE, dN = CAM[0] - E, CAM[1] - N; return math.degrees(math.atan2(-dE, dN))
for n, (E, N) in MOVE.items():
    p = bpy.data.objects[n]
    if "sv_orig" not in p: p["sv_orig"] = list(p.location)
    if "sv_orig_rot" not in p: p["sv_orig_rot"] = list(p.rotation_euler)
    p.location = (*L(E, N), p["sv_orig"][2]); p.rotation_euler = (0, 0, R(face_cam(E, N)))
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
hide_in(7.2, 10.6, -24.4, -20.2, pat=("Shrub", "Fern", "Rock", "Anthurium", "Pachira", "Potted", "Crate", "Plastic")); hide_in(9.2, 10.6, -26.5, -25.2)
# (the statue keeps the colours of plaza_statue_sign.py: the camouflage soldier is the counter mannequin, section 5b)
fig = bpy.data.objects["Statue_Figure"]
for i, m in enumerate(fig.data.materials):                    # undo the camouflage of earlier runs
    if m and m.name.startswith("StatueCamo"): fig.data.materials[i] = bpy.data.materials["StatueTrousersOlive" if i == 1 else "StatueShirtOliveGrey"]
for o in [o for o in bpy.data.objects if o.parent and o.parent.name == "BigSign_Pivot"]:   # the blank board: replaced by the billboard
    if HIDDEN in o.users_collection: continue
    o["sv_cols"] = "|".join(c.name for c in o.users_collection)
    for c in list(o.users_collection): c.objects.unlink(o)
    HIDDEN.objects.link(o); print("hidden", o.name)

# ---- 2. the WAR MUSEUM billboard hung from the shade tree above the statue, facing the plaza (north-west)
import numpy as np
sg = col_("SignsAndStatue")
BW_, BH_, BZ_ = 2.4, 1.7, 4.45                                  # board size and centre height above the plaza
bf = Matrix.Translation((*L(8.2, -20.64), BZ_)) @ Matrix.Rotation(R(face_cam(8.2, -20.64)), 4, 'Z') @ Matrix.Scale(1.4, 4)   # -y out of the face; 3.4 x 2.4 m (P04b: it dwarfs the statue)


def art_material(name, px):
    """packed image material from an (h, w, 3) array in 0..1, row 0 at the top"""
    for d in (bpy.data.materials, bpy.data.images):
        if d.get(name): d.remove(d[name])
    h, w, _ = px.shape; a_ = np.ones((h, w, 4)); a_[:, :, :3] = px[::-1]
    img = bpy.data.images.new(name, w, h, alpha=False); img.pixels.foreach_set(a_.astype(np.float32).ravel()); img.update(); img.pack()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); bs.inputs["Roughness"].default_value = 0.8
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.links.new(t.outputs["Color"], bs.inputs["Base Color"])
    return m


def billboard_art(w=512, h=364, seed=7):
    """jungle-green ground with leaf shapes, a lighter glow behind the title, and a picture strip at the bottom (sky, sea, a
    fort on a green hill), all drawn here; linear colours (Blender halves what the eye picks)"""
    rng = np.random.default_rng(seed); v, u = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1)
    px = np.zeros((h, w, 3)); px[:] = (0.02, 0.09, 0.03)
    for _ in range(260):                                        # leaves: rotated ellipses in several greens
        cu, cv, a_, l_, t_ = rng.random(), rng.random() * 0.75, rng.random() * math.pi, rng.uniform(0.03, 0.09), rng.uniform(0.01, 0.025)
        x = (u - cu) * w / h; y = v - cv; xr = x * math.cos(a_) + y * math.sin(a_); yr = -x * math.sin(a_) + y * math.cos(a_)
        g = rng.uniform(0.05, 0.22); px[(xr / l_) ** 2 + (yr / t_) ** 2 < 1] = (g * 0.35, g, g * 0.3)
    glow = np.exp(-(((u - 0.5) / 0.38) ** 2 + ((v - 0.3) / 0.25) ** 2)); px += glow[..., None] * np.array((0.05, 0.12, 0.05))
    strip = v > 0.72
    sky = np.stack([0.25 + 0.0 * v, 0.45 + 0.2 * (0.86 - v), 0.7 + 0.0 * v], -1); px[strip & (v < 0.86)] = sky[strip & (v < 0.86)]
    px[strip & (v >= 0.86)] = (0.03, 0.18, 0.3)                 # sea
    hill = v > 0.82 - 0.06 * np.exp(-((u - 0.3) / 0.12) ** 2); px[strip & hill & (u < 0.55)] = (0.04, 0.16, 0.04)
    fort = (np.abs(u - 0.3) < 0.07) & (v > 0.74) & (v < 0.8); px[strip & fort] = (0.35, 0.33, 0.28)
    px[strip & (np.abs(u - 0.3) < 0.02) & (v > 0.71) & (v < 0.74)] = (0.3, 0.29, 0.25)
    px[strip & (np.abs(v - 0.755) < 0.005) & (u > 0.37) & (u < 0.47)] = (0.08, 0.08, 0.08)   # a gun barrel from the fort
    px[(v > 0.715) & (v < 0.725)] = (0.85, 0.85, 0.8)           # white rule above the strip
    edge = (u < 0.012) | (u > 0.988) | (v < 0.016) | (v > 0.984); px[edge] = (0.85, 0.85, 0.8)
    return np.clip(px, 0, 1)


ART = art_material("PlazaSV_BillboardArt", billboard_art())
bb = Part(sg, "PlazaSV_BillboardBoard", M("BillboardBackGreen", (0.03, 0.12, 0.05), 0.85), ROOT)
bb.bm.verts.ensure_lookup_table()
r_ = bmesh.ops.create_cube(bb.bm, size=1)                       # the board itself, 4 cm thick
for v_ in r_["verts"]: v_.co = bf @ Vector((v_.co.x * BW_, v_.co.y * 0.04 + 0.02, v_.co.z * BH_))
bb.done()
af = Part(sg, "PlazaSV_BillboardArt", ART, ROOT)               # the painted face, 2 mm in front of the board
uvl = af.bm.loops.layers.uv.verify()
q_ = [af.bm.verts.new(bf @ Vector((x_, -0.002, z_))) for x_, z_ in ((-BW_ / 2, -BH_ / 2), (BW_ / 2, -BH_ / 2), (BW_ / 2, BH_ / 2), (-BW_ / 2, BH_ / 2))]
f_ = af.bm.faces.new(q_)
for lp, uv in zip(f_.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
af.done(recalc=False)
WHITE_ = M("BillboardLetterWhite", (0.9, 0.9, 0.86), 0.6); RED_ = M("BillboardLetterRed", (0.55, 0.01, 0.02), 0.5)
title = [("WAR", 0.52, (0.0, 0.47), 'CENTER', BOLD, 1.5), ("MUSEUM", 0.33, (0.0, 0.1), 'CENTER', BOLD, 2.05)]
sub = [("WWII WAR RELICS", 0.1, (0.0, -0.13), 'CENTER', BOLD, 1.2), ("PENANG \u00b7 MALAYSIA", 0.1, (0.0, -0.27), 'CENTER', BOLD, 1.3),
       ("See History Comes Alive", 0.11, (0.25, -0.66), 'CENTER', BOLD, 1.5)]
face_text(sg, ROOT, "PlazaSV_BillboardLetteringEdge", bf @ Matrix.Translation((0.014, -0.004, -0.014)), title, WHITE_, res=4)
face_text(sg, ROOT, "PlazaSV_BillboardLettering", bf @ Matrix.Translation((0.0, -0.006, 0.0)), title, RED_, res=4)
face_text(sg, ROOT, "PlazaSV_BillboardLetteringSmall", bf @ Matrix.Translation((0.0, -0.006, 0.0)), sub, WHITE_, res=4)
rp = Part(sg, "PlazaSV_BillboardBracket", M("BracketSteelDark", (0.03, 0.03, 0.03), 0.5, 0.6), ROOT)   # held by the tree
tx, ty = L(*TRUNK)
for u in (-0.7, 0.7):                                           # two steel arms from the board's back to the trunk
    a = bf @ Vector((u, 0.05, 0.3)); rp.beam(a, Vector((tx + 0.25 * u, ty, a.z)), 0.06, 0.06)
for u in (-1.1, 1.1):                                           # and ropes up into the canopy
    a = bf @ Vector((u, 0.02, BH_ / 2)); rp.rod(a, a + Vector((0, 0, 2.4)), 0.012)
rp.done()
cn_ = Part(sg, "PlazaSV_BillboardCanopy", bpy.data.materials.get("Timber2") or pal["timber_dark"], ROOT)   # its bottom edge projects like a canopy
q0 = bf @ Vector((0, -0.25, -BH_ / 2 - 0.04)); cn_.box((BW_ + 0.2, 0.55, 0.06), tuple(q0), (0, 0, R(face_cam(8.2, -20.64)))); cn_.done()

# ---- 2b. Union Jack on a pole behind the check-point board (P04, P04b)
import sv_flags
UJ = sv_flags.draw("uk")                                        # (64, 128, 3), row 0 at the bottom
uj_mat = art_material("PlazaSV_UnionJackCloth", UJ[::-1])
pole = Part(sg, "PlazaSV_UnionJackPole", M("FlagPoleWhite", (0.75, 0.75, 0.72), 0.4, 0.3), ROOT, smooth=True)
pxu, pyu = L(9.87, -25.83)
pole.cyl(0.035, 5.6, (pxu, pyu, 2.8), seg=10); pole.sphere(0.06, (pxu, pyu, 5.63), (1, 1, 1), 1); pole.done()
cl = Part(sg, "PlazaSV_UnionJackFlag", uj_mat, ROOT, smooth=True)
sv_flags.flying_flag(cl, "uk", (pxu, pyu, 5.5), 0.95, 0.55, 150, droop_deg=62, amp=0.05, phase=0.3)   # hangs down, barely stirring
u0, v0, u1, v1 = sv_flags.cell_uv("uk"); uvl = cl.bm.loops.layers.uv.verify()
for f in cl.bm.faces:                                           # atlas cell -> the whole small image
    for lp in f.loops: uv = lp[uvl].uv; lp[uvl].uv = ((uv.x - u0) / (u1 - u0), (uv.y - v0) / (v1 - v0))
cl.done(recalc=False)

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
gvE, gvN, gvR = 5.3, -15.9, 40                              # parallel to the pavilion's north-west side
hide_in(4.0, 6.6, -17.2, -14.6)
gv = Part(gz, "PlazaSV_WhiteGravelBed", NM("WhiteGravel", (0.72, 0.71, 0.68), (0.92, 0.91, 0.88), 45, 0.4, 0.95), ROOT)
gv.boxz((3.0, 1.8, 0.07), (*L(gvE, gvN), 0.02), (0, 0, R(gvR))); gv.done()
pk = Part(gz, "PlazaSV_GravelBedEdge", bpy.data.materials.get("GreyConcrete") or pal["concrete"], ROOT)
for (u, v, w_, h_) in ((0, 0.95, 3.2, 0.1), (0, -0.95, 3.2, 0.1), (1.55, 0, 0.1, 1.8), (-1.55, 0, 0.1, 1.8)):
    q = Matrix.Translation((*L(gvE, gvN), 0)) @ Matrix.Rotation(R(gvR), 4, 'Z') @ Vector((u, v, 0))
    pk.boxz((w_, h_, 0.12), (q.x, q.y, 0.0), (0, 0, R(gvR)))
pk.done()
sc = Part(gz, "PlazaSV_GravelBedSculpture", M("SculptureBlack", (0.025, 0.025, 0.027), 0.45), ROOT, smooth=True)
x_, y_ = L(gvE, gvN)                                            # a black tree-stump sculpture standing in the gravel
sc.cyl(0.17, 1.1, (x_, y_, 0.6), seg=12, r2=0.12)               # the trunk, tapered
for zz, dx, dy, r in ((0.35, 0.09, 0.05, 0.12), (0.62, -0.08, 0.04, 0.1), (0.86, 0.05, -0.07, 0.09), (0.5, 0.0, -0.1, 0.1)):
    sc.sphere(r, (x_ + dx, y_ + dy, zz), (1, 1, 1.6), 1)          # knots and bulges in the bark
sc.cyl(0.26, 0.09, (x_ + 0.03, y_, 1.19), seg=14)               # the flat cut top
sc.cyl(0.12, 0.1, (x_ + 0.02, y_, 1.11), seg=12, r2=0.22)       # flaring into it
for k, (ang, ln, w) in enumerate(((15, 0.5, 0.13), (95, 0.34, 0.11), (170, 0.44, 0.12), (250, 0.3, 0.1), (318, 0.4, 0.12))):   # roots splayed into the gravel
    a = R(ang); p0 = (x_ + 0.06 * math.cos(a), y_ + 0.06 * math.sin(a), 0.42); p1 = (x_ + ln * math.cos(a), y_ + ln * math.sin(a), 0.04)
    sc.beam(p0, p1, w, w * 0.8); sc.sphere(w * 0.7, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0.2), (1, 1, 0.8), 1)   # knobbly joint
sc.beam((x_ + 0.35, y_ - 0.05, 0.08), (x_ + 0.95, y_ - 0.22, 0.06), 0.09, 0.07)   # the long root arm along the ground
sc.beam((x_ + 0.95, y_ - 0.22, 0.06), (x_ + 1.1, y_ - 0.14, 0.24), 0.06, 0.06)
sc.beam((x_ - 0.02, y_ + 0.02, 0.85), (x_ - 0.26, y_ + 0.05, 1.0), 0.06, 0.05)   # a broken branch stub
sc.done()

# ---- 4b. carved timber owl with red eyes on a stump beside the pavilion (P04b)
owE, owN = 9.2, -18.9
ox, oy = L(owE, owN)
hide_in(owE - 0.5, owE + 0.5, owN - 0.5, owN + 0.5)
ost = Part(gz, "PlazaSV_OwlStump", bpy.data.materials.get("Timber2") or pal["timber_dark"], ROOT)
ost.cyl(0.16, 1.0, (ox, oy, 0.5), seg=12, r2=0.13); ost.done()
FACE_OW = Vector((-math.sin(R(-55)), -math.cos(R(-55)), 0))     # the owl looks at the path (north-west)
ow = Part(gz, "PlazaSV_OwlCarving", M("CarvedOwlTimber", (0.09, 0.05, 0.025), 0.75), ROOT, smooth=True)
ow.sphere(0.17, (ox, oy, 1.2), (1, 0.9, 1.25), 2)               # body
ow.sphere(0.14, (ox, oy, 1.47), (1, 0.95, 0.9), 2)              # head
for s_ in (-1, 1):                                              # ear tufts
    side = Vector((FACE_OW.y, -FACE_OW.x, 0)) * s_
    t_ = Vector((ox, oy, 1.57)) + side * 0.08; ow.beam(t_, t_ + Vector((0, 0, 0.1)) + side * 0.03, 0.04, 0.03)
ow.done()
eye = Part(gz, "PlazaSV_OwlEyes", M("OwlEyeRed", (0.6, 0.02, 0.01), 0.3), ROOT, smooth=True)
for s_ in (-1, 1):
    side = Vector((FACE_OW.y, -FACE_OW.x, 0)) * s_
    e_ = Vector((ox, oy, 1.49)) + FACE_OW * 0.115 + side * 0.055; eye.sphere(0.03, e_, (1, 1, 1), 1)
bk_ = Vector((ox, oy, 1.43)) + FACE_OW * 0.13; eye.done()
bek = Part(gz, "PlazaSV_OwlBeak", M("OwlBeakDark", (0.03, 0.02, 0.01), 0.6), ROOT); bek.beam(bk_ + Vector((0, 0, 0.03)), bk_ + FACE_OW * 0.03 - Vector((0, 0, 0.02)), 0.025, 0.02); bek.done()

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

# ---- 5b. camouflage soldier mannequin on a log stump at the front end of the ticket counter (P04: beside the counter's end;
#      P04b: right of the path), facing the visitors coming in from the gate (north-east). Red armband, rifle, a white card.
cmE, cmN = 5.2, -25.6                                           # P04b: the right edge of the view, before the cafe wall
hide_in(cmE - 0.5, cmE + 0.5, cmN - 0.5, cmN + 0.5)
CP = bpy.data.objects.get("PlazaSV_CounterMannequin_Pivot") or bpy.data.objects.new("PlazaSV_CounterMannequin_Pivot", None)
if CP.name not in bk.objects: bk.objects.link(CP)
CP.parent = ROOT; CP.location = (*L(cmE, cmN), 0.0); CP.rotation_euler = (0, 0, R(face_cam(cmE, cmN)))
LOGB = M("PedestalLogBlack", (0.03, 0.025, 0.02), 0.7)
stp = Part(bk, "PlazaSV_CounterMannequin_LogStump", LOGB, CP)      # two stacked black log rounds (P04b)
stp.cyl(0.34, 0.22, (0, 0, 0.11), seg=16, r2=0.32); stp.cyl(0.27, 0.2, (0.03, 0.02, 0.32), seg=16, r2=0.25)
for k in range(5):                                              # root flare
    a = 2 * math.pi * k / 5 + 0.3; stp.beam((0.16 * math.cos(a), 0.16 * math.sin(a), 0.18), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.02), 0.09, 0.07)
stp.done()
soldier.build(bk, CP, "PlazaSV_CounterMannequin_Body", "anim_mannequin_head_2", 0.42,
              dict(shirt=camo("MannequinCamo"), trous=camo("MannequinCamo"), black=M("MannequinBlack", (0.015, 0.015, 0.017), 0.45),
                   belt=M("MannequinWebbing", (0.12, 0.13, 0.07), 0.8), card=M("MannequinCardWhite", (0.92, 0.92, 0.9), 0.7),
                   patch=M("MannequinCardWhite", (0.92, 0.92, 0.9), 0.7), band=M("ArmbandRed", (0.6, 0.02, 0.02), 0.6),
                   helm=M("MannequinHelmetOlive", (0.06, 0.08, 0.04), 0.55), skin=M("MannequinSkinTan", (0.4, 0.27, 0.18), 0.55)),
              face="skin", patch=False, armband=True)

# ---- 5c. around the statue (P04b): two stacked black log rounds instead of the square plinth (same 0.6 m height, so
#      generated_mannequins.py still finds the feet on StatuePlinth), a dark timber display stand with a small roof behind
#      it, and a crowd of potted tropical plants at its foot. The check-point board gets its green steel gate frame.
SP_ = bpy.data.objects["Statue_Pivot"]; sg2 = col_("SignsAndStatue")
pl_ = bpy.data.objects["StatuePlinth"]
if HIDDEN not in pl_.users_collection:
    pl_["sv_cols"] = "|".join(c.name for c in pl_.users_collection)
    for c in list(pl_.users_collection): c.objects.unlink(pl_)
    HIDDEN.objects.link(pl_)
pz0 = pl_.location.z - pl_.dimensions.z / 2; pz1 = pl_.location.z + pl_.dimensions.z / 2
ped = Part(sg2, "PlazaSV_StatuePedestalLogs", M("PedestalLogBlack", (0.03, 0.025, 0.02), 0.7), SP_)
hh = (pz1 - pz0) / 2
ped.cyl(0.42, hh, (0, 0, pz0 + hh / 2), seg=18, r2=0.4); ped.cyl(0.33, hh, (0.03, -0.02, pz0 + 1.5 * hh), seg=18, r2=0.31); ped.done()
st = Part(sg2, "PlazaSV_StatueDisplayStand", bpy.data.materials.get("Timber2") or pal["timber_dark"], SP_)
st.boxz((1.5, 0.08, 2.6), (0, 0.55, pz0))                       # back panel, 0.55 m behind the figure
for u in (-0.72, 0.72): st.boxz((0.1, 0.1, 2.95), (u, 0.55, pz0))   # posts
st.box((1.7, 1.0, 0.05), (0, 0.15, pz0 + 2.95), (R(-8), 0, 0))  # small roof over the figure, falling to the front
st.done()
import random as _rr
_rp = _rr.Random(214)
pots2 = Part(sg2, "PlazaSV_StatuePots", NM("Terracotta", (0.45, 0.17, 0.08), (0.6, 0.27, 0.13), 8, 0.2, 0.85), SP_, smooth=True)
pp2 = Part(sg2, "PlazaSV_StatuePotPlants", pal["leaves"], SP_)
for k, (u, v) in enumerate(((-0.75, -0.25), (-0.55, -0.7), (0.0, -0.78), (0.55, -0.68), (0.8, -0.2), (-1.05, 0.25), (1.05, 0.3), (-0.3, -1.15), (0.4, -1.1))):
    r = _rp.uniform(0.15, 0.22); z0 = pz0
    pots2.lathe([(0, 0), (r * 0.7, 0), (r, r * 1.5), (r * 1.06, r * 1.65), (0, r * 1.65)], (u, v, z0))
    leaf_spray(pp2, _rp, (u, v, z0 + r * 1.6), _rp.randint(14, 22), length=(0.3, 0.6), width=0.3, elev=(30, 80), droop=0.3)
pots2.done(); pp2.done(recalc=False)
WP_ = bpy.data.objects["WelcomeSign_Pivot"]
gf = Part(sg2, "PlazaSV_CheckPointGateFrame", bpy.data.materials.get("CheckPointFrameGreen") or M("CheckPointFrameGreen", (0.05, 0.12, 0.08), 0.5), WP_)
for u in (-0.82, 0.82): gf.boxz((0.07, 0.07, 2.75), (u, 0.0, 0.0))   # tall square steel posts either side of the board
gf.box((1.71, 0.07, 0.07), (0, 0.0, 2.75)); gf.box((1.71, 0.05, 0.05), (0, 0.0, 1.05))   # top rail, low rail
gf.done()

# ---- 5d. two weathered white boards high up behind the flag, over the cafe corner (P04b, upper right), facing the camera
def weathered(w=384, h=160, seed=11):
    import numpy as np
    rng = np.random.default_rng(seed); v, u = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1)
    px = np.ones((h, w, 3)) * 0.62; px += rng.normal(0, 0.03, (h, w, 1))
    for _ in range(18):                                          # water stains and grime
        cu, cv, r = rng.random(), rng.random(), rng.uniform(0.05, 0.25)
        px -= (np.exp(-(((u - cu) / r) ** 2 + ((v - cv) / (r * 2.2)) ** 2)) * rng.uniform(0.05, 0.16))[..., None]
    px[:, :, 2] *= 0.94                                          # a little yellowed
    for k in range(7):                                           # faded rows of hand lettering, unreadable
        y0 = 0.14 + k * 0.11
        row = (np.abs(v - y0) < 0.025) & (u > 0.06) & (u < 0.94) & (np.sin(u * w * 0.9 + k) > 0.1)
        px[row] *= 0.55
    px[(u < 0.015) | (u > 0.985) | (v < 0.03) | (v > 0.97)] *= 0.6
    return np.clip(px, 0, 1)
WB = art_material("PlazaSV_WeatheredBoardArt", weathered())
for k, (E_, N_, zc, bw, bh) in enumerate(((12.0, -27.0, 3.3, 3.0, 1.3), (9.0, -30.5, 4.1, 3.2, 1.4))):
    hide_in(E_ - 1.8, E_ + 1.8, N_ - 0.4, N_ + 0.4)
    fr_ = Matrix.Translation((*L(E_, N_), zc)) @ Matrix.Rotation(R(face_cam(E_, N_)), 4, 'Z')
    wb = Part(sg2, f"PlazaSV_WeatheredBoard{k}", WB, ROOT)
    uvl = wb.bm.loops.layers.uv.verify()
    for sgn in (1, -1):
        y_ = -0.02 * sgn
        q_ = [wb.bm.verts.new(fr_ @ Vector((x_ * sgn, y_, z_))) for x_, z_ in ((-bw / 2, -bh / 2), (bw / 2, -bh / 2), (bw / 2, bh / 2), (-bw / 2, bh / 2))]
        f_ = wb.bm.faces.new(q_)
        for lp, uv in zip(f_.loops, ((0, 0), (1, 0), (1, 1), (0, 1)) if sgn > 0 else ((0.98, 0.02),) * 4): lp[uvl].uv = uv
    wb.done(recalc=False)
    wp = Part(sg2, f"PlazaSV_WeatheredBoard{k}_Posts", bpy.data.materials.get("Timber2") or pal["timber_dark"], ROOT)
    for u in (-bw / 2 + 0.2, bw / 2 - 0.2):
        a = fr_ @ Vector((u, 0.05, 0)); wp.boxz((0.12, 0.12, zc + bh / 2), (a.x, a.y, 0.0))
    wp.done()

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
# two 240-litre wheelie bins (were plain boxes, user flaw "what_is_this_green", Dec 2026): a body that widens to the top, a
# lid with an overhang and a front lip, the handle bar at the back, an axle with two wheels
bwh = Part(kz, "PlazaSV_WheelieBins_Wheels", M("BinWheelBlack", (0.02, 0.02, 0.02), 0.7), ROOT)
for N_ in (-11.8, -12.5):
    bx, by = L(9.2, N_)
    v0_ = len(bins.bm.verts)
    bins.boxz((0.48, 0.52, 0.98), (bx, by, 0.05))
    bins.bm.verts.ensure_lookup_table()
    for v_ in list(bins.bm.verts)[v0_:]:                     # taper: 0.48 x 0.52 at the foot, 0.58 x 0.62 under the lid
        if v_.co.z > 0.5:
            v_.co.x = bx + (v_.co.x - bx) * 0.58 / 0.48; v_.co.y = by + (v_.co.y - by) * 0.62 / 0.52
    bins.boxz((0.64, 0.7, 0.05), (bx, by, 1.03))       # lid
    bins.boxz((0.04, 0.7, 0.1), (bx + 0.33, by, 0.96))  # lid front lip (towards the drive, -E)
    bins.boxz((0.05, 0.62, 0.05), (bx - 0.34, by, 0.98))  # handle bar at the back
    for s_ in (-1, 1):
        bins.box((0.06, 0.04, 0.12), (bx - 0.3, by + s_ * 0.27, 0.95))   # handle brackets
    bwh.cyl(0.012, 0.6, (bx - 0.27, by, 0.1), (math.pi / 2, 0, 0), seg=8)  # axle
    for s_ in (-1, 1):
        bwh.cyl(0.1, 0.05, (bx - 0.27, by + s_ * 0.3, 0.1), (math.pi / 2, 0, 0), seg=16)
bins.done(); bwh.done()
cb = Part(kz, "PlazaSV_ConcreteBin", pal["concrete"], ROOT); cb.cyl(0.32, 0.8, (*L(9.0, -9.3), 0.4), seg=16); cb.done()
pt = Part(kz, "PlazaSV_PalmPot", NM("Terracotta", (0.45, 0.17, 0.08), (0.6, 0.27, 0.13), 8, 0.2, 0.85), ROOT, smooth=True)
px_, py_ = L(9.4, -10.75)                               # clear of the bins and the concrete bin (it stood inside a bin)
pt.lathe([(0, 0), (0.22, 0), (0.32, 0.45), (0.34, 0.5), (0, 0.5)], (px_, py_, 0.0)); pt.done()
pm = Part(kz, "PlazaSV_PalmPlant", pal["leaves"], ROOT)
# a young potted palm: a short trunk and ten arching fronds, each a midrib with pairs of narrow leaflets (were flat strips)
ptr = Part(kz, "PlazaSV_PalmPlant_Trunk", pal["timber"], ROOT, smooth=True)
ptr.cyl(0.06, 0.75, (px_, py_, 0.85), seg=10, r2=0.045); ptr.done()
import random as _rnd2
_rf = _rnd2.Random(941)
for k in range(10):
    a = 2 * math.pi * k / 10 + _rf.uniform(-0.2, 0.2); el = math.radians(_rf.uniform(25, 60)); Lf = _rf.uniform(0.7, 0.95)
    hd = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-math.sin(a), math.cos(a), 0)); base = Vector((px_, py_, 1.2))
    def _fr(t):                                         # point along the frond: rises, then droops towards the tip
        return base + hd * (Lf * t * math.cos(el)) + Vector((0, 0, Lf * (t * math.sin(el) - 0.55 * t * t)))
    NLf = 9
    for j in range(1, NLf + 1):
        t0 = j / (NLf + 1); p0 = _fr(t0); lw = 0.26 * (1.0 - 0.6 * t0)        # leaflets shorten towards the tip
        for s_ in (-1, 1):
            tip = p0 + sd * (s_ * lw) + hd * (0.06) + Vector((0, 0, -0.08))
            q = [p0 - hd * 0.02, p0 + (tip - p0) * 0.5 + hd * 0.025, tip, p0 + (tip - p0) * 0.5 - hd * 0.02]
            pm.bm.faces.new([pm.bm.verts.new(p) for p in q]); pm.bm.faces.new([pm.bm.verts.new(p) for p in reversed(q)])
    for j in range(8):                                  # midrib
        pm.beam(_fr(j / 8), _fr((j + 1) / 8), 0.015, 0.015)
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
