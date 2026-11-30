"""B06 entrance plaza: the soldier statue and the "MALAYA Border Check Point" sign, from screenshots P04, P04b (2013) and
P18c (2016). Replaces the plain white block figure and the blank white board with a red band.
- Statue (Statue_Pivot, faces local -y): a soldier about 1.8 m tall on a dark plinth, with an olive-grey shirt, dark olive
  trousers, a belt, black boots, a white helmet with a dark visor, a black rifle held diagonally across the chest (muzzle up
  to his left), a white card on the chest and a yellow patch on the left shoulder.
- Sign (WelcomeSign_Pivot, faces local -y): a white 1.1 x 0.7 m board with a faded Union Jack behind red
  "MALAYA / Border / Check Point" letters with a white edge, in a dark green steel frame on dark green posts.
The plaza is a hand-made file with no builder, so this edits it in place (back it up first). Re-runnable: it removes the old
block figure and band and its own Statue_* / CheckPoint_* parts before building them again.
  Blender -b --factory-startup site_structures/penang_war_museum_B03_B04_B06_entrance_plaza.blend --python plaza_statue_sign.py -- --save
then re-run assemble_sitemap.py."""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pwm_lib as L

OLD = ("StatueLegs", "StatueTorso", "StatueHead", "StatueHelmet", "StatueRifle", "WelcomeBand")
for o in [o for o in bpy.data.objects if o.name in OLD or o.name.startswith("Statue_Figure") or o.name.startswith("CheckPoint_")]:
    me = o.data; bpy.data.objects.remove(o)
    if me and me.users == 0: bpy.data.meshes.remove(me)

col = bpy.data.collections["SignsAndStatue"]
SP, WP = bpy.data.objects["Statue_Pivot"], bpy.data.objects["WelcomeSign_Pivot"]


class Mesh:
    """one object, several materials; every shape is added in the pivot's local frame."""
    def __init__(self, mats): self.bm, self.mats = bmesh.new(), mats
    def _tag(self, verts, mi, smooth=False):
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = mi; f.smooth = smooth
    def ellipsoid(self, c, r, mi, seg=14):
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=seg // 2 + 2, radius=1.0)
        for v in res["verts"]: v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))
        self._tag(res["verts"], mi, True); return res["verts"]
    def frustum(self, p0, p1, r0, r1, mi, seg=12, sx=1.0):
        """tapered tube from p0 (radius r0) to p1 (radius r1); sx flattens it front-to-back."""
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=d.length)
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        for v in res["verts"]:
            v.co = Vector((v.co.x, v.co.y * sx, v.co.z)); v.co = q @ v.co + (p0 + p1) / 2
        self._tag(res["verts"], mi, True); return res["verts"]
    def box(self, size, c, mi, rot=None):
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        for v in res["verts"]:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
            if rot: v.co = rot @ v.co
            v.co += Vector(c)
        self._tag(res["verts"], mi); return res["verts"]
    def poly(self, pts, y, mi):
        f = self.bm.faces.new([self.bm.verts.new((u, y, v)) for u, v in pts])
        f.normal_update()
        if f.normal.y > 0: f.normal_flip()
        f.material_index = mi
    def done(self, name, parent):
        me = bpy.data.meshes.new(name); self.bm.normal_update(); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        ob = bpy.data.objects.new(name, me); col.objects.link(ob); ob.parent = parent
        return ob


# ---------------------------------------------------------------- statue
SHIRT = L.M("StatueShirtOliveGrey", (0.2, 0.23, 0.17), 0.85)
TROUS = L.M("StatueTrousersOlive", (0.07, 0.08, 0.055), 0.85)
WHITE = L.M("StatueHelmetWhite", (0.86, 0.86, 0.83), 0.35)
BLACK = L.M("StatueBlack", (0.015, 0.015, 0.017), 0.45)
BELT = L.M("StatueBeltKhaki", (0.33, 0.29, 0.18), 0.8)
CARD = L.M("StatueCardWhite", (0.92, 0.92, 0.9), 0.7)
PATCH = L.M("StatuePatchYellow", (0.85, 0.66, 0.06), 0.6)
plinth = bpy.data.objects["StatuePlinth"]
for sl in plinth.material_slots: sl.material = L.M("StatuePlinthDark", (0.06, 0.06, 0.06), 0.7)   # slots may be object-linked
Z = plinth.location.z + plinth.dimensions.z / 2          # feet on the plinth top (pivot frame)
S, T, W, K, B, C, P = range(7)
m = Mesh([SHIRT, TROUS, WHITE, BLACK, BELT, CARD, PATCH])
for sx in (-1, 1):                                          # legs and boots
    x = 0.1 * sx
    m.box((0.11, 0.27, 0.12), (x, -0.035, Z + 0.06), K)
    m.frustum((x, 0, Z + 0.11), (x, 0, Z + 0.5), 0.062, 0.07, T)            # shin
    m.frustum((x, 0, Z + 0.5), (x * 0.95, 0, Z + 0.88), 0.072, 0.092, T)    # thigh
    m.ellipsoid((x, -0.005, Z + 0.5), (0.07, 0.075, 0.06), T)                # knee
