"""The four blank white boards at the gate (B01, hand-made gate file), all facing the road (-y):
- MalaysiaBoard, behind the anchor on the left pier: the "MALAYSIA / Border / Check Point" sign, red serif letters with a
  white edge over a faded Malaysian flag (stripes, blue canton, yellow crescent and star) in a dark frame, read from
  reference_virtualtourism/photos/main-entrance/entrance-sign.jpg. It replaces the plain red band (MalaysiaBoardRed is kept
  in the file with a fake user).
- NoticeBoardL (left pier), InfoBoardL and InfoBoardR (on posts beside the gate): no photo shows what they say, so they are
  dressed as information boards: a dark green title bar, photo blocks and grey print lines, no invented wording.
The gate is a hand-made file with no builder, so this edits it in place (back it up first). Re-runnable: it removes its own
GateBoard_* parts first.
  Blender -b --factory-startup site_structures/penang_war_museum_B01_B02_entrance_gate.blend --python gate_boards.py -- --save
then re-run assemble_sitemap.py."""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pwm_lib as L

for o in [o for o in bpy.data.objects if o.name.startswith("GateBoard_")]:
    me = o.data; bpy.data.objects.remove(o)
    if me and me.users == 0: bpy.data.meshes.remove(me)
band = bpy.data.objects["MalaysiaBoardRed"]
for c in list(band.users_collection): c.objects.unlink(band)
band.use_fake_user = True

root = bpy.data.objects["WarMuseumEntrance_Root"]
col = bpy.data.collections["PostsAndBoards"]


class Flat:
    """flat polygons on a board face that looks along -y; (u, v) = (x, z) in the gate frame."""
    def __init__(self, mats): self.bm, self.mats = bmesh.new(), mats
    def poly(self, pts, y, mi):
        f = self.bm.faces.new([self.bm.verts.new((u, y, v)) for u, v in pts])
        f.normal_update()
        if f.normal.y > 0: f.normal_flip()
        f.material_index = mi
    def rect(self, cu, cv, w, h, y, mi):
        self.poly([(cu - w / 2, cv - h / 2), (cu + w / 2, cv - h / 2), (cu + w / 2, cv + h / 2), (cu - w / 2, cv + h / 2)], y, mi)
    def box(self, cu, y, cv, w, d, h, mi):
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        for v in res["verts"]: v.co = Vector((cu + v.co.x * w, y + v.co.y * d, cv + v.co.z * h))
        for f in {f for v in res["verts"] for f in v.link_faces}: f.material_index = mi
    def done(self, name):
        me = bpy.data.meshes.new(name); self.bm.normal_update(); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        ob = bpy.data.objects.new(name, me); col.objects.link(ob); ob.parent = root
        return ob


