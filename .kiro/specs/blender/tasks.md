# Tasks: Blender Asset Pipeline and Model Loading

- [x] 1. Documentation
  - [x] 1.1 Write `docs/blender-export.md` (units, naming, `spawn`, export settings, budgets, gltf-transform command)
  - _Requirements: 3, 4, 6_

- [x] 2. Placeholder model
  - [x] 2.1 Produce `static/models/muzium_perang.glb` (ground, simple buildings, tunnel, `floor_*` names, `spawn` empty), via Blender script or a Three.js GLTFExporter script
  - [x] 2.2 Confirm file size is under the size target (15 MB at first, 40 MB after the realism pass)
  - _Requirements: 3, 4, 6_

- [x] 3. ModelLoader
  - [x] 3.1 Set up GLTFLoader with Draco, optional KTX2 and meshopt; vendor decoder files locally
  - [x] 3.2 Return `{ scene, walkables, spawn }` with fallbacks
  - [x] 3.3 Progress callback and descriptive errors
  - [x] 3.4 Mobile-oriented settings (anisotropy, no shadows) and dispose on unload
  - _Requirements: 1, 2, 4, 5_

- [x] 4. Delivery
  - [x] 4.1 Ensure GLB is served with proper caching and compression on the target host
  - [x] 4.2 Add default fallback lights in `SceneManager` for unlit models
  - _Requirements: 2, 5_

- [x] 5. Verification
  - [ ] 5.1 Load the placeholder on desktop and Android; check progress, spawn, teleport and FPS
  - [ ] 5.2 Load a Draco-compressed sample to verify decoder setup
  - _Requirements: 1-5_

- [x] 6. As-built pipeline: build, props, export and optimize scripts; model in `app/static/models/`; `blender/README.md`
- [ ] 7. Confirm provisional positions and the 9 m escape climb on site or with museum material
- [ ] 8. Reduce materials and textures (prop atlas) for low-end phones

- [x] 9. Tour routes script (`build_tour_paths.py`), observation post stairs gap

- [x] 10. Build the web model from the digital twin (`twin_build.py`, `twin_pipeline.py`): enterable buildings, instanced interior props, F-row roots, pins on floors, tour stops that see and face their markers, lookout at B05, memorial from the twin
- [ ] 11. Site-visit items (twin gaps audit, section 4; ask the user or the museum):
  - [ ] 11.1 GPS at every numbered relic, replacing the ±30 m sketch positions (this would settle the provisional hotspots)
  - [ ] 11.2 Measured sizes of key structures, the #29 tunnel and chamber layout, the real escape climb (the twin's terrain gives about 4.5 m, the sign says 9 m)
  - [ ] 11.3 Photos of unphotographed relics, the coastal pillboxes, the memorial surroundings and the stair beside it, and readable sign wording
  - [ ] 11.4 A drone or LiDAR terrain scan (SRTM is ±3–6 m and misses banks and cuttings)
- [ ] 12. Decisions the twin is waiting on (gaps audit, section 5): era (2013, 2024–26, or both), extent (grounds only, or the approach road and coast), interior depth (approximate now, or wait for measurements)
- [ ] 13. Terrain look: steep faces use top-down UVs (stripes beside R37/R26), and a coastal flat 0.3–1 m above the sea shows as a plain. Possible fixes in our build: box-project UVs on steep faces, lower the near-sea flat
- [ ] 14. If a real phone stutters: simplify `deco_text_*` for the phone model only, or ask the twin for coarser text curves

