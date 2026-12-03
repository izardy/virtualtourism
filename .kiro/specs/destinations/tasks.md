# Tasks: destinations

## Done: make the app multi-destination (2026-11-30)
- [x] 1. Site files for the build (`blender/sites/`, `scripts/site_config.py`), `--site` in `twin_pipeline.py`, `VT_SITE` in `optimize_glb.sh`
- [x] 2. Penang's special cases moved into hooks in `blender/sites/muzium_perang.py`
- [x] 3. Per-site folders for research, narration, audio, story images and build outputs; `make_narration.py --site`
- [x] 4. `app/destinations/` registry, multi-destination seeding, `flask --app app sync-destinations`
- [x] 5. Viewer wording from the destination's THEME, generic defaults
- [x] 6. Sync script takes `<twin_folder> <site>`
- [x] 7. Penang rebuilt through the new path: same hotspots and points
- [x] 8. Steering `new-destination.md`, this spec

## Template: copy this block for each new destination (replace <site>, <Name>)

### <Name> (`<site>`)
- [ ] 1. Research: `#fill-reference-content` into `reference/<site>/`; stories (slugs) agreed with the user; licences recorded
  - Decide: era, extent, interior depth, what needs a site visit
- [ ] 2. Digital twin by the user's Blender agent (`blender/reproduce.md` section 12); 16/16 `check_sitemap.py`
- [ ] 3. Sync: `sh ~/Desktop/blender/sync_with_virtualtourism.sh <twin_folder> <site>`
- [ ] 4. `blender/sites/<site>.py` from the Penang file: paths, terrain prefix, spawn, HOTSPOTS, TOUR_ORDER, audio; hooks only if needed
- [ ] 5. Build with `--site <site>`, optimize both models; every tour stop `reached=True`; sizes within budget
- [ ] 6. Narration text in `content/narration/<site>/`, audio with `make_narration.py --site <site>`
- [ ] 7. Story images, thumbnail, hero (licensed, credited in `app/static/images/CREDITS.md`)
- [ ] 8. `app/destinations/<site>.py` (positions from `blender/out/<site>/hotspots.json` gltf_xyz), add to `ALL`, `flask --app app sync-destinations`
- [ ] 9. Opening flight map: `INTRO_MAP` in `app/destinations/<site>.py` (welcome voice names country, state, site; time the `cues` with Kokoro), then `/tmp/kokoroenv/bin/python content/make_intro_map.py --site <site>` (Sentinel-2 2016 only)
- [ ] 10. Browser check: explore, destination page, viewer desktop and `?quality=lite`, opening flight, radar, guided tour end to end, audio, VR; Penang still works
- [ ] 11. README, process-log, credits; commit on a branch with a pull request when the user asks

### Example: Kellis Castle (`kellis_castle`), not started
Batu Gajah, Perak, about 4.47 N 101.08 E. Unfinished mansion ruin on a hill beside the Kinta River, lawns and scattered
trees (SRTM correction near 0 m on open lawn). Hero structure: the castle, modelled by hand from Street View and visitor
photos. Origin: the entrance gate or ticket counter. Likely stories: entrance, main hall, tower, rooftop courtyard,
secret tunnels (folklore), Hindu temple, the elevator shaft, the riverside view.
