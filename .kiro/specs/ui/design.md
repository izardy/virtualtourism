# Design: UI Design System

## Overview
A shared `base.html` layout with Tailwind compiled by the CLI to `static/css/app.css` (source `static/css/src.css`, config `tailwind.config.js`; no CDN) and a small `static/css/custom.css` for glass and animation utilities.

## Tokens
```js
tailwind.config = { theme: { extend: { colors: {
  navy:  { DEFAULT: '#0A192F', 800: '#0F2745', 700: '#16365C' },
  cyan:  { DEFAULT: '#00D4FF' }
}, fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'] } } } }
```
- Background: `#0A192F` with radial cyan glow gradients.
- Text: white, secondary `white/70`.
- Accent: `#00D4FF` for buttons, links, focus rings and hotspot markers.

## Components (custom.css)
```css
.glass { background: rgba(255,255,255,.06); backdrop-filter: blur(16px);
         border: 1px solid rgba(255,255,255,.12); border-radius: 1.25rem; }
.btn-primary { background:#00D4FF; color:#0A192F; font-weight:600;
               border-radius:9999px; padding:.75rem 1.5rem; transition:.2s; }
.btn-primary:hover { box-shadow:0 0 24px rgba(0,212,255,.5); transform:translateY(-1px); }
.btn-glass { composes glass; border-radius:9999px; }
.fade-up { animation: fadeUp .5s ease both; }
@media (prefers-reduced-motion: reduce) { * { animation:none !important; transition:none !important; } }
```
A fallback solid translucent background is used where `backdrop-filter` is unsupported.

## Layout per page
- **Landing**: full-height hero with background image and gradient overlay, headline, CTAs, featured destination glass card, about and VR intro sections, login buttons row.
- **Explore**: sticky search bar, responsive grid (1/2/3 columns) of destination cards (image, category chip, name, location, Explore button), hover lift.
- **Destination**: hero image, glass description card, gallery grid with lightbox, hotspot chips, VR availability badge, sticky action buttons.
- **Viewer**: full-screen canvas; top-left back button; bottom-right VR button and controls hint; slide-in hotspot panel (right on desktop, bottom sheet on mobile); loading overlay with cyan progress bar.
- **Profile / Admin**: glass cards and forms, consistent inputs.

## Navigation
Top glass bar, fixed. Desktop shows links inline; mobile uses a hamburger toggling a glass dropdown. Authenticated state shows avatar with a dropdown.

## Accessibility
Focus ring `ring-2 ring-cyan`, semantic landmarks, alt text, aria-labels on icon buttons, contrast of white on navy above 12:1.

## Testing
Manual check at 360, 768 and 1280 px, landscape phone in the viewer, and with reduced motion enabled.

## As built
- Tokens in `tailwind.config.js` (navy, cyan, ghost, serif display font from system fonts, no web fonts). Components (`.glass`, `.btn-*`, `.chip`, `.input`, `.hud-btn`) live in `@layer components` so utilities such as `hidden` can override them.
- Landing and destination heroes use the licensed entrance photo under gradient, fog and vignette layers. The viewer overlays a vignette, a flash on teleport and a split caption in Cardboard mode.
- Verified in headless Edge at 1280x720, 390x780 (phone portrait) and 780x360 (phone landscape).

## As built: guided tour UI
Start screen with two glass cards (the guided card is highlighted for `?mode=guided`, with a "Best for VR" chip for `&vr=1`); a HUD button that switches modes; a bottom tour bar (Prev, Pause or Resume, Next, "Stop n of 10: title", progress bar, Free walk) hidden in Cardboard mode; a "Drag to look around" hint; an end card. HUD buttons never wrap (`whitespace-nowrap`) and the centred title only shows from 1024 px wide so the bar fits a 780x360 phone in landscape.

## As built: opening flight (2026-11-27)
Request: "when start the game it camera from top and slowly go to entrance".