m.frustum((0, 0, Z + 0.82), (0, 0, Z + 0.97), 0.17, 0.165, T, sx=0.72)      # hips
m.frustum((0, 0, Z + 0.95), (0, 0, Z + 1.0), 0.172, 0.172, B, sx=0.74)      # belt
m.box((0.07, 0.02, 0.05), (0, -0.128, Z + 0.975), K)                         # buckle
m.frustum((0, 0, Z + 0.99), (0, 0, Z + 1.43), 0.165, 0.21, S, sx=0.66)      # chest, wider at the shoulders
m.ellipsoid((0, 0, Z + 1.43), (0.2, 0.13, 0.06), S)                          # shoulder line
for sx in (-1, 1):
    m.ellipsoid((0.21 * sx, 0, Z + 1.4), (0.075, 0.08, 0.075), S)
m.ellipsoid((0.25, 0.0, Z + 1.36), (0.04, 0.06, 0.055), P)                   # yellow patch, left shoulder (+x)
# arms holding the rifle across the chest: muzzle up to his left (+x), stock at his right hip
RH, LH = Vector((-0.1, -0.2, Z + 1.06)), Vector((0.13, -0.23, Z + 1.29))
RE, LE = Vector((-0.27, -0.06, Z + 1.13)), Vector((0.27, -0.09, Z + 1.15))
for sh, el, ha in (((-0.22, 0, Z + 1.38), RE, RH), ((0.22, 0, Z + 1.38), LE, LH)):
    m.frustum(sh, el, 0.06, 0.052, S); m.ellipsoid(el, (0.052, 0.052, 0.052), S)
    m.frustum(el, ha, 0.05, 0.042, S); m.ellipsoid(ha, (0.045, 0.05, 0.04), K)   # black gloves
m.frustum((0, 0, Z + 1.45), (0, 0, Z + 1.53), 0.052, 0.05, W)               # neck (white collar of the helmet)
m.ellipsoid((0, -0.005, Z + 1.63), (0.115, 0.125, 0.13), W)                  # head / face plate
m.ellipsoid((0, 0.012, Z + 1.67), (0.135, 0.14, 0.11), W)                    # helmet dome
m.frustum((0, 0.01, Z + 1.6), (0, 0.01, Z + 1.62), 0.14, 0.145, W, sx=1.0)  # helmet rim
m.box((0.17, 0.03, 0.045), (0, -0.115, Z + 1.635), K)                        # visor slit
m.box((0.06, 0.03, 0.05), (0, -0.125, Z + 1.56), K)                          # breathing grille
# card on a cord, hanging on the chest
rc = Matrix.Rotation(math.radians(-6), 3, 'Y')
m.box((0.13, 0.008, 0.095), (0.0, -0.152, Z + 1.18), C, rc)
for sx in (-1, 1): m.frustum((0.05 * sx, -0.15, Z + 1.23), (0.07 * sx, -0.13, Z + 1.42), 0.004, 0.004, K, seg=4)
# rifle along the line stock -> muzzle, in front of the hands
a, b = Vector((-0.22, -0.25, Z + 0.98)), Vector((0.34, -0.27, Z + 1.47))
ax = (b - a).normalized(); q = Vector((1, 0, 0)).rotation_difference(ax).to_matrix()
def along(t, off=(0, 0, 0)): return a + ax * t + q @ Vector(off)
m.box((0.24, 0.04, 0.09), along(0.12, (0, 0, -0.01)), K, q)                 # stock
m.box((0.24, 0.05, 0.065), along(0.36), K, q)                                # receiver
m.box((0.05, 0.035, 0.13), along(0.38, (0, 0, -0.09)), K, q)                 # magazine
m.box((0.2, 0.045, 0.05), along(0.56), K, q)                                 # handguard
m.frustum(along(0.66), along(0.85), 0.011, 0.011, K, seg=6)                  # barrel
m.done("Statue_Figure", SP)

# ---------------------------------------------------------------- checkpoint sign
board = bpy.data.objects["WelcomeBoard"]
BW, BH = board.dimensions.x, board.dimensions.z
BZ, FY = board.location.z, board.location.y - board.dimensions.y / 2     # face centre height, front face y
GREEN = L.M("CheckPointFrameGreen", (0.05, 0.12, 0.08), 0.5)
for n in ("WelcomePost-0.5", "WelcomePost0.5"):
    for sl in bpy.data.objects[n].material_slots: sl.material = GREEN
