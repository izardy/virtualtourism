# Penang War Museum: Digital Twin Audit and Gap Checklist

Audit of `museum_survey/` and the Blender models in `~/Desktop/blender`, Nov 2026.
The goal is a digital twin as close as possible to the real site. Legend: ✅ have · ⚠️ partial or approximate · ❌ missing.

## 1. Folder audit result
| Check | Result |
|---|---|
| Files referenced by `penang_war_museum_survey.md` | ✅ All present: 34 survey screenshots, 9 gallery captures, site maps (PNG and SVG), CSV, renders, tools |
| Out-of-date sections | ✅ Fixed: B05 was marked "not yet modelled"; B12 mislabelled (now #29 tunnel entrance); B14 model identified; S1–S5 heading now S1–S6; entrance-plaza "next steps" |
| Site map links after the 12:40 move/rename | ✅ All 11 linked models resolve. The scheduled run moved the files but didn't relink, so this was fixed by hand and the site map backed up first. |
| Model ↔ survey consistency | ⚠️ See section 3. Several models predate the new relic photos. |
| Plaza screenshots used for entrance 2 (Street View at 5.2812959, 100.2888158) | ❌ Not saved in the folder (captured before the survey existed). Re-capture if needed. |

## 2. Coverage by area
| Area / structure | Position | Exterior detail | Interior | Signage text | Status |
|---|---|---|---|---|---|
| Approach road, car parks, paintball zone | ⚠️ satellite | ⚠️ 2024 SV at gate only | — | ⚠️ | Road up the hill, VIP car park and paintball park not modelled |
| B01–B02 gate | ✅ ±3 m | ✅ 2013 + 2024/25 photos | ✅ passage | ⚠️ | **Model shows the 2013 look.** The current gate (2024/25) has block letters, flags and posters. Decide which era to model. |
| B03–B08 plaza, kiosk, watchtower, café, toilets | ✅ ±4–5 m | ✅ | ⚠️ enterable, layouts assumed (Nov 27) | ⚠️ posters are stand-ins | Checkpoint gate (G003) not modelled |
| B09 walkway (≈140 m) | ✅ ±3 m | ✅ | n/a | ⚠️ | **Exhibits along it (flags, uniform mannequins, notice boards, G009) not modelled** |
| #29 tunnel entrance (was "B12") | ✅ | ✅ | ⚠️ chamber modelled from the description (no dimensions); hoist and escape stair not modelled | ⚠️ | Enterable from the walkway (Nov 27) |
| B13 garden huts, bamboo | ⚠️ | ✅ (Tye 2013) | — | — | Bamboo clumps and gravel bed modelled (29 Nov 2026); clump size and positions approximate |
| B14 courtyard + Senior British Army Residence replica | ✅ | ✅ | — | ⚠️ | ✅ 3-storey replica modelled |
| B15 blue barrack, B16 trail | ✅ | ✅ | ❌ | ⚠️ | — |
| B17 Penang Battery | ✅ ±3 m | ✅ 2017 + 2026 | n/a | ⚠️ | ✅ 2026 state modelled |
| #36 6-inch BL gun replica + camouflage netting | ⚠️ ±15 m (east of plaza) | ✅ (Tye) | — | — | ✅ Modelled |
| #30 AA pit (stepped rings + twin AA gun) | ⚠️ sketch | ✅ (G005, Tye) | — | ✅ | ✅ Rebuilt as a stepped pit with twin gun |
| #25/#27 gun firing bay with shell lockers | ⚠️ sketch | ✅ (Tye) | — | — | Placeholder only |
| Ammunition shaft + winch, MERBAHAYA grille portal | ❌ position unknown | ✅ (Tye) | ❌ | ✅ | Not modelled |
| #8 underground command-centre doorway | ⚠️ sketch | ✅ | ❌ tunnel unknown | ⚠️ | Placeholder portal |
| #11 Intelligence Officer's quarters, officers-on-duty quarters | ⚠️ sketch | ✅ | ❌ | ⚠️ | Placeholder blocks |
| #12/#17 cook houses, #13–#16 Indian quarters, #18–#22 barracks | ⚠️ sketch | ⚠️ type only (colonnade, flared capitals, 2-storey) | ❌ | ❌ | ✅ Restyled as colonnade buildings (layout and dimensions still approximate) |
| #5 open theatre (actually a teal shed) | ⚠️ sketch | ✅ | ⚠️ displays | ⚠️ | ✅ Rebuilt as a teal shed |
| #31 booby-trap zone, tapioca garden, exit gate | ⚠️ sketch | ✅ | — | ✅ | Booby trap placeholder only; tapioca garden and exit missing |
| #32 Yamashita gallows, #34 guillotine, #4 mortuary | ⚠️ sketch | ❌ no photos | ❌ | ❌ | Generic placeholders |
| #23 water tank, #24 observation post, #33 trench, #35 armoury, #26 tunnel, #28 well, #37 pill box | ⚠️ sketch | ❌ (pill box ✅ ruin) | ❌ | ❌ | Generic placeholders |
| Coastal features (jetty, submarine landing bay, coastal pill boxes, maritime museum, generator room) | ⚠️ sketch ±30 m+ | ❌ | ❌ | ❌ | Outside the surveyed area; may be outside museum grounds today |
| Banyan-root hut, ghost-banner courtyard | ❌ position unknown | ✅ (G004, G007) | — | ⚠️ | Not modelled |

## 3. Model fixes already identified: ✅ ALL APPLIED Nov 2026 (see survey section 10, "Model fixes applied")
1. Rename B12 to **#29 Tunnel entrance**. Add the terracotta 2002 variant or the grey 2013+ variant, a "29" plate and a dedication plaque.
2. Rebuild **R05 open theatre** as a teal gable shed with a motorcycle and displays.
3. Rebuild **R30 AA pit** as a stepped circular pit with a twin AA gun on a post and a timber frame with sign.
4. Replace the **R36 Canon** placeholder with a **6-inch BL gun replica** (about 7 m barrel, AMMUNITION box pedestal) under camouflage netting. It probably stands near the plaza, so its position needs checking.
5. Restyle **barracks, cook houses and quarters** as **flat-roofed concrete with square columns, flared capitals and deep verandahs**. Make the Indian quarters two storeys with an external stair.
6. Add museum-standard **brick-pedestal yellow interpretation boards** at every relic.
7. Update **B17** to the 2026 state: ring railing, display props, terrace lean-to.
8. Kiosk upper roof: dark timber shingle.
9. Add walkway exhibits (flags, mannequins, boards), bamboo clumps and gravel beds.
10. Add the **Senior British Army Residence** replica façade (3 storeys, central tower).

## 3b. Site-map fixes (27 Nov 2026): floating bases and enterable buildings ✅
- Floating bases: the terrain is fitted to every model's real outline (`tools/ground_pads.py`, `tools/ground.py`).
  24 → 0 structures float.
- Enterable buildings: all buildings are hollow, with real doors and windows, floors and fittings. See survey section 9,
  "Enterable buildings and ground fit".
- Overlaps resolved within the stated accuracy: #29 snapped into the walkway wall, café moved 2.5 m, walkway start
  trimmed, 18 sketch placeholders spaced apart.
- `tools/check_sitemap.py` runs five automatic checks. All pass.
- Still needed from a site visit: real interior layouts and dimensions, and where the retaining walls between
  levels actually are.

## 3c. Interior furnishings (27 Nov 2026) ⚠️
- 879 props in 43 rooms (`site_structures/penang_war_museum_I_interiors.blend`).
- Only 12 are survey-confirmed (`source = survey`): the ticket-office flags, AC unit, mannequin and COUNTER sign, the
  AMMUNITION HOIST sign, the earthen jars, and the cook-house net curtain and logs.
- The rest are typical 1940s fort furnishings (`source = typical`).
- **Needed from a site visit:** photos of every room's actual contents, so each `typical` recipe can be replaced by what
  is really displayed.

## 3d. Full building review (28 Nov 2026) ✅
- Every structure was checked outside and inside: 8 automated checks, plus 181 rendered views reviewed by eye.
- 10 flaws were fixed (survey section 9, "Full building review"). All checks pass.

## 3e. Tunnel experience (28 Nov 2026) ⚠️
- The #29 tunnel system is walkable: passage, chamber, escape shaft with rock cutting, hoist chute and hill-road shaft.
- The other portals have corridors ending at locked grilles.
- The layout is estimated from the descriptions; only the 1.2 × 2.2 m passage section is measured.
- **Needed from a site visit:** tunnel lengths and turns, chamber size, the surface exits' positions, and what lies
  behind the other portals.

## 3f. Final full pass (28 Nov 2026) ✅
- Every structure rendered from four sides plus two views per room: 374 tiles in `renders/final_review/`.
- Five flaws fixed: stepped arched end walls, earth behind the tunnel grilles, gaps under doorways, solid rifle racks, roof tiles used as ceilings. Re-renders are in `renders/final_review_fixed/`.
- Check 10 (stairs walkable) added. All 10 checks pass.
- Left as is: B14's courtyard sits in a cut with a bare earth bank on the uphill side. A retaining wall needs a photo of the real edge.
- **Entrance ground fix:** the gate drive is now a ramp up to the plaza, buried posts and lamps are fixed, and the gun/AA pits are open again. Check 11 (nothing buried) and check 12 (every post/pillar foot meets what's under it) added; the walkway deck, the #29 hill-shaft enclosure and the gate lamps were fixed, plus check 13 (interior props rest on real surfaces) and check 14 (no prop reaches into a wall); all 14 pass. **Needed from a site visit:** the real drive gradient and where the plaza level starts. Also the step between the plaza's back bed and the toilet block (1.1 m), which is graded in the model and may really be a retaining wall.

## 3g. Furniture pass (29 Nov 2026) ✅
- **Floating props:** 16 fixed: café and exhibit souvenirs, cook-house pots and baskets, oil lamps, pillbox rifles. Pillbox gun ledges lengthened to 1.2 m. Check 13 made stricter.
- **Overlapping furniture:** the office flags and the store crate stacks fixed. Check 15 added.
- **Furniture at windows:** nine hung boards moved off windows; a cabinet, a mannequin and a flag moved away from windows. Check 16 added (144 windows).
- All 16 checks pass, 766 props. **Needed from a site visit:** where the real notice boards, maps and display cases hang and stand in each room. The current layout is typical, not surveyed.

## 3h. Pillbox types (29 Nov 2026) ⚠️
- #1, #2, #37 are now **ruins of the PB3 hexagonal hill pillbox** (the museum's "Remains of a pill box"): broken walls with rusted bars, the roof fallen in pieces, rubble, a rubble-stone wall and a small lattice mast. The intact PB3 is kept as a stand-alone reference.
- The four coastal pillboxes are **PB4, a small round type** sized from the restored Teluk Kumbar pillbox (about 2.5 m inside, 6–8 men on a ledge). They now also get a terrain cut, a door approach and furniture (three were missed by name matching).
- All 16 checks pass, 773 props. **Needed from a site visit:** the real wall heights and layout of the three ruins, and a photo of the coastal pillboxes to confirm their shape.

## 3i. Trees and bamboo up close (29 Nov 2026) ✅
- Far-LOD trees: the dark crown volumes that keep crowns full from a distance showed as green balloons up close. They now fade out within 25 m of the camera and are hidden in Solid view.
- B13 bamboo: the 42 plain rods are replaced by real clumps: jointed, tapering culms arching over, leaf sprays, dead culms, leaf litter. One clump stood on the walkway and grew through its deck, posts and roof (the old rods did too); clumps now move to the nearest clear spot by the huts, and no culm or leaf spray comes within 0.7 m of a structure. All 16 checks still pass. **Needed from a site visit:** the real size and position of the bamboo clumps round the attap huts.

## 4. What only an on-site visit can provide (biggest remaining gaps)
| Need | Why | How (suggested) |
|---|---|---|
| **GPS point at every numbered relic (1–37)** | Sketch-map positions are only ±30 m | Phone GPS or RTK at each yellow board. Photograph the board (it shows the number). |
| **Measured dimensions** of the key structures | Current sizes are visual estimates ±15–25 % | Laser distance meter: widths, heights, wall thickness, door sizes |
| **Drone photogrammetry / LiDAR scan** of the grounds | True terrain (SRTM is ±3–6 m, misses banks and cuttings), exact footprints, roof shapes | A drone flight (needs museum permission) processed into a mesh and orthophoto. iPhone LiDAR for the tunnels. |
| **Tunnel and chamber interiors** (#29, #8 command centre, ammunition shaft) | No dimensions or layout | Walk with a 360 camera; tape-measure the cross-sections; sketch the plan |
| **Photos of unphotographed relics** (#4 mortuary, #6–#7, #9–#10, #18–#24, #26, #28, #32–#35, coastal features) | No visual reference at all | 4 sides + details + signage at each |
| **Texture photos** (concrete, brick, timber, camo paint, rubble walls, signage) | Procedural materials are approximations | Straight-on, evenly lit, with a colour chart |
| **Vegetation map** (big trees, banyans, bamboo, palms) | Trees define the look. ⚠️ The whole site now has Poly Haven trees (`V_vegetation.blend`), but they're placed procedurally and are all one species (Island Tree 02), so real positions and species are still unknown | Mark the large trees on the site map; photograph species |
| **Signage text** (yellow boards, posters, notices) | Readable signs add realism | Photograph every board |
| **Night-tour lighting** (museum open 7–11 pm) | If the twin should support night visits | Night photos of the lighting positions |
| **Ambient audio** | For an immersive experience | Field recording: jungle, birds, sea |
| **Current state** | Most coverage is 2013–2019; the 2024–26 photos show changes (gate, B17) | Fresh photos of everything |

## 5. Decisions needed from you
- **Era:** model the site as in **2013** (most of the Street View coverage), as **today (2024–26)**, or both as switchable variants?
- **Extent:** museum grounds only, or include the approach road, paintball zone and coastal relics?
- **Interior depth:** model the tunnels and chamber interiors without measurements (approximate), or wait for a site visit?