- `app/static/js/IntroFlight.js` runs once the model has loaded.
  - **Path:** the camera starts 175 m above the middle of the site, which is the centre of the hotspot markers. It glides down along a cubic Bezier curve and passes under the WAR MUSEUM gate sign. It ends at the spawn point at eye height, facing the start direction.
  - **Look target:** the camera first looks at the fort, then turns toward the view ahead of the visitor.
  - **Timing:** 11 s of wall-clock time, so a slow device gets the same length rather than a slower flight.
  - **Fog and trees:** fog is thinned to 12% while high up and back to full near the ground. The viewer shows all tree chunks (650 m reach) during the flight.
  - **While it plays:** movement and look controls, fireflies and the HUD are off, and the proximity hints are paused.
- **Title card** (`#intro` in `viewer.html`): "VirtualTourism", "The Night Walk Chapter" and the destination name, with a **Skip intro** button. Any key or tap also skips.
- **After the flight:** the mode picker, or free walk, appears as before.
- **Skipped when:** `?intro=0` is set, the user prefers reduced motion, or the browser is automated (`navigator.webdriver`), so the test scripts drive the camera themselves. `?intro=1` forces it on.
- **Fix found on the way:** `MovementSystem.placeAt()` cast its ray from 60 m up with a 40 m reach. It missed the ground, so the visitor started 2 m in the air and dropped. The reach is now 140 m.
- **Checked in headless Edge:**
  - Frozen frames at 0, 30, 55, 75, 90 and 100% of the flight, at night and by day.
  - The end pose is the spawn point, the controls come back on, and the fog and fireflies are restored.
  - Skip works.
  - The float, door, chunk, tour and phone checks pass.
- **Not yet tested:** smoothness on a real phone. From the top, the phone draws the whole site for those 11 s.

## As built: platform-first landing page (2026-11-27)
Request: "considering the app landing page, it seemed like prioritize the museum perang penang… in future there will be other places to include… adjustment on the landing page so user know what this app is all about".

- **Hero:** "Walk real heritage sites, from anywhere." The text explains what VirtualTourism is (real sites rebuilt in 3D from surveys; guided tour or free walk; phone, browser, Cardboard; no install). The main button is "Choose a destination", plus a secondary "Start the Night Walk at <first destination>".
- **How it works:** three steps: pick a place, walk it your way, step inside in VR.
- **Destinations:** every destination from the database, as cards from the shared `_destination_card.html`:
  - Each card shows an "Open now in 3D" or "3D model coming soon" chip, the story count, and Explore and Guided tour buttons.
  - A dashed "Coming next" card says more places are being rebuilt and each opens as its own chapter.
  - The explore page uses the same card.
- **Chapter 1, The Night Walk:** the Muzium Perang section is presented as the current chapter, keeping the Ghost Hill theme and the folklore and respect note.
- **Wording made generic:** "Why virtual tourism?" and the site-wide meta description and footer ("not affiliated with the sites shown"; credits now list SRTM instead of OpenStreetMap).
- **Route:** `main.index` passes all destinations.
- **Checked:** headless Edge at 1280×800 and 390×844, with no console errors.

## As built: Kiroween night hero (2026-11-29)
Request: "at landing page, the background use museum perang entrance … as if the game is about muzium perang only, can u think something different? and follow kiroween theme?"

