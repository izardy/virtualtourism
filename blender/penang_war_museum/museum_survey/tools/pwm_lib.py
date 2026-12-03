"""Shared helpers for building Penang War Museum structures in Blender (background mode).

Frame: model x = -E (west +), y = -N (south +), z up, origin O = gate front (5.281400 N, 100.288800 E).
Each structure gets a root EMPTY at its surveyed model x/y (rotation from the survey CSV), and all parts
are children of that root, so files line up when linked into the site map.
"""
import bpy, bmesh, math, csv, os
from mathutils import Vector, Matrix, Euler

SURVEY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(SURVEY, "penang_war_museum_sitemap_points.csv")


def reset_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for blocks in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.curves):
        for b in list(blocks):
            if b.users == 0:
                blocks.remove(b)


def points():
    """id -> row dict from the survey CSV (B/S/R/F rows)."""
    out = {}
    for r in csv.DictReader(open(CSV, encoding="utf-8")):
        key = r["id"] if r["id"] != "F" else "F:" + r["name"]
        k, i = key, 2
        while k in out:
            k = f"{key} #{i}"; i += 1
        out[k] = r
    return out


# ---------------------------------------------------------------- materials
def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def M(name, color, rough=0.8, metal=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    m.diffuse_color = (*color, alpha)
    return m


def NM(name, c0, c1, scale=4.0, bump=0.25, rough=0.85, stretch=(1, 1, 1), extra=None, metal=0.0):
    """Procedural noise material (object-space), works without UVs."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = _bsdf(m); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    L(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    L(mp.outputs[0], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*c0, 1); cr.color_ramp.elements[1].color = (*c1, 1)
    for pos, col in (extra or []):
        e = cr.color_ramp.elements.new(pos); e.color = (*col, 1)
    L(nz.outputs["Fac"], cr.inputs[0]); L(cr.outputs[0], b.inputs["Base Color"])
    if bump:
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        L(nz.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    m.diffuse_color = (*[(a + c) / 2 for a, c in zip(c0, c1)], 1)
    return m


def camo(name="Camouflage"):
    m = bpy.data.materials.get(name)
    if m: return m
    m = NM(name, (0.16, 0.25, 0.09), (0.05, 0.05, 0.035), 2.6, 0.0, 0.7,
           extra=[(0.42, (0.55, 0.44, 0.12)), (0.56, (0.36, 0.2, 0.07))])
    cr = next(n for n in m.node_tree.nodes if n.type == "VALTORGB")
    cr.color_ramp.interpolation = 'CONSTANT'
    for e in cr.color_ramp.elements:
        if e.position > 0.9: e.position = 0.68
    return m


def palette():
    """Material palette from survey section 5."""
    return dict(
        concrete=NM("WeatheredConcrete", (0.36, 0.35, 0.32), (0.58, 0.57, 0.53), 3.5, 0.3, 0.9,
                    extra=[(0.82, (0.24, 0.28, 0.16))]),
        concrete_dark=NM("DarkConcrete", (0.22, 0.22, 0.2), (0.4, 0.4, 0.37), 5, 0.3, 0.9),
        brick=NM("FaceBrick", (0.30, 0.12, 0.07), (0.46, 0.2, 0.11), 18, 0.4, 0.9, stretch=(1, 1, 3.5)),
        rubble=NM("GraniteRubble", (0.32, 0.31, 0.29), (0.55, 0.53, 0.5), 6, 0.9, 0.95),
        timber=NM("DarkTimber", (0.08, 0.05, 0.03), (0.2, 0.12, 0.07), 6, 0.3, 0.75, stretch=(1, 1, 5)),
        timber_light=NM("WeatheredTimber", (0.22, 0.15, 0.09), (0.42, 0.31, 0.2), 6, 0.3, 0.8, stretch=(1, 1, 5)),
        teal=NM("TealRender", (0.17, 0.33, 0.36), (0.26, 0.42, 0.46), 4, 0.15, 0.85),
        bluegrey=NM("BlueGreyRender", (0.27, 0.36, 0.40), (0.36, 0.47, 0.52), 4, 0.15, 0.85),
        blue=NM("BarrackBlue", (0.12, 0.36, 0.48), (0.2, 0.46, 0.58), 4, 0.15, 0.85),
        white=M("PaintWhite", (0.82, 0.82, 0.8), 0.6),
        green_paint=M("SageGreenPaint", (0.21, 0.32, 0.24), 0.6),
        zinc=NM("CorrugatedZinc", (0.38, 0.39, 0.4), (0.55, 0.56, 0.57), 2, 0.05, 0.45, metal=0.6),
        roof_brown=NM("RustyRoofBrown", (0.28, 0.13, 0.07), (0.42, 0.22, 0.12), 3, 0.1, 0.7, metal=0.3),
        translucent=M("TranslucentRoof", (0.85, 0.88, 0.85), 0.3, 0.0, 0.55),
        steel=M("BlackSteel", (0.03, 0.03, 0.03), 0.4, 0.8),
        grille=M("SteelGrille", (0.05, 0.06, 0.05), 0.5, 0.7),
        dark=M("DarkInterior", (0.01, 0.01, 0.01), 0.95),
        asphalt=NM("Asphalt", (0.08, 0.08, 0.08), (0.18, 0.18, 0.17), 25, 0.2, 0.95),
        paving=NM("GreyPaving", (0.33, 0.32, 0.3), (0.5, 0.49, 0.46), 6, 0.15, 0.9),
        red_kerb=M("RedPaintedConcrete", (0.45, 0.1, 0.07), 0.8),
        earth=NM("EarthLeaves", (0.12, 0.08, 0.05), (0.27, 0.19, 0.11), 5, 0.4, 1.0),
        grass=NM("Grass", (0.05, 0.13, 0.03), (0.14, 0.24, 0.06), 5, 0.3, 1.0),
        leaves=NM("Foliage", (0.03, 0.11, 0.02), (0.12, 0.27, 0.05), 3, 0.4, 0.85),
        vine=NM("VineCanopy", (0.04, 0.15, 0.03), (0.2, 0.34, 0.08), 6, 0.6, 0.8),
        attap=NM("AttapThatch", (0.25, 0.18, 0.08), (0.45, 0.35, 0.18), 12, 0.6, 1.0, stretch=(1, 1, 6)),
        sign_yellow=M("SignYellow", (0.85, 0.65, 0.05), 0.5),
        sign_red=M("SignRed", (0.6, 0.05, 0.05), 0.5),
        sign_paper=M("NoticePaper", (0.85, 0.82, 0.7), 0.8),
        photo_banner=NM("PhotoBannerBW", (0.12, 0.12, 0.12), (0.7, 0.7, 0.68), 30, 0.0, 0.7),
        brass=M("BrassLantern", (0.6, 0.42, 0.12), 0.35, 1.0),
        lamp_glow=None,
        rope=M("Rope", (0.45, 0.36, 0.22), 0.9),
        sandbag=NM("Sandbag", (0.35, 0.29, 0.18), (0.48, 0.4, 0.27), 15, 0.4, 0.95),
        shell_black=M("ShellBlack", (0.03, 0.03, 0.03), 0.4, 0.5),
        shell_red=M("ShellNoseRed", (0.55, 0.06, 0.04), 0.5),
        bamboo=NM("BambooScreen", (0.45, 0.35, 0.15), (0.62, 0.5, 0.25), 20, 0.3, 0.7, stretch=(6, 6, 1)),
        camo=camo(),
        placeholder=M("PlaceholderMassing", (0.75, 0.72, 0.66), 0.85),
        placeholder_roof=M("PlaceholderRoof", (0.45, 0.25, 0.15), 0.7),
    )


# ---------------------------------------------------------------- object helpers
def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c


try:
    from terrain import z_model as _z_model
except Exception:      # terrain data missing -> flat site
    _z_model = None


def ground_z(x, y):
    return _z_model(x, y) if _z_model else 0.0


def root(col, name, x, y, rot_deg=0.0, z=None):
    """Root empty; z defaults to the terrain height at (x, y)."""
    if z is None:
        z = ground_z(x, y)
    e = bpy.data.objects.new(name, None)
    col.objects.link(e)
    e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(rot_deg))
    e.empty_display_type = 'ARROWS'; e.empty_display_size = 1.5
    return e


class Part:
    """Accumulate primitives into ONE mesh object (local coords of `parent`)."""
    def __init__(self, col, name, mat, parent=None, smooth=False):
        self.col, self.name, self.mat, self.parent, self.smooth = col, name, mat, parent, smooth
        self.bm = bmesh.new()

    def _place(self, verts, loc, rot):
        if rot != (0, 0, 0):
            bmesh.ops.rotate(self.bm, verts=verts, cent=(0, 0, 0), matrix=Euler(rot).to_matrix())
        bmesh.ops.translate(self.bm, vec=loc, verts=verts)

    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0)):
        r = bmesh.ops.create_cube(self.bm, size=1)
        bmesh.ops.scale(self.bm, vec=size, verts=r["verts"]); self._place(r["verts"], loc, rot); return self

    def boxz(self, size, loc=(0, 0, 0), rot=(0, 0, 0)):
        """box with its base on loc.z"""
        return self.box(size, (loc[0], loc[1], loc[2] + size[2] / 2), rot)

    def cyl(self, r, h, loc=(0, 0, 0), rot=(0, 0, 0), seg=16, r2=None):
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
        self._place(res["verts"], loc, rot); return self

    def beam(self, a, b, w, h=None):
        a, b = Vector(a), Vector(b); d = b - a
        r = bmesh.ops.create_cube(self.bm, size=1)
        bmesh.ops.scale(self.bm, vec=(w, h or w, d.length), verts=r["verts"])
        bmesh.ops.rotate(self.bm, verts=r["verts"], cent=(0, 0, 0), matrix=d.to_track_quat('Z', 'Y').to_matrix())
        bmesh.ops.translate(self.bm, vec=(a + b) / 2, verts=r["verts"]); return self

    def rod(self, a, b, r, seg=8):
        a, b = Vector(a), Vector(b); d = b - a
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)
        bmesh.ops.rotate(self.bm, verts=res["verts"], cent=(0, 0, 0), matrix=d.to_track_quat('Z', 'Y').to_matrix())
        bmesh.ops.translate(self.bm, vec=(a + b) / 2, verts=res["verts"]); return self

    def prism(self, pts_xz, depth, loc=(0, 0, 0), rot=(0, 0, 0)):
        """Extrude a closed profile in the XZ plane along +Y by depth (centred)."""
        vs = [self.bm.verts.new((x, -depth / 2, z)) for x, z in pts_xz]
        f = self.bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(self.bm, geom=[f])
        new = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(self.bm, vec=(0, depth, 0), verts=new)
        allv = vs + new
        self._place(allv, loc, rot); return self

    def quad(self, pts):
        vs = [self.bm.verts.new(p) for p in pts]; self.bm.faces.new(vs); return self

    def sphere(self, r, loc=(0, 0, 0), scale=(1, 1, 1), sub=2):
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r)
        bmesh.ops.scale(self.bm, vec=scale, verts=res["verts"]); self._place(res["verts"], loc, (0, 0, 0)); return self

    def ring(self, r_in, r_out, z0, z1, a0=0.0, a1=360.0, seg=48, loc=(0, 0, 0)):
        """Annular wall segment between angles a0..a1 (deg)."""
        n = max(2, int(seg * (a1 - a0) / 360))
        ring = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            ring.append((math.cos(a), math.sin(a)))
        full = abs(a1 - a0) >= 359.9
        V = [[self.bm.verts.new((loc[0] + c * r, loc[1] + s * r, loc[2] + z)) for (c, s) in ring] for r, z in
             ((r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1))]
        for i in range(n):
            for k in range(4):
                a, b = V[k], V[(k + 1) % 4]
                self.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        if not full:
            for idx in (0, n):
                self.bm.faces.new([V[k][idx] for k in (range(4) if idx == n else reversed(range(4)))])
        return self

    def lathe(self, profile, loc=(0, 0, 0), seg=24):
        """Solid of revolution about the local z axis. profile = [(r, z), ...] from the bottom up; the first and last points
        should have r = 0 (they close the solid on the axis). Used for jars and pots (a scaled sphere reads as an egg)."""
        rings, poles = [], []
        for r, z in profile:
            if r < 1e-6: poles.append((len(rings), self.bm.verts.new((loc[0], loc[1], loc[2] + z)))); continue
            rings.append([self.bm.verts.new((loc[0] + r * math.cos(2 * math.pi * i / seg), loc[1] + r * math.sin(2 * math.pi * i / seg),
                                             loc[2] + z)) for i in range(seg)])
        for a, b in zip(rings, rings[1:]):
            for i in range(seg): self.bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
        for at, p in poles:
            rg = rings[0] if at == 0 else rings[-1]
            for i in range(seg): self.bm.faces.new((p, rg[(i + 1) % seg], rg[i]) if at == 0 else (p, rg[i], rg[(i + 1) % seg]))
        return self

    def done(self, recalc=True):
        """recalc=False keeps the winding the primitives were built with. Use it when shapes share edges after the merge
        below (stacked rings): recalc_face_normals cannot orient non-manifold geometry and flips whole steps, which the
        browser then culls (the #30 pit showed the sky through its own steps)."""
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=0.0005)
        if recalc: bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name); self.bm.to_mesh(me); self.bm.free()
        me.materials.append(self.mat)
        if self.smooth:
            for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(self.name, me); self.col.objects.link(o)
        if self.parent:
            o.parent = self.parent
        return o


