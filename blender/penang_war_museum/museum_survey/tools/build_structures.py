"""Build Penang War Museum structures from the survey (run in background Blender).

    blender -b --factory-startup --python build_structures.py -- <target> [<out_dir>]

targets: gun_emplacement, watchtower, bunker, amenities, walkway, courtyard, barrack_blue, satellite, sketch_relics, pillbox_types
"""
import bpy, math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwm_lib import *  # noqa
from pwm_lib import _wall_run
from terrain import z_model
import pillboxes
import memorial
import relic_details as rd
from sv_props import site_map_panel, flag_parts, flag_faces, done_parts, poster, FLAG_KINDS

args = sys.argv[sys.argv.index("--") + 1:]
TARGET = args[0]
OUT = args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "site_structures")
BAKED = args[2] if len(args) > 2 else ""
os.makedirs(OUT, exist_ok=True)
random.seed(7)
reset_scene()
P = points()
pal = palette()
R = math.radians


def loc_of(pid):
    r = P[pid]
    return float(r["model_x"]), float(r["model_y"]), float(r["rot_deg_ccw"] or 0)


def info_board(col, parent, name, loc, rot_z, w=0.8, h=0.6, mat=None, z0=0.0):
    """Board on two legs; loc z = panel bottom above the legs' foot, z0 = height of the foot (the ground it stands on)."""
    p = Part(col, name, pal["timber"], parent)
    x, y, z = loc
    for dx in (-w / 2 - 0.05, w / 2 + 0.05):
        p.boxz((0.08, 0.08, z + h), (x + dx * math.cos(rot_z), y + dx * math.sin(rot_z), z0))
    p.done()
    q = Part(col, name + "_Panel", mat or pal["sign_yellow"], parent)
    q.box((w, 0.04, h), (x, y, z0 + z + h / 2), (0, 0, rot_z)); q.done()


# =============================================================== B17 gun emplacement
def gun_emplacement():
    """B17 as the 2017 Photo Sphere shows it (P17-P17d, taken from the south rim, beside the trench mouth) and as the survey
    describes it (section 3, B17): the sunken trench and the grilled ready-use shelters lie on the REAR (south) side; the
    magazine block with the red lattice window, the cracked retaining wall, the steps and the timber lookout hut lie to the
    west-north-west; to the east the parapet looks onto bare rock, a lamp post and the forest. Until 3 Dec 2026 the trench
    and shelters faced east and the hut south-east. Local frame: +x west, +y south (twin frame, rot 0)."""
    top = collection("PWM_B17_GunEmplacement")
    x, y, rot = loc_of("B17")
    rt = root(top, "B17_GunEmplacement_Root", x, y, rot)
    C = pal["concrete"]
    GAP_C = 90.0                                         # trench mouth: local angle of south (+y)
    def L_(a, r): return (r * math.cos(R(a)), r * math.sin(R(a)))
    # apron: square concrete mass (top z=0, bottom -1.5) with the circular gun pit (r 4.25) and the trench gap
    apron = Part(top, "B17_Apron_Concrete", C, rt)
    bm = apron.bm; rin, half, z0, z1 = 4.25, (10.0, 8.0), -1.5, 0.0
    gap = (GAP_C - 11.0, GAP_C + 11.0)
    angs = sorted(set([i * 360 / 96 for i in range(96)] + [math.degrees(math.atan2(sy * half[1], sx * half[0])) % 360 for sx in (-1, 1) for sy in (-1, 1)] + list(gap)))
    angs = [a for a in angs if not (gap[0] < a < gap[1])]
    i0 = angs.index(gap[1]); angs = angs[i0:] + angs[:i0]          # start right after the gap, end at its start
    def outer(a):
        c, s_ = math.cos(R(a)), math.sin(R(a))
        t = min(half[0] / abs(c) if abs(c) > 1e-6 else 1e9, half[1] / abs(s_) if abs(s_) > 1e-6 else 1e9)
        return (c * t, s_ * t)
    IT = [bm.verts.new((rin * math.cos(R(a)), rin * math.sin(R(a)), z1)) for a in angs]
    OT = [bm.verts.new((*outer(a), z1)) for a in angs]
    IB = [bm.verts.new((rin * math.cos(R(a)), rin * math.sin(R(a)), z0)) for a in angs]
    OB = [bm.verts.new((*outer(a), z0)) for a in angs]
    for k in range(len(angs) - 1):
        bm.faces.new((IT[k], IT[k + 1], OT[k + 1], OT[k])); bm.faces.new((OB[k], OB[k + 1], IB[k + 1], IB[k]))
        bm.faces.new((IB[k], IB[k + 1], IT[k + 1], IT[k])); bm.faces.new((OT[k], OT[k + 1], OB[k + 1], OB[k]))
    for k in (0, len(angs) - 1):
        bm.faces.new((IT[k], OT[k], OB[k], IB[k]))
    apron.box((1.2, 5.75, 1.5), (-1.4, 7.125, -0.75))     # east trench wall (the shelters form the west side)
    ap = apron.done()
    # parapet (about 310 deg, open to the trench) with a thick rounded coping (P17: a rounded, stained lip)
    par = Part(top, "B17_Parapet", C, rt, smooth=True)
    par.ring(4.25, 4.85, 0.0, 0.85, GAP_C + 25, GAP_C + 335, seg=96)
    par.ring(4.3, 4.8, 0.85, 0.95, GAP_C + 25, GAP_C + 335, seg=96)
    par.ring(4.38, 4.72, 0.95, 1.02, GAP_C + 25, GAP_C + 335, seg=96)
    par.done()
    # pit floor, pivot plinth, racer ring, holdfast bolts
    fl = Part(top, "B17_PitFloor", pal["concrete_dark"], rt); fl.cyl(4.25, 0.05, (0, 0, -1.125), seg=64); fl.done()
    pv = Part(top, "B17_PivotPlinth", C, rt, smooth=True); pv.cyl(1.2, 0.4, (0, 0, -0.9), seg=48); pv.done()
    st = Part(top, "B17_RacerRing_HoldfastBolts", pal["steel"], rt)
    st.ring(1.95, 2.1, -1.1, -1.03, 0, 360, seg=72)
    for i in range(24):
        a = 2 * math.pi * i / 24
        st.cyl(0.04, 0.14, (1.02 * math.cos(a), 1.02 * math.sin(a), -0.63), seg=8)
    st.done()
    cap = Part(top, "B17_CentralPivotCap", M("RustRed", (0.35, 0.12, 0.06), 0.6, 0.3), rt); cap.cyl(0.28, 0.22, (0, 0, -0.6)); cap.done()
    # ammunition recesses in the pit wall + steel grilles (none in the trench mouth, none behind the plate)
    rec = Part(top, "B17_AmmoRecesses_dark", pal["dark"], rt)
    gr = Part(top, "B17_AmmoRecess_Grilles", pal["grille"], rt)
    for ang in (20, 145, 240, 285, 330):
        a = R(ang); cx, cy = 4.2 * math.cos(a), 4.2 * math.sin(a)
        rec.box((0.35, 0.9, 0.8), (cx, cy, -0.55), (0, 0, a))
        for k in range(5):
            off = -0.36 + k * 0.18
            gr.box((0.03, 0.025, 0.8), (cx - 0.19 * math.cos(a) - off * math.sin(a), cy - 0.19 * math.sin(a) + off * math.cos(a), -0.55), (0, 0, a))
        gr.box((0.03, 0.9, 0.03), (cx - 0.19 * math.cos(a), cy - 0.19 * math.sin(a), -0.2), (0, 0, a))
    rec.done(); gr.done()
    # rear (south) sunken trench + the row of grilled ready-use shelters along its west side under a planted earth roof (P17c)
    tr = Part(top, "B17_RearTrench_Floor", pal["concrete_dark"], rt); tr.box((1.7, 5.9, 0.05), (0, 7.1, -1.125)); tr.done()
    mag = Part(top, "B17_ReadyMagazine_Block", C, rt)
    mag.box((3.2, 6.4, 2.6), (2.4, 7.4, 0.15))
    mag.done()
    mo = Part(top, "B17_ReadyMagazine_Openings", pal["dark"], rt)
    mg = Part(top, "B17_ReadyMagazine_Grilles", pal["grille"], rt)
    for yy in (5.4, 7.4, 9.4):
        mo.box((0.1, 1.0, 1.3), (0.78, yy, -0.45))
        for k in range(6):
            mg.box((0.03, 0.025, 1.3), (0.72, yy - 0.42 + k * 0.17, -0.45))
    mo.done(); mg.done()
    mound = Part(top, "B17_EarthCover", pal["earth"], rt, smooth=True); mound.sphere(1, (2.6, 7.4, 1.35), (2.0, 3.6, 0.75)); mound.done()
    pl_ = Part(top, "B17_EarthCover_Planting", pal["leaves"], rt, smooth=True)       # ferns and shrubs on the shelter roof
    _r = random.Random(117)                              # fern-like clumps of arching leaves (were faceted balls, Dec 2026)
    for k, (dx, dy) in enumerate(((1.8, 5.2), (3.2, 6.3), (2.2, 7.6), (3.4, 8.8), (2.0, 9.6), (2.9, 4.6))):
        zt_ = 1.35 + 0.75 * math.sqrt(max(0.0, 1 - ((dx - 2.6) / 2.0) ** 2 - ((dy - 7.4) / 3.6) ** 2)) - 0.04   # on the mound
        leaf_spray(pl_, _r, (dx, dy, zt_), 26 + 4 * (k % 3), length=(0.45, 0.8), width=0.22, elev=(15, 60), droop=0.4)
    pl_.done(recalc=False)
    # west-north-west group (P17d): steps up from the apron, the terrace with its cracked retaining wall and railing and the
    # 2026 lean-to; built in the old frame and turned as one piece so the steps start beside the parapet
    GRP = R(-112.0)
    stp = Part(top, "B17_Steps", C, rt)
    for i in range(6):                                   # start outside the parapet ring (r 4.85), climb to the terrace edge
        stp.boxz((1.4, 0.25, 0.3 * (i + 1)), (-2.3, 5.1 + i * 0.25, 0))
    ter = Part(top, "B17_UpperTerrace", C, rt); ter.boxz((15, 6, 1.8), (-8.5, 9.5, 0))
    rw = Part(top, "B17_RetainingWall_Cracked", C, rt); rw.boxz((10, 0.5, 2.6), (-11, 6.6, 0))
    rail = Part(top, "B17_TerraceRailing", M("RailingGreen", (0.05, 0.22, 0.1), 0.5, 0.4), rt)     # P17d: green-painted iron
    for i in range(9):
        rail.rod((-15 + i * 1.1, 6.6, 1.8), (-15 + i * 1.1, 6.6, 2.8), 0.025)
    rail.rod((-15, 6.6, 2.8), (-6.2, 6.6, 2.8), 0.025)
    lt = Part(top, "B17_2026_TerraceLeanToShed", pal["timber"], rt)
    for dx in (-15.2, -12.6):
        for dy in (7.2, 11.8): lt.boxz((0.12, 0.12, 2.6 if dy > 9 else 2.2), (dx, dy, 1.8))
    lr = Part(top, "B17_2026_LeanToRoof", pal["zinc"], rt); lr.quad([(-15.6, 6.8, 4.0), (-12.2, 6.8, 4.0), (-12.2, 12.2, 4.5), (-15.6, 12.2, 4.5)])
    from mathutils import Matrix as _Mx
    for prt in (stp, ter, rw, rail, lt, lr):
        bmesh.ops.rotate(prt.bm, verts=prt.bm.verts, cent=(0, 0, 0), matrix=_Mx.Rotation(GRP, 3, 'Z'))
        prt.done()
    # magazine block with the red lattice window and the tall cracked back wall, 8 m to the WNW (P17, P17d)
    lbx, lby = L_(-30.0, 8.0); lrot = R(-30.0)
    lb = Part(top, "B17_LatticeMagazine_Block", C, rt)
    lb.boxz((2.6, 3.2, 2.5), (lbx, lby, -0.05), (0, 0, lrot))
    bw = (lbx + 1.9 * math.cos(lrot), lby + 1.9 * math.sin(lrot))
    lb.boxz((0.4, 5.5, 3.6), (bw[0], bw[1], -0.05), (0, 0, lrot))      # tall back wall
    lb.done()
    lw = Part(top, "B17_LatticeMagazine_WindowBars", M("LatticeRed", (0.45, 0.07, 0.05), 0.6), rt)
    fx, fy = lbx - 1.31 * math.cos(lrot), lby - 1.31 * math.sin(lrot)  # the face towards the pit
    tx_, ty_ = -math.sin(lrot), math.cos(lrot)
    for k in range(7):
        o_ = -0.36 + k * 0.12
        lw.box((0.03, 0.03, 0.9), (fx + tx_ * o_, fy + ty_ * o_, 1.3), (0, 0, lrot))
        lw.box((0.03, 0.75, 0.03), (fx, fy, 0.9 + k * 0.13), (0, 0, lrot))
    lw.done()
    lwd = Part(top, "B17_LatticeMagazine_WindowDark", pal["dark"], rt); lwd.box((0.02, 0.75, 0.9), (fx + 0.02 * math.cos(lrot), fy + 0.02 * math.sin(lrot), 1.3), (0, 0, lrot)); lwd.done()
    # timber lookout hut up the slope in the trees, 11 m to the west (P17d), standing on the ground (no terrace under it)
    hx, hy = L_(-10.0, 11.0)
    from terrain import z_model as _zm
    hz = _zm(x + hx, y + hy) - rt.location.z
    hut = Part(top, "B17_LookoutHut_Frame", pal["timber"], rt)
    for dx in (-1.4, 1.4):
        for dy in (-1.4, 1.4):
            hut.boxz((0.15, 0.15, 2.4 + 0.6), (hx + dx, hy + dy, hz - 0.6))
    hut.box((3.0, 3.0, 0.08), (hx, hy, hz + 0.04)); hut.box((3.0, 0.06, 1.0), (hx, hy - 1.4, hz + 0.5)); hut.box((0.06, 3.0, 1.0), (hx + 1.5, hy, hz + 0.5))
    hut.done()
    hr = Part(top, "B17_LookoutHut_Roof", pal["roof_brown"], rt)
    gable_roof(hr, 3.0, 3.0, 2.4, 3.4, 0.35)
    for o_ in hr.bm.verts: o_.co.x += hx; o_.co.y += hy; o_.co.z += hz
    hr.done()
    # inert artillery shell on the parapet beside the Photo Sphere camera (bottom of P17 and P17d), just west of the trench
    sx_, sy_ = L_(GAP_C - 28.0, 4.55)
    sh = Part(top, "B17_DisplayShell_Body", pal["shell_black"], rt, smooth=True); sh.cyl(0.17, 0.8, (sx_, sy_, 1.42)); sh.done()
    sn = Part(top, "B17_DisplayShell_Nose", pal["shell_red"], rt, smooth=True); sn.cyl(0.17, 0.4, (sx_, sy_, 2.02), r2=0.03); sn.done()
    # yellow interpretation plate on the INNER pit wall, east side (P17b)
    pa = 195.0; px_, py_ = L_(pa, 4.22)
    pl = Part(top, "B17_InterpretationPlate", pal["sign_yellow"], rt); pl.box((0.6, 0.04, 0.45), (px_, py_, -0.35), (0, 0, R(pa + 90))); pl.done()
    face_text(top, rt, "B17_InterpretationPlate_Text",          # the museum's name for it (survey section 10)
              Matrix.Translation((px_, py_, -0.35)) @ Matrix.Rotation(R(pa - 90), 4, 'Z') @ Matrix.Translation((0, -0.025, 0)),
              [("THE", 0.07, (0, 0.1), 'CENTER', load_font("Arial Bold.ttf"), 0.52),
               ("PENANG", 0.1, (0, -0.02), 'CENTER', load_font("Arial Bold.ttf"), 0.52),
               ("BATTERY", 0.1, (0, -0.15), 'CENTER', load_font("Arial Bold.ttf"), 0.52)], pal["dark"], res=4)
    # lamp post with a brass lantern on the rock east of the parapet (P17b)
    lx_, ly_ = L_(185.0, 6.2)
    lp = Part(top, "B17_LampPost", pal["steel"], rt); lp.cyl(0.07, 3.2, (lx_, ly_, 1.6), seg=10); lp.cyl(0.16, 0.12, (lx_, ly_, 0.06), seg=12); lp.done()
    ll = Part(top, "B17_LampPost_Lantern", pal["brass"], rt, smooth=True); ll.cyl(0.13, 0.36, (lx_, ly_, 3.38), seg=10); ll.cyl(0.18, 0.05, (lx_, ly_, 3.58), seg=12); ll.done()
    # 2026 state (Google Maps photo G001): ring railing round the pivot, blue gas cylinders on the west rim
    rr = Part(top, "B17_2026_PivotRingRailing", pal["steel"], rt)
    for i in range(16):
        a = 2 * math.pi * i / 16; rr.rod((1.7 * math.cos(a), 1.7 * math.sin(a), -1.1), (1.7 * math.cos(a), 1.7 * math.sin(a), -0.35), 0.025)
    rr.ring(1.66, 1.74, -0.38, -0.32, 0, 360, 48); rr.ring(1.66, 1.74, -0.75, -0.7, 0, 360, 48); rr.done()
    gc = Part(top, "B17_2026_BlueGasCylinders_Display", M("CylinderBlue", (0.1, 0.25, 0.55), 0.4, 0.3), rt, smooth=True)
    for k, a in enumerate((8, 14)):
        gc.cyl(0.16, 1.1, (4.55 * math.cos(R(a)), 4.55 * math.sin(R(a)), 1.57), seg=16)
    gc.done()
    interp_board(top, rt, "B17_PenangBattery", (6.0, -6.5, 0), 25, "Canon firing bay")
    rd.sign_board(top, rt, pal, "B17_Sign_PenangFortressBattery", (3.9, -6.6), 0.0, 1.3, 0.55, "Penang Fortress Battery",
                  panel_mat=M("SignBoardGreen", (0.08, 0.2, 0.12), 0.6), text_mat=pal["white"], panel_z=1.0, title_size=0.11)   # videos sample4, sample6
    finish(top, os.path.join(OUT, "penang_war_museum_B17_gun_emplacement.blend"), "B17 The Penang Battery - coastal gun emplacement (survey-based, 2026 state)")


# =============================================================== B05 watchtower
def watchtower():
    top = collection("PWM_B05_Watchtower")
    x, y, rot = loc_of("B05")
    rt = root(top, "B05_Watchtower_Root", x, y, rot, z=z_model(-2.0, 18.0))   # stands on the entrance plaza (plaza level, not the slope below)
    base = Part(top, "B05_BrickPlinth", pal["brick"], rt); base.boxz((3.8, 3.8, 0.4), (0, 0, 0)); base.done()
    T = Part(top, "B05_TimberFrame", pal["timber"], rt)
    for dx in (-1.4, 1.4):
        for dy in (-1.4, 1.4):
            T.boxz((0.25, 0.25, 7.8), (dx, dy, 0.4))
    for z in (2.4, 4.4, 6.4):        # ring beams + deck at each level
        for s in (-1, 1):
            T.box((3.05, 0.15, 0.2), (0, s * 1.4, z)); T.box((0.15, 3.05, 0.2), (s * 1.4, 0, z))
        T.box((2.8, 1.2, 0.06), (0, 0.8, z + 0.12))       # floor deck behind the stair well (well: y < 0.2)
    for s in (-1, 1):                 # diagonal bracing on two faces
        T.beam((-1.4, s * 1.4, 0.5), (1.4, s * 1.4, 2.3), 0.1, 0.1)
        T.beam((s * 1.4, -1.4, 2.5), (s * 1.4, 1.4, 4.3), 0.1, 0.1)
    T.box((3.0, 2.05, 0.08), (0, 0.475, 6.54))            # top deck, open over the last flight (hatch y < -0.55)
    T.box((0.55, 0.85, 0.08), (-1.225, -0.975, 6.54))     # top deck corner beside the hatch
    for s in (-1, 1):                                      # top railing
        T.box((3.0, 0.08, 0.08), (0, s * 1.45, 7.5)); T.box((0.08, 3.0, 0.08), (s * 1.45, 0, 7.5))
        T.box((3.0, 0.05, 0.06), (0, s * 1.45, 7.0)); T.box((0.05, 3.0, 0.06), (s * 1.45, 0, 7.0))
    T.done()
    LV = [0.4, 2.55, 4.55, 6.58]                                     # plinth top, deck tops
    for f, sx in enumerate((1, -1, 1)):                              # switchback: lanes y -0.95 and -0.2, never above each other
        S = Part(top, f"B05_SteelStairs_Flight{f + 1}", pal["steel"], rt)
        z0, z1 = LV[f], LV[f + 1]; y0 = -0.95 if f % 2 == 0 else -0.2; n_ = 11
        for side in (-0.33, 0.33):
            S.beam((-0.9 * sx, y0 + side, z0), (0.9 * sx, y0 + side, z1), 0.05, 0.16)
        for k in range(n_):
            S.box((1.8 / n_ + 0.02, 0.62, 0.04), (-0.9 * sx + sx * (k + 0.5) * 1.8 / n_, y0, z0 + (k + 1) * (z1 - z0) / (n_ + 1)))
        S.rod((-0.9 * sx, y0 - 0.36, z0 + 0.9), (0.9 * sx, y0 - 0.36, z1 + 0.9), 0.02)
        S.done()
    LD = Part(top, "B05_TurnLandings", pal["timber"], rt)          # landing platforms at the two turns
    LD.box((0.47, 1.5, 0.06), (1.12, -0.575, 2.55 - 0.03)); LD.box((0.47, 1.5, 0.06), (-1.12, -0.575, 4.55 - 0.03))
    LD.box((0.47, 0.5, 0.06), (-1.12, -0.95, 0.4 - 0.03 + 0.02)); LD.done()
    # P18b (2016): the top is an enclosed timber cabin under the gable roof: plank walls to sill height, corner posts, a
    # window band all round and a head rail. The hatch side (y < -0.55) keeps its opening onto the last flight.
    cb = Part(top, "B05_LookoutCabin", pal["timber_light"], rt)
    for s in (-1, 1):
        cb.box((3.0, 0.05, 0.75), (0, s * 1.5, 6.58 + 0.375)); cb.box((0.05, 3.0, 0.75), (s * 1.5, 0, 6.58 + 0.375))
        cb.box((3.0, 0.05, 0.3), (0, s * 1.5, 8.05)); cb.box((0.05, 3.0, 0.3), (s * 1.5, 0, 8.05))
    cb.done()
    rf = Part(top, "B05_GableRoof", pal["timber_light"], rt)
    gable_roof(rf, 3.0, 3.0, 8.2, 9.2, 0.45, 0.08); rf.done()
    ge = Part(top, "B05_GableEnds", pal["timber"], rt); gable_ends(ge, 3.0, 8.2, 9.15, (-1.5, 1.5), 0.06); ge.done()
    finish(top, os.path.join(OUT, "penang_war_museum_B05_watchtower.blend"), "B05 Timber watchtower (survey-based)")


# =============================================================== B12 bunker
def walkway_pts():
    pts, i = [], 0
    while f"B09_{i}" in P:
        r = P[f"B09_{i}"]; pts.append(Vector((float(r["model_x"]), float(r["model_y"]), 0))); i += 1
    return pts


R29_FACADE_FRONT = 3.125     # facade front face, measured from the R29 root along its local -y


def r29_placement():
    """#29 tunnel entrance opens off the covered walkway through the hill-side retaining wall (B11): project the surveyed
    point onto the walkway, then put the facade flush with the wall's walkway-side face, facing the walkway.
    Returns (x, y, rot_deg, z, segment index, distance along segment)."""
    x, y, _ = loc_of("B12"); pts = walkway_pts(); best = None
    for si in range(len(pts) - 1):
        a, b = pts[si], pts[si + 1]; d = b - a; t = max(0.0, min(1.0, ((x - a.x) * d.x + (y - a.y) * d.y) / d.length_squared))
        f = a + d * t; dist = math.hypot(x - f.x, y - f.y)
        if best is None or dist < best[0]: best = (dist, si, f, d.normalized(), t * d.length)
    _, si, f, u, along = best
    hill = -Vector((-u.y, u.x, 0))                     # walkway(): hill side (retaining wall) is -n
    off = 1.6 + 1.0 - 0.3 - 0.05 + R29_FACADE_FRONT    # half + wall offset - half wall thickness - 5 cm proud
    c = f + hill * off
    rot = math.degrees(math.atan2(-hill.x, hill.y))    # local +y points into the hill
    edge = f + hill * 1.6                                # floor flush with the walkway deck at its hill-side edge
    return c.x, c.y, rot, ground_z(edge.x, edge.y) + 0.15, si, along