- **No photo:** the hero no longer uses the first destination's `hero_image`. The backdrop is `_night_skyline.html`, an inline SVG plus CSS (no extra requests), marked `aria-hidden`.
- **Scene:** a generic heritage skyline in silhouette (fort wall with a bastion and a cannon, colonial clock tower, shophouse row, domed hall, temple with upturned eaves, palms, a dead tree, far hills with a pagoda and a lighthouse) under a full moon with a cyan halo.
- **Motion:** twinkling stars, a soft cloud drifting across the moon, a sweeping lighthouse beam, flickering lit windows, a swinging lantern, three flapping bats and a faint ghost drifting along the fort wall. All of it stops under `prefers-reduced-motion`.
- **Colours:** only the theme palette (navy shades, cyan `#00D4FF`, pale cyan `#bfe9f5`, white). The existing fog, wisps, vignette and grain stay on top.
- **Phones:** below 768 px the art is pinned to the right edge at 240 vw (16:9), so the moon, temple and lighthouse side stays in view, and the ground colour continues below it.
- **Chapter 1 section** still shows the Muzium Perang photo, because that section is about the site.
- **Checked:** headless Edge at 1440×860 and 390×844, no console errors.
- **Lighthouse fix (user: "strobing light triangular, where does that light came from?"):** the beam came from a lighthouse drawn in the far-hill colour, so it had no visible source and pulsed in brightness. The lighthouse is now a dark striped tower with a faint rim, a gallery and a lit lantern room. The beam starts at the lantern, is thinner and fades along its length, and sweeps slowly (16 s, −7° to 6°) at a constant brightness. The beam and the swinging lantern rotated around the wrong point because `.night-sky svg *` (`transform-box: fill-box`) outranked `.beam`/`.swing`; they are now `.night-sky .beam` and `.night-sky .swing`.

## As built: two-line logo (2026-11-29)
Request: "is wording for virtualtourism is enough? the idea is to bring the nightwalk idea on the virtualtourism"; the user chose a two-line logo reading "The Night Walk".

- **Header logo** (`base.html`, shared by every page): the ghost icon (now 30 px), "Virtual**Tourism**" on the first line and "THE NIGHT WALK" below it in small cyan capitals (10 px, 0.32 em letter spacing, glow). The link's accessible name is "VirtualTourism: The Night Walk, home".
- **Navigation unchanged:** Explore and Sign in.
- **Checked:** headless Edge at 1440 px and 390 px; the second line fits under the name and the header height is unchanged.

## As built: demo visitor in the header (2026-11-29)
Request: "instead of sign in button use continue as demo vistior at the header, then remove the box 'sign in to save...'".

- **Header, signed out** (`base.html`): "Continue as demo visitor" (primary button, `auth.login_demo`; shown when `DEMO_LOGIN` is on). Each configured OAuth provider gets a small "Sign in with Google/Microsoft/GitHub" text link beside it, so OAuth stays reachable on servers that have keys. Locally none are configured, so only the demo button shows.
- **Header, signed in:** unchanged (avatar and name linking to the profile, Sign out).
- **Landing hero:** the "Sign in to save your profile" glass box (`#signin`) is removed. `_login_buttons.html` is no longer included anywhere (file removed 2026-11-30).
- **Checked:** headless Edge, desktop and phone (inside the Menu panel); the demo button signs in and lands on `/profile`, and the header then shows "Demo Traveller" and Sign out. No console errors.

## As built: welcome voice during the opening flight (2026-11-29)
Request: "from the top view to entrance, include narrator voice welcoming the visitor".

- **Clip:** `content/narration/muzium_perang/welcome-muzium-perang.txt` → `app/static/audio/muzium_perang/welcome-muzium-perang.mp3` (Kokoro, `bf_emma`, speed 0.95, 13.2 s, 93 KB; replaced on 2026-12-03 by a 19.1 s version that names Malaysia and Penang, see the next section): "Good evening, and welcome to VirtualTourism. Below you lies the Penang War Museum, on the hill the locals call Ghost Hill. The history here is real, and its ghost stories are still whispered after dark. Let us go down to the gate." It deliberately does not repeat the guided tour's own opening (`tour-intro`).
- **Data:** the tour JSON has `"welcome_audio"`, written by `build_tour_paths.py`, so each destination can have its own welcome.
- **Begin gate:** browsers only allow sound after a user gesture, and the flight used to start on its own. When the destination has a welcome clip, the loading screen ends with "Turn your sound on: a narrator will welcome you." and a **Begin the Night Walk** button. The tap starts the ambience, the flight and the voice together. Without a clip the flight starts on its own, as before.
- **Timing:** the flight lasts the clip length + 1.5 s, at least 11 s (14.7 s now). If the voice runs late on a slow device, it finishes over the mode picker. Skipping the intro (button, key or tap) stops it.
- **Ducking:** the clip is played through the same `clip` slot as the tour clips, so the ambience drops to 0.45 while it speaks.
- **Unchanged:** `?intro=0`, reduced motion and automated browsers still skip the flight, and with it the gate and the voice.
- **Checked** (`/tmp/pw/intro_voice.mjs`, headless Edge): gate text and button; after Begin the clip plays to 13.2 s, the flight is 14.7 s, the ambience ducks, then the mode picker shows; skip stops the voice at once. `intro.mjs` (now taps Begin) and the full guided tour (10 arrived) pass with no console errors.