def text(col, name, body, size, loc, rot, mat, parent=None, extrude=0.01, align='CENTER'):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); col.objects.link(o); cu.materials.append(mat)
    o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o


FONT_DIR = "/System/Library/Fonts/Supplemental/"


def load_font(fn):
    """A system font (e.g. "Arial Bold.ttf"); None (Blender's default font) when it is missing."""
    import os
    p = FONT_DIR + fn
    return bpy.data.fonts.load(p, check_existing=True) if os.path.exists(p) else None


def face_text(col, parent, name, frame, items, mat, depth=0.0015, res=None):
    """Readable lettering on a flat face, merged into ONE mesh (survives linking and glTF export, unlike FONT objects).
    frame: Matrix (parent space) whose origin sits on the face, x = right, z = up, -y = out of the face.
    items: (body, size, (dx, dz), align, font, max_w); a line wider than max_w (m) is squeezed to fit.
    res: curve resolution (Blender default 12); lower it for big boards of serif or Chinese text, which get heavy."""
    tmp = []
    for i, (body, size, (dx, dz), align, font, max_w) in enumerate(items):
        cu = bpy.data.curves.new(f"{name}_t{i}", "FONT"); cu.body = body; cu.size = size; cu.extrude = depth
        if res: cu.resolution_u = res
        cu.align_x = align; cu.align_y = 'CENTER'
        if font: cu.font = font
        o = bpy.data.objects.new(cu.name, cu); col.objects.link(o)
        o.matrix_basis = frame @ Matrix.Translation((dx, -depth - 0.001, dz)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        tmp.append((o, max_w))
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    bm = bmesh.new()
    for o, max_w in tmp:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        if max_w and me.vertices:
            xs = [v.co.x for v in me.vertices]; w = max(xs) - min(xs)
            if w > max_w:
                k = max_w / w
                ax = {'LEFT': min(xs), 'RIGHT': max(xs)}.get(o.data.align_x, 0.0)
                for v in me.vertices: v.co.x = ax + (v.co.x - ax) * k
        me.transform(o.matrix_basis); bm.from_mesh(me); bpy.data.meshes.remove(me)
    for o, _ in tmp:
        cu = o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    if parent: ob.parent = parent
    return ob


def wrap_words(text_, max_chars):
    lines, cur = [], ""
    for w in text_.split():
        if cur and len(cur) + 1 + len(w) > max_chars: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    return lines


def append_mesh(blend_path, mesh_name):
    with bpy.data.libraries.load(blend_path, link=False) as (s, d):
        d.meshes = [mesh_name]
    me = d.meshes[0]; me.use_fake_user = False
    return me


def instance(col, name, mesh, loc, rot_z=0.0, scale=1.0, parent=None):
    o = bpy.data.objects.new(name, mesh); col.objects.link(o)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = (0, 0, rot_z)
    o.scale = (scale, scale, scale) if not isinstance(scale, tuple) else scale
    return o


def leaf_spray(part, rnd, base, n, length=(0.35, 0.6), width=0.28, elev=(25, 70), droop=0.35):
    """A clump of leaves arching out of one point (a potted plant, a fern on a mound) instead of a faceted ball:
    each leaf is a two-sided pointed card from `base` along a random heading, rising at `elev` degrees and bending
    down towards its tip. width is relative to the leaf length."""
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi); e = math.radians(rnd.uniform(*elev)); L = rnd.uniform(*length)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        s = Vector((-math.sin(a), math.cos(a), 0)) * (L * width / 2)
        b0 = Vector(base) + d * (0.05 * L)
        mid = Vector(base) + d * (0.55 * L) + Vector((0, 0, -droop * 0.25 * L))
        tip = Vector(base) + d * L + Vector((0, 0, -droop * L))
        q = [b0, mid + s, tip, mid - s]
        part.bm.faces.new([part.bm.verts.new(p) for p in q]); part.bm.faces.new([part.bm.verts.new(p) for p in reversed(q)])
    return part


