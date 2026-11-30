"""Details confirmed by the VirtualTourism project's research (29 Nov 2026): photos in
museum_survey/reference_virtualtourism/photos (LEE 003, CC BY 4.0) and the signage read from its reference videos
(video/VIDEO_NOTES.md). Used by build_structures.py. Every sign letters only wording the sources confirm; body text that
cannot be read is drawn as grey print lines.

  sign_board(...)      free-standing board on two legs, lettered (Penang Fortress Battery, Underground Cable, Trench
                       Route, Guillotine)
  print_lines(...)     grey "printed text" lines and photo panels for boards whose body text is not known
  standing_cage(...)   tall steel-mesh standing cage with a top grille (prison-area/cell-cage-1.jpg)
  wall_chains(...)     heavy chains hanging from wall brackets, with shackles (same photo)
  scratched_graffiti(...) scratched strokes on a wall (prison-area/wall-graffiti.jpg; the real characters are not copied,
                       their meaning is unconfirmed)
  flag_line(...)       line of a hanging St George's cross flag on a rope between two poles (memorial photo)
  hatch_kiosk(...)     concrete shaft hatch: green walls, flat slab roof, steel-framed opening, low rail, MERBAHAYA /
                       DANGEROUS sign (underground-bunker/hatch-danger.jpg)
"""
import math, random
import bmesh
from mathutils import Vector, Matrix
from pwm_lib import Part, M, face_text, load_font, wrap_words

R = math.radians


def _ground_z(parent, lx, ly, default=0.0):
    try:
        import ground as _gb
        if _gb.PADS:
            w = parent.matrix_basis @ Vector((lx, ly, 0))
            return _gb.mesh_height(w.x, w.y) - parent.matrix_basis.translation.z
    except Exception as e: print("sign ground lookup failed", e)
    return default


def print_lines(part, frame, x0, x1, z_top, n, gap=0.045, h=0.014):
    """n lines of grey print (unreadable body text) on a face, left-aligned, ragged right."""
    rnd = random.Random(int(abs(x0 * 1000 + z_top * 777)))
    for i in range(n):
        w = (x1 - x0) * (0.55 + 0.45 * rnd.random()) if i < n - 1 else (x1 - x0) * 0.4
        c = frame @ Vector((x0 + w / 2, -0.003, z_top - i * gap))
        res = bmesh.ops.create_cube(part.bm, size=1)
        bmesh.ops.scale(part.bm, vec=(w, 0.002, h), verts=res["verts"])
        bmesh.ops.rotate(part.bm, verts=res["verts"], cent=(0, 0, 0), matrix=frame.to_3x3())
        bmesh.ops.translate(part.bm, vec=c, verts=res["verts"])


def _face_box(part, frame, w, h, dx, dz, depth=0.003):
    res = bmesh.ops.create_cube(part.bm, size=1)
    bmesh.ops.scale(part.bm, vec=(w, depth, h), verts=res["verts"])
    bmesh.ops.rotate(part.bm, verts=res["verts"], cent=(0, 0, 0), matrix=frame.to_3x3())
    bmesh.ops.translate(part.bm, vec=frame @ Vector((dx, -depth / 2 - 0.001, dz)), verts=res["verts"])