## As built: logo on one line (2026-11-29)
Request: "put 'The Night Walk' next to Virtualtourism instead of below, use same font size".

- `base.html`: "Virtual**Tourism** · The Night Walk", all in the display serif at `text-lg`. "The Night Walk" is pale cyan (`text-ghost`) with the glow, and the dot is `white/35`. This replaces the small-capitals second line.
- **Phones (< 640 px):** the full line (about 270 px) does not fit beside the Menu button (about 220 px free), so "The Night Walk" wraps under the name at the same size and the dot is hidden.
- **Slimmer desktop bar** (user: "make it slimmer for desktop"): from 640 px up the nav padding is `py-1.5` and the demo button is 40 px tall (`sm:!min-h-[40px]`), so the bar is 54 px instead of 62. Phones keep 44 px touch targets and the 68 px bar.

## As built: darker night, head lamp, darker interiors (2026-11-29)
Request: "the so called night surroundings is quite bright, can make a bit darker and light from head lamp more obvious? also when enter inside room or tunnel it should be darker by logic".

- **Night base** (`SceneManager.setNight`): moonlight 0.95 → 0.42, hemisphere 0.22 → 0.10, environment 0.16 → 0.07, sky background 0.33 → 0.22, fog colour 0x0b1727 → 0x060d18, exposure 1.05 → 0.95.
- **Head lamp:** a SpotLight at the forehead aimed a little down (target 0.9 m below eye height, 6 m ahead), 34 m reach, angle π/5.2 (about 35°, was 56°), penumbra 0.75, decay 1.5, intensity 55 (was 26). Its pool of light now shows on the ground and on walls.
- **Indoors** (`SceneManager.setIndoor`, smoothed over about a second): with c = 0 in the open and 1 in a closed room or tunnel, moonlight × (1 − 0.9c), hemisphere × (1 − 0.75c), environment × (1 − 0.7c), lamp × (1 + 0.25c). By day the lamp comes on when c > 0.75.
- **Detection** (`viewer.js`, every 0.25 s, off during the opening flight): rays are cast toward the visitor from outside, because three.js only hits front faces and roofs and walls face outward. One ray comes down from 40 m above; a hit means roofed (a roof, an earth cover or the hillside). One of four slanted rays (40° up, 14 m out) is checked per tick for how closed-in it is. c = roofed ? 0.55 + 0.45 × closed : 0. Thin roof slabs are baked as `deco_twin_*`, so those count as cover; furniture and trees do not. Each ray costs about 22 ms in headless swiftshader, against 56 ms for one `groundAt`, which already runs every frame.
- **Measured:** gate and plaza c = 0; covered walkway 0.89; R11 room 0.63; R19 lock-up 0.92; R26 tunnel and R29 chamber 1.0 (moonlight 0.04).

## As built: head lamp toggle (2026-11-29)
Request: "i also need turn on turn off head light toggle button".
- **HUD button** "Lamp on" / "Lamp off" (`#btn-lamp`, `aria-pressed`) between Night and Help, plus the **L** key. The choice is remembered in `localStorage` (`vt_lamp`). `SceneManager.setLamp(on)`: with the lamp off the torch is 0 day and night, including the automatic daytime lamp in tunnels. The help overlay lists the lamp key and the crawl and ladder controls.
- **HUD on narrow screens:** the HUD now wraps (`flex-wrap`; the right-hand group `ml-auto flex-wrap justify-end`). Below 640 px the VR button reads "VR" (aria-label "Enter VR Experience") and HUD buttons have 0.65 rem side padding. On a 390 px portrait phone the controls take two rows. Before this change they ran off the right edge (the VR button ended at x = 776), which was already true before the lamp button.
- **Checked:** button and L key switch the torch 55 ↔ 0, the setting survives a reload, and the HUD fits at 1280, 844 (landscape phone) and 390 px wide. Desktop/phone loads and the full guided tour pass.

