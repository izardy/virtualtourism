# Penang War Museum (Muzium Perang, Batu Maung): Site Survey for Blender Modelling

Survey of every building and structure visible in Google Street View, user Photo Spheres and satellite imagery of the
Penang War Museum. The museum is a 1930s British coastal fort on Bukit Maung, Batu Maung, Penang, Malaysia.

This file is written to be used directly by an agent (or a person) to build Blender models. Every entry gives:
**ID, GPS, local coordinates, description, estimated dimensions, materials and colours, modelling notes, and the reference screenshots** in `screenshots/`.

> **Accuracy:** positions come from Street View/Photo Sphere GPS (±2–5 m) and satellite pixel measurements
> (±2–4 m). Dimensions are **visual estimates** scaled from known objects: doors ≈ 2.0 m, people ≈ 1.65 m, cars ≈ 4.7 m.
> Expect ±15–25 %. No published measured drawings were found.

---

## 1. Coordinate system (use this in Blender)

| Item | Value |
|---|---|
| **Survey origin O** | `5.281400 N, 100.288800 E` (front centre of the main gate on Jalan Muzium Perang) |
| ENU metres | `E = (lon − 100.2888) × 110 847`, `N = (lat − 5.2814) × 110 574` |
| **Model frame (same as the existing entrance models)** | `x = −E` (+x = west), `y = −N` (+y = south, into the grounds), `z = up`; gate front faces −y (north, toward the road) |
| Existing models in this frame | `site_structures/penang_war_museum_B01_B02_entrance_gate.blend` (gate, origin = O), `site_structures/penang_war_museum_B03_B04_B06_entrance_plaza.blend` (inner plaza) |

The site runs **north to south-east, downhill and along the ridge**. From the gate the visitor route goes south about 40 m through the
entrance plaza, then about 140 m south-east along a covered walkway to a courtyard. A side branch runs south-west to a blue
barrack building and a jungle trail. The coastal gun battery is about 110 m south-south-east of the gate.

![coverage](screenshots/SAT06_coverage_148m_center_5.2809481_100.288984.jpg)

**Satellite and coverage maps:**
- `SAT01_site_overview_228m.jpg`: whole hill
- `SAT02_site_166m_center_5.2809371_100.2892343.jpg`: best roof detail, about 0.27 m/px, centre pixel (400,300)
- `SAT03_streetview_coverage_166m.jpg`, `SAT04_coverage_with_photospheres_215m.jpg`, `SAT05_coverage_228m_center_5.28075_100.28905.jpg`, `SAT06_coverage_148m_center_5.2809481_100.288984.jpg`: blue lines are Street View, blue dots are Photo Spheres

---

## 2. Master table of buildings and structures

| ID | Name | Lat | Lon | E (m) | N (m) | model x | model y | Footprint (est.) | Source |
|---|---|---|---|---|---|---|---|---|---|
| B01 | Main entrance gate (log-letter "WAR MUSEUM") | 5.281400 | 100.288800 | 0 | 0 | 0 | 0 | 23 × 3 m frontage, 9.5 m deep passage | SV 2013 + 2024 |
| B02 | Gate passage (lattice-truss roof) | 5.281356 | 100.288809 | 1.0 | −4.9 | −1.0 | 4.9 | 4.6 × 9.5 m | SV 2013 |
| B03 | Ticket counter / office building (counter on the west side of the drive) | 5.281237 | 100.288764 | −4.0 | −18.0 | 4.0 | 18.0 | ≈ 5 × 17 m | SV 2013 (counter pano at E 2.8, N −17.4) |
| B04 | Camouflage kiosk ("WAR MUSEUM" plaque) | ≈5.281228 | ≈100.288908 | ≈ 12 | ≈ −19 | ≈ −12 | ≈ 19 | 5.4 × 3.6 m, rotated ≈ 40° | SV 2013, PS 2016 |
| B05 | Timber watchtower | ≈5.281287 | ≈100.288935 | ≈ 15 | ≈ −12.5 | ≈ −15 | ≈ 12.5 | ≈ 3 × 3 m, ≈ 8–9 m tall | PS 2016 |
| B06 | Big "WAR MUSEUM" signboard + soldier statue + "MALAYA Border Check Point" sign | ≈5.281201 | ≈100.288926 | ≈ 14 | ≈ −22 | ≈ −14 | ≈ 22 | — | SV 2013, PS 2016 |
| B07 | Rest area + souvenir/café building (teal wall, "TIPPNA") | 5.281131 | 100.288818 | 2.0 | −29.7 | −2.0 | 29.7 | ≈ 10 × 5 m | SV 2013 (P05 view; first placed at the P05 camera spot, moved 3 Dec 2026) |
| B08 | Toilet block (blue-grey, camouflage doors) | 5.281054 | 100.288859 | 6.5 | −38.3 | −6.5 | 38.3 | ≈ 8 × 4 m | SV 2013 (P06: front 6–8 m ahead of the camera; moved 3 Dec 2026) |
| B09 | Covered walkway (timber gable roof) | 5.281058 → 5.280653 | 100.288962 → 100.289582 | 18 → 87 | −38 → −83 | — | — | ≈ 3.2 m wide × ≈ 140 m long, polyline | SV 2013 |
| B10 | Site-map board on walkway | 5.280895 | 100.289120 | 35.5 | −55.8 | −35.5 | 55.8 | 2.5 × 1.8 m board | SV 2013 (P09: 2 m ahead of the camera, garden side) |
| B11 | Rubble-stone retaining wall + steps up the hill | 5.280734 | 100.289438 | 70.7 | −73.6 | −70.7 | 73.6 | wall ≈ 60 m long, 1.5–2.5 m high | SV 2013 |
| B12 | Vaulted concrete bunker (ammunition store) | 5.280781 | 100.289335 | 59.3 | −68.5 | −59.3 | 68.5 | ≈ 5 × 6 m, ≈ 3 m high | SV 2013 |
| B13 | Garden display huts / miniature models | 5.28085 | 100.28915 | ≈ 40 | ≈ −61 | ≈ −40 | ≈ 61 | small, < 2 m | SV 2013 |
| B14 | South-east courtyard (vine pergola, wooden fort model, fenced exhibits) | 5.280613 | 100.289623 | 91.2 | −87.1 | −91.2 | 87.1 | ≈ 20 × 15 m open area | SV 2013 |
| B15 | Blue barrack building (south-west branch, end of path) | ≈5.280731 | ≈100.288818 | ≈ 2 | ≈ −74 | ≈ −2 | ≈ 74 | ≈ 12 × 7 m | SV 2013 |
| B16 | Jungle trail + execution/noose display + info post | 5.280724 | 100.288738 | −6.9 | −74.7 | 6.9 | 74.7 | trail | SV 2013 |
| B17 | **Coastal gun emplacement** (circular gun pit + magazines) | 5.280445 | 100.289401 | 66.6 | −105.6 | −66.6 | 105.6 | pit ≈ 9 m dia., complex ≈ 20 × 15 m | PS 2017 |
| S1 | Open clearing / lawn (helipad-like) | 5.280889 | 100.289369 | 63.1 | −56.5 | −63.1 | 56.5 | ≈ 25 × 25 m | SAT |
| S2 | Small roofed building (south of walkway) | 5.280558 | 100.289318 | 57.4 | −93.1 | −57.4 | 93.1 | ≈ 8 × 10 m | SAT |
| S3 | Small white hut (south-east edge) | 5.280425 | 100.289640 | 93.1 | −107.8 | −93.1 | 107.8 | ≈ 3 × 3 m | SAT |
| S4 | Small hut (far south-west) | 5.280385 | 100.288922 | 13.5 | −112.2 | −13.5 | 112.2 | ≈ 4 × 4 m | SAT |
| S5 | Dark-roof building east of plaza (likely exhibition hall; sketch map puts the **cafeteria** here) | 5.281287 | 100.289030 | 25.5 | −12.5 | −25.5 | 12.5 | ≈ 12 × 13 m + 12 × 11 m annex | SAT |
| S6 | Brown-roof building beside the SW branch path (sketch #3 / #4 area) | 5.280901 | 100.288922 | 13.5 | −55.2 | −13.5 | 55.2 | ≈ 15 × 9 m | SAT |

`≈` means the position was triangulated from a view direction, not stood on.

---

## 3. Detailed descriptions

### B01 Main entrance gate
**Screenshots:**
- `P01_gate_h174.jpg`: 2013, close
- `P02_gate_2024_5.2814433_100.2887926_h190.jpg`: 2024
- `P02b_gate_2024_left_paintball_5.2814433_100.2887926_h146.jpg`: 2024, left side
- `REF01_war_museum_relics_sitemap_board_2024.jpg`: 2024 map board

**2013 version:** this is already modelled in `site_structures/penang_war_museum_B01_B02_entrance_gate.blend`.
- **Brick piers:** two deep brick piers, about 2.6 m deep, flank a 4 m opening.
- **Posts:** green-painted square timber posts sit at the pier corners.
- **Pergola deck:** a flat timber pergola deck at about 3.1–3.4 m high.
- **Letters:** about 13.6 m of rustic "WAR MUSEUM" letters made from tree branches, standing on a log rail, with a row of small triangular pennants on sticks behind them.
- **Left pier:** a white anchor, a driftwood root sculpture and three green artillery shells. Behind the anchor hangs a "MALAYSIA / Border / Check Point" board: red letters over a faded Malaysian flag, in a dark frame (entrance-sign.jpg); lettered in the twin by `tools/gate_boards.py`, which also dresses the three unsourced gate boards with print lines.
- **Right pier:** a black "Night Tour" poster and a carved "WAR MUSEUM BATU MAUNG PENANG MALAYSIA" plank on a driftwood log. The poster (2013, P01) reads "VISIT US NOW!!!" in a red burst at top left, "1ST IN MALAYSIA", "WAR MUSEUM" and "NIGHT TOUR" in pink grunge letters, a pair of green cat eyes with slit pupils, "OPEN DAILY FROM 7.00PM TO 11.00PM", and a photo collage along the bottom. The twin shows today's yellow board here instead (user's choice, 30 Nov 2026); `tools/entrance_poster.py -- --poster night` switches back.
- **Right wall:** a set-back brick wall with a site map, then a low boundary wall with a blue banner.

