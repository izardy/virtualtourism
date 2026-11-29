"""Pillbox types placed on the site map (29 Nov 2026). Used by build_structures.py.

PB3  hill_pillbox(...)         hexagonal hill pillbox as built (stand-alone reference model only)
     ruined_hill_pillbox(...) the same type as the museum shows it today, "Remains of a pill box": #1, #2 and #37
PB4  coastal_pillbox(...)      small round coastal (beach) pillbox: the four "Pill box (coast)" features

Both keep the conventions the rest of the pipeline relies on:
  <name>_Body      walls + roof (one mesh); the doorway faces local 315 deg (ground_pads.py, check 4)
  <name>_Floor     floor slab, top at z = 0.03 (interiors, checks 2 / 5 / 7)
  <name>_GunShelf  concrete gun ledge 0.2 m below the embrasure sills, top at z = 1.0 (rifle props rest on it)
  <name>_SteelDoor_Open  open steel door leaf (door keep-outs, checks 3 / 6 / 9)
Embrasures are cut radially through the wall, so each one narrows inward (a splayed loophole, wide outside).
Stand-alone copies: build_structures.py -- pillbox_types  (penang_war_museum_PB3_*.blend, PB4_*.blend).
"""
import math
import bmesh
from mathutils import Vector
from pwm_lib import Part, door_leaf, M, _wall_run

R = math.radians
DOOR_DEG = 315.0          # doorway direction (local), shared with ground_pads.py and check_sitemap.py
LEDGE_TOP = 1.0
DOOR_MAT = lambda: M("PillboxDoorOliveSteel", (0.13, 0.15, 0.09), 0.65, 0.4)   # weathered olive-drab steel          # gun-ledge top (R_pillbox in build_interiors.py lays rifles here)


def _slab(part, pts_lo, pts_hi):
    """Closed solid from two rings of points (bottom ring, top ring, same count): extruded polygon / frustum."""
    bm = part.bm
    lo = [bm.verts.new(p) for p in pts_lo]; hi = [bm.verts.new(p) for p in pts_hi]; n = len(lo)
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))


def _hexa(part, q):
    """Hexahedron from 8 points: q[0:4] bottom (ccw), q[4:8] top."""
    _slab(part, q[:4], q[4:])


def _poly(Rc, n, rot_deg, z):
    """Regular polygon with circumradius Rc; vertex k at angle rot_deg + 360 k / n."""
    return [(Rc * math.cos(R(rot_deg + 360 * k / n)), Rc * math.sin(R(rot_deg + 360 * k / n)), z) for k in range(n)]


def _poly_ring(part, n, rot_deg, r_in, r_out, z0, z1):
    """Polygonal ring (circumradii r_in..r_out) between z0 and z1, one mitred piece per side."""
    for k in range(n):
        a0, a1 = R(rot_deg + 360 * k / n), R(rot_deg + 360 * (k + 1) / n)
        pts = [(r * math.cos(a), r * math.sin(a)) for r, a in ((r_in, a0), (r_in, a1), (r_out, a1), (r_out, a0))]
        _hexa(part, [(x, y, z) for z in (z0, z1) for x, y in pts])


