"""Gate (B01/B02, hand-made file) fixes from the Street View comparison of Dec 2026 (P01 2013, P02 / P02b 2024, P18 2016):
- P02: the "WAR MUSEUM RELICS" site-map board right of the yellow board read as a blank teal panel. It is painted with the
  shared site-map drawing (sv_props.site_map_panel; shapes only, the museum's artwork is not licensed).
- P02 / 2020 photo: the thirteen Malaysian state flags on poles behind the log letters, flying in the wind, and a row of
  national flags hanging under the deck edge of the left (east) wing (cloth meshes and a painted atlas, sv_flags.py). The
  triangle pennants between the letters are in none of the photos and are hidden.
- P01 / 2020 outside photo: the gate's front posts are olive-painted square timber (2020), not teal.
- P01: a "NIGHT TOUR" poster and a Malaysia map board on the brick pier inside the passage (right side going in), and
  carved timber stumps with a yellow "WAR MUSEUM" sign and two painted shells beside the drive (left side). The poster's
  wording beyond its title is not readable, so it carries photo blocks and print lines only.
- 2013 inside photo: a tall steep gable portico at the plaza end of the passage (the P18 red valance was removed: it is in
  neither the 2013 nor the 2020 photos).
- 2020 outside photo: pale log letters, rail and fascia; red shell noses; a root stump in front of the left pier.
Display pieces that stand on the ground carry "_Sign_" in their names so ground_pads.py never takes them as footprints.
Edits the file in place (back it up first). Re-runnable: it removes its own GateSV_* parts first.
  Blender -b --factory-startup site_structures/penang_war_museum_B01_B02_entrance_gate.blend --python gate_streetview.py -- --save
then re-run ground_pads.py, build_interiors.py and assemble_sitemap.py."""
import bpy, math, sys, os
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwm_lib import Part, M, NM, palette, face_text, load_font
from sv_props import site_map_panel, flag_parts, flag_faces, done_parts, poster, FLAG_KINDS, _face_rect

for o in [o for o in bpy.data.objects if o.name.startswith("GateSV_")]:
    me = o.data; bpy.data.objects.remove(o)
    if me and me.users == 0: bpy.data.meshes.remove(me)
_hid = bpy.data.collections.get("GateSV_Hidden")         # objects hidden by an earlier run go back first
if _hid:
    for o in list(_hid.objects):
        for cn in o.get("sv_cols", "").split("|"):
            c = bpy.data.collections.get(cn)
            if c and o.name not in c.objects: c.objects.link(o)
        _hid.objects.unlink(o)
pal = palette()
ROOT = bpy.data.objects["WarMuseumEntrance_Root"]
col = bpy.data.collections["PostsAndBoards"]
R = math.radians
BOLD = load_font("Arial Bold.ttf")
# gate frame: x = -E, y = -N, z up (gate level 0); the road and car park are to the north (-y)

# ---- P02 site-map board (SiteMapBoard plane at y 0.2, x 4.6..8.1, z 0.95..2.75, facing north)
site_map_panel(col, ROOT, "GateSV_SiteMap", Matrix.Translation((6.35, 0.2, 1.85)), 3.45, 1.75)

# ---- P01 dark timber posts
for k in range(8):
    o = bpy.data.objects.get(f"GreenPost{k}")
    if o and o.data.materials: o.data.materials[0] = pal["timber"]

# ---- P02 / 2020 photo: the thirteen Malaysian state flags on poles standing on the roof deck (top 3.66), flying in the
#      wind (cloth meshes from sv_flags, painted atlas; Poly Haven has no flags). The flags lean away from the road
#      a little and to the west, as in the 2020 outside photo.
import sv_flags
flag_mat = sv_flags.atlas_material()
fp = Part(col, "GateSV_FlagPoles", M("FlagPoleWhite", (0.8, 0.8, 0.78), 0.4, 0.5), ROOT)
ff = Part(col, "GateSV_StateFlags_Cloth", flag_mat, ROOT, smooth=True)
NS = len(sv_flags.STATES)
for k, kind in enumerate(sv_flags.STATES):
    x = -6.0 + k * (12.0 / (NS - 1)); y = 1.2
    fp.cyl(0.03, 3.3, (x, y, 3.66 + 1.65), seg=8)        # flags below the portico ridge (2013)
    fp.sphere(0.05, (x, y, 6.98), sub=1)                  # finial
    sv_flags.flying_flag(ff, kind, (x, y, 6.9), 0.78, 0.39, wind_deg=200 + (k % 3 - 1) * 6, droop_deg=24 + (k * 7) % 11,
                         amp=0.06 + 0.02 * (k % 2), waves=1.3 + 0.1 * (k % 3), phase=0.13 * k)
