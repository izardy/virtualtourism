"""Soldier mannequins for the entrance plaza (B06 statue, the camouflage mannequin at the ticket counter).

build() makes two objects in the frame of `parent` (the figure faces the parent's -y, feet at height Z):
- the body (legs, belt, chest, arms, gloves, card, patches, rifle), one mesh with several materials;
- the head (neck, face or face plate, helmet), a separate mesh whose ORIGIN IS AT THE NECK, named `anim_...`, so that the
  app keeps it as its own glTF node (twin_build.py: objects named anim_* are not merged) and the viewer can turn it.
Used by plaza_statue_sign.py (the statue) and plaza_streetview.py (the counter mannequin). Photos: P04 and P04b (2013),
P18c (2016); the user's screenshot of P04b (Dec 2026)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix


class Mesh:
    """one object, several materials; every shape is added in the parent's local frame."""
    def __init__(self, col, mats): self.col, self.bm, self.mats = col, bmesh.new(), mats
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
    def done(self, name, parent, origin=None):
        """origin: a point in the parent frame that becomes the object's origin (the geometry stays where it is)."""
        if origin is not None:
            for v in self.bm.verts: v.co -= Vector(origin)
        me = bpy.data.meshes.new(name); self.bm.normal_update(); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        ob = bpy.data.objects.new(name, me); self.col.objects.link(ob); ob.parent = parent
        if origin is not None: ob.location = Vector(origin)
        return ob


def remove(names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            me = o.data; bpy.data.objects.remove(o)
            if me and me.users == 0: bpy.data.meshes.remove(me)


def build(col, parent, body_name, head_name, Z, mats, face="visor", patch=True, armband=False, card=True):
    """mats: shirt, trous, black, belt, card, patch, band, helm, skin. face: 'visor' (white helmet over a face plate with a
    dark visor slit and breathing grille, the B06 statue) or 'skin' (a mannequin face under a steel helmet)."""
    S, T, K, B, C, P, R = range(7)
    m = Mesh(col, [mats["shirt"], mats["trous"], mats["black"], mats["belt"], mats["card"], mats["patch"], mats["band"]])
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
    if patch: m.ellipsoid((0.25, 0.0, Z + 1.36), (0.04, 0.06, 0.055), P)         # yellow patch, left shoulder (+x)
    # arms holding the rifle across the chest: muzzle up to his left (+x), stock at his right hip
    RH, LH = Vector((-0.1, -0.2, Z + 1.06)), Vector((0.13, -0.23, Z + 1.29))
    RE, LE = Vector((-0.27, -0.06, Z + 1.13)), Vector((0.27, -0.09, Z + 1.15))
    for sh, el, ha in (((-0.22, 0, Z + 1.38), RE, RH), ((0.22, 0, Z + 1.38), LE, LH)):
        m.frustum(sh, el, 0.06, 0.052, S); m.ellipsoid(el, (0.052, 0.052, 0.052), S)
        m.frustum(el, ha, 0.05, 0.042, S); m.ellipsoid(ha, (0.045, 0.05, 0.04), K)   # black gloves
    if armband:                                                  # red armband on the left upper arm
        sh, el = Vector((0.22, 0, Z + 1.38)), LE; d = el - sh
        m.frustum(sh + d * 0.28, sh + d * 0.55, 0.064, 0.06, R)
    if card:                                                     # card on a cord, hanging on the chest
        rc = Matrix.Rotation(math.radians(-6), 3, 'Y')
        m.box((0.13, 0.008, 0.095), (0.0, -0.152, Z + 1.18), C, rc)
        for sx in (-1, 1): m.frustum((0.05 * sx, -0.15, Z + 1.23), (0.07 * sx, -0.13, Z + 1.42), 0.004, 0.004, K, seg=4)
    a, b = Vector((-0.22, -0.25, Z + 0.98)), Vector((0.34, -0.27, Z + 1.47))   # rifle, stock -> muzzle, before the hands
    ax = (b - a).normalized(); q = Vector((1, 0, 0)).rotation_difference(ax).to_matrix()
    def along(t, off=(0, 0, 0)): return a + ax * t + q @ Vector(off)
    m.box((0.24, 0.04, 0.09), along(0.12, (0, 0, -0.01)), K, q)                 # stock
    m.box((0.24, 0.05, 0.065), along(0.36), K, q)                                # receiver
    m.box((0.05, 0.035, 0.13), along(0.38, (0, 0, -0.09)), K, q)                 # magazine
    m.box((0.2, 0.045, 0.05), along(0.56), K, q)                                 # handguard
    m.frustum(along(0.66), along(0.85), 0.011, 0.011, K, seg=6)                  # barrel
    body = m.done(body_name, parent)

    W, K2, SK = range(3)
    h = Mesh(col, [mats["helm"], mats["black"], mats["skin"]])
    neck = (0, 0, Z + 1.47)
    if face == "visor":
        h.frustum((0, 0, Z + 1.45), (0, 0, Z + 1.53), 0.052, 0.05, W)               # neck (white collar of the helmet)
        h.ellipsoid((0, -0.005, Z + 1.63), (0.115, 0.125, 0.13), W)                  # head / face plate
        h.ellipsoid((0, 0.012, Z + 1.67), (0.135, 0.14, 0.11), W)                    # helmet dome
        h.frustum((0, 0.01, Z + 1.6), (0, 0.01, Z + 1.62), 0.14, 0.145, W)          # helmet rim
        h.box((0.17, 0.03, 0.045), (0, -0.115, Z + 1.635), K2)                       # visor slit
        h.box((0.06, 0.03, 0.05), (0, -0.125, Z + 1.56), K2)                         # breathing grille
    else:
        h.frustum((0, 0, Z + 1.44), (0, 0, Z + 1.54), 0.05, 0.048, SK)              # neck
        h.ellipsoid((0, -0.01, Z + 1.62), (0.098, 0.112, 0.122), SK)                 # face
        h.ellipsoid((0, -0.115, Z + 1.61), (0.018, 0.025, 0.028), SK, seg=8)         # nose
        for sx in (-1, 1): h.ellipsoid((0.1 * sx, 0, Z + 1.62), (0.018, 0.03, 0.035), SK, seg=8)   # ears
        h.ellipsoid((0, 0.005, Z + 1.69), (0.128, 0.138, 0.095), W)                  # steel helmet
        h.frustum((0, 0.005, Z + 1.655), (0, 0.005, Z + 1.67), 0.158, 0.15, W, seg=18)   # its brim
        h.box((0.13, 0.012, 0.012), (0, -0.098, Z + 1.565), K2)                      # chin strap
    head = h.done(head_name, parent, origin=neck)
    return body, head