def vault_profile(w, wall_h, seg=24):
    r = w / 2
    pts = [(-r, 0), (r, 0)]
    for i in range(seg + 1):
        a = math.pi * i / seg
        pts.append((r * math.cos(a), wall_h + r * math.sin(a)))
    pts.pop(1)  # (r,0) is first arc point's base -> keep closed outline below
    return [(-r, 0), (r, 0)] + [(r * math.cos(math.pi * i / seg), wall_h + r * math.sin(math.pi * i / seg)) for i in range(seg + 1)][1:-1] + [(-r, wall_h)]


def bunker():
    """#29 ammunition tunnel system, laid out from the survey's descriptions (section 10); only the 1.2 x 2.2 m passage
    section is a measured figure, all lengths / positions are estimates. Local frame: floor z = 0 (walkway deck level),
    facade at y = -2.95 facing the walkway (-y), the hill rises towards +y.
      facade (photo) -> straight bulb-lit passage 1.2 x 2.2 m, ~10 m  -> ammunition chamber (interpretation gallery)
      chamber back wall: escape opening at waist height -> 7 m crawl -> vertical ladder shaft to a collar on the hillside
                         ("ESCAPE ROUTE TO TOP", "7 meters crawl, 9 meters climb", "YOU CAN DO IT")
                         hoist opening -> inclined chute with timber guide rails rising to daylight ("AMMUNITION HOIST")
      passage roof: vertical shaft from the old hill road: concrete collar, mesh-panel enclosure, arched steel frame + winch,
                    white lattice "MERBAHAYA" gate (survey: "shaft going down to the ammunition chamber")
    Naming for the ground step: *_UG_* = underground (terrain covers it), *_NoCover = underground but reaches the surface,
    *_OpenCut = the terrain is cut open to this object's outline."""
    top = collection("PWM_R29_TunnelEntrance")
    x, y, rot, z, _, _ = r29_placement()                # in the walkway retaining wall, floor level with the walkway deck
    rt = root(top, "R29_AmmunitionTunnelEntrance_Root (survey B12)", x, y, rot, z=z)
    import ground as _g
    COV = _g.COVER_DEPTH
    Rm = rt.matrix_basis.copy()                         # (matrix_world is not evaluated yet for a new object)
    _pads_all = list(_g.PADS)

    def surf(lx, ly):
        """final ground height (local z) at a local point, ignoring #29's own (old) footprint"""
        w = Rm @ Vector((lx, ly, 0)); _g.PADS[:] = [p_ for p_ in _pads_all if not p_[6].startswith("R29")]
        try: return _g.site_height(w.x, w.y) - z
        finally: _g.PADS[:] = _pads_all

    C, CD = pal["concrete"], pal["concrete_dark"]
    cream = M("CreamPaint", (0.78, 0.74, 0.6), 0.8)
    bulb = EM("TunnelBulbGlow", (1.0, 0.8, 0.5), 8.0)
    rock = NM("MossyRockCutting", (0.2, 0.22, 0.16), (0.42, 0.42, 0.36), 7, 1.0, 0.95, extra=[(0.7, (0.16, 0.26, 0.09))])
    chequer = NM("ChequerPlateConcrete", (0.45, 0.45, 0.43), (0.62, 0.62, 0.6), 60, 0.5, 0.6)
    # ---------------- facade (photo-confirmed) ----------------
    # P11, P11b (2013): the entrance is the end of a half-round concrete vault (a barrel shell springing at about 1.1 m, 5.6 m
    # span) with the camouflaged steel door in its end wall; it was a flat 3.2 m wall with a square top
    fw = Part(top, "R29_FrontFacade", C, rt)
    end_wall(fw, 5.6, 1.1, 0.35, -2.95, [(0.0, 1.0, 2.0)])
    # (the vault shell behind it is inside the earth mound; building it widened the R29 footprint and let the terrain into
    #  the passage, so only the half-round end wall is modelled)
    fw.done()
    d = Part(top, "R29_CamouflageSteelDoor_Open", pal["camo"], rt); door_leaf(d, (-0.5, -2.74), 1.0, 2.0, 0, 85, 0.06); d.done()
    th = Part(top, "R29_Threshold_OpenCut", C, rt); th.box((1.1, 0.6, 0.12), (0, -2.9, -0.04)); th.done()   # threshold; terrain cut through the doorway
    s = Part(top, "R29_Sign_AmmunitionStorage", pal["sign_yellow"], rt); s.box((0.8, 0.04, 0.6), (1.6, -3.15, 1.6)); s.done()
    text(top, "R29_SignText", "AMMUNITION\nSTORAGE", 0.09, (1.6, -3.18, 1.62), (R(90), 0, 0), pal["dark"], rt)
    # (the white "29" plate and the pale dedication panel are not in P11/P11b; the sketch-map number stays in the board text)
    # bamboo-framed site map standing in front of the retained hillside, right of the entrance (P11b)
    bmx, bmy = 3.9, -3.35                # between the deck edge and the retaining wall, facing the walkway
    bf = Part(top, "R29_Sign_BambooMapFrame", pal["bamboo"], rt)
    for dx in (-0.95, 0.95): bf.cyl(0.05, 2.2, (bmx + dx, bmy, 1.1), seg=8)
    for zz in (0.75, 2.15): bf.cyl(0.04, 2.0, (bmx, bmy, zz), (0, R(90), 0), seg=8)
    for k in range(9): bf.cyl(0.025, 0.7, (bmx - 0.8 + k * 0.2, bmy + 0.02, 0.38), seg=6)       # split-bamboo skirt
    bf.done()
    bp = Part(top, "R29_Sign_BambooMapBack", M("MapBoardBack", (0.05, 0.25, 0.28), 0.6), rt); bp.box((1.8, 0.03, 1.35), (bmx, bmy + 0.02, 1.45)); bp.done()
    site_map_panel(top, rt, "R29_Sign_BambooMap", Matrix.Translation((bmx, bmy, 1.45)), 1.75, 1.3)
    # ---------------- entrance passage 1.2 x 2.2 m (survey), facade -> chamber ----------------
    PY0, PY1 = -2.775, 7.0; SHY0, SHY1 = 4.6, 5.8          # hill-road shaft opening in the passage roof
    shell(top, rt, "R29_UG_Passage", 1.6, PY1 - PY0, 2.2, CD, {"S": [(0.0, 1.0, 2.0, 0.0)], "N": [(0.0, 1.2, 2.2, 0.0)]},
          loc=(0, (PY0 + PY1) / 2, 0), floor_mat=CD, inner_mat=cream)
    rf = Part(top, "R29_UG_PassageRoof", CD, rt)
    rf.box((1.6, SHY0 - PY0, 0.2), (0, (PY0 + SHY0) / 2, 2.3)); rf.box((1.6, PY1 - SHY1, 0.2), (0, (SHY1 + PY1) / 2, 2.3)); rf.done()
    lk = Part(top, "R29_UG_Passage_AmmunitionLockerRecess", pal["dark"], rt); lk.box((0.02, 0.8, 1.0), (0.58, 1.0, 0.9)); lk.done()
    lks = Part(top, "R29_UG_Passage_Sign_AmmunitionLocker", pal["sign_yellow"], rt); lks.box((0.02, 0.7, 0.18), (0.58, 1.0, 1.55)); lks.done()
    text(top, "R29_UG_Passage_SignText_Locker", "AMMUNITION LOCKER", 0.06, (0.565, 1.0, 1.55), (R(90), 0, R(-90)), pal["dark"], rt, 0.002)
    bl = Part(top, "R29_UG_Passage_Bulbs", bulb, rt, smooth=True)
    for yy in (-1.0, 1.5, 3.8, 6.4): bl.sphere(0.05, (0, yy, 2.12)); lamp(top, rt, f"R29_Light_Passage_{yy}", (0, yy, 2.0), 18)
    bl.done()
    cb = Part(top, "R29_UG_Passage_Cable", pal["steel"], rt); cb.rod((0.0, -2.7, 2.17), (0.0, 6.9, 2.17), 0.01); cb.done()
    # ---------------- ammunition chamber (now an interpretation gallery) ----------------
    CY = 10.0; DY = CY - 0.2                              # chamber centre; DY = shift of the old gallery layout
    v = Part(top, "R29_UG_ChamberVault", C, rt)
    arch_band(v, 5.0, 0.5, 0.3, 6.0, (0, CY, 0))
    end_wall(v, 5.0, 0.5, 0.3, CY - 2.85, [(0.0, 1.2, 2.2)])                            # from the passage
    end_wall(v, 5.0, 0.5, 0.3, CY + 2.85, [(1.3, 0.9, 0.9, 0.6), (-1.3, 0.8, 0.8, 0.6)])  # escape crawl opening + hoist opening
    v.done()
    ln = Part(top, "R29_UG_Chamber_CreamLining", cream, rt); arch_band(ln, 4.38, 0.5, 0.02, 5.4, (0, CY, 0)); ln.done()
    fl = Part(top, "R29_UG_Chamber_Floor", CD, rt); fl.box((4.4, 6.0, 0.06), (0, CY, 0.0)); fl.done()   # through both end-wall doorways
    bm_ = Part(top, "R29_UG_Chamber_TimberBeams", pal["timber"], rt)
    for yy in (-2.0, -1.0, 0.0, 1.0, 2.0): bm_.box((3.0, 0.14, 0.18), (0, yy + DY, 2.12))
    for xx in (-0.7, 0.7): bm_.box((0.12, 5.4, 0.12), (xx, CY, 2.25))
    bm_.done()
    bn = Part(top, "R29_UG_Chamber_Benches_Stools", pal["timber_light"], rt, smooth=True)
    for sx in (-1.55, 1.55):
        bn.box((0.4, 2.4, 0.06), (sx, 0.6 + DY, 0.45)); bn.boxz((0.35, 0.1, 0.42), (sx, -0.5 + DY, 0)); bn.boxz((0.35, 0.1, 0.42), (sx, 1.7 + DY, 0))
    for sx, sy in ((-0.6, 1.4), (0.6, 1.6), (0.0, 0.7)): bn.cyl(0.18, 0.4, (sx, sy + DY, 0.2), seg=12)
    bn.done()
    fr = Part(top, "R29_UG_Chamber_FramedPictures", pal["photo_banner"], rt)
    for sy in (-1.5, 0.0, 1.5): fr.box((0.03, 0.6, 0.45), (-2.16, sy + DY, 1.3)); fr.box((0.03, 0.6, 0.45), (2.16, sy + DY, 1.3))
    fr.done()
    # escape-route signs as photographed (reference_virtualtourism/photos/escape-route/ref-escape-sign-web.jpg)
    bold, serif = load_font("Arial Bold.ttf"), load_font("Times New Roman Bold.ttf")
    WF = CY + 2.70                                         # back wall face
    yel = pal["sign_yellow"]
    for nm_, mat_, w_, h_, x_, z_ in (("EscapeRouteToTop", yel, 0.5, 0.6, 0.4, 1.55), ("YouCanDoIt", pal["white"], 0.5, 0.2, 0.4, 1.08),
                                      ("CrawlClimb", yel, 0.42, 0.16, 1.3, 0.38), ("Perhatian", pal["sign_paper"], 0.42, 0.55, -0.35, 1.5)):
        sp_ = Part(top, f"R29_UG_Chamber_Sign_{nm_}", mat_, rt); sp_.box((w_, 0.02, h_), (x_, WF - 0.01, z_)); sp_.done()
    def _wf(x_, z_): return Matrix.Translation((x_, WF - 0.02, z_))
    face_text(top, rt, "R29_UG_Chamber_SignText_Escape", _wf(0.4, 1.55),
              [("ESCAPE", 0.085, (0, 0.17), 'CENTER', bold, 0.44), ("ROUTE", 0.085, (0, 0.0), 'CENTER', bold, 0.44),
               ("TO TOP", 0.085, (0, -0.17), 'CENTER', bold, 0.44)], pal["dark"])
    face_text(top, rt, "R29_UG_Chamber_SignText_YouCanDoIt", _wf(0.4, 1.08), [("YOU CAN DO IT", 0.05, (0, 0), 'CENTER', serif, 0.44)], pal["dark"])
    face_text(top, rt, "R29_UG_Chamber_SignText_CrawlClimb", _wf(1.3, 0.38),
              [("7 meters crawl,", 0.045, (0, 0.03), 'CENTER', serif, 0.38), ("9 meters climb", 0.045, (0, -0.035), 'CENTER', serif, 0.38)], pal["dark"])
    face_text(top, rt, "R29_UG_Chamber_SignText_Perhatian", _wf(-0.35, 1.5), [("PERHATIAN", 0.05, (0, 0.22), 'CENTER', bold, 0.38)], pal["dark"])
    _pl = Part(top, "R29_UG_Chamber_Sign_Perhatian_PrintLines", M("PrintedTextGrey", (0.35, 0.35, 0.35), 0.8), rt)
    rd.print_lines(_pl, _wf(-0.35, 1.5), -0.17, 0.17, 0.13, 8, gap=0.035, h=0.012); _pl.done()
    hs = Part(top, "R29_UG_Chamber_Sign_AmmunitionHoist", pal["sign_red"], rt); hs.box((0.8, 0.03, 0.22), (-1.3, CY + 2.68, 1.65)); hs.done()
    text(top, "R29_UG_Chamber_SignText_Hoist", "AMMUNITION HOIST", 0.06, (-1.3, CY + 2.66, 1.65), (R(90), 0, 0), pal["white"], rt, 0.002)
    lp = Part(top, "R29_UG_Chamber_Bulbs", bulb, rt, smooth=True)
    for yy in (-1.6, 0.4, 2.0): lp.sphere(0.06, (0, yy + DY, 2.55)); lamp(top, rt, f"R29_Light_Chamber_{yy}", (0, yy + DY, 2.4), 35)
    lp.done()
    # ---------------- escape route: "7 meters crawl, 9 meters climb" (sign photo): a square opening at waist height in the
    # chamber's back wall -> 7 m crawl passage 0.9 x 0.9 m -> vertical ladder shaft (bare concrete, a pipe on one wall, a
    # rusty crossbar at the top) -> concrete collar on the hillside. The climb is as deep as the twin's terrain allows.
    EX, CS = 1.3, 0.6                                      # crawl floor = opening sill above the chamber floor
    EY0, EY1 = CY + 3.0, CY + 10.0
    shell(top, rt, "R29_UG_EscapeCrawl", 1.3, EY1 - EY0, 0.95, CD, {"S": [(0.0, 0.9, 0.9, 0.0)], "N": [(0.0, 0.9, 0.9, 0.0)]},
          loc=(EX, (EY0 + EY1) / 2, CS), floor_mat=CD)
    er = Part(top, "R29_UG_EscapeCrawlRoof", CD, rt); er.box((1.3, EY1 - EY0, 0.2), (EX, (EY0 + EY1) / 2, CS + 1.05)); er.done()
    SY0, SY1 = EY1, EY1 + 1.0                              # ladder shaft, 1.0 x 1.0 m inside
    SC = (SY0 + SY1) / 2
    Zt = max(CS + 3.0, surf(EX, SC)); Zc = Zt + 0.45       # ground at the mouth; concrete collar top
    sh = Part(top, "R29_UG_EscapeLadderShaft_NoCover", C, rt)
    for sx in (-0.6, 0.6): sh.box((0.2, 1.4, Zc - CS + 0.06), (EX + sx, SC, (CS - 0.06 + Zc) / 2))
    sh.box((1.0, 0.2, Zc - CS + 0.06), (EX, SY1 + 0.1, (CS - 0.06 + Zc) / 2))
    sh.box((1.0, 0.2, Zc - CS - 1.15), (EX, SY0 - 0.1, (CS + 1.15 + Zc) / 2))       # above the crawl's mouth
    sh.box((1.0, 1.0, 0.06), (EX, SC, CS - 0.03)); sh.done()
    ld = Part(top, "R29_UG_EscapeLadder_NoCover", pal["steel"], rt)
    for sx in (-0.22, 0.22): ld.rod((EX + sx, SY1 - 0.12, CS), (EX + sx, SY1 - 0.12, Zc + 0.9), 0.02)
    k = 0
    while CS + 0.3 * (k + 1) < Zc + 0.8:
        ld.rod((EX - 0.22, SY1 - 0.12, CS + 0.3 * (k + 1)), (EX + 0.22, SY1 - 0.12, CS + 0.3 * (k + 1)), 0.014); k += 1
    for zz in (CS + 1.5, Zc - 1.0):                        # stand-off brackets into the wall
        if zz > CS: ld.box((0.5, 0.12, 0.04), (EX, SY1 - 0.06, zz))
    ld.rod((EX - 0.42, SY0 + 0.12, CS), (EX - 0.42, SY0 + 0.12, Zc), 0.03)            # pipe along the west wall
    ld.done()
    xb = Part(top, "R29_EscapeShaft_RustyCrossbar_NoCover", M("RustySteelFrame", (0.3, 0.17, 0.1), 0.7, 0.5), rt)
    xb.rod((EX - 0.5, SC, Zc - 0.12), (EX + 0.5, SC, Zc - 0.12), 0.03); xb.done()
    mcut = Part(top, "R29_EscapeShaftMouth_OpenCut", C, rt); mcut.box((1.4, 1.4, 0.05), (EX, SC, Zt - 0.3)); mcut.done()
    Zs, steps = Zt, int(k)
    # ---------------- ammunition hoist: inclined chute with timber guide rails rising to daylight ----------------
    HX, ang = -1.3, R(35); HY0, HZ0 = CY + 2.85, 0.6
    L = 0.0
    while HZ0 + (L + 0.5) * math.sin(ang) < surf(HX, HY0 + (L + 0.5) * math.cos(ang)) - 0.2 and L < 25: L += 0.5
    a_ = Vector((HX, HY0, HZ0)); dvec = Vector((0, math.cos(ang), math.sin(ang))); b_ = a_ + dvec * L
    up = Vector((0, -math.sin(ang), math.cos(ang)))
    hc = Part(top, "R29_UG_HoistChute_NoCover", C, rt)
    hc.beam(a_ + up * -0.05, b_ + up * -0.05, 1.0, 0.1)                                     # floor
    hc.beam(a_ + up * 0.85, b_ + up * 0.85, 1.0, 0.1)                                      # roof
    for sx in (-0.45, 0.45): hc.beam(a_ + Vector((sx, 0, 0)) + up * 0.4, b_ + Vector((sx, 0, 0)) + up * 0.4, 0.1, 0.9)
    hc.done()
    gr = Part(top, "R29_UG_HoistChute_TimberGuideRails_NoCover", pal["timber"], rt)
    for sx in (-0.2, 0.2): gr.beam(a_ + Vector((sx, 0, 0)) + up * 0.04, b_ + Vector((sx, 0, 0)) + up * 0.04, 0.06, 0.06)
    gr.done()
    gtop = surf(HX, b_.y) + 0.45
    hm = Part(top, "R29_HoistMouth_Collar", C, rt)
    for sx in (-0.55, 0.55): hm.box((0.15, 1.2, gtop - b_.z + 0.6), (HX + sx, b_.y, b_.z - 0.3 + (gtop - b_.z + 0.6) / 2))
    for sy in (-0.55, 0.55): hm.box((1.25, 0.15, gtop - b_.z + 0.6), (HX, b_.y + sy, b_.z - 0.3 + (gtop - b_.z + 0.6) / 2))
    hm.done()
    hg = Part(top, "R29_HoistMouth_Grille", pal["grille"], rt)
    for k in range(7): hg.box((0.04, 1.0, 0.04), (HX - 0.42 + k * 0.14, b_.y, gtop + 0.02))
    hg.done()
    hcut = Part(top, "R29_HoistMouth_OpenCut", C, rt); hcut.box((1.4, 1.4, 0.05), (HX, b_.y, b_.z - 0.3)); hcut.done()
    # ---------------- shaft from the old hill road down to the passage (winch, arched frame, mesh enclosure, MERBAHAYA) ----------------
    g0 = max(surf(0.0, (SHY0 + SHY1) / 2), 2.4 + COV); ctop = g0 + 0.45
    hs_ = Part(top, "R29_UG_HillShaft_NoCover", C, rt)
    for sx in (-0.7, 0.7): hs_.box((0.2, SHY1 - SHY0 + 0.4, ctop - 2.2), (sx, (SHY0 + SHY1) / 2, 2.2 + (ctop - 2.2) / 2))
    for sy in (SHY0 - 0.1, SHY1 + 0.1): hs_.box((1.6, 0.2, ctop - 2.2), (0, sy, 2.2 + (ctop - 2.2) / 2))
    hs_.done()
    rg = Part(top, "R29_UG_HillShaft_LadderRungs_NoCover", pal["steel"], rt)
    for k in range(int((ctop - 2.3) / 0.3)): rg.rod((-0.25, SHY1 - 0.04, 2.4 + k * 0.3), (0.25, SHY1 - 0.04, 2.4 + k * 0.3), 0.015)
    rg.done()
    scut = Part(top, "R29_HillShaft_OpenCut", C, rt); scut.box((1.6, SHY1 - SHY0 + 0.4, 0.05), (0, (SHY0 + SHY1) / 2, g0 - 0.3)); scut.done()
    # mesh enclosure on the sloping hillside: every post stands on the final ground, panels slope between them
    def gz(lx, ly):
        w_ = Rm @ Vector((lx, ly, 0)); return _g.mesh_height(w_.x, w_.y) - z
    enc = Part(top, "R29_HillShaft_MeshEnclosure", M("SteelMeshPanel", (0.25, 0.27, 0.25), 0.5, 0.7, 0.55), rt)
    cy_ = (SHY0 + SHY1) / 2; hw = 1.6
    for (ax, ay), (bx, by) in (((-hw, -hw), (hw, -hw)), ((-hw, hw), (hw, hw)), ((-hw, -hw), (-hw, hw)), ((hw, -hw), (hw, 0.6))):
        za, zb = gz(ax, cy_ + ay) + 0.05, gz(bx, cy_ + by) + 0.05
        enc.quad([(ax, cy_ + ay, za), (bx, cy_ + by, zb), (bx, cy_ + by, zb + 1.2), (ax, cy_ + ay, za + 1.2)])
    enc.done()
    po = Part(top, "R29_HillShaft_EnclosurePosts", pal["steel"], rt)
    for sx, sy in ((-hw, -hw), (-hw, hw), (hw, -hw), (hw, hw), (hw, 0.6)):
        g_ = gz(sx, cy_ + sy); po.rod((sx, cy_ + sy, g_ - 0.1), (sx, cy_ + sy, g_ + 1.3), 0.03)
    po.done()
    gg = min(gz(hw, cy_ + 0.6), gz(hw, cy_ + hw))                       # gate hangs level, clear of the ground at its low end
    gate = Part(top, "R29_HillShaft_MerbahayaLatticeGate", pal["white"], rt)                # white steel lattice grille gate
    for k in range(7): gate.box((0.03, 0.03, 1.15), (hw, cy_ + hw - 0.1 - k * 0.15, max(gg, gz(hw, cy_ + hw - 0.1 - k * 0.15)) + 0.65))
    for k in range(5): gate.beam((hw, cy_ + hw - 0.05, gg + 0.15 + k * 0.25), (hw, cy_ + 0.65, gg + 0.4 + k * 0.25), 0.02, 0.02)
    gate.done()
    gs_ = gz(hw, cy_ + 1.25)
    ms = Part(top, "R29_HillShaft_Sign_Merbahaya", pal["sign_red"], rt); ms.box((0.02, 0.7, 0.22), (hw + 0.03, cy_ + 1.25, gs_ + 1.0)); ms.done()
    text(top, "R29_HillShaft_SignText_Merbahaya", "MERBAHAYA", 0.09, (hw + 0.045, cy_ + 1.25, gs_ + 1.0), (R(90), 0, R(90)), pal["white"], rt, 0.002)
    fr_ = Part(top, "R29_HillShaft_ArchedFrame_Winch", pal["steel"], rt, smooth=True)
    for sx in (-1.0, 1.0): fr_.rod((sx, cy_, g0), (sx, cy_, g0 + 2.0), 0.05)
    fr_.done()
    fa = Part(top, "R29_HillShaft_ArchedFrame_Top", pal["steel"], rt, smooth=True)
    for i in range(12):
        a0, a1 = math.pi * i / 12, math.pi * (i + 1) / 12
        fa.rod((math.cos(a0) * 1.0, cy_, g0 + 2.0 + math.sin(a0) * 0.6), (math.cos(a1) * 1.0, cy_, g0 + 2.0 + math.sin(a1) * 0.6), 0.04)
    fa.cyl(0.18, 0.5, (0.0, cy_ + 0.0, g0 + 0.9), (0, R(90), 0), seg=16)                  # winch drum on the frame
    fa.rod((0.0, cy_, g0 + 2.6), (0.0, cy_, 1.2), 0.008)                                   # hoisting cable down into the passage
    fa.done()
    _wi = Rm @ Vector((-2.2, -5.0, 0))                 # on the walkway deck (draped: natural ground + 0.15), legs set through it
    info_board(top, rt, "R29_InfoBoard", (-2.2, -5.0, 1.05), 0.0, 1.2, 0.9, pal["sign_paper"], z0=_g.mesh_height(_wi.x, _wi.y) - z)
    interp_board(top, rt, "R29", (3.4, -4.6, 0), 29, "Tunnel")
    print("R29 tunnel: passage %.1f m, chamber at y %.1f, escape ladder shaft top %.2f m (climb from the crawl), %d rungs, hoist chute %.1f m, hill shaft %.2f m"
          % (PY1 - PY0, CY, Zs, steps, L, ctop - 2.2))
    finish(top, os.path.join(OUT, "penang_war_museum_R29_tunnel_entrance.blend"), "#29 ammunition tunnel system: passage, chamber, escape crawl + ladder shaft, hoist chute, hill-road shaft (layout estimated from the survey)")