fp.done(); ff.done(recalc=False)
# hanging flags under the left wing's deck edge (deck front at y -0.6, underside 3.1), east of the left pier (P02b 2024)
hp = Part(col, "GateSV_FlagLine", pal["rope"], ROOT); hp.rod((-4.7, -0.65, 3.05), (-7.9, -0.65, 3.05), 0.01); hp.done()
hf = Part(col, "GateSV_WingFlags_Cloth", flag_mat, ROOT, smooth=True)
for k in range(6):
    x = -4.76 - k * 0.55                                  # left (hoist) edge at the east end, the flag runs west (-x)
    sv_flags.hanging_flag(hf, FLAG_KINDS[(k + 3) % 8], (x, -0.65, 3.04), 0.5, 0.3, along_deg=180, phase=0.21 * k)
hf.done(recalc=False)

# ---- P01 poster and Malaysia map board on the right pier's inner face (x 2.0, facing the passage, -x)
pier = Matrix.Translation((1.995, 0, 0)) @ Matrix.Rotation(R(-90), 4, 'Z')        # frame x = +y (into the site), -y out = -x
poster(col, ROOT, "GateSV_NightTourPoster", pier @ Matrix.Translation((0.95, 0, 1.7)), 0.85, 1.25, "NIGHT TOUR",
       bar=(0.6, 0.05, 0.05), ground=(0.03, 0.03, 0.03), photos=1)
mb = pier @ Matrix.Translation((2.0, 0, 1.75))
g = Part(col, "GateSV_MalaysiaMap_Ground", M("MapSeaPale", (0.45, 0.65, 0.8), 0.7), ROOT); _face_rect(g, mb, 0.8, 0.6, 0, 0, 0.002); g.done()
ld = Part(col, "GateSV_MalaysiaMap_Land", M("MapLandGreen", (0.2, 0.42, 0.12), 0.7), ROOT)
for (cx, cz, bw, bh) in ((-0.24, -0.02, 0.1, 0.34), (-0.21, 0.13, 0.08, 0.08), (0.17, -0.03, 0.34, 0.18), (0.24, 0.07, 0.16, 0.08)):
    _face_rect(ld, mb, bw, bh, cx, cz, 0.004)
ld.done()
fr = Part(col, "GateSV_MalaysiaMap_Frame", pal["timber"], ROOT)
for (bw, bh, cx, cz) in ((0.86, 0.03, 0, 0.315), (0.86, 0.03, 0, -0.315), (0.03, 0.66, -0.415, 0), (0.03, 0.66, 0.415, 0)):
    _face_rect(fr, mb, bw, bh, cx, cz, 0.006)
fr.done()
face_text(col, ROOT, "GateSV_MalaysiaMap_Title", mb @ Matrix.Translation((0, -0.006, 0.23)),
          [("MALAYSIA", 0.06, (0, 0), 'CENTER', BOLD, 0.7)], pal["dark"], res=4)

# ---- P01 carved stumps, yellow sign and painted shells east of the drive (east kerb at x -1.7..-2.0, N -3..-6)
#      the drive rises from 0 at the gate to 1.19 at N -8.5; bases go 0.5 m below it so nothing floats
dz = lambda N_: max(0.0, -N_ / 8.5 * 1.19)
from ground import site_height
def foot(x, y, r):                                       # lowest ground under a base of radius r (gate pad, Dec 2026)
    return min(site_height(x + dx, y + dy) for dx in (-r, 0, r) for dy in (-r, 0, r))
st = Part(col, "GateSV_Sign_CarvedStumps", NM("CarvedStumpTimber", (0.12, 0.07, 0.04), (0.3, 0.19, 0.1), 7, 0.6, 0.9, stretch=(1, 1, 4)), ROOT)
bd = Part(col, "GateSV_Sign_CarvedStumpBands", pal["timber"], ROOT)
for k, (N_, h) in enumerate(((-3.4, 1.35), (-4.4, 1.6), (-5.4, 1.2))):
    z0 = dz(N_)
    zb = foot(-2.55, -N_, 0.26) - 0.04                          # base on the ground beside the drive, wherever the pad puts it
    st.cyl(0.26, h + z0 - zb, (-2.55, -N_, zb + (h + z0 - zb) / 2), seg=12, r2=0.2)
    for zz in (0.35, 0.7, 1.0):
        if zz < h - 0.1: bd.cyl(0.255, 0.06, (-2.55, -N_, z0 + zz), seg=12)