**2024 changes, for a "current" version of the gate:**
- **Letters:** the log letters are replaced by **large cream/white block letters "WAR MUSEUM"**, about 1.4 m tall, sans-serif and 3D, on the same deck. A row of national flags on tall poles stands behind the letters.
- **Flags:** a line of national flags hangs across the left half of the opening (Japan, Thailand, Australia, UK, and others).
- **Map board:** the right brick wall now carries the **"WAR MUSEUM RELICS"** illustrated site-map board, about 3.4 × 2.2 m in a white frame.
- **Poster:** a yellow poster board, about 1.5 × 2.2 m, reads "BEAR HISTORY IN MIND / CHERISH PEACE / COMMEMORATE MARTYRS / BUILD A BETTER FUTURE" with Chinese text.
- **Signs and road:** a black "100 FEET UNDERGROUND" paintball advert, a timber "WAR MUSEUM PAINTBALL PARK" sign with a soldier silhouette, an "AWAS" (danger) sign, white "DROP ZONE" lettering and arrows on the asphalt, and a rubble-stone kerb.
- **Left side:** a timber picket fence and a hut roof.

**Materials:** red-brown face brick, sage-green timber posts, dark stained timber, cream block letters, asphalt.

### B02 Gate passage
**Screenshots:** `P03_gate_passage_5.281356_100.288809_h190.jpg`, `P18_ps2016_gate_rear_watchtower_5.2812304_100.2889023_h2.jpg`

- **Roof:** a low pitched passage roof whose underside is a lattice of timber trusses (king post plus diagonals) and rafters. Eaves are about 2.55 m and the ridge about 3.35 m, running about 9 m south. It is already modelled in entrance1.
- **Pier walls:** the inner pier walls are face brick with deep-set windows behind dark timber frames, plus a **vertical timber louvre screen** of slats about 0.6 m wide beside the window.
- **Kerbs:** red-painted kerbs, with a grey concrete drive and a red path.
- **From the plaza, looking back (2016):** the pier backs show an **orange canvas awning** over the opening, the brick office facade with a window and door, and green and grey wheelie bins.

### B03 Ticket counter / museum office
**Screenshots:** `P04_ticket_counter_5.2812423_100.2888256_h190.jpg`, `P05_rest_area_souvenir_5.28118_100.2888414_h175.jpg`

- **Counter:** a long **dark-stained timber counter**, about 6 m long and 1.1 m high, with a top shelf of brochures. It stands under a **translucent corrugated pergola roof**, about 2.6–3.0 m high on timber rafters and posts.
- **Wall:** the back wall is a dark brick/timber facade with an arched door and notice boards, with a "WELCOME WAR MUSEUM BATU MAUNG" green panel on the right.
- **Decorations:** Malaysian and US flags hang on poles under the eaves, with a wall-mounted air-conditioning unit, potted plants and a "COUNTER" sign.
- **Mannequins:** a soldier mannequin in jungle uniform stands on the left beside the **"MALAYA Border Check Point"** Union-Jack sign.
- In `site_structures/penang_war_museum_B03_B04_B06_entrance_plaza.blend` this is the "ticket building and booth".
- **Side-wall notice boards (twin):** the seven framed boards on the green side wall carry pinned sheets, print lines, photo prints and push pins like the counter boards in P04 (`tools/plaza_boards.py`). Their real content is not photographed.

### B04 Camouflage kiosk
**Screenshots:**
- `P04b_kiosk_signboard_5.2812423_100.2888256_h110.jpg`
- `P18b_ps2016_watchtower_kiosk_h60.jpg`
- `P18c_ps2016_signboard_statue_counter_h130.jpg`

- **Shape:** an open-fronted timber pavilion about 5.4 × 3.6 m on a white tiled platform.
- **Roof:** a lower hip roof skirt painted in **jungle camouflage** (green, yellow and brown blotches), with a **steep pyramidal/gable timber shingle roof** above it.
- **Back wall:** dark green, with a carved "WARMUSEUM" plank.
- **Furniture:** log-stump stools, timber benches and a display mortar. In 2016 it was used as a seating and rest area.
- It is already modelled in entrance2. Note: the 2016 photo shows the **upper roof is dark timber shingle, not red tile**.

### B05 Timber watchtower (modelled: `site_structures/penang_war_museum_B05_watchtower.blend`)
**Screenshots:** `P18_ps2016_gate_rear_watchtower_5.2812304_100.2889023_h2.jpg`, `P18b_ps2016_watchtower_kiosk_h60.jpg`

- **Position:** a 3-level open **timber lookout tower** beside and north-east of the kiosk, behind the right gate pier.
- **Structure:** four heavy timber corner posts, about 0.25 m square, with horizontal rails at each level, and a **steel-framed open staircase** zig-zagging up the inside.
- **Top deck:** at about 6 m, with a **small gabled timber roof** whose ridge is about 8–9 m high and runs east to west.
- **Base:** a concrete pad with a low brick and stone plinth, and green mesh fencing next to it.
- **Model notes:** plan about 3 × 3 m; post height 6 m; roof 3.4 × 3.4 m at a 45° pitch; three landings at 2, 4 and 6 m.

### B06 Signboard, statue and checkpoint sign
**Screenshots:** `P04b_…`, `P18c_ps2016_signboard_statue_counter_h130.jpg`