# ---------------------------------------------------------------- PB3: hexagonal hill pillbox
def hill_pillbox(col, parent, name, pal):
    """Hexagonal reinforced-concrete hill pillbox (Malaya Command type): 0.45 m walls, 2.0 m inside, five splayed rifle /
    Bren embrasures with concrete hoods and steel shutters, a doorway on the sixth side behind a detached blast wall,
    a stepped footing, a chamfered roof slab with a ventilator, a continuous gun ledge and an ammunition locker."""
    n, Ro, t, H = 6, 2.5, 0.45, 2.0
    side_n = [DOOR_DEG + 60 * k for k in range(6)]                 # outward normal of each side; side 0 = doorway
    ap_o = Ro * math.cos(R(30)); ap_i = ap_o - t; Ri = ap_i / math.cos(R(30))
    Lo = 2 * Ro * math.sin(R(30))                                     # outer side length (2.5 m)
    body = Part(col, name + "_Body", pal["concrete"], parent)
    for k, nd in enumerate(side_n):
        a0, a1 = R(nd - 30), R(nd + 30)                               # the side's two corners
        po = [Vector((Ro * math.cos(a), Ro * math.sin(a), 0)) for a in (a0, a1)]
        pi = [Vector((Ri * math.cos(a), Ri * math.sin(a), 0)) for a in (a0, a1)]
        ops = [(0.0, 0.85, 1.85, 0.0)] if k == 0 else [(0.0, 0.8, 0.3, 1.2)]
        for u0, u1, z0, z1 in _wall_run(Lo, ops, H):
            f0, f1 = u0 / Lo + 0.5, u1 / Lo + 0.5                    # same fraction on both faces -> radial cut (splay)
            o0, o1 = po[0].lerp(po[1], f0), po[0].lerp(po[1], f1); i0, i1 = pi[0].lerp(pi[1], f0), pi[0].lerp(pi[1], f1)
            q = [(p.x, p.y, z) for z in (z0, z1) for p in (i0, i1, o1, o0)]
            _hexa(body, q)
    # stepped footing (visible 0.12 m above ground) and the roof slab with a chamfered top
    _poly_ring(body, n, DOOR_DEG - 30, Ro - 0.02, Ro + 0.25, -0.3, 0.12)                   # footing: a ring under the walls only
    _slab(body, _poly(Ro + 0.28, n, DOOR_DEG - 30, H - 0.02), _poly(Ro + 0.28, n, DOOR_DEG - 30, H + 0.3))
    _slab(body, _poly(Ro + 0.28, n, DOOR_DEG - 30, H + 0.3), _poly(Ro - 0.05, n, DOOR_DEG - 30, H + 0.45))
    # concrete hoods over the embrasures (shed rain and splash) and a lintel band over the doorway
    for k, nd in enumerate(side_n):
        nx, ny = math.cos(R(nd)), math.sin(R(nd))
        if k == 0:
            body.box((1.3, 0.12, 0.12), (nx * (ap_o + 0.06), ny * (ap_o + 0.06), 1.94), (0, 0, R(nd + 90)))
        else:
            body.box((1.1, 0.22, 0.08), (nx * (ap_o + 0.1), ny * (ap_o + 0.1), 1.6), (0, 0, R(nd + 90)))
    body.done()

    fl = Part(col, name + "_Floor", pal["concrete_dark"], parent)
    _slab(fl, _poly(Ri + 0.02, n, DOOR_DEG - 30, -0.03), _poly(Ri + 0.02, n, DOOR_DEG - 30, 0.03))
    fl.box((0.85, 0.5, 0.06), (math.cos(R(DOOR_DEG)) * (ap_i + 0.22), math.sin(R(DOOR_DEG)) * (ap_i + 0.22), 0.0), (0, 0, R(DOOR_DEG + 90)))   # threshold
    fl.done()

    # gun ledge: one 1.3 m concrete ledge under each embrasure (five sides), on two brackets each
    sh = Part(col, name + "_GunShelf", pal["concrete"], parent)
    for nd in side_n[1:]:
        nx, ny = math.cos(R(nd)), math.sin(R(nd)); d = ap_i - 0.14
        sh.box((1.3, 0.28, 0.08), (nx * d, ny * d, LEDGE_TOP - 0.04), (0, 0, R(nd + 90)))
        tx, ty = -ny, nx
        for s in (-0.5, 0.5):
            sh.box((0.08, 0.2, 0.22), (nx * (ap_i - 0.1) + tx * s, ny * (ap_i - 0.1) + ty * s, LEDGE_TOP - 0.19), (0, 0, R(nd + 90)))
    sh.done()

    # steel embrasure shutters, propped open inward under the hood (Shutter = window dressing for the checks)
    st = Part(col, name + "_EmbrasureShutters", pal["steel"], parent)
    for nd in side_n[1:]:
        nx, ny = math.cos(R(nd)), math.sin(R(nd)); d = ap_i - 0.01 - 0.82 * 0.17      # hinged at the embrasure head, swung up
        st.box((0.66, 0.02, 0.3), (nx * d, ny * d, 1.5 + 0.57 * 0.17), (R(-55), 0, R(nd + 90)))
    st.done()

    # steel door, swung right out against the doorway wall; detached blast wall 1.2 m in front of the doorway
    nx, ny = math.cos(R(DOOR_DEG)), math.sin(R(DOOR_DEG)); tx, ty = -ny, nx
    dr = Part(col, name + "_SteelDoor_Open", DOOR_MAT(), parent)
    hinge = (nx * (ap_o + 0.04) + tx * 0.42, ny * (ap_o + 0.04) + ty * 0.42)
    door_leaf(dr, hinge, 0.8, 1.8, DOOR_DEG + 90 + 180, 165, 0.05, 0.03)
    for zz in (0.35, 1.5):                                           # hinge straps
        dr.box((0.06, 0.07, 0.12), (hinge[0], hinge[1], zz))
    dr.done()
    bw = Part(col, name + "_BlastWall", pal["concrete"], parent)
    d = ap_o + 1.35
    bw.boxz((2.0, 0.3, 1.72), (nx * d, ny * d, -0.12), (0, 0, R(DOOR_DEG + 90)))
    bw.boxz((2.1, 0.4, 0.08), (nx * d, ny * d, 1.6), (0, 0, R(DOOR_DEG + 90)))      # coping
    bw.done()

    # ammunition locker (concrete, steel doors) against the side left of the doorway, below the ledge
    nd = side_n[5]; mx, my = math.cos(R(nd)), math.sin(R(nd)); ux, uy = -my, mx
    lk = Part(col, name + "_AmmunitionLocker", pal["concrete"], parent)
    lc = (mx * (ap_i - 0.2) - ux * 0.25, my * (ap_i - 0.2) - uy * 0.25)
    lk.boxz((0.7, 0.38, 0.7), (lc[0], lc[1], 0.03), (0, 0, R(nd + 90))); lk.done()
    ld = Part(col, name + "_AmmunitionLocker_Doors", pal["steel"], parent)
    fc = (lc[0] - mx * 0.2, lc[1] - my * 0.2)
    ld.boxz((0.6, 0.02, 0.55), (fc[0], fc[1], 0.1), (0, 0, R(nd + 90)))
    ld.box((0.04, 0.03, 0.12), (fc[0] - mx * 0.01, fc[1] - my * 0.01, 0.45), (0, 0, R(nd + 90))); ld.done()

    # roof ventilator (sits on the roof) and a lamp hook in the ceiling
    vt = Part(col, name + "_RoofVentilator", pal["steel"], parent, smooth=True)
    vx, vy = math.cos(R(DOOR_DEG + 180)) * 0.9, math.sin(R(DOOR_DEG + 180)) * 0.9
    vt.cyl(0.09, 0.45, (vx, vy, H + 0.45 + 0.225)); vt.cyl(0.2, 0.06, (vx, vy, H + 0.45 + 0.5), seg=16, r2=0.05); vt.done()
    hk = Part(col, name + "_CeilingLampHook", pal["steel"], parent)
    hk.box((0.02, 0.02, 0.16), (0, 0, H - 0.09)); hk.done()
    ar = (Ro + 0.28) * math.cos(R(30)) + 0.004                       # on the roof slab's edge above the doorway
    _painted_number(col, parent, name, pal, (nx * ar, ny * ar, H + 0.14), DOOR_DEG)


