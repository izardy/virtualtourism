# VirtualTourism: The Night Walk Chapter (project context)

Hackathon web app for walking real heritage sites in 3D and VR. First destination: Muzium Perang Penang (Penang War Museum), Malaysia. The app and the build are multi-destination: to add a place, follow `.kiro/steering/new-destination.md`. Entered in **Kiroween 2026, Costume Contest** (polished, haunting UI that supports the app). Deadline: Dec 4, 2026 14:00 Pacific (about 06:00 Malaysia time on Dec 5).

## Sources of truth
- Requirements prompt: `appgenprompt.md`. Longer vision (not MVP): `masterprompt.md`.
- Specs: `.kiro/specs/{core,auth,db,admin,blender,content,ui,user,destinations}/` (requirements, design, tasks). Each design.md ends with an "As built" section.
- Chronological record and lessons: `.kiro/steering/process-log.md` (attach with `#process-log`).
- Digital twin rules (coordinates, naming, checks, rebuild): `.kiro/steering/digital-twin.md`. Older Blender workflow: `.kiro/steering/blender-muzium-perang.md`. Web research prompt: `.kiro/steering/fill-reference-content.md`.

## Stack and layout (as built)
- Flask 3, Flask-SQLAlchemy (SQLite in `instance/virtualtourism.db`), Flask-Login, Authlib, Jinja, compiled TailwindCSS (`app/static/css/app.css`), Three.js r170 vendored in `app/static/js/vendor/`.
- Entry points: `python app.py` (local, `PORT=5055` if 5000 is busy) and `gunicorn wsgi:app --preload` (production). Do not use `gunicorn app:app`: the package `app/` shadows `app.py`.
- Modules in `app/static/js/`: SceneManager, ModelLoader, CameraController, MovementSystem, HotspotManager, VRController, GuidedTour, IntroFlight (opening flight; `?intro=0` off, `?intro=1` forces it in automated browsers), viewer.js.
- Two exploration modes: free (full control) and guided night tour (about 8 minutes, look-around only, fade hops in VR). Route data: `app/static/data/<site>_tour.json` (Penang: `muzium_perang_tour.json`), computed by `blender/scripts/build_tour_paths.py`; regenerate it after any model or hotspot change.
- 3D model: `app/static/models/muzium_perang.glb` (desktop, 2k Poly Haven textures, small props at 512 px, 36.2 MB, 40 MB budget) and `muzium_perang_mobile.glb` (phones, 1k textures, cheaper trees, 19.0 MB with full sign lettering, accepted by the user on 2026-11-29; chosen by `viewer.js pickModel()`, `?quality=full|lite` overrides), built by `blender/scripts/` through the Blender MCP. Rebuild both after any model change (`export_mobile.py`, `optimize_glb.sh mobile`). Raw assets are not in git.
- Blender node conventions: walkable `floor_*` / `ground_*`, colliders `struct_*`, `spawn`, `hotspot_<slug>`, `loc_*` (with a `rot` property). glTF axes: x east, y up, z south.
- Layout (since 2026-11-27): the Penang War Museum digital twin in `blender/penang_war_museum/` (method: `blender/reproduce.md`; positions in its points CSV, terrain from SRTM calibrated against Street View). Build: `Blender -b --factory-startup --python blender/scripts/twin_pipeline.py -- --site muzium_perang`, then `VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh` and `... optimize_glb.sh mobile`. Site settings and Penang's special cases: `blender/sites/muzium_perang.py`; database rows and viewer wording: `app/destinations/muzium_perang.py` (`flask --app app sync-destinations`). Frame: x east, y north, origin at the gate front, sea at z −68.3. The old sketch-map builder (`build_muzium.py`, `extract_reeaki.py`, `user_models.py`) was removed on 2026-11-30.

## Rules for working in this repo
- Secrets only in environment variables (`.env` is git-ignored). Never commit them.
- `.kiro/` must stay in git and out of `.gitignore` (Kiroween rule).
- Third-party media with unclear licences (museum map, vlogs, blog photos, full-size originals) stays git-ignored. Public images need credit in `app/static/images/CREDITS.md`.
- Present ghost stories as folklore. The prisoners' suffering was real; keep the tone respectful.
- Flask caches templates when debug is off: restart the server after template edits.
- After editing templates or viewer scripts, rebuild CSS (the save hook does it): `npx tailwindcss@3 -c tailwind.config.js -i app/static/css/src.css -o app/static/css/app.css --minify`.
- Do not run `gltf-transform optimize`, `flatten`, `join` or `prune` on the model: they delete the empty marker nodes. Use `sh blender/scripts/optimize_glb.sh`.
- Do not add tests unless asked.
- Design: dark mode, Deep Blue `#0A192F`, Cyan `#00D4FF`, White `#FFFFFF`, glassmorphism, spooky night atmosphere.

## Status (2026-11-29)
Built and tested locally in a browser (desktop, touch emulation, Cardboard split-screen), including the guided tour end to end. Since commit `f1f4f43` the work is local and uncommitted: narration, guided tour, realism passes, ambience, Poly Haven phone model, building detail, and the strict reeaki sitemap layout. Not yet verified: OAuth with real keys, a real Android/Cardboard device, deployment on the user's own server. Model positions for memorial, escape route, lookout, Japanese tunnel and bunker are provisional. The model follows the user's enterable digital twin (synced 2026-11-29 with the PB3 ruins at #1/#2/#37 and PB4 coastal pillboxes; spawn 2 m in front of the gate because the twin's VIP car park sits 1.74 m below it). Landing hero is a generic Kiroween night skyline (`_night_skyline.html`). Night lighting dims indoors automatically (`SceneManager.setIndoor`); markers and the 75 Places pins sit on their floors and tour stops see their markers (2026-11-29). The repo lives in iCloud-synced `~/Documents`: if the server hangs on start, check for `dataless` files.