st.done(); bd.done()
sf = Matrix.Translation((-2.3, 4.4, dz(-4.4) + 1.05)) @ Matrix.Rotation(R(90), 4, 'Z')    # faces the drive (+x)
sb = Part(col, "GateSV_Sign_StumpBoard", pal["sign_yellow"], ROOT); w_ = sf @ Vector((0, 0.01, 0)); sb.box((0.7, 0.02, 0.3), tuple(w_), (0, 0, R(90))); sb.done()
face_text(col, ROOT, "GateSV_Sign_StumpBoardText", sf, [("WAR MUSEUM", 0.09, (0, 0), 'CENTER', BOLD, 0.62)], pal["dark"], res=4)
shg = bpy.data.materials.get("ShellGreen") or M("ShellGreen", (0.15, 0.25, 0.1), 0.6)
sh = Part(col, "GateSV_Sign_PaintedShells", shg, ROOT, smooth=True)
br = Part(col, "GateSV_Sign_PaintedShellBands", pal["sign_yellow"], ROOT)
for N_ in (-3.9, -4.9):
    z0 = dz(N_)
    zb = foot(-2.5, -N_, 0.13) - 0.04                    # body from the ground up to the nose at z0 + 0.7
    sh.cyl(0.13, z0 + 0.7 - zb, (-2.5, -N_, zb + (z0 + 0.7 - zb) / 2), seg=14); sh.cyl(0.13, 0.35, (-2.5, -N_, z0 + 0.25 + 0.175 + 0.45), seg=14, r2=0.02)
    br.cyl(0.133, 0.06, (-2.5, -N_, z0 + 0.35), seg=14)
sh.done(); br.done()

# ---- 2013 inside view (user flaw "entrance_inside_view", Dec 2026): the passage roof at the plaza end is a tall, steep gable
#      portico (about 48 degrees, tie beam about 3.2 m above the plaza, ridge about 7 m) on dark timber posts, with simple
#      trusses (tie beam, king post, two struts) and corrugated sheets. The hand-made canopy was a 32-degree lattice roof with
#      its eaves at 2.5 m, and the red valance taken from P18 (2016) is not in the 2013 or 2020 photos: both go.
from ground import site_height
HID = bpy.data.collections.get("GateSV_Hidden") or bpy.data.collections.new("GateSV_Hidden")   # not linked to the scene
HID.use_fake_user = True
def hide(name):
    o = bpy.data.objects.get(name)
    if o is None or o.name in HID.objects: return
    o["sv_cols"] = "|".join(c.name for c in o.users_collection)
    for c in list(o.users_collection): c.objects.unlink(o)
    HID.objects.link(o)
for nm in ("PassageRoofSheet", "Roof_Truss", "Roof_Rafters", "Roof_Purlins", "Roof_PassagePosts", "DriftwoodSculpture"): hide(nm)
# the triangle pennants between the log letters are in none of the photos (2013, 2020, 2024): hidden with their sticks
for nm in [f"Pennant{k}" for k in range(13)] + ["PennantSticks"]: hide(nm)
TZ, RZ, HS, OV = 4.35, 7.2, 2.7, 0.6            # tie beam z, ridge z, half span at the tie beam, eave overhang (horizontal)
Y0, Y1 = 3.0, 8.7                               # first and last truss (the deck in front ends at y 3.0; the plaza at 8.5)
slope = (RZ - TZ) / HS
EZ = TZ - OV * slope                             # eave height at the overhang
tr = Part(col, "GateSV_PorticoTruss", pal["timber"], ROOT)
for k in range(5):
    y = Y0 + (Y1 - Y0) * k / 4
    tr.beam((-HS - 0.1, y, TZ), (HS + 0.1, y, TZ), 0.12, 0.2)                     # tie beam
    tr.beam((0, y, TZ), (0, y, RZ), 0.12, 0.12)                                    # king post
    for sx in (-1, 1):
        tr.beam((sx * (HS + OV), y, EZ), (0, y, RZ + 0.05), 0.1, 0.18)              # rafter
        tr.beam((0, y, TZ + 0.1), (sx * HS * 0.55, y, TZ + HS * 0.45 * slope), 0.08, 0.12)   # strut up to the rafter
tr.beam((0, Y0 - 0.3, RZ + 0.05), (0, Y1 + 0.4, RZ + 0.05), 0.1, 0.16)             # ridge beam
for sx in (-1, 1):
    for f in (0.2, 0.5, 0.8):                                                      # purlins
        xx = sx * (HS + OV) * (1 - f); zz = EZ + (RZ - EZ) * f
        tr.beam((xx, Y0 - 0.3, zz + 0.1), (xx, Y1 + 0.4, zz + 0.1), 0.08, 0.08)