def gable_roof(part, length, width, eave_z, ridge_z, overhang=0.4, thick=0.06):
    """Two sloped roof slabs, ridge along local X."""
    L, Wd = length + 2 * overhang, width / 2 + overhang
    for s in (-1, 1):
        part.quad([(-L / 2, s * Wd, eave_z), (L / 2, s * Wd, eave_z), (L / 2, 0, ridge_z), (-L / 2, 0, ridge_z)])
        part.quad([(-L / 2, s * Wd, eave_z - thick), (-L / 2, 0, ridge_z - thick), (L / 2, 0, ridge_z - thick), (L / 2, s * Wd, eave_z - thick)])
    return part


def gable_ends(part, width, eave_z, ridge_z, x_positions, depth=0.15):
    for x in x_positions:
        part.prism([(-width / 2, eave_z), (width / 2, eave_z), (0, ridge_z)], depth, loc=(x, 0, 0), rot=(0, 0, math.radians(90)))
    return part


def finish(top_col, path, label):
    """Mark the top collection as an asset and save."""
    try:
        top_col.asset_mark(); top_col.asset_data.description = label
    except Exception as e:
        print("asset mark:", e)
    if os.path.exists(path):
        raise SystemExit(f"REFUSING to overwrite existing {path}")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("SAVED", path, len(bpy.data.objects), "objects")


