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
- Modules in `app/static/js/`: SceneManager, ModelLoader, CameraController, MovementSystem (walking, jumping, crawl passages, ladders), HotspotManager, VRController, GuidedTour, IntroFlight (opening flight with a spoken welcome; `?intro=0` off, `?intro=1` forces it in automated browsers), IntroMap (the flight's first part: country → state → site satellite zoom from `static/data/<site>_intro_map.json`, built by `content/make_intro_map.py` from `INTRO_MAP` in the destination module; `?map=0` off), Ambience (night sounds), Haunting (rare staged folklore effects, night only; `?haunt=0` off, `?haunt=fast` to try), viewer.js.
- Two exploration modes: free (full control) and guided night tour (about 8 minutes, look-around only, fade hops in VR). Route data: `app/static/data/<site>_tour.json` (Penang: `muzium_perang_tour.json`), computed by `blender/scripts/build_tour_paths.py`; regenerate it after any model or hotspot change.
- 3D model: `app/static/models/muzium_perang.glb` (desktop, 2k Poly Haven textures, small props at 512 px, 39.13 MB, 40 MB budget) and `muzium_perang_mobile.glb` (phones, 1k textures, cheaper trees, 19.92 MB with full sign lettering (after the 2026-12-03 Street View, level-walkway, entrance-flaws and gate-flag fixes), accepted by the user on 2026-11-29; chosen by `viewer.js pickModel()`, `?quality=full|lite` overrides), built by `blender/scripts/` in background Blender. Rebuild both after any model change (`export_mobile.py`, `optimize_glb.sh mobile`). Raw assets are not in git.
- Blender node conventions: walkable `floor_*` / `ground_*`, colliders `struct_*`, `spawn`, `hotspot_<slug>`, `loc_*` (with a `rot` property). glTF axes: x east, y up, z south.
- Layout (since 2026-11-27): the Penang War Museum digital twin in `blender/penang_war_museum/` (method: `blender/reproduce.md`; positions in its points CSV, terrain from SRTM calibrated against Street View). Build: `Blender -b --factory-startup --python blender/scripts/twin_pipeline.py -- --site muzium_perang`, then `VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh` and `... optimize_glb.sh mobile`. Site settings and Penang's special cases: `blender/sites/muzium_perang.py`; database rows and viewer wording: `app/destinations/muzium_perang.py` (`flask --app app sync-destinations`). Frame: x east, y north, origin at the gate front, sea at z −68.3. The old sketch-map builder (`build_muzium.py`, `extract_reeaki.py`, `user_models.py`) was removed on 2026-11-30.

## Rules for working in this repo
- **Git workflow (the user's rule, 2026-12-02):** never commit or push straight to `main`. Work on a branch named by its kind (`feature/<topic>`, `fix/<topic>`, `docs/<topic>`), commit in logical pieces with specific file names (not `git add -A`), push the branch with `git push -u origin <branch>`, and let the user open and merge the pull request: give the compare link `https://github.com/izardy/virtualtourism/compare/main...<branch>?expand=1` (the GitHub CLI `gh` is not installed). Commit only when the user asks. Never force-push, and do not merge the pull request unless the user says so. Run the app and the checks before committing; scan the diff for secrets.
- Secrets only in environment variables (`.env` is git-ignored). Never commit them.
- `.kiro/` must stay in git and out of `.gitignore` (Kiroween rule).
- Third-party media with unclear licences (museum map, vlogs, blog photos, full-size originals) stays git-ignored. Public images need credit in `app/static/images/CREDITS.md`.
- Present ghost stories as folklore. The prisoners' suffering was real; keep the tone respectful.
- Flask caches templates when debug is off: restart the server after template edits.
- After editing templates or viewer scripts, rebuild CSS (the save hook does it): `npx tailwindcss@3 -c tailwind.config.js -i app/static/css/src.css -o app/static/css/app.css --minify`.
- Do not run `gltf-transform optimize`, `flatten`, `join` or `prune` on the model: they delete the empty marker nodes. Use `sh blender/scripts/optimize_glb.sh`.
- Do not add tests unless asked.
- Design: dark mode, Deep Blue `#0A192F`, Cyan `#00D4FF`, White `#FFFFFF`, glassmorphism, spooky night atmosphere.

## Status (2026-12-02)
Built, committed and tested locally in a browser (desktop, touch emulation, Cardboard split-screen): the guided tour end to end (10 stops, about 578 m), crawling and ladders on the escape route, 75 map pins that land on their floors, and tour stops that see their markers. Not yet verified: OAuth with real keys, a real Android/Cardboard device, deployment on the user's own server, and how the Spooky sounds feel on real speakers or headphones (they were measured, not listened to).
- **Model:** follows the user's enterable digital twin (synced 2026-11-29: PB3 ruins at #1/#2/#37, PB4 coastal pillboxes, the war memorial, readable signs, spawn 2 m in front of the gate because the twin's VIP car park sits 1.74 m below it). Lookout Point is the B05 timber lookout tower (surveyed). Still provisional: memorial, escape route, Japanese tunnel, bunker, observation post, command centre and prison positions (sketch-map accuracy, about 30 m).
- **Night:** darker by default, with a head lamp (button and key L), automatic darkening indoors (`SceneManager.setIndoor`), and Spooky mode (button and key G): rare staged folklore effects, silent over narration, night only. No real names, nothing that imitates suffering.
- **Landing and header:** generic Kiroween night skyline (`_night_skyline.html`), "VirtualTourism · The Night Walk" logo, "Continue as demo visitor" in the header.
- **Admin (2026-12-02):** hotspot order, previews, Live/Draft, featured, sync positions from build, visitors table, typed-name delete, narration script view. `app/db_migrate.py` upgrades older databases at start.
- **Housekeeping:** the repo lives in iCloud-synced `~/Documents`: if the server hangs on start, check for `dataless` files (`find app .venv -flags +dataless -type f`).
