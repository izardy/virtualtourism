# Design: MVP Content (Muzium Perang Penang)

## Overview
All content lives in `app/seed_data.py` as Python dictionaries plus asset files under `static/`. The seed code in the db spec inserts it. Text content must be fact-checked before the demo; the draft below is a structure and tone guide.

## Destination record
```
name:        "Muzium Perang Penang"
location:    "Batu Maung, Penang, Malaysia"
category:    "Museum / Historical Landmark"
thumbnail:   "images/muzium_perang_thumb.jpg"
hero_image:  "images/muzium_perang_hero.jpg"
model_path:  "models/muzium_perang.glb"
description: 3 short paragraphs: the fort's origin as a British coastal
             defence, its WWII role and the Japanese occupation, and its
             present use as a museum.
```

## Hotspots
Each story is tied to a structure of the digital twin (`twin_point`; see `.kiro/steering/digital-twin.md`). Positions are glTF metres (x east, y up, z south) from `blender/out/hotspots.json`, written by `blender/scripts/twin_build.py`. Markers sit 1.6 m above the floor under them. Current values, 2026-11-29:

| # | Title | Twin structure | Position (x, y, z) | Location confidence |
|---|---|---|---|---|
| 1 | Main Entrance | B03 ticket counter / office (marker in front of the booth counter) | (-1.9, 2.76, 19.6) | surveyed ±4 m |
| 2 | Japanese Tunnel | R26 Tunnel | (100.64, -16.41, 54.61) | provisional (sketch ±30 m; which tunnel carries the name is unconfirmed) |
| 3 | Command Centre | R11 Intelligence room | (-45.8, 0.67, 80.3) | sketch ±30 m |
| 4 | Observation Tower | R24 Observation post | (16.89, 7.74, 118.53) | sketch ±30 m |
| 5 | Prison Area | R19 Lock-up, cook house | (-59.21, 5.99, 118.69) | sketch ±30 m |
| 6 | Underground Bunker | R08 Underground communication centre | (-19.13, 4.41, 71.57) | sketch ±30 m |
| 7 | Memorial Zone | War memorial "To Our Glorious Dead" (twin `tools/memorial.py`) | (21.31, 10.1, 87.07) | provisional (placed between #34 and #05; needs a site visit) |
| 8 | Weapons Display | B17 The Penang Battery (gun emplacement) | (66.6, 2.58, 105.6) | surveyed ±3–6 m |
| 9 | Lookout Point | B05 timber lookout tower, inside the gate | (15.0, 3.16, 12.5) | surveyed ±5 m (moved from the R37 pillbox ruin on 2026-11-29) |
| 10 | Escape Route | #29 ammunition chamber, beside the escape crawl | (51.4, 1.55, 81.75) | position estimated: the twin models the chamber from descriptions |

Regenerate the seed from `hotspots.json` after every model build. A story's structure must be the one the survey names, never a guess made without the twin.

## Hotspot content shape
```
{
  "title": ..., 
  "description": "<2-3 sentence history>\n\nFacts:\n- ...\n- ...\n- ...",
  "x_position": ..., "y_position": ..., "z_position": ...,
  "image_path": "images/hotspots/<site>/<slug>.jpg",
  "audio_path": "audio/<slug>.mp3"
}
```
`<slug>` is the lowercase hyphenated title (for example `japanese-tunnel`).

## Assets
- `static/images/muzium_perang_{thumb,hero}.jpg`, `static/images/hotspots/<site>/<slug>.jpg`: generated or licensed placeholders (1600x900 hero, 600x400 thumbnail, 800x600 hotspot).
- `static/audio/<slug>.mp3`: sample narration generated from scripts in `content/narration/<slug>.txt` (offline TTS or recorded), mono 64 kbps.
- `static/images/CREDITS.md` lists sources and licenses.

## Content rules
- Neutral, factual tone; no unverified claims; the site's folklore is labeled as such.
- Sensitive topics (prison, war) are described respectfully.
- Missing images/audio never break the page (the viewer omits them).

## Testing
Check that the seed produces 10 hotspots with titles matching the required list, that every referenced asset file exists, and that audio plays in the viewer panel.

## As built
- `app/seed_data.py`: 3-paragraph destination text and 10 hotspots, each with a description, three facts, a glTF position, an image (none for Command Centre and Observation Tower) and narration. Facts are hedged with "a sign on site says", "one source" or "estimate"; ghost stories are folklore.
- Audio: `content/narration/<slug>.txt` rendered by `content/make_narration.py` with Kokoro-82M (offline, Apache-2.0), voice `bf_emma`, speed 0.95, mono 24 kHz 56 kbps mp3 in `app/static/audio/` (70 to 117 KB each). The first version used the macOS `say` Daniel voice; Piper (Alba, Northern male) and Kokoro (George, Emma, Lewis) were compared and Emma was chosen by the user.
- Images: Commons photos resized by `sips` to 1400 px hero, 640 px thumbnail, 900 px hotspots, 1100 px gallery; credits in `app/static/images/CREDITS.md`.
- Gallery: hero, hotspot images and `app/static/images/gallery/<slug>/*.jpg`.

## As built: tour narration
`content/narration/muzium_perang/tour-intro.txt` (15 s) and `tour-outro.txt` (13 s) are generated with the same Kokoro `bf_emma` voice (`content/make_narration.py --site muzium_perang`) into `app/static/audio/muzium_perang/tour-intro.mp3` and `tour-outro.mp3`. The outro repeats that ghost stories are folklore and that visitors should follow the museum's own signs.
`content/narration/muzium_perang/welcome-muzium-perang.txt` (19.1 s since 2026-12-03, same voice) is the welcome during the opening flight; the tour JSON points to it as `welcome_audio` (see ui design, "welcome voice during the opening flight"). It names the country, the state and the site in that order ("This is Malaysia. In the north-west lies the state of Penang. Below you … stands the Penang War Museum"), because the opening flight's map zooms on those words: `INTRO_MAP["cues"]` in `app/destinations/muzium_perang.py` holds the seconds (country 2.6, state 4.0, site 6.3, descent 11.0). Changing the text means re-timing the cues.

## Site facts from the twin survey (for stories and fact-checking)
These come from `penang_war_museum_survey.md` (sections 1, 4 and 10) and the gaps audit. They describe what photos and signs show, with their sources. Use them with the hedging already used in the seed ("a sign on site says", "one source"), and check new history claims against the sources below.
- **The site:** a 1930s British coastal fort on Bukit Maung, Batu Maung. The fort covers about 20 acres, and the surveyed area (about 130 × 120 m) is roughly a fifth of it. The museum's relic numbers were the same from 2002 to 2013 and match its sketch map. The audit records the museum as open for night tours, 7–11 pm.
- **#29, the entrance to the ammunition storage tunnel**, at the bend of the covered walkway:
  - In 2002 the portal was terracotta red with a green steel door, a "29" plate and a dedication plaque (opened 14 Oct 2002). By 2013 it was grey concrete with a camouflage door.
  - The passage is about 1.2 m wide and 2.2 m high, lit by bulbs. It leads to a chamber with cream walls, a dark timber-beamed ceiling, framed pictures, log-stump stools and benches.
  - Signs read "ESCAPE ROUTE TO TOP", "7 meters crawl, 9 meters climb" and "YOU CAN DO IT", and there is an AMMUNITION HOIST sign.
  - Published sources mention the main ammunition storeroom about 9 m underground.
- **B17, "The Penang Battery":** a circular gun pit about 9 m across with magazines. In 2026 there is a ring railing round the pivot, and a "Penang Fortress Battery" sign.
- **#36:** a 6-inch BL gun replica (barrel about 7 m) on an "AMMUNITION" pedestal under camouflage netting. Sources call it "the 6-inch breech-loading gun originally installed in that spot in 1941".
- **#30 anti-aircraft pit:** three or four concentric concrete rings sunk about 1.5 m, with a twin-barrel AA gun replica and an "ANTI AIRCRAFT" sign.
- **#31 booby trap zone:** a tripod of poles with a hanging can alarm.
- **#1, #2, #37:** "Remains of a pill box", ruined bases beside a rubble-stone wall.
- **Coastal pillboxes:** British pillboxes on Penang's south coast are described as rounded. The restored Teluk Kumbar example is about 2.5 m wide inside and held six to eight men (The Star, 24 May 2023). No photo of the museum's own coastal pillboxes is known.
- **#8:** the doorway to the British Army underground command centre, with a "No. 8 Tunnel" plate. An Underground Cable board says the cable supplied electricity for large artillery operations (English and Malay).
- **#23 underground water tank:** a hatch marked MERBAHAYA / DANGEROUS.
- **#19 lock-up:** cell cages, barred doors and wall graffiti in the photos (the graffiti's meaning is unconfirmed). Sources also mention an interrogation room with a table and chairs.
- **B14:** a replica of the abandoned Senior British Army Residence, a 3-storey miniature.
- **R05 open-air theatre:** a teal gable shed with a vintage motorcycle on the gable, earthen jars, a wooden bed and an "A LIFE FOR EVERY SLEEPER" board.
- **Walkway exhibits:** boards titled Bombing of Singapore, Fall of Malaya, Siam-Burma Death Railway and Fat Man and Little Boy.
- **The memorial plaque:** TO OUR GLORIOUS DEAD; World War I 1914–1918, World War II 1939–1945, Siam-Burma Death Railway 1942–1945, Malayan Emergency 1948–1960, Indonesian Confrontation 1963–1966, Re-insurgency Period 1968–1990; LEST WE FORGET. The plaque itself shows no date: the 2003 date and the Penang War Veterans Association come from WARMAP.
- **View east:** across the bay with fish farms to the Second Penang Bridge.
- **Sources** (survey section 11): Google Street View and Photo Spheres; Bernama, "Penang War Museum structures"; The Star, "War museum that honours sacrifices" (12 Sep 2026); Time Out Penang; TracesOfWar; Lonely Planet; Timothy Tye, Penang Travel Tips (photos must not be copied).

## Folklore effects (2026-12-02)
The night effects of the viewer ("Spooky mode", see ui design) are staged folklore, not content claims. Rules: they come from the legend of Bukit Hantu (Ghost Hill): shadow figures, footsteps, whispers, an apparition in the dark tunnels. They never name a person; the unverified claim of a named executioner is left out. No screams, cries or gore. They never run over the narration, and the help text says they are staged. Sources of the legend, for context only (nothing copied): Amy's Crypt, "Penang War Museum Haunted" (amyscrypt.com/haunted-penang-war-museum). The museum's own stories and the stories in this app remain the factual layer. Narration that mentions ghosts keeps saying "folklore".