FW, FH = 0.6, 0.6     # faded Union Jack: pale colours, as on the photo
PBLUE = L.M("CheckPointFlagBlue", (0.48, 0.56, 0.82), 0.7)
PRED = L.M("CheckPointFlagRed", (0.86, 0.50, 0.52), 0.7)
FWHT = L.M("CheckPointFlagWhite", (0.93, 0.93, 0.92), 0.7)
s = Mesh([GREEN, PBLUE, FWHT, PRED])
t = 0.06                                                    # frame bars round the board
for (w, h, x, z) in ((BW + 2 * t, t, 0, BH / 2 + t / 2), (BW + 2 * t, t, 0, -BH / 2 - t / 2),
                     (t, BH, -BW / 2 - t / 2, 0), (t, BH, BW / 2 + t / 2, 0)):
    s.box((w, 0.06, h), (x, board.location.y, BZ + z), 0)
fw, fh = BW - 0.08, BH - 0.08                               # flag field, inset from the board edge


def clip(poly, w, h):
    """clip a 2D polygon to the rectangle |u| <= w/2, |v| <= h/2 (Sutherland-Hodgman)."""
    for (ax_, sgn, lim) in ((0, 1, w / 2), (0, -1, w / 2), (1, 1, h / 2), (1, -1, h / 2)):
        out = []
        for i in range(len(poly)):
            p, q_ = poly[i - 1], poly[i]
            ip, iq = sgn * p[ax_] <= lim, sgn * q_[ax_] <= lim
            if iq:
                if not ip:
                    k = (sgn * lim - p[ax_]) / (q_[ax_] - p[ax_]); out.append((p[0] + k * (q_[0] - p[0]), p[1] + k * (q_[1] - p[1])))
                out.append(q_)
            elif ip:
                k = (sgn * lim - p[ax_]) / (q_[ax_] - p[ax_]); out.append((p[0] + k * (q_[0] - p[0]), p[1] + k * (q_[1] - p[1])))
        poly = out
    return poly


def band(p0, p1, half, shift=0.0):
    """long strip around the line p0-p1, half-width `half`, moved sideways by `shift`."""
    d = Vector(p1) - Vector(p0); n = Vector((-d.y, d.x)).normalized(); e = d.normalized() * 2
    c0, c1 = Vector(p0) - e + n * shift, Vector(p1) + e + n * shift
    return [tuple(c0 - n * half), tuple(c1 - n * half), tuple(c1 + n * half), tuple(c0 + n * half)]


def flag_layer(poly, layer, mi):
    pts = clip(poly, fw, fh)
    if len(pts) >= 3: s.poly([(u, v + BZ) for u, v in pts], FY - 0.0008 * (layer + 1), mi)


flag_layer([(-fw / 2, -fh / 2), (fw / 2, -fh / 2), (fw / 2, fh / 2), (-fw / 2, fh / 2)], 0, 1)
cw = fh / 30                                                # flag units (60 x 30 pattern stretched to the board)
D1, D2 = ((-fw / 2, -fh / 2), (fw / 2, fh / 2)), ((-fw / 2, fh / 2), (fw / 2, -fh / 2))
for d in (D1, D2): flag_layer(band(*d, 3 * cw), 1, 2)
for d, sg in ((D1, 1), (D2, -1)): flag_layer(band(*d, cw, shift=sg * cw), 2, 3)   # counterchanged red diagonals
flag_layer(band((-fw, 0), (fw, 0), 5 * cw), 3, 2); flag_layer(band((0, -fh), (0, fh), 5 * cw), 3, 2)
flag_layer(band((-fw, 0), (fw, 0), 3 * cw), 4, 3); flag_layer(band((0, -fh), (0, fh), 3 * cw), 4, 3)
s.done("CheckPoint_FlagFrame", WP)

GEO = L.load_font("Georgia Bold.ttf") or L.load_font("Arial Bold.ttf")
RED = L.M("CheckPointLetterRed", (0.45, 0.0, 0.04), 0.5)
EDGE = L.M("CheckPointLetterEdge", (0.97, 0.96, 0.94), 0.6)
rows = [("MALAYA", 0.2, 0.185, 0.74), ("Border", 0.17, 0.005, 0.56), ("Check Point", 0.17, -0.18, 0.96)]
L.face_text(col, WP, "CheckPoint_LetteringEdge", Matrix.Translation((0.007, FY - 0.006, BZ - 0.006)),
            [(t_, sz, (0.0, z), 'CENTER', GEO, mw) for t_, sz, z, mw in rows], EDGE, res=4)
L.face_text(col, WP, "CheckPoint_Lettering", Matrix.Translation((0.0, FY - 0.008, BZ)),
            [(t_, sz, (0.0, z), 'CENTER', GEO, mw) for t_, sz, z, mw in rows], RED, res=4)

print("statue and checkpoint sign built")
if "--save" in sys.argv:
    bpy.ops.wm.save_mainfile(); print("saved", bpy.data.filepath)
