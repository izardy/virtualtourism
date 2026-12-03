"""Site file: Muzium Perang Penang (Penang War Museum, Batu Maung). The template for every other destination.

A site file is plain Python exec'd by blender/scripts/site_config.py into each build script's globals, so its hooks
can use the build script's own names (POS, ROOT_MATS, node, on_floor, ...). Choose the site with VT_SITE (default
muzium_perang) or `--site <name>` on twin_pipeline.py. See .kiro/steering/new-destination.md.

Everything that differs between destinations lives here: where the twin is, how its files are named, which twin
point each story stands at, the order and titles of the guided tour, the spawn point and the voice-over files.
"""

# ---------------------------------------------------------------- the twin (blender/<TWIN_DIR>, copied from ~/Desktop/blender)
TWIN_DIR = "penang_war_museum"                                   # folder under blender/
SITEMAP_FILE = "penang_war_museum_sitemap.blend"                 # the twin's assembled site map
POINTS_CSV = "museum_survey/penang_war_museum_sitemap_points.csv"   # the twin's one source of positions
TERRAIN_PREFIX = "PWM_Terrain"                                   # terrain object in the site map
SEA_PREFIX = "Sea_"                                              # sea plane (none inland: leave it, nothing matches)
SKIP_FILES = ("_V_vegetation", "_PB1_", "_PB2_", "_PB3_", "_PB4_")   # vegetation and stand-alone type files in site_structures/

# ---------------------------------------------------------------- the visitor
SPAWN_XY = (0.0, 2.0)          # app frame (x east, y north), 2 m in front of the gate; the gate faces north to the road
SPAWN_KEEP_CLEAR = [0.0, -4.0, 14.0]   # x, y, radius: no trees or props on the gate and its passage
# hero trees planted exactly here (x, y in the app frame, scale), not moved off paths: a tree that a photographed scene is
# arranged around. Penang: the big shade tree at the entrance plaza; the WAR MUSEUM billboard is fixed to it and the
# statue, the check-point board and the Union Jack stand round its trunk (Street View P04b; twin plaza_streetview.py TRUNK)
ANCHOR_TREES = [(9.37, -23.11, 1.9)]

# story slug -> twin point id (a row id of POINTS_CSV, or a key a hook adds to POS); None = set by a hook
HOTSPOTS = {
    "main-entrance": "B03", "weapons-display": "B17", "lookout-point": "B05", "japanese-tunnel": "R26",   # B05: the survey's "timber lookout tower"
    "escape-route": "R29_escape", "observation-tower": "R24", "command-centre": "R11", "underground-bunker": "R08",
    "prison-area": "R19", "memorial-zone": None,
}
PROVISIONAL = {"memorial-zone", "escape-route", "japanese-tunnel", "underground-bunker", "observation-tower",
               "command-centre", "prison-area"}
# where a structure's root is not where a visitor should look: the Main Entrance story starts at the ticket booth
HOT_AT = {"main-entrance": (-1.9, -19.6)}

# ---------------------------------------------------------------- the guided tour (build_tour_paths.py)
# the order of the story: purpose of the fort, the sea view, the tunnels, the command rooms, the prison, then remembrance
TOUR_ORDER = [
    ("main-entrance", "Main Entrance"), ("lookout-point", "Lookout Point"), ("weapons-display", "Weapons Display"),   # the lookout tower stands by the gate
    ("japanese-tunnel", "Japanese Tunnel"), ("escape-route", "Escape Route"), ("observation-tower", "Observation Tower"),
    ("command-centre", "Command Centre"), ("underground-bunker", "Underground Bunker"), ("prison-area", "Prison Area"),
    ("memorial-zone", "Memorial Zone"),
]
AUDIO_DIR = "audio/muzium_perang"                                # under app/static; narration from content/narration/muzium_perang
WELCOME_AUDIO = AUDIO_DIR + "/welcome-muzium-perang.mp3"         # opening flight voice-over (viewer.js)
INTRO_AUDIO = AUDIO_DIR + "/tour-intro.mp3"
OUTRO_AUDIO = AUDIO_DIR + "/tour-outro.mp3"


