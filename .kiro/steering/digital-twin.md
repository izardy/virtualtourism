---
inclusion: fileMatch
fileMatchPattern: 'blender/**'
---

# Working with the Penang War Museum digital twin

Distilled from `blender/reproduce.md` (the method), `blender/penang_war_museum/museum_survey/penang_war_museum_survey.md` (the survey) and `penang_war_museum_digital_twin_gaps.md` (the audit). Read those for detail; this file is what matters when building the app from the twin.

## What it is and who owns what
- `blender/penang_war_museum/` is a copy of the user's twin in `~/Desktop/blender/penang_war_museum/`. **The twin is the master for the model; this project is the master for the research** (`reference/`, `content/narration/`).
- The user syncs with `sh ~/Desktop/blender/sync_with_virtualtourism.sh` (Penang; other twins: `... <twin_folder> <site>`). It copies our research into the twin's `museum_survey/reference_virtualtourism/`, then the twin (tools, docs, CSV, .blend) and `reproduce.md` into this repo. It never deletes. Do not run it unless the user asks.
- After a sync: run the twin's self-check, then our build (see "Rebuild the app" below). Never edit the twin's `.blend` files or tools from this project. Report problems to the user and let the twin change.
- Another agent session may edit the same scripts (`blender/scripts/twin_build.py`, `blender/README.md`). Read the current file before changing it, and keep its changes.

## Coordinates
- Origin O = front centre of the main gate, 5.281400 N, 100.288800 E. ENU metres: `E = (lon − 100.2888) × 110 847`, `N = (lat − 5.2814) × 110 574`.
- **Twin model frame:** `x = −E`, `y = −N`, z up, z 0 = ground at the gate (the gate model faces −y, toward the road).
- **App frame:** `twin_build.py` turns everything 180° about z, so the web scene is x = E, y = N, and glTF is x east, y up, z south. Sea level is z −68.34, so the gate is about 68 m above the sea.
- `museum_survey/penang_war_museum_sitemap_points.csv` is the twin's single source of positions (columns `id, name, type, lat, lon, E_m, N_m, model_x, model_y, size_E_m, size_N_m, rot_deg_ccw, source, accuracy, sketch_match`). It was corrected by hand, so `make_sitemap.py` must never be re-run on it.
- **Root empties carry the real positions** (they include `relic_offsets.json` and hand moves). Use roots, not the CSV point. Sketch features use `F_<Name> (approx. sketch position)` roots, one per copy (`.001`…). `sketch_match` notes like "B15 (same structure…)" mean the row has no model of its own.

## Accuracy tiers (never present a guess as surveyed)
| Tier | IDs | Source | Position accuracy |
|---|---|---|---|
| Surveyed | B01–B17 | Street View, Photo Spheres, photos | ±3–6 m |
| Satellite | S1–S6 | roofs only (massing placeholders) | ±2–4 m |
| Sketch | R01–R37, F_* | museum sketch map, similarity fit | ±30 m |
Dimensions are visual estimates (±15–25 %). No measured drawings exist. Interior props are tagged `survey` or `typical`.

