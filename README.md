# VirtualTourism: The Night Walk Chapter

Walk real heritage sites in 3D and VR. First destination: **Muzium Perang Penang** (the Penang War Museum), a 1930s British coastal fort that locals call *Bukit Hantu*, Ghost Hill. Built for **Kiroween 2026, Costume Contest** (a polished, haunting UI that supports the app), with Kiro.

Explore on a phone, in a desktop browser, or through a Google Cardboard headset (WebXR where available). Night mode with a head lamp, fireflies, fog and night sounds is on by default; the HUD toggles day/night, the lamp (key L), the sound and "Spooky mode" (key G). Spooky mode adds rare, staged folklore effects at night: footsteps that follow you and stop when you turn, whispers, knocking, the night falling quiet, and a pale or shadow figure seen far off that is gone when you come close, the Headless Sentinel standing a few metres away for a moment while your lamp falters, and a soldier mannequin at the entrance whose head has turned to watch you when you look back. They are synthesised in the browser, never play over the narration, and use `?haunt=fast` to try them quickly. The visit opens with a flight that starts high above Peninsular Malaysia, zooms slowly to the state of Penang and then to the site (satellite imagery: Sentinel-2 cloudless by EOX, CC BY 4.0), and glides down to the gate, with a spoken welcome. A round radar in the corner turns with you and shows the numbered stories; pick a place in Places to set a waypoint and walk to it.

