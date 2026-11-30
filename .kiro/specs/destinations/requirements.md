# Requirements: more than one destination

## 1. One site name per destination
1. A destination SHALL be identified by one site name (lower case, underscores) used for its build settings, outputs,
   research, narration, audio, images and database module.
2. Adding a destination SHALL NOT require editing a shared build script or app module, except listing its module in
   `app/destinations/__init__.py` `ALL`.

## 2. Build from a digital twin
1. The web-model build SHALL take the site from `--site` / `VT_SITE` and read everything site-specific from
   `blender/sites/<site>.py`.
2. The build SHALL write its working files to `blender/out/<site>/` and the app's files to
   `app/static/models/<site>*.glb` and `app/static/data/<site>_{tour,points}.json`.
3. Site-specific special cases (markers inside rooms, hand-set routes through narrow doorways, front-facing plaques)
   SHALL live in hooks in the site file.
4. Rebuilding an existing site after a shared change SHALL give the same hotspots and map points.

## 3. App
1. Shipped destinations SHALL be seeded on first start and be updatable with `flask --app app sync-destinations`
   without deleting rows added in the admin panel.
2. The viewer's wording SHALL come from the destination (THEME), with generic defaults for admin-added destinations.
3. Each destination's audio and story images SHALL live in their own folders so story slugs can repeat across sites.

## 4. Guidance
1. A Kiro steering file SHALL describe the end-to-end process and be loaded in every session.
2. Each new destination SHALL be tracked with its own copy of the task list in `tasks.md`.
