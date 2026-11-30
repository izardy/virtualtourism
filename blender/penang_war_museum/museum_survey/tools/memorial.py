"""War memorial "To Our Glorious Dead" (29 Nov 2026). Used by build_structures.py sketch_relics().

Built from the photos in the virtual tour project (virtualtourism/reference/photos/memorial-zone: Penang War Museum 012,
LEE 003, CC BY 4.0, and a user-supplied web photo of the plaque). Sponsored by the Penang War Veterans Association,
completed 2003 (WARMAP); the plaque itself shows no date. Not on the sketch map: placed where the tour places it
(beside the path between the guillotine #34 and the open-air theatre #05, its back to the slope up to the theatre).

  <name>_Paving          concrete paving in front and round the sides, top at z = 0.06
  <name>_Steps           two-step concrete platform behind it (tops 0.24, 0.42)
  <name>_Plinth          granite-chip concrete block the plaque stands on
  <name>_Plaque          polished black granite slab 1.3 x 0.78 m, landscape, front face at local -y
  <name>_PlaqueLettering gilt serif capitals (one mesh converted from text): title, six conflicts "- years",
                         italic LEST WE FORGET, two engraved hibiscus flowers in the bottom corners
  <name>_PlaqueBlankStrip worn grey strip under LEST WE FORGET (a removed plate, as in the photo)
  <name>_ChainPosts      7 stainless bollards with ball tops: 4 across the front, 2 more down each side
  <name>_GuardChain      interlocking oval links hanging between the posts, open at the back
  <name>_FlagPoles/_Rope/_FlagCloth_*  rope between two poles behind it with a hanging St George's cross flag
  <name>_RubbleKerb      low mossy rubble-stone kerb on the right (the green-handrail stair beyond is not modelled)
No _Floor / _Body: the memorial is an open-air exhibit, not a room.
"""
import math, os
import bpy, bmesh
from mathutils import Vector
from pwm_lib import Part, M, NM, text

R = math.radians
FONT_DIR = "/System/Library/Fonts/Supplemental/"
LINES = [("WORLD WAR I", "1914 - 1918"), ("WORLD WAR II", "1939 - 1945"),
         ("SIAM-BURMA DEATH RAILWAY", "1942 - 1945"), ("MALAYAN EMERGENCY", "1948 - 1960"),
         ("INDONESIAN CONFRONTATION", "1963 - 1966"), ("RE-INSURGENCY PERIOD", "1968 - 1990")]
PAVE, STEP1, STEP2, PLINTH_H = 0.06, 0.24, 0.42, 0.3
PY = 1.1                                   # plaque centre (local y); front face at PY - 0.04


def _font(fn):
    p = FONT_DIR + fn
    return bpy.data.fonts.load(p, check_existing=True) if os.path.exists(p) else None


def _gilt():
    m = bpy.data.materials.get("MemorialGiltLettering")
    if m: return m
    m = M("MemorialGiltLettering", (0.9, 0.66, 0.2), 0.3, 0.9)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (1.0, 0.78, 0.35, 1)
    b.inputs["Emission Strength"].default_value = 0.6          # stays legible in deep shade / night views
    return m


def _link(part, c, d, roll, L=0.07, W=0.04, r=0.006, nu=12, nv=6):
    """One oval chain link centred at c, long axis d, rotated `roll` about d."""
    d = d.normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-4: side = Vector((1, 0, 0))
    side.normalize(); up = side.cross(d)
    s = side * math.cos(roll) + up * math.sin(roll)
    n = d.cross(s)
    a, b = L / 2 - r, W / 2 - r
    rings = []
    for i in range(nu):
        t = 2 * math.pi * i / nu
        p = d * (a * math.cos(t)) + s * (b * math.sin(t))
        tg = (d * (-a * math.sin(t)) + s * (b * math.cos(t))).normalized()
        out = tg.cross(n).normalized()
        rings.append([part.bm.verts.new(c + p + out * (r * math.cos(u)) + n * (r * math.sin(u)))
                      for u in (2 * math.pi * k / nv for k in range(nv))])
    for i in range(nu):
        A, B = rings[i], rings[(i + 1) % nu]
        for k in range(nv):
            part.bm.faces.new((A[k], A[(k + 1) % nv], B[(k + 1) % nv], B[k]))