def drape(objects, cut=1.0, height=None):
    """Add terrain height to every vertex (objects whose root sits at the origin, e.g. the walkway). Long faces are first
    cut every `cut` metres along x and y, so a 10 m deck segment follows the ground between its ends instead of running
    straight from corner to corner (and vanishing under every bulge of the hillside)."""
    for o in objects:
        if o.type != 'MESH': continue
        mw = o.matrix_world
        if cut:
            inv = mw.inverted(); bm = bmesh.new(); bm.from_mesh(o.data)
            ws = [mw @ v.co for v in bm.verts]
            if ws:
                for ax in (0, 1):
                    lo, hi = min(w[ax] for w in ws), max(w[ax] for w in ws)
                    k = math.floor(lo / cut) + 1
                    while k * cut < hi:
                        co = Vector((k * cut, 0, 0)) if ax == 0 else Vector((0, k * cut, 0))
                        no = Vector((1, 0, 0)) if ax == 0 else Vector((0, 1, 0))
                        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=inv @ co,
                                               plane_no=(inv.to_3x3().transposed().inverted() @ no).normalized())
                        k += 1
            bm.to_mesh(o.data); bm.free()
        hf = height or ground_z
        for v in o.data.vertices:
            w = mw @ v.co
            v.co.z += hf(w.x, w.y)