tr.done()
po = Part(col, "GateSV_PorticoGreenPosts", pal["timber"], ROOT)      # "GreenPost": the gate's post family (check 12)
for sx in (-1, 1):
    for y in (Y0 + (Y1 - Y0) * 0.5, Y1):
        x = sx * HS
        zb = min(site_height(x + dx, y + dy) for dx in (-0.1, 0.1) for dy in (-0.1, 0.1))
        po.boxz((0.2, 0.2, TZ - zb), (x, y, zb))
po.done()
rs = Part(col, "GateSV_PorticoRoofSheets", bpy.data.materials.get("ZincRoof.001") or pal["zinc"], ROOT)
for sx in (-1, 1):                                                                 # both faces (the export keeps one side)
    e0, e1 = (sx * (HS + OV), Y0 - 0.3, EZ + 0.2), (sx * (HS + OV), Y1 + 0.4, EZ + 0.2)
    r0, r1 = (0, Y0 - 0.3, RZ + 0.2), (0, Y1 + 0.4, RZ + 0.2)
    q = [e0, e1, r1, r0] if sx > 0 else [e1, e0, r0, r1]
    rs.quad(q); rs.quad([(a, b, c - 0.02) for a, b, c in reversed(q)])
rs.done(recalc=False)

# ---- 2020 outside view (user flaw "entrance_outside_view"): pale weathered logs for the WAR MUSEUM letters, the rail and the
#      deck fascia (they read as thin dark sticks), olive-painted front posts, red noses on the shells, and a natural root
#      stump in front of the left pier instead of the stick sculpture
for _m in ("PaleWeatheredLog", "RootStumpWood"):          # rebuilt each run so colour changes take effect (linear values)
    if bpy.data.materials.get(_m): bpy.data.materials.remove(bpy.data.materials[_m])
pale = NM("PaleWeatheredLog", (0.12, 0.08, 0.055), (0.3, 0.22, 0.15), 6, 0.6, 0.9, stretch=(1, 1, 5))   # grey-brown, sRGB ~0.6/0.5/0.43
for nm in ("WarMuseumLogLetters", "LogRail", "Roof_Deck"):
    o = bpy.data.objects.get(nm)
    if o:
        for i in range(len(o.data.materials)): o.data.materials[i] = pale
lt = bpy.data.objects.get("WarMuseumLogLetters")
if lt and not lt.get("sv_fat"):                          # logs about 0.3 m thick (photo), not 0.15: fatten once
    import bmesh
    bm = bmesh.new(); bm.from_mesh(lt.data); bm.normal_update()
    for v in bm.verts: v.co += v.normal * 0.06
    bm.to_mesh(lt.data); bm.free(); lt["sv_fat"] = 1
olive = bpy.data.materials.get("PostPaintOlive") or M("PostPaintOlive", (0.38, 0.43, 0.27), 0.7)
for k in range(8):
    o = bpy.data.objects.get(f"GreenPost{k}")
    if o and o.data.materials: o.data.materials[0] = olive
red_nose = bpy.data.materials.get("ShellNoseRed") or M("ShellNoseRed", (0.55, 0.05, 0.04), 0.5)
for k in range(3):
    o = bpy.data.objects.get(f"ShellNose{k}")
    if o and o.data.materials: o.data.materials[0] = red_nose
rsm = NM("RootStumpWood", (0.1, 0.045, 0.018), (0.35, 0.17, 0.06), 5, 0.6, 0.9, stretch=(1, 1, 4))   # orange-brown root wood (2020)
ru = Part(col, "GateSV_Sign_RootStump", rsm, ROOT, smooth=True)
cx, cy, cz = -3.35, -0.42, 0.3                          # on the left pier's brick plinth (top 0.3)
ru.lathe([(0, 0), (0.42, 0), (0.33, 0.25), (0.27, 0.7), (0.3, 1.1), (0.22, 1.45), (0, 1.5)], (cx, cy, cz), seg=12)
for k in range(6):                                       # root flares spreading over the plinth
    a = 2 * math.pi * k / 6 + 0.3
    ru.rod((cx + 0.2 * math.cos(a), cy + 0.2 * math.sin(a), cz + 0.45), (cx + 0.62 * math.cos(a), cy + 0.45 * math.sin(a), cz + 0.02), 0.09, 6)
for a, h in ((0.9, 1.2), (2.6, 1.0)):                    # two broken branch stubs
    ru.rod((cx, cy, cz + h), (cx + 0.4 * math.cos(a), cy + 0.25 * math.sin(a), cz + h + 0.35), 0.08, 6)
ru.done()
print("GATE STREETVIEW built")
if "--save" in sys.argv:
    bpy.ops.file.pack_all(); bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
