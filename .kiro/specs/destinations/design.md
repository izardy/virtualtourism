# Design: more than one destination

Process: `.kiro/steering/new-destination.md`. Twin method: `blender/reproduce.md` section 12.

## Build (`blender/`)
- `scripts/site_config.py` is exec'd at the top of `twin_build.py`, `place_props.py`, `export_muzium.py`,
  `export_mobile.py` and `build_tour_paths.py`. It reads `VT_SITE` (set by `twin_pipeline.py -- --site <site>`, default
  `muzium_perang`), exec's `sites/<site>.py` into the script's globals and defines `SITE`, `TW` (twin folder) and `OUT`
  (`blender/out/<site>/`). Missing optional hooks become no-ops.
- `sites/<site>.py` settings: `TWIN_DIR`, `SITEMAP_FILE`, `POINTS_CSV`, `TERRAIN_PREFIX`, `SEA_PREFIX`, `SKIP_FILES`,
  `SPAWN_XY`, `SPAWN_KEEP_CLEAR`, `HOTSPOTS`, `PROVISIONAL`, `HOT_AT`, `TOUR_ORDER`, `AUDIO_DIR`, `WELCOME_AUDIO`,
  `INTRO_AUDIO`, `OUTRO_AUDIO`, optional `ANCHOR_TREES` [(x, y, scale)]: hero trees planted exactly there (not moved off paths), for a tree a photographed scene is arranged around (Penang: the entrance plaza shade tree).
- Hooks, run inside `twin_build.py` with its globals (`STRUCT_OBJS`, `ROOTS`, `ROOT_MATS`, `POS`, `node()`,
  `on_floor()`, `ground_or()`, `Vector`):
  - `site_scan()`: after the structures are appended, before baking (objects still exist).
  - `site_markers()`: after the CSV markers; add markers and `POS` keys that `HOTSPOTS` refers to.
  - `hotspot_at(slug)`: position of a story whose `HOTSPOTS` entry is `None`.
  - `hotspot_extra(slug, rec)`: extra fields in `hotspots.json`: `approach` (list of 2D points through a narrow
    doorway, walked by `build_tour_paths.py` in both directions) and `face` (2D direction the visitor must stand on).
- `twin_pipeline.py` copies `out/<site>/site_points.json` to `app/static/data/<site>_points.json` at the end.
- `optimize_glb.sh` reads `VT_SITE`.
- Penang (`sites/muzium_perang.py`): hooks for the #29 escape route (marker inside the ammunition chamber, approach
  through the 0.8 m doorway) and the memorial (marker on the paving in front of the plaque, `face`).

## App (`app/`)
- `destinations/<site>.py`: `SITE`, `DESTINATION`, `HOTSPOTS`, optional `THEME`. `destinations/__init__.py`: `ALL`,
  `DEFAULT_THEME`, `site_of(dest)` (model file stem), `theme_for(dest)`.
- `seed.py`: `seed_if_empty()` adds shipped destinations missing by name (every start); `sync_destinations()` adds or
  updates destinations (by name) and hotspots (by title), never deletes. CLI: `flask --app app sync-destinations`.
- Viewer: `main.viewer` passes `theme`; `viewer.html` uses `theme.loading_chip`, `begin_button`, `chapter_title`,
  `guided_title`, `guided_length`, `guided_body`, `end_chip`, `haunt` ("on" by default; "off" hides Spooky mode for a destination where eerie night effects would not suit); `viewer.js` reads `data-intro-label` and `data-haunt`.
- Opening flight map (added 2026-12-03): optional `INTRO_MAP` in `destinations/<site>.py` (`origin` lat/lon of the model's (0, 0), `ground_y`, country and state `bbox`/`focus`, Natural Earth `adm0`/`regions`/`region`, site `half`, labels, `cues` timed to the welcome voice). `content/make_intro_map.py --site <site>` writes `static/data/<site>_intro_map.json` and `static/images/intro_map/<site>/`; the API returns it as `intro_map_url`. Without it the flight starts above the site.
- Content folders: `app/static/audio/<site>/`, `app/static/images/hotspots/<site>/`, `content/narration/<site>/`
  (`make_narration.py --site`), `reference/<site>/`.

## Sync with the twin
`~/Desktop/blender/sync_with_virtualtourism.sh <twin_folder> <site>` (defaults `penang_war_museum muzium_perang`):
`reference/<site>/` and `content/narration/<site>/` into the twin's `<survey>/reference_virtualtourism/`, the twin into
`blender/<twin_folder>/` without renders and screenshots.

## As built (2026-11-30)
- Penang moved to the layout above (research, narration, audio, story images, build outputs) and rebuilt through
  `--site muzium_perang`: same hotspots, map points and tree zones (byte-identical) and models of the same size to the byte; only the tour's audio paths changed.
- The database was updated with `sync-destinations` (audio and image paths now under `muzium_perang/`).
