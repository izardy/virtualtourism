# Requirements: Blender Asset Pipeline and Model Loading

## Introduction
3D environments are modelled in Blender, exported as glTF binary (`.glb`) and loaded by the web viewer. Assets must stay light enough to load fast on mobile phones.

## Requirements

### Requirement 1: Supported formats
#### Acceptance Criteria
1. The viewer SHALL load `.glb` and `.gltf` files exported from Blender.
2. The loader SHALL support Draco or meshopt compressed geometry and KTX2/WebP compressed textures when present.

### Requirement 2: Content types
#### Acceptance Criteria
1. The pipeline SHALL support terrain, buildings, museum interiors, historical objects and lighting environments.
2. Lighting SHALL be baked into textures or lightmaps where possible, and the viewer SHALL add fallback ambient/hemisphere lights for unlit scenes.

### Requirement 3: Optimization budgets
#### Acceptance Criteria
1. Each destination model SHOULD be under 40 MB (hard cap 50 MB) and under about 1.1M triangles drawn per view (scene total about 2.1M with distance-culled trees; raised from 15 MB and 150k on 2026-11-25 at the user's request for more realism).
2. Textures SHOULD be at most 2048 px (1024 px for props), with a limited number of materials (target under 30).
3. Models SHOULD use meshes merged by material and instances for repeated objects.

### Requirement 4: Scene conventions
#### Acceptance Criteria
1. Models SHALL use meters, Y-up (glTF default) with the origin at the visitor start position on the ground.
2. Walkable surfaces SHALL be named with the prefix `floor_` or `ground_` so teleport raycasts can target them.
3. An optional empty named `spawn` SHALL define the starting position and orientation.
4. Hotspot coordinates in the database SHALL be in the same coordinate space as the exported model.

### Requirement 5: Loading experience
#### Acceptance Criteria
1. The viewer SHALL show loading progress while the model downloads.
2. The server SHALL serve GLB with gzip or correct caching headers, and the viewer SHALL load the model only on the viewer page.

### Requirement 6: Documentation and placeholder
#### Acceptance Criteria
1. A `docs/blender-export.md` SHALL document modelling conventions, export settings and the optimization workflow.
2. The repo SHALL include a small placeholder GLB for Muzium Perang Penang so the demo works before the final model exists.

## Additional requirements (added during the build)
- The model SHALL be reproducible from scripts in `blender/scripts/` (build, props, export, optimize) without manual sculpting.
- Third-party props SHALL be CC0 (Poly Haven) and decimated to a few hundred to a few thousand triangles; trees are the exception (see the tree tiers in design.md).
- Empty marker nodes (`spawn`, `hotspot_*`, `loc_*`) SHALL survive optimization.
- Placement that is not confirmed SHALL be flagged `provisional` in `blender/out/hotspots.json`. Since the twin, that means every story tied to a sketch-map relic (±30 m) or to a structure modelled from descriptions: Japanese Tunnel, Escape Route, Observation Tower, Command Centre, Underground Bunker, Prison Area and Memorial Zone.

### Requirement 7: The digital twin as the model source (added 2026-11-29)
Source: `blender/reproduce.md`, the survey and the gaps audit; working rules in `.kiro/steering/digital-twin.md`.
#### Acceptance Criteria
1. The web model SHALL be built from `blender/penang_war_museum/` in background Blender (`twin_pipeline.py`). The twin's files SHALL NOT be edited from this project.
2. WHEN the twin changes THEN its `check_sitemap.py` SHALL pass all 16 checks before the app model is rebuilt.
3. Positions SHALL come from the twin's root empties (sketch features from their `F_*` roots, one per copy). Pins and markers SHALL sit on the walkable floor under them.
4. Every building SHALL stay enterable as modelled (real openings, open door leaves). Lettering meshes SHALL NOT be decimated.
5. Each hotspot's tour stop SHALL see its marker. A directional object (a plaque) SHALL be read from its front.
6. Accuracy SHALL be stated per tier (surveyed ±3–6 m, satellite ±2–4 m, sketch ±30 m), and sketch-derived positions SHALL never be presented as surveyed.
7. Budgets with the twin: desktop under 40 MB (36.2 MB now). The phone model is 19.0 MB with full lettering, over the earlier ~15 MB aim, and the user accepted this on 2026-11-29.