# =============================================================== B07 + B08 amenities
def amenities():
    top = collection("PWM_B07_B08_Amenities")
    # --- B07 cafe / souvenir + rest area
    x, y, rot = loc_of("B07")
    # 3 Dec 2026: the CSV point used to be the P05 Street View camera spot itself (the photographer stood on the plaza
    # looking south at the cafe). It is now the cafe as P05 shows it: the pergola front 2-3 m south of that camera, the teal
    # cafe ahead and to the right (west), the covered walkway on the left. The old 2.5 m nudge off B08 is no longer needed.
    from terrain import z_model as _zm
    rt = root(top, "B07_Cafe_Souvenir_Root", x, y, rot, z=round(_zm(-2.0, 18.0), 3) + 0.1)   # one 10 cm step above the plaza paving
    shell(top, rt, "B07_Cafe", 10, 5, 2.7, pal["teal"], {"S": [(-2.5, 1.0, 2.1, 0.0), (2.0, 2.6, 1.2, 0.9)],
          "E": [(0.0, 1.2, 1.0, 1.1)], "W": [(0.0, 1.2, 1.0, 1.1)]}, loc=(0, 1.5, 0), foundation=1.2)
    dl = Part(top, "B07_Door_Open", pal["timber"], rt); door_leaf(dl, (-3.0, -0.78), 1.0, 2.05, 0, 95); dl.done()
    fit = Part(top, "B07_Interior_Counter_Shelves", pal["timber_light"], rt)
    fit.boxz((3.0, 0.6, 1.0), (2.0, -0.3, 0)); fit.boxz((6.5, 0.4, 2.0), (-0.5, 3.55, 0))
    for sh in (0.7, 1.3): fit.box((6.5, 0.42, 0.04), (-0.5, 3.5, sh))
    fit.boxz((1.4, 0.8, 0.8), (-2.6, 1.9, 0)); fit.boxz((1.4, 0.8, 0.8), (0.2, 1.9, 0)); fit.done()
    rs = Part(top, "B07_RoofSlab", pal["concrete"], rt); rs.box((10.6, 5.6, 0.18), (0, 1.5, 2.79)); rs.done()
    pg = Part(top, "B07_Pergola_Timber", pal["timber"], rt)
    for xx in (-4.8, -2.4, 0, 2.4, 4.8):
        pg.boxz((0.14, 0.14, 2.7), (xx, -4.2, -0.15)); pg.beam((xx, -4.3, 2.6), (xx, -1.0, 2.75), 0.1, 0.15)
    pg.box((10, 0.14, 0.2), (0, -4.2, 2.58)); pg.done()["no_footprint"] = 1
    tr = Part(top, "B07_Pergola_TranslucentRoof", pal["translucent"], rt)
    tr.quad([(-5.2, -4.6, 2.7), (5.2, -4.6, 2.7), (5.2, -1.0, 2.88), (-5.2, -1.0, 2.88)]); tr.done()
    bn = Part(top, "B07_TIPPNA_Banner", pal["sign_red"], rt); bn.box((3.0, 0.04, 0.6), (2.5, -1.06, 2.35)); bn.done()
    pn = Part(top, "B07_UnitPennants", M("PennantMix", (0.7, 0.55, 0.1), 0.6), rt)
    for i in range(8): pn.box((0.3, 0.02, 0.4), (-4 + i * 1.1, -4.25, 2.25))
    pn.done()
    rk = Part(top, "B07_BookRack", pal["steel"], rt); rk.boxz((0.6, 0.35, 1.6), (4.4, -1.4, 0)); rk.done()
    tb = Part(top, "B07_PicnicTables", pal["timber_light"], rt)
    lg = Part(top, "B07_LogBenches", NM("LogBark", (0.16, 0.1, 0.06), (0.4, 0.3, 0.22), 14, 0.7, 0.9, stretch=(1, 1, 4)), rt, smooth=True)
    for k, (tx, ty) in enumerate(((0.3, -2.9), (3.2, -2.7))):     # P05: under the pergola, clear of the door at x -2.5
        PZ = -0.1                                           # on the plaza paving, one step below the cafe floor
        tb.box((1.6, 0.8, 0.06), (tx, ty, 0.75 + PZ)); tb.boxz((0.12, 0.6, 0.72), (tx - 0.6, ty, PZ)); tb.boxz((0.12, 0.6, 0.72), (tx + 0.6, ty, PZ))
        for s in (-1, 1): lg.cyl(0.18, 1.6, (tx, ty + s * 0.75, 0.2 + PZ), (0, R(90), 0), seg=12)
    for o_ in (tb.done(), lg.done()): o_["no_footprint"] = 1      # they stand on the plaza's ground, they don't set it
    fr = Part(top, "B07_PhotoBanner_Frame", pal["steel"], rt)
    for xx in (-3, 3): fr.boxz((0.1, 0.1, 5.2), (xx, 3.9, 0))
    fr.done()
    pb = Part(top, "B07_PhotoBanner_WWIISoldiers", pal["photo_banner"], rt); pb.box((6.2, 0.04, 2.0), (0, 3.85, 4.1)); pb.done()
    # --- B08 toilets
    x, y, rot = loc_of("B08")
    r2 = root(top, "B08_ToiletBlock_Root", x, y, rot)
    shell(top, r2, "B08_Toilets", 8, 4, 2.6, pal["bluegrey"], {"S": [(-1.8, 0.95, 2.05, 0.0), (1.8, 0.95, 2.05, 0.0),
          (-3.3, 0.7, 0.4, 1.95), (3.3, 0.7, 0.4, 1.95)]}, floor_mat=M("WhiteTiles", (0.75, 0.76, 0.74), 0.4), foundation=1.2)
    pt_ = Part(top, "B08_Interior_Partitions", pal["bluegrey"], r2); pt_.boxz((0.12, 3.6, 2.6), (0, 0, 0))
    for xx in (-2.6, -1.0, 1.0, 2.6): pt_.boxz((0.05, 1.3, 2.0), (xx, 1.15, 0))
    pt_.done()
    wc = Part(top, "B08_Interior_Fixtures", pal["white"], r2, smooth=True)
    for xx in (-3.3, -1.8, 1.8, 3.3): wc.boxz((0.4, 0.55, 0.42), (xx, 1.45, 0))
    for xx in (-0.5, 0.5): wc.boxz((0.45, 0.4, 0.85), (xx * 2.2, -1.45, 0))
    wc.done()
    rs = Part(top, "B08_FlatRoof", pal["concrete"], r2); rs.box((8.4, 4.4, 0.15), (0, 0, 2.67)); rs.done()
    d = Part(top, "B08_CamouflageDoors_Open", pal["camo"], r2)
    for xx in (-1.8, 1.8): door_leaf(d, (xx - 0.475, -1.78), 0.95, 2.05, 0, 75)
    d.done()
    # gender plaques above the doors and red no-entry discs on the door leaves (P06, 2013). The plaques' wording is not
    # legible in the photo, so they carry the usual pictograms (typical, not surveyed). The discs were plain red circles
    # floating in the open doorways; they now sit on the open leaves (75 deg) with their white bar.
    sg = Part(top, "B08_GenderSigns", M("PlaqueBrown", (0.24, 0.13, 0.07), 0.6), r2)
    sy = Part(top, "B08_GenderSigns_Symbol", M("PlaqueCream", (0.85, 0.8, 0.66), 0.6), r2)
    for xx, woman in ((-1.8, False), (1.8, True)):
        sg.box((0.55, 0.03, 0.2), (xx, -2.015, 2.33))
        sy.cyl(0.026, 0.01, (xx, -2.035, 2.395), (R(90), 0, 0), seg=12)
        if woman: sy.prism([(-0.048, 2.255), (0.048, 2.255), (0.017, 2.365), (-0.017, 2.365)], 0.01, (xx, -2.035, 0))
        else: sy.box((0.05, 0.01, 0.075), (xx, -2.035, 2.325)); sy.box((0.042, 0.01, 0.06), (xx, -2.035, 2.258))
    sg.done(); sy.done()
    ne = Part(top, "B08_NoEntrySigns", pal["sign_red"], r2); nb_ = Part(top, "B08_NoEntrySigns_Bar", pal["white"], r2)
    a_ = R(75); nx_, ny_ = math.sin(a_), -math.cos(a_)                  # the open leaf's outside face (it faced -y when shut)
    for xx in (-1.8, 1.8):
        cx_, cy_ = xx - 0.475 + math.cos(a_) * 0.475, -1.78 + math.sin(a_) * 0.475
        ne.cyl(0.13, 0.016, (cx_ + nx_ * 0.036, cy_ + ny_ * 0.036, 1.55), (R(90), 0, a_), seg=24)
        nb_.box((0.17, 0.008, 0.042), (cx_ + nx_ * 0.047, cy_ + ny_ * 0.047, 1.55), (0, 0, a_))
    ne.done(); nb_.done()
    lv = Part(top, "B08_LouvreWindows", pal["timber"], r2)
    for xx in (-3.3, 0, 3.3):
        for k in range(5): lv.box((0.7, 0.05, 0.05), (xx, -2.03, 2.0 + k * 0.08), (R(-30), 0, 0))
    lv.done()
    fr = Part(top, "B08_PhotoBanner_Frame", pal["steel"], r2)
    for xx in (-4, 4): fr.boxz((0.1, 0.1, 5.6), (xx, 1.9, 0))
    fr.done()
    pb = Part(top, "B08_PhotoBanner_POWs", pal["photo_banner"], r2); pb.box((8.2, 0.04, 2.5), (0, 1.85, 4.3)); pb.done()
    # potted plants along the front (P06: snake plants in terracotta pots). Were 12-point green balls with no pot.
    pp = Part(top, "B08_PottedPlants_Pots", M("Terracotta", (0.5, 0.26, 0.15), 0.8), r2, smooth=True)
    ps = Part(top, "B08_PottedPlants_Soil", M("PotEarth", (0.1, 0.07, 0.05), 1.0), r2)
    pt = Part(top, "B08_PottedPlants", pal["leaves"], r2)
    for k, xx in enumerate((-3.6, -0.6, 0.6, 3.6)):
        pp.lathe([(0.0, 0.0), (0.15, 0.0), (0.205, 0.29), (0.225, 0.3), (0.225, 0.34), (0.0, 0.34)], (xx, -2.5, 0), seg=20)
        ps.cyl(0.19, 0.02, (xx, -2.5, 0.345), seg=20)
        for b in range(9):                                  # upright, slightly splayed sword-shaped leaves
            L_ = 0.6 * (0.55, 0.72, 0.62, 0.48, 0.68, 0.58, 0.75, 0.5, 0.64)[b]
            pt.prism([(-0.032, 0.0), (0.032, 0.0), (0.0035, L_)], 0.008, (xx + 0.06 * math.cos(b * 0.7 + k), -2.5 + 0.06 * math.sin(b * 0.7 + k), 0.33),
                     (R(8 + (b % 3) * 9), 0, R(b * 40 + k * 17)))
    pp.done(); ps.done(); pt.done()
    finish(top, os.path.join(OUT, "penang_war_museum_B07_B08_amenities.blend"), "B07 cafe/souvenir + B08 toilet block (survey-based)")


# =============================================================== B09-B11, B13 covered walkway
def _wall_spans(s0, s1, gaps):
    """Solid spans between s0..s1 with gaps removed."""
    out, cur = [], s0
    for g0, g1 in sorted(gaps):
        if g0 > cur: out.append((cur, min(g0, s1)))
        cur = max(cur, g1)
    if cur < s1: out.append((cur, s1))
    return [(a_, b_) for a_, b_ in out if b_ - a_ > 0.05]


def bamboo_clumps(top, rt, centres, seed=13, near=None):
    """Clumping bamboo (Tye 2013 photo of the attap huts): per clump ~20 culms rising from a tight base, leaning out and
    arching over at the top; jointed culms (internodes 0.25-0.4 m, a raised ring at every node, tapering), leaf sprays on
    short branches along the upper third, a few dead yellow-brown culms, and leaf litter round the base. Every part is
    named B13_Bamboo* (treated as planting by the site checks). Bases stand on the final ground mesh."""
    rng = random.Random(seed)
    try:
        from ground import mesh_height as _mh, PADS as _pd
        gh = _mh if _pd else ground_z
    except Exception:
        gh = ground_z
    cu = Part(top, "B13_BambooCulms", NM("BambooCulmGreen", (0.13, 0.22, 0.05), (0.26, 0.36, 0.1), 8, 0.1, 0.45, stretch=(1, 1, 8)), rt, smooth=True)
    nd = Part(top, "B13_BambooNodes", M("BambooNodeRing", (0.17, 0.25, 0.07), 0.5), rt, smooth=True)
    dd = Part(top, "B13_BambooDeadCulms", NM("BambooDeadCulm", (0.36, 0.28, 0.12), (0.52, 0.42, 0.2), 8, 0.15, 0.7, stretch=(1, 1, 8)), rt, smooth=True)
    br = Part(top, "B13_BambooBranches", M("BambooBranch", (0.2, 0.24, 0.08), 0.6), rt)
    lf = Part(top, "B13_BambooLeaves", NM("BambooLeaf", (0.07, 0.16, 0.03), (0.16, 0.3, 0.06), 12, 0.1, 0.55), rt)
    lt = Part(top, "B13_BambooLeafLitter", NM("BambooLitter", (0.2, 0.15, 0.08), (0.36, 0.28, 0.14), 25, 0.2, 0.95), rt)

    def leaf(p, d):
        """One lance-shaped leaf: a 4-vertex blade from p along d, drooping, about 0.2 x 0.03 m."""
        d = d.normalized(); side = d.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        L_, W_ = rng.uniform(0.18, 0.28), rng.uniform(0.028, 0.04)
        tip = p + d * L_ + Vector((0, 0, -L_ * rng.uniform(0.25, 0.5)))
        mid = p + d * (L_ * 0.4) + Vector((0, 0, -L_ * 0.08))
        lf.quad([tuple(p), tuple(mid + side * W_ / 2), tuple(tip), tuple(mid - side * W_ / 2)])

    # everything already built in this file (walkway deck, posts, roof, huts) is an obstacle: no culm, branch or leaf
    # spray may come within 0.7 m of it (the first version grew one clump through the walkway roof)
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    vs_, fs_ = [], []
    for o in top.objects:
        if o.type != 'MESH' or o.name.startswith("B13_Bamboo") or o.name.startswith("B13_GravelBed"): continue
        k0 = len(vs_); vs_ += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]
        fs_ += [tuple(k0 + i for i in p.vertices) for p in o.data.polygons]
    obst = BVHTree.FromPolygons(vs_, fs_) if fs_ else None
    skipped = 0

    def clear(pts):
        return obst is None or all((h := obst.find_nearest(q))[0] is None or h[3] > 0.7 for q in pts)

    def spot_ok(x, y):                    # room for a whole clump: nothing within 2 m of its base, up to 3 m high
        return clear([Vector((x, y, gh(x, y) + z)) for z in (0.3, 1.5, 3.0)]) and \
            (obst is None or all((h := obst.find_nearest(Vector((x, y, gh(x, y) + z))))[0] is None or h[3] > 2.0 for z in (0.3, 1.5, 3.0)))
    moved = []
    for i, (cx, cy) in enumerate(centres):
        if spot_ok(cx, cy): moved.append((cx, cy)); continue
        cand = [(cx + rr * math.cos(R(aa)), cy + rr * math.sin(R(aa))) for rr in (1.5, 3.0, 4.5, 6.0, 7.5, 9.0) for aa in range(0, 360, 30)]
        if near: cand.sort(key=lambda q: math.hypot(q[0] - near[0], q[1] - near[1]) + 0.5 * math.hypot(q[0] - cx, q[1] - cy))   # stay by the huts
        best = next(((x, y) for x, y in cand if spot_ok(x, y) and all(math.hypot(x - mx, y - my) > 3.0 for mx, my in moved)), (cx, cy))
        print(f"bamboo clump {i} moved off the structures by {math.hypot(best[0] - cx, best[1] - cy):.1f} m"); moved.append(best)
    for cx, cy in moved:
        n = rng.randint(18, 24)
        for k in range(n):
            for _try in range(10):        # re-aim a culm that would touch a structure; drop it after 10 tries
                a = rng.uniform(0, 2 * math.pi); r0 = 0.55 * math.sqrt(rng.random())
                bx, by = cx + r0 * math.cos(a), cy + r0 * math.sin(a); gz = gh(bx, by) - 0.05
                out = Vector((math.cos(a), math.sin(a), 0)) * (0.4 + r0)        # outer culms lean more
                out.rotate(Euler((0, 0, rng.uniform(-0.4, 0.4))))
                dead = rng.random() < 0.12
                H = rng.uniform(3.0, 4.5) if dead else rng.uniform(5.0, 8.5)
                lean, arch = rng.uniform(0.08, 0.2) * out.length, rng.uniform(0.15, 0.35) * out.length
                r_base = rng.uniform(0.028, 0.045)
                d = out.normalized() if out.length > 1e-4 else Vector((1, 0, 0))

                def P_(t, bx=bx, by=by, gz=gz, d=d, H=H, lean=lean, arch=arch):   # rises, leans out, arches over
                    return Vector((bx, by, gz)) + d * H * (lean * t + arch * t ** 3) + Vector((0, 0, H * (t - 0.18 * arch * t ** 4)))
                if clear([P_(i / 20) for i in range(1, 21)]): break
            else:
                skipped += 1; continue
            t, prev = 0.0, P_(0.0)
            while t < 1.0:
                t1 = min(1.0, t + rng.uniform(0.25, 0.4) / H * (0.7 + 0.6 * t))
                q = P_(t1); rad = r_base * (1 - 0.7 * t1) + 0.004
                (dd if dead else cu).rod(prev, q, rad, 8)
                if t1 < 1.0:
                    nd.rod(q - (q - prev).normalized() * 0.012, q + (q - prev).normalized() * 0.012, rad * 1.18, 8)
                    if not dead and t1 > 0.45 and rng.random() < 0.9:                # branch with a leaf spray
                        for _b in range(rng.randint(2, 3)):
                            bd = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.0, 0.5))) + d * 0.5
                            bd.normalize(); e = q + bd * rng.uniform(0.3, 0.65)
                            if not clear([e, (q + e) / 2]): continue
                            br.rod(q, e, 0.005, 4)
                            for _l in range(rng.randint(7, 11)):
                                u = rng.uniform(0.3, 1.0); pp = q + (e - q) * u
                                ld = bd + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(-0.4, 0.1)))
                                leaf(pp, ld)
                prev, t = q, t1
            if not dead:                                                            # a tuft at the tip
                for _l in range(rng.randint(9, 14)):
                    leaf(prev, d + Vector((rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), rng.uniform(-0.6, 0.2))))
        for _k in range(5):                                                         # leaf litter round the base
            la = rng.uniform(0, 2 * math.pi); lr = rng.uniform(0.2, 1.1)
            lx, ly = cx + lr * math.cos(la), cy + lr * math.sin(la)
            lt.cyl(rng.uniform(0.25, 0.5), 0.02, (lx, ly, gh(lx, ly) + 0.01), seg=10)
    print("bamboo culms dropped (no clear line past the structures):", skipped)
    for prt in (cu, nd, dd, br, lf, lt): prt.done()