# ---------------------------------------------------------------- enterable buildings (hollow shells with real openings)
def _wall_run(length, openings, H):
    """Split a wall of `length` (centred on 0) around openings [(offset, width, height, sill)] -> [(u0, u1, z0, z1)] solid pieces.
    Openings may overlap along the wall (e.g. a door with a view slit above it): the wall is cut into spans at every opening
    edge, and each span keeps the height ranges that no opening covering it removes."""
    L2 = length / 2
    ops = [(max(-L2, off - w / 2), min(L2, off + w / 2), max(0.0, sill), min(H, sill + h)) for off, w, h, sill in openings]
    xs = sorted({-L2, L2} | {v for a, b, _, _ in ops for v in (a, b) if -L2 <= v <= L2})
    out = []
    for u0, u1 in zip(xs, xs[1:]):
        if u1 - u0 < 1e-3: continue
        holes = sorted((z0, z1) for a, b, z0, z1 in ops if a <= u0 + 1e-4 and b >= u1 - 1e-4 and z1 > z0)
        cur = 0.0
        for z0, z1 in holes:
            if z0 > cur + 1e-3: out.append((u0, u1, cur, z0))
            cur = max(cur, z1)
        if cur < H - 1e-3: out.append((u0, u1, cur, H))
    return out


def shell(col, parent, name, L, W, H, wall_mat, openings=None, t=0.2, loc=(0, 0, 0), floor_mat=None, floor_z=0.0,
          ceiling=False, inner_mat=None, foundation=0.0):
    """Hollow rectangular room you can walk into. openings = {'S': [(offset, width, height, sill)], 'N': [...], 'E': [...], 'W': [...]}
    S = -y face (front), N = +y, E = +x, W = -x; offsets run along +x (S/N) or +y (E/W). Heights/sills are above floor_z.
    Returns the wall object. A floor slab (top at floor_z + 0.02) is always added so the terrain never shows inside."""
    openings = openings or {}
    cx, cy, cz = loc
    p = Part(col, name + "_Walls", wall_mat, parent)
    Hw = H
    for side in ("S", "N"):
        yy = cy + (-1 if side == "S" else 1) * (W / 2 - t / 2)
        for u0, u1, z0, z1 in _wall_run(L, openings.get(side, []), Hw):
            p.box((u1 - u0, t, z1 - z0), (cx + (u0 + u1) / 2, yy, cz + floor_z + (z0 + z1) / 2))
    for side in ("W", "E"):
        xx = cx + (-1 if side == "W" else 1) * (L / 2 - t / 2)
        for u0, u1, z0, z1 in _wall_run(W - 2 * t, openings.get(side, []), Hw):
            p.box((t, u1 - u0, z1 - z0), (xx, cy + (u0 + u1) / 2, cz + floor_z + (z0 + z1) / 2))
    if floor_z > 0.05:   # plinth under a raised floor
        p.box((L, W, floor_z), (cx, cy, cz + floor_z / 2))
    w = p.done()
    if foundation > 0:   # concrete skirt below the walls: where the ground falls away (a lower neighbour, a slope the
        fd = Part(col, name + "_Foundation", M("FoundationConcrete", (0.45, 0.44, 0.41), 0.9), parent)   # 2 m terrain grid
        for side in (-1, 1):                                                                              # can't follow) a
            fd.box((L, t, foundation), (cx, cy + side * (W / 2 - t / 2), cz - foundation / 2))              # plinth shows,
            fd.box((t, W - 2 * t, foundation), (cx + side * (L / 2 - t / 2), cy, cz - foundation / 2))      # not a gap
        fd.done()
    f = Part(col, name + "_Floor", floor_mat or M("InteriorFloorScreed", (0.42, 0.4, 0.37), 0.8), parent)
    f.box((L - 2 * t + 0.02, W - 2 * t + 0.02, 0.06), (cx, cy, cz + floor_z - 0.01))
    for side, ops_ in openings.items():          # thresholds: floor runs through every door opening (no gap under the door)
        for o, w_, h, s in ops_:
            if s > 0.05: continue
            if side in ("S", "N"): f.box((w_, t + 0.02, 0.06), (cx + o, cy + (-1 if side == "S" else 1) * (W / 2 - t / 2), cz + floor_z - 0.01))
            else: f.box((t + 0.02, w_, 0.06), (cx + (-1 if side == "W" else 1) * (L / 2 - t / 2), cy + o, cz + floor_z - 0.01))
    f.done()
    if inner_mat is not None:          # thin painted lining inside the walls
        q = Part(col, name + "_InnerLining", inner_mat, parent)
        for side in ("S", "N"):
            yy = cy + (-1 if side == "S" else 1) * (W / 2 - t - 0.01)
            for u0, u1, z0, z1 in _wall_run(L - 2 * t, [(o, w_, h, s) for o, w_, h, s in openings.get(side, [])], Hw):
                q.box((u1 - u0, 0.02, z1 - z0), (cx + (u0 + u1) / 2, yy, cz + floor_z + (z0 + z1) / 2))
        q.done()
    if ceiling:
        c = Part(col, name + "_Ceiling", M("CeilingBoard", (0.75, 0.73, 0.68), 0.8), parent)
        c.box((L - 2 * t, W - 2 * t, 0.03), (cx, cy, cz + floor_z + H - 0.02)); c.done()
    return w


