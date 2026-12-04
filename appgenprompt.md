Build a complete, working hackathon web application called "VirtualTourism: The Night Walk".

This prompt describes the app as it was finally built (updated 2026-12-03), so that someone else can reproduce it with
Kiro. The first, shorter prompt that started the project is in git history (commit cb74281). Where a choice was made
during the build, the reason is given in brackets, because the reasons are what save time on a second attempt.

VirtualTourism lets visitors walk real heritage sites in 3D, on a phone, a desktop browser or a Google Cardboard / WebXR
headset. Each site is a digital twin built in Blender from real survey data. The app is multi-destination: adding a
place means adding files named after one site name, not changing code.

The first destination is:

Muzium Perang Penang (Penang War Museum), Batu Maung, Penang, Malaysia, a 1930s British coastal fort on "Ghost Hill".

The theme is a night walk (entry for Kiroween 2026, Costume Contest: a polished, haunting UI that supports the app).

====================================================
OBJECTIVE
====================================================

A visually striking prototype that works end to end:

- Walk the site freely, or sit back on a guided night tour.
- Ten stories at real places on the site, with narration, images and facts.
- An opening flight from the country down to the site.
- Works on phones (touch, gyroscope), desktops (keyboard and mouse) and in VR.
- Runs locally with two commands and deploys to a small server.

Keep it simple: Flask templates and plain JavaScript modules, no front-end framework, no build step except Tailwind.

====================================================
TECH STACK
====================================================

Backend (requirements.txt):
- Flask 3, Flask-SQLAlchemy 3.1, Flask-Login 0.6, Authlib 1.3, requests, python-dotenv, gunicorn

Frontend:
- Jinja templates, HTML5, plain ES modules
- TailwindCSS 3 compiled with the CLI into app/static/css/app.css (not the CDN script, which is for development only)
- Three.js r170 with GLTFLoader and DRACOLoader, vendored in app/static/js/vendor/ (three/, draco/) and loaded with an
  importmap (no CDN at run time)
- WebXR for headsets, with a Cardboard split-screen fallback (StereoEffect + device orientation)

Database:
- SQLite at instance/virtualtourism.db; DATABASE_URL may point to Postgres instead