def walkway():
    top = collection("PWM_B09_CoveredWalkway")
    rt = root(top, "B09_Walkway_Root_(site_coords)", 0, 0, 0, z=0.0)
    pts = []
    i = 0
    while f"B09_{i}" in P:
        r = P[f"B09_{i}"]; pts.append(Vector((float(r["model_x"]), float(r["model_y"]), 0))); i += 1
    half, eave, ridge = 1.6, 2.4, 3.4
    # the first surveyed vertex lies inside the B08 toilet block: start the walkway at the block's wall instead
    bx, by, brot = loc_of("B08"); cb, sb = math.cos(R(brot)), math.sin(R(brot))
    def in_b08(px, py, m=0.15):
        lx, ly = (px - bx) * cb + (py - by) * sb, -(px - bx) * sb + (py - by) * cb
        return abs(lx) < 4 + m and abs(ly) < 2 + m
    a0, a1 = pts[0], pts[1]; u0 = (a1 - a0).normalized(); n0 = Vector((-u0.y, u0.x, 0)); tt = 0.0
    while tt < (a1 - a0).length - 1 and any(in_b08(*(a0 + u0 * tt + n0 * w)[:2]) for w in (-1.95, -1.0, 0, 1.0, 1.95)): tt += 0.1
    if tt > 0: pts[0] = a0 + u0 * tt; print("walkway start trimmed by %.1f m at the toilet block" % tt)
    r29x, r29y, r29rot, _, r29_si, r29_along = r29_placement()
    fd = Vector((math.sin(math.radians(r29rot)), -math.cos(math.radians(r29rot)), 0))      # R29 local -y (facing the walkway)
    fside = Vector((-fd.y, fd.x, 0)); fc = Vector((r29x, r29y, 0)) + fd * R29_FACADE_FRONT
    r29_ends = (fc - fside * 3.0, fc + fside * 3.0)
    deck = Part(top, "B09_ConcreteDeck", pal["paving"], rt)
    pil = Part(top, "B09_ConcretePillars", M("GreenGreyRender", (0.3, 0.36, 0.32), 0.8), rt)
    post = Part(top, "B09_TimberPosts_Frame", pal["timber"], rt)
    roof = Part(top, "B09_RoofSheets", M("DarkCorrugated", (0.12, 0.11, 0.1), 0.6, 0.3), rt)
    par = Part(top, "B09_GardenParapet", pal["concrete"], rt)
    lan = Part(top, "B09_HangingLanterns", pal["brass"], rt, smooth=True)
    wall = Part(top, "B11_RubbleRetainingWall", pal["rubble"], rt)
    total = 0.0; bay = 0; pil_t = {}
    B11_ALONG = 5.0          # P12: the hillside steps start about 5 m past the P12 camera (vertex 6), not at it
    for si in range(len(pts) - 1):
        a, b = pts[si], pts[si + 1]; d = b - a; Ls = d.length; u = d.normalized(); n = Vector((-u.y, u.x, 0))
        ang = math.atan2(u.y, u.x); mid = (a + b) / 2
        deck.box((Ls + 0.3, 2 * half + 0.2, 0.15), (mid.x, mid.y, 0.075), (0, 0, ang))
        par.box((Ls, 0.2, 0.25), (mid.x + n.x * (half + 0.1), mid.y + n.y * (half + 0.1), 0.125), (0, 0, ang))   # low kerb (P10)
        for s in (-1, 1):  # eave beams + roof sheets
            e = Vector((n.x * s * half, n.y * s * half, 0))
            post.beam((a.x + e.x, a.y + e.y, eave), (b.x + e.x, b.y + e.y, eave), 0.12, 0.18)
            o = Vector((n.x * s * (half + 0.35), n.y * s * (half + 0.35), 0))
            roof.quad([(a.x + o.x, a.y + o.y, eave - 0.1), (b.x + o.x, b.y + o.y, eave - 0.1), (b.x, b.y, ridge + 0.08), (a.x, a.y, ridge + 0.08)])
        post.beam((a.x, a.y, ridge), (b.x, b.y, ridge), 0.12, 0.18)
        if 3 <= si <= 6:   # hill-side rubble retaining wall (opened where the #29 tunnel facade stands)
            off = -(half + 1.0)
            gaps = []                                 # every wall run the R29 facade touches gets an opening
            wl_a = a + n * off; dpar = (b - a)
            if abs((fc - wl_a).dot(n)) < 1.5:
                ts = sorted(((e - a).dot(u)) for e in r29_ends)
                if ts[1] > -0.5 and ts[0] < Ls + 0.5: gaps = [(ts[0] - 0.1, ts[1] + 0.1)]
            if si == 6: gaps.append((B11_ALONG - 0.9, B11_ALONG + 0.9))   # B11 hillside steps pass through the wall here
            for g0, g1 in [(lo_, hi_) for lo_, hi_ in _wall_spans(-0.2, Ls + 0.2, gaps)]:
                cpos = a + u * ((g0 + g1) / 2)
                wall.box((g1 - g0, 0.6, 1.8), (cpos.x + n.x * off, cpos.y + n.y * off, 0.9), (0, 0, ang))
        t = (2.4 - total % 2.4) % 2.4
        while t <= Ls:
            p = a + u * t; pil_t.setdefault(si, []).append(t)
            for s in (-1, 1):
                q = p + n * s * half
                pil.boxz((0.3, 0.3, 0.15), (q.x, q.y, 0.15), (0, 0, ang))         # low plinth (P07-P13: no tall pillars)
                post.boxz((0.18, 0.18, eave - 0.3), (q.x, q.y, 0.3), (0, 0, ang))
                post.beam((q.x, q.y, eave), (p.x, p.y, ridge), 0.08, 0.14)
            post.beam((p.x + n.x * half, p.y + n.y * half, eave), (p.x - n.x * half, p.y - n.y * half, eave), 0.08, 0.14)
            if bay % 3 == 1:
                lan.cyl(0.14, 0.32, (p.x, p.y, ridge - 0.55), seg=10); lan.cyl(0.25, 0.04, (p.x, p.y, ridge - 0.36), seg=16)
                post.rod((p.x, p.y, ridge - 0.34), (p.x, p.y, ridge), 0.01)
            bay += 1; t += 2.4
        total += Ls
    for prt in (deck, pil, post, roof, par, lan, wall): prt.done()
    # B11 steps up through the wall near P12 (vertex 6)
    a, b = pts[6], pts[7]; u = (b - a).normalized(); n = Vector((-u.y, u.x, 0)); ang = math.atan2(u.y, u.x)
    a = a + u * B11_ALONG
    st = Part(top, "B11_StepsUpHillside", NM("GraniteStepStone", (0.34, 0.33, 0.31), (0.52, 0.5, 0.47), 6, 0.6, 0.9), rt)
    ztop = ground_z(a.x, a.y) + 0.15                     # walkway deck level at the vertex
    for k in range(40):                                  # 0.2 m risers, 0.3 m treads, until the step reaches the ground
        q = a + n * -(half + 0.25 + k * 0.3); g = ground_z(q.x, q.y)
        zt = ztop + 0.2 * (k + 1)
        if k > 0 and zt - 0.2 >= g + 0.05: break
        zb = min(g, zt) - 0.4
        st.box((1.2, 0.3, zt - zb), (q.x, q.y, zb + (zt - zb) / 2), (0, 0, ang))
        last_k = k
    st.done(); _B11_FOOT = (a.copy(), ztop)
    ck = Part(top, "B11_HillsideCheekWalls", pal["rubble"], rt)              # the steps are cut into the retained hillside
    for k in range(last_k + 1):
        q = a + n * -(half + 0.25 + k * 0.3)
        for sd in (-0.75, 0.75):
            p_ = q + u * sd; g = ground_z(p_.x, p_.y) + 0.15; zt = ztop + 0.2 * (k + 1)
            if g > zt - 0.1: ck.box((0.3, 0.32, g - (zt - 0.5)), (p_.x, p_.y, (zt - 0.5) + (g - (zt - 0.5)) / 2), (0, 0, ang))
    ck.done()
    c0 = a + n * -(half + 0.1); c1 = a + n * -(half + 0.4 + last_k * 0.3)
    cc = (c0 + c1) / 2; ln_ = (c1 - c0).length
    cut = Part(top, "B11_StepsCut_OpenCut", pal["rubble"], rt)
    cut.box((1.5, ln_, 0.05), (cc.x, cc.y, ztop - 0.5), (0, 0, math.atan2(n.y, n.x) - math.pi / 2)); cut.done()
    # B10 site-map board
    x, y, rot = loc_of("B10")
    from ground import site_height as _sh10        # the final ground (pads, cuts) under the lower leg, not the raw SRTM height
    _c10, _s10 = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    z10 = min(_sh10(x + dx * _c10, y + dx * _s10) for dx in (-1.3, 1.3))
    r10 = root(top, "B10_SiteMapBoard_Root", x, y, rot, z=z10)
    info_board(top, r10, "B10_SiteMapBoard", (0, 0, 0.9), 0.0, 2.5, 1.8, M("MapBoardBack", (0.05, 0.25, 0.28), 0.6))
    site_map_panel(top, r10, "B10_SiteMapBoard", Matrix.Translation((0, -0.02, 1.8)), 2.4, 1.7)
    site_map_panel(top, r10, "B10_SiteMapBoardBack", Matrix.Translation((0, 0.02, 1.8)) @ Matrix.Rotation(math.pi, 4, 'Z'), 2.4, 1.7)
    # B13 garden huts (attap) on the garden side
    x, y, rot = loc_of("B13")
    for k, (dx, dy) in enumerate(((0, 0), (-3.5, 2.5))):
        r13 = root(top, f"B13_GardenHut_{k + 1}_Root", x + dx, y + dy, rot + 10 * k)
        h = Part(top, f"B13_GardenHut_{k + 1}_Frame", pal["timber_light"], r13)
        for sx in (-0.9, 0.9):
            for sy in (-0.65, 0.65): h.boxz((0.08, 0.08, 1.3), (sx, sy, 0))
        h.box((1.9, 1.4, 0.06), (0, 0, 0.4)); h.done()
        rf = Part(top, f"B13_GardenHut_{k + 1}_AttapRoof", pal["attap"], r13); gable_roof(rf, 1.9, 1.4, 1.3, 2.0, 0.25, 0.08); rf.done()
    # exhibits along the first segments: hanging flags (G009, 2019) and, on the hill side, one continuous glazed display
    # cabinet per segment (P07, P07b, P08: a long glass-fronted case, not separate boards on legs). The uniform mannequins
    # that stood along the garden edge are gone: Street View (2013) shows none there, and G009's uniforms are in the cases.
    fl_r = Part(top, "B09_Exhibit_HangingFlags_Red", M("FlagRedWhite", (0.7, 0.08, 0.06), 0.7), rt)
    fl_b = Part(top, "B09_Exhibit_HangingFlags_Blue", M("FlagBlue", (0.08, 0.15, 0.45), 0.7), rt)
    cab = Part(top, "B09_DisplayCabinet_Timber", pal["timber"], rt)
    cgl = Part(top, "B09_DisplayCabinet_Glass", M("DisplayGlass", (0.6, 0.7, 0.72), 0.05, 0.0, 0.3), rt)
    cbk = Part(top, "B09_DisplayCabinet_BackPanel", pal["sign_paper"], rt)
    ex_anchor = []          # (x, y) of each flag and print: every exhibit is lifted as one rigid piece (see below)
    nb_frames = []
    CI, CO = 0.95, 1.33     # cabinet front (glass) and back, measured from the centre line towards the hill side
    for si in range(0, 3):
        a, b = pts[si], pts[si + 1]; u = (b - a).normalized(); n = Vector((-u.y, u.x, 0)); ang = math.atan2(u.y, u.x); Ls = (b - a).length
        t = 1.2
        while t < Ls - 0.5:
            p = a + u * t
            (fl_r if int(t) % 2 == 0 else fl_b).box((0.9, 0.02, 0.6), (p.x, p.y, 2.7), (0, 0, ang)); ex_anchor.append(p.xy)
            t += 3.6
        c0, c1 = 0.8, Ls - 0.8
        if c1 - c0 > 1.5:
            cm = a + u * ((c0 + c1) / 2); Lc = c1 - c0
            for dd_, ww_, z0_, hh_ in ((-(CI + CO) / 2, CO - CI, 0.1, 0.75), (-(CI + CO) / 2, CO - CI, 1.95, 0.08)):
                q_ = cm + n * dd_; cab.boxz((Lc, ww_, hh_), (q_.x, q_.y, z0_), (0, 0, ang))           # base and top cap
            for e_ in (c0, c1):                                                                       # end posts
                q_ = a + u * e_ - n * ((CI + CO) / 2); cab.boxz((0.06, CO - CI, 1.95), (q_.x, q_.y, 0.1), (0, 0, ang))
            q_ = cm - n * CI; cgl.boxz((Lc, 0.01, 1.1), (q_.x, q_.y, 0.85), (0, 0, ang))
            q_ = cm - n * (CO - 0.02); cbk.boxz((Lc, 0.02, 1.1), (q_.x, q_.y, 0.85), (0, 0, ang))
            pt_ = pil_t.get(si, [])
            mids = [(t0 + t1) / 2 for t0, t1 in zip(pt_, pt_[1:]) if c0 + 0.8 <= (t0 + t1) / 2 <= c1 - 0.8]
            for tm in mids:
                r_ = a + u * tm - n * (CO - 0.035)
                nb_frames.append(Matrix.Translation((r_.x, r_.y, 1.4)) @ Matrix.Rotation(ang + math.pi, 4, 'Z') @ Matrix.Translation((0, -0.0, 0)))
                ex_anchor.append(r_.xy)
    for prt in (fl_r, fl_b, cab, cgl, cbk): prt.done()
    # P07: "Welcome to MALAYA - You Are Back" board hung under the ridge, a teal-painted post, red banners on the garden
    # eave, timber benches on the garden side, red arrows painted on the deck
    a, b = pts[1], pts[2]; u = (b - a).normalized(); n = Vector((-u.y, u.x, 0)); ang = math.atan2(u.y, u.x)
    wp = a + u * 2.0
    ws = Part(top, "B09_Exhibit_WelcomeMalayaSign", M("WelcomeSignCream", (0.85, 0.8, 0.62), 0.6), rt); ws.box((1.8, 0.04, 0.42), (wp.x, wp.y, 2.62), (0, 0, ang + math.pi / 2)); ws.done()
    ex_anchor.append(wp.xy)
    for sd_ in (-0.023, 0.023):
        fm_ = Matrix.Translation((wp.x, wp.y, 2.62)) @ Matrix.Rotation(ang + math.pi / 2 + (math.pi if sd_ > 0 else 0), 4, 'Z') @ Matrix.Translation((0, -0.023, 0))
        face_text(top, rt, f"B09_Exhibit_WelcomeMalayaSign_Text{'B' if sd_ > 0 else 'A'}", fm_,
                  [("WELCOME TO MALAYA", 0.11, (0, 0.07), 'CENTER', load_font("Arial Bold.ttf"), 1.7),
                   ("YOU ARE BACK", 0.08, (0, -0.1), 'CENTER', load_font("Arial Bold.ttf"), 1.7)], pal["sign_red"], res=4)
    tp = Part(top, "B09_Exhibit_TealPillar", pal["teal"], rt)
    q_ = a - n * half; tp.boxz((0.3, 0.3, 2.3), (q_.x, q_.y, 0.15), (0, 0, ang)); tp.done(); ex_anchor.append(q_.xy)
    bnr = Part(top, "B09_Exhibit_RedBanners", M("BannerRed", (0.55, 0.04, 0.04), 0.7), rt)
    bch = Part(top, "B09_Exhibit_TimberBenches", pal["timber_light"], rt)
    for si in range(0, 4):
        a, b = pts[si], pts[si + 1]; u = (b - a).normalized(); n = Vector((-u.y, u.x, 0)); ang = math.atan2(u.y, u.x)
        pt_ = pil_t.get(si, [])
        for k_, (t0, t1) in enumerate(zip(pt_, pt_[1:])):
            tm = (t0 + t1) / 2
            if si < 2 and k_ % 2 == 0:
                q_ = a + u * tm + n * (half - 0.05); bnr.box((0.5, 0.02, 1.1), (q_.x, q_.y, 1.75), (0, 0, ang)); ex_anchor.append(q_.xy)
            if k_ % 3 == 1:
                q_ = a + u * tm + n * (half - 0.35)
                bch.box((1.5, 0.36, 0.05), (q_.x, q_.y, 0.47), (0, 0, ang))
                for e_ in (-0.6, 0.6):
                    w_ = q_ + u * e_; bch.boxz((0.07, 0.3, 0.45), (w_.x, w_.y, 0.0), (0, 0, ang))
                ex_anchor.append(q_.xy)
    bnr.done(); bch.done()
    arr = Part(top, "B09_DeckArrows_Paint", M("ArrowRedPaint", (0.55, 0.06, 0.05), 0.8), rt)
    for si in range(len(pts) - 1):
        a, b = pts[si], pts[si + 1]; u = (b - a).normalized(); n = Vector((-u.y, u.x, 0)); Ls = (b - a).length
        t = 2.0
        while t < Ls - 1.0:
            c_ = a + u * t
            tip, l_, r_, tl = c_ + u * 0.35, c_ - u * 0.1 + n * 0.28, c_ - u * 0.1 - n * 0.28, c_ - u * 0.45
            arr.quad([(l_.x, l_.y, 0.152), (tip.x, tip.y, 0.152), (r_.x, r_.y, 0.152), (c_.x, c_.y, 0.152)])
            s0, s1 = c_ - u * 0.02 + n * 0.07, c_ - u * 0.02 - n * 0.07
            arr.quad([(s0.x, s0.y, 0.152), (s1.x, s1.y, 0.152), (tl.x - n.x * 0.07, tl.y - n.y * 0.07, 0.152), (tl.x + n.x * 0.07, tl.y + n.y * 0.07, 0.152)])
            t += 7.0
    arr.done()
    # titles of the walkway's timeline / exhibit boards, as read in the reference videos (VIDEO_NOTES.md); body text unknown
    NB_TITLES = ["Bombing of Singapore", "The Fall of Malaya", "Siam-Burma Death Railway", "Fat Man and Little Boy"]
    _bold = load_font("Arial Bold.ttf")
    _pr = Part(top, "B09_Exhibit_NoticeBoards_PrintLines", M("PrintedTextGrey", (0.35, 0.35, 0.35), 0.8), rt)
    _ph = Part(top, "B09_Exhibit_NoticeBoards_Photos", M("PrintedPhotoSepia", (0.36, 0.31, 0.24), 0.8), rt)
    for k_, fr_nb in enumerate(nb_frames):
        t_ = NB_TITLES[k_ % len(NB_TITLES)].upper()
        face_text(top, rt, f"B09_Exhibit_NoticeBoard_{k_}_Text", fr_nb, [(t_, 0.07, (0, 0.42), 'CENTER', _bold, 1.3)], pal["dark"], res=4)
        for c_ in range(3): rd._face_box(_ph, fr_nb, 0.36, 0.32, -0.44 + c_ * 0.44, 0.12)
        rd.print_lines(_pr, fr_nb, -0.63, 0.63, -0.12, 7, gap=0.045, h=0.014)
    _pr.done(); _ph.done()
    # bamboo clumps and gravel beds round the attap huts (Tye 2013 photo)
    x13, y13, _ = loc_of("B13")
    gv = Part(top, "B13_GravelBed", NM("Gravel", (0.45, 0.43, 0.4), (0.7, 0.68, 0.64), 40, 0.5, 0.95), rt)
    gv.box((9, 7, 0.05), (x13 - 1.5, y13 + 1.2, ground_z(x13, y13) + 0.03), (0, 0, R(-35))); gv.done()
    bamboo_clumps(top, rt, ((x13 + 3, y13 - 2), (x13 - 5, y13 + 4), (x13 + 1, y13 + 5)), near=(x13, y13))
    for _ in range(126): random.random()          # keep the shared random sequence as it was for everything built after
    bpy.context.view_layer.update()
    from ground import mesh_height as _mh, PADS as _pads      # drape on the terrain MESH itself, so the deck lies on what you see
    from ground import site_height as _sh
    def _walk_h(x, y):
        """terrain height for the walkway. In front of tunnel #29 the 2 m height grid behind mesh_height has nodes on the
        earth mound over the tunnel, which lifted the deck into a 1.5 m spike at the portal (fixed 30 Nov 2026), so there the
        exact site height is used; a point behind the facade takes the ground 0.4 m in front of it."""
        hf = _mh if _pads else ground_z
        p = Vector((x, y, 0)); dd = (p - fc).dot(fd)
        if dd < 3.0 and abs((p - fc).dot(fside)) < 4.0:
            if dd < 0.4: p = p + fd * (0.4 - dd)
            return _sh(p.x, p.y) if _pads else hf(p.x, p.y)
        return hf(x, y)
    # LEVEL WALKWAY (3 Dec 2026; user: "the concrete path with roof seemed tilted"; P07b, P10, P12). The real deck is level
    # from side to side and slopes gently along its length, and the roof ridge runs straight. Draping every vertex on the
    # hillside under it tilted the deck 14-34 % sideways (up to 1.1 m across 3.2 m) and put 0.6 m humps in it. Every
    # walkway part now rises by ONE height per station s along the centre line: the terrain under the centre line,
    # smoothed over about 9 m, pinned at the start, at the #29 tunnel threshold and, for the last segment (P13, into the
    # B14 courtyard), an even slope down to the courtyard asphalt. The ground is cut open under the deck and kerbs close
    # both edges (they hold back the bank on the hill side and drop to the ground on the garden side).
    _walk_h_terrain = _walk_h
    _gh = _mh if _pads else ground_z
    segL = [(b_ - a_).length for a_, b_ in zip(pts, pts[1:])]; S_ = [0.0]
    for L_ in segL: S_.append(S_[-1] + L_)
    def _station(x, y):
        best_ = None
        for i_, (a_, b_) in enumerate(zip(pts, pts[1:])):
            d_ = b_ - a_; t_ = max(0.0, min(1.0, ((x - a_.x) * d_.x + (y - a_.y) * d_.y) / d_.length_squared))
            dist_ = (a_.x + d_.x * t_ - x) ** 2 + (a_.y + d_.y * t_ - y) ** 2
            if best_ is None or dist_ < best_[0] - 1e-9: best_ = (dist_, S_[i_] + t_ * segL[i_])
        return best_[1]
    def _at(s):
        s = max(0.0, min(S_[-1], s))
        for i_ in range(len(segL)):
            if s <= S_[i_ + 1] or i_ == len(segL) - 1: return pts[i_] + (pts[i_ + 1] - pts[i_]) * ((s - S_[i_]) / segL[i_])
    NS_ = int(S_[-1] / 0.5) + 1; DS_ = S_[-1] / NS_
    raw_ = [_walk_h_terrain(_at(k * DS_).x, _at(k * DS_).y) for k in range(NS_ + 1)]
    W_ = 9                                                     # +-9 samples of 0.5 m, applied twice: a smooth 18 m window
    sm_ = raw_
    for _pass in range(2):
        sm_ = [sum(sm_[max(0, k - W_):k + W_ + 1]) / len(sm_[max(0, k - W_):k + W_ + 1]) for k in range(NS_ + 1)]
    def _lerp(tab, s):
        f_ = max(0.0, min(NS_, s / DS_)); k_ = min(NS_ - 1, int(f_)); return tab[k_] + (tab[k_ + 1] - tab[k_]) * (f_ - k_)
    _sR = _station(fc.x, fc.y)                                 # #29 tunnel threshold: the deck meets it exactly
    PIN_ = [(0.0, _lerp(raw_, 0.0)), (_sR, _lerp(raw_, _sR))]
    def _corr(s):                                              # pin corrections fade out over 10 m either side
        return sum((v_ - _lerp(sm_, s0_)) * max(0.0, 1.0 - abs(s - s0_) / 10.0) for s0_, v_ in PIN_)
    _s7 = S_[-2]; _h7 = _lerp(sm_, _s7) + _corr(_s7)
    _b14 = [q for q in (_pads or []) if q[6].startswith("B14_Courtyard_Root")]
    _h8 = (_b14[0][5] - 0.1) if _b14 else _walk_h_terrain(pts[-1].x, pts[-1].y)
    def _prof(s):
        if s >= _s7: return _h7 + (_h8 - _h7) * min(1.0, (s - _s7) / max(1e-6, S_[-1] - _s7))
        return _lerp(sm_, s) + _corr(s)
    def _walk_h(x, y): return _prof(_station(x, y))
    _dev = [abs(_prof(k * DS_) - raw_[k]) for k in range(NS_ + 1)]
    print("walkway level profile: %.0f m, %.2f -> %.2f m, deck off the terrain by up to %.2f m" % (S_[-1], _prof(0), _prof(S_[-1]), max(_dev)))
    kb_h = Part(top, "B09_HillKerb", pal["rubble"], rt)           # hill side: the bank is held back at the deck edge
    kb_g = Part(top, "B09_GardenSkirt", pal["concrete"], rt)      # garden side: the deck edge drops to the ground
    for si in range(len(pts) - 1):
        a, b = pts[si], pts[si + 1]; u = (b - a).normalized(); n = Vector((-u.y, u.x, 0)); ang = math.atan2(u.y, u.x); Ls = segL[si]
        npc = max(1, int(math.ceil(Ls))); pl_ = Ls / npc
        for k in range(npc):
            c_ = a + u * (pl_ * (k + 0.5)); hc_ = _prof(S_[si] + pl_ * (k + 0.5))
            for s_, prt_ in ((-1, kb_h), (1, kb_g)):
                q_ = c_ + n * s_ * (half + 0.15)
                if s_ < 0 and abs((q_ - fc).dot(fside)) < 3.0 - pl_ / 2 + 0.05 and abs((q_ - fc).dot(fd)) < 1.5:   # whole pieces only
                    continue                                   # #29 tunnel portal: the facade holds the bank, the kerb opens
                r_ = max(_gh(q_.x + n.x * s_ * 0.1 * j_, q_.y + n.y * s_ * 0.1 * j_) for j_ in (-1, 0, 1)) - hc_   # ground at the edge
                zb_, zt_ = min(r_, 0.0) - 0.3, max(0.15, r_ + 0.08)
                prt_.box((pl_ + 0.06, 0.12, zt_ - zb_), (q_.x, q_.y, (zb_ + zt_) / 2), (0, 0, ang))
        oc_ = Part(top, f"B09_Deck_{si}_OpenCut", pal["paving"], rt)       # ground_pads.py: terrain cut under this segment
        oc_.quad([(q_.x, q_.y, 0.12) for q_ in (a + n * (half + 0.15), a - n * (half + 0.15), b - n * (half + 0.15), b + n * (half + 0.15))])
        oc_.done()
    kb_h.done(); kb_g.done()
    # #29 tunnel portal (user flaw "blocking_entrance", Dec 2026): the hill kerb used to run across the portal, 0.5 m in front
    # of the facade and up to 1.6 m high, with the bank's terrain showing in a notch. The kerb now opens along the facade
    # and a paved apron at deck level joins the deck edge to the facade, with its own terrain cut.
    ap_ = Part(top, "B09_R29Apron", pal["paving"], rt)
    apc_ = fc + fd * 0.3
    ap_.box((5.9, 0.62, 0.15), (apc_.x, apc_.y, 0.075), (0, 0, math.atan2(fside.y, fside.x))); ap_.done()
    oca_ = Part(top, "B09_R29Apron_OpenCut", pal["paving"], rt)
    oca_.quad([(q_.x, q_.y, 0.12) for q_ in (fc - fside * 2.95, fc + fside * 2.95, fc + fside * 2.95 + fd * 0.62, fc - fside * 2.95 + fd * 0.62)])
    oca_.done()
    # the B11 hillside steps were built before the profile existed (at the terrain + 0.15): move them to the deck level
    _b11a, _b11z = _B11_FOOT
    _dz11 = (_prof(_station(_b11a.x, _b11a.y)) + 0.15) - _b11z
    for nm_ in ("B11_StepsUpHillside", "B11_HillsideCheekWalls", "B11_StepsCut_OpenCut"):
        o_ = bpy.data.objects.get(nm_)
        if o_ is not None:
            for v_ in o_.data.vertices: v_.co.z += _dz11
    print("B11 steps moved by %+.2f m to the deck" % _dz11)
    # B10 stands on the deck (P09: its legs are 1.0-1.3 m from the centre line), so it takes the deck top, not the ground
    _r10 = bpy.data.objects.get("B10_SiteMapBoard_Root")
    if _r10 is not None:
        _p10 = _r10.matrix_world.translation
        _z10 = _prof(_station(_p10.x, _p10.y)) + 0.15
        print("B10 board on the deck: %+.2f m" % (_z10 - _r10.location.z)); _r10.location.z = _z10
    drape([o for o in top.objects if o.parent == rt and not o.name.startswith("B13_") and not o.name.startswith("B09_Exhibit_")
           and o.name not in ("B11_StepsUpHillside", "B11_HillsideCheekWalls", "B11_StepsCut_OpenCut", "B11_RubbleRetainingWall")], height=_walk_h)
    # the retaining wall stands on the walkway's level (P10: 1.5-2 m of coursed rubble with the slope above it). Draping it on
    # the hillside under its own line lifted it with the slope into a mossy cliff above the eaves. Each vertex now rises by
    # the deck height at the nearest point of the centre line.
    def _centre_h(wx, wy):
        best_ = None
        for a_, b_ in zip(pts, pts[1:]):
            d_ = b_ - a_; tt_ = max(0.0, min(1.0, ((wx - a_.x) * d_.x + (wy - a_.y) * d_.y) / d_.length_squared))
            f_ = a_ + d_ * tt_; dist_ = (f_.x - wx) ** 2 + (f_.y - wy) ** 2
            if best_ is None or dist_ < best_[0]: best_ = (dist_, f_)
        return _walk_h(best_[1].x, best_[1].y)
    wo = bpy.data.objects.get("B11_RubbleRetainingWall")
    if wo: drape([wo], height=_centre_h)
    # exhibits are rigid: each piece rises by the deck height at its own anchor (nearest flag / mannequin / board point), so a
    # board on the slope stays flat and upright. Draping them vertex by vertex, like the deck, bent the boards and their
    # lettering over the hillside. Board legs: the feet follow the deck under each foot, the tops stay with the board.
    def _rigid(o):
        if o.type != 'MESH': return
        mw = o.matrix_world; legs = o.name == "B09_Exhibit_NoticeBoardLegs"; cache = {}
        for v in o.data.vertices:
            w = mw @ v.co
            k = min(range(len(ex_anchor)), key=lambda i: (ex_anchor[i] - w.xy).length_squared)
            if k not in cache: cache[k] = _walk_h(ex_anchor[k].x, ex_anchor[k].y)
            v.co.z += _walk_h(w.x, w.y) if (legs and v.co.z < 0.6) else cache[k]
    for o in [o for o in top.objects if o.parent == rt and o.name.startswith("B09_Exhibit_")]: _rigid(o)
    # ENTRY RAMP (4 Dec 2026; user flaw "create_slab_so_player dont_have_to_jump"): the deck's first slab, at the toilet-block
    # end, stood 0.7-0.95 m above the ground in front of it, over a dark gap under the deck end; a visitor (who steps up at
    # most about 0.35 m) had to jump. A concrete ramp the width of the deck now runs from the deck top down to the ground,
    # with a rubble kerb holding the bank on the hill side and a skirt on the garden side, and an _OpenCut so the terrain
    # never pokes through it. Built after the drape, in absolute heights.
    a0_, a1_ = pts[0], pts[1]; u_ = (a1_ - a0_).normalized(); n_ = Vector((-u_.y, u_.x, 0)); ang_ = math.atan2(u_.y, u_.x)
    z_top = _prof(0.0) + 0.15                                  # deck top at its start
    e0 = a0_ - u_ * 0.15                                       # the deck's end face (the deck box overhangs by 0.15 m)
    def _g(p): return _gh(p.x, p.y)
    L_r = 2.0
    while L_r < 8.0 and z_top - min(_g(e0 - u_ * L_r + n_ * w_) for w_ in (0, half)) > 0.22 * L_r: L_r += 0.25   # slope <= 1:4.5
    L_r = min(L_r, 8.0)
    e1 = e0 - u_ * L_r; z_end = min(_g(e1 + n_ * w_) for w_ in (0, half)) + 0.02   # centre and garden side: the hill side is the bank
    if any(in_b08(*(e0 - u_ * t_ + n_ * w_)[:2], m=0.3) for t_ in (0.0, L_r / 2, L_r) for w_ in (-half - 0.2, 0, half + 0.2)):
        print("WARNING: walkway entry ramp touches the B08 toilet block")
    rp_ = Part(top, "B09_EntryRamp", pal["paving"], rt)
    NR = max(2, int(L_r / 0.5))
    W_r = half + 0.1
    def _rz(t_): return z_top + (z_end - z_top) * (t_ / L_r)
    base_ = min(_g(e0 - u_ * (L_r * k_ / NR) + n_ * w_) for k_ in range(NR + 1) for w_ in (-W_r, 0, W_r)) - 0.35
    for k_ in range(NR):                                       # one solid slice per 0.5 m: top on the ramp line, foot below ground
        t0_, t1_ = L_r * k_ / NR, L_r * (k_ + 1) / NR
        c_ = e0 - u_ * ((t0_ + t1_) / 2); zt_ = (_rz(t0_) + _rz(t1_)) / 2
        rp_.box((t1_ - t0_ + 0.02, 2 * W_r, zt_ - base_), (c_.x, c_.y, base_ + (zt_ - base_) / 2), (0, 0, ang_))
    bmr = rp_.bm                                               # tilt each slice's top to the ramp line, so it is a smooth slope
    for v_ in bmr.verts:
        if v_.co.z > base_ + 0.01:
            t_ = max(0.0, min(L_r, -(v_.co.xy - e0.xy).dot(u_.xy))); v_.co.z = _rz(t_)
    rp_.done()
    hk_ = Part(top, "B09_EntryRamp_HillKerb", pal["rubble"], rt)
    gs_ = Part(top, "B09_EntryRamp_GardenSkirt", pal["concrete"], rt)
    for k_ in range(NR):
        t0_, t1_ = L_r * k_ / NR, L_r * (k_ + 1) / NR; tm_ = (t0_ + t1_) / 2
        for s_, prt_ in ((-1, hk_), (1, gs_)):
            q_ = e0 - u_ * tm_ + n_ * s_ * (W_r + 0.06)
            gq = _g(q_); zr_ = _rz(tm_)
            zt_ = max(zr_ + 0.08, gq + 0.05) if s_ < 0 else zr_ + 0.08
            zb_ = min(gq, zr_) - 0.3
            old_ = set(prt_.bm.verts)
            prt_.box((t1_ - t0_ + 0.02, 0.12, zt_ - zb_), (q_.x, q_.y, (zb_ + zt_) / 2), (0, 0, ang_))
            for v_ in prt_.bm.verts:                           # this piece's top follows the ramp's slope (no steps along the
                if v_ in old_ or v_.co.z < (zb_ + zt_) / 2: continue   # kerb); chosen per piece, so no bottom corner is lifted
                t_ = max(0.0, min(L_r, -(v_.co.xy - e0.xy).dot(u_.xy))); zr_ = _rz(t_)
                v_.co.z = max(zr_ + 0.08, _g(e0 - u_ * t_ + n_ * s_ * (W_r + 0.06)) + 0.05) if s_ < 0 else zr_ + 0.08
    hk_.done(); gs_.done()
    oc_r = Part(top, "B09_EntryRamp_OpenCut", pal["paving"], rt)  # ground_pads.py: terrain cut under the ramp
    oc_r.quad([(q_.x, q_.y, z_end - 0.05) for q_ in (e0 + n_ * (W_r + 0.12), e0 - n_ * (W_r + 0.12), e1 - n_ * (W_r + 0.12), e1 + n_ * (W_r + 0.12))])
    oc_r.done()
    print("walkway entry ramp: %.2f m long, %.2f -> %.2f m (drop %.2f m)" % (L_r, z_top, z_end, z_top - z_end))
    # #29 portal, after the drape: the facade stands level (its floor at the root height) while the deck falls about 1 m
    # along it, so with the kerb opened the gap under the facade showed the sky. A concrete footing closes it, and steps
    # in the doorway climb from the deck to the threshold (risers <= 0.2 m; the viewer steps up at most about 0.35 m).
    z29 = r29_placement()[3]
    ft_ = Part(top, "B09_R29Footing", pal["concrete"], rt)
    k_ = -2.95
    while k_ < 2.95 - 1e-6:
        k1_ = min(2.95, k_ + 0.25)
        pm_ = fc + fside * ((k_ + k1_) / 2) + fd * 0.06; zb_ = _walk_h(pm_.x, pm_.y) + 0.15 - 0.1   # also under the door:
        if z29 - zb_ > 0.02:                                   # there its top is the last tread, level with the threshold
            ft_.box((k1_ - k_ + 0.01, 0.12, z29 - zb_), (pm_.x, pm_.y, (zb_ + z29) / 2), (0, 0, math.atan2(fside.y, fside.x)))
        k_ = k1_
    ft_.done()
    pd_ = fc + fd * 0.06; h0_ = _walk_h(pd_.x, pd_.y) + 0.15; rise_ = z29 - h0_
    nst_ = max(1, int(math.ceil(rise_ / 0.2)))
    st_ = Part(top, "B09_R29Steps", pal["concrete"], rt)
    for j_ in range(1, nst_):                                  # step j_ from the deck: top h0 + j * rise / n
        zt_ = h0_ + rise_ * j_ / nst_; d0_ = 0.1; d1_ = 0.12 + 0.28 * (nst_ - j_)   # nearer the facade = higher
        cp_ = fc + fd * ((d0_ + d1_) / 2)
        st_.box((1.6, d1_ - d0_, zt_ - (h0_ - 0.2)), (cp_.x, cp_.y, (zt_ + h0_ - 0.2) / 2), (0, 0, math.atan2(fside.y, fside.x)))
    st_.done()
    print("R29 portal: deck %.2f m, threshold %.2f m, %d risers of %.2f m" % (h0_, z29, nst_, rise_ / nst_))
    # EXIT RAMP (4 Dec 2026; user flaw "bloackage"): past the deck's last slab, at the B14 courtyard end, the terrain rose in a
    # ridge up to 0.9 m above the deck before it fell to the courtyard's paving, so the walkway ended against a bank of
    # earth. A paved link the width of the deck now runs from the deck end to the courtyard, cut through the ridge, with a
    # rubble kerb on each side holding the earth back. Built after the drape, in absolute heights.
    b0_, b1_ = pts[-2], pts[-1]; ux_ = (b1_ - b0_).normalized(); nx_ = Vector((-ux_.y, ux_.x, 0)); angx_ = math.atan2(ux_.y, ux_.x)
    x0_ = b1_ + ux_ * 0.15                                     # the deck's end face
    zx0_ = _prof(S_[-1]) + 0.15                                # deck top at its end
    zx1_ = (_b14[0][5] if _b14 else zx0_ - 0.15) + 0.02        # courtyard paving
    Lx_ = 1.0
    while Lx_ < 8.0 and any(_gh(*(x0_ + ux_ * Lx_ + nx_ * w_)[:2]) > zx1_ + 0.05 for w_ in (-half, 0, half)): Lx_ += 0.25
    Lx_ += 0.5                                                 # half a metre onto the courtyard
    Wx_ = half + 0.1
    def _xz(t_): return zx0_ + (zx1_ - zx0_) * min(1.0, t_ / Lx_)
    xr_ = Part(top, "B09_ExitRamp", pal["paving"], rt)
    NX_ = max(2, int(math.ceil(Lx_ / 0.5)))
    for k_ in range(NX_):
        t0_, t1_ = Lx_ * k_ / NX_, Lx_ * (k_ + 1) / NX_; c_ = x0_ + ux_ * ((t0_ + t1_) / 2); zt_ = (_xz(t0_) + _xz(t1_)) / 2
        xr_.box((t1_ - t0_ + 0.02, 2 * Wx_, 0.4), (c_.x, c_.y, zt_ - 0.2), (0, 0, angx_))
    xr_.done()
    xk_ = Part(top, "B09_ExitRamp_Kerb", pal["rubble"], rt)
    NK_ = max(1, int(math.ceil(Lx_ / 1.0)))                    # about 1 m pieces: shorter, taller ones count as slender
    for k_ in range(NK_):                                      # posts in check 12 (FEET) and fail as buried
        t0_, t1_ = Lx_ * k_ / NK_, Lx_ * (k_ + 1) / NK_; tm_ = (t0_ + t1_) / 2
        for s_ in (-1, 1):
            q_ = x0_ + ux_ * tm_ + nx_ * s_ * (Wx_ + 0.06)
            gs_ = [_gh(*(x0_ + ux_ * t_ + nx_ * s_ * (Wx_ + w_))[:2]) for t_ in (t0_, tm_, t1_) for w_ in (0.06, 0.3)]
            zt_ = max(_xz(tm_) + 0.08, max(gs_) + 0.05); zb_ = min(min(gs_), _xz(tm_)) - 0.3
            xk_.box((t1_ - t0_ + 0.02, 0.12, zt_ - zb_), (q_.x, q_.y, (zb_ + zt_) / 2), (0, 0, angx_))
    xk_.done()
    ocx_ = Part(top, "B09_ExitRamp_OpenCut", pal["paving"], rt)  # ground_pads.py: terrain cut under the link
    x1_ = x0_ + ux_ * Lx_; xb_ = x0_ - ux_ * 1.5                # back under the deck's last slab too (terrain poked through it)
    ocx_.quad([(q_.x, q_.y, min(zx0_, zx1_) - 0.05) for q_ in (xb_ + nx_ * (Wx_ + 0.12), xb_ - nx_ * (Wx_ + 0.12), x1_ - nx_ * (Wx_ + 0.12), x1_ + nx_ * (Wx_ + 0.12))])
    ocx_.done()
    print("walkway exit ramp: %.2f m long, %.2f -> %.2f m" % (Lx_, zx0_, zx1_))
    finish(top, os.path.join(OUT, "penang_war_museum_B09_walkway.blend"), "B09 covered walkway + B10 board + B11 wall/steps + B13 huts")