def sign_board(col, parent, pal, name, loc, rot_z, w, h, title, panel_mat=None, text_mat=None, body=0, photos=0,
               panel_z=0.9, title_size=None, legs=True):
    """Board on two legs (feet on the meshed ground); the lettered face looks along local -y rotated by rot_z."""
    x, y = loc
    lx_ = [(x + dx * math.cos(rot_z), y + dx * math.sin(rot_z)) for dx in (-w / 2 + 0.06, w / 2 - 0.06)]
    z0 = min(_ground_z(parent, a, b) for a, b in lx_) if legs else _ground_z(parent, x, y)   # lowest leg: none floats
    panel_mat = panel_mat or pal["white"]; text_mat = text_mat or pal["dark"]
    zc = z0 + panel_z + h / 2
    if legs:
        lg = Part(col, name + "_Legs", pal["timber"], parent)
        for dx in (-w / 2 + 0.06, w / 2 - 0.06):
            lx, ly = x + dx * math.cos(rot_z), y + dx * math.sin(rot_z)
            lg.boxz((0.07, 0.07, panel_z + h * 0.9 + 0.04), (lx - 0.055 * math.sin(rot_z), ly + 0.055 * math.cos(rot_z), z0 - 0.04))
        lg.done()
    pn = Part(col, name + "_Panel", panel_mat, parent); pn.box((w, 0.04, h), (x, y, zc), (0, 0, rot_z)); pn.done()
    frame = Matrix.Translation((x, y, zc)) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Translation((0, -0.02, 0))
    bold = load_font("Arial Bold.ttf")
    ts = title_size or min(0.09, h * 0.16)
    lines = wrap_words(title.upper(), max(8, int((w - 0.08) / (ts * 0.68))))
    top = h / 2 - 0.05 - ts * 0.5
    items = [(ln, ts, (0, top - i * ts * 1.25), 'CENTER', bold, w - 0.08) for i, ln in enumerate(lines)]
    face_text(col, parent, name + "_Text", frame, items, text_mat)
    zb = top - len(lines) * ts * 1.25 - 0.03
    if body or photos:
        pr = Part(col, name + "_PrintLines", M("PrintedTextGrey", (0.35, 0.35, 0.35), 0.8), parent)
        ph = Part(col, name + "_Photos", M("PrintedPhotoSepia", (0.36, 0.31, 0.24), 0.8), parent) if photos else None
        xl = -w / 2 + 0.06
        if photos:
            pw = (w - 0.12 - 0.04 * (photos - 1)) / photos
            for k in range(photos): _face_box(ph, frame, pw, 0.16, xl + pw / 2 + k * (pw + 0.04), zb - 0.09)
            zb -= 0.21
        if body: print_lines(pr, frame, xl, w / 2 - 0.06, zb - 0.01, body)
        pr.done()
        if ph: ph.done()
    return frame


def standing_cage(col, parent, name, cx, cy, z=0.0, w=0.85, d=0.85, H=2.3):
    st = M("CageSteelWeathered", (0.42, 0.42, 0.4), 0.55, 0.7)
    p = Part(col, name + "_StandingCage", st, parent)
    for sx in (-1, 1):
        for sy in (-1, 1): p.boxz((0.05, 0.05, H), (cx + sx * w / 2, cy + sy * d / 2, z))
    for zz in (z + 0.05, z + 0.9, z + 1.6, z + H):
        for sy in (-1, 1): p.box((w, 0.04, 0.04), (cx, cy + sy * d / 2, zz))
        for sx in (-1, 1): p.box((0.04, d, 0.04), (cx + sx * w / 2, cy, zz))
    n = int(w / 0.08)
    for k in range(1, n):                                           # vertical mesh bars on all four sides
        u = -w / 2 + k * w / n
        for sy in (-1, 1): p.box((0.008, 0.008, H), (cx + u, cy + sy * d / 2, z + H / 2))
        for sx in (-1, 1): p.box((0.008, 0.008, H), (cx + sx * w / 2, cy + u, z + H / 2))
    for k in range(1, int(H / 0.12)):                               # horizontal mesh wires
        zz = z + k * 0.12
        for sy in (-1, 1): p.box((w, 0.006, 0.006), (cx, cy + sy * d / 2, zz))
        for sx in (-1, 1): p.box((0.006, d, 0.006), (cx + sx * w / 2, cy, zz))
    for k in range(8): p.box((0.02, d, 0.03), (cx - w / 2 + (k + 0.5) * w / 8, cy, z + H + 0.03))   # top grille
    p.box((w + 0.3, 0.12, 0.08), (cx, cy - d / 2 - 0.1, z + 0.04)); p.box((w + 0.3, 0.12, 0.08), (cx, cy + d / 2 + 0.1, z + 0.04))  # skids
    p.done()


def wall_chains(col, parent, name, anchors, wall_y, z_top=2.3, z_bot=0.35):
    """Heavy chains hanging down a wall from brackets at (x, z_top), with an open shackle at the bottom.
    The wall face is at y = wall_y; the chains hang 4 cm in front of it (towards -y)."""
    import memorial
    ch = Part(col, name + "_WallChains", M("RustyChainIron", (0.22, 0.17, 0.13), 0.7, 0.6), parent, smooth=True)
    br = Part(col, name + "_ChainBrackets", M("RustyChainIron", (0.22, 0.17, 0.13), 0.7, 0.6), parent)
    for x in anchors:
        y = wall_y - 0.05
        br.box((0.12, 0.08, 0.2), (x, wall_y - 0.04, z_top + 0.05))
        memorial._chain(ch, (x, y, z_top), (x + 0.05, y, z_bot + 0.1), 0.0, pitch=0.07)
        ch.rod((x - 0.06, y, z_bot + 0.05), (x + 0.12, y, z_bot + 0.05), 0.012)
        ch.rod((x - 0.06, y, z_bot + 0.05), (x - 0.06, y, z_bot - 0.05), 0.012); ch.rod((x + 0.12, y, z_bot + 0.05), (x + 0.12, y, z_bot - 0.05), 0.012)
    ch.done(); br.done()


