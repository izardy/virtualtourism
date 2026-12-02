# Blender: Muzium Perang Penang model

**Current build (2026-11-27): from the digital twin.** `blender/penang_war_museum/` is the Penang War Museum digital twin (method and tools: `blender/reproduce.md`). Build the web model in background Blender, then optimize:
```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/scripts/twin_pipeline.py -- --site muzium_perang
VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh && VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh mobile
```
`twin_pipeline.py` runs `twin_build.py` (twin -> web scene), `place_props.py`, `export_muzium.py`, `build_tour_paths.py` and `export_mobile.py`. Everything site-specific (twin folder, file names, spawn, which twin point each story stands at, tour order, audio, special cases) is in `blender/sites/<site>.py`; a new destination copies `muzium_perang.py` (see `.kiro/steering/new-destination.md`). Working files go to `blender/out/<site>/`; the pipeline copies the map points to `app/static/data/<site>_points.json` itself. After a build that moved hotspots, copy the `gltf_xyz` values from `blender/out/<site>/hotspots.json` into `app/destinations/<site>.py` and run `flask --app app sync-destinations`.

The old sketch-map builder (`build_muzium.py`, `extract_reeaki.py`, `user_models.py` and their map data) was removed on 2026-11-30; git history has it.

## Rebuild
1. Sync the twin first if it changed: `sh ~/Desktop/blender/sync_with_virtualtourism.sh <twin_folder> <site>` (no arguments = Penang).
2. `twin_pipeline.py` (command above) runs, in order, in background Blender with `--factory-startup` (never in an open Blender):
   - `blender/scripts/twin_build.py`: the twin's structures, terrain, sea and markers baked into web roles (`floor_*`, `struct_*`, `deco_*`, `deco_text_*`), hotspot and `loc_*` empties, spawn; materials from `scene_lib.py`
   - `blender/scripts/place_props.py`: decimated Poly Haven props, trees thinned by `thin_tree.py`, scatter
   - `blender/scripts/export_muzium.py`: writes `blender/out/<site>/<site>_raw.glb`
   - `blender/scripts/build_tour_paths.py`: computes the guided-tour routes on the scene and writes `app/static/data/<site>_tour.json`
   - `blender/scripts/export_mobile.py`: writes `blender/out/<site>/<site>_mobile_raw.glb` (phone version: Poly Haven 1k textures, every tree one tier cheaper, half the distant trees); it restores the scene afterwards
3. `VT_SITE=<site> sh blender/scripts/optimize_glb.sh` writes `app/static/models/<site>.glb` (textures capped at 2048 px); `... optimize_glb.sh mobile` writes `app/static/models/<site>_mobile.glb` (1024 px). In both, the small Poly Haven props listed in `PROPS` in the script are capped at 512 px; add new small props to that list.
4. Re-download Poly Haven assets if needed: `python3 blender/scripts/fetch_polyhaven.py` (building and ground materials go to `textures_2k/` and `textures_1k/`).

## Outputs
- `app/static/models/muzium_perang.glb`: desktop, 35.0 MB, 2.47M triangles, Draco geometry, WebP textures at most 2048 px
- `app/static/models/muzium_perang_mobile.glb`: phones and tablets, 14.7 MB, about 0.9M triangles, textures at most 1024 px. The viewer picks it when the pointer is coarse and the short screen side is at most 900 px; `?quality=full` or `?quality=lite` overrides.
- `blender/out/<site>/hotspots.json`: the hotspot positions (Blender and glTF axes, with a provisional flag) for `app/destinations/<site>.py`
- `blender/out/<site>/site_points.json`: all map and facility markers (glTF axes) for labels
- `blender/src/<site>.blend`

## Node conventions in the GLB
- Walkable: `ground_terrain`, `floor_floor`, `floor_paths`, `floor_road`, `floor_asphalt`
- `spawn`: start position, 2 m in front of the gate (the twin's VIP car park sits 1.74 m below the gate, so further out the visitor cannot climb the bank)
- `hotspot_<slug>` (10), `loc_<n>_<name>` (map points 1 to 37), `loc_fac_*` (facilities), `loc_escape_route_shaft`, `loc_memorial_plaque`
- `deco_text_*`: readable lettering of signs, yellow boards ("No. N" and the structure's name) and the memorial plaque. Each is its own small mesh and is never decimated: inside a merged site-wide mesh, `simplify` (error relative to mesh size) shreds the letters
- Memorial (since 2026-11-29): built by the twin (`tools/memorial.py`) from `reference/muzium_perang/photos/memorial-zone`: chain guard, black granite plaque with the photographed wording; `loc_memorial_plaque` and the hotspot stand on the paving in front of it
- `crawl_<n>_a` / `_b`: the two ends of a crawl passage (from the twin's `*Crawl*_Floor`), and `ladder_<n>_bottom` / `_top` / `_exit` (from `*Ladder*` objects that stand on a floor and have a walkable spot at the top). The viewer crouches the visitor in the passage and climbs the ladder. Plain empties, not `loc_*` pins. A terrain-cut marker over a shaft (`*OpenCut` with `Mouth` or `Shaft` in its name) is never baked as a floor, or it would cap the hole
- Pins and hotspot markers sit on the walkable floor under them; sketch features (`F_*` rows) take their positions from the twin's own roots, one pin per copy; each tour stop must see its marker
- Axes after export: x east, y up, z south

## Known limitations
- Provisional placements: the memorial, escape route (shaft climb is only 4.5 m instead of 9 m because the DEM hill is not steep enough there), Japanese tunnel, underground bunker, observation post, command centre and prison. Lookout Point is the surveyed B05 timber lookout tower.
- Building sizes are inferred from photos and the standard 1930s 6-inch coast battery layout (no dimensions are published; see `reference/muzium_perang/NOTES.md`, "Building research"). Gun bays, lock-up cells, exhibition rooms, the memorial and the tunnels have interiors built from the reference photos. The office (3), intelligence room (11), communication centre (8), armoury (35), generator room (6) and cook houses (12, 17) are fitted out with Poly Haven furniture and clutter; the other buildings are still empty inside.
- Terrain comes from the twin (SRTM calibrated against Street View), so slopes are approximate.
- The Poly Haven cannon is a naval-style stand-in. Trees are Poly Haven island trees thinned by `thin_tree.py` into four tiers (303 trees: 38 background, 6 hero, 135 far, 130 distant) plus a phone tier (`tpl_tree_mob`, about 2k triangles) used only by the phone model.
- The desktop GLB has many materials and images. Phones get the lighter `_mobile` model; a shared texture atlas for props would cut draw calls further.
- The optimizer step skips `flatten`, `join` and `prune` on purpose, because they delete empty marker nodes.