# =============================================================== B14 courtyard
def courtyard():
    top = collection("PWM_B14_Courtyard")
    x, y, rot = loc_of("B14")
    rt = root(top, "B14_Courtyard_Root", x, y, rot)
    s = Part(top, "B14_AsphaltCourt", pal["asphalt"], rt); s.box((20, 15, 0.06), (0, 0, 0.03)); s.done()
    pg = Part(top, "B14_SteelPergola", pal["steel"], rt)
    for xx in (-7.5, -2.5, 2.5, 7.5):
        for yy in (-5, 0, 5): pg.boxz((0.12, 0.12, 3.6), (xx, yy, 0))
    for yy in (-5, 0, 5): pg.box((15.2, 0.1, 0.12), (0, yy, 3.6))
    for xx in (-7.5, -2.5, 2.5, 7.5): pg.box((0.1, 10.2, 0.12), (xx, 0, 3.6))
    for k in range(-7, 8):                                     # light steel slats every metre: the frame reads as a pergola
        if k * 1.0 not in (-7.5, -2.5, 2.5, 7.5): pg.box((0.05, 10.2, 0.05), (k * 1.0, 0, 3.69))
    pg.done()
    # vine canopy (P13, P14): a woody tangle of leaves over the steel slats, sky showing through, vines trailing down.
    # Flattened spheres read as hovering green slabs ("is this trees", "what is this green thing", Dec 2026): it is now
    # thousands of small leaves, each a tilted card in one of three greens, gathered in clumps along the steel, and
    # trailing vines are chains of leaves on a thin stem.
    rv = random.Random(1414)
    greens = [M("VineLeafDark", (0.05, 0.14, 0.04), 0.7), M("VineLeafMid", (0.1, 0.24, 0.06), 0.7),
              M("VineLeafYellow", (0.2, 0.3, 0.08), 0.7)]
    vparts = [Part(top, f"B14_VineCanopy_{k}", g_, rt) for k, g_ in enumerate(greens)]
    td = Part(top, "B14_VineTendrils_HangingRope", M("VineStemBrown", (0.12, 0.09, 0.05), 0.9), rt)   # "Rope": hangs (check 12)
    def leaf(cx, cy, cz, s):
        """one leaf: a pointed oval card, both sides (the export keeps one-sided faces), random tilt and heading"""
        a_ = rv.uniform(0, 2 * math.pi); t_ = rv.uniform(-0.9, 0.9); ca, sa = math.cos(a_), math.sin(a_)
        ux, uy, uz = ca * math.cos(t_), sa * math.cos(t_), math.sin(t_)
        vx, vy = -sa, ca
        pts_ = [(-0.5, 0.0), (0.0, -0.22), (0.5, 0.0), (0.0, 0.22)]
        P_ = [(cx + (ux * p * s) + vx * q * s, cy + (uy * p * s) + vy * q * s, cz + uz * p * s) for p, q in pts_]
        prt = vparts[rv.randrange(3)]
        prt.bm.faces.new([prt.bm.verts.new(p) for p in P_]); prt.bm.faces.new([prt.bm.verts.new(p) for p in reversed(P_)])
    for k in range(300):                                       # clumps along the main beams and the slats
        if rv.random() < 0.55:
            xx = rv.choice((-7.5, -2.5, 2.5, 7.5)) + rv.uniform(-0.3, 0.3); yy = rv.uniform(-5.2, 5.2)
        else:
            xx = rv.uniform(-7.6, 7.6); yy = rv.choice((-5, 0, 5)) + rv.uniform(-0.4, 0.4) if rv.random() < 0.5 else rv.uniform(-5.0, 5.0)
        rc_ = rv.uniform(0.35, 0.8)                            # fewer, larger leaves: covers more for the 20 MB phone model
        for _ in range(rv.randint(10, 16)):
            leaf(xx + rv.uniform(-rc_, rc_), yy + rv.uniform(-rc_, rc_), 3.72 + rv.uniform(-0.12, 0.25), rv.uniform(0.2, 0.36))
        if rv.random() < 0.22:                                 # a vine trailing from this clump
            L_ = rv.uniform(0.6, 1.8); dx_, dy_ = rv.uniform(-0.2, 0.2), rv.uniform(-0.2, 0.2)
            td.rod((xx, yy, 3.62), (xx + dx_, yy + dy_, 3.62 - L_), 0.008, 4)
            for j in range(int(L_ / 0.15)):
                f_ = (j + 0.5) * 0.15 / L_
                leaf(xx + dx_ * f_ + rv.uniform(-0.05, 0.05), yy + dy_ * f_ + rv.uniform(-0.05, 0.05), 3.62 - L_ * f_, rv.uniform(0.08, 0.14))
    for p_ in vparts: p_.done(recalc=False)
    td.done()
    # replica of the senior British Army residence: the dark timber tiered model at the courtyard entry, left of the path
    # (P13: about 8 m ahead-left of the walkway end; P14: about 3 m left). It was 2.3 x 2 m on the far side; now 1.6x larger.
    RC, RK = (4.1, -4.0), 1.6
    def rp(lx, ly, lz=0.0): return (RC[0] + (lx - 6) * RK, RC[1] + (ly - 5.5) * RK, lz * RK)
    def rs(sx, sy, sz): return (sx * RK, sy * RK, sz * RK)
    fm = Part(top, "B14_Replica_SeniorBritishArmyResidence", pal["timber"], rt)
    fm.boxz(rs(1.8, 0.9, 0.85), rp(6, 5.5, 0.1)); fm.boxz(rs(1.6, 0.8, 0.7), rp(6, 5.5, 0.95)); fm.boxz(rs(1.1, 0.7, 0.55), rp(6, 5.5, 1.65))
    fm.boxz(rs(0.45, 0.45, 0.6), rp(6, 5.5, 2.2)); fm.box(rs(1.9, 1.0, 0.06), rp(6, 5.5, 0.95)); fm.box(rs(1.7, 0.9, 0.06), rp(6, 5.5, 1.65))
    for dx in (-0.85, 0.85): fm.boxz(rs(0.25, 0.25, 1.7), rp(6 + dx, 5.05, 0.1))
    fm.boxz(rs(2.2, 1.3, 0.1), rp(6, 5.5, 0.0))                  # timber base the model stands on
    fm.done()
    fw = Part(top, "B14_Replica_Windows", pal["dark"], rt)
    for lvl, (z, n_) in enumerate(((0.45, 4), (1.25, 4), (1.9, 2))):
        for i in range(n_): fw.box(rs(0.14, 0.03, 0.22), rp(6 - 0.6 + i * (1.2 / max(1, n_ - 1)), 5.04, z + 0.1))
    fw.box(rs(0.3, 0.03, 0.4), rp(6, 5.04, 0.3)); fw.done()
    ff = Part(top, "B14_Replica_Flag", M("FlagUnion", (0.1, 0.15, 0.5), 0.6), rt); ff.rod(rp(6, 5.5, 2.8), rp(6, 5.5, 3.6), 0.015); ff.box(rs(0.35, 0.01, 0.22), rp(6.18, 5.5, 3.45)); ff.done()
    ch = Part(top, "B14_Replica_ChainFence", pal["steel"], rt)
    for xx in (4.6, 7.4):
        for yy in (4.4, 6.6): ch.rod(rp(xx, yy, 0), (rp(xx, yy)[0], rp(xx, yy)[1], 0.6), 0.03)
    for yy in (4.4, 6.6): ch.rod((rp(4.6, yy)[0], rp(4.6, yy)[1], 0.5), (rp(7.4, yy)[0], rp(7.4, yy)[1], 0.5), 0.01)
    ch.done()
    sgp = rp(6.6, 4.25); sgp = (sgp[0], sgp[1], 0.45)
    sgn = Part(top, "B14_Replica_NameSign_Blue", M("SignBlue", (0.1, 0.25, 0.6), 0.5), rt); sgn.box((0.56, 0.03, 0.24), sgp, (R(-10), 0, 0)); sgn.done()
    face_text(top, rt, "B14_Replica_NameSign_Text",              # wording from Penang Travel Tips 2013 (survey B14)
              Matrix.Translation(sgp) @ Matrix.Rotation(R(-10), 4, 'X') @ Matrix.Translation((0, -0.015, 0)),
              [("REPLICA OF ABANDONED", 0.042, (0, 0.06), 'CENTER', load_font("Arial Bold.ttf"), 0.52),
               ("SENIOR BRITISH ARMY", 0.042, (0, -0.002), 'CENTER', load_font("Arial Bold.ttf"), 0.52),
               ("RESIDENCE", 0.042, (0, -0.064), 'CENTER', load_font("Arial Bold.ttf"), 0.52)],
              M("SignWhiteLettering", (0.95, 0.95, 0.92), 0.5), res=4)
    # pink arrows painted on the court (P13) and a strip of white pebbles along its north-east edge
    pa_ = Part(top, "B14_CourtArrows_Paint", M("PinkPaint", (0.75, 0.3, 0.4), 0.8), rt)
    for (cx, cy, dr) in ((-6.0, -1.5, 0), (-1.0, -1.5, 0), (3.5, 1.5, math.pi), (-3.5, 2.0, math.pi)):
        c_, s_ = math.cos(dr), math.sin(dr)
        def P2(u_, v_): return (cx + u_ * c_ - v_ * s_, cy + u_ * s_ + v_ * c_, 0.065)
        pa_.quad([P2(-0.1, 0.35), P2(0.35, 0.0), P2(-0.1, -0.35), P2(0.0, 0.0)])
        pa_.quad([P2(0.0, 0.07), P2(0.0, -0.07), P2(-0.5, -0.07), P2(-0.5, 0.07)])
    pa_.done()
    pb_ = Part(top, "B14_WhitePebbleStrip", NM("WhitePebbles", (0.7, 0.7, 0.67), (0.9, 0.9, 0.87), 60, 0.5, 0.9), rt)
    pb_.box((8.5, 1.0, 0.05), (2.75, -6.9, 0.07)); pb_.done()
    interp_board(top, rt, "B14", (2.0, 6.2, 0), None, "Senior British Army Residence (replica)")
    fe = Part(top, "B14_FencedExhibit", pal["grille"], rt)
    for xx in (-6.5, -4.5, -2.5):
        for yy in (3.0, 5.5): fe.boxz((0.06, 0.06, 1.5), (xx, yy, 0))
    for yy in (3.0, 5.5): fe.box((4.0, 0.02, 1.4), (-4.5, yy, 0.75))
    for xx in (-6.5, -2.5): fe.box((0.02, 2.5, 1.4), (xx, 4.25, 0.75))
    fe.done()
    info_board(top, rt, "B14_ExhibitSign_Yellow", (-4.5, 2.6, 0.9), 0.0, 0.6, 0.5)
    sw = Part(top, "B14_StoneWall_South", pal["rubble"], rt); sw.box((20, 0.6, 1.6), (0, 7.8, 0.8)); sw.done()
    lb = Part(top, "B14_LogBollards", NM("LogBark", (0.16, 0.1, 0.06), (0.4, 0.3, 0.22), 14, 0.7, 0.9), rt, smooth=True)
    for k in range(7): lb.cyl(0.15, 0.6, (-9.6, -6 + k * 1.6, 0.3), seg=10)
    lb.done()
    # planting bed along the north-east edge (P14: a hedge and red cordylines). Six faceted green blobs read as "green
    # things" (Dec 2026): it is now a soil bed with a low rubble edge, Poly Haven shrubs and ferns (the meshes the plaza file
    # already carries) and red-leaved cordylines (strap leaves on a short stem).
    bed = Part(top, "B14_PlantingBed_Soil", pal["earth"], rt)
    bed.box((7.8, 1.3, 0.12), (-5.5, -6.85, 0.06)); bed.done()
    be = Part(top, "B14_PlantingBed_Edge", pal["rubble"], rt)
    be.box((8.0, 0.15, 0.25), (-5.5, -6.15, 0.12)); be.done()
    _src = os.path.join(OUT, "penang_war_museum_B03_B04_B06_entrance_plaza.blend")
    _want = ["PH_Shrub04_b", "PH_Shrub04_c", "PH_Fern02_a", "PH_Fern02_b"]
    _me = {}
    if os.path.exists(_src):
        with bpy.data.libraries.load(_src, link=False) as (s_, d_):
            d_.meshes = [n_ for n_ in _want if n_ in s_.meshes]
        _me = {m_.name.split(".")[0]: m_ for m_ in d_.meshes if m_}
    rb = random.Random(14)
    def _ctr(m_):                                               # Poly Haven shrub meshes sit off their origin (x -0.23/-0.45)
        xs_ = [v.co.x for v in m_.vertices]; ys_ = [v.co.y for v in m_.vertices]
        return (min(xs_) + max(xs_)) / 2, (min(ys_) + max(ys_)) / 2
    for k in range(6):                                          # hedge shrubs, 1.2-1.5 m tall, 1.2 m apart, on the bed (the
                                                                # export joins them, so 12 cost 0.3 MB on the 20 MB phone model)
        m_ = _me.get(("PH_Shrub04_b", "PH_Shrub04_c")[k % 2])
        if not m_: continue
        a_ = rb.uniform(0, 6.28); sc_ = rb.uniform(6.0, 7.0); ox_, oy_ = _ctr(m_)
        px_ = -8.6 + k * 1.2 - sc_ * (ox_ * math.cos(a_) - oy_ * math.sin(a_))
        py_ = -6.95 + rb.uniform(-0.15, 0.15) - sc_ * (ox_ * math.sin(a_) + oy_ * math.cos(a_))
        instance(top, f"B14_PlantingBed_Shrub{k}", m_, (px_, py_, 0.1), a_, sc_, rt)
    for k in range(6):                                          # ferns in front of the hedge
        m_ = _me.get(("PH_Fern02_a", "PH_Fern02_b")[k % 2])
        if m_: instance(top, f"B14_PlantingBed_Fern{k}", m_, (-8.2 + k * 1.2, -6.45, 0.1), rb.uniform(0, 6.28), rb.uniform(1.1, 1.5), rt)
    cl = Part(top, "B14_PlantingBed_CordylineLeaves", M("CordylineRed", (0.35, 0.04, 0.08), 0.7), rt)
    cs = Part(top, "B14_PlantingBed_CordylineStems", pal["timber"], rt)
    for k in range(4):
        cx_, cy_ = -8.0 + k * 1.8, -7.15
        cs.cyl(0.03, 0.55, (cx_, cy_, 0.1 + 0.275), seg=6)
        for j in range(12):                                     # strap leaves fanning out and drooping
            a_ = 2 * math.pi * j / 12 + rb.uniform(-0.2, 0.2); L_ = rb.uniform(0.45, 0.65); up_ = rb.uniform(0.15, 0.5)
            b0 = Vector((cx_, cy_, 0.62)); tip = b0 + Vector((math.cos(a_) * L_, math.sin(a_) * L_, up_ - 0.25))
            side = Vector((-math.sin(a_), math.cos(a_), 0)) * 0.035; mid = (b0 + tip) / 2 + Vector((0, 0, 0.12))
            for P_ in ([b0, mid + side, tip, mid - side], [mid - side, tip, mid + side, b0]):
                cl.bm.faces.new([cl.bm.verts.new(p) for p in P_])
    cl.done(recalc=False); cs.done()
    finish(top, os.path.join(OUT, "penang_war_museum_B14_courtyard.blend"), "B14 south-east courtyard (survey-based)")