## As built: night folklore effects, "Spooky mode" (2026-12-02)
Request: "make ghost effect sight, ie from this blog (amyscrypt.com/haunted-penang-war-museum) … it would be suspense, not all the time visitor say ghost … weird sound, footstep following from behind, sighting from far, disappear after came close".

**Source and tone.** The blog tells of shadow figures, apparitions in the dark tunnels, "trapped souls", and the locals renaming the hill Bukit Hantu. It gives no sounds or scenes, so the effects follow the classic pattern behind such stories. Nothing is copied from it. It names one individual as the executioner; we do not name or portray anyone, because the claim is unverified. The project rule holds: ghost stories are folklore, the prisoners' suffering was real. So there are no screams, no cries, no gore, and nothing that imitates suffering. The help text calls the effects "staged effects inspired by the local legend, not history".

**Where it lives.** `app/static/js/Haunting.js` (one director plus nine effects), a HUD button "Spooky on / off" (key **G**, remembered in `localStorage` as `vt_haunt`, only when the visitor changes it), small hooks in `Ambience.js` (`setHush`) and `SceneManager.js` (`setLampFlicker`), and the theme key `haunt` ("off" hides it for a destination where it would not suit; `data-haunt` on `#app`). `?haunt=0` turns it off for a visit; `?haunt=fast` makes effects come within seconds (for trying it). In the console: `__vt.haunt.trigger('footsteps' | 'whisper' | 'knock' | 'creak' | 'hush' | 'sighting' | 'flicker' | 'mannequin' | 'sentinel')`.

**No assets.** Every sound is synthesised with Web Audio in the browser (noise bursts, filters, oscillators, a small generated reverb, 3-D positioning with the listener on the camera), and the figure is a silhouette painted on a canvas. No audio files, images or licences. The sounds go through the ambience master gain, so the Sound button mutes them.

**The effects**
| Effect | What happens | Details |
|---|---|---|
| footsteps | steps follow you from behind | placed where you walked 6 m back, closing to 2.3 m. They stop 2–3 steps after you stop, and stop dead when you turn to look at them (the night goes quiet for a moment). Gravel outdoors, a hard tick on stone |
| whisper | breath-like syllables close behind one ear | two gliding filters make vowel-like sounds, sometimes with a faint hum under them. 35% with a lamp dip |
| knock | three knocks on a wall beside or behind you | sometimes the third comes late |
| creak | a hinge creaking 4–9 m away | mostly indoors |
| hush | the insects, waves and wind stop together for 6–9 s | half the time a soft knock or a whisper ends it, half the time nothing, which is worse |
| flicker | the head lamp dims twice over about 2.7 s | smooth, under 1 Hz, never a strobe. Skipped when the lamp is off or reduced motion is set |
| sighting | a figure stands 19–44 m away at the edge of the light, and the night goes quiet first | see below |
| sentinel (2026-12-03) | the Headless Sentinel, a headless soldier, stands about 5 m away for a moment | folklore apparition from `models/ghost_sentinel.glb` (66 kB, Hyper3D Rodin, loaded once at the first night frame, never in the site model). Outdoors, open sky, nothing between; at most once every 8 minutes (20 s with `?haunt=fast`), and only after an earlier effect; never with reduced motion. The night goes quiet for 1.6 s, the lamp falters twice and in the dark he appears facing the visitor, see-through with a faint cold glow and mist rising from the collar and cuffs; he stands perfectly still for 1.6 s, the lamp falters again and he dissolves in 0.45 s, with a breath behind the visitor. Keeps the project rule: no wound, no blood, presented as folklore |
| mannequin (2026-12-03) | one of the two soldier mannequins at the entrance plaza has turned its head to watch you | chosen only within 16 m of a mannequin (weight 4, outdoors, also with the sound off). It waits until the head has been out of sight for 1.4 s, then turns it about the neck toward you (at most 75° from where the figure faces) with a faint creak; when you see it, the night goes quiet for a moment (35% with a whisper behind you). Each time you look away again it follows you, never while watched. It ends when you are 25 m away or after 50 s, and every head goes back to how it stood only while nobody is looking at it (also after Day mode or a story stops the effect). The heads are the model's `anim_mannequin_head_<n>` nodes (twin `soldier.py`, `twin_build.py` keeps `anim_*` objects as their own nodes) |

