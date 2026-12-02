# Design: Admin Panel

## Overview
Server-rendered admin at `/admin` in blueprint `admin`, protected by `@login_required` and `@admin_required` (see auth spec). One page with two tabs (Destinations, Hotspots) built with Tailwind and small amounts of JavaScript. Forms use `multipart/form-data` and post to dedicated endpoints, then redirect with a flash message.

## Routes
| Route | Method | Action |
|---|---|---|
| `/admin` | GET | Dashboard listing destinations and hotspots |
| `/admin/destinations` | POST | Create destination |
| `/admin/destinations/<id>` | POST | Update destination (fields and files) |
| `/admin/destinations/<id>/delete` | POST | Delete destination |
| `/admin/destinations/<id>/hotspots` | POST | Create hotspot |
| `/admin/hotspots/<id>` | POST | Update hotspot |
| `/admin/hotspots/<id>/delete` | POST | Delete hotspot |

## Upload service (`app/services/uploads.py`)
`save_upload(file, kind)`:
1. Check `kind` in `{model, image, audio}` and extension against the allowlist.
2. Sanitize with `secure_filename`, prefix with a short UUID to avoid collisions.
3. Save to `static/<models|images|audio>/` and return the path relative to `static/`.
`delete_upload(path)` removes the file only if no destination or hotspot still references it.
`MAX_CONTENT_LENGTH` is set to 60 MB; per-kind limits are checked using file size after save-stream measurement. Oversize returns a validation error.

## UI
- Destination list with Add/Edit/Delete; edit form with text fields and file inputs for model, thumbnail and hero image, showing the current file name.
- Hotspot table per destination with inline edit form: title, description textarea, x/y/z number inputs, image and audio inputs.
- Optional: "Pick position" button opening a small Three.js preview that fills x/y/z from a raycast click, reusing `ModelLoader`.
- Styling follows the ui spec (dark glass cards).

## Validation and errors
Server-side validation in each handler: required name/title, float parsing for coordinates, upload checks. On error, re-render the form with messages and 400 status; on success redirect (PRG pattern) with a flash.

## Security
- CSRF: Flask-WTF `CSRFProtect` (or a session token checked in handlers); the hidden token field is in every form.
- Admin check on every route, not just the dashboard.
- Uploads are never executed; only served from static; filenames sanitized; extension allowlist.
- Delete endpoints are POST only.

## Testing
Manual: add destination with GLB, add hotspot with image/audio, view it in the viewer. Optional tests for non-admin 403 and bad extension rejection.

## As built
- CSRF uses a per-session token (`session["_csrf"]`) checked in `before_request` for every POST; Flask-WTF was not needed.
- Hotspot coordinates use glTF axes (x east, y up, z south). The form says so.
- `delete_upload` only removes files with an 8-character hex prefix (admin uploads), never the bundled seed assets, and only when no record still uses them.
- Tested with the Flask test client: non-admin 403, missing token 400, bad extension and non-numeric coordinate rejected, create and cascade delete clean up files. Not tested: uploading a real GLB and viewing it.
- Optional 3D coordinate picker was not built.

## As built: admin panel upgrade (2026-12-02)
Request: "check the admin panel, suggest if there's any improvisation can be made?", then "implement all".

**Data (`app/models`, `app/db_migrate.py`)**
- `hotspots.sort_order` (the tour and the story list follow it; the relationship is ordered by it), `destinations.is_published` (default 1) and `destinations.is_featured` (default 0).
- `ensure_schema()` runs at every start after `db.create_all()`. It adds missing columns to an existing SQLite database, keeps each destination's old hotspot order (by id), and features the first destination. It is safe to run twice (tested on a copy of the old database).
- `seed_if_empty` and `sync_destinations` write `sort_order` from the module's list order. `sync-destinations` leaves an order an admin set by hand alone, and new destinations made in the panel are drafts.

**Panel features (`app/routes/admin.py`, `app/templates/admin.html`)**
| # | Feature | How it works |
|---|---|---|
| 1 | Hotspot order | "↑ Up" / "↓ Down" buttons inside each hotspot swap `sort_order` with its neighbour |
| 2 | Previews | thumbnail and hero images, hotspot images and an `<audio controls>` player next to the file pickers |
| 3 | Live / Draft | a button on each destination toggles `is_published`. Drafts are hidden from the landing page, Explore, `/destination/<id>`, `/viewer/<id>` and the API for everyone except admins, who can still preview them. Panel-created destinations start as drafts. A green or grey dot in the sidebar shows the state |
| 4 | Coordinates | X/Y/Z grouped with axis labels (east, up, south) and an "Open viewer" link |
| 5 | Sync positions from build | `POST /admin/destinations/<id>/sync-hotspots` reads `blender/out/<site>/hotspots.json` (or the flat `blender/out/hotspots.json`), updates hotspots matched by title, and creates a stub for any story that has none |
| 6 | Featured | a ★ button picks the destination for the landing hero (only one at a time); the landing page uses it, else the first live destination |
| 7 | Visitors table | read-only list of the 50 newest users (id, name, provider, email, joined) |
| 8 | Two-step delete | a collapsed "Delete this destination" box. The exact name must be typed, or nothing is deleted |
| 9 | Narration script | "Show narration script" fetches `content/narration/<site>/<slug>.txt` (or the flat path) through `GET /admin/hotspots/<id>/narration` |

**Security:** every POST under `/admin` now returns 403 for anyone who is not an admin, before the form-token check (a bad token from an admin still gives 400). Drafts return 404 to the public.

**Checked** (headless Edge, `/tmp/pw/admin_*.mjs`): all controls present; publish, feature and reorder toggles round-trip; sync gives "10 updated, 0 new"; wrong-name delete changes nothing; create → draft → add hotspot → confirmed delete works and leaves the database as it was; draft visibility public vs admin; old-database upgrade. The guided tour (10 stops), gate walk, phone/desktop loads and the 75 pins still pass.

**Not done / ideas:** an edit box for the narration script (read-only for now), user roles stored in the database (admin is still the `ADMIN_EMAILS` list or the demo key), drag-and-drop ordering, and removing old `Demo Traveller` rows (6 duplicates; each demo login makes a new user).