# =============================================================== B15 blue barrack + B16 trail
def barrack_blue():
    top = collection("PWM_B15_B16_BlueBarrack_Trail")
    x, y, rot = loc_of("B15")
    rt = root(top, "B15_BlueBarrack_Root", x, y, rot)
    # P15 (2013): a pale, weathered teal-blue render stained near the top (it was a saturated dark blue)
    weathered_blue = NM("BarrackBlueWeathered", (0.2, 0.33, 0.36), (0.32, 0.45, 0.47), 4, 0.25, 0.9, extra=[(0.85, (0.24, 0.27, 0.22))])
    shell(top, rt, "B15_Barrack", 12, 7, 2.65, weathered_blue,
          {"S": [(xx, 1.0, 1.0, 0.75) for xx in (-4.5, -1.5, 3.0, 5.0)] + [(1.0, 1.0, 2.1, 0.0)],
           "N": [(xx, 1.0, 1.0, 0.75) for xx in (-4.0, 0.0, 4.0)]}, floor_z=0.35, floor_mat=pal["timber_light"])
    bk = Part(top, "B15_Interior_Bunks", pal["timber"], rt)
    for xx in (-5.0, -3.0, -1.0, 2.0, 4.0):
        bk.boxz((0.9, 2.0, 0.08), (xx, 2.2, 0.75)); bk.boxz((0.9, 2.0, 0.08), (xx, 2.2, 1.85))
        for dx in (-0.42, 0.42):
            for dy in (-0.95, 0.95): bk.boxz((0.06, 0.06, 1.95), (xx + dx, 2.2 + dy, 0.35))
    bk.boxz((2.0, 0.9, 0.75), (-1.5, -1.2, 0.35)); bk.done()
    # P15: a thick flat concrete roof slab with a mossy eave and a tube light under it; no sloping roof is seen
    rs = Part(top, "B15_RoofSlab_Overhang", NM("MossyConcreteSlab", (0.3, 0.31, 0.27), (0.5, 0.5, 0.45), 4, 0.35, 0.9, extra=[(0.7, (0.2, 0.27, 0.12))]), rt)
    rs.box((13.6, 9.0, 0.3), (0, -0.4, 3.1)); rs.done()
    tl = Part(top, "B15_TubeLight", EM("TubeLightGlow", (0.9, 0.95, 1.0), 3.0), rt); tl.box((1.2, 0.05, 0.05), (-2.5, -4.3, 2.9)); tl.done()
    fr = Part(top, "B15_WindowFrames_White", pal["white"], rt)
    bb = Part(top, "B15_BambooScreens", pal["bamboo"], rt)
    for xx in (-4.5, -1.5, 3.0, 5.0):
        for (sx, sz, dx, dz) in ((1.15, 0.08, 0, 0.54), (1.15, 0.08, 0, -0.54), (0.08, 1.1, -0.54, 0), (0.08, 1.1, 0.54, 0)):
            fr.box((sx, 0.08, sz), (xx + dx, -3.54, 1.6 + dz))
        for k in range(9): bb.box((0.07, 0.05, 1.0), (xx - 0.44 + k * 0.11, -3.52, 1.6))
    fr.done(); bb.done()
    dr = Part(top, "B15_TimberDoor_Open", pal["timber"], rt); door_leaf(dr, (0.5, -3.28), 1.0, 2.1, 0, 80, 0.05, 0.35); dr.done()
    # P15: a concrete path with a low kerb and gutter along the wall, no railing (was a timber deck with a black handrail)
    wk = Part(top, "B15_FrontWalkway", pal["paving"], rt); wk.box((12.5, 1.3, 0.1), (0, -4.25, 0.35)); wk.done()
    kb = Part(top, "B15_FrontKerb", pal["concrete"], rt); kb.box((12.5, 0.15, 0.18), (0, -4.92, 0.39)); kb.done()
    # B16 jungle trail
    r16 = root(top, "B16_JungleTrail_Root", 8.5, 76.0, -45)   # P16 Street View point (model 6.9, 74.7), trail climbs SW (model +x,+y)
    from ground import site_height as _sh
    M16 = r16.matrix_basis.copy(); z16 = r16.location.z
    def g16(lx, ly):                                       # final ground height in the trail's local frame
        w = M16 @ Vector((lx, ly, 0)); return _sh(w.x, w.y) - z16
    stp = Part(top, "B16_LogSteps", NM("LogBark", (0.16, 0.1, 0.06), (0.4, 0.3, 0.22), 14, 0.7, 0.9), r16, smooth=True)
    rl = random.Random(16); tops16 = []
    for k in range(8):                                     # P16: irregular logs laid across the trail, not even treads
        L_, r_, yy = rl.uniform(1.1, 1.6), rl.uniform(0.08, 0.13), k * 0.9 + rl.uniform(-0.15, 0.15)
        zc_ = max(g16(-0.6, yy), g16(0.6, yy)) + r_ * 0.6; tops16.append((zc_ + r_, yy))
        stp.cyl(r_, L_, (rl.uniform(-0.15, 0.15), yy, zc_), (0, R(90), R(rl.uniform(-12, 12))), seg=8)
    stp.done()
    # a level earth landing below the lowest log, so the run has something to step onto at its foot (check 10)
    (z0_, y0_), (z1_, y1_) = sorted(tops16)[:2]; sg_ = 1 if y0_ > y1_ else -1; yl_ = y0_ + sg_ * 0.75
    ld_ = Part(top, "B16_TrailLanding", NM("TrailLateriteSoil", (0.28, 0.12, 0.06), (0.45, 0.22, 0.11), 6, 0.4, 1.0), r16)
    gl_ = min(g16(-0.7, yl_), g16(0.7, yl_)) - 0.3; ld_.boxz((1.5, 0.9, max(0.05, z0_ - 0.1 - gl_)), (0, yl_, gl_)); ld_.done()
    tr = Part(top, "B16_TrailEarth", NM("TrailLateriteSoil", (0.28, 0.12, 0.06), (0.45, 0.22, 0.11), 6, 0.4, 1.0), r16)
    for k in range(8):                                      # trail strip follows the ground in 1 m pieces
        y0_, y1_ = -0.5 + k, 0.5 + k
        tr.quad([(-0.8, y0_, g16(-0.8, y0_) + 0.03), (0.8, y0_, g16(0.8, y0_) + 0.03), (0.8, y1_, g16(0.8, y1_) + 0.03), (-0.8, y1_, g16(-0.8, y1_) + 0.03)])
    tr.done()
    rp = Part(top, "B16_RopeFence", pal["rope"], r16)
    pp = Part(top, "B16_FencePosts", pal["timber_light"], r16)
    for k in range(5):
        for s in (-1.1, 1.1): gz_ = g16(s, k * 1.8); pp.rod((s, k * 1.8, gz_ - 0.2), (s, k * 1.8, gz_ + 0.9), 0.05)
    for s in (-1.1, 1.1):
        for k in range(4): rp.rod((s, k * 1.8, g16(s, k * 1.8) + 0.8), (s, (k + 1) * 1.8, g16(s, (k + 1) * 1.8) + 0.8), 0.015)
    rp.done(); pp.done()
    tk = Part(top, "B16_NooseTree", NM("LogBark", (0.16, 0.1, 0.06), (0.4, 0.3, 0.22), 14, 0.7, 0.9), r16, smooth=True)
    # P16: the nooses hang from a short branch beside the trunk, off the trail (the branch used to span the trail and hang a
    # thick rope band over it, read as a block on a pole)
    gt_ = g16(-2.4, 2) - 0.3; tk.cyl(0.35, 9, (-2.4, 2, gt_ + 4.5), seg=12); tk.rod((-2.4, 2, 4.0), (-1.2, 2.1, 4.3), 0.09)
    tk.done()
    ns = Part(top, "B16_NooseDisplay_Rope", pal["rope"], r16, smooth=True)
    for nx_, top_ in ((-1.55, 4.15), (-1.85, 4.05)):
        ns.rod((nx_, 2.05, top_), (nx_, 2.05, 3.0), 0.018)
        for i in range(12):                                  # a vertical loop of rope, 0.15 m radius
            a0, a1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
            ns.rod((nx_ + 0.15 * math.sin(a0), 2.05, 2.85 + 0.15 * math.cos(a0)), (nx_ + 0.15 * math.sin(a1), 2.05, 2.85 + 0.15 * math.cos(a1)), 0.016, 6)
    ns.done()
    # yellow-capped sign on a timber post, left of the trail about 8 m on (P16; it was a concrete pillar on the right)
    pl = Part(top, "B16_InfoPost_Timber", pal["timber"], r16); pl.boxz((0.12, 0.12, 1.35), (-1.3, 6.0, g16(-1.3, 6.0) - 0.05)); pl.done()
    sg = Part(top, "B16_InfoPost_Sign", pal["sign_yellow"], r16); sg.box((0.45, 0.06, 0.35), (-1.3, 5.95, g16(-1.3, 6.0) + 1.1)); sg.done()
    sl = Part(top, "B16_TimberStool", pal["timber_light"], r16)       # small stool/table at the left of the trail (P16)
    gz_ = g16(-1.7, -2.4); sl.box((0.6, 0.6, 0.05), (-1.7, -2.4, gz_ + 0.5))
    for dx, dy in ((-0.25, -0.25), (0.25, -0.25), (-0.25, 0.25), (0.25, 0.25)): sl.boxz((0.05, 0.05, 0.5), (-1.7 + dx, -2.4 + dy, g16(-1.7 + dx, -2.4 + dy)))
    sl.done()
    nt = Part(top, "B16_TealNetting", M("NetTeal", (0.05, 0.35, 0.35), 0.8, 0.0, 0.6), r16)       # far left of P16
    for k in range(4):
        y0_ = -1.5 + k * 1.5; nt.quad([(-4.2, y0_, g16(-4.2, y0_)), (-4.2, y0_ + 1.5, g16(-4.2, y0_ + 1.5)), (-4.2, y0_ + 1.5, g16(-4.2, y0_ + 1.5) + 1.6), (-4.2, y0_, g16(-4.2, y0_) + 1.6)])
    nt.done()
    bd = Part(top, "B16_Boulder", pal["rubble"], r16, smooth=True); bd.sphere(1, (-2.6, -1.0, g16(-2.6, -1.0) + 0.6), (1.6, 1.3, 1.1)); bd.done()
    finish(top, os.path.join(OUT, "penang_war_museum_B15_B16_barrack_trail.blend"), "B15 blue barrack + B16 jungle trail (survey-based)")


