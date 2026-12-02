---
inclusion: always
---

# Onboarding a new destination (end to end)

Use this whenever the user asks to add a place (for example "onboard Kellis Castle"). Muzium Perang Penang is the
worked example of every file below: copy it, never edit it to make the new site. Track the work in a copy of
`.kiro/specs/destinations/tasks.md` (one task list per destination).

## The site name is the contract
Pick one lower-case site name with underscores (for example `kellis_castle`) and use it everywhere:

| What | Where |
|---|---|
| Research (not shipped) | `reference/<site>/` (`NOTES.md`, `photos/<story-slug>/INFO.md`, `sitemap/`, `video/`) |
| Narration text | `content/narration/<site>/<story-slug>.txt` (+ `tour-intro`, `tour-outro`, `welcome-<site-with-dashes>`) |
| Digital twin (built by the user's Blender agent, see below) | `~/Desktop/blender/<twin_folder>/`, copied into `blender/<twin_folder>/` |
| Build settings and special cases | `blender/sites/<site>.py` |
| Build outputs (git-ignored) | `blender/out/<site>/`, `blender/src/<site>.blend` |
| Models | `app/static/models/<site>.glb`, `<site>_mobile.glb` (40 MB / 20 MB budget) |
| Tour route and map labels | `app/static/data/<site>_tour.json`, `<site>_points.json` |
| Audio, story images | `app/static/audio/<site>/`, `app/static/images/hotspots/<site>/` |
| Thumbnail, hero, gallery | `app/static/images/<site>_thumb.jpg`, `<site>_hero.jpg`, `images/gallery/<site>/` |
| Database rows and viewer wording | `app/destinations/<site>.py` (listed in `ALL` in `app/destinations/__init__.py`) |

The viewer finds the model, the phone model, the tour and the labels from the model file name, so `model_path` must be
`models/<site>.glb`.

## Phases (stop after each one and show the user)
1. **Research.** Attach `#fill-reference-content` with DESTINATION and REFERENCE_DIR=`reference/<site>/`. Agree the
   stories (8 to 12 hotspots, slugs in kebab-case) with the user. Licences first; credits in `NOTES.md` and later in
   `app/static/images/CREDITS.md`. Record which era to model, the extent, and what needs a site visit.
2. **Digital twin (the user's Blender work, not this repo).** `blender/reproduce.md` section 12 is the checklist
   (Kellis Castle is its worked example): survey Street View, calibrate SRTM, build every building hollow with real
   openings, fit the ground, plant, assemble, then all 16 checks of `check_sitemap.py` must pass. Agree with the user
   who builds it; this repo only reads the result. Then sync:
   `sh ~/Desktop/blender/sync_with_virtualtourism.sh <twin_folder> <site>`.
3. **Site file.** Copy `blender/sites/muzium_perang.py` to `blender/sites/<site>.py` and set: `TWIN_DIR`,
   `SITEMAP_FILE`, `POINTS_CSV`, `TERRAIN_PREFIX`, `SEA_PREFIX`, `SKIP_FILES`, `SPAWN_XY` (outside the entrance, on
   walkable ground), `SPAWN_KEEP_CLEAR`, `HOTSPOTS` (story slug -> twin point id from the CSV), `PROVISIONAL`, `HOT_AT`,
   `TOUR_ORDER` (slug, title), `AUDIO_DIR` and the three audio files. Delete Penang's hooks (`site_scan`, `site_markers`,
   `hotspot_at`, `hotspot_extra`) and add your own only when a story needs it (a marker inside a chamber, a hand-set
   route through a doorway narrower than 1 m, a plaque that must be read from the front).
4. **Build.**
   ```
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/scripts/twin_pipeline.py -- --site <site>
   VT_SITE=<site> sh blender/scripts/optimize_glb.sh && VT_SITE=<site> sh blender/scripts/optimize_glb.sh mobile
   ```
   Background Blender only (never the user's open Blender). Read the log: every tour stop should say `reached=True`
   (a `jump` is a fade over an unwalkable gap: fix the spawn, the twin or add an approach). Check the GLB sizes.
5. **Content.** Write `content/narration/<site>/*.txt` (facts from `reference/<site>/`, folklore labelled as such), then
   `content/make_narration.py --site <site>` (Kokoro, see its docstring). Story images into
   `app/static/images/hotspots/<site>/` (licensed, credited), thumbnail and hero.
6. **App rows.** Copy `app/destinations/muzium_perang.py` to `app/destinations/<site>.py`: `SITE`, `DESTINATION`
   (`model_path="models/<site>.glb"`), `HOTSPOTS` (positions = `gltf_xyz` from `blender/out/<site>/hotspots.json`, paths
   under `audio/<site>/` and `images/hotspots/<site>/`), optional `THEME` (viewer wording; defaults are generic; `haunt="off"` hides the eerie night effects where they would not suit). Add the
   module to `ALL`, then `flask --app app sync-destinations` (adds or updates rows; never deletes).
7. **Check.** Run the app (`python app.py`, `PORT=5055` if busy): explore page card, destination page, viewer on
   desktop and phone emulation (`?quality=lite`), the guided tour end to end, every hotspot's audio and image, VR
   button. Penang must still work.
8. **Record.** Add the destination to `README.md`, a section in `.kiro/steering/process-log.md`, credits, and tick the
   tasks. Commit only when the user asks, always on a branch with a pull request (see the Git workflow rule in `project.md`), never straight to `main`.

## Rules
- Keep everything site-specific in the site file and the destination module. If a build script needs an `if site ==`,
  add a setting or a hook to the site file instead.
- Changing a shared script (`blender/scripts/*`, `app/`) means rebuilding Penang too and checking it is unchanged
  (same hotspots and points, GLB sizes within a few kB).
- Positions come from the twin's CSV only. Mark guessed story positions `PROVISIONAL` and say so in the story text.
- Never copy the museum's or third-party media into `app/static/` without a licence; research stays in `reference/`.