# ---------------------------------------------------------------- PB3 as it is today: ruined base (#1, #2, #37)
def ruined_hill_pillbox(col, parent, name, pal):
    """PB3 as the museum shows it today ("Remains of a pill box"): the hexagonal plan and stepped footing survive, the
    walls are broken off at uneven heights (0.3-1.25 m) with rusted reinforcing bars sticking out of the breaks, the roof
    slab has fallen in pieces, rubble and leaf litter cover the floor, and a low rubble-stone wall and a small steel
    lattice mast stand beside it (survey photos). Not a room: no roof, no door, no furniture (the floor is *_RuinFloor)."""
    import random
    rng = random.Random(sum(map(ord, name)) * 7919)
    n, Ro, t = 6, 2.5, 0.45
    side_n = [DOOR_DEG + 60 * k for k in range(6)]
    ap_o = Ro * math.cos(R(30)); ap_i = ap_o - t; Ri = ap_i / math.cos(R(30)); Lo = Ro
    rust = M("RustedRebar", (0.22, 0.09, 0.04), 0.85, 0.5)
    walls = Part(col, name + "_RuinWalls", pal["concrete"], parent)
    rb = Part(col, name + "_ExposedRebar", rust, parent)
    _poly_ring(walls, n, DOOR_DEG - 30, Ro - 0.02, Ro + 0.25, -0.3, 0.12)            # the footing survives whole
    h = rng.uniform(0.5, 1.1)
    for k, nd in enumerate(side_n):
        a0, a1 = R(nd - 30), R(nd + 30)
        po = [Vector((Ro * math.cos(a), Ro * math.sin(a), 0)) for a in (a0, a1)]
        pi = [Vector((Ri * math.cos(a), Ri * math.sin(a), 0)) for a in (a0, a1)]
        segs = 6
        for g in range(segs):
            f0, f1 = g / segs, (g + 1) / segs
            if k == 0 and 0.33 < (f0 + f1) / 2 < 0.67: h = rng.uniform(0.15, 0.3); continue      # the doorway: a gap
            h = max(0.3, min(1.25, h + rng.uniform(-0.35, 0.35)))                                  # broken blocks: stepped
            if rng.random() < 0.15: h = rng.uniform(0.3, 0.5)                                     # a deep break
            h0 = h + rng.uniform(-0.08, 0.08)                                                     # tops nearly level
            if k == 0 and (abs(f1 - 0.33) < 0.01 or abs(f0 - 0.67) < 0.01): h0 = h = min(h, 0.6)   # low beside the gap
            o0, o1 = po[0].lerp(po[1], f0), po[0].lerp(po[1], f1); i0, i1 = pi[0].lerp(pi[1], f0), pi[0].lerp(pi[1], f1)
            dz = rng.uniform(0.02, 0.1)                                       # broken tops: the outer face crumbled lower
            q = [(i0.x, i0.y, 0.0), (i1.x, i1.y, 0.0), (o1.x, o1.y, 0.0), (o0.x, o0.y, 0.0),
                 (i0.x, i0.y, h0), (i1.x, i1.y, h), (o1.x, o1.y, max(0.15, h - dz)), (o0.x, o0.y, max(0.15, h0 - dz))]
            _hexa(walls, q)
            if rng.random() < 0.55:                                           # rusted bars out of the break
                m = (o0 + o1 + i0 + i1) / 4; zt = min(h0, h) - 0.08
                for b in range(rng.randint(2, 3)):
                    u = (rng.uniform(-0.3, 0.3))
                    p0 = Vector((m.x, m.y, zt)) + (o1 - o0).normalized() * u * 0.6
                    up = rng.uniform(0.2, 0.42); p1 = p0 + Vector((0, 0, up + 0.08))
                    bend = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 0.2))).normalized() * rng.uniform(0.08, 0.22)
                    rb.rod(p0, p1, 0.007, 6); rb.rod(p1, p1 + bend, 0.007, 6)
    walls.done()

    fl = Part(col, name + "_RuinFloor", pal["concrete_dark"], parent)
    _slab(fl, _poly(Ri + 0.02, n, DOOR_DEG - 30, -0.03), _poly(Ri + 0.02, n, DOOR_DEG - 30, 0.03)); fl.done()

    # the roof slab lies in pieces: one fallen inside onto the rubble, two outside on the ground
    sl = Part(col, name + "_FallenRoofSlabs", pal["concrete"], parent)
    for (ang, dist, sx, sy, th, tilt, z0) in ((DOOR_DEG + 150, 0.35, 1.25, 0.95, 0.3, 11, 0.03),
                                              (DOOR_DEG + 125, 3.15, 1.3, 0.9, 0.3, 7, 0.0),
                                              (DOOR_DEG + 175, 3.15, 1.0, 0.75, 0.28, 5, 0.0)):
        a = R(ang); cx, cy = dist * math.cos(a), dist * math.sin(a); tl = R(tilt)
        zc = z0 - 0.04 + (th / 2) * math.cos(tl) + (sy / 2) * math.sin(tl)   # lowest edge just bedded in
        sl.box((sx, sy, th), (cx, cy, zc), (tl, 0, a + R(rng.uniform(-25, 25))))
        e0 = Vector((cx, cy, zc))
        for b in range(3):                                                   # bars along the broken edge
            p = e0 + Vector((math.cos(a + R(90)), math.sin(a + R(90)), 0)) * (b - 1) * 0.3
            rb.rod(p, p + Vector((math.cos(a), math.sin(a), 0.05)) * (sy / 2 + rng.uniform(0.1, 0.25)), 0.007, 6)
    sl.done(); rb.done()

    # rubble: broken concrete inside and along the wall feet, half settled into the ground
    rr = Part(col, name + "_RubbleScatter", pal["concrete"], parent)
    for k in range(70):
        inside = k < 36
        if inside:
            r_, a = rng.uniform(0.2, Ri - 0.25), rng.uniform(0, 360)
        else:
            r_, a = rng.uniform(Ro + 0.35, Ro + 1.0), rng.uniform(DOOR_DEG + 40, DOOR_DEG + 320)
        s = rng.uniform(0.07, 0.28); x, y = r_ * math.cos(R(a)), r_ * math.sin(R(a))
        rr.box((s, s * rng.uniform(0.6, 1.2), s * rng.uniform(0.4, 0.9)), (x, y, (0.03 if inside else 0.0) + s * 0.2),
               (R(rng.uniform(-25, 25)), R(rng.uniform(-25, 25)), R(rng.uniform(0, 180))))
    rr.done()
    lt = Part(col, name + "_LeafLitter", M("DeadLeafLitter", (0.07, 0.05, 0.03), 0.95), parent)
    for k in range(9):
        a, r_ = R(rng.uniform(0, 360)), rng.uniform(0.3, 1.3)
        lt.cyl(rng.uniform(0.15, 0.35), 0.02, (r_ * math.cos(a), r_ * math.sin(a), 0.04), seg=10)
    lt.done()

    # beside it: a low rubble-stone wall and a small steel lattice mast (survey photos of #37 / #1 / #2)
    wa = R(DOOR_DEG + 75); wx, wy = 3.45 * math.cos(wa), 3.45 * math.sin(wa)     # kept inside the old footprint
    sw = Part(col, name + "_RubbleStoneWall", pal["rubble"], parent)
    sw.boxz((2.4, 0.45, 0.75), (wx, wy, -0.1), (0, 0, wa + R(90)))
    tx_, ty_ = -math.sin(wa), math.cos(wa)
    for k in range(6):                                                       # rough coping stones
        u = -1.0 + k * 0.4
        sw.box((0.36, 0.42, 0.16), (wx + tx_ * u, wy + ty_ * u, 0.7), (R(rng.uniform(-8, 8)), R(rng.uniform(-8, 8)), wa + R(90 + rng.uniform(-10, 10))))
    sw.done()
    ma = R(DOOR_DEG + 215); mx, my = 3.3 * math.cos(ma), 3.3 * math.sin(ma)
    ms = Part(col, name + "_SteelLatticeMast", pal["steel"], parent)
    legs = [Vector((mx + 0.14 * math.cos(R(90 + 120 * k)), my + 0.14 * math.sin(R(90 + 120 * k)), -0.05)) for k in range(3)]
    Hm = 3.0
    for L in legs: ms.rod(L, L + Vector((0, 0, Hm)), 0.012, 6)
    for z in [0.1 + 0.3 * j for j in range(9)]:
        for a_, b_ in ((0, 1), (1, 2), (2, 0)):
            ms.rod(legs[a_] + Vector((0, 0, z)), legs[b_] + Vector((0, 0, z + 0.3)), 0.006, 4)
    ms.cyl(0.25, 0.08, (mx, my, Hm - 0.05 + 0.04), seg=12)                   # cap plate
    ms.done()