**The sighting.** The ambience hushes, then a low swell starts and a figure fades in over 2.5 s. It is a 2.2 m silhouette with hollow eyes, a long coat and no feet (it thins into mist). It is **pale** against dark ground or buildings and a **dark shadow** when the sky is behind it (`_skyBehind`), so it is always readable. It stands outdoors (open sky above it), in view but off-centre, with a clear line of sight to its head and at least one shoulder (its feet may be hidden by a rise in the ground or a low wall; requiring them as well, until 2026-12-04, found a place only about once in ten tries). That check includes the baked `deco_twin_*` walls and roofs and, since 2026-12-04, the trees, which hid it in testing. When it moves nearer while unseen, the new place must be in sight too. Then:
- look away for 1.1 s and it is closer when you look back (22–24% nearer, at most twice);
- walk towards it and it is gone before 16 m, with the crickets coming back, a breath behind you 60% of the time, and sometimes a lamp dip;
- stare for 12 s and it dissolves like mist; look away for 8 s and it is gone quietly.
If no clear spot is found in 60 tries (about one second; the site is crowded), only the quiet remains and another try follows in 12–25 s.

**Rarity (the director).** A quiet start (60–100 s and 40 m walked before anything), then one effect about every 80–170 s (sightings add 60 s). That is 13 to 17 effects in a 30-minute walk in simulation. The same type never repeats back to back; sightings are held back until the second effect. Since 2026-12-04 something to see comes at least every third effect outdoors: after two effects with nothing seen, the next is a sighting, the Sentinel or a mannequin, whichever is possible. If it finds no place, it is tried again in 25–45 s, at most twice, and then the normal mix returns (user: "as of now i don't experience ghost sighting, only mysterious sounds"; before, a sighting could first come at the third effect, about 5 minutes in, and then only one effect in five was something to see). In simulation, 5 to 8 of 14 effects are now seen. Outdoors favours footsteps, whispers, sightings and the hush; inside rooms and tunnels favour knocks, creaks, whispers and lamp dips, and there are no sightings. With Sound off only the visible effects (sighting, lamp dip) are chosen.

**It never plays over:** the narration (hotspot audio, tour clips), an open story panel, the help screen, the mode picker, the opening flight, the guided tour except while it is walking between stops, VR mode, or by day. If one of those starts while an effect runs, the effect stops and the crickets and lamp return to normal.

**Phone HUD.** The Spooky button made the HUD three rows on phones, so the help "?" now also sits in the top row on screens under 640 px (a second button, `data-help`) and HUD buttons are slightly tighter there. The HUD is two rows from 375 px wide and up; narrower screens use three.

**Checked** (headless Edge, `/tmp/pw/haunt_*.mjs`):
- Each sound rendered offline and measured: peaks 0.14–0.4, no clipping, whispers sit on the correct side (+6.8 / −5.9 dB). Two defects were found and fixed: the creak was inaudible (peak 0.01) and the drone was four times too loud.
- Footsteps stay behind (10 of 10), close from 5.9 m to 4.2 m, stop dead when looked at.
- Sighting: all three outcomes (look away: 36 → 27 → 21 m; approach: gone at 14.9 m; stare: gone after 15 s). Two bugs found from screenshots: a figure standing inside a building seen through a window, and one half-hidden behind a pillar and a baked wall. Both fixed.
- 30-minute pacing runs, every gate (day, help, picker, narration, disabled, sound off, indoors, reduced motion, lamp off), the guided tour (10 of 10, three effects, all while walking), the button, key G and its saved setting.