def door_leaf(part, hinge, width, height, wall_dir_deg, open_deg=80, thick=0.05, z0=0.0):
    """Door leaf hinged at `hinge` (x, y), closed position running along wall_dir_deg, swung open by open_deg."""
    a = math.radians(wall_dir_deg + open_deg)
    cx, cy = hinge[0] + math.cos(a) * width / 2, hinge[1] + math.sin(a) * width / 2
    part.box((width, thick, height), (cx, cy, z0 + height / 2), (0, 0, a))
    return part


def arch_band(part, w, wall_h, t, length, loc=(0, 0, 0), seg=20):
    """Hollow barrel vault (U-shaped section: two walls + half-round roof, open at both ends) extruded along +y."""
    ro, ri = w / 2, w / 2 - t
    outer = [(-ro, 0.0)] + [(ro * math.cos(math.pi - math.pi * i / seg), wall_h + ro * math.sin(math.pi - math.pi * i / seg)) for i in range(seg + 1)] + [(ro, 0.0)]
    inner = [(ri, 0.0)] + [(ri * math.cos(math.pi * i / seg), wall_h + ri * math.sin(math.pi * i / seg)) for i in range(seg + 1)] + [(-ri, 0.0)]
    pts = outer + inner
    # build as quads between the outer and inner arc so the section stays a clean ring (no concave n-gon)
    y0, y1 = -length / 2, length / 2
    O = outer[1:-1]; I = list(reversed(inner[1:-1]))
    bm = part.bm
    def V(x, z, y): return bm.verts.new((loc[0] + x, loc[1] + y, loc[2] + z))
    rings = []
    for (xo, zo), (xi, zi) in zip([outer[0]] + O + [outer[-1]], [(-ri, 0.0)] + I + [(ri, 0.0)]):
        rings.append((V(xo, zo, y0), V(xi, zi, y0), V(xo, zo, y1), V(xi, zi, y1)))
    for a, b in zip(rings, rings[1:]):
        bm.faces.new((a[0], b[0], b[2], a[2]))      # outer skin
        bm.faces.new((a[1], a[3], b[3], b[1]))      # inner skin
        bm.faces.new((a[0], a[1], b[1], b[0]))      # front end
        bm.faces.new((a[2], b[2], b[3], a[3]))      # back end
    for r in (rings[0], rings[-1]):                 # wall feet
        bm.faces.new((r[0], r[2], r[3], r[1]))
    return part