# =============================================================== S1-S6 satellite placeholders
def block_building(col, parent, name, L, Wd, H, roof_mat, wall_mat, ridge=1.2, chimney=False):
    n_ = max(1, int(L // 3))
    xs = [-L / 2 + 1.5 + k * 3 for k in range(n_)]
    sh = {"S": [(xs[0], 0.9, 2.0, 0.0)] + [(x_, 0.9, 1.0, 1.0) for x_ in xs[1:]], "N": [(x_, 0.9, 1.0, 1.0) for x_ in xs[1:]]}
    if Wd >= 6: sh["E"] = [(0.0, 0.9, 1.0, 1.0)]
    shell(col, parent, name, L, Wd, H, wall_mat, sh, ceiling=True, foundation=1.5)       # painted ceiling: the roof tiles are not seen from inside
    dl = Part(col, name + "_Door_Open", pal["timber"], parent); door_leaf(dl, (xs[0] - 0.45, -Wd / 2 + 0.22), 0.9, 2.0, 0, 80); dl.done()
    r = Part(col, name + "_Roof", roof_mat, parent)
    if ridge > 0:
        gable_roof(r, L, Wd, H, H + ridge, 0.5)
    else:
        r.box((L + 0.6, Wd + 0.6, 0.2), (0, 0, H + 0.1))
    r.done()
    if ridge > 0:
        g = Part(col, name + "_GableEnds", wall_mat, parent); gable_ends(g, Wd, H, H + ridge - 0.05, (-L / 2, L / 2), 0.1); g.done()
    if chimney:
        c = Part(col, name + "_Chimney", pal["brick"], parent); c.boxz((0.8, 0.8, H + ridge + 1.2), (L / 2 - 1.2, 0, 0)); c.done()


def satellite():
    top = collection("PWM_S_SatelliteOnly_Placeholders")
    x, y, rot = loc_of("S1"); r = root(top, "S1_OpenClearing_ParadeGround_Root (draped)", 0, 0, 0, z=0.0)
    g = Part(top, "S1_GrassClearing", pal["grass"], r)                     # open clearing follows the slope (draped, not flattened)
    c_, s_ = math.cos(R(rot)), math.sin(R(rot)); n_ = 50; k_ = 25.0 / n_          # 0.5 m cells so it follows steps in the ground
    V_ = [[g.bm.verts.new((x + (i - n_ / 2) * k_ * c_ - (j - n_ / 2) * k_ * s_, y + (i - n_ / 2) * k_ * s_ + (j - n_ / 2) * k_ * c_, 0.04)) for i in range(n_ + 1)] for j in range(n_ + 1)]
    from ground import walk_dist as _wd
    for j in range(n_):
        for i in range(n_):
            q_ = (V_[j][i], V_[j][i + 1], V_[j + 1][i + 1], V_[j + 1][i])
            if min(_wd(v.co.x, v.co.y) for v in q_) < 1.6: continue      # never over the walkway deck
            g.bm.faces.new(q_)
    bmesh.ops.delete(g.bm, geom=[v for v in g.bm.verts if not v.link_faces], context='VERTS')
    go = g.done(); bpy.context.view_layer.update()
    from ground import site_height                                          # the FINAL ground (pads around neighbours included)
    from ground import mesh_height as mesh_z                                 # follow the terrain MESH (2 m grid), not just site_height
    for v in go.data.vertices: v.co.z = mesh_z(v.co.x, v.co.y) + 0.07
    # walls: a weathered, stained render instead of the bright placeholder white (P17: S2 stood out as a white gabled block
    # where Street View shows trees and a dark timber roof); still placeholders in form
    wr = NM("SatWeatheredRender", (0.3, 0.29, 0.25), (0.46, 0.44, 0.38), 4, 0.25, 0.9, extra=[(0.8, (0.22, 0.25, 0.16))])
    x, y, rot = loc_of("S2"); r = root(top, "S2_SmallBuilding_Root (placeholder)", x, y, rot)
    block_building(top, r, "S2_SmallBuilding", 8, 10, 3.0, pal["roof_brown"], wr, 1.3)
    x, y, rot = loc_of("S3"); r = root(top, "S3_SmallWhiteHut_Root (placeholder)", x, y, rot)
    block_building(top, r, "S3_SmallWhiteHut", 3, 3, 2.6, pal["white"], wr, 0.8)
    x, y, rot = loc_of("S4"); r = root(top, "S4_ForestHut_Root (placeholder)", x, y, rot)
    block_building(top, r, "S4_ForestHut", 4, 4, 2.6, pal["roof_brown"], wr, 1.0)
    x, y, rot = loc_of("S5"); r = root(top, "S5_ExhibitionHall_Cafeteria_Root (placeholder)", x, y, rot)
    block_building(top, r, "S5_ExhibitionHall", 12, 13, 4.0, M("DarkBrownRoof", (0.18, 0.08, 0.05), 0.7), wr, 2.0)
    ra = root(top, "S5b_GreyAnnex_Root (placeholder)", x - 12.5, y - 5, rot, z=r.location.z); ra.parent = None   # beside the hall, on its floor level
    block_building(top, ra, "S5b_GreyAnnex", 12, 11, 3.5, pal["zinc"], wr, 1.2)
    x, y, rot = loc_of("S6"); r = root(top, "S6_BrownRoofBuilding_Root (placeholder)", x, y, rot)
    block_building(top, r, "S6_BrownRoofBuilding", 15, 9, 3.2, pal["roof_brown"], wr, 1.6)
    finish(top, os.path.join(OUT, "penang_war_museum_S_satellite_placeholders.blend"), "S1-S6 satellite-only structures (massing placeholders)")


# =============================================================== R01-R37 + named sketch features
def octagon_pillbox(col, parent, name):          # superseded 29 Nov 2026 by pillboxes.py (PB3 / PB4); kept for old files
    p = Part(col, name + "_Body", pal["concrete"], parent)
    r, t, Hb = 2.2, 0.3, 1.9
    ap, side = r * math.cos(R(22.5)), 2 * r * math.sin(R(22.5))
    for k in range(8):
        th = R(45 * k)
        ops = [(0.0, 0.8, 1.75, 0.0)] if k == 7 else [(0.0, 0.6, 0.22, 1.2)]     # doorway at 315 deg, loopholes elsewhere
        nx, ny = math.cos(th), math.sin(th); tx, ty = -ny, nx
        for u0, u1, z0, z1 in _wall_run(side + 0.12, ops, Hb):
            u = (u0 + u1) / 2
            p.box((u1 - u0, t, z1 - z0), (nx * (ap - t / 2) + tx * u, ny * (ap - t / 2) + ty * u, (z0 + z1) / 2), (0, 0, th + R(90)))
    p.cyl(2.55, 0.3, (0, 0, 2.05), seg=8)
    p.done()
    f = Part(col, name + "_Floor", pal["concrete_dark"], parent); f.cyl(1.95, 0.06, (0, 0, 0.0), seg=8); f.done()
    sh = Part(col, name + "_GunShelf", pal["concrete"], parent)
    # gun ledge under the loopholes, 1.2 m per side (long enough to lay a rifle on; the 7 sides away from the doorway)
    for k in range(7): sh.box((1.2, 0.25, 0.08), (1.6 * math.cos(R(45 * k)), 1.6 * math.sin(R(45 * k)), 1.15), (0, 0, R(45 * k + 90)))
    sh.done()


def portal(col, parent, name, w=2.4, depth=3.0, corridor=4.0):
    """Tunnel portal (sketch relic): portal facade, a short walk-in tunnel, then a narrower bulb-lit corridor that ends at
    a locked steel grille gate (the tunnel beyond is not surveyed), all under an earth cover."""
    ER_IN, EWH = w / 2 + 0.75, 1.6                                       # earth cover: inner radius / springing, clears the box tunnel
    p = Part(col, name + "_ConcretePortal", pal["concrete"], parent)
    FW, FH = 2 * ER_IN + 0.2, EWH + ER_IN + 0.15                          # facade covers the whole cover opening
    for u0, u1, z0, z1 in _wall_run(FW, [(0.0, w, 2.3, 0.0)], FH):
        p.box((u1 - u0, 0.5, z1 - z0), ((u0 + u1) / 2, -depth / 2, (z0 + z1) / 2))
    p.done()
    shell(col, parent, name + "_Tunnel", w + 0.4, depth, 2.4, pal["concrete_dark"], {"S": [(0.0, w, 2.3, 0.0)], "N": [(0.0, 1.2, 2.2, 0.0)]})
    rf = Part(col, name + "_TunnelRoof", pal["concrete_dark"], parent); rf.box((w + 0.6, depth, 0.25), (0, 0, 2.5)); rf.done()
    c0, c1 = depth / 2, depth / 2 + corridor
    shell(col, parent, name + "_Corridor", 1.6, corridor, 2.2, pal["concrete_dark"], {"S": [(0.0, 1.2, 2.2, 0.0)]}, loc=(0, (c0 + c1) / 2, 0))
    cr = Part(col, name + "_CorridorRoof", pal["concrete_dark"], parent); cr.box((1.6, corridor, 0.2), (0, (c0 + c1) / 2, 2.3)); cr.done()
    g = Part(col, name + "_LockedGrilleGate", pal["grille"], parent)
    for k in range(9): g.box((0.03, 0.03, 2.15), (-0.56 + k * 0.14, c1 - 0.6, 1.08))
    for zz in (0.15, 1.1, 2.05): g.box((1.2, 0.04, 0.05), (0, c1 - 0.6, zz))
    g.box((0.12, 0.08, 0.1), (0.35, c1 - 0.66, 1.1)); g.done()                            # padlock
    d = Part(col, name + "_DarkContinuation", pal["dark"], parent); d.box((1.18, 0.02, 2.18), (0, c1 - 0.22, 1.1)); d.done()   # not surveyed beyond
    b = Part(col, name + "_Bulbs", EM("TunnelBulbGlow", (1.0, 0.8, 0.5), 8.0), parent, smooth=True)
    for yy in (0.0, c0 + 1.2, c1 - 1.3): b.sphere(0.05, (0, yy, 2.12 if yy > c0 else 2.3)); lamp(col, parent, f"{name}_Light_{yy:.1f}", (0, yy, 2.0), 15)
    b.done()
    m = Part(col, name + "_EarthCover", pal["earth"], parent, smooth=True)
    arch_band(m, 2 * (ER_IN + 0.9), EWH, 0.9, depth + corridor + 0.8, (0, corridor / 2 + 0.4, 0))   # runs past the corridor end
    end_wall(m, 2 * (ER_IN + 0.9), EWH, 0.8, c1 + 0.4)                                      # closed back, inside the band's end
    m.sphere(1, (0, c1 + 2.0, 0.0), (ER_IN + 0.9, 1.8, EWH + ER_IN + 0.6)); m.done()       # mound behind; stays behind the end wall


def gun_bay(col, parent, name):
    p = Part(col, name + "_Parapet", pal["concrete"], parent, smooth=True); p.ring(3.0, 3.6, 0, 1.0, 0, 200, 48); p.done()
    q = Part(col, name + "_Floor_Plinth", pal["concrete_dark"], parent); q.cyl(3.0, 0.1, (0, 0, 0.05), seg=32); q.cyl(0.9, 0.4, (0, 0, 0.2), seg=24); q.done()



# ======================================================= audit fixes (photo-confirmed relic types)
def interp_board(col, parent, name, loc=(3.2, -3.2, 0), num=None, title=None):
    """Museum-standard interpretation board: brick pedestal + yellow board with "No. N" and the structure's name."""
    x, y, z = loc
    try:                                    # stand on the FINAL ground at this spot (boards are not part of any footprint)
        import ground as _gb
        if _gb.PADS:
            ws_ = [parent.matrix_basis @ Vector((x + dx, y + dy, 0)) for dx in (-0.45, 0.45) for dy in (-0.2, 0.2)]
            z = min(_gb.mesh_height(w.x, w.y) for w in ws_) - parent.matrix_basis.translation.z     # lowest corner of the meshed ground
    except Exception as e: print("board ground lookup failed", e)
    b = Part(col, name + "_Board_BrickPedestal", pal["brick"], parent); b.boxz((0.9, 0.4, 1.12), (x, y, z - 0.12)); b.done()   # 12 cm footing
    t = Part(col, name + "_Board_YellowPanel", pal["sign_yellow"], parent); t.box((0.85, 0.05, 0.65), (x, y - 0.05, z + 1.35), (R(-12), 0, 0)); t.done()
    board_lettering(col, parent, name + "_Board_Text",
                    Matrix.Translation((x, y - 0.05 - 0.025, z + 1.35)) @ Matrix.Rotation(R(-12), 4, 'X'), num, title)


BOARD_W, BOARD_H = 0.85, 0.65


def board_lettering(col, parent, name, frame, num, title):
    """Black lettering on the yellow panel: "No. N" across the top, a rule, then the name in bold capitals,
    wrapped to at most 3 lines and as large as fits (7-9 cm capitals: readable from 5-8 m)."""
    bold = load_font("Arial Bold.ttf")
    items, top = [], BOARD_H / 2 - 0.04
    if num is not None:
        items.append((f"No. {num}", 0.12, (0, top - 0.065), 'CENTER', bold, BOARD_W - 0.1))
        top -= 0.15
    if title:
        T = title.upper()
        for size, chars in ((0.095, 13), (0.08, 16), (0.068, 19), (0.058, 22)):
            lines = wrap_words(T, chars)
            if len(lines) <= 3: break
        lead = size * 1.25
        bottom = -BOARD_H / 2 + 0.05
        z0 = (top + bottom) / 2 + lead * (len(lines) - 1) / 2
        for i, ln in enumerate(lines[:3]):
            items.append((ln, size, (0, z0 - i * lead - size * 0.35), 'CENTER', bold, BOARD_W - 0.08))
    if not items: return None
    o = face_text(col, parent, name, frame, items, pal["dark"])
    if num is not None and title:                                 # rule under the number
        r_ = Part(col, name.replace("_Text", "_Rule"), pal["dark"], parent)
        res = bmesh.ops.create_cube(r_.bm, size=1)
        bmesh.ops.scale(r_.bm, vec=(BOARD_W - 0.14, 0.003, 0.012), verts=res["verts"])
        bmesh.ops.transform(r_.bm, matrix=frame @ Matrix.Translation((0, -0.002, BOARD_H / 2 - 0.04 - 0.14)), verts=res["verts"])
        r_.done()
    return o


def colonnade_building(col, parent, name, L, W, H=3.2, storeys=1, verandah=2.2, stair=False, chimney=False):
    """Original fort building type: flat-roofed concrete, front colonnade of square columns with flared capitals."""
    wall = M("FortConcreteGreenGrey", (0.42, 0.46, 0.42), 0.9)
    C = pal["concrete"]
    Ht = H * storeys
    xs = []
    for i in range(max(1, int(L // 3.5))):
        x_ = -L / 2 + 1.8 + i * 3.5
        if x_ > L / 2 - 1: break
        xs.append((i, x_))
    for k in range(storeys):
        z0 = 0.0 if k == 0 else H * k + 0.1
        z1 = H * (k + 1) - (0.1 if k < storeys - 1 else 0.0)
        ops = [(x_, 1.1, 2.1, 0.0) if i % 2 == 0 else (x_, 1.0, 1.2, 1.0) for i, x_ in xs]
        shell(col, parent, f"{name}_Storey{k + 1}", L, W, z1 - z0, wall, {"S": ops, "N": [(x_, 1.0, 1.0, 1.1) for i, x_ in xs if i % 2]},
              loc=(0, verandah / 2, z0), t=0.25)
        pw = Part(col, f"{name}_Storey{k + 1}_Partitions", wall, parent)      # one room per door, linked by inner doorways
        for i, x_ in xs:
            if i % 2 == 1 and x_ + 1.75 < L / 2 - 1.2:
                for u0, u1, a, b in _wall_run(W - 0.5, [(0.0, 0.9, 2.1, 0.0)], z1 - z0):
                    pw.box((0.15, u1 - u0, b - a), (x_ + 1.75, verandah / 2 + (u0 + u1) / 2, z0 + (a + b) / 2))
        pw.done()
    sl = Part(col, name + "_RoofSlab_Floors", C, parent)
    sl.box((L + 0.5, W + verandah + 0.5, 0.25), (0, 0, Ht + 0.125))
    sl.box((L + 0.5, 0.15, 0.4), (0, -(W + verandah) / 2 - 0.2, Ht + 0.45))           # parapet lip
    for k in range(1, storeys): sl.box((L + 0.3, W + verandah + 0.3, 0.2), (0, 0, H * k))
    sl.done()
    co = Part(col, name + "_Colonnade", C, parent)
    yf = -(W + verandah) / 2 + 0.3
    n = max(2, int(L // 3.0) + 1)
    for i in range(n):
        x = -L / 2 + 0.3 + i * (L - 0.6) / (n - 1)
        for k in range(storeys):
            z0 = H * k
            co.boxz((0.4, 0.4, H - 0.55), (x, yf, z0))
            co.cyl(0.29, 0.45, (x, yf, z0 + H - 0.33), (0, 0, R(45)), seg=4, r2=0.62)   # flared capital
    co.box((L, 0.35, 0.35), (0, yf, Ht - 0.15)); co.done()
    if storeys > 1:
        rl = Part(col, name + "_UpperVerandahRailing", pal["steel"], parent)
        yr = -(W + verandah) / 2 + 0.08
        for k in range(1, storeys):
            z = H * k + 0.1
            xa, xb = -L / 2 - 0.1, L / 2 - (1.4 if stair else -0.1)       # leave the stair end open
            rl.rod((xa, yr, z + 1.0), (xb, yr, z + 1.0), 0.025); rl.rod((xa, yr, z + 0.5), (xb, yr, z + 0.5), 0.015)
            n_ = int((xb - xa) / 1.5) + 1
            for i in range(n_ + 1): rl.rod((xa + (xb - xa) * i / n_, yr, z), (xa + (xb - xa) * i / n_, yr, z + 1.0), 0.02)
            if not stair: rl.rod((L / 2 + 0.1, yr, z + 1.0), (L / 2 + 0.1, yr + verandah, z + 1.0), 0.025)
        rl.done()
    if stair:
        st = Part(col, name + "_ExternalStair", C, parent)
        ytop = -(W + verandah) / 2 + 0.6
        for k in range(15):
            st.boxz((1.2, 0.3, H / 15 * (k + 1)), (L / 2 + 0.85, ytop + (14 - k) * 0.3, 0))
        st.done()
        lnd = Part(col, name + "_StairTopLanding", C, parent)          # top landing, joins the upper verandah slab
        lnd.box((1.4, 1.0, 0.2), (L / 2 + 0.75, ytop - 0.65, H - 0.1)); lnd.done()
        hr = Part(col, name + "_StairHandrail", pal["steel"], parent)
        hr.rod((L / 2 + 1.45, ytop + 4.2, 1.0), (L / 2 + 1.45, ytop, H + 0.9), 0.025); hr.done()
    if chimney:
        c = Part(col, name + "_Chimney", pal["brick"], parent); c.boxz((0.8, 0.8, Ht + 1.3), (L / 2 - 1.2, verandah / 2 + W / 4, 0)); c.done()


def teal_shed(col, parent, name):
    """#5 'Open Theatre' as photographed: teal gable shed, open front, motorcycle on gable, earthen jars."""
    w = Part(col, name + "_TealWalls", pal["teal"], parent)
    w.boxz((6, 0.15, 3.0), (0, 2.5, 0)); w.boxz((0.15, 5, 3.0), (-3, 0, 0)); w.boxz((0.15, 5, 3.0), (3, 0, 0))
    w.prism([(-3.2, 3.0), (3.2, 3.0), (0, 4.6)], 0.15, (0, -2.5, 0))                 # front gable above opening
    w.prism([(-3.075, 3.0), (3.075, 3.0), (0, 4.55)], 0.15, (0, 2.5, 0))             # back gable (was open)
    w.done()
    r = Part(col, name + "_ZincGableRoof", pal["zinc"], parent); gable_roof(r, 5.0, 6.4, 3.0, 4.6, 0.4)
    for v in r.bm.verts: v.co.x, v.co.y = v.co.y, v.co.x
    r.done()
    m = Part(col, name + "_VintageMotorcycle_OnGable", pal["steel"], parent, smooth=True)
    for dx in (-0.55, 0.55): m.ring(0.26, 0.33, -0.04, 0.04, 0, 360, 20, (dx, 0, 0))
    m.done()
    mc = bpy.data.objects[name + "_VintageMotorcycle_OnGable"]; mc.rotation_euler = (R(90), 0, 0); mc.location = (0, -2.65, 3.8)
    mf = Part(col, name + "_MotorcycleFrame", M("OliveDrabPaint", (0.25, 0.27, 0.15), 0.6), parent)
    mf.beam((-0.55, -2.7, 3.8), (0.0, -2.7, 4.1), 0.06); mf.beam((0.0, -2.7, 4.1), (0.55, -2.7, 3.8), 0.06); mf.box((0.5, 0.12, 0.2), (0.0, -2.72, 4.15)); mf.done()
    j = Part(col, name + "_EarthenJars", M("EarthenwareJar", (0.42, 0.33, 0.18), 0.7), parent, smooth=True)
    for k, (x, y, s_) in enumerate(((1.8, -1.6, 0.6), (2.3, 0.2, 0.45), (-2.2, 1.0, 0.4))):
        # glazed storage jar (tempayan / Martaban type), same height as before (2.6 s): narrow foot, full belly, sloping
        # shoulder, short neck and a rolled rim round an open mouth. Was a scaled icosphere, which read as an egg.
        H = 2.6 * s_; Rb = 0.36 * H
        j.lathe([(0.0, -0.02), (0.55 * Rb, -0.02), (0.78 * Rb, 0.12 * H), (0.97 * Rb, 0.35 * H), (Rb, 0.52 * H),
                 (0.93 * Rb, 0.68 * H), (0.72 * Rb, 0.82 * H), (0.46 * Rb, 0.90 * H), (0.40 * Rb, 0.95 * H),
                 (0.47 * Rb, 0.975 * H), (0.47 * Rb, H), (0.36 * Rb, H), (0.34 * Rb, 0.93 * H), (0.0, 0.93 * H)], (x, y, 0), seg=28)
    j.done()
    bd = Part(col, name + "_DisplayBed_Board", pal["timber"], parent); bd.boxz((2.0, 1.0, 0.5), (-0.5, 1.2, 0)); bd.box((1.0, 0.05, 0.7), (0, 2.4, 1.8)); bd.done()


def aa_pit(col, parent, name):
    """#30 Anti-aircraft pit: stepped concentric concrete rings sunk ~1.5 m, twin AA gun on a post, timber frame + sign."""
    C = pal["concrete"]
    p = Part(col, name + "_SteppedRings", C, parent)
    radii = [3.4, 2.7, 2.0, 1.3]
    for k, r in enumerate(radii):
        z = -0.38 * (k + 1)
        p.ring(r - 0.7 if k < 3 else 0.0, r, z - 0.38, z, 0, 360, 48)
    p.ring(3.4, 3.9, -0.4, 0.1, 0, 360, 48)
    p.done(recalc=False)      # the stacked rings share their edge circles: a recalc flipped the step tops and the floor
    e = Part(col, name + "_EarthRim", pal["earth"], parent); e.ring(3.9, 5.2, -0.1, 0.05, 0, 360, 40); e.done()
    g = Part(col, name + "_TwinAAGun", pal["steel"], parent, smooth=True)
    g.cyl(0.08, 1.6, (0, 0, -1.52 + 0.8)); g.box((0.4, 0.5, 0.25), (0, 0, 0.35))
    for dx in (-0.12, 0.12): g.rod((dx, -0.2, 0.42), (dx, 1.9, 1.3), 0.045)
    g.done()
    f = Part(col, name + "_TimberFrame", pal["timber_light"], parent)
    for sx in (-3.5, 3.5):
        for sy in (-3.5, 3.5): f.rod((sx, sy, 0), (sx * 0.9, sy * 0.9, 3.2), 0.07)
    f.beam((-3.2, -3.2, 3.2), (3.2, -3.2, 3.2), 0.1); f.beam((-3.2, 3.2, 3.2), (3.2, 3.2, 3.2), 0.1)
    f.beam((-3.2, -3.2, 3.2), (-3.2, 3.2, 3.2), 0.1); f.beam((3.2, -3.2, 3.2), (3.2, 3.2, 3.2), 0.1)
    f.done()
    sg = Part(col, name + "_Sign_AntiAircraft", pal["sign_yellow"], parent); sg.box((0.9, 0.04, 0.5), (0, -3.25, 2.75)); sg.done()
    text(col, name + "_SignText", "ANTI\nAIRCRAFT", 0.13, (0, -3.29, 2.77), (R(90), 0, 0), pal["sign_red"], parent, 0.003)


def bl_gun_6inch(col, parent, name):
    """#36 replica 6-inch breech-loading gun (1941 position) under camouflage netting."""
    C = pal["concrete"]
    pd = Part(col, name + "_CircularPad", C, parent); pd.cyl(2.4, 0.2, (0, 0, 0.1), seg=40); pd.done()
    pe = Part(col, name + "_AmmunitionPedestal", pal["shell_black"], parent); pe.boxz((1.4, 1.1, 0.95), (0, -0.6, 0.2)); pe.done()
    text(col, name + "_PedestalText", "AMMUNITION", 0.16, (0, -1.16, 0.75), (R(90), 0, 0), pal["sign_yellow"], parent, 0.003)
    gb = Part(col, name + "_Barrel_Breech", pal["shell_black"], parent, smooth=True)
    a = Vector((0, -0.4, 1.35)); d = Vector((0, math.cos(R(14)), math.sin(R(14))))
    gb.rod(a, a + d * 7.2, 0.17, 20); gb.rod(a + d * 6.6, a + d * 7.3, 0.2, 20); gb.rod(a - d * 0.9, a + d * 0.2, 0.32, 20)
    for k in (1.5, 3.0): gb.rod(a + d * k, a + d * (k + 0.15), 0.22, 20)
    gb.done()
    net = Part(col, name + "_CamoNet_Poles", pal["timber_light"], parent)
    for sx in (-5, 5):
        for sy in (-3, 7): net.rod((sx, sy, 0), (sx, sy, 4.6), 0.06)
    net.done()
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=50, y_subdivisions=50, size=1)
    n = bpy.context.active_object; n.name = name + "_CamouflageNetting"
    for c_ in n.users_collection: c_.objects.unlink(n)
    col.objects.link(n); n.parent = parent; n.scale = (11, 11, 1); n.location = (0, 2, 4.5)
    n.data.materials.append(NM("CamoNetLeafScrim", (0.06, 0.1, 0.04), (0.28, 0.26, 0.15), 9, 0.6, 0.9))
    tx = bpy.data.textures.new(name + "_NetNoise", 'CLOUDS'); tx.noise_scale = 0.25
    dm = n.modifiers.new("Sag", 'DISPLACE'); dm.texture = tx; dm.strength = -0.7
    n.modifiers.new("Thick", 'SOLIDIFY').thickness = 0.04


SKIP_DUPLICATE = {7: "B15", 25: "B17", 29: "B12/R29 tunnel entrance"}   # sketch relics that ARE surveyed structures
OVERRIDE_POS = {36: (-32.0, 24.0)}   # 6-inch gun replica: east of plaza near S5 (Tye 2013 sequence), +-15 m
_RO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "relic_offsets.json")
import json as _json
RELIC_OFFSETS = _json.load(open(_RO)) if os.path.exists(_RO) else {}   # placeholder spacing written by separate_relics.py


BOARD_NAMES = {   # name painted on each relic's yellow board (the museum map's wording, survey notes in brackets dropped)
    1: "Remains of a pill box", 2: "Remains of a pill box", 37: "Remains of a pill box",
    5: "Open air theatre", 6: "Barrack", 36: "6-inch BL gun (Canon)", 26: "Tunnel", 29: "Tunnel"}
MEMORIAL_POS = (-20.3, 87.6)      # as the virtual tour places it: midway between the guillotine (#34) and the theatre (#05), 6 m east
MEMORIAL_ROT = -49.3             # its back to the slope up to the theatre (#05), as in the photo


def sketch_relics():
    top = collection("PWM_R_SketchMapRelics_Approx")
    cannon = append_mesh(os.path.join(BAKED, "PH_Cannon01.blend"), "PH_Cannon01") if BAKED else None
    crate = append_mesh(os.path.join(BAKED, "PH_WoodenMilitaryCrate.blend"), "PH_WoodenMilitaryCrate") if BAKED else None
    ammo = append_mesh(os.path.join(BAKED, "PH_AmmoBox.blend"), "PH_AmmoBox") if BAKED else None
    ROT = -154.0       # sketch->site rotation from the fit
    barracks = {6, 7, 13, 14, 15, 16, 18, 20, 21, 22}
    ph, rf = pal["placeholder"], pal["placeholder_roof"]
    for key, r in P.items():
        if r["type"] not in ("sketch_relic", "sketch_feature"): continue
        x, y = float(r["model_x"]), float(r["model_y"])
        lab = r["name"].replace("/", "-").replace(",", "")
        if r["type"] == "sketch_relic":
            no = int(key[1:]); nm = f"R{no:02d}_{lab.replace(' ', '_')}"
            if no in SKIP_DUPLICATE:
                print("skip", nm, "->", SKIP_DUPLICATE[no]); continue
            if no in OVERRIDE_POS: x, y = OVERRIDE_POS[no]
        else:
            no = 0; nm = "F_" + lab.replace(" ", "_")
            if lab in ("Information & ticketing", "Souvenir", "Cafeteria", "Toilet"):
                continue      # already modelled (entrance2 / amenities / S5)
        if nm in RELIC_OFFSETS: x, y = x + RELIC_OFFSETS[nm][0], y + RELIC_OFFSETS[nm][1]     # de-overlap (separate_relics.py)
        rt = root(top, nm + " (approx. sketch position)", x, y, ROT)
        L = lab.lower()
        if no in (13, 14, 15, 16):
            colonnade_building(top, rt, nm, 16, 6, 3.2, storeys=2, stair=True)        # Indian Army quarters: 2 storeys + stair
        elif no in barracks:
            colonnade_building(top, rt, nm, 18, 6, 3.2)
        elif no in (12, 17):
            colonnade_building(top, rt, nm, 14, 6, 3.2, chimney=True)
        elif "pill box" in L:          # #1, #2, #37: ruined PB3 ("Remains of a pill box"); coast: small round PB4
            (pillboxes.coastal_pillbox if "coast" in L else pillboxes.ruined_hill_pillbox)(top, rt, nm, pal)
        elif no in (3, 9, 10, 11):
            colonnade_building(top, rt, nm, 11 if no != 11 else 8, 6, 3.3)
        elif no in (4, 19):
            block_building(top, rt, nm, 8, 5, 3.0, pal["concrete"], ph, 0)
            if no == 19:
                gg = Part(top, nm + "_CellBars", pal["grille"], rt)
                for k in range(10): gg.box((0.03, 0.03, 1.2), (-2.5 + k * 0.12, -2.55, 1.5))
                gg.done()
                # detention room as photographed (prison-area/*.jpg): standing cage, wall chains, scratched graffiti
                rd.standing_cage(top, rt, nm, 2.9, 1.45, 0.02)
                rd.wall_chains(top, rt, nm, (2.0, 3.7), 2.3, 2.4, 0.35)
                rd.scratched_graffiti(top, rt, nm, Matrix.Translation((-2.0, 2.29, 1.75)), 2.4, 0.9)
        elif no == 5:
            teal_shed(top, rt, nm)
        elif no in (8, 23, 26, 29) or "torture" in L:
            portal(top, rt, nm)
            if no == 23:
                h = Part(top, nm + "_TankSlab_Hatch", pal["concrete"], rt); h.box((8, 8, 0.4), (0, 12.5, 0.2)); h.done()   # behind the tunnel + corridor
                rd.hatch_kiosk(top, rt, pal, nm + "_ShaftHatch", 0.0, 12.0, 0.4)           # photo hatch-danger.jpg (MERBAHAYA)
            if no == 8:                                    # "No. 8 Tunnel" and "No smoking" signs (video sample6)
                bold = load_font("Arial Bold.ttf")
                pl_ = Part(top, nm + "_Sign_No8Tunnel", pal["white"], rt); pl_.box((1.2, 0.03, 0.32), (0, -1.77, 2.62)); pl_.done()
                face_text(top, rt, nm + "_SignText_No8Tunnel", Matrix.Translation((0, -1.785, 2.62)),
                          [("No. 8 TUNNEL", 0.15, (0, 0), 'CENTER', bold, 1.1)], pal["dark"])
                ns_ = Part(top, nm + "_Sign_NoSmoking", pal["white"], rt); ns_.box((0.4, 0.03, 0.52), (1.65, -1.77, 1.45)); ns_.done()
                F_ = Matrix.Translation((1.65, -1.79, 1.52))
                ring = Part(top, nm + "_Sign_NoSmoking_Symbol", pal["sign_red"], rt)
                for i_ in range(24):
                    a0, a1 = 2 * math.pi * i_ / 24, 2 * math.pi * (i_ + 1) / 24
                    ring.rod(F_ @ Vector((0.14 * math.cos(a0), 0, 0.14 * math.sin(a0))), F_ @ Vector((0.14 * math.cos(a1), 0, 0.14 * math.sin(a1))), 0.018, 6)
                ring.rod(F_ @ Vector((-0.1, -0.004, 0.1)), F_ @ Vector((0.1, -0.004, -0.1)), 0.016, 6); ring.done()
                cig = Part(top, nm + "_Sign_NoSmoking_Cigarette", pal["dark"], rt); cig.rod(F_ @ Vector((-0.1, 0.002, -0.01)), F_ @ Vector((0.08, 0.002, -0.01)), 0.018, 6); cig.done()
                face_text(top, rt, nm + "_SignText_NoSmoking", Matrix.Translation((1.65, -1.785, 1.27)),
                          [("NO SMOKING", 0.05, (0, 0), 'CENTER', bold, 0.36)], pal["dark"])
                rd.sign_board(top, rt, pal, nm + "_Sign_UndergroundCable", (2.9, -3.3), 0.0, 1.0, 0.75, "The Underground Cable",
                              body=7, panel_z=0.75, title_size=0.07)                  # bilingual board (video sample4); text unknown
        elif no == 24:
            slit = [(0.0, 2.0, 0.3, 4.15)]
            shell(top, rt, nm + "_ObservationTower", 3, 3, 5.0, pal["concrete"], {"S": [(0.0, 0.8, 2.0, 0.0)] + slit, "N": slit, "E": [(0.0, 2.0, 0.3, 4.15)], "W": [(0.0, 2.0, 0.3, 4.15)]})
            o = Part(top, nm + "_Roof_UpperFloor", pal["concrete"], rt); o.box((3.8, 3.8, 0.3), (0, 0, 5.15))
            o.box((2.6, 1.8, 0.15), (0, 0.4, 3.4)); o.box((1.8, 0.8, 0.15), (0.4, -0.9, 3.4)); o.done()      # upper floor with a ladder hatch
            ld = Part(top, nm + "_Ladder", pal["steel"], rt)
            for sx in (-0.95, -0.55): ld.rod((sx, -1.25, 0), (sx, -1.25, 3.6), 0.025)
            for k in range(11): ld.rod((-0.95, -1.25, 0.3 + k * 0.3), (-0.55, -1.25, 0.3 + k * 0.3), 0.02)
            ld.done()
        elif no in (25, 27):
            gun_bay(top, rt, nm)
        elif no == 28:
            w = Part(top, nm + "_WellRing", pal["rubble"], rt, smooth=True); w.ring(0.8, 1.05, 0, 0.8, 0, 360, 24); w.done()
            f = Part(top, nm + "_WellFrame", pal["timber"], rt); f.boxz((0.12, 0.12, 2.0), (-1.0, 0, 0)); f.boxz((0.12, 0.12, 2.0), (1.0, 0, 0)); f.box((2.2, 0.12, 0.12), (0, 0, 2.0)); f.done()
        elif no == 30:
            aa_pit(top, rt, nm)
        elif no == 31:
            s = Part(top, nm + "_SpikedStakes", pal["timber_light"], rt)
            for k in range(30):
                px, py = random.uniform(-4, 4), random.uniform(-4, 4)
                s.rod((px, py, 0), (px + random.uniform(-0.3, 0.3), py + random.uniform(-0.3, 0.3), random.uniform(0.6, 1.1)), 0.035, 6)
            s.done()
        elif no == 32:
            g = Part(top, nm + "_GallowFrame", pal["timber"], rt)
            g.boxz((2.2, 2.2, 1.3), (0, 0, 0)); g.boxz((0.2, 0.2, 3.2), (-0.9, 0, 1.3)); g.boxz((0.2, 0.2, 3.2), (0.9, 0, 1.3)); g.box((2.2, 0.2, 0.2), (0, 0, 4.5))
            g.beam((-0.9, 0, 3.8), (-0.3, 0, 4.4), 0.1); g.done()
            n = Part(top, nm + "_Rope", pal["rope"], rt); n.rod((0, 0, 4.4), (0, 0, 3.2), 0.02); n.done()
        elif no == 33:
            rd.sign_board(top, rt, pal, nm + "_Sign_TrenchRoute", (-11.8, -1.8), 0.0, 0.9, 0.42, "Trench Route", panel_z=0.8, title_size=0.1)
            t = Part(top, nm + "_TrenchSandbags", pal["sandbag"], rt)
            zz = [(-10, 0), (-6, 2), (-2, -1), (2, 2), (6, -1), (10, 1)]
            for (ax, ay), (bx, by) in zip(zz, zz[1:]):
                for s in (-0.8, 0.8): t.beam((ax, ay + s, 0.3), (bx, by + s, 0.3), 0.6, 0.6)
            t.done()
        elif no == 34:
            g = Part(top, nm + "_GuillotineFrame", pal["timber"], rt)
            g.boxz((1.4, 2.4, 0.3), (0, 0, 0)); g.boxz((0.15, 0.15, 3.2), (-0.35, 0, 0.3)); g.boxz((0.15, 0.15, 3.2), (0.35, 0, 0.3)); g.box((0.9, 0.2, 0.15), (0, 0, 3.5)); g.done()
            b = Part(top, nm + "_Blade", pal["steel"], rt); b.box((0.55, 0.05, 0.35), (0, 0, 2.8)); b.done()
            rd.sign_board(top, rt, pal, nm + "_Plaque_Guillotine", (0.0, -1.75), 0.0, 0.7, 0.3, "Guillotine",     # (video sample4)
                          panel_mat=pal["dark"], text_mat=pal["white"], panel_z=0.6, title_size=0.11)
        elif no == 35 or "armoury" in L:
            v = Part(top, nm + "_ArmouryVault", pal["concrete"], rt)
            arch_band(v, 4.0, 1.0, 0.25, 5.0, (0, 0, 0))
            end_wall(v, 4.0, 1.0, 0.25, 2.375); end_wall(v, 4.0, 1.0, 0.25, -2.375, [(0.0, 1.0, 2.0)])
            v.done()
            fl = Part(top, nm + "_Floor", pal["concrete_dark"], rt); fl.box((3.5, 4.5, 0.06), (0, 0, 0)); fl.done()
            d = Part(top, nm + "_SteelDoor_Open", pal["camo"], rt); door_leaf(d, (-0.5, -2.2), 1.0, 2.0, 0, 85); d.done()
            rk = Part(top, nm + "_RifleRacks", pal["timber"], rt)      # open timber racks: butt trough, back board, notched top rail
            for sx in (-1.45, 1.45):
                wx = sx + (0.17 if sx > 0 else -0.17)
                rk.boxz((0.4, 3.0, 0.15), (sx, 0.5, 0)); rk.boxz((0.03, 3.0, 1.3), (wx, 0.5, 0.0))
                rk.box((0.12, 3.0, 0.06), (sx + (0.1 if sx > 0 else -0.1), 0.5, 1.15))
                for yy in (-0.95, 0.5, 1.95): rk.boxz((0.4, 0.06, 1.3), (sx, yy, 0))
                for k in range(14): rk.box((0.12, 0.05, 0.03), (sx + (0.1 if sx > 0 else -0.1), -0.85 + k * 0.21, 1.195))
            rk.done()
            if crate:
                instance(top, nm + "_PH_WoodenMilitaryCrate", crate, (-1.2, -3.4, 0), 0.3, 1.0, rt)
                for k in range(3): instance(top, nm + f"_PH_AmmoBox_{k}", ammo, (0.6 + k * 0.3, -3.3, 0), 0.0, 1.0, rt)
        elif no == 36:
            bl_gun_6inch(top, rt, nm)
        elif "car park" in L and "vip" not in L:
            p = Part(top, nm + "_AsphaltPad", pal["asphalt"], rt); p.box((18, 12, 0.05), (0, 0, 0.025)); p.done()
        elif "water tank" in L:
            t = Part(top, nm + "_WaterTank", M("TankSteel", (0.55, 0.56, 0.55), 0.5, 0.6), rt, smooth=True); t.cyl(2.0, 3.0, (0, 0, 3.5)); t.done()
            s = Part(top, nm + "_TankStand", pal["steel"], rt)
            for a in range(4): s.rod((1.4 * math.cos(R(45 + 90 * a)), 1.4 * math.sin(R(45 + 90 * a)), 0), (1.4 * math.cos(R(45 + 90 * a)), 1.4 * math.sin(R(45 + 90 * a)), 2.0), 0.08)
            s.done()
        elif "generator" in L:
            block_building(top, rt, nm, 6, 5, 3.0, pal["zinc"], ph, 0.8)
        elif "jetty" in L:
            j = Part(top, nm + "_TimberDeck", pal["timber_light"], rt); j.box((20, 3, 0.2), (0, 0, 1.2))
            for k in range(8):
                for s in (-1.3, 1.3): j.cyl(0.15, 2.6, (-9.5 + k * 2.7, s, 0.1))
            j.done()
        elif "submarine" in L:
            s = Part(top, nm + "_Slipway", pal["concrete"], rt); s.quad([(-3, -5, 0.6), (3, -5, 0.6), (3, 5, -0.8), (-3, 5, -0.8)]); s.done()
        elif "vip" in L:
            # P02, P02b (2024): the car park in front of the gate is flat asphalt LEVEL with the gate, with white arrows and
            # "DROP ZONE" painted on it. At the sketch position (+-30 m) and the terrain height there it sat 1.74 m below the
            # gate behind a bank of leaf litter. It now fills the strip in front of the gate, at the gate's level.
            rt.location = (0.0, -7.6, 0.0); rt.rotation_euler = (0, 0, 0)
            p = Part(top, nm + "_AsphaltPad", pal["asphalt"], rt); p.box((22, 12.6, 0.05), (0, 0, -0.005)); p.done()
            wp_ = Part(top, nm + "_RoadPaint_White", M("RoadPaintWhite", (0.85, 0.85, 0.82), 0.7), rt)
            for (cx, cy, dr) in ((-4.0, 1.5, -math.pi / 2), (4.0, -1.5, math.pi / 2), (0.0, 3.8, -math.pi / 2)):
                c_, s_ = math.cos(dr), math.sin(dr)
                def P2(u_, v_, cx=cx, cy=cy, c_=c_, s_=s_): return (cx + u_ * c_ - v_ * s_, cy + u_ * s_ + v_ * c_, 0.025)
                wp_.quad([P2(0.3, 0.45), P2(0.9, 0.0), P2(0.3, -0.45), P2(0.45, 0.0)]); wp_.quad([P2(0.45, 0.12), P2(0.45, -0.12), P2(-0.9, -0.12), P2(-0.9, 0.12)])
            wp_.done()
            face_text(top, rt, nm + "_DropZoneText", Matrix.Translation((0.0, 1.0, 0.026)) @ Matrix.Rotation(R(-90), 4, 'X'),   # lies flat, reads from the north
                      [("DROP ZONE", 0.55, (0, 0), 'CENTER', load_font("Arial Bold.ttf"), 4.5)], M("RoadPaintWhite", (0.85, 0.85, 0.82), 0.7), res=4)
            # P02b (2024), left of the gate seen from the drop-off: an oval "WAR MUSEUM PAINTBALL PARK" sign on two posts with a
            # grey cut-out soldier behind it, a red-and-white "AWAS" (caution) sign, flag poles along the east edge, a low timber
            # picket fence and pink bougainvillea. Positions read from the photo (+-2 m); local frame: x = -E, y = 7.6 - N.
            def L_(E_, N_): return (-E_, 7.6 - N_)
            TH = R(78)                                     # board faces west-north-west, towards the drop-off and the road
            Fr = lambda E_, N_, z_: Matrix.Translation((*L_(E_, N_), z_)) @ Matrix.Rotation(TH, 4, 'Z')
            po = Part(top, nm + "_SignPosts", pal["timber"], rt)
            for du in (-0.75, 0.75):
                q_ = Fr(9.6, 2.6, 0) @ Vector((du, 0.05, 0)); po.boxz((0.12, 0.12, 2.3), (q_.x, q_.y, 0.0), (0, 0, TH))
            q_ = Fr(8.2, 2.0, 0) @ Vector((0, 0.03, 0)); po.boxz((0.07, 0.07, 1.5), (q_.x, q_.y, 0.0), (0, 0, TH))
            po.done()
            ov = Part(top, nm + "_PaintballOvalSign", M("PaintballSignGreen", (0.08, 0.22, 0.1), 0.6), rt)
            f0 = Fr(9.6, 2.6, 1.7); seg_ = 28
            for dy_ in (0.0, 0.04):                        # two faces of a 4 cm board
                vs_ = [ov.bm.verts.new(f0 @ Vector((1.05 * math.cos(2 * math.pi * i / seg_), dy_, 0.55 * math.sin(2 * math.pi * i / seg_)))) for i in range(seg_)]
                ov.bm.faces.new(vs_ if dy_ else list(reversed(vs_)))
            ov.done(recalc=False)
            rim = Part(top, nm + "_PaintballOvalRim", pal["sign_yellow"], rt)
            for i in range(seg_):
                a0_, a1_ = 2 * math.pi * i / seg_, 2 * math.pi * (i + 1) / seg_
                p0_ = f0 @ Vector((1.05 * math.cos(a0_), -0.005, 0.55 * math.sin(a0_))); p1_ = f0 @ Vector((1.05 * math.cos(a1_), -0.005, 0.55 * math.sin(a1_)))
                rim.beam(p0_, p1_, 0.05, 0.05)
            rim.done()
            face_text(top, rt, nm + "_PaintballText", f0 @ Matrix.Translation((0, -0.01, 0)),
                      [("WAR MUSEUM", 0.2, (0, 0.15), 'CENTER', load_font("Arial Bold.ttf"), 1.6),
                       ("PAINTBALL PARK", 0.15, (0, -0.15), 'CENTER', load_font("Arial Bold.ttf"), 1.6)], pal["sign_yellow"], res=4)
            # cut-out soldier (flat grey silhouette, rifle at the shoulder), 1 m behind the sign
            sil = [(-0.22, 0), (-0.08, 0), (-0.05, 0.8), (0.05, 0.8), (0.08, 0), (0.22, 0), (0.18, 0.95), (0.28, 1.45), (0.4, 1.2),
                   (0.46, 1.25), (0.3, 1.62), (0.12, 1.6), (0.12, 1.66), (0.18, 1.72), (0.12, 1.86), (-0.12, 1.86), (-0.18, 1.72),
                   (-0.12, 1.66), (-0.12, 1.6), (-0.3, 1.5), (-0.2, 0.95)]
            so = Part(top, nm + "_CutoutSoldier", M("CutoutGrey", (0.42, 0.43, 0.42), 0.7), rt)
            q_ = Fr(10.4, 2.0, 0) @ Vector((0.3, 0, 0)); so.prism(sil, 0.03, (q_.x, q_.y, 0.0), (0, 0, TH)); so.done()
            aw = Part(top, nm + "_AwasBoard", pal["white"], rt); f1 = Fr(8.2, 2.0, 1.25)
            _wb = f1 @ Vector((0, 0.0, 0)); aw.box((0.62, 0.02, 0.42), (_wb.x, _wb.y, _wb.z), (0, 0, TH)); aw.done()
            ab = Part(top, nm + "_AwasBand", pal["sign_red"], rt)
            for dz_ in (0.15, -0.15):
                _wb = f1 @ Vector((0, -0.012, dz_)); ab.box((0.62, 0.004, 0.09), (_wb.x, _wb.y, _wb.z), (0, 0, TH))
            ab.done()
            face_text(top, rt, nm + "_AwasText", f1 @ Matrix.Translation((0, -0.012, 0)),
                      [("AWAS", 0.14, (0, 0), 'CENTER', load_font("Arial Bold.ttf"), 0.55)], pal["sign_red"], res=4)
            # picket fence along the east edge, flag poles and bougainvillea inside it
            fe = Part(top, nm + "_PicketFence", pal["timber_light"], rt)
            fx_ = L_(11.1, 0)[0]
            for k in range(int((13.5 - 1.4) / 0.16)):
                fe.boxz((0.03, 0.09, 0.85), (fx_, L_(0, 1.4 + k * 0.16)[1], 0.0))
            for zr in (0.25, 0.65): fe.box((0.03, 13.5 - 1.4, 0.07), (fx_ + 0.03, L_(0, 7.45)[1], zr))
            fe.done()
            fp = Part(top, nm + "_FlagPoles", M("FlagPoleWhite", (0.8, 0.8, 0.78), 0.4, 0.5), rt)
            import sv_flags                              # cloth flags flying north (twin -y), painted atlas (Dec 2026)
            fc_ = Part(top, nm + "_Flags_Cloth", sv_flags.atlas_material(), rt, smooth=True)
            # two poles today (user's Street View check, Dec 2026): Malaysia and Penang. Which two of the earlier five
            # spots they stand on is not known; the two nearest the gate are used.
            for k, (N_, kind_) in enumerate(((4.2, "malaysia"), (6.4, "penang"))):
                x_, y_ = L_(10.7, N_); fp.cyl(0.04, 6.0, (x_, y_, 3.0), seg=8)
                sv_flags.flying_flag(fc_, kind_, (x_, y_, 5.92), 1.2, 0.6, wind_deg=270 + (k % 3 - 1) * 7,
                                     droop_deg=22 + (k * 5) % 9, amp=0.08, waves=1.3 + 0.1 * (k % 2), phase=0.17 * k)
            fp.done(); fc_.done(recalc=False)
            bg_ = Part(top, nm + "_Bougainvillea", M("BougainvilleaPink", (0.75, 0.1, 0.45), 0.8), rt)
            bl_ = Part(top, nm + "_BougainvilleaLeaves", pal["leaves"], rt)
            rnd_ = random.Random(31)
            # bushes of small two-sided cards (leaves in green, bracts in magenta) gathered on the surface of a rounded
            # mass, not faceted balls (Dec 2026: they read as "green things", like the B14 bed did)
            def card_(prt, cx, cy, cz, sz):
                a_ = rnd_.uniform(0, 2 * math.pi); t_ = rnd_.uniform(-1.0, 1.0); ca, sa = math.cos(a_), math.sin(a_)
                ux, uy, uz = ca * math.cos(t_), sa * math.cos(t_), math.sin(t_)
                P_ = [(cx + ux * p_ * sz - sa * q_ * sz, cy + uy * p_ * sz + ca * q_ * sz, cz + uz * p_ * sz)
                      for p_, q_ in ((-0.5, 0.0), (0.0, -0.3), (0.5, 0.0), (0.0, 0.3))]
                prt.bm.faces.new([prt.bm.verts.new(q) for q in P_]); prt.bm.faces.new([prt.bm.verts.new(q) for q in reversed(P_)])
            for N_ in (5.3, 7.5, 9.7, 11.9):
                x_, y_ = L_(10.3, N_)
                rx_, ry_, rz_ = rnd_.uniform(0.55, 0.7), rnd_.uniform(0.8, 1.0), rnd_.uniform(0.6, 0.75)
                for j in range(150):
                    th_ = rnd_.uniform(0, 2 * math.pi); ph_ = math.acos(rnd_.uniform(-0.2, 1.0)); rr_ = rnd_.uniform(0.75, 1.0)
                    px_ = x_ + rx_ * rr_ * math.sin(ph_) * math.cos(th_); py_ = y_ + ry_ * rr_ * math.sin(ph_) * math.sin(th_)
                    pz_ = 0.15 + rz_ + rz_ * rr_ * math.cos(ph_)
                    pink_ = rnd_.random() < (0.35 + 0.35 * max(0.0, math.cos(ph_)))     # more bracts on top
                    card_(bg_ if pink_ else bl_, px_, py_, pz_, rnd_.uniform(0.12, 0.2) if pink_ else rnd_.uniform(0.14, 0.24))
            bg_.done(recalc=False); bl_.done(recalc=False)
        else:
            block_building(top, rt, nm, 8, 6, 3.0, rf, ph, 1.2)
        if r["type"] == "sketch_relic":
            # board at a front corner; take the left one when the right one is close to another model's footprint
            # (a neighbour at another level would bury or float it)
            import ground as _gr
            Rb = rt.matrix_basis.copy()
            def _clear(lx, ly):
                w = Rb @ Vector((lx, ly, 0))
                ds = [_gr.foot_dist(w.x, w.y, q) for x0_, x1_, y0_, y1_, q, z_, n_ in _gr.PADS
                      if n_ != rt.name and x0_ - 12 < w.x < x1_ + 12 and y0_ - 12 < w.y < y1_ + 12]
                return min(ds) if ds else 99.0
            bx = 4.5 if _clear(4.5, -4.5) >= min(_clear(-4.5, -4.5), 4.0) else -4.5
            interp_board(top, rt, nm, (bx, -4.5, 0), no, BOARD_NAMES.get(no, r["name"]))
    # war memorial "To Our Glorious Dead" (not on the sketch map; position estimated, de-overlapped like the relics)
    nm = "F_War_Memorial_To_Our_Glorious_Dead"; x, y = MEMORIAL_POS
    if nm in RELIC_OFFSETS: x, y = x + RELIC_OFFSETS[nm][0], y + RELIC_OFFSETS[nm][1]
    memorial.memorial(top, root(top, nm + " (approx. sketch position)", x, y, MEMORIAL_ROT), nm, pal)
    finish(top, os.path.join(OUT, "penang_war_museum_R_sketch_relics.blend"), "R01-R37 + named features from the museum sketch map (approximate massing)")


def pillbox_types():
    """Stand-alone PB3 / PB4 type files (the same builders the site map uses), each on a small ground disc."""
    for key, fn, lab, desc in (("PB3_pillbox_hexagonal_hill", pillboxes.hill_pillbox, "R01_Pill_box",
                                "PB3 hexagonal hill pillbox as built (reference; the map shows its ruin)"),
                               ("PB3_pillbox_hexagonal_hill_ruin", pillboxes.ruined_hill_pillbox, "R37_Pill_box",
                                "PB3 ruin as shown today: sketch-map pill boxes #1, #2, #37"),
                               ("PB4_pillbox_round_coastal", pillboxes.coastal_pillbox, "F_Pill_box_(coast)",
                                "PB4 small round coastal pillbox (the four coastal pill boxes)")):
        reset_scene(); pal_ = palette()
        top = collection("PWM_" + key)
        rt = root(top, lab + " (type model)", 0, 0, 0, z=0.0)
        fn(top, rt, lab, pal_)
        g = Part(top, key + "_GroundDisc", pal_["grass"], rt); g.cyl(7.0, 0.1, (0, 0, -0.05), seg=48); g.done()
        finish(top, os.path.join(OUT, f"penang_war_museum_{key}.blend"), desc)


{"pillbox_types": pillbox_types, "gun_emplacement": gun_emplacement, "watchtower": watchtower, "bunker": bunker, "amenities": amenities,
 "walkway": walkway, "courtyard": courtyard, "barrack_blue": barrack_blue, "satellite": satellite,
 "sketch_relics": sketch_relics}[TARGET]()