**Not verified:** how it sounds and feels on real speakers, headphones and phones (the synthesis was measured, not listened to), and Cardboard VR. Worth a listening test on headphones. If a sound is too loud or too quiet, the levels are the `vol` and gain values in `Haunting.js`.

**Night only, confirmed (2026-12-02).** Spooky mode needs `sm.night` (the Night/Day button; night is the default). By day: no effect starts, the cooldown is frozen (it does not count down while it is day), nothing is scheduled, and the figure and lamp dips are never created. If the visitor presses Day while an effect is running, it stops on the next frame, the crickets and lamp go back to normal, and every sound still ringing is cut: `_silence()` rebuilds the output chain (direct output and reverb, because the reverb tail otherwise kept sounding for over a second; measured offline: zero signal from 1.3 s after the cut). A forced `trigger()` by day is also stopped on the next frame. Pressing Night again resumes it. Checked through the real Night/Day button: 6 effects at night, none in 15 simulated minutes of day, and every effect started again only at night.


## As built: Jump button (2026-12-02)
- **Touch:** a round "Jump" button (`#btn-jump`, `joy-base` style, 80 px) bottom-right, opposite the joystick, on coarse pointers only. It is hidden in the guided tour and in Cardboard split-screen, and comes back in free walk. Desktop uses Space.
- **Help overlay:** new line "Jump: Space, or the Jump button on a phone".
- **Checked:** Pixel 7 emulation shows the button at the bottom right without covering the joystick; a tap starts a jump; hidden in the tour, back in free walk; not shown on desktop.

## As built: opening flight from the country to the site (2026-12-03)
Request: "start from top see the country of site location, then slow to state and slow focus to the sitemap"; choices: satellite imagery (option A), Peninsular Malaysia only, add a line to the welcome voice.