def face(name):
    o = bpy.data.objects[name]
    bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
    x0, x1 = min(p.x for p in bb), max(p.x for p in bb); z0, z1 = min(p.z for p in bb), max(p.z for p in bb)
    return (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, min(p.y for p in bb), o.location.y


# ------------------------------------------------ MALAYSIA Border Check Point (faded Jalur Gemilang)
cx, cz, W, H, FY, Y0 = face("MalaysiaBoard")
DARK = L.M("GateBoardFrameDark", (0.025, 0.025, 0.03), 0.5)
FRED = L.M("GateFlagFadedRed", (0.86, 0.55, 0.58), 0.7)
FWHT = L.M("GateFlagWhite", (0.93, 0.92, 0.9), 0.7)
FBLU = L.M("GateFlagFadedBlue", (0.32, 0.62, 0.82), 0.7)
FYEL = L.M("GateFlagFadedYellow", (0.92, 0.82, 0.55), 0.7)
f = Flat([DARK, FWHT, FRED, FBLU, FYEL])
t = 0.045
for (w, h, u, v) in ((W + 2 * t, t, 0, H / 2 + t / 2), (W + 2 * t, t, 0, -H / 2 - t / 2), (t, H, -W / 2 - t / 2, 0), (t, H, W / 2 + t / 2, 0)):
    f.box(cx + u, Y0, cz + v, w, 0.05, h, 0)
fw, fh = W - 0.06, H - 0.06
f.rect(cx, cz, fw, fh, FY - 0.0008, 1)
sh = fh / 14
for i in range(0, 14, 2):                                   # 7 red stripes, top one first
    f.rect(cx, cz + fh / 2 - sh * (i + 0.5), fw, sh, FY - 0.0016, 2)
cw_, ch_ = fw / 2, sh * 8                                   # canton over the top 8 stripes, half the width
ccu, ccv = cx - fw / 2 + cw_ / 2, cz + fh / 2 - ch_ / 2
f.rect(ccu, ccv, cw_, ch_, FY - 0.0024, 3)
R = ch_ * 0.36; mu = ccu - cw_ * 0.16                       # crescent: outer circle minus an offset inner circle
outer = [(mu + R * math.cos(a), ccv + R * math.sin(a)) for a in [math.radians(40 + i * 280 / 24) for i in range(25)]]
r2, off = R * 0.82, R * 0.32
inner_c = (mu + off, ccv)
def ang(p): return math.atan2(p[1] - inner_c[1], p[0] - inner_c[0])
a_lo, a_hi = ang(outer[-1]), ang(outer[0])
sweep = (a_lo - a_hi) % (2 * math.pi)                       # inner arc from the lower tip round the left side to the upper tip
steps = [a_lo - sweep * k / 24 for k in range(25)]
inner = [(inner_c[0] + r2 * math.cos(a), inner_c[1] + r2 * math.sin(a)) for a in steps[1:-1]]
f.poly(outer + inner, FY - 0.0032, 4)
sr, su = R * 0.62, mu + R * 1.05                            # 14-point star
f.poly([(su + (sr if k % 2 == 0 else sr * 0.45) * math.cos(math.pi / 2 + k * math.pi / 14),
         ccv + (sr if k % 2 == 0 else sr * 0.45) * math.sin(math.pi / 2 + k * math.pi / 14)) for k in range(28)], FY - 0.0032, 4)
f.done("GateBoard_MalaysiaFlagFrame")
GEO = L.load_font("Georgia Bold.ttf") or L.load_font("Arial Bold.ttf")
RED = L.M("GateBoardLetterRed", (0.55, 0.02, 0.18), 0.5)
EDGE = L.M("GateBoardLetterEdge", (0.97, 0.96, 0.94), 0.6)
rows = [("MALAYSIA", 0.17, 0.16, 0.95), ("Border", 0.15, 0.0, 0.6), ("Check Point", 0.15, -0.165, 0.98)]
L.face_text(col, root, "GateBoard_MalaysiaLetteringEdge", Matrix.Translation((cx + 0.007, FY - 0.004, cz - 0.006)),
            [(s, sz, (0.0, z), 'CENTER', GEO, mw) for s, sz, z, mw in rows], EDGE, res=4)
L.face_text(col, root, "GateBoard_MalaysiaLettering", Matrix.Translation((cx, FY - 0.006, cz)),
            [(s, sz, (0.0, z), 'CENTER', GEO, mw) for s, sz, z, mw in rows], RED, res=4)

# ------------------------------------------------ information boards without a source: title bar, photos, print lines
TITLE = L.M("GateInfoTitleGreen", (0.04, 0.2, 0.12), 0.6)
INK = L.M("GateInfoInkGrey", (0.2, 0.2, 0.21), 0.7)
PHOTOS = [L.M("GateInfoPhotoSepia", (0.36, 0.27, 0.18), 0.5), L.M("GateInfoPhotoGrey", (0.24, 0.25, 0.25), 0.5),
          L.M("GateInfoPhotoOlive", (0.22, 0.26, 0.15), 0.5)]
for n in ("NoticeBoardL", "InfoBoardL", "InfoBoardR"):
    cx, cz, W, H, FY, _ = face(n)
    rnd = random.Random(sum(map(ord, n)))
    d, p = Flat([TITLE] + PHOTOS), Flat([INK])
    m = 0.05
    tb = min(0.13, H * 0.16)
    d.rect(cx, cz + H / 2 - m - tb / 2, W - 2 * m, tb, FY - 0.001, 0)                 # title bar (blank)
    top = cz + H / 2 - m - tb - 0.04
    two = W > 0.8
    cols = [(cx - W / 2 + m, cx - 0.02), (cx + 0.02, cx + W / 2 - m)] if two else [(cx - W / 2 + m, cx + W / 2 - m)]
    for ci, (u0, u1) in enumerate(cols):
        v = top
        if ci == (0 if not two else rnd.randrange(2)):                                   # one photo block per board
            ph = (u1 - u0) * 0.7
            d.rect((u0 + u1) / 2, v - ph / 2, u1 - u0, ph, FY - 0.0012, 1 + rnd.randrange(len(PHOTOS)))
            v -= ph + 0.035
        lines = 0
        while v > cz - H / 2 + m + 0.01:
            lines += 1
            w = (u1 - u0) * (0.62 + 0.38 * rnd.random()) if lines % 7 else (u1 - u0) * 0.4
            if lines % 9 == 0: v -= 0.02; continue                                       # paragraph gap
            p.rect(u0 + w / 2, v, w, 0.009, FY - 0.0014, 0)
            v -= 0.024
    d.done(f"GateBoard_{n}_Panels"); p.done(f"GateBoard_{n}_PrintLines")

print("gate boards done")
if "--save" in sys.argv:
    bpy.ops.wm.save_mainfile(); print("saved", bpy.data.filepath)