Build tools (not in requirements.txt, run on the author's machine):
- Blender 5.x (built with 5.3) in background mode (blender -b --factory-startup --python ...)
- gltf-transform (npx) for texture compression, through a wrapper script only
- Kokoro TTS (kokoro-onnx, Apache-2.0, offline) for narration, ffmpeg for encoding and for synthesised ambience
- Pillow for the opening flight's map images

Entry points:
- Local: python app.py (PORT=5055 if port 5000 is taken, for example by AirPlay on macOS)
- Production: gunicorn wsgi:app --preload
  (not gunicorn app:app: the package app/ shadows app.py; --preload creates tables and seeds once before workers fork)

Configuration, from environment variables only (.env is git-ignored; ship a .env.example):
- SECRET_KEY, COOKIE_SECURE=1 in production, DATABASE_URL (optional)
- GOOGLE_CLIENT_ID / _SECRET, MICROSOFT_CLIENT_ID / _SECRET, GITHUB_CLIENT_ID / _SECRET (each provider optional)
- ADMIN_EMAILS (comma-separated), DEMO_LOGIN (enables the demo visitor), DEMO_ADMIN_KEY (enables a demo admin login)

====================================================
AUTHENTICATION
====================================================

OAuth2 with Authlib: Google, Microsoft and GitHub. A provider's button only appears when its keys are set.

- First sign-in registers the user automatically; sign out; profile page.
- "Continue as demo visitor" in the header when DEMO_LOGIN is set (judges and testers need no account).
- Admins: users whose email is in ADMIN_EMAILS, or the demo admin (/login-demo-admin with DEMO_ADMIN_KEY).
- Secure session cookies when COOKIE_SECURE=1; CSRF protection on every admin POST, checked after the admin check so
  non-admins learn nothing.

Routes: /login/<provider>, /auth/<provider>/callback, /login-demo, /login-demo-admin, /logout.

====================================================
DATABASE STRUCTURE (as built)
====================================================

users
- id, email, username, avatar_url, provider (google | microsoft | github | demo), provider_id, created_at

destinations
- id, name, description, location, category, thumbnail, hero_image, model_path ("models/<site>.glb")
- is_published (1 live, 0 draft: drafts are hidden from every public page, direct URL and the API)
- is_featured (1 = shown in the landing hero)

hotspots
- id, destination_id (cascade delete), title, description (paragraphs, then an optional "Facts:" bullet list),
  sort_order, x_position, y_position, z_position (glTF metres), image_path, audio_path

app/db_migrate.py adds new columns to older databases at start (db.create_all() never adds columns).

Seed data lives in one Python module per destination (app/destinations/<site>.py, listed in ALL in
app/destinations/__init__.py). On start, destinations missing by name are added. The command
flask --app app sync-destinations adds or updates destinations (by name) and hotspots (by title) and never deletes.

====================================================
PAGES
====================================================

1. Landing page (/)
- A generic animated Kiroween night skyline (no destination photo), slow animation, no flashing, still under
  prefers-reduced-motion
- Logo "VirtualTourism · The Night Walk", featured destination, about, VR introduction, call-to-action buttons,
  sign-in options

2. Explore (/explore?q=)
- Destination cards: thumbnail, name, category, location, Explore button; search by name

3. Destination page (/destination/<id>)
- Hero image, history, photo gallery (static/images/gallery/<site>/), featured stories, VR availability
- Buttons: Guided night tour (?mode=guided), Explore on your own (?mode=free), Enter VR (?vr=1)

4. Viewer (/viewer/<id>): see the next section

5. Profile (/profile): avatar, username, provider, joined date

6. Admin (/admin)
- Add and edit destinations, upload GLB models, images and audio (to app/static/)
- Create, edit, delete and reorder stories (up/down), inline image and audio previews
- Live/Draft toggle and the featured destination
- "Sync positions from build": read story positions from the Blender build output
- Visitors table; delete a destination only after typing its name; read each story's narration script

7. 404 page in the same style

API (JSON):
- /api/destinations
- /api/destinations/<id>/hotspots, which also returns tour_url, points_url and intro_map_url when the files
  static/data/<site>_tour.json, _points.json and _intro_map.json exist (the viewer finds them from the model file name)

====================================================
THE 3D VIEWER
====================================================

Reusable modules in app/static/js/:
- SceneManager: renderer, body rig and head camera, night and day (fog, moon, sky HDRs), head lamp,
  automatic darkening indoors (setIndoor), adaptive quality (lower pixel ratio below 28 fps)
- ModelLoader: GLTF + Draco; indexes walkable floors, colliders, spawn, hotspot and location markers, ladders, crawls
- CameraController: mouse drag and touch look, tap and double-tap, gyroscope hand-over in Cardboard
- MovementSystem: WASD/arrows, Shift to run, touch joystick, ray-cast ground following, wall collision with sliding,
  slope limit, never more than a 2 m drop in one step, jump (Space or a touch button, about 1 m; suggested by a toast
  when the visitor keeps pushing into something), crawl passages, ladders, animated teleport, XR thumbstick
- HotspotManager: glowing numbered markers, picking by tap, ray or gaze, visited stories
- VRController: WebXR immersive-vr with controller teleport; Cardboard split-screen with head tracking, recentre,
  1.4 s gaze dwell
- GuidedTour: the guided night tour (below)
- IntroFlight + IntroMap: the opening flight (below)
- Radar: the round map (below)
- Ambience: night sounds (crickets, waves, wind, gecko, owl; birds by day), ducked under narration
- Haunting: Spooky mode (below)
- viewer.js: wires the modules, loading screen, mode picker, HUD, story panel, Places drawer, help, toasts, progress

Model choice: phones and tablets load models/<site>_mobile.glb (1k textures), desktops models/<site>.glb;
?quality=full|lite overrides.

The visit, in order:
1. Loading screen, then a "Turn your sound on · Begin the Night Walk" button (the tap unlocks audio).
2. Opening flight, about 20 s, with a spoken welcome. It starts high above Peninsular Malaysia on satellite imagery with
   state borders, zooms slowly to the state of Penang and then to the site, timed to the words that name them
   ("This is Malaysia. In the north-west lies the state of Penang. Below you … stands the Penang War Museum"), and
   the photo fades into the 3D model for the descent to the gate. Skip with any key, a tap or the button; ?intro=0
   and reduced motion skip it; ?map=0 keeps only the descent.
   (The map planes draw over the model and fade out between 1.4 km and 250 m altitude: a moonlit 3D model seen from
   kilometres up looks like a black hole in the photo. Show the Begin button only after the map has loaded: waiting
   for it after the tap loses the user gesture that allows audio.)
3. Mode picker: "Guided night tour" or "Explore on your own" (switchable any time from the HUD).

Guided night tour (about 8 minutes, 10 stops, about 578 m):
- Look around freely but no steering; Prev, Pause, Next; the tour walks a route computed on the model in Blender
  (A* on the walkable floors), opens each story with its narration, lingers, then walks on.
- Intro and outro narration; the end card offers free walk, restart or back.
- In VR or Cardboard the tour hops between stops with fades instead of walking (comfort).

Free walk:
- Walk, run, jump, crawl, climb; tap or click a glowing marker to open the story panel (image, text, facts, narration).
- Places drawer: the ten stories plus every labelled place on the map. Tapping a row sets a waypoint; a separate ↗
  button teleports.
- Progress: "Explored n of 10 stories".

Radar (GTA San Andreas style, bottom-left):
- Round, cyan rim, turns with the view, the visitor's arrow in the centre pointing up, "N" on the rim.
- Numbered story dots (visited ones dimmed), the next tour stop ringed, the waypoint as a red cross (pinned to the rim
  when out of range) with its name and distance; "You have reached …" within 5 m.
- Its map is a top-down orthographic render of the model taken once at start-up (no download, always matches the
  model; satellite imagery is too blurry at this scale).
- On touch screens it sits under the HUD (measured, since the HUD wraps to two rows and the joystick owns the
  bottom-left corner); hidden in VR and on phones held sideways (landscape, height ≤ 500 px), where the HUD and
  joystick leave no room; portrait phones and tablets keep it. Throttle redraws by the wall clock, not by summed frame times.
- No full-screen map.

Night and folklore:
- Night is the default; Day button. Head lamp (button, key L, remembered). Rooms and tunnels darken automatically.
- Spooky mode (button, key G; ?haunt=0 off, ?haunt=fast to try): rare staged folklore effects about every two minutes
  after a quiet start, night only: footsteps that follow and stop when you look, whispers, knocks, a creak, the night
  going quiet, lamp dips, a shadow figure far off that comes nearer when you look away and vanishes when approached,
  a headless soldier (a generated model in its own 66 kB file, loaded at nightfall) who stands 5 m away for a moment
  between two falters of the lamp, at most once every 8 minutes, and a soldier mannequin at the entrance whose head has
  turned to watch you each time you look back (it moves only unseen). Outdoors, at least every third effect is one of
  these sights, so a walk is not only sounds. The sight test counts the trees and needs only the head and a shoulder to
  be visible: the feet are often behind a rise in the ground.
  All sounds are synthesised in the browser (no files, no licences). Silent during narration, story panels, the help
  screen, the tour's stops and the opening flight; stopped at once, reverb tail included, when Day is chosen. Under
  reduced motion: no lamp dips and no advancing figure. Never real names, never sounds of suffering; the help text
  says the effects are staged.

HUD: Back, Places, Guided tour, Help, Sound, Night/Day, Lamp, Spooky, Enter VR Experience. It must fit in two rows on a
375 px wide phone and stay usable on a 360 px tall landscape phone (44 px targets, scrollable help).

URL switches: ?mode=guided|free, ?intro=0|1, ?map=0, ?radar=0, ?quality=full|lite, ?haunt=0|fast, ?vr=1.
Keys: L lamp, G Spooky, Space jump, Shift run, Esc closes panels.

====================================================
VR MODE
====================================================

- "Enter VR Experience" button: WebXR immersive-vr where available, otherwise Cardboard split-screen.
- Gyroscope head tracking, recentre, gaze selection, tap to walk; HUD and radar hidden except Exit VR.
- WebXR and device sensors need HTTPS (localhost counts as secure).

====================================================
THE DIGITAL TWIN AND THE MODEL PIPELINE
====================================================

This is the part a prompt alone cannot do: the 3D site is a digital twin built in Blender from real data, then
converted for the web by scripts in blender/scripts/.

The twin (method in blender/reproduce.md):
- Positions from a points CSV (every building, relic and story place), surveyed against Google Street View captures
  and the museum's sketch map; terrain from NASA SRTM, calibrated against Street View heights.
- Every building hollow with real openings; ground fitted; plants from Poly Haven (CC0) and hand-made leaf cards.
- A self-check script (check_sitemap.py) with 16 checks must pass before the app build.
- Frame: x east, y north, origin at the gate front; glTF axes x east, y up, z south.
- Accuracy tiers: surveyed or provisional. Provisional story positions are marked and said so in the story text.

Node naming the app relies on:
- floor_* / ground_* walkable, struct_* colliders, spawn, hotspot_<slug>, loc_* labelled places (with a rot property),
  crawl_<n>_a/_b, ladder_<n>_bottom/_top/_exit, anim_* movable parts kept as their own nodes with their origin as the
  pivot (the mannequin heads, anim_mannequin_head_<n>, origin at the neck)

Build (background Blender only, never the user's open Blender):

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/scripts/twin_pipeline.py -- --site muzium_perang
    VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh
    VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh mobile

- Site settings and special cases in blender/sites/<site>.py (twin folder, CSV, terrain, spawn, HOTSPOTS slug → point
  id, PROVISIONAL, TOUR_ORDER, audio files, optional hooks).
- Outputs: app/static/models/<site>.glb (budget 40 MB; Penang 39.13 MB with 2k textures) and <site>_mobile.glb
  (budget 20 MB; Penang 19.92 MB with 1k textures), app/static/data/<site>_tour.json (routes, computed by
  build_tour_paths.py) and <site>_points.json (map labels), blender/out/<site>/hotspots.json (positions for the
  database rows).
- Never run gltf-transform optimize, flatten, join or prune on the model: they delete the empty marker nodes.
- Rebuild both models and the tour after any model or story change; every tour stop must log reached=True.

Opening flight map:
- INTRO_MAP in app/destinations/<site>.py: origin (latitude and longitude of the model's 0, 0), ground_y (sea level in
  glTF metres), country and state bbox and focus, Natural Earth admin names, site half-size, labels, and cues (seconds
  into the welcome voice where it names the country, the state and the site; Penang: 2.6, 4.0, 6.3, descent 11.0).
- content/make_intro_map.py --site <site> writes static/data/<site>_intro_map.json and
  static/images/intro_map/<site>/*.jpg (desktop 1.39 MB, lite 0.40 MB for Penang).
- Imagery: EOX Sentinel-2 cloudless 2016 only (CC BY 4.0; the 2018 and later mosaics are non-commercial). Borders:
  Natural Earth admin-1. Credit shown in the viewer.

====================================================
CONTENT (Muzium Perang Penang)
====================================================

Ten stories, in tour order:
1. Main Entrance  2. Lookout Point  3. Weapons Display  4. Japanese Tunnel  5. Escape Route  6. Observation Tower
7. Command Centre  8. Underground Bunker  9. Prison Area  10. Memorial Zone

- Each story: history paragraphs, a "Facts:" list, a licensed image, and narration.
- Research in reference/<site>/ (notes, licences, sources; third-party media stays git-ignored).
- Narration text in content/narration/<site>/<slug>.txt plus tour-intro, tour-outro and welcome-<site>; audio with
  content/make_narration.py --site <site> (Kokoro voice bf_emma) into app/static/audio/<site>/.
- Ambience with content/make_ambience.sh (ffmpeg synthesis, nothing to credit).
- Tone: the prisoners' suffering was real; ghost stories are presented as folklore and labelled so; the outro asks
  visitors to follow the museum's own signs.
- Every public image credited in app/static/images/CREDITS.md. No museum media, vlogs or blog photos without a licence.

====================================================
UI DESIGN
====================================================

"Ghost Hill after dark": dark mode, Deep Blue #0A192F, Cyan #00D4FF, White #FFFFFF, glassmorphism panels, drifting fog,
wisps, a flickering headline, vignette and film grain, all off under prefers-reduced-motion. Mobile first; keyboard
focus visible; images with alt text.

====================================================
PROJECT STRUCTURE (as built)
====================================================

app.py, wsgi.py, requirements.txt, Procfile, render.yaml, .env.example, tailwind.config.js
app/            __init__.py (factory), config.py, extensions.py, auth_providers.py, db_migrate.py, seed.py
app/models/     user.py, destination.py, hotspot.py
app/routes/     main.py, auth.py, user.py, admin.py, api.py
app/destinations/  __init__.py (ALL, THEME defaults), <site>.py (DESTINATION, HOTSPOTS, THEME, INTRO_MAP)
app/services/   uploads.py
app/templates/  base, index, explore, destination, viewer, profile, admin, 404, _night_skyline, _destination_card
app/static/     css/ (src.css → app.css), js/ (modules above, vendor/three, vendor/draco), models/, data/, audio/,
                images/ (hotspots/<site>/, gallery/<site>/, intro_map/<site>/, CREDITS.md), hdri/
blender/        scripts/ (twin_pipeline, twin_build, place_props, export_muzium, export_mobile, build_tour_paths,
                optimize_glb.sh, site_config), sites/<site>.py, <twin_folder>/, reproduce.md
content/        narration/<site>/, make_narration.py, make_intro_map.py, make_ambience.sh
reference/      <site>/ research
docs/           architecture.drawio and PNG exports (prompt to deployment, .kiro folder, architecture, visitor flow)
.kiro/          steering, specs, hooks, settings/mcp.json (stays in git)

====================================================
ADDING A DESTINATION
====================================================

Pick one site name (for example kellis_castle) and use it in every path above. Follow
.kiro/steering/new-destination.md: research → digital twin → site file → build → narration → app rows
(app/destinations/<site>.py, sync-destinations) → opening flight map → browser check → record. If a build script
needs "if site ==", add a setting or a hook to the site file instead.

====================================================
WORKING WITH KIRO
====================================================

Set up .kiro/ before building:
- steering/project.md (always): what the app is, stack, layout, rules, status
- steering/new-destination.md (always): the onboarding process
- steering/digital-twin.md (fileMatch blender/**) and blender-muzium-perang.md (fileMatch *.glb, *.gltf, *.blend)
- steering/process-log.md and fill-reference-content.md (manual, attach with #)
- specs/{core,auth,db,admin,blender,content,ui,user,destinations}/ with requirements.md, design.md (ending with an
  "As built" section) and tasks.md
- hooks: rebuild Tailwind when a template, src.css or viewer script is saved; warn when a GLB is over budget
- settings/mcp.json: Blender MCP (live Blender) and an OpenStreetMap MCP server

Rules that held up:
- Work on a branch (feature/, fix/, docs/), commit in logical pieces with named files, push, open a pull request;
  never commit straight to main.
- Secrets in environment variables only.
- After every change, update the spec's "As built", the process log and the README.
- Test in a real browser (headless Chromium with SwiftShader works for screenshots, but renders this model at about
  one frame every few seconds: drive movement tests by calling the update functions directly).
- Restart Flask after template edits when debug is off; rebuild the CSS after template or viewer script edits:
  npx tailwindcss@3 -c tailwind.config.js -i app/static/css/src.css -o app/static/css/app.css --minify

====================================================
DELIVERABLES
====================================================

- Flask backend, SQLite models, OAuth and demo login, routes, templates, compiled Tailwind CSS
- Three.js viewer with the modules above, the guided tour, the opening flight, the radar, Spooky mode and VR
- Admin panel
- Seed module for Muzium Perang Penang with ten stories, narration, images, models, tour and map data
- Blender pipeline scripts and the site file; content scripts
- README with setup, deploy, credits and the diagrams; .kiro/ specs, steering and hooks

It must run locally with:

    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
    cp .env.example .env        # set SECRET_KEY; DEMO_LOGIN=1 is already on
    .venv/bin/python app.py     # PORT=5055 if 5000 is busy

and the viewer at /viewer/1 must play the whole Night Walk: opening flight, guided tour of ten stops, free walk with
the radar, and VR.
