"""Cloth flags for the Street View patches (Dec 2026): a painted texture atlas and wind-shaped cloth meshes.

Poly Haven has no flag models, so the designs are drawn here (simplified: colour fields, stripes, crescents and stars,
no coats of arms), which also keeps them free of licence questions. One 512 x 512 atlas holds 4 x 8 cells of 128 x 64 px:
cell order = STATES then NATIONS. The exporter keeps image-textured materials as they are; twin_build.py names the image
prop_* so optimize_glb.sh caps it at 512 px.

  atlas_material()                   -> material "FlagClothAtlas" (image packed into the .blend)
  flying_flag(part, ...)             a flag on a pole, lifted and rippled by the wind
  hanging_flag(part, ...)            a flag hanging from a line, with soft vertical folds
"""
import bpy, math
import numpy as np
from mathutils import Vector

STATES = ("johor", "kedah", "kelantan", "melaka", "negeri_sembilan", "pahang", "penang", "perak", "perlis", "sabah",
          "sarawak", "selangor", "terengganu")
NATIONS = ("malaysia", "uk", "japan", "australia", "thailand", "china", "usa", "india")
KINDS = STATES + NATIONS
CW, CH, COLS, ROWS = 128, 64, 4, 8

C = dict(red=(0.80, 0.07, 0.10), dred=(0.65, 0.05, 0.08), white=(0.96, 0.96, 0.94), yellow=(0.98, 0.80, 0.0),
         black=(0.06, 0.06, 0.06), navy=(0.0, 0.13, 0.42), blue=(0.0, 0.25, 0.62), lblue=(0.45, 0.72, 0.92),
         green=(0.0, 0.48, 0.22), saffron=(1.0, 0.6, 0.2), ice=(0.70, 0.86, 0.95))


class Canvas:
    """One flag cell; u 0..1 from the hoist (pole side) to the fly, v 0..1 from the bottom to the top."""
    def __init__(self):
        self.px = np.zeros((CH, CW, 3)); v, u = np.mgrid[0:CH, 0:CW]
        self.u = (u + 0.5) / CW; self.v = (v + 0.5) / CH
    def fill(self, c): self.px[:] = C[c]
    def paint(self, mask, c): self.px[mask] = C[c]
    def rect(self, u0, v0, u1, v1, c): self.paint((self.u >= u0) & (self.u < u1) & (self.v >= v0) & (self.v < v1), c)
    def disc(self, cu, cv, r, c): self.paint(((self.u - cu) * 2) ** 2 + (self.v - cv) ** 2 < r * r, c)   # u is 2x wider
    def crescent(self, cu, cv, r, c, off=0.28):
        a = ((self.u - cu) * 2) ** 2 + (self.v - cv) ** 2 < r * r
        b = ((self.u - cu - off * r / 2) * 2) ** 2 + (self.v - cv) ** 2 < (0.82 * r) ** 2
        self.paint(a & ~b, c)
    def star(self, cu, cv, r, c, n=5, inner=0.45):
        x = (self.u - cu) * 2; y = self.v - cv; ang = np.arctan2(y, x) - math.pi / 2; rad = np.hypot(x, y)
        k = (ang % (2 * math.pi / n)) / (2 * math.pi / n)        # 0..1 across one point
        lim = r * (inner + (1 - inner) * np.abs(1 - 2 * k)) ** 1.6
        self.paint(rad < lim, c)
    def band(self, a, b, c0, w, c):                          # a diagonal band: |a*u + b*v - c0| < w
        self.paint(np.abs(a * self.u + b * self.v - c0) < w, c)
    def ray(self, cu, cv, ang, ln, w, c):                    # a frond: a tapered stroke from (cu, cv) at angle `ang`
        x = (self.u - cu) * 2; y = self.v - cv; dx, dy = math.cos(ang), math.sin(ang)
        al = x * dx + y * dy; pe = -x * dy + y * dx
        self.paint((al > 0) & (al < ln) & (np.abs(pe) < w * (1 - 0.6 * al / ln)), c)
    def tri(self, pts, c):                                   # filled triangle in (u, v)
        (x1, y1), (x2, y2), (x3, y3) = pts; u, v = self.u, self.v
        d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        l1 = ((y2 - y3) * (u - x3) + (x3 - x2) * (v - y3)) / d; l2 = ((y3 - y1) * (u - x3) + (x1 - x3) * (v - y3)) / d
        self.paint((l1 >= 0) & (l2 >= 0) & (1 - l1 - l2 >= 0), c)