def end_wall(part, w, wall_h, t, y, openings=None, loc=(0, 0, 0), seg=20):
    """Arched end wall for arch_band at local y, with rectangular openings (offset, width, height[, sill]).
    Built as horizontal bands that follow the half-round outline, so an opening can rise into the arch (a 2 m door in a
    vault that springs at 1 m stays 2 m tall; the old solid tympanum cut such doors in half)."""
    r = w / 2; ops = [(o[0], o[1], o[2], o[3] if len(o) > 3 else 0.0) for o in (openings or [])]
    top = wall_h + r
    # straight part in one band, then thin bands (<= 5 cm) round the arch; each arch band takes the half-width at its TOP edge
    # (minus 1 cm), so no band corner pokes out through the vault and the steps stay hidden inside the vault's thickness
    zs = [0.0, wall_h] + [wall_h + r * k / max(seg, int(math.ceil(r / 0.05))) for k in range(1, max(seg, int(math.ceil(r / 0.05))) + 1)]
    for z, z1 in zip(zs, zs[1:]):
        if z1 - z < 1e-6: continue
        half = r if z1 <= wall_h + 1e-6 else math.sqrt(max(0.0, r * r - (z1 - wall_h) ** 2)) - 0.01
        if z1 >= top - 1e-6: half = max(half, math.sqrt(max(0.0, r * r - (z - wall_h) ** 2)) * 0.5)   # close the crown
        if half > 0.02:
            # openings intersecting this band, expressed in band-local heights
            band_ops = [(o, wd, max(0.0, min(z1, sl + h) - max(z, sl)), max(0.0, sl - z)) for o, wd, h, sl in ops if sl < z1 and sl + h > z]
            for u0, u1, a0, a1 in _wall_run(2 * half, band_ops, z1 - z):
                part.box((u1 - u0, t, a1 - a0), (loc[0] + (u0 + u1) / 2, loc[1] + y, loc[2] + z + (a0 + a1) / 2))
    return part