def _chain(part, p0, p1, sag, pitch=0.05):
    p0, p1 = Vector(p0), Vector(p1)
    n = max(8, int((p1 - p0).length / pitch * 1.6))
    pts = [p0.lerp(p1, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    acc, out = 0.0, [pts[0]]                                   # resample at equal arc length
    for a, b in zip(pts, pts[1:]):
        seg = (b - a).length; s = 0.0
        while acc + (seg - s) >= pitch:
            s += pitch - acc; acc = 0.0
            out.append(a.lerp(b, s / seg))
        acc += seg - s
    for k, (a, b) in enumerate(zip(out, out[1:])):
        _link(part, (a + b) / 2, b - a, 0.0 if k % 2 == 0 else math.pi / 2)


def _outline(part, pts, y, r=0.0016):
    for a, b in zip(pts, pts[1:] + pts[:1]):
        part.rod((a[0], y, a[1]), (b[0], y, b[1]), r, 4)


def _hibiscus(part, cx, cz, s, y, flip=1):
    """Engraved hibiscus: five rounded petal outlines, a long stamen with dots, two leaves (plaque plane x-z)."""
    for k in range(5):
        a = R(90 + 72 * k + 10 * flip)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(16):                                    # petal: wide rounded tip, narrow base
            t = 2 * math.pi * i / 16
            u, v = 0.5 * s * (1 + math.cos(t)), 0.42 * s * math.sin(t) * (0.3 + 0.7 * (1 + math.cos(t)) / 2)
            pts.append((cx + u * ca - v * sa, cz + u * sa + v * ca))
        _outline(part, pts, y)
    tip = (cx + 0.85 * s * flip, cz + 0.55 * s)
    part.rod((cx, y, cz), (tip[0], y, tip[1]), 0.0018, 4)
    for k in range(3): part.sphere(0.0045, (tip[0] - 0.06 * s * k * flip, y, tip[1] - 0.02 * s * k), sub=1)
    for k, (ang, ln) in enumerate(((-150, 0.8), (-110, 0.7))):  # leaves below the flower
        a = R(ang if flip > 0 else 180 - ang); ca, sa = math.cos(a), math.sin(a)
        bx, bz = cx + 0.35 * s * ca, cz + 0.35 * s * sa
        pts = []
        for i in range(12):
            t = 2 * math.pi * i / 12
            u, v = 0.5 * ln * s * (1 + math.cos(t)), 0.16 * s * math.sin(t)
            pts.append((bx + u * ca - v * sa, bz + u * sa + v * ca))
        _outline(part, pts, y)
        part.rod((bx, y, bz), (bx + ln * s * ca, y, bz + ln * s * sa), 0.0012, 4)


def _lettering(col, parent, name, mat, items, extra):
    """items: (body, size, (x, z), align, font). Text on the plaque face, converted and merged into one mesh."""
    yf = PY - 0.04 - 0.002
    tmp = []
    for i, (body, size, (x, z), align, font) in enumerate(items):
        o = text(col, f"{name}_tmp{i}", body, size, (x, yf, z), (R(90), 0, 0), mat, parent, 0.0015, align)
        if font: o.data.font = font
        tmp.append(o)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    bm = bmesh.new()
    for o in tmp:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_basis)                           # into the parent's (root's) space
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    for o in tmp:
        cu = o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    extra.bm.to_mesh(tmpme := bpy.data.meshes.new("_hib")); extra.bm.free(); bm.from_mesh(tmpme); bpy.data.meshes.remove(tmpme)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.parent = parent
    return o


def memorial(top, rt, nm, pal):
    conc = pal["concrete"]
    p = Part(top, nm + "_Paving", conc, rt); p.box((4.6, 4.4, 0.3), (0, 0.1, PAVE - 0.15)); p.done()
    s = Part(top, nm + "_Steps", conc, rt)
    s.boxz((3.0, 1.9, STEP1 - PAVE), (0, 0.85, PAVE))
    s.boxz((2.3, 1.2, STEP2 - STEP1), (0, 1.15, STEP1))
    s.done()
    chip = NM("MemorialGraniteChipConcrete", (0.42, 0.41, 0.38), (0.66, 0.64, 0.6), 55.0, 0.08, 0.85)
    b = Part(top, nm + "_Plinth", chip, rt); b.boxz((1.6, 0.55, PLINTH_H), (0, PY, STEP2)); b.done()
    z0 = STEP2 + PLINTH_H                                       # plaque base
    g = Part(top, nm + "_Plaque", M("MemorialBlackGranite", (0.012, 0.012, 0.014), 0.12), rt)
    g.boxz((1.3, 0.08, 0.78), (0, PY, z0)); g.done()
    yf = PY - 0.04
    bs = Part(top, nm + "_PlaqueBlankStrip", M("MemorialWornStrip", (0.17, 0.165, 0.155), 0.85), rt)
    bs.box((0.56, 0.004, 0.04), (0, yf - 0.001, z0 + 0.075)); bs.done()
    gm = _gilt()
    serif_b, serif_bi = _font("Times New Roman Bold.ttf"), _font("Times New Roman Bold Italic.ttf")
    items = [("TO OUR GLORIOUS DEAD", 0.092, (0, z0 + 0.68), 'CENTER', serif_b)]
    for i, (lab, yrs) in enumerate(LINES):
        z = z0 + 0.575 - i * 0.07
        items += [(lab, 0.047, (-0.6, z), 'LEFT', serif_b), ("-", 0.047, (0.27, z), 'CENTER', serif_b),
                  (yrs, 0.047, (0.61, z), 'RIGHT', serif_b)]
    items.append(("LEST WE FORGET", 0.04, (0, z0 + 0.135), 'CENTER', serif_bi))
    hib = Part(top, "_tmp_hib", gm, rt)
    _hibiscus(hib, -0.5, z0 + 0.11, 0.085, yf - 0.002, 1)
    _hibiscus(hib, 0.5, z0 + 0.11, 0.085, yf - 0.002, -1)
    _lettering(top, rt, nm + "_PlaqueLettering", gm, items, hib)
    # chain guard: U round the front and sides, open at the back (the slope and the stair)
    steel = M("MemorialStainlessPost", (0.75, 0.75, 0.77), 0.2, 1.0)
    H = 0.9
    posts = [(-1.95, 1.25), (-1.95, 0.0), (-1.95, -1.6), (-0.65, -1.6), (0.65, -1.6), (1.95, -1.6), (1.95, 0.0), (1.95, 1.25)]
    pp = Part(top, nm + "_ChainPosts", steel, rt, smooth=True)
    for x, y in posts:
        pp.cyl(0.06, 0.02, (x, y, PAVE + 0.01), seg=16)
        pp.cyl(0.035, H, (x, y, PAVE + H / 2), seg=16)
        pp.sphere(0.045, (x, y, PAVE + H + 0.015))
    pp.done()
    ch = Part(top, nm + "_GuardChain", M("MemorialChainSteel", (0.62, 0.63, 0.65), 0.3, 1.0), rt, smooth=True)
    hz = PAVE + H - 0.1
    for (x0, y0), (x1, y1) in zip(posts, posts[1:]):
        a, b_ = Vector((x0, y0, hz)), Vector((x1, y1, hz))
        dv = (b_ - a).normalized() * 0.045
        _chain(ch, a + dv, b_ - dv, 0.22)
    ch.done()
    # behind it (photo): a rope between two poles with a hanging St George's cross flag, and a low mossy rubble-stone
    # kerb on the right, where the stair with the green handrail climbs the bank (the stair itself is not modelled:
    # the twin's terrain has no bank here)
    import relic_details
    relic_details.flag_line(top, rt, nm, (-2.5, 2.7, 0.0), (2.6, 2.45, 0.0), H=3.8, sag=0.4, flags=((0.42, "stgeorge"),))
    kb = Part(top, nm + "_RubbleKerb", NM("MossyRubbleStone", (0.22, 0.24, 0.18), (0.45, 0.44, 0.38), 9.0, 0.35, 0.95), rt)
    kb.boxz((0.35, 4.2, 0.38), (2.55 + 0.25, 0.1, -0.05)); kb.done()
