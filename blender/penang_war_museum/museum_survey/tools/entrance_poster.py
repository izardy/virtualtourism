"""The poster on the gate's right pier (B01), above the carved WAR MUSEUM BATU MAUNG plank. Two versions:
  yellow (default, chosen 30 Nov 2026): today's (2024/25) yellow board BEAR HISTORY IN MIND / CHERISH PEACE / 铭记历史 珍爱和平 /
         COMMEMORATE MARTYRS / BUILD A BETTER FUTURE / 缅怀先烈 开创未来, maroon letters with a white edge
         (reference_virtualtourism/photos/main-entrance/entrance-front.jpg and entrance-sign.jpg).
  night: the 2013 black "Night Tour" poster with the cat eyes (screenshots/P01_gate_h174.jpg).
The gate is a hand-made file with no builder, so this script edits it in place (back it up first). Re-runnable and switchable:
the hand-made Night Tour parts (NightTourPoster, NightTourBanner, CatEye0/1) are kept in the file with a fake user while the
yellow board is shown, and every generated part (NightTourPoster_*, YellowBoard*) is rebuilt on each run.
  Blender -b --factory-startup site_structures/penang_war_museum_B01_B02_entrance_gate.blend --python entrance_poster.py -- --poster yellow --save
then re-run assemble_sitemap.py."""
import bpy, bmesh, math, sys, os
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pwm_lib as L

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[argv.index("--poster") + 1] if "--poster" in argv else "yellow"
assert MODE in ("yellow", "night"), MODE

root = bpy.data.objects["WarMuseumEntrance_Root"]
col = bpy.data.collections["PostsAndBoards"]
HAND = ("NightTourPoster", "NightTourBanner", "CatEye0", "CatEye1")

for o in [o for o in bpy.data.objects if o.name.startswith("NightTourPoster_") or o.name.startswith("YellowBoard")]:
    me = o.data; bpy.data.objects.remove(o)
    if me and me.users == 0: bpy.data.meshes.remove(me)
for n in HAND:
    o = bpy.data.objects[n]
    for c in list(o.users_collection): c.objects.unlink(o)
    o.use_fake_user = (MODE != "night")
    if MODE == "night": col.objects.link(o)

def frame(x, y, z): return Matrix.Translation((x, y, z))
def font(path):
    return bpy.data.fonts.load(path, check_existing=True) if os.path.exists(path) else None
def flat_mesh(name, polys, mat):
    bm = bmesh.new()
    for pts in polys: bm.faces.new([bm.verts.new(p) for p in pts])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); ob.parent = root
    return ob

AB = L.load_font("Arial Bold.ttf")
IMP = L.load_font("Impact.ttf") or AB

def night():
    CX, FY = 3.0, -0.04
    white = L.M("PosterTextWhite", (0.92, 0.92, 0.9), 0.6)
    pink = L.M("PosterTextPink", (0.95, 0.45, 0.72), 0.6)
    red = bpy.data.materials["PosterRed.001"]
    black = L.M("PosterPupilBlack", (0.01, 0.012, 0.01), 0.3)
    photo = L.M("PosterPhotoGrey", (0.05, 0.055, 0.065), 0.7)
    L.face_text(col, root, "NightTourPoster_Lettering", frame(CX, FY, 0.0), [
        ("1ST IN MALAYSIA", 0.085, (0.08, 2.71), 'CENTER', AB, 1.0),
        ("OPEN DAILY FROM", 0.075, (0.0, 1.45), 'CENTER', AB, 1.2),
        ("7.00PM TO 11.00PM", 0.075, (0.0, 1.355), 'CENTER', AB, 1.2)], white)
    L.face_text(col, root, "NightTourPoster_LetteringPink", frame(CX, FY, 0.0), [
        ("WAR MUSEUM", 0.115, (0.0, 2.585), 'CENTER', IMP, 1.3)], pink)
    # NIGHT TOUR on the red band (pink on red would not read, so it is white)
    L.face_text(col, root, "NightTourPoster_BannerLettering", frame(CX, -0.051, 0.0), [
        ("NIGHT TOUR", 0.22, (0.0, 2.325), 'CENTER', IMP, 1.45)], white)
    n = 18
    flat_mesh("NightTourPoster_Burst", [[(2.47 + (0.15 if i % 2 == 0 else 0.12) * math.cos(2 * math.pi * i / n), FY - 0.003,
                                          2.83 + (0.11 if i % 2 == 0 else 0.09) * math.sin(2 * math.pi * i / n)) for i in range(n)][::-1]], red)
    L.face_text(col, root, "NightTourPoster_BurstLettering", frame(2.47, FY - 0.004, 0.0), [
        ("VISIT US", 0.05, (0.0, 2.85), 'CENTER', AB, 0.24), ("NOW!!!", 0.05, (0.0, 2.795), 'CENTER', AB, 0.24)], white)
    flat_mesh("NightTourPoster_Pupils", [[(ex + 0.022 * math.sin(2 * math.pi * i / 16), -0.094,
                                           1.75 + 0.115 * math.cos(2 * math.pi * i / 16)) for i in range(16)] for ex in (2.65, 3.35)], black)
    flat_mesh("NightTourPoster_Photos", [[(x0, FY - 0.002, z0 + h), (x0 + w, FY - 0.002, z0 + h), (x0 + w, FY - 0.002, z0), (x0, FY - 0.002, z0)]
                                         for x0, w, z0, h in ((2.28, 0.36, 1.10, 0.17), (2.68, 0.42, 1.08, 0.2),
                                                              (3.14, 0.30, 1.11, 0.15), (3.48, 0.27, 1.09, 0.19))], photo)