- **Signboard:** green-framed "WAR MUSEUM" board, about 2.0 × 1.3 m, on two timber posts with its top at about 3.4 m. It shows red stencil text and a photo strip, and hangs below the big tree canopy.
- **Statue:** a soldier statue (stormtrooper-like white armour helmet) on a black plinth, about 1.8 m.
- **Checkpoint sign:** "MALAYA Border Check Point" board, about 1.1 × 0.7 m, red and blue with a Union Jack, on black steel posts.
- **In the twin (30 Nov 2026):** `tools/plaza_statue_sign.py` builds the statue (olive-grey shirt, dark trousers, white helmet with visor, rifle across the chest, chest card, yellow shoulder patch, dark plinth) and letters the sign (red serif letters, faded Union Jack, dark green frame; the posts read dark green in the photos).
- **Planting:** tropical potted plants (bird's-nest fern, cordyline) and a raised planter bed.

### B07 Rest area and souvenir/café building
**Screenshot:** `P05_rest_area_souvenir_5.28118_100.2888414_h175.jpg`

- **Building:** single storey with walls painted **teal/blue-grey**, about 2.7 m high.
- **Roof:** a translucent corrugated pergola over the front.
- **Signs and stock:** a red "TIPPNA" banner, a book and postcard rack, and military unit pennants hanging along the eave.
- **Seating:** outdoor rustic **timber picnic tables with log benches** on concrete paving.
- **Banners:** a large photo banner of WWII soldiers on a steel frame above the roof line, about 6 × 2 m.

### B08 Toilet block
**Screenshot:** `P06_toilet_block_covered_walkway_5.2811381_100.2888759_h175.jpg`

- **Building:** a low **blue-grey rendered block**, about 8 × 4 m and 2.6 m high, with a flat roof.
- **Doors:** two **camouflage-painted doors** marked with gender signs and no-entry discs, with small timber-louvred windows.
- **Banner:** a large black-and-white **photo banner of POWs/soldiers**, about 8 × 2.5 m, on a steel frame above.
- **Planting:** potted plants line the base.

### B09 Covered walkway (main visitor route)
**Screenshots:**
- `P06_…`, `P07_covered_walkway_notices_…`, `P07b_covered_walkway_long_…`
- `P08_walkway_lanterns_garden_…`, `P10_…`, `P11_…`, `P12_…`, `P13_walkway_end_open_road_…`

- **Route:** from (E 18, N −38) to (E 87, N −83), heading south-east (bearing about 125°).
- **Cross-section:** about 3.2 m wide with a concrete deck painted with red arrow markings.
- **Posts:** timber posts about 0.2 m square at about 2.4 m spacing, on **squat rendered concrete pillars** about 1.0 m high and 0.45 m square, painted green-grey.
- **Roof:** a **timber gable roof** at about a 30° pitch, with eaves at about 2.4 m and the ridge at about 3.4 m. It is open to the underside: rafters, purlins and collar ties are visible, with dark corrugated sheet on top.
- **Lighting:** **brass/copper hanging hurricane-style lanterns** every 3–4 posts along the ridge.
- **Edges:**
  - East/garden side: low parapet walls about 0.6 m high, and timber bench seats in places.
  - West/hill side: a rubble-stone retaining wall (see B11).
- **Bend:** the walkway bends at about E 40, N −60 and again near the end.

**Model notes:** this is a sweep along a polyline. Use one bay module, 2.4 m long, and repeat it with an array along a curve.

### B10 Site-map board
**Screenshot:** `P09_walkway_sitemap_board_5.2809152_100.2891132_h120.jpg`

A large painted **illustrated site map** ("WAR MUSEUM"), about 2.5 × 1.8 m, in a timber frame on the west side of the walkway. It has a blue sea background with the fort buildings drawn on the hill. The text is not legible at Street View resolution. The same map design appears on the 2024 gate (`REF01_…`).

### B11 Rubble-stone retaining wall and hill steps
**Screenshots:** `P10_walkway_stone_retaining_wall_…`, `P12_walkway_stairs_up_hillside_…`

- **Wall:** a dry-laid / mortared **grey granite rubble** retaining wall, 1.5–2.5 m high, along the hill (south-west) side of the walkway for about 60 m.
- **Steps:** a **concrete stair, about 1.2 m wide**, climbs through the wall at about E 70, N −74 to the upper level, which holds the forest and higher batteries.
- **Furniture:** timber bench seats sit against the wall.

### B12 Entrance to the ammunition storage tunnel (sketch **#29 Tunnel**); vaulted concrete portal
**Screenshots:** `P11_walkway_bunker_5.2807809_100.2893346_h125.jpg`, `P11b_vaulted_bunker_side_5.2807809_100.2893346_h195.jpg`

- **Shape:** a **reinforced-concrete bunker with a segmental (barrel-vault) roof**, half dug into the hillside, about 5 m wide, 6 m deep and 3 m high at the crown.
- **Front:** a flat rendered facade with a **camouflage-painted steel door**, about 1.0 × 2.0 m, and a yellow interpretation sign, about 0.8 × 0.6 m, probably "AMMUNITION STORAGE".
- **Surface:** the concrete is weathered grey with moss. An information board stands in front of it in a timber frame.
- Sources describe the main ammunition store as "**9 m underground** with thick stone walls". This may be one of the entrances.

### B13 Garden display huts and models
**Screenshots:** `P08_…`, `P10_…`, `P13_…`, `P14_…`

- **Huts:** small thatched/attap-roof huts, about 2 × 1.5 m, in the garden on the east side of the walkway, probably dioramas of a jungle camp.
- **Wooden model:** a dark timber model, about 1.5 × 1 × 2.5 m, at the walkway end. It is the **"Replica of abandoned Senior British Army Residence"**: a 3-storey colonial building with a central tower and a flag, inside a chain-and-post fence with a blue name sign (Penang Travel Tips, 2013).
- **Rope fence:** log bollards with rope fencing.

### B14 South-east courtyard
**Screenshot:** `P14_courtyard_wooden_model_pergola_5.2806125_100.2896227_h125.jpg`

- **Ground:** open asphalt/concrete with arrow markings.
- **Canopy:** a **large vine-covered steel pergola canopy**, about 15 m wide, overhead.
- **Edges:** a rubble-stone wall on the south side, small yellow interpretation signs, a fenced exhibit with a radiation-style yellow sign, and planting beds with red cordyline.
- This is the end of the 2013 Street View path. Exhibits continue beyond it but weren't captured.

### B15 Blue barrack building (south-west branch)
**Screenshot:** `P15_SWbranch_blue_building_5.2807604_100.2887897_h225.jpg`

- **Shape:** a single-storey **masonry barrack** about 15 × 9 m, rendered and painted **mid-blue/teal**.
- **Roof:** a **flat or low concrete roof with a deep overhanging eave/fascia**, about 0.6 m. From the satellite view it is a brown corrugated sheet.
- **Openings:** window openings about 1.0 × 1.0 m with **white frames, filled with vertical bamboo screens**, and a timber door.
- **Surroundings:** a narrow concrete/timber walkway with a black handrail runs along the front, under tall forest trees.

### B16 Jungle trail and display
**Screenshot:** `P16_SW_jungle_trail_5.2807244_100.2887379_h225.jpg`

- **Trail:** an earth trail with **log steps and rope-and-post fencing**, rising south-west into the forest.
- **Displays:** a **hanging noose** on a tree branch (execution display), a small timber stool, a concrete pillar holding an interpretation board with a yellow sign, and a large boulder.

### B17 Coastal gun emplacement (gun battery)
**Screenshots:**
- `P17_gun_emplacement_pit_2017_5.2804449_100.2894012_h350.jpg`: pit, looking north
- `P17b_gun_emplacement_parapet_east_h98.jpg`
- `P17c_gun_emplacement_ready_room_trench_h194.jpg`
- `P17d_gun_emplacement_magazine_steps_h291.jpg`

The **original 1930s British fort structure**, in reinforced concrete.

- **Gun pit:** circular, about **8–9 m internal diameter** and sunk about 1.0–1.2 m.
- **Parapet:** a curved concrete parapet, about 1.0 m high and 0.6 m thick, with a rounded top, enclosing about 270°.
- **Pivot and holdfast:** a raised central concrete **pivot plinth**, about 2.4 m in diameter, with a **ring of holdfast bolts and a steel racer ring**, and a capped central pivot (red-brown).
- **Ammunition recesses:** recessed cartridge and shell lockers in the parapet wall, with **steel grille doors and decorative steel grilles**.
- **Rear (south) side:** a **sunken concrete trench and passage**, about 1.5 m wide, leads to **ready-use magazines / shelters** with steel-grilled openings. Concrete steps lead up to a higher terrace.
- **Above it, to the north:** a **timber lookout hut with a gabled roof** on the higher terrace (B05-style), and concrete retaining walls showing large cracks.
- **Displays:** an inert artillery shell (black body, red nose) stands at the parapet.
- **Surface:** weathered grey concrete with moss and black staining, surrounded by forest.

**Model notes:** this is the most historically important structure. Build a lathe-style circular pit (a cylinder with a boolean cut), a parapet as a partial torus or extruded curve, a pivot plinth with an array of bolts, and rectangular magazine cut-outs with a grille texture.

### S1–S6 Satellite-only structures
These were seen only on satellite (`SAT02_…`) and are not covered by Street View. Treat them as placeholders until better photos exist.

| ID | What it is | Detail |
|---|---|---|
| S1 | Open clearing | Grass and earth, about 25 × 25 m, possibly a former parade ground |
| S2 | Building with a brown corrugated roof | About 8 × 10 m, likely a barrack or exhibition room |
| S3 | Small white-roofed hut | About 3 × 3 m |
| S4 | Small hut in the forest | Unknown use |
| S5 | Dark brown roof plus a grey metal annex east of the entrance plaza | About 12 × 13 m plus 12 × 11 m, likely the main exhibition hall / office behind the kiosk and watchtower |

---

## 4. Known structures *not* captured (need on-site photos)

Published sources mention all of these, but no Street View or Photo Sphere covers them:
- **underground tunnels** and the main **ammunition storeroom, about 9 m underground**;
- **lockups / torture chambers** (Japanese occupation period);
- **observation towers** other than B05;
- **machine-gun emplacements and sniper posts**;
- the **cannon sites** other than B17;
- a **concrete military guard post**.

The fort covers about 20 acres. The surveyed area is about 130 × 120 m, roughly a fifth of the site. The 2024 "WAR MUSEUM RELICS"
board (`REF01_…`) shows the full layout, and a high-resolution photo of it taken on site would complete this survey.

---

## 5. Material and colour palette (sRGB approximate)

| Material | Colour | Used on |
|---|---|---|
| Face brick | `#7A3B22` to `#5C2C1A`, grey mortar | Gate piers and walls |
| Sage-green paint (timber posts) | `#4E6B55` | Gate and pergola posts |
| Dark stained timber | `#3A2616` | Counter, walkway frame, kiosk |
| Teal/blue-grey render | `#3F6F78` / `#5A7C86` | Café, toilets, barrack (B07, B08, B15) |
| Camouflage | `#4F6B2A`, `#C9A93A`, `#7A4A1E`, `#1E1E14` | Kiosk skirt, toilet doors, bunker door |
| Weathered concrete | `#8E8C84` with moss `#4C5A32` | Bunker, gun emplacement, pillars |
| Granite rubble | `#7D7A72` | Retaining walls |
| Red-painted concrete | `#8E2F22` | Path edges and kerbs |
| Grey concrete drive | `#9A9891` | Paths |

Poly Haven textures that match (already used in entrance2):
- `red_brick_pavers`, `concrete_pavement`, `concrete_floor_worn_001`
- `weathered_brown_planks`, `corrugated_iron_02`, `distressed_painted_planks`

Suggested for new structures:
- `castle_brick_02_red`
- `rustic_stone_wall`, for the retaining walls
- `concrete_moss` / `worn_mossy_plasterwall`, for the bunker and gun pit
- `rusty_metal_grid`, for the grilles

---

## 6. Suggested modelling order and file names

| File | Contents |
|---|---|
| `site_structures/penang_war_museum_B01_B02_entrance_gate.blend` | B01–B02 (2013 look), **done** |
| `penang_war_museum_entrance1_2024.blend` | B01 with the 2024 block letters, flags and posters (optional) |
| `site_structures/penang_war_museum_B03_B04_B06_entrance_plaza.blend` | B03, B04, B06 plus plaza, **done**. B05 watchtower is a separate file (done). Open: kiosk upper roof should be dark timber shingle |
| `penang_war_museum_amenities.blend` | B07 café / rest area, B08 toilets |
| `penang_war_museum_walkway.blend` | B09 walkway, B10 board, B11 walls and steps, B13 garden huts |
| `penang_war_museum_bunker1.blend` | B12 vaulted ammunition bunker |
| `penang_war_museum_courtyard.blend` | B14 |
| `penang_war_museum_barrack_blue.blend` | B15 + B16 trail |
| `penang_war_museum_gun_emplacement.blend` | **B17**: highest priority |
| `penang_war_museum_sitemap.blend` | Terrain plus all of the above, linked at their model x/y |

Use the **model x/y** column for each building's root empty. All files share origin O, so linking them into the site map places them correctly
without manual alignment. Site elevation drops about 10–15 m from the gate (about 70 m above sea level per Street View altitude)
to the gun battery (about 65 m). Use z offsets if you build terrain.

---

## 7. Screenshot index

| File | Location (lat, lon) | Heading | Date | Shows |
|---|---|---|---|---|
| P01_gate_h174.jpg | 5.2814104, 100.2888007 | 174° | 2013 | Gate, close |
| P02_gate_2024_… | 5.2814433, 100.2887926 | 190° | 2024 | Gate, current version |
| P02b_gate_2024_left_paintball_… | 5.2814433, 100.2887926 | 146° | 2024 | Gate left, paintball sign, block letters |
| P03_gate_passage_… | 5.281356, 100.288809 | 190° | 2013 | Passage, pier windows, louvres |
| P04_ticket_counter_… | 5.2812423, 100.2888256 | 190° | 2013 | Counter, pergola, checkpoint sign |
| P04b_kiosk_signboard_… | 5.2812423, 100.2888256 | 110° | 2013 | Kiosk, signboard, statue |
| P05_rest_area_souvenir_… | 5.28118, 100.2888414 | 175° | 2013 | Café, picnic tables, walkway start |
| P06_toilet_block_covered_walkway_… | 5.2811381, 100.2888759 | 175° | 2013 | Toilets, photo banner |
| P07_covered_walkway_notices_… | 5.2810579, 100.2889617 | 175° | 2013 | Walkway, notice boards |
| P07b_covered_walkway_long_… | 5.2810579, 100.2889617 | 120° | 2013 | Walkway perspective |
| P08_walkway_lanterns_garden_… | 5.2809899, 100.2890402 | 120° | 2013 | Lanterns, garden |
| P09_walkway_sitemap_board_… | 5.2809152, 100.2891132 | 120° | 2013 | Site-map board |
| P10_walkway_stone_retaining_wall_… | 5.2808523, 100.2891885 | 125° | 2013 | Stone wall, garden hut |
| P11_walkway_bunker_… | 5.2807809, 100.2893346 | 125° | 2013 | Bunker beside walkway |
| P11b_vaulted_bunker_side_… | 5.2807809, 100.2893346 | 195° | 2013 | Vaulted bunker facade |
| P12_walkway_stairs_up_hillside_… | 5.2807341, 100.2894376 | 125° | 2013 | Steps up through the wall |
| P13_walkway_end_open_road_… | 5.2806531, 100.2895817 | 125° | 2013 | Walkway end |
| P14_courtyard_wooden_model_pergola_… | 5.2806125, 100.2896227 | 125° | 2013 | Courtyard, vine pergola, wooden model |
| P15_SWbranch_blue_building_… | 5.2807604, 100.2887897 | 225° | 2013 | Blue barrack |
| P16_SW_jungle_trail_… | 5.2807244, 100.2887379 | 225° | 2013 | Trail, noose display |
| P17_gun_emplacement_pit_2017_… | 5.2804449, 100.2894012 | 350° | 2017 PS | Gun pit, pivot, magazines |
| P17b_gun_emplacement_parapet_east_h98 | same | 98° | 2017 PS | Parapet, interpretation plate |
| P17c_gun_emplacement_ready_room_trench_h194 | same | 194° | 2017 PS | Trench, grilled shelters |
| P17d_gun_emplacement_magazine_steps_h291 | same | 291° | 2017 PS | Magazine block, steps, lookout hut |
| P18_ps2016_gate_rear_watchtower_… | 5.2812304, 100.2889023 | 2° | 2016 PS | Gate rear, awning, watchtower |
| P18b_ps2016_watchtower_kiosk_h60 | same | 60° | 2016 PS | Watchtower and kiosk |
| P18c_ps2016_signboard_statue_counter_h130 | same | 130° | 2016 PS | Signboard, statue, counter |
| REF01_war_museum_relics_sitemap_board_2024 | 5.2814433, 100.2887926 | 203° | 2024 | Official illustrated site map |
| SAT01–SAT06 | see filenames | — | Airbus/Maxar | Satellite views and coverage lines |

Photo Sphere credits: P17 by Google Maps contributor "Zooxter" (Dec 2017); P18 by "Jung Yi Hung" (Feb 2016).
Street View imagery © Google (Jan 2013, Sep 2024). These screenshots are for internal modelling reference only.

## 8. Top-view site map and sketch-map comparison

![site map](penang_war_museum_sitemap_topview.png)

| File | What it is |
|---|---|
| `penang_war_museum_sitemap_topview.png` / `.svg` | **North-up, georeferenced top view** (2400 px, 4.3 px/m in the SVG, 20 m grid labelled in E/N metres from origin O). Layers: satellite (Google 228 m detail inset over a 912 m context view); surveyed structures B01–B17; satellite-only S1–S6; Street View path; user Photo Spheres; covered walkway; retaining wall; the 37 numbered relics and named features from the museum's own sketch map, fitted onto real coordinates; dashed match lines. |
| `penang_war_museum_sitemap_sketch_overlay.png` / `.svg` | The same map with the **"WAR MUSEUM RELICS" sketch map warped onto it at 55 % opacity**, so you can compare it directly. |
| `penang_war_museum_sitemap_points.csv` | Every point (B, S, R01–R37 relics, F named features, B09 walkway vertices) with lat/lon, E/N, **model_x/model_y**, footprint size, rotation, source, accuracy and sketch match. **Import this into Blender** (snippet below). |
| `tools/fit.py`, `tools/make_sitemap.py`, `tools/transform.json` | Rebuild scripts. Edit coordinates there and re-run `python3 tools/make_sitemap.py` (needs `sketch.jpg` and the screenshots). |
| `screenshots/REF02_…scan.webp`, `REF03_…board_photo.webp`, `REF04_terrain_model_display_case.webp` | Your references: the sketch-map scan, a photo of the sketch-map board, and the museum's terrain model. |

### How the sketch map was placed
The sketch map is a **perspective illustration, rotated about 180° from north-up**. On the sketch the sea is on the left and the road enters bottom-right. In reality the sea is **east/south-east** (Batu Maung bay with fish farms, see `SAT07`) and Jalan Muzium Perang climbs in from the **north-west**.

A 2-D similarity transform was fitted using five control points:

| Sketch feature | Matched to |
|---|---|
| Information & ticketing | B03 |
| Souvenir | B07 |
| Cafeteria | S5 |
| Path below ticketing | Gate O |
| #25 Canon firing bay | B17 gun pit |

| Result | Value |
|---|---|
| Rotation | −154° (the sketch is drawn looking roughly north, so south is at the top) |
| Scale | 0.39 m per sketch pixel, which puts the whole hill at about 350 m across, consistent with the stated ~20 acres |
| Residuals | 6–30 m. The sketch enlarges the plaza and compresses the outskirts. |

**Independent checks:**
- After the transform, the sketch's "TO WAR MUSEUM" access road falls on the real winding Jalan Muzium Perang (west).
- Its car parks fall on the real road loops (north-west).
- Its coast, jetty and pill boxes fall toward the real shoreline (east).
- The terrain model (`REF04`) also shows the building cluster on the hill-top ridge with the sea to one side.

### What the comparison tells you
**Sketch matches the survey:**

| Sketch item | Survey match |
|---|---|
| Information & ticketing, Office & R&D (#3), Souvenir | B03 / B07 at the plaza |
| Cafeteria | S5, the dark-roof building east of the plaza |
| Toilets | B08 |
| #25 Canon firing bay | **B17 gun emplacement**, the only relic confirmed by Photo Sphere |
| #29 Tunnel, #34 Guillotine, #4 Mortuary | Along and just south of the covered walkway (B09–B12) |
| #7 British other ranks 1 | The SW branch / **B15 blue barrack** |

**Not covered by Street View (sketch positions only, ±30 m):**
- **Barracks quarter:** British, Indian and Malay "other ranks" barracks #6, #7, #13–#22, cook houses #12 and #17, lock-up #19, intelligence room #11, infirmary #9 and officers' mess #10. On the real ground these fall **south-west of the plaza, beyond the blue barrack**, in the forest at about E −90…+20, N −60…−150.
- **Hill-top military core:** underground communication centre #8, underground water tank #23, observation post #24, anti-aircraft pit #30, armoury #35, General Yamashita gallow #32 and trench route #33. These fall **south of the plaza** at about E −20…+40, N −80…−140.
- **Seaward defences:** canon firing bay #27, canon #36, tunnels #26 and #29, pill box #37, well #28 and booby-trap zone #31. These fall **east, toward the sea**.
- **Shore features:** the coastal pill boxes, jetty / maritime museum and submarine landing bay are well **outside** the surveyed area, on the east/north-east shore.

For Blender, use the **B/S rows** as reliable placements. Use the **R/F rows** only as layout guides until on-site photos confirm them.

### Blender: import the CSV as empties
```python
import bpy, csv
path = "/Users/izardy/Desktop/blender/museum_survey/penang_war_museum_sitemap_points.csv"
col = bpy.data.collections.get("SitePoints") or bpy.data.collections.new("SitePoints")
if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
for r in csv.DictReader(open(path)):
    e = bpy.data.objects.new(f'{r["id"]}_{r["name"][:30]}', None)
    e.location = (float(r["model_x"]), float(r["model_y"]), 0.0)
    e.empty_display_type = 'CUBE' if r["type"] in ("surveyed", "satellite") else 'SPHERE'
    e.empty_display_size = 1.0 if r["type"] != "path" else 0.4
    if r["size_E_m"]:   # show footprint (note: model x = -E, model y = -N)
        e.scale = (float(r["size_E_m"]) / 2, float(r["size_N_m"]) / 2, 1)
        e.rotation_euler[2] = __import__("math").radians(float(r["rot_deg_ccw"] or 0))
    col.objects.link(e)
```
*(In the model frame both axes are flipped, so a rotation CCW in ENU stays CCW. The footprint boxes are approximate.)*

## 9. Built Blender models (Nov 2026)

Every structure in this survey now has a model. Each file holds **one top collection, marked as an asset**, with **root empties named
by survey ID**, placed at the surveyed model x/y. All files share origin O, so linking them needs no alignment.

| File (`~/Desktop/blender/`) | Contains | Basis |
|---|---|---|
| `site_structures/penang_war_museum_B01_B02_entrance_gate.blend` | B01–B02 gate (2013) | Street View, earlier work |
| `site_structures/penang_war_museum_B03_B04_B06_entrance_plaza.blend` | B03, B04, B06 plaza + Poly Haven vegetation and props | Street View, earlier work |
| `site_structures/penang_war_museum_B05_watchtower.blend` | B05 timber watchtower: 3 levels, steel stairs, gable roof | Photo Sphere 2016 |
| `site_structures/penang_war_museum_B07_B08_amenities.blend` | B07 café/souvenir (teal, translucent pergola, picnic tables, photo banner); B08 toilets (camouflage doors, banner) | Street View |
| `site_structures/penang_war_museum_B09_walkway.blend` | B09 covered walkway along the surveyed polyline (bays every 2.4 m, lanterns); B10 site-map board; B11 rubble wall and steps; B13 attap huts | Street View |
| `site_structures/penang_war_museum_R29_tunnel_entrance.blend` | **#29 entrance to the ammunition storage tunnel** (survey B12): barrel-vault portal, camouflage door, "29" plate, 2002 dedication plaque, dark corridor, interpretation board | Street View + Tye 2013 |
| `site_structures/penang_war_museum_B14_courtyard.blend` | B14 steel pergola with vine canopy, wooden fort model, fenced exhibit, stone wall | Street View |
| `site_structures/penang_war_museum_B15_B16_barrack_trail.blend` | B15 blue barrack (bamboo-screened windows, handrail walkway); B16 jungle trail, noose display, info pillar | Street View |
| `site_structures/penang_war_museum_B17_gun_emplacement.blend` | **B17 gun pit** (r 4.25 m, −1.1 m) with parapet, pivot, racer ring, 24 holdfast bolts, ammunition recesses with grilles, rear trench, ready magazine, terrace, steps, lookout hut, display shell | Photo Sphere 2017 |
| `site_structures/penang_war_museum_V_vegetation.blend` | **Poly Haven vegetation across the whole site (CC0):** 404 Island Tree 02 instances (~41 full-detail near visitor areas, ~363 far LOD that keeps ~30 % of leaf cards scaled ×1.45 with decimated wood), plus ~150 understory plants near the paths (Pachira, Shrub 04, Fern 02, Calathea, Anthurium). All seated on the terrain; they avoid every structure footprint, the walkway corridor, the gate/plaza and the approach road. Leaf alpha is boosted and far trees get crown volumes (`tools/foliage.py`), so the canopy reads full from the site-map cameras; the volumes fade out within 25 m of the camera and are hidden in Solid view, so up close a tree shows only its real leaves. Trees stand on the fitted ground (`tools/ground.py`). Rebuild with `tools/build_vegetation.py`. | Poly Haven + survey CSV |
| `site_structures/penang_war_museum_S_satellite_placeholders.blend` | S1–S6 massing placeholders | Satellite only |
| `site_structures/penang_war_museum_R_sketch_relics.blend` | R01–R37 and named sketch features as **approximate massing**: barracks, cook houses, pill boxes, tunnel portals, observation post, AA pit, gun bays, gallow, guillotine, trench, booby-trap stakes, well, water tanks, jetty, slipway, car parks. R36 Canon uses the Poly Haven `cannon_01`; R35 Armoury uses Poly Haven crates and ammo boxes. | Sketch map (±30 m) |
| `site_structures/penang_war_museum_PB1_pillbox_loaf_cupola.blend` | Rectangular "loaf" pillbox with round cupola, furnished interior. **Not placed on the site map; generic study.** | Penang sample photos |
| `site_structures/penang_war_museum_PB2_pillbox_octagonal_halfburied.blend` | Octagonal half-buried watch-post pillbox (Bumbong Lima type), furnished interior. **Not placed on the site map; generic study.** | Bumbong Lima type |
| `site_structures/penang_war_museum_PB3_pillbox_hexagonal_hill_ruin.blend` | **PB3 ruin, on the map as #1, #2 and #37** ("Remains of a pill box"): the hexagonal footing and floor survive; walls broken off at 0.3–1.25 m with rusted reinforcing bars; the roof slab fallen in three pieces (one inside); rubble and leaf litter; a low rubble-stone wall and a small steel lattice mast beside it (survey photos). Not enterable as a room, no furniture. | Survey photos of #37 / #1 / #2 |
| `site_structures/penang_war_museum_PB3_pillbox_hexagonal_hill.blend` | **PB3 as built (reference only, not on the map).** Hexagonal hill pillbox: 0.45 m walls, 2.0 m inside, five splayed embrasures with concrete hoods and steel shutters, doorway with an open olive-steel door behind a detached blast wall, stepped footing, chamfered roof slab with ventilator, gun ledges at 1.0 m, ammunition locker, stencilled post number. Stand-alone copy of `tools/pillboxes.py`; **generic type, not surveyed.** | Typical Malaya Command type |
| `site_structures/penang_war_museum_PB4_pillbox_round_coastal.blend` | **PB4, on the map as the four coastal pill boxes.** Small round beach pillbox sized from the restored Teluk Kumbar example (about 2.5 m wide inside, six to eight men on a ledge just under the roof): 3.6 m outside, 0.5 m walls, 1.9 m headroom, five hooded and shuttered loopholes (one wider Bren opening), a continuous ledge, roof slab with chamfered lip, stepped footing, curved blast wall at the doorway. **Generic type: the museum's own coastal pillboxes were not photographed.** | The Star, 24 May 2023 (Teluk Kumbar); Penang Travel Tips ("rounded pillboxes built by the British") |
| **`penang_war_museum_sitemap.blend`** | **Links all of the above** as collection instances, over georeferenced satellite ground. Includes `Cam_TopDown_NorthUp` (ortho) and `Cam_Oblique_FromNorthEast`. | — |

Renders: `sitemap3d_oblique.png`, `sitemap3d_topdown.png`.

**Rebuilding:** run `blender -b --factory-startup --python tools/build_structures.py -- <target>` with one of these targets:
`gun_emplacement | watchtower | bunker | amenities | walkway | courtyard | barrack_blue | satellite | sketch_relics`.
For `sketch_relics`, add the output folder and the baked Poly Haven folder as further arguments.
Then run `tools/assemble_sitemap.py -- <out.blend>`. The scripts refuse to overwrite existing files.

### Terrain elevation (added)
- **Data:** SRTM 30 m, from OpenTopoData with bilinear interpolation, on a 25 m grid covering about 800 × 580 m (`tools/terrain_srtm.json`).
- **Calibration:** SRTM is a surface model and reads the forest canopy, not the ground. I corrected it with **20 Street View camera altitudes**, the URL `NNa` value minus 2 m camera height. Residuals are spread by inverse-distance weighting over 60 m and fade to a −10 m canopy correction elsewhere. Near the coast the correction fades out so the shore stays at sea level. All 20 checkpoints now agree to within 0.8 m (`tools/terrain.py`).
- **Reference height:** z = 0 is the ground at the gate front, about **68.6 m ASL**. The sea lies at z ≈ −68.6.

| Location | Ground (m ASL) | z in model |
|---|---|---|
| Gate O | 68.6 | 0 |
| Entrance plaza | ≈ 70 | ≈ +1.3 |
| Walkway, highest point near B07/B08 | 71 | +2.4 |
| Walkway end / courtyard B14 | 63 | −6 |
| Blue barrack B15 | 74–75 | +6 |
| Gun emplacement B17 | ≈ 70 | ≈ +1.7 |
| Barracks quarter (sketch) | ≈ 73 | ≈ +4…+5 |

How the structures sit on the terrain:
- Every structure root now sits on the terrain, because `pwm_lib.root()` sets z from `terrain.z_model`.
- The walkway is draped vertex-by-vertex, so it slopes down its route.
- The site-map terrain (`PWM_Terrain_SRTM_SVcalibrated`, a 4 m grid) is flattened into pads under each footprint and along the walkway corridor.
- It is textured with both satellite views: the high-resolution view inside its coverage, the context view outside.
- `WarMuseumEntrance2` is lifted to the plaza height.
- Renders: `sitemap3d_terrain_oblique_NE.png`, `sitemap3d_terrain_from_sea_SE.png`, `sitemap3d_terrain_topdown.png`.

**Limitations:**
- Terrain accuracy is about ±1 m along the Street View paths and about ±3–6 m elsewhere (SRTM resolution plus canopy uncertainty). The real hill likely has steeper local banks than a 30 m model shows.
- Materials are procedural, so no textures are needed. Entrance 2 uses packed Poly Haven textures.
- R and F models are placeholders until the site is photographed.

### Enterable buildings and ground fit (27 Nov 2026)
Two flaws were reported in the site map: some building bases floated above the ground, and several buildings could not be
entered. Both are fixed, and five automatic checks guard them (`tools/check_sitemap.py`).

**Why bases floated:** each model sits at the terrain height of one point (its root), but the terrain was only flattened
under the CSV footprint size, which is smaller than most real models. On a slope the downhill side hung in the air: the
café by 1.9 m, the blue barrack by 1.7 m. Overlapping approximate positions made it worse. Before the fix, 24 of 62
structures floated by more than 15 cm.

**What changed in the ground:**
- `tools/ground_pads.py` measures every model's real outline. `tools/ground.py` levels the terrain under each outline + 3 m
  at the model's floor height (higher floor wins where two meet) and blends back to the slope over 6 m. Doorway approaches
  are kept level.
- The terrain grid is now 2 m (was 4 m).
- The terrain is cut out under every ground floor and both pits: B17 gun pit and #30 AA pit.
- Trees are seated on the same fitted ground.
- The watchtower (B05) now stands at plaza level (+1.16 m) instead of the slope below.
- The jungle trail (B16) and the S1 clearing follow the natural slope.

**Enterable buildings** (hollow shells with real openings, floors and simple fittings, instead of solid boxes with painted doors):

| Structure | Now |
|---|---|
| B07 café / souvenir | door (open), serving window, side windows; counter, shelves, display tables |
| B08 toilets | two doorways (open camouflage doors), high louvre openings, partition, cubicles, basins |
| B15 blue barrack | raised timber floor, door, 4 front + 3 rear window openings (bamboo screens kept), bunks, table |
| B03 ticket office (plaza file) | real doorway with open door, 3 rooms with inner doorways, counter, desk, shelves |
| Gate left pier (gate file) | guard room with a doorway onto the passage and a road-side window |
| #29 tunnel entrance | open camouflage door into a hollow barrel vault: cream walls, timber beams, benches, log stools, framed pictures, bulbs, "ESCAPE ROUTE TO TOP" sign |
| Colonnade barracks / cook houses / quarters (R03, R06, R09–R18, R20–R22) | rooms behind the verandah with door and window openings, inner doorways; the 2-storey Indian quarters have an enterable upper floor via the external stair |
| Tunnel portals (R08, R23, R26, generator/torture room) | open arch into a short walk-in tunnel (dark beyond: not surveyed) under an earth cover |
| Pillboxes (four coastal: PB4) | hollow drum, doorway behind a blast wall, splayed loopholes, gun ledge. R01, R02, R37 are ruins (PB3 remains): walk-in, open to the sky |
| Armoury (R35) | hollow vault, doorway, rifle racks |
| Observation post (R24) | doorway, ladder to an upper floor with real view slits |
| S2–S6, R04, R19 placeholders | hollow with doorway (open door) and window openings |

**Position adjustments (all within the stated accuracy):**
- **#29 tunnel entrance:** its vault straddled the covered walkway and its retaining wall. It now opens off the walkway
  through the hill-side retaining wall: wall opened, floor level with the walkway deck.
- **B07 café:** moved 2.5 m north; at the CSV point it intersected the toilet block (±4 m survey).
- **Walkway (B09) start:** trimmed 1.5 m so it begins at the toilet-block wall (its first vertex was inside the block).
- **S5b grey annex:** placed beside the hall instead of 4 m inside it.
- **Sketch-map placeholders (±30 m):** 18 overlapping ones spaced apart by `tools/separate_relics.py`, median 2.5 m,
  largest R03 at 11.2 m. Offsets are in `tools/relic_offsets.json`.
- The CSV still holds the fitted/surveyed positions. The builders apply these adjustments.

**Checks after the fix** (`check_sitemap.py`):

| Check | Result |
|---|---|
| Floating > 15 cm | 0 of 68 structures |
| Terrain through floors | 0 of 42 |
| Blocked doorways | 0 of 21 |
| Blocked fronts | 0 of 19 |
| Other geometry inside rooms | 0 of 46 |

Eye-level renders are in `renders/enterable/`.

**Still approximate:**
- Interior layouts are plausible rather than surveyed (no interior photos or measurements except the #29 chamber description).
- Where two models at different levels meet, the lower one has a plain earth step rather than a modelled retaining wall.

### Interior furnishings (27 Nov 2026)
**Overview:**
- **File:** `site_structures/penang_war_museum_I_interiors.blend`, collection `PWM_I_Interiors`, linked into the site map.
- **Script:** `tools/build_interiors.py`.
- **Count:** 879 props in 43 rooms.
- **Labelling:** every prop has a custom property `source`. `survey` means the item is named in this document (12 props).
  `typical` means a period-appropriate assumption with no photo (867 props). Keep that distinction when presenting the twin.

**Props:**
- **26 Poly Haven models (CC0, 1k):** baked to plain meshes in `assets_baked/PH_interior_props.blend` by `tools/bake_props.py`.
  - The Wooden Chair 01 source mesh is 2.27 m tall, so a procedural camp chair replaces it.
  - The suitcase file holds two variants; one is used.
- **Older baked props:** crates, ammunition boxes, jerrycan, binoculars.
- **Procedural items:** soldier mannequin, flags (Malaysian, US, British), AC unit, net curtain, log pile, wall map, artillery
  shells, mortuary slab with sheet, COUNTER and AMMUNITION HOIST signs.

| Room | Survey items (`source = survey`) | Typical items (assumed) |
|---|---|---|
| B03 ticket office | Malaysian and US flags, wall AC unit, soldier mannequin in jungle uniform, COUNTER sign (section 3, B03) | office desk, chair, cabinet, wall clock |
| B07 café / souvenir | (book rack and pennants already modelled) | shelves, basket, suitcase, binoculars, ammunition box, jerrycan |
| B15 blue barrack | — | kit boxes at the bunks, oil lamp, rifle |
| #29 ammunition chamber | AMMUNITION HOIST sign (section 10) | ammunition boxes, artillery shells |
| #5 open theatre (teal shed) | large earthen jars (section 10) | — |
| #12 / #17 cook houses | net-curtained doorway, logs (G008) | barrel stove, enamel pots, ceramic jars, basket, table |
| #6, #13–#16, #18, #20–#22 barracks (both storeys of #13–#16) | — | iron bedsteads with a kit box at each foot, rifle, oil lamp, jerrycan |
| #3 office, #11 intelligence room | — | metal desk, chair, clipboard, binder, cabinet, shelves, wall map, clock; radio transceiver in #11 |
| #9 infirmary | — | bedsteads, medical box, cabinet |
| #10 officers' quarters and dining | — | dining table, 4 chairs, cabinets, clock, oil lamp |
| #4 mortuary | — | two concrete slabs with white sheets (no figures), medical box |
| #19 lock-up | — | stool, bucket |
| #35 armoury (and coastal armoury) | — | rifles lying on both racks, crate, ammunition boxes |
| Coastal pillboxes | — | rifle on the gun ledge, two ammunition boxes, stool (#1, #2, #37 are ruins: rubble and leaf litter only) |
| #24 observation post | — | binoculars and stool on the upper floor, ammunition box below |
| #8 communication centre tunnel | — | table, radio transceiver, stool, oil lamp |
| #23 / #26 tunnels, generator / torture room | — | crate, or barrel and toolbox, oil lamp |
| S2 / S5 halls (exhibition) | — | mannequin, British flag, display tables with shells, ammunition box, binoculars, framed photos, rifle |
| S5b / S6 (stores) | — | steel shelves, barrels, crate, jerrycan, toolbox |
| S3 / S4 huts, gate guard room | — | stool, basket / oil lamp |

**Fuller rooms (28 Nov 2026):** a second pass (`fill()` in `build_interiors.py`) runs on every room of 18 m² or more:
- ceiling lamps along the centre line, hung below the measured ceiling;
- notice boards on the end walls and framed pictures on the back wall, placed only where a ray finds solid wall
  behind them (never over a window opening);
- furniture by room type:
  - barracks and infirmary: a second bed row along the front wall, leaving a central aisle, plus mess tables where they fit;
  - cook houses: prep tables with pots, rice sacks, water jars and shelves;
  - offices: a map table with chairs;
  - exhibition halls: extra display tables, a second mannequin and crates;
  - stores: stacked crates.

**Ticket office roof gap closed (28 Nov 2026):** the walls stopped at 2.8 m under a mono-pitch roof (2.85–3.75 m), leaving
a strip of daylight up to 0.88 m. `tools/patch_entrances.py` (second, guarded patch) now extends all four walls up to the
roof slope.

**How the props are placed:** each prop is placed with a collision test against the building's walls, partitions and
fittings and against the other props. A 1.0 × 1.4 m entry zone inside every door and portal is never furnished.
`check_sitemap.py` check 6 confirms that no doorway is blocked: 0 of 21.

**Still assumed:**
- Only the 12 survey items are evidence; every other layout and object is an assumption.
- Interior photos from a site visit should replace the `typical` sets room by room. Change a recipe in
  `build_interiors.py` and rebuild that one file.

### Full building review (28 Nov 2026)
**How:**
- **Automated:** `tools/check_sitemap.py` has 8 checks, adding *roofs* (from every room, straight up hits its own roof) and
  *wall gaps* (no daylight between wall tops and roof).
- **Visual:** `tools/review_buildings.py` rendered every structure from the front three-quarter and the back three-quarter,
  plus one view inside every room. That's 181 labelled views on 16 contact sheets in `renders/review/`.
- **Re-check:** each fixed building was re-rendered (`renders/review_fixed/`).

**Flaws found and fixed:**

| Flaw | Where | Fix |
|---|---|---|
| Square holes in the terrain at the corners | pillboxes (R01, R02, R37, coastal; octagonal at the time) | terrain cut follows the floor's real outline, not its bounding box (`ground_pads.py`) |
| No doorway | R24 observation post | `pwm_lib._wall_run` now handles openings stacked at the same wall position (door + view slit) |
| Concrete tank slab through the walk-in tunnel | R23 underground water tank | slab moved behind the tunnel, at ground level |
| Earth cover open at the back, gap to the mound, crack beside the tunnel | tunnel portals R08, R23, R26, generator / torture room; R29 | cover hugs the tunnel and has a closed back end |
| Open back gable | R05 teal shed | back gable wall added |
| No railing on the upper verandah | two-storey quarters #13–#16 | steel railing, open at the stair end |
| Modern red hazard drums | generator room, torture chamber, stores S5b / S6 | removed (jerrycans, crates) |
| Guard room open to the sky | gate left pier | roof slab (`patch_entrances.py`, third guarded patch) |
| Grass clearing half-buried with ragged edges | S1 parade ground | draped on the final terrain mesh (0.5 m grid, higher triangle split) |
| Daylight above the walls | B03 ticket office | walls extended to the roof (earlier the same day) |

**After the fixes:**
- All 8 checks pass: 0 of 68 floating, 0 of 42 floors, 0 of 21 doorways, 0 of 19 fronts, 0 of 46 rooms with intrusions,
  0 of 21 door paths, 0 of 45 rooms open to the sky, 0 of 30 rooms with wall gaps.
- The relic spacing was re-run after the R23 change and is stable.

**Not flaws in the models:** the blue patches in the isolated exterior views are terrain cut-outs under other buildings'
floors, which those views hide. Some interior tiles look grey or blocked only because the review camera landed in a wall;
small and round rooms are now shot from the centre.

### Tunnel experience (28 Nov 2026)
`site_structures/penang_war_museum_R29_tunnel_entrance.blend` is now a walkable tunnel system under the hill. It was laid out
from the section 10 descriptions. The only measured figure is the 1.2 × 2.2 m passage; every length and position is an
estimate.

| Part | What you can do / see | Survey basis |
|---|---|---|
| Facade on the walkway | open camouflage door, "29" plate, AMMUNITION STORAGE sign, dedication plaque | photos (section 10) |
| Entrance passage | 1.2 × 2.2 m, about 9.8 m straight into the hill; ceiling bulbs on a cable; AMMUNITION LOCKER recess and sign | "a straight concrete tunnel about 1.2 m wide and 2.2 m high, lit by bulbs" |
| Ammunition chamber (gallery) | barrel vault with cream walls, timber beams, benches, log stools, framed pictures, ammunition boxes, shells | chamber description |
| Escape route | opening at waist height in the chamber's back wall → 7 m crawl passage (0.9 × 0.9 m) → vertical ladder shaft to a concrete collar on the hillside; yellow ESCAPE ROUTE TO TOP, "7 meters crawl, 9 meters climb", YOU CAN DO IT, PERHATIAN notice (29 Nov 2026, from the tour project's sign photo; replaces the earlier stair and rock cutting) | sign photo `reference_virtualtourism/photos/escape-route/` |
| Ammunition hoist | opening in the chamber's back wall → inclined chute (35°, about 5 m) with timber guide rails rising to a grilled concrete mouth in the hillside; AMMUNITION HOIST sign | "ammunition hoist" |
| Shaft from the old hill road | vertical shaft from the passage roof to a concrete collar on the hillside, with ladder rungs, a steel mesh-panel enclosure, an arched steel frame with winch and a cable down into the passage, and a white lattice MERBAHAYA gate | "shaft going down to the ammunition chamber" and "ammunition shaft entrance" |

**Other tunnel portals (#8 command centre, #23 water tank, #26 tunnel, generator / torture room):** behind each short
tunnel there's now a 4 m bulb-lit corridor ending at a locked steel grille gate, with darkness beyond. What lies further
in was never surveyed, and the gate says so honestly.

**Terrain:** the hill is kept at least 0.5 m above every underground part. At the facade, the step from walkway level
up to the hillside is hidden inside the facade wall, and the terrain is cut open through the doorway, the shaft mouths
and the rock cutting.

**Checks:** a ninth check now confirms that no door or portal opening has terrain inside it. All 9 checks pass.

**Walk-through renders:** `renders/tunnel_walkthrough/` (12 views).

**Final visual pass (28 Nov 2026):** every structure re-rendered from four sides plus two views per room (374 tiles,
`renders/final_review/`). Fixed: smooth arched end walls on the armouries, the #29 chamber and the earth covers; earth no
longer pokes in behind the portal grilles (pure darkness beyond the gate); floors now run through every doorway (no gap
under the doors underground); open timber rifle racks in the armouries; painted ceilings in S2, S5, S5b and S6. A tenth
check confirms that every stair run is walkable. All 10 checks pass. Re-renders of the fixed buildings:
`renders/final_review_fixed/`.

**Entrance ground fix (28 Nov 2026):** the gate was modelled on flat ground and the plaza behind it is 1.16 m higher, so
the ground fitting buried the gate's passage posts, kerbs and driveway, and the plaza's garden lamps sank. Now:
- the drive climbs as a ramp from just inside the gate to the plaza, with the passage posts and roof following it;
- the plaza lamps (wall-bracket lanterns that had no post) now stand on cast-iron posts, and the gate lamps sit on top of the kerb;
- the ground is fitted with "a model's own footprint wins" and distance-blended slopes between neighbours;
- the café stands one step above the plaza it opens onto;
- the annex is at its hall's level;
- small buildings have foundation skirts;
- the gun and AA pits are open again (an old bug had filled them).

**Posts and pillars across the site:** a scan of every slender upright part (635) found three real problems:
- the covered walkway deck was under the ground in places (draped only at its segment corners, and covered by the #29
  and toilet-block aprons), so its post plinths and the uniform mannequins stood in the grass;
- the #29 hill-shaft safety enclosure was level on a slope (posts floating or buried);
- the gate lamps had their bases inside the kerb.

All are fixed, and check 12 now covers this. **Interior props:** a scan of all 770 props found 25 sitting wrong:
- items on tables hovering a few cm above the real table tops;
- binoculars sunk inside ammunition boxes;
- two picture frames overlapping;
- the armoury rifles floating after the racks were opened up;
- the COUNTER sign hanging in mid-air.

Props are now settled onto the real surface under them, rifles stand upright in the rack slots, and the sign stands on
the counter. Check 13 covers this. A wall scan found the bed beside each barrack partition reaching 4 cm into it (27 beds) and the R24 observation-post
binoculars set into the upper floor slab. Props now slide out of any wall they touch, and check 14 covers this. A new check 11 confirms that no post, lamp, sign or board is buried. All 14 checks pass. Before and after renders are in
`renders/entrance_ground_fix/` and `renders/walkway_ground_fix/`.

**Furniture pass (29 Nov 2026):** three more scans of every room.
- **Floating:** 16 props hung in the air.
  - Souvenirs in the café (it had no table at all) and on the S2/S5 display tables (the tables had moved, the items had not).
  - Cook-house pots and baskets, oil lamps half off their tables.
  - The pillbox rifles: the gun ledge was 0.5 m long, too short for a 1.1 m rifle. The ledges are now 1.2 m in all seven pillboxes (`tools/patch_gun_shelves.py`).

  Items now stand on the table actually placed, and a raised item must rest on something with 60 % of its base.
- **Overlapping:** two office flags passed through each other (a box test can't see identical items side by side), and the store-room crate stacks were set too close. Props are now also tested mesh against mesh.
- **Blocking windows:** nine map and notice boards hung over windows (R11's covered its window completely), and a cabinet, a mannequin and a flag stood in front of others. Wall items now need solid wall behind their whole back, and tall furniture may not stand in front of a window. Beds just above a barrack sill and rifles on a loophole ledge are allowed.

Checks 13 (stricter: any height, overhangs), 15 (furniture overlap) and 16 (windows, 144 found geometrically) cover
this. All 16 checks pass with 766 props. One S5 picture frame was dropped: the hall has no window-free wall left for it.

**Pillbox types on the map (29 Nov 2026):** the site's pillboxes were one plain octagon. They now come from
`tools/pillboxes.py` (stand-alone copies in `site_structures/`). No photo of the museum's own coastal pillboxes was
available, so the choices follow the survey photos and published Penang examples:
- **#1, #2, #37: PB3 ruin.** The museum labels them "Remains of a pill box" and the photos show a ruined base beside a rubble-stone wall and a small lattice mast. The ruin keeps the hexagonal footing; the walls are broken off at 0.3–1.25 m with rusted bars, the roof slab lies in pieces, and rubble and leaf litter cover the floor. The intact PB3 (splayed embrasures, blast wall, steel door, gun ledges, locker, ventilator) is kept as a reference model of the type as built.
- **Four coastal: PB4, a small round pillbox.** British coastal pillboxes on Penang's south coast are described as rounded, and the restored Teluk Kumbar example is about 2.5 m wide inside, holding six to eight men on a ledge just under the roof (The Star, 24 May 2023). PB4 is 3.6 m outside with 1.9 m headroom, five loopholes, a continuous ledge and a curved blast wall.

Gun ledges sit 0.2 m below the loophole sills so a rifle on them does not cover the opening (check 16). The three
repeated coastal pillboxes (`.001`–`.003`) had been missed by name matching: no terrain cut, door approach or furniture.
They now have all three. All 16 checks pass, 773 props. **Still generic:** the real wall heights of the ruins and
the real shape of the coastal pillboxes need a site visit.

**Still needed from a site visit:** the real tunnel length and any turns, the chamber's size, where the escape stair,
hoist and hill-road shaft really surface, and what lies behind the other portals.

## 10. Relic catalogue: photo-confirmed details (added during the audit)

### Sources for this section
- **[Penang Travel Tips: Penang War Museum](https://www.penang-traveltips.com/penang-war-museum.htm)**, Timothy Tye. It has about 25 captioned photos of every relic from his visit on 26 Oct 2013. The photos are marked "please get my permission before using", so **they are not copied here**. Open the page for the images; the details below are what they show. The museum's own numbering of each relic was unchanged from 2002 to 2013 and matches the sketch map.
- **Google Maps visitor photos** (2019–2026), saved as low-resolution screen captures in `screenshots/gallery/` for **internal modelling reference only**. Credits are in the gallery index below.

### Corrections to earlier assumptions
| Earlier label | Corrected |
|---|---|
| B12 "vaulted bunker / ammunition store" | **#29 Tunnel, the entrance to the ammunition storage tunnel**, at the sharp bend of the covered walkway. In 2002 its portal was painted **terracotta red** with a **green steel door**, a "29" number plate and a dedication plaque (opened 14 Oct 2002). By 2013 it was grey concrete with a camouflage door. |
| B14 "wooden fort model" | **Replica of the abandoned Senior British Army Residence**, a 3-storey miniature |
| R05 Open-air theatre modelled as stepped seating (**fixed**) | It is a **teal-painted open shed with a gable roof** and a vintage motorcycle mounted on the gable wall. Inside are displays: large earthen jars, a wooden bed, and a "A LIFE FOR EVERY SLEEPER" board. **Rebuilt as a shed.** |
| B17 "gun emplacement" | The museum calls it **"The Penang Battery"**. The 2026 photo (G001) shows a **steel ring railing around the pivot**, **blue gas cylinders and display props** on the parapet, and a **lean-to roofed shed** on the terrace. |

### Newly confirmed relics (from the photos; positions still from the sketch map)
| Sketch # | Relic | What the photos show (modelling detail) |
|---|---|---|
| 36 (plaza) | **6-inch BL gun replica** ("Canon") | Long black barrel, about 7 m, on a box pedestal stencilled "AMMUNITION", on a circular concrete pad. It sits under **camouflage netting with leaf-shaped scrim** strung between trees. Red **clay-tile-roofed buildings** stand behind it. Sources call it "the 6-inch breech-loading gun originally installed in that spot in 1941". |
| 29 (interior) | **Ammunition storage chamber, now an interpretation gallery** | A straight concrete **tunnel about 1.2 m wide and 2.2 m high**, lit by bulbs, leads from the walkway bend. The chamber has cream-painted walls, a dark timber-beamed ceiling, framed pictures, log-stump stools and timber benches. |
| 29 → stairs | **Escape route to the top** | A square opening in the chamber wall leads to a steep steel/timber ladder-stair in a narrow shaft, with a red sign: "ESCAPE ROUTE TO TOP". |
| 29 | **Ammunition hoist** | An inclined chute/shaft with timber guide rails rising to daylight, and an "AMMUNITION HOIST" sign. |
| — | **Steep steps going up** | A narrow concrete stair, about 1 m wide, cut through a **moss-covered rock cutting**, with **chequer-plate treads**, a black steel handrail and an inscription carved in the rock face. This is the escape route's surface exit. |
| 37 / 1 / 2 | **Remains of a pill box** | A ruined base beside a **rubble-stone wall** and path. Next to it is a **brick pedestal holding a yellow interpretation board** (the standard museum sign type), and a small steel lattice mast. |
| — | **Shaft going down to the ammunition chamber** (end of the old hill road) | A square vertical concrete shaft inside a **steel mesh-panel enclosure**, with a **winch drum and arched steel frame** at the top. |
| 25 / 27 | **Gun firing bay** | A raised circular gun pit with a parapet. In front is a lower apron with **recessed shell lockers** (dark openings), concrete steps, and a yellow board on the side wall. |
| — | **Ammunition shaft entrance** | A concrete portal with a **white steel lattice grille gate** marked **"MERBAHAYA"** (danger). Beside it is a recess labelled "AMMUNITION LOCKER" and a steel stair handrail. |
| 31 | **Booby trap zone** | A **tripod of poles with a hanging can/bell alarm**, a black hose line on the ground, and a brick-pedestal yellow board "No. 31 BOOBY TRAP ZONE". |
| 30 | **Anti-aircraft pit** | A **stepped circular pit**: three or four concentric concrete rings sunk about 1.5 m into the earth. A **twin-barrel AA gun replica** is mounted on a post (G005, 2024; Tye 2013). There's a timber frame overhead with an "ANTI AIRCRAFT" sign. |
| — | **Tapioca garden** | A planted plot with a blue "TAPIOCA GARDEN" sign and a laminated info sheet on stakes. |
| — | **Quarters for officers on duty** | A **low flat-roofed concrete block**, half sunk into the hill, with a row of window openings and deep reveals. A **sunken concrete-walled trench path** runs alongside it, with earth and plants on the roof. |
| 12 / 17 | **Cook house** | A **colonnaded concrete building**: square columns with **flared capitals and brackets**, a flat roof slab and a dark interior. G008 (2021) shows the same type, with a net-curtained doorway and logs. |
| 13–16 | **Staircase down to the Indian Army quarters** | A **two-storey concrete barrack with a deep columned verandah**, flared column heads and a long concrete stair with a black handrail descending beside it. |
| 11 | **Intelligence Officer's quarters** | A concrete building with a columned front, a blue door, a yellow board and graffiti on the walls. |
| 8 | **Doorway to the British Army underground command centre** | A concrete portal set into the hillside, with a **dark doorway**, a **steel-barred transom grille**, two small plaques, a yellow board and a blue sign. Bamboo grows around it. |
| — | **Exit** | A tall timber post-and-beam gateway with an "EXIT" lintel. Beside it are painted skeleton murals on a black board and a green steel handrail on steps. |
| — | **Banyan-root hut** (G004, 2024) | A timber hut **completely wrapped by banyan roots**, with a black "Welcome WAR MUSEUM" post sign on a concrete plinth. |
| — | **Ghost-banner courtyard** (G007, 2023) | A **brick-paved open courtyard** under large trees, with a painted "ghost" banner on a red frame, huts and a booth. |
| — | **Checkpoint gate** (G003, 2025) | Timber slat gate posts painted **red with "CHECK POINT"**, a Japanese-soldier statue on rocks, the "MALAYA Border Check Point" board and a "BACK TO MALAYA" sign. This updates B06. |
| — | **View east** | From the grounds you look across the bay with fish farms to the **Second Penang Bridge**. Include it as the backdrop or HDRI for the digital twin. |


### Model fixes applied (Nov 2026)
All ten fixes from the gap checklist are built. Renders are in `renders/`.

| # | Fix | File |
|---|---|---|
| 1 | B12 rebuilt as **#29 tunnel entrance** ("29" plate, 2002 dedication plaque, dark corridor). The old B12 file is replaced. | `site_structures/penang_war_museum_R29_tunnel_entrance.blend` |
| 2 | R05 open theatre is now a teal gable shed with a motorcycle on the gable, earthen jars and a display bed | `R_sketch_relics` |
| 3 | R30 AA pit: stepped concentric rings sunk about 1.5 m, twin AA gun on a post, timber frame, "ANTI AIRCRAFT" sign | `R_sketch_relics` |
| 4 | R36 is now a **6-inch BL gun replica** (7 m barrel, AMMUNITION pedestal) under sagging camouflage netting. It moved to **east of the plaza** (model −32, 24, ±15 m), following Tye's 2013 photo order. | `R_sketch_relics` |
| 5 | Barracks, cook houses, office, infirmary, mess and intelligence quarters are now **flat-roofed concrete colonnade buildings** with flared capitals. The Indian Army quarters (#13–16) are 2 storeys with an external stair; the cook houses have chimneys. | `R_sketch_relics` |
| 6 | Museum-standard **brick-pedestal yellow interpretation boards** at every sketch relic, plus B17, #29 and B14. Since 29 Nov 2026 each shows **"No. NN" and the structure's name** in black bold capitals (`board_lettering()`, names in `BOARD_NAMES` or the CSV); the B17 plate reads THE PENANG BATTERY and the B14 blue sign REPLICA OF ABANDONED SENIOR BRITISH ARMY RESIDENCE | several |
| 7 | B17 Penang Battery in its 2026 state: ring railing round the pivot, blue gas cylinders on display, terrace lean-to shed | `B17_gun_emplacement` |
| 8 | Kiosk upper roof darkened to timber shingle (plaza file backed up first) | `B03_B04_B06_entrance_plaza` |
| 9 | Walkway exhibits: hanging flags, uniform mannequins, notice boards; bamboo clumps and a gravel bed round the attap huts. Bamboo rebuilt 29 Nov 2026 (`bamboo_clumps()`): three clumps of about 20 jointed, tapering culms that lean out and arch over, leaf sprays on the upper half, a few dead culms and leaf litter; every culm and spray keeps 0.7 m clear of the walkway and huts (two clumps moved 4.5 and 7.5 m off the walkway deck, still beside the huts) | `B09_walkway` |
| 10 | B14 **Senior British Army Residence replica**: 3 storeys, central tower, windows, flag, chain fence, blue name sign | `B14_courtyard` |
| 11 | **War memorial "To Our Glorious Dead"** (29 Nov 2026, `tools/memorial.py`), from the tour project's photos: landscape black granite plaque 1.3 × 0.78 m with gold serif lettering exactly as photographed (the six conflicts with "– years", italic LEST WE FORGET, two engraved hibiscus, a worn blank strip), on a granite-chip block and a two-step platform with paving in front; 8 stainless ball-top posts in a U (front and sides, open at the back) with a hanging chain of interlocking links. Placed where the virtual tour places it (model −20.3, 87.6, between #34 and #05, back to the slope) | `R_sketch_relics` |

Sketch relics #7, #25 and #29 are no longer duplicated: they are the surveyed B15, B17 and B12/R29. The CSV `sketch_match` column records this.

**Fixes from the tour, 2 Dec 2026** (details in the gap checklist, section 3n): walkway exhibit boards stand rigid on legs instead of bending over the slope; the B03 ticket counter runs along the facade (P04) so the passage past it is open; the #30 AA pit's steps and floor face up again; the #5 jars are jar-shaped; B08 has potted snake plants, door plaques and no-entry discs on the leaves (P06); the B03 door has a half-round arch with a fanlight instead of a timber disc.

### Gallery index (`screenshots/gallery/`, internal reference only)
| File | Shows | Photo |
|---|---|---|
| G001_B17_gun_pit_2026-06_railing_display | Penang Battery (B17), current state | Google Maps, Fadhil Hashim, Jun 2026 |
| G002_video_still_2022_doorway_net_curtain_concrete_building | Colonnaded concrete building, net-curtain doorway | Google Maps video, mura 1967, May 2022 |
| G003_B06_checkpoint_gate_statue_2025-04 | Checkpoint gate and statue | Google Maps, Chan Yut Seng, Apr 2025 |
| G004_banyan_tree_hut_welcome_sign_2024-07 | Banyan-root hut | Google Maps, M.Hafies Abdullah, Jul 2024 |
| G005_stepped_circular_pit_AA_gun_2024-10 | #30 AA pit with gun | Google Maps, Edwan Nur Ikraam Idris, Oct 2024 |
| G006_B01_gate_2025-03_block_letters | Gate, 2025 | Google Maps, Dan Manners, Mar 2025 |
| G007_ghost_banner_courtyard_brick_paving_huts_2023-08 | Ghost-banner courtyard | Google Maps, Wang Miss, Aug 2023 |
| G008_barrack_colonnade_verandah_concrete_original_2021-11 | Original colonnaded barrack / cook house | Google Maps, Ibrahim Isa, Nov 2021 |
| G009_B09_walkway_interior_flags_uniform_displays_2019 | Walkway exhibits: flags and uniforms | Google Maps, Aug 2019 |

See **`penang_war_museum_digital_twin_gaps.md`** for the full checklist of what is still missing.

### Research from the VirtualTourism project (`reference_virtualtourism/`)
Copied from `~/Documents/virtualtourism` by `~/Desktop/blender/sync_with_virtualtourism.sh` (the tour is the master for this material):
- `photos/<area>/`: 22 Wikimedia Commons photos (LEE 003 and angys, CC BY 4.0 / CC BY-SA 4.0) plus user-supplied web photos (`ref-*`, reference only, licence unknown), each area with an `INFO.md` of facts and sources. The memorial wording and layout come from `memorial-zone/`.
- `NOTES.md`: photo credits, web research (WARMAP, MSN, thesmartlocal, blogs), building research.
- `sitemap/`: the museum visitor map notes, the reeaki "Fort Relics" layout, OSM context and an elevation grid.
- `video/`: six visitor vlogs (reference only, never redistribute) and `VIDEO_NOTES.md` with the signage read from them.
- `narration/`: the tour's hotspot stories.
Its findings are modelled by `tools/relic_details.py` (escape crawl and ladder, signs, cage, hatch, flags); see the gaps document, sections 3l and 3m.

## 11. Sources
- Google Maps Street View and Photo Spheres, Penang War Museum (accessed Nov 2026)
- [Bernama: Penang War Museum structures](https://www.bernama.com/en/region/news.php?id=2599074)
- [The Star: War museum that honours sacrifices](https://www.thestar.com.my/metro/metro-news/2026/09/12/war-museum-that-honours-sacrifices)
- [Time Out: Penang War Museum and WWII Relics](https://www.timeout.com/penang/museums/penang-war-museum-and-world-war-ii-relics)
- [TracesOfWar: Batu Maung Fort War Museum](https://www.tracesofwar.com/sights/8827/Batu-Maung-Fort-War-Museum-Batu-Maung.htm)
- [Lonely Planet: Penang War Museum](https://www.lonelyplanet.com/points-of-interest/penang-war-museum/1218798)
- [Penang Travel Tips: Penang War Museum (Timothy Tye, 2002/2013 photos)](https://www.penang-traveltips.com/penang-war-museum.htm)
- Google Maps place photos, Penang War Museum (contributors credited in the section 10 gallery index)