- **Imagery:** EOX Sentinel-2 cloudless 2016 (WMS layer `s2cloudless`, CC BY 4.0; 2018 and later are CC BY-NC-SA, so not used). Three images cut by `content/make_intro_map.py` from `INTRO_MAP` in `app/destinations/muzium_perang.py`: country (lon 95.5–109, lat −2.5–11, 1500 km, wide enough for portrait phones), state (Penang, 66 km) and site (8 km around the gate). 2048 px desktop (1.39 MB in total) and 1024 px `_lite` for phones (0.40 MB). The site image lines up with the model: origin = B01 minus 0.5 m (lat 5.2813999, lon 100.2888), 110 580 m per degree of latitude, as in the twin's CSV.
- **Borders:** Natural Earth 10m admin-1 (public domain). The country image draws all 13 peninsular states faintly and Penang glowing. The state image draws only Penang's land border with Kedah and Perak (the generalised coastline is about 1 km off the photo).
- **Data:** `app/static/data/muzium_perang_intro_map.json` (64 kB): image extents in glTF metres, border polylines, labels, the credit line and `cues`. `/api/destinations/<id>/hotspots` returns `intro_map_url` when the file exists.
- **Viewer:** new `IntroMap.js`. The photos are tinted moonlit at night, the inner levels have feathered edges, and an endless plane in the mosaic's flat ocean colour sits underneath. All planes ignore depth and draw over the model (renderOrder 100+), because the moonlit model looked like a dark hole in the photo. They fade out between 1.4 km and 250 m, where the 3D site takes over. Labels "MALAYSIA / Peninsular Malaysia", "PENANG / Pulau Pinang" and "PENANG WAR MUSEUM / Bukit Batu Maung" keep the same size on screen and slide inwards near the edge of a narrow view. The credit line shows under Skip intro.
- **Camera (`IntroFlight.js`):** six key poses (country, slow drift, state, slow drift, site, the old descent's first point). The altitude moves on a log scale, and each zoom keeps one ground point still on screen. The map is north-up until the state, then turns to the descent's heading. The near and far planes follow the altitude and are restored after the flight. The map part lasts `cues.descent` (11 s), and the descent gets the rest of the voice (at least 8 s).
- **Voice:** "Good evening, and welcome to VirtualTourism. This is Malaysia. In the north-west lies the state of Penang. Below you, at the south-east tip of Penang Island, on the hill the locals call Ghost Hill, stands the Penang War Museum. …" (19.1 s). Cues: country 2.6 s, state 4.0 s, site 6.3 s, from timing each sentence with Kokoro. The flight is 20.6 s.
- **Loading:** the map loads with the model ("Loading the map…"); Begin appears when it is ready, so the tap still starts the voice at once. After 8 s without a map, or with `?map=0`, the old flight plays.
- **Checked** (`/tmp/pw/intromap.mjs`, headless Edge, 1000×700 and 390×844 with `?quality=lite`): frames at 0.5–17 s show the country, Penang, the site and the hand-over to the 3D model; afterwards the map is removed from the scene and the camera planes are back to 0.1 / 700. No page errors. Not checked: real phones, VR (the flight ends when a headset session starts, as before).

## As built: radar and waypoints (2026-12-03)
Request: "small navigation assistance", modelled on the round GTA San Andreas radar; choices: turns with the view, Places sets a waypoint, no full-screen map.

- **`Radar.js`:** a round 2D canvas, 148 px bottom-left on desktop and 108 px on touch screens, placed under the HUD rows because the joystick takes the bottom-left corner. On narrow desktop windows it lifts above the guided-tour bar. It has a cyan rim with a glow, a deep-blue fill, and a soft view cone ahead. The visitor's arrow stays in the middle pointing up, and the map turns with the camera's heading (camera direction, so it also follows head movement in the tour). "N" rides on the rim. Range: 65 m desktop, 55 m touch.
- **Landscape phones:** hidden by CSS (`(pointer: coarse) and (orientation: landscape) and (max-height: 500px)`, user request 2026-12-04): there the two HUD rows and the joystick leave no room. Portrait phones, tablets and desktop keep it; Places waypoints and ↗ teleport still work while it is hidden.
- **Map picture:** taken once at start-up, right after the model is added. An orthographic camera looks straight down on the walkable area under plain white light (no fog, sky, lamp, fireflies or chunk culling), renders 1024 px (768 on touch) into a render target, reads it back, then toned on a canvas: 45 % saturation, blue-shifted. That is about 0.8 m per pixel, it matches the model and needs no download. The scene is restored after the render.
- **Icons:** numbered cyan dots for the stories, dimmed once heard (`hs.visited`). The guided tour's next stop has a pulsing white ring (tour order differs from hotspot numbers, so it is matched by title). Out-of-range dots and the waypoint are pinned to the rim in their direction.
- **Waypoints:** in free walk, tapping a story or map location in Places sets a waypoint (red cross, toast, and "✕ name · distance" under the radar) instead of teleporting. A new ↗ button on each row teleports as before. Within 5 m the waypoint clears with "You have reached …". In the guided tour a tap still goes to that stop.
- **Hidden:** during the opening flight, the mode picker, loading, Cardboard (`no-stereo`) and WebXR sessions.
- **Throttles:** the radar draws about 20 times a second and the label updates 4 times a second, both by wall-clock time (frame `dt` is capped at 0.1 s, so summing it stalls on slow devices).
- **Checked** (`/tmp/pw/radar.mjs`, `radartour.mjs`, headless Edge, 1000×700 and 390×844 touch): the radar is shown and baked; facing north then east turns the map and moves "N" to the left; a waypoint from Places shows the cross and the distance; the ↗ button teleports; arrival clears the waypoint; in the tour the ring follows the stop and clears on exit. No page errors.