def scratched_graffiti(col, parent, name, frame, width, height, n_glyphs=12, seed=7):
    """Scratched strokes on a wall face (frame: origin on the face, x right, z up, -y out), grouped like hand-cut
    characters. Not the real characters: their wording and meaning are unconfirmed."""
    rnd = random.Random(seed)
    p = Part(col, name + "_ScratchedGraffiti", M("ScratchedPlasterGrey", (0.3, 0.29, 0.27), 0.95), parent)
    cols = max(1, int(width / 0.32))
    for g in range(n_glyphs):
        gx = -width / 2 + 0.16 + (g % cols) * (width - 0.32) / max(1, cols - 1)
        gz = height / 2 - 0.2 - (g // cols) * 0.4 + rnd.uniform(-0.05, 0.05)
        s = rnd.uniform(0.22, 0.3)
        for _ in range(rnd.randint(4, 8)):
            if rnd.random() < 0.5:   # mostly horizontal / vertical strokes with a slant, like cut characters
                a = Vector((rnd.uniform(-0.5, 0.5) * s, 0, rnd.uniform(-0.5, 0.5) * s)); b = a + Vector((rnd.uniform(0.3, 0.9) * s, 0, rnd.uniform(-0.15, 0.15) * s))
            else:
                a = Vector((rnd.uniform(-0.5, 0.5) * s, 0, rnd.uniform(0.0, 0.5) * s)); b = a + Vector((rnd.uniform(-0.3, 0.3) * s, 0, -rnd.uniform(0.4, 0.9) * s))
            off = Vector((gx, -0.004, gz))
            p.rod(frame @ (a + off), frame @ (b + off), 0.004, 4)
    p.done()


def flag_line(col, parent, name, p0, p1, H=4.0, sag=0.35, flags=((0.4, "stgeorge"),)):
    """Two slim poles with a rope between them at height H; flags hang from the rope at fractions t along it."""
    p0, p1 = Vector(p0), Vector(p1)
    po = Part(col, name + "_FlagPoles", M("WeatheredPolePale", (0.55, 0.5, 0.42), 0.85), parent)
    for q in (p0, p1): po.cyl(0.05, H + 0.2, (q.x, q.y, q.z + (H + 0.2) / 2 - 0.1), seg=10)
    po.done()
    rp = Part(col, name + "_Rope", M("RopeDark", (0.12, 0.11, 0.1), 0.9), parent)
    a, b = p0 + Vector((0, 0, H)), p1 + Vector((0, 0, H))
    pts = [a.lerp(b, i / 20) - Vector((0, 0, sag * 4 * (i / 20) * (1 - i / 20))) for i in range(21)]
    for u, v in zip(pts, pts[1:]): rp.rod(u, v, 0.008, 5)
    rp.done()
    wh = Part(col, name + "_FlagCloth_White", M("FlagClothOffWhite", (0.86, 0.84, 0.78), 0.9), parent)
    rd = Part(col, name + "_FlagCloth_RedCross", M("FlagClothRed", (0.72, 0.14, 0.14), 0.9), parent)
    d = (b - a); d.z = 0; d.normalize(); n = Vector((-d.y, d.x, 0))
    for t, kind in flags:
        top = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        fw, fh = 1.1, 0.75
        # hung by one corner and the rope: a sagging, slightly twisted sheet (two triangles fan)
        c0 = top - d * fw * 0.5; c1 = top + d * fw * 0.5 - Vector((0, 0, 0.15))
        c2 = c1 - Vector((0, 0, fh)) + n * 0.1; c3 = c0 - Vector((0, 0, fh * 0.85)) - n * 0.08
        for off, sgn in ((0.0, 1),):
            wh.quad([c0, c1, c2, c3]); wh.quad([c3, c2, c1, c0])
        def lerp4(u, v):   # bilinear point on the cloth
            return (c0.lerp(c1, u)).lerp(c3.lerp(c2, u), v) + n * -0.006
        for (u0, u1, v0, v1) in ((0.42, 0.58, 0.0, 1.0), (0.0, 1.0, 0.4, 0.6)):   # St George's cross
            q = [lerp4(u0, v0), lerp4(u1, v0), lerp4(u1, v1), lerp4(u0, v1)]
            rd.quad(q); rd.quad([v_ + n * 0.012 for v_ in reversed(q)])
    wh.done(); rd.done()


def hatch_kiosk(col, parent, pal, name, cx, cy, z, rot_z=0.0):
    """Concrete hatch over a shaft (photo hatch-danger.jpg): green-painted walls 1.7 x 1.2 x 0.95 m, a flat slab roof with
    a deep overhang, the front open in a rusty steel frame, a low steel rail, and the red MERBAHAYA / DANGEROUS sign."""
    Rz = Matrix.Rotation(rot_z, 4, 'Z'); T = Matrix.Translation((cx, cy, z)); F = T @ Rz
    def L(x, y, zz): return F @ Vector((x, y, zz))
    green = M("HatchGreenPaint", (0.33, 0.43, 0.33), 0.85)
    w = Part(col, name + "_Walls", green, parent)
    W, D, H = 1.7, 1.2, 0.95
    for (sx, sy, lx, ly) in ((0, D / 2 - 0.08, W, 0.16), (-W / 2 + 0.08, 0, 0.16, D), (W / 2 - 0.08, 0, 0.16, D),
                             (-W / 2 + 0.28, -D / 2 + 0.08, 0.4, 0.16), (W / 2 - 0.28, -D / 2 + 0.08, 0.4, 0.16)):
        w.box((lx, ly, H), tuple(L(sx, sy, H / 2)), (0, 0, rot_z))
    w.done()
    rf = Part(col, name + "_RoofSlab", pal["concrete"], parent); rf.box((2.2, 1.7, 0.16), tuple(L(0, 0.0, H + 0.08)), (0, 0, rot_z)); rf.done()
    bs = Part(col, name + "_Plinth", pal["concrete"], parent); bs.box((2.3, 1.8, 0.12), tuple(L(0, 0, -0.04)), (0, 0, rot_z)); bs.done()
    fr = Part(col, name + "_SteelFrame", M("RustySteelFrame", (0.3, 0.17, 0.1), 0.7, 0.5), parent)
    for sx in (-0.47, 0.47): fr.box((0.07, 0.07, H - 0.05), tuple(L(sx, -D / 2 + 0.04, (H - 0.05) / 2)), (0, 0, rot_z))
    fr.box((1.0, 0.07, 0.07), tuple(L(0, -D / 2 + 0.04, 0.06)), (0, 0, rot_z))
    for sx in (-0.47, 0.47): fr.box((0.06, 0.03, 0.12), tuple(L(sx, -D / 2 + 0.0, 0.55)), (0, 0, rot_z))   # hinges
    fr.done()
    dk = Part(col, name + "_ShaftDark", pal["dark"], parent); dk.box((0.9, 0.8, 0.02), tuple(L(0, 0.0, 0.01)), (0, 0, rot_z)); dk.done()
    rl = Part(col, name + "_LowRail", pal["steel"], parent)
    for sx in (-1.0, 1.0): rl.rod(tuple(L(sx, -0.95, 0.0)), tuple(L(sx, -0.95, 0.3)), 0.015)
    rl.rod(tuple(L(-1.0, -0.95, 0.3)), tuple(L(1.0, -0.95, 0.3)), 0.012); rl.done()
    sg = Part(col, name + "_Sign_Merbahaya", pal["sign_red"], parent)
    sg.box((0.42, 0.02, 0.17), tuple(L(-0.6, -D / 2 - 0.005, 0.7)), (0, 0, rot_z)); sg.done()
    fz = F @ Matrix.Translation((-0.6, -D / 2 - 0.015, 0.7))
    bold = load_font("Arial Bold.ttf")
    face_text(col, parent, name + "_SignText_Merbahaya", fz,
              [("MERBAHAYA", 0.06, (0, 0.03), 'CENTER', bold, 0.38), ("DANGEROUS", 0.042, (0, -0.045), 'CENTER', bold, 0.38)], pal["white"])
