"""Small shared dressing pieces drawn from the Street View captures (Dec 2026 comparison), used by build_structures.py and the
patch scripts for the hand-made gate and plaza files (gate_streetview.py, plaza_streetview.py).
Everything is drawn from shapes: no museum artwork or third-party image is copied.
frame (all helpers): a Matrix in the parent's space whose origin sits on the face, x = right, z = up, -y = out of the face."""
import bpy, math, random
from mathutils import Vector, Matrix
from pwm_lib import Part, M, NM, palette, face_text, load_font


def _face_rect(prt, frame, bw, bh, cx, cz, d):
    prt.bm.verts.ensure_lookup_table()
    k0 = len(prt.bm.verts)
    for (a_, b_) in ((-bw / 2, -bh / 2), (bw / 2, -bh / 2), (bw / 2, bh / 2), (-bw / 2, bh / 2)):
        prt.bm.verts.new(frame @ Vector((cx + a_, -d, cz + b_)))
    prt.bm.verts.ensure_lookup_table()
    prt.bm.faces.new([prt.bm.verts[k0 + i] for i in range(4)])


def _face_disc(prt, frame, r, cx, cz, d, seg=20):
    vs = [prt.bm.verts.new(frame @ Vector((cx + r * math.cos(2 * math.pi * i / seg), -d, cz + r * math.sin(2 * math.pi * i / seg))))
          for i in range(seg)]
    prt.bm.faces.new(vs)


def site_map_panel(col, parent, name, frame, w, h):
    """A painted 'WAR MUSEUM RELICS' site map on a board face (P02, P02b, P09, P11b): teal ground, the title band, green land
    with the sea along one edge, white paths and numbered red points. Drawn from shapes, not copied from the museum's board
    (its artwork is not licensed)."""
    pal = palette()
    fb = lambda prt, bw, bh, cx, cz, d: _face_rect(prt, frame, bw, bh, cx, cz, d)
    bg = Part(col, name + "_MapGround", M("MapTeal", (0.05, 0.32, 0.36), 0.6), parent); fb(bg, w, h, 0, 0, 0.002); bg.done()
    sea = Part(col, name + "_MapSea", M("MapSeaBlue", (0.15, 0.45, 0.75), 0.6), parent); fb(sea, w * 0.94, h * 0.18, 0, -h * 0.37, 0.004); sea.done()
    land = Part(col, name + "_MapLand", M("MapLandGreen", (0.2, 0.42, 0.12), 0.7), parent)
    for k, (cx, cz, bw, bh) in enumerate(((-0.25, -0.05, 0.42, 0.5), (0.2, -0.02, 0.5, 0.46), (0.0, 0.12, 0.8, 0.2))):
        fb(land, w * bw, h * bh, w * cx, h * cz, 0.006)
    land.done()
    ttl = Part(col, name + "_MapTitleBand", pal["sign_yellow"], parent); fb(ttl, w * 0.94, h * 0.13, 0, h * 0.4, 0.006); ttl.done()
    face_text(col, parent, name + "_MapTitle", frame @ Matrix.Translation((0, -0.008, h * 0.4)),
              [("WAR MUSEUM RELICS", h * 0.07, (0, 0), 'CENTER', load_font("Arial Bold.ttf"), w * 0.9)], pal["dark"], res=4)
    pth = Part(col, name + "_MapPaths", pal["white"], parent)
    rnd = random.Random(len(name))
    pts_ = [(-0.4 + 0.1 * i, -0.2 + 0.25 * math.sin(i * 0.9)) for i in range(9)]
    for (x0, z0), (x1, z1) in zip(pts_, pts_[1:]):
        L_ = math.hypot(x1 - x0, z1 - z0) * w; a_ = math.atan2((z1 - z0) * h, (x1 - x0) * w)
        prt = pth; prt.bm.verts.ensure_lookup_table(); k0 = len(prt.bm.verts)
        cx, cz = (x0 + x1) / 2 * w, (z0 + z1) / 2 * h
        for (u_, v_) in ((-L_ / 2, -0.008), (L_ / 2, -0.008), (L_ / 2, 0.008), (-L_ / 2, 0.008)):
            prt.bm.verts.new(frame @ Vector((cx + u_ * math.cos(a_) - v_ * math.sin(a_), -0.008, cz + u_ * math.sin(a_) + v_ * math.cos(a_))))
        prt.bm.verts.ensure_lookup_table(); prt.bm.faces.new([prt.bm.verts[k0 + i] for i in range(4)])
    pth.done()
    dots = Part(col, name + "_MapPoints", pal["sign_red"], parent)
    for i in range(18):
        fb(dots, 0.035 * w / 1.8, 0.035 * w / 1.8, w * rnd.uniform(-0.42, 0.42), h * rnd.uniform(-0.22, 0.28), 0.01)
    dots.done()


# simplified national flags (main colours only): the gate's flag row (P02, P02b) shows these nations
FLAG_KINDS = ("malaysia", "uk", "japan", "australia", "thailand", "china", "usa", "india")