## Naming the app build relies on
- Top collections start with `PWM_`; the hand-modelled entrances are `WarMuseumEntrance` and `WarMuseumEntrance2`.
- Floors: `*_Floor`, `*Interior_Floor`, `*_RuinFloor` (ruins #1, #2, #37: no roof, no furniture). Stairs `*Stair*` / `*Steps*`.
- Underground: `_UG_` (covered by earth), `_NoCover` (reaches the surface), `_OpenCut` (terrain cut open: thresholds, shaft mouths), `*_FrontFacade` (portal). An `_OpenCut` over a shaft (`Mouth` / `Shaft` in the name) is a hole marker: never bake it as a floor, or it caps the hole.
- Open door leaves `…Door_Open`; furniture `INT_*` (from `build_interiors.py`); interpretation boards `_Board_`; signs `_Sign_`, `_Plaque_`.
- Lettering (`deco_text_*` in the app) is real mesh, made with `pwm_lib.face_text` or `memorial._lettering`. Never decimate it: simplifying shreds letters.
- Repeats get `.001` suffixes. Strip them (`name.split(".")[0]`) and match types by pattern, or copies are silently missed.
- Movable parts `anim_*` (today the plaza mannequin heads `anim_mannequin_head_<n>`, twin `soldier.py`) stay their own glTF nodes with their origin as the pivot; never merged, decimated or renamed. Spooky mode turns the heads.
- Crawl passages `*Crawl*_Floor` and ladders `*Ladder*` (not `*LadderShaft*`) become the viewer's crawl and ladder aids. A ladder must stand on a floor and have a walkable spot at its top.
- Stand-alone type files `PB1`–`PB4` are not on the map. The map's pillboxes are PB3 ruins (#1, #2, #37) and PB4 round coastal ones, inside `R_sketch_relics.blend`.

## The twin's self-check (must pass before building the app)
```
/Applications/Blender.app/Contents/MacOS/Blender -b blender/penang_war_museum/penang_war_museum_sitemap.blend --python blender/penang_war_museum/museum_survey/tools/check_sitemap.py
```
It runs 16 checks: floating, terrain in floors, blocked doorways, blocked fronts, intrusions, furniture in door paths, open roofs, wall gaps, terrain in openings, stairs walkable, sunk objects, slender feet, props resting, props in walls, furniture overlap, windows covered. The checks test geometry, not textures or UVs, and they don't cover what a visitor sees from a tour stop. Those are our checks.

## Rebuild the app from the twin
1. `Blender -b --factory-startup --python blender/scripts/twin_pipeline.py -- --site muzium_perang` (`twin_build.py` → `place_props.py` → `export_muzium.py` → `build_tour_paths.py` → `export_mobile.py`).
2. `VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh` and `... optimize_glb.sh mobile`.
3. The pipeline copies the map points to `app/static/data/<site>_points.json`. If hotspots moved, copy the `gltf_xyz` values from `blender/out/<site>/hotspots.json` into `app/destinations/<site>.py` and run `flask --app app sync-destinations`.
4. Check with the browser scripts (float, gate walk, chunk, phone/desktop, full tour, pin probe, marker views). Look at the views: a stop can "see" a marker and still face the back of a plaque.

## Safety rules from the method
- Always run Blender in the background with `--factory-startup`, never in the user's open Blender. The twin's tools refuse to overwrite outputs; back up first.
- Read new objects' matrices from `matrix_basis` (`matrix_world` is stale until linked and evaluated).
- Signs, boards, ropes and kerbs never shape the ground; their legs sit on the lowest ground under them.
- Poly Haven assets with rigs or geometry nodes can crash background Blender: keep plain meshes. Check what an asset is (a wall lantern needs a wall or post) and its printed size.
- Respect copyright: Timothy Tye's photos must not be copied; Google gallery captures are internal reference only; vlogs are reference only.

## Open gaps (from the audit, section 4)
Only a site visit can provide these:
- GPS at every numbered relic.
- Measured sizes.
- A drone or LiDAR terrain scan (SRTM is ±3–6 m).
- Tunnel and chamber layouts (#29, #8).
- Photos of the unphotographed relics.
- Texture photos and the sign wording.

Decisions the twin is waiting on (section 5):
- The era to model: 2013, 2024–26, or both.
- The extent: the grounds only, or the approach road and coast too.
- The interior depth: approximate now, or wait for a visit.

## New destinations
`.kiro/steering/new-destination.md` is the end-to-end process (research, twin, site file, build, content, app rows,
checks). The twin part is `reproduce.md` section 12 (worked example: Kellis Castle): make a folder next to the twin,
pick an origin, survey Street View, calibrate SRTM against the Street View altitudes, and build every building hollow
with real openings. Everything this repo needs to know about a twin is in its site file `blender/sites/<site>.py`.