def EM(name, color, strength=6.0):
    """Emissive material (light bulbs, lamp glass)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    for k in ("Emission Color", "Emission"):
        if k in b.inputs: b.inputs[k].default_value = (*color, 1); break
    if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*color, 1)
    return m


def lamp(col, parent, name, loc, energy=25.0, color=(1.0, 0.82, 0.55), radius=0.08):
    """Small warm point light (tunnel bulbs) parented to a structure root."""
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); col.objects.link(o); o.parent = parent; o.location = loc
    return o


def hollow_box_object(obj, openings, t=0.2, remove=(), floor_mat=None):
    """Replace a solid, axis-aligned box object (e.g. a hand-modelled building block) with an enterable shell using the
    same material and parent. openings use shell() conventions, measured from the box centre. `remove`: names of
    painted-on door/window panels to delete."""
    par = obj.parent
    m_local = (par.matrix_world.inverted() @ obj.matrix_world) if par else obj.matrix_world.copy()
    c = m_local.translation; L, W, H = obj.dimensions
    col = obj.users_collection[0]
    mat = obj.data.materials[0] if obj.data.materials else M("Wall", (0.6, 0.6, 0.6))
    w = shell(col, par, obj.name, L, W, H, mat, openings, t=t, loc=(c.x, c.y, c.z - H / 2), floor_mat=floor_mat)
    for n in remove:
        o = bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.objects.remove(obj, do_unlink=True)
    return w
