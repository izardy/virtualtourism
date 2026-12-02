"""B03 ticket counter and the ticket building's arched door, from Street View P04 (2013). Two flaws found from the tour:
- The booth's counter (a front run across the passage plus a run along the cafe wall) closed the 3.2 m passage between the
  cafe (B07) and the ticket building completely, so the visitor could not get past the main entrance stop. In P04 the
  counter is a long dark-timber run parallel to the building's facade, with a short return to the facade at the plaza end;
  visitors walk past it on the cafe side. It is rebuilt that way: the long run 1.25 m in front of the facade, the return at
  the plaza end, an L-shaped top with the brochure shelf, and the three small flags moved to hang over the long run. The
  passage beside it stays 1.7 m wide (cafe wall to counter).
- The "arched door" (P04) was a full 1 m timber disc on the wall, centred on the door head: from the plaza it looked like a
  ball hanging in the doorway. It is now a half-round timber arch round a dark glazed fanlight above the door, with timber
  jambs down both sides.
The plaza is a hand-made file with no builder, so this edits it in place (back it up first). Re-runnable: it removes the old
counter and disc and its own parts before building them again.
  Blender -b --factory-startup site_structures/penang_war_museum_B03_B04_B06_entrance_plaza.blend --python plaza_counter_arch.py -- --save
then re-run ground_pads.py (check ground_pads.json is unchanged), build_interiors.py and assemble_sitemap.py."""
import bpy, bmesh, math, sys, os
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwm_lib import Part, M

OLD = ("BoothCounterF", "BoothCounterL", "BoothCounterTop", "BldgDoorArch", "BldgDoorFanlight")
for o in [o for o in bpy.data.objects if o.name.split(".")[0] in OLD or o.name.startswith("BoothCounter")]:
    me = o.data; bpy.data.objects.remove(o)
    if me and me.users == 0: bpy.data.meshes.remove(me)

TIMBER = bpy.data.materials["Timber2"]
PIV, ROOT = bpy.data.objects["TicketBooth_Pivot"], bpy.data.objects["WarMuseumEntrance2_Root"]
booth, bldg = bpy.data.collections["TicketBooth"], bpy.data.collections["TicketBuilding"]

# ---- counter, in the booth pivot's frame (pivot at plaza (1.9, 21.5); facade at local x 1.7, cafe wall at local x -1.5)
XR = 0.45                                        # centre line of the long run (1.25 m in front of the facade)
c = Part(booth, "BoothCounterRun", TIMBER, PIV)
c.boxz((0.12, 1.92, 1.1), (XR, 0.0, 0.0))                       # long run, parallel to the facade
c.boxz((1.17, 0.12, 1.1), ((XR - 0.06 + 1.62) / 2, -0.9, 0.0))  # return at the plaza end, stops at the facade plinth
c.done(recalc=False)
t = Part(booth, "BoothCounterTop", TIMBER, PIV)
t.box((0.4, 2.0, 0.05), (XR - 0.08, 0.0, 1.125))                # top with the brochure shelf overhanging the visitor side
t.box((1.27, 0.4, 0.05), ((XR + 1.62) / 2, -0.98, 1.125))
t.done(recalc=False)
for k, n in enumerate(("BoothFlag0", "BoothFlag1", "BoothFlag2")):   # small flags along the counter, not over the passage
    f = bpy.data.objects.get(n)
    if f: f.location = (XR, -0.55 + 0.55 * k, (1.9, 1.85, 1.95)[k]); f.rotation_euler = (0, 0, math.pi / 2)

# ---- arched door head, in the plaza root's frame (root z = plaza 1.16): door opening y 16.8-17.8, head at local z 2.0,
#      west wall outer face at x 3.6
YC, ZH, X0, X1 = 17.3, 2.0, 3.565, 3.605
TO_WALL = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0)))   # ring frame (x, y, z) -> wall frame: x along the wall (y), y up, z out
a = Part(bldg, "BldgDoorArch", TIMBER, ROOT)
a.ring(0.5, 0.62, 0.0, X1 - X0, 0, 180, 24)
bmesh.ops.rotate(a.bm, verts=a.bm.verts, cent=(0, 0, 0), matrix=TO_WALL)
bmesh.ops.translate(a.bm, vec=(X0, YC, ZH), verts=a.bm.verts)
for yy in (YC - 0.56, YC + 0.56):                     # jambs from the plinth top (0.3) to the springing line
    a.box((X1 - X0, 0.12, ZH - 0.3), ((X0 + X1) / 2, yy, 0.3 + (ZH - 0.3) / 2))
for ang in (60, 120):                                 # two glazing bars across the fanlight
    r = math.radians(ang)
    a.beam(((X0 + X1) / 2 - 0.006, YC, ZH), ((X0 + X1) / 2 - 0.006, YC + 0.5 * math.cos(r), ZH + 0.5 * math.sin(r)), 0.03, 0.025)
a.done(recalc=False)
g = Part(bldg, "BldgDoorFanlight", M("FanlightGlass", (0.04, 0.06, 0.07), 0.15), ROOT)
g.ring(0.0, 0.5, 0.0, 0.01, 0, 180, 24)
bmesh.ops.rotate(g.bm, verts=g.bm.verts, cent=(0, 0, 0), matrix=TO_WALL)
bmesh.ops.translate(g.bm, vec=(3.588, YC, ZH), verts=g.bm.verts)
g.done(recalc=False)
print("COUNTER + ARCH built")
if "--save" in sys.argv:
    bpy.ops.file.pack_all(); bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