The platform is multi-destination: each place is one site name, one build settings file and one app module (see [Adding a destination](#adding-a-destination)).

| Destination | Status |
|---|---|
| Muzium Perang Penang, Batu Maung, Penang | Live: 10 stories, guided night tour |
| Kellis Castle, Batu Gajah, Perak | Planned (worked example in `.kiro/specs/destinations/tasks.md`) |

> The 3D tour is an **unofficial, provisional reconstruction**, built from a digital twin of the site (public Street View observation, SRTM elevation calibrated against it, the museum's sketch map, and hand-made Blender models), licensed photos and open data. It is not affiliated with the museum. Ghost stories are presented as folklore; the prisoners' suffering was real and the site is treated as a memorial.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate    # optional
pip install -r requirements.txt
python app.py                                          # http://localhost:5000  (PORT=5055 python app.py if 5000 is busy)
```

On first start it creates `instance/virtualtourism.db` (SQLite) and seeds every destination in `app/destinations/` (today: Muzium Perang Penang with 10 hotspots). A database made by an older version is upgraded automatically at start (`app/db_migrate.py` adds the newer columns and keeps the hotspot order). After changing a destination module, push it into the database with `flask --app app sync-destinations` (adds or updates, never deletes; an order set in the admin panel is kept). No Node is needed to run; the compiled CSS and the vendored Three.js are committed.

Sign in: with no OAuth keys configured, use **Continue as demo visitor**. To open the admin panel as a judge, set `DEMO_ADMIN_KEY=<secret>` and visit `/login-demo-admin?key=<secret>`.

## Features

| Area | What you get |
|---|---|
| Pages | Landing, explore with name search, destination details with gallery and VR badge, 3D viewer, profile, admin |
| Two ways to explore | **Explore on your own** (full control) or the **Guided night tour** (about 8 minutes): a narrator walks a computed route through all ten stories and you only look around. Switch any time from the HUD. Best for VR |
| 3D viewer | First-person walking (WASD or arrows, Shift to run), mouse look, touch joystick plus drag-look, double-click or double-tap teleport, wall collisions, ground following, crouching through crawl passages and climbing ladders, jumping (Space or the touch Jump button) over low walls and up small ledges; rooms and tunnels get darker inside, and the head lamp (L) lights what is ahead. Controls fit two rows on phones 375 px wide and up |
| Hotspots | 10 glowing markers with story, photo, facts and spoken narration; progress counter; the "Places" drawer lists every hotspot and the 75 map locations: tap a row to set a waypoint on the radar, or ↗ to teleport there |
| Opening flight | About 20 s with a spoken welcome: from Peninsular Malaysia (Sentinel-2 cloudless 2016 satellite imagery, state borders) to the state of Penang, then the site, then down to the gate. Skip with any key or tap; `?intro=0` skips it, `?map=0` keeps only the descent |
| Radar | Round map in the GTA San Andreas style (bottom-left): turns with the view, numbered story dots (visited ones dimmed), the next tour stop ringed, the waypoint as a red cross with its name and distance, "You have reached …" within 5 m. Drawn from the model at start-up, so it costs no download; hidden in VR |
| VR | `Enter VR Experience`: WebXR immersive-vr (controllers: trigger to teleport or select, thumbsticks to move) or split-screen Cardboard mode with gyroscope head tracking, gaze selection and tap-to-walk |
| Auth | Google, Microsoft, GitHub via Authlib (shown only when keys are set), plus demo login. Users auto-register |
| Admin | `/admin`: add or edit destinations (new ones start as **drafts**; a Live/Draft button publishes them, drafts are hidden from the public pages and API but previewable by admins), pick the **featured** destination for the landing page, upload GLB models, images and audio with inline previews, create hotspots and reorder them (the tour follows the order), sync hotspot positions from the latest model build, read each story's narration script, see recent visitors, and delete a destination only by typing its name. CSRF-protected, admin-only |
| Performance | 39.1 MB Draco+WebP desktop model (2K textures, 40 MB budget) and a 19.8 MB phone model (1K textures, 20 MB budget), sign lettering kept sharp, instanced interior props, distance culling, adaptive pixel ratio, lazy images; the opening flight's map images add 1.4 MB on desktop and 0.4 MB on phones |

Guided tour: pick it on the start screen or open `/viewer/1?mode=guided` (free mode: `?mode=free`, VR: add `&vr=1`). Outside VR the guide walks at 2 m/s and turns the view toward the route unless you are looking around; in VR (WebXR or Cardboard) it hops between stops with soft fades for comfort. Prev, Pause and Next sit at the bottom; the story panel and narration open at every stop. Tap the screen in Cardboard to pause.

Controls hint: double-tap the ground to teleport; tap a glowing marker to open its story.

## OAuth setup (optional)
Create an OAuth app per provider and set the redirect URI to `https://<host>/auth/<provider>/callback` (use `http://localhost:5000/...` locally), then put the keys in `.env` (see `.env.example`). Microsoft uses the multi-tenant `common` endpoint. The OAuth code paths could not be exercised without real credentials during development; the demo login and all app flows were tested in a browser.

## Deploy (Render / Railway / PythonAnywhere)
`Procfile` runs `gunicorn wsgi:app --preload` (not `app:app`: the package `app/` shadows `app.py`; `--preload` seeds once before the workers start). Serve it over HTTPS: WebXR, the gyroscope and secure cookies need it. Not deployed yet (step 15 in "From prompt to deployment" below). Set `SECRET_KEY`, `COOKIE_SECURE=1`, optional `ADMIN_EMAILS`, `DEMO_LOGIN`, `DEMO_ADMIN_KEY` and OAuth keys. SQLite lives in `instance/`; use a persistent disk or set `DATABASE_URL` to Postgres for durable data. Admin uploads go to `app/static/` (also needs a persistent disk).

## Gallery
Fifteen captures from desktop, phone and Cardboard VR, with captions: [docs/gallery](docs/gallery/README.md).

<p>
<img src="docs/gallery/03-desktop-opening-flight-malaysia.jpg" width="32%" alt="Opening flight over Peninsular Malaysia">
<img src="docs/gallery/06-desktop-guided-tour-memorial.jpg" width="32%" alt="Guided night tour at the war memorial">
<img src="docs/gallery/05-desktop-gate-at-night.jpg" width="32%" alt="The gate at night with the radar">
</p>
<p>
<img src="docs/gallery/11-mobile-free-walk.jpg" width="15%" alt="Free walk on a phone">
<img src="docs/gallery/12-mobile-guided-tour-landscape.jpg" width="40%" alt="Guided tour on a phone in landscape">
<img src="docs/gallery/14-vr-cardboard-lookout-tower.jpg" width="40%" alt="Cardboard VR at the lookout tower">
</p>

## Diagrams
Source: `docs/architecture.drawio` (open it in draw.io; four pages). The PNGs below are exports of those pages; re-export them after editing the diagram.

**From prompt to deployment**

![From prompt to deployment](docs/prompt-to-deployment.png)

**How the `.kiro` folder is arranged**

![How the .kiro folder is arranged](docs/kiro-folder.png)

**Architecture**

![Architecture](docs/architecture.png)

**Visitor flow**

![Visitor flow](docs/visitor-flow.png)

## Project layout

```
app.py, wsgi.py, requirements.txt, Procfile, render.yaml, .env.example
appgenprompt.md (the app as built, to reproduce it), masterprompt.md (long-term vision)
app/            Flask package: models, routes (main, auth, user, admin, api), services/uploads.py, destinations/ (one module per destination), seed.py, db_migrate.py (adds new columns to older databases)
app/templates/  base, index, explore, destination, viewer, profile, admin, 404
app/static/     css (Tailwind source + build), js (SceneManager, ModelLoader, CameraController, MovementSystem,
                HotspotManager, VRController, GuidedTour, IntroFlight, IntroMap, Radar, Ambience, Haunting, viewer.js; vendor/ = three.js r170
                + Draco), models/, images/, audio/, data/
blender/        sites/<site>.py (one build settings file per destination), scripts/ (twin -> web model pipeline, see
                blender/README.md), penang_war_museum/ (copy of the Penang digital twin; .blend files and imagery git-ignored),
                reproduce.md (how the twin is made)
content/        narration/<site>/ texts, make_narration.py (Kokoro voice), make_intro_map.py (opening flight map), make_ambience.sh (night sounds)
reference/      <site>/ research notes per destination (large third-party media is git-ignored)
.kiro/          specs, steering, hooks and MCP config used to build this project
docs/           architecture.drawio (prompt to deployment, .kiro folder, architecture, visitor flow) and its PNG exports
```

Rebuild the CSS after template changes: `npx tailwindcss@3 -c tailwind.config.js -i app/static/css/src.css -o app/static/css/app.css --minify` (a Kiro hook does this on save).

## Built with Kiro
- **Prompts:** `appgenprompt.md` describes the app as built, for anyone who wants to reproduce it with Kiro; `masterprompt.md` is the long-term platform vision, with what is built and what is planned. The first versions of both are in git history (commit cb74281).
- **Specs:** `.kiro/specs/{core,auth,db,admin,blender,content,ui,user,destinations}` hold requirements, design and tasks for each part (`destinations/tasks.md` has a task template per new place).
- **Steering:** project context and the new-destination process (always on), digital-twin rules (load for `blender/**`), Blender workflow (load for model files), a reusable web-research prompt and the process log (manual).
- **MCP:** a live Blender connection built the 3D model and checked it visually; an OpenStreetMap server was used for geocoding.
- **Hooks:** rebuild Tailwind CSS on save; warn when the exported GLB exceeds the 40 MB budget.
- **Agentic research:** licensed photos, map data and elevation data were gathered and credited by the agent; see `reference/muzium_perang/NOTES.md` and `app/static/images/CREDITS.md`.

## Credits and licences
Code: MIT (`LICENSE`). Photos: Wikimedia Commons, CC BY 4.0 / CC BY-SA 4.0 (`app/static/images/CREDITS.md`). 3D props and textures: Poly Haven (CC0). The two soldier mannequins at the entrance: generated with Hyper3D Rodin Gen-2.5 from text prompts. Terrain: SRTM 30 m (NASA, public domain, via OpenTopoData), calibrated against Street View altitudes. Street View and the satellite photos used for surveying were used only as visual reference and are not shipped. Opening flight map: Sentinel-2 cloudless 2016 by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016), CC BY 4.0; state borders from Natural Earth (public domain). Three.js: MIT. Narration audio: synthetic speech from Kokoro-82M (Apache-2.0), voice `bf_emma`, generated from `content/narration/<site>/` by `content/make_narration.py --site <site>`.

## Rebuilding the 3D model and the guided tour
The model comes from the site's digital twin (made in Blender, method in `blender/reproduce.md`, copied into `blender/`
with `sh ~/Desktop/blender/sync_with_virtualtourism.sh`). One command builds the web scene, places the Poly Haven trees
and props, exports the desktop and phone models, computes the guided tour and copies the map labels into the app:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/scripts/twin_pipeline.py -- --site muzium_perang
VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh && VT_SITE=muzium_perang sh blender/scripts/optimize_glb.sh mobile
```

The tour route (`app/static/data/<site>_tour.json`) is A* on a 0.5 m grid over the real model, with wall, slope and sea
checks; stops behind doorways narrower than 1 m get a hand-set approach from the site file (Penang: the #29 escape
route). Re-run the pipeline whenever the twin or a hotspot position changes. Intro and outro narration live in
`content/narration/<site>/tour-intro.txt` and `tour-outro.txt`.

## Adding a destination
Follow `.kiro/steering/new-destination.md` (Kiro loads it in every session) and track the work with the task template in
`.kiro/specs/destinations/tasks.md`. In short, pick one site name (e.g. `kellis_castle`) and add:
1. research in `reference/<site>/` (`#fill-reference-content`),
2. a digital twin of the site (`blender/reproduce.md` section 12, Kellis Castle is its worked example), synced with
   `sync_with_virtualtourism.sh <twin_folder> <site>`,
3. `blender/sites/<site>.py` (copy of the Penang file: twin paths, spawn, which twin point each story stands at, tour
   order, audio), then build with `--site <site>`,
4. narration in `content/narration/<site>/`, story images in `app/static/images/hotspots/<site>/`,
5. `app/destinations/<site>.py` (destination, hotspots, viewer wording), listed in `ALL`, then
   `flask --app app sync-destinations`,
6. optionally `INTRO_MAP` in the same module for the opening flight (the welcome voice names the country, the state and
   the site), then `content/make_intro_map.py --site <site>`.
