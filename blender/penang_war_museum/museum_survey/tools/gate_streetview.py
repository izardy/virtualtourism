"""Gate (B01/B02, hand-made file) fixes from the Street View comparison of Dec 2026 (P01 2013, P02 / P02b 2024, P18 2016):
- P02: the "WAR MUSEUM RELICS" site-map board right of the yellow board read as a blank teal panel. It is painted with the
  shared site-map drawing (sv_props.site_map_panel; shapes only, the museum's artwork is not licensed).
- P02 / P02b: eight national flags on poles behind the log letters, and a row of small flags hanging under the deck edge of
  the left (east) wing. Simplified flags, main colours only (sv_props.flag_faces).
- P01: the gate's square posts are dark timber in the photo, not teal paint.
- P01: a "NIGHT TOUR" poster and a Malaysia map board on the brick pier inside the passage (right side going in), and
  carved timber stumps with a yellow "WAR MUSEUM" sign and two painted shells beside the drive (left side). The poster's
  wording beyond its title is not readable, so it carries photo blocks and print lines only.
- P18: a red fabric valance with a scalloped edge round the passage canopy's rear end and side eaves.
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

# ---- P02 flags behind the log letters, on poles standing on the roof deck (top 3.66)
fp = Part(col, "GateSV_FlagPoles", M("FlagPoleWhite", (0.8, 0.8, 0.78), 0.4, 0.5), ROOT)
fparts = flag_parts(col, ROOT, "GateSV_RoofFlags")
for k in range(8):
    x = -6.0 + k * (12.0 / 7); y = 1.2
    fp.cyl(0.035, 4.4, (x, y, 3.66 + 2.2), seg=8)
    for th in (0.0, math.pi):
        flag_faces(fparts, Matrix.Translation((x - 0.55, y, 7.55)) @ Matrix.Rotation(th, 4, 'Z'), 1.0, 0.66, FLAG_KINDS[k])
fp.done(); done_parts(fparts)
# hanging flags under the left wing's deck edge (deck front at y -0.6, underside 3.1), east of the left pier
hp = Part(col, "GateSV_FlagLine", pal["rope"], ROOT); hp.rod((-4.7, -0.65, 3.05), (-7.9, -0.65, 3.05), 0.01); hp.done()
hparts = flag_parts(col, ROOT, "GateSV_WingFlags")
for k in range(6):
    x = -5.0 - k * 0.55
    for th in (0.0, math.pi):
        flag_faces(hparts, Matrix.Translation((x, -0.65, 2.78)) @ Matrix.Rotation(th, 4, 'Z'), 0.48, 0.5, FLAG_KINDS[(k + 3) % 8])
done_parts(hparts)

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
st = Part(col, "GateSV_Sign_CarvedStumps", NM("CarvedStumpTimber", (0.12, 0.07, 0.04), (0.3, 0.19, 0.1), 7, 0.6, 0.9, stretch=(1, 1, 4)), ROOT)
bd = Part(col, "GateSV_Sign_CarvedStumpBands", pal["timber"], ROOT)
for k, (N_, h) in enumerate(((-3.4, 1.35), (-4.4, 1.6), (-5.4, 1.2))):
    z0 = dz(N_)
    st.cyl(0.26, h + 0.22, (-2.55, -N_, z0 - 0.22 + (h + 0.22) / 2), seg=12, r2=0.2)   # the ground beside the drive lies ~0.2-0.26 m below it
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
    sh.cyl(0.13, 0.9, (-2.5, -N_, z0 + 0.45 - 0.2), seg=14); sh.cyl(0.13, 0.35, (-2.5, -N_, z0 + 0.25 + 0.175 + 0.45), seg=14, r2=0.02)
    br.cyl(0.133, 0.06, (-2.5, -N_, z0 + 0.35), seg=14)
sh.done(); br.done()

# ---- P18 red valance round the passage canopy (rear end at y 8.6, eaves at x +-2.7, eave height 2.47)
vl = Part(col, "GateSV_RedValance", M("ValanceRed", (0.55, 0.04, 0.04), 0.9), ROOT)
def valance(a, b, ztop=2.47, drop=0.28, n=None):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; n = n or max(2, int(L / 0.4)); u = d / L
    nrm = Vector((-u.y, u.x, 0)) * 0.005
    for i in range(n):
        p0, p1 = a + u * (L * i / n), a + u * (L * (i + 1) / n); pm = (p0 + p1) / 2
        vs = [p0 + Vector((0, 0, ztop)), p1 + Vector((0, 0, ztop)), p1 + Vector((0, 0, ztop - drop)),
              pm + Vector((0, 0, ztop - drop - 0.08)), p0 + Vector((0, 0, ztop - drop))]
        for s in (1, -1):                  # two faces 1 cm apart (the export keeps single faces one-sided)
            q = [v + nrm * s for v in vs]
            vl.bm.faces.new([vl.bm.verts.new(v) for v in (q if s > 0 else list(reversed(q)))])
valance((-2.7, 8.62, 0), (2.7, 8.62, 0))
valance((-2.72, 3.0, 0), (-2.72, 8.6, 0)); valance((2.72, 3.0, 0), (2.72, 8.6, 0))
vl.done(recalc=False)
tb = Part(col, "GateSV_RearTieBeam", pal["timber"], ROOT); tb.beam((-2.7, 8.6, 2.52), (2.7, 8.6, 2.52), 0.1, 0.12); tb.done()
print("GATE STREETVIEW built")
if "--save" in sys.argv:
    bpy.ops.file.pack_all(); bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