def draw(kind):
    k = Canvas()
    if kind == "johor":
        k.fill("navy"); k.rect(0, 0.5, 0.5, 1, "red"); k.crescent(0.2, 0.75, 0.17, "white"); k.star(0.33, 0.75, 0.1, "white")
    elif kind == "kedah":
        k.fill("red"); k.crescent(0.17, 0.78, 0.14, "yellow")
        ring = (((k.u - 0.17) * 2) ** 2 + (k.v - 0.74) ** 2 < 0.22 ** 2) & (((k.u - 0.17) * 2) ** 2 + (k.v - 0.74) ** 2 > 0.17 ** 2) & (k.v < 0.82)
        k.paint(ring, "green")                               # the rice-sheaf wreath, as a green ring open at the top
        k.rect(0.14, 0.6, 0.2, 0.7, "yellow")                # the shield, as a small yellow block
    elif kind == "kelantan":
        k.fill("red"); k.crescent(0.48, 0.68, 0.16, "white"); k.star(0.56, 0.7, 0.07, "white")
        k.band(1.0, 1.0, 0.92, 0.018, "white"); k.band(1.0, -1.0, 0.08, 0.018, "white")   # crossed krises
        k.rect(0.44, 0.18, 0.56, 0.24, "white")
    elif kind == "melaka":
        k.fill("white"); k.rect(0, 0.5, 1, 1, "red"); k.rect(0, 0.5, 0.5, 1, "navy")
        k.crescent(0.2, 0.75, 0.17, "yellow"); k.star(0.33, 0.75, 0.1, "yellow")
    elif kind == "negeri_sembilan":
        k.fill("yellow"); k.rect(0, 0.5, 0.33, 1, "red"); k.tri([(0, 0.5), (0.33, 0.5), (0, 1.0)], "black")
    elif kind == "pahang":
        k.fill("black"); k.rect(0, 0.5, 1, 1, "white")
    elif kind == "penang":
        k.fill("white"); k.rect(0, 0, 1 / 3, 1, "lblue"); k.rect(2 / 3, 0, 1, 1, "yellow")
        k.rect(0.493, 0.18, 0.507, 0.72, "dred")              # the pinang palm: a trunk and a green crown
        for a in range(7):
            k.ray(0.5, 0.72, math.radians(10 + a * 26.7), 0.2, 0.025, "green")
        k.disc(0.5, 0.72, 0.04, "green")
    elif kind == "perak":
        k.fill("black"); k.rect(0, 2 / 3, 1, 1, "white"); k.rect(0, 1 / 3, 1, 2 / 3, "yellow")
    elif kind == "perlis":
        k.fill("navy"); k.rect(0, 0.5, 1, 1, "yellow")
    elif kind == "sabah":
        k.fill("red"); k.rect(0, 0.2, 1, 0.45, "white"); k.rect(0, 0.45, 1, 1, "ice"); k.rect(0, 0, 0.32, 1, "blue")
        k.tri([(0.03, 0.42), (0.29, 0.42), (0.16, 0.72)], "lblue")   # Mount Kinabalu, simplified
    elif kind == "sarawak":
        k.fill("yellow"); k.band(1.0, -1.0, -0.13, 0.13, "red"); k.band(1.0, -1.0, 0.13, 0.13, "black")   # lower hoist to upper fly
        k.star(0.5, 0.5, 0.17, "yellow", n=9, inner=0.55)
    elif kind == "selangor":
        k.fill("yellow"); k.rect(0, 0.5, 0.5, 1, "red"); k.rect(0.5, 0, 1, 0.5, "red")
        k.crescent(0.2, 0.75, 0.15, "white"); k.star(0.32, 0.75, 0.09, "white")
    elif kind == "terengganu":
        k.fill("white"); k.rect(0.12, 0.2, 0.88, 0.8, "black"); k.crescent(0.48, 0.5, 0.22, "white"); k.star(0.6, 0.5, 0.11, "white")
    elif kind == "malaysia":
        k.fill("white")
        for i in range(14):
            if i % 2 == 0: k.rect(0, 1 - (i + 1) / 14, 1, 1 - i / 14, "red")
        k.rect(0, 0.5, 0.5, 1, "navy"); k.crescent(0.2, 0.75, 0.18, "yellow"); k.star(0.34, 0.75, 0.12, "yellow", n=14, inner=0.5)
    elif kind == "uk":
        k.fill("navy"); k.band(1.0, -1.0, 0.0, 0.12, "white"); k.band(1.0, 1.0, 1.0, 0.12, "white")
        k.band(1.0, -1.0, 0.0, 0.04, "red"); k.band(1.0, 1.0, 1.0, 0.04, "red")
        k.rect(0, 0.38, 1, 0.62, "white"); k.rect(0.43, 0, 0.57, 1, "white"); k.rect(0, 0.43, 1, 0.57, "red"); k.rect(0.46, 0, 0.54, 1, "red")
    elif kind == "japan":
        k.fill("white"); k.disc(0.5, 0.5, 0.3, "red")
    elif kind == "australia":
        k.fill("navy"); k.px[CH // 2:, :CW // 2] = draw("uk")[::2, ::2]          # the Union Jack in the canton
        k.star(0.25, 0.25, 0.13, "white", n=7)
        for cu, cv in ((0.75, 0.2), (0.62, 0.55), (0.75, 0.85), (0.88, 0.6)): k.star(cu, cv, 0.07, "white", n=7)
    elif kind == "thailand":
        k.fill("red"); k.rect(0, 1 / 6, 1, 5 / 6, "white"); k.rect(0, 1 / 3, 1, 2 / 3, "navy")
    elif kind == "china":
        k.fill("red"); k.star(0.17, 0.72, 0.18, "yellow")
        for cu, cv in ((0.33, 0.88), (0.4, 0.75), (0.4, 0.6), (0.33, 0.48)): k.star(cu, cv, 0.06, "yellow")
    elif kind == "usa":
        k.fill("white")
        for i in range(13):
            if i % 2 == 0: k.rect(0, 1 - (i + 1) / 13, 1, 1 - i / 13, "red")
        k.rect(0, 6 / 13, 0.4, 1, "navy")
        for i in range(5):
            for j in range(4): k.disc(0.04 + i * 0.08, 0.55 + j * 0.12, 0.025, "white")
    elif kind == "india":
        k.fill("white"); k.rect(0, 2 / 3, 1, 1, "saffron"); k.rect(0, 0, 1, 1 / 3, "green")
        r2 = ((k.u - 0.5) * 2) ** 2 + (k.v - 0.5) ** 2; k.paint((r2 < 0.14 ** 2) & (r2 > 0.11 ** 2), "navy"); k.disc(0.5, 0.5, 0.03, "navy")
    return k.px


def cell_uv(kind):
    """(u0, v0, u1, v1) of the kind's cell in the atlas, with a half-pixel inset so neighbours never bleed in."""
    i = KINDS.index(kind); c, r = i % COLS, i // COLS
    W, H = CW * COLS, CH * ROWS; e = 1.5
    return ((c * CW + e) / W, 1 - ((r + 1) * CH - e) / H, ((c + 1) * CW - e) / W, 1 - (r * CH + e) / H)


def atlas_material(name="FlagClothAtlas"):
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    img = bpy.data.images.get(name)
    if img: bpy.data.images.remove(img)
    W, H = CW * COLS, CH * ROWS
    px = np.ones((H, W, 4))
    for i, kd in enumerate(KINDS):
        c, r = i % COLS, i // COLS
        y0 = H - (r + 1) * CH                                 # Blender images start at the bottom row
        px[y0:y0 + CH, c * CW:(c + 1) * CW, :3] = draw(kd)
    img = bpy.data.images.new(name, W, H, alpha=False)
    img.pixels.foreach_set(px.astype(np.float32).ravel()); img.update(); img.pack()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.9
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Linear"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


def _sheet(part, pts, uvs, nu, nv, back=0.004):
    """Front and back faces of a (nu+1) x (nv+1) grid; the back is pushed `back` m along the normal."""
    bm = part.bm; uvl = bm.loops.layers.uv.verify()
    def grid(sign):
        vs = [[None] * (nv + 1) for _ in range(nu + 1)]
        for i in range(nu + 1):
            for j in range(nv + 1):
                p = pts[i][j]
                du = pts[min(i + 1, nu)][j] - pts[max(i - 1, 0)][j]; dv = pts[i][min(j + 1, nv)] - pts[i][max(j - 1, 0)]
                n = du.cross(dv).normalized()
                vs[i][j] = bm.verts.new(p - n * back * (sign < 0))
        for i in range(nu):
            for j in range(nv):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if sign < 0: q = q[::-1]
                f = bm.faces.new([vs[a][b] for a, b in q]); f.smooth = True
                for lp, (a, b) in zip(f.loops, q): lp[uvl].uv = uvs[a][b]
    grid(1); grid(-1)


def flying_flag(part, kind, top, w, h, wind_deg, droop_deg=28, amp=0.07, waves=1.4, phase=0.0, nu=12, nv=5):
    """Flag hoisted on a pole: `top` = top of the hoist edge (part-local), wind heading in degrees (0 = +x, ccw).
    The cloth leaves the pole along the wind, sags by `droop_deg`, and ripples across its width with growing amplitude."""
    u0, v0, u1, v1 = cell_uv(kind)
    a = math.radians(wind_deg); fwd = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-math.sin(a), math.cos(a), 0))
    d = math.radians(droop_deg); pts, uvs = [], []
    for i in range(nu + 1):
        s = i / nu; col, ucol = [], []
        for j in range(nv + 1):
            t = j / nv                                         # 0 = bottom edge, 1 = top edge
            along = s * w * math.cos(d * s)                     # the fly sags more than the hoist
            drop = s * w * math.sin(d * s) * (1.2 - 0.4 * t)
            wave = amp * s * math.sin(2 * math.pi * (waves * s - phase)) + 0.25 * amp * s * math.sin(2 * math.pi * (1.7 * s + t * 0.4 - phase))
            p = Vector(top) + fwd * along + side * wave + Vector((0, 0, -(1 - t) * h - drop))
            col.append(p); ucol.append((u0 + (u1 - u0) * s, v0 + (v1 - v0) * t))
        pts.append(col); uvs.append(ucol)
    _sheet(part, pts, uvs, nu, nv)


def hanging_flag(part, kind, top_left, w, h, along_deg, folds=2.0, depth=0.03, sway=0.04, phase=0.0, nu=8, nv=6):
    """Flag hanging from a line by its top edge: soft vertical folds, the bottom swinging a little out of the plane."""
    u0, v0, u1, v1 = cell_uv(kind)
    a = math.radians(along_deg); fwd = Vector((math.cos(a), math.sin(a), 0)); nrm = Vector((-math.sin(a), math.cos(a), 0))
    pts, uvs = [], []
    for i in range(nu + 1):
        s = i / nu; col, ucol = [], []
        for j in range(nv + 1):
            t = j / nv                                         # 0 bottom, 1 top (on the line)
            fold = depth * (1.2 - 0.7 * t) * math.sin(2 * math.pi * (folds * s + phase))
            p = Vector(top_left) + fwd * (s * w * (1 - 0.06 * (1 - t))) + nrm * (fold + sway * (1 - t) ** 2) + Vector((0, 0, -(1 - t) * h))
            col.append(p); ucol.append((u0 + (u1 - u0) * s, v0 + (v1 - v0) * t))
        pts.append(col); uvs.append(ucol)
    _sheet(part, pts, uvs, nu, nv)