# ---------------------------------------------------------------- hooks (optional; a new site can leave them out)
def site_scan():
    """Runs right after the twin's structures are appended (objects still exist): read anything the markers need later.
    Penang: the escape route stands inside the #29 ammunition chamber, and its 0.8 m doorway gets a hand-set approach."""
    global ESCAPE_POS, ESCAPE_APPROACH
    ESCAPE_POS = ESCAPE_APPROACH = None
    esc = next((o for o in STRUCT_OBJS if o.name.startswith("R29_UG_Chamber_Floor")), None)
    if esc is not None:
        vs = [esc.matrix_world @ v.co for v in esc.data.vertices] if esc.type == "MESH" else []
        if vs: ESCAPE_POS = (sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs), max(v.z for v in vs))
    def centroid(prefix):
        o = next((o for o in STRUCT_OBJS if o.name.startswith(prefix) and o.type == "MESH"), None)
        if o is None or not o.data.vertices: return None
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        return Vector((sum(v.x for v in vs) / len(vs), sum(v.y for v in vs) / len(vs), max(v.z for v in vs)))
    # 1.4 m in front of the threshold, the threshold, 1.4 m inside (direction from the threshold to the passage floor)
    th, pf = centroid("R29_Threshold_OpenCut"), centroid("R29_UG_Passage_Floor")
    if th is not None and pf is not None:
        d = (pf - th); d.z = 0; d.normalize()
        ESCAPE_APPROACH = [[round(v, 2) for v in (th - d * 1.4)[:2]], [round(v, 2) for v in th[:2]], [round(v, 2) for v in (th + d * 1.4)[:2]]]


def site_markers():
    """Runs after the CSV markers exist (POS filled): add site-specific markers and POS keys used by HOTSPOTS.
    Penang: the escape-route point, and the memorial "To Our Glorious Dead" (built by the twin's tools/memorial.py, root
    F_War_Memorial_...): its marker stands on the paving 1.1 m in front of the plaque, facing the wording."""
    global MEM_MAT, MEM_XYZ
    POS["R29_escape"] = ESCAPE_POS or POS["B12"]
    MEM_MAT = next((m for n, m in ROOT_MATS.items() if n.startswith("F_War_Memorial")), None)   # (objects are baked away by now)
    if MEM_MAT is not None:
        p = MEM_MAT @ Vector((0.0, -1.1, 0.0))
        mx, my = p.x, p.y; mz = on_floor(mx, my, MEM_MAT.translation.z)
    else:                                                              # older twin without the memorial: provisional spot
        mx, my = (POS["R34"][0] + POS["R05"][0]) / 2 + 6.0, (POS["R34"][1] + POS["R05"][1]) / 2
        mz = ground_or(mx, my, POS["R34"][2])
    MEM_XYZ = (mx, my, mz)
    node("loc_memorial_plaque", mx, my, mz, label="To Our Glorious Dead (provisional location)")


def hotspot_at(slug):
    """Position for a story whose HOTSPOTS entry is None."""
    if slug == "memorial-zone": return MEM_XYZ
    raise KeyError(slug)


def hotspot_extra(slug, rec):
    """Extra fields for a story's record in hotspots.json: `approach` (hand-set route through a narrow doorway, used by
    build_tour_paths.py) and `face` (the side a visitor must stand on, e.g. the front of a plaque)."""
    if slug == "escape-route" and ESCAPE_APPROACH: rec["approach"] = ESCAPE_APPROACH
    if slug == "memorial-zone" and MEM_MAT is not None:
        f = (MEM_MAT.to_3x3() @ Vector((0.0, -1.0, 0.0))); f.z = 0; f.normalize()
        rec["face"] = [round(f.x, 3), round(f.y, 3)]
