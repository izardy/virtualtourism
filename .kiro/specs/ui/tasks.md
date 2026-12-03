# Tasks: UI Design System

- [x] 1. Foundations
  - [x] 1.1 Create `base.html` with Tailwind config (colors, font), meta viewport and dark background
  - [x] 1.2 Create `static/css/custom.css` (glass, buttons, animations, reduced motion)
  - _Requirements: 1, 2, 3_

- [x] 2. Navigation
  - [x] 2.1 Glass top nav with responsive mobile menu
  - [x] 2.2 Auth state: login buttons or avatar dropdown (Profile, Admin if authorized, Logout)
  - _Requirements: 2, 4_

- [x] 3. Page styling
  - [x] 3.1 Landing page hero, featured card, about, VR intro
  - [x] 3.2 Explore grid, search bar, destination card
  - [x] 3.3 Destination page: hero, gallery with lightbox, hotspot chips, action buttons
  - [x] 3.4 Profile and admin form styling
  - _Requirements: 1, 2, 4_

- [x] 4. Viewer overlay
  - [x] 4.1 Loading screen with progress bar
  - [x] 4.2 HUD: back button, VR button, controls hint
  - [x] 4.3 Hotspot panel (side panel on desktop, bottom sheet on mobile) and touch joystick styling
  - _Requirements: 4, 5_

- [x] 5. Polish and verification
  - [x] 5.1 Hover, fade and slide animations; reduced-motion support
  - [ ] 5.2 Check at 360/768/1280 px, landscape, keyboard focus and alt text
  - _Requirements: 3, 4, 6_

- [x] 6. Costume Contest pass: night viewer, wisps, fog, vignette, flicker
- [ ] 7. Check on a real phone and with a screen reader (alt text, focus order)

- [x] 8. Guided tour UI (picker, tour bar, end card, hint) and landscape phone fixes

- [x] 9. Opening flight from the country (branch `feature/intro-map-zoom`, 2026-12-03)
  - [x] 9.1 `content/make_intro_map.py`: Sentinel-2 2016 tiles + Natural Earth borders → `static/data/<site>_intro_map.json` and `static/images/intro_map/<site>/` (desktop and lite)
  - [x] 9.2 `IntroMap.js` planes and labels; `IntroFlight.js` key poses timed to `INTRO_MAP["cues"]`; credit line under Skip intro
  - [x] 9.3 Welcome voice names country, state and site; Begin button waits for the map (8 s fallback)
  - [x] 9.4 Browser check desktop, portrait phone, `?map=0`, skip; browser suite passes
  - _Requirements: additional (opening flight)_

- [x] 10. Radar with waypoints (branch `feature/minimap`, 2026-12-03)
  - [x] 10.1 `Radar.js`: top-down map baked from the model at start-up, turns with the view, story dots, tour ring
  - [x] 10.2 Places sets a waypoint in free walk, ↗ teleports; "You have reached …" within 5 m
  - [x] 10.3 Placement under the HUD on touch screens, above the tour bar on narrow desktop windows; hidden in VR
  - [x] 10.4 Browser check desktop, phone and guided tour; browser suite passes
  - [ ] 10.5 Try on a real phone (placement next to the joystick, readability at night)
  - _Requirements: additional (radar)_