def flag_faces(parts, frame, w, h, kind, d=0.003):
    """Paint one flag on a face. parts: dict colour -> Part (red, white, blue, yellow, green, orange)."""
    R, Wt, B, Y, G, O = (parts[k] for k in ("red", "white", "blue", "yellow", "green", "orange"))
    fr = lambda p, bw, bh, cx, cz, dd=d: _face_rect(p, frame, bw, bh, cx, cz, dd)
    if kind == "malaysia":
        for i in range(7): fr(R if i % 2 == 0 else Wt, w, h / 7, 0, -h / 2 + h / 14 + i * h / 7)
        fr(B, w / 2, h * 4 / 7, -w / 4, h / 2 - h * 2 / 7, d * 2); _face_disc(Y, frame, h * 0.13, -w / 4, h / 2 - h * 2 / 7, d * 3)
    elif kind == "uk":
        fr(B, w, h, 0, 0); fr(Wt, w, h * 0.3, 0, 0, d * 2); fr(Wt, w * 0.17, h, 0, 0, d * 2)
        fr(R, w, h * 0.16, 0, 0, d * 3); fr(R, w * 0.09, h, 0, 0, d * 3)
    elif kind == "japan":
        fr(Wt, w, h, 0, 0); _face_disc(R, frame, h * 0.3, 0, 0, d * 2)
    elif kind == "australia":
        fr(B, w, h, 0, 0); fr(R, w * 0.5, h * 0.08, -w / 4, h / 4, d * 2); fr(R, w * 0.04, h * 0.5, -w / 4, h / 4, d * 2)
        for (sx, sz) in ((0.25, 0.25), (0.35, 0.0), (0.18, -0.1), (0.27, -0.33), (-0.25, -0.25)):
            _face_disc(Wt, frame, h * 0.05, w * sx, h * sz, d * 2, 8)
    elif kind == "thailand":
        for i, (c, f) in enumerate(((R, 1), (Wt, 1), (B, 2), (Wt, 1), (R, 1))):
            z0 = -h / 2 + h * sum((1, 1, 2, 1, 1)[:i]) / 6; fr(c, w, h * f / 6, 0, z0 + h * f / 12)
    elif kind == "china":
        fr(R, w, h, 0, 0); _face_disc(Y, frame, h * 0.12, -w * 0.33, h * 0.25, d * 2, 5)
        for (sx, sz) in ((-0.17, 0.4), (-0.12, 0.28), (-0.12, 0.13), (-0.17, 0.02)): _face_disc(Y, frame, h * 0.04, w * sx, h * sz, d * 2, 5)
    elif kind == "usa":
        for i in range(13): fr(R if i % 2 == 0 else Wt, w, h / 13, 0, -h / 2 + h / 26 + i * h / 13)
        fr(B, w * 0.4, h * 7 / 13, -w * 0.3, h / 2 - h * 7 / 26, d * 2)
    elif kind == "india":
        fr(O, w, h / 3, 0, h / 3); fr(Wt, w, h / 3, 0, 0); fr(G, w, h / 3, 0, -h / 3); _face_disc(B, frame, h * 0.1, 0, 0, d * 2)


def flag_parts(col, parent, name):
    cols = dict(red=(0.6, 0.05, 0.05), white=(0.85, 0.85, 0.82), blue=(0.05, 0.1, 0.4), yellow=(0.85, 0.65, 0.05),
                green=(0.05, 0.35, 0.1), orange=(0.9, 0.45, 0.1))
    return {k: Part(col, f"{name}_{k.capitalize()}", M("FlagCloth" + k.capitalize(), c, 0.9), parent) for k, c in cols.items()}


def done_parts(parts):
    for p in parts.values():
        if p.bm.faces: p.done(recalc=False)
        else: p.bm.free()


def poster(col, parent, name, frame, w, h, title, bar=(0.6, 0.05, 0.05), ground=(0.04, 0.04, 0.04), photos=2):
    """A printed poster / notice: dark ground, a coloured title bar with the title, photo blocks, grey print lines."""
    pal = palette()
    bg = Part(col, name + "_Ground", M("Poster_" + name, ground, 0.7), parent); _face_rect(bg, frame, w, h, 0, 0, 0.002); bg.done()
    tb = Part(col, name + "_TitleBar", M("PosterBar_%02x%02x%02x" % tuple(int(c * 255) for c in bar), bar, 0.7), parent)
    _face_rect(tb, frame, w * 0.92, h * 0.16, 0, h * 0.36, 0.004); tb.done()
    face_text(col, parent, name + "_Title", frame @ Matrix.Translation((0, -0.006, h * 0.36)),
              [(title, h * 0.08, (0, 0), 'CENTER', load_font("Arial Bold.ttf"), w * 0.86)], pal["white"], res=4)
    ph = Part(col, name + "_Photos", M("PrintedPhotoSepia", (0.36, 0.31, 0.24), 0.8), parent)
    for i in range(photos): _face_rect(ph, frame, w * 0.8 / photos, h * 0.3, -w * 0.4 + w * 0.8 / photos * (i + 0.5), h * 0.08, 0.004)
    ph.done()
    pl = Part(col, name + "_Print", M("PrintedTextGrey", (0.35, 0.35, 0.35), 0.8), parent)
    for i in range(6): _face_rect(pl, frame, w * 0.8, h * 0.015, 0, -h * 0.15 - i * h * 0.05, 0.004)
    pl.done()