def yellow():
    # board 1.5 x 1.95 m on the pier face (y 0..), same place as the old poster; front face at y -0.06 (6 cm deep: the brick's render displacement pokes through a thinner board), faces -y
    X0, X1, Z0, Z1, FY = 2.25, 3.75, 1.0, 2.95, -0.06
    CX = (X0 + X1) / 2
    yel = L.M("YellowBoardPaint", (0.86, 0.66, 0.05), 0.55)
    frm = L.M("YellowBoardEdge", (0.55, 0.40, 0.04), 0.6)
    maroon = L.M("YellowBoardMaroon", (0.38, 0.02, 0.07), 0.5)
    edge = L.M("YellowBoardTextEdge", (0.95, 0.93, 0.88), 0.6)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = (CX + v.co.x * (X1 - X0), FY / 2 + v.co.y * (-FY), (Z0 + Z1) / 2 + v.co.z * (Z1 - Z0))
    me = bpy.data.meshes.new("YellowBoard"); bm.to_mesh(me); bm.free(); me.materials.append(yel)
    b = bpy.data.objects.new("YellowBoard", me); col.objects.link(b); b.parent = root
    t = 0.025   # thin darker rim
    flat_mesh("YellowBoard_Rim", [
        [(X0, FY - 0.001, Z1), (X1, FY - 0.001, Z1), (X1, FY - 0.001, Z1 - t), (X0, FY - 0.001, Z1 - t)][::-1],
        [(X0, FY - 0.001, Z0 + t), (X1, FY - 0.001, Z0 + t), (X1, FY - 0.001, Z0), (X0, FY - 0.001, Z0)][::-1],
        [(X0, FY - 0.001, Z1), (X0 + t, FY - 0.001, Z1), (X0 + t, FY - 0.001, Z0), (X0, FY - 0.001, Z0)][::-1],
        [(X1 - t, FY - 0.001, Z1), (X1, FY - 0.001, Z1), (X1, FY - 0.001, Z0), (X1 - t, FY - 0.001, Z0)][::-1]], frm)
    SLAB = font(L.FONT_DIR + "SuperClarendon.ttc") or IMP
    CJK = font("/System/Library/Fonts/STHeiti Medium.ttc") or font("/System/Library/Fonts/Hiragino Sans GB.ttc")
    W = X1 - X0 - 0.12
    rows = [("BEAR HISTORY IN MIND", 0.15, 2.76, SLAB, W), ("CHERISH PEACE", 0.15, 2.55, SLAB, 0.95),
            ("铭记历史", 0.15, 2.36, CJK, 0.8), ("珍爱和平", 0.15, 2.19, CJK, 0.8),
            ("COMMEMORATE MARTYRS", 0.15, 1.97, SLAB, W), ("BUILD A BETTER FUTURE", 0.15, 1.73, SLAB, W),
            ("缅怀先烈", 0.15, 1.50, CJK, 0.8), ("开创未来", 0.15, 1.33, CJK, 0.8)]
    # white edge = the same lines a touch lower-right and behind, as in the photo's drop outline
    L.face_text(col, root, "YellowBoard_LetteringEdge", frame(CX + 0.008, FY - 0.0005, -0.008),
                [(s, sz, (0.0, z), 'CENTER', f, mw) for s, sz, z, f, mw in rows], edge, res=3)
    L.face_text(col, root, "YellowBoard_Lettering", frame(CX, FY - 0.003, 0.0),
                [(s, sz, (0.0, z), 'CENTER', f, mw) for s, sz, z, f, mw in rows], maroon, res=3)

night() if MODE == "night" else yellow()
print("gate poster:", MODE)
if "--save" in sys.argv:
    bpy.ops.wm.save_mainfile(); print("saved", bpy.data.filepath)