# ---------------------------------------------------------------- PB4: round coastal pillbox
def coastal_pillbox(col, parent, name, pal):
    """Small round coastal (beach) pillbox, sized from the restored Teluk Kumbar example (about 2.5 m wide inside, a
    section of six to eight men crouched on a ledge just under the roof; The Star, 24 May 2023): 0.5 m walls, five
    hooded and shuttered loopholes (one wider Bren opening), a continuous gun ledge, a thick roof slab with a chamfered
    lip, a stepped footing, and a curved blast wall screening the doorway. Generic type: no photo of the museum's own."""
    Ro, Ri, H = 1.8, 1.3, 1.9
    emb = [(0, 22, 0.25, 1.2), (60, 22, 0.25, 1.2), (120, 32, 0.28, 1.18), (180, 22, 0.25, 1.2), (240, 22, 0.25, 1.2)]
    door = (DOOR_DEG, 34.0, 1.7, 0.0)                                  # 0.77 m clear at the inner face
    ops = sorted(emb + [door])
    body = Part(col, name + "_Body", pal["concrete"], parent)
    edges = [(c - w / 2, c + w / 2, h, s) for c, w, h, s in ops]
    for (a0, a1, h, s), (b0, _b1, _h, _s) in zip(edges, edges[1:] + [(edges[0][0] + 360, 0, 0, 0)]):
        body.ring(Ri, Ro, 0.0, H, a1, b0, seg=96)
        if s > 0: body.ring(Ri, Ro, 0.0, s, a0, a1, seg=96)
        body.ring(Ri, Ro, s + h, H, a0, a1, seg=96)
    body.ring(Ro - 0.02, Ro + 0.25, -0.3, 0.12, 0, 360, 64)            # stepped footing
    body.cyl(Ro + 0.2, 0.35, (0, 0, H + 0.155), seg=48)                # roof slab (overlaps the wall top 2 cm)
    body.cyl(Ro + 0.2, 0.12, (0, 0, H + 0.39), seg=48, r2=Ro - 0.2)    # chamfered lip
    for c, w, h, s in emb:                                             # curved hoods over the loopholes
        body.ring(Ro - 0.02, Ro + 0.18, s + h + 0.06, s + h + 0.13, c - w / 2 - 3, c + w / 2 + 3, seg=96)
    body.done()

    fl = Part(col, name + "_Floor", pal["concrete_dark"], parent)
    fl.cyl(Ri + 0.02, 0.06, (0, 0, 0.0), seg=48)
    fl.box((0.85, 0.55, 0.06), (math.cos(R(DOOR_DEG)) * (Ri + 0.25), math.sin(R(DOOR_DEG)) * (Ri + 0.25), 0.0), (0, 0, R(DOOR_DEG + 90)))
    fl.done()

    # continuous ledge round the inside (the men crouched on it to fire), broken only at the doorway
    sh = Part(col, name + "_GunShelf", pal["concrete"], parent)
    sh.ring(Ri - 0.3, Ri + 0.02, LEDGE_TOP - 0.08, LEDGE_TOP, DOOR_DEG - 360 + 26, DOOR_DEG - 26, seg=96)
    for c, *_ in emb:
        for s in (-14, 14):
            a = R(c + s); sh.box((0.2, 0.08, 0.22), ((Ri - 0.1) * math.cos(a), (Ri - 0.1) * math.sin(a), LEDGE_TOP - 0.19), (0, 0, a))
    sh.done()

    st = Part(col, name + "_EmbrasureShutters", pal["steel"], parent)
    for c, w, h, s in emb:
        a = R(c); hl = (h + 0.04) / 2; d = Ri - 0.01 - 0.82 * hl        # hinged at the loophole head, swung up into the room
        st.box((2 * Ri * math.sin(R(w / 2)) - 0.02, 0.02, h + 0.04), (d * math.cos(a), d * math.sin(a), s + h + 0.57 * hl), (R(-55), 0, a + R(90)))
    st.done()

    # steel door against the outside wall and a curved blast wall 1.1 m out
    nx, ny = math.cos(R(DOOR_DEG)), math.sin(R(DOOR_DEG)); tx, ty = -ny, nx
    dr = Part(col, name + "_SteelDoor_Open", DOOR_MAT(), parent)
    hw = Ro * math.sin(R(17)) + 0.02
    hinge = (nx * (Ro * math.cos(R(17)) + 0.05) + tx * hw, ny * (Ro * math.cos(R(17)) + 0.05) + ty * hw)
    door_leaf(dr, hinge, 0.75, 1.62, DOOR_DEG + 90 + 180, 160, 0.05, 0.03)
    for zz in (0.3, 1.35): dr.box((0.06, 0.07, 0.12), (hinge[0], hinge[1], zz))
    dr.done()
    bw = Part(col, name + "_BlastWall", pal["concrete"], parent)
    bw.ring(Ro + 1.1, Ro + 1.4, -0.12, 1.6, DOOR_DEG - 28, DOOR_DEG + 28, seg=96)
    bw.ring(Ro + 1.05, Ro + 1.45, 1.6, 1.68, DOOR_DEG - 29, DOOR_DEG + 29, seg=96)
    bw.done()

    hk = Part(col, name + "_CeilingLampHook", pal["steel"], parent)
    hk.box((0.02, 0.02, 0.16), (0.5 * math.cos(R(DOOR_DEG + 180)), 0.5 * math.sin(R(DOOR_DEG + 180)), H - 0.09)); hk.done()


def _painted_number(col, parent, name, pal, loc, face_deg):
    """Faded white stencilled post number above the doorway (painted on: 5 mm proud of the wall)."""
    import re
    from pwm_lib import text
    m = re.match(r"R(\d\d)_", name)
    if not m: return
    lab = f"No. {int(m.group(1))}"
    text(col, name + "_StencilNumber", lab, 0.14, loc, (R(90), 0, R(face_deg + 90)),
         M("StencilWhiteFaded", (0.62, 0.62, 0.58), 0.9), parent, 0.002)
