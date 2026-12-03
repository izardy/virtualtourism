# Requirements: Core Application and 3D/VR Experience

## Introduction
The core spec covers the Flask application skeleton, public pages (landing, explore, destination details), the Three.js 3D viewer with interactive hotspots, and WebXR/Cardboard VR mode for VirtualTourism. The MVP destination is Muzium Perang Penang, Malaysia. Target devices: Android phone, desktop browser, Google Cardboard.

## Requirements

### Requirement 1: Application bootstrap
**User Story:** As a developer, I want to run the app with two commands, so that I can demo it quickly.

#### Acceptance Criteria
1. WHEN `pip install -r requirements.txt` and `python app.py` are run THEN the system SHALL start a Flask server with SQLite (`virtualtourism.db`) created and seeded automatically.
2. The project SHALL use Flask, Flask-SQLAlchemy, Flask-Login, Authlib, Jinja templates, TailwindCSS and Three.js.
3. The project SHALL follow the structure: `/app` (`/routes`, `/models`, `/templates`, `/static/{css,js,models,images,audio}`) with templates `index.html`, `explore.html`, `destination.html`, `viewer.html`, `profile.html`, `admin.html`.

### Requirement 2: Landing page
**User Story:** As a visitor, I want an immersive landing page, so that I understand the platform and can start.

#### Acceptance Criteria
1. The landing page SHALL show a hero banner, featured destination, about section, VR tourism introduction, call-to-action buttons and login options (Google, Microsoft, GitHub).
2. WHEN the user clicks a call-to-action THEN the system SHALL navigate to Explore or the featured destination.

### Requirement 3: Explore destinations
**User Story:** As a visitor, I want to browse and search destinations, so that I can find a place to explore.

#### Acceptance Criteria
1. The explore page SHALL render a card per destination with thumbnail, name, category, location and an Explore button.
2. WHEN a search term is submitted THEN the system SHALL return destinations whose name contains the term (case-insensitive).
3. IF no destination matches THEN the system SHALL show an empty-state message.

### Requirement 4: Destination details
**User Story:** As a visitor, I want a destination page, so that I can learn about it before entering 3D.

#### Acceptance Criteria
1. The page SHALL show hero image, historical description, photo gallery, featured hotspots and VR availability.
2. The page SHALL provide "Explore in 3D" and "Enter VR Mode" buttons linking to the viewer.
3. IF the destination has no `model_path` THEN the system SHALL mark VR as unavailable and disable both buttons.
4. IF the destination id does not exist THEN the system SHALL return a 404 page.

### Requirement 5: 3D viewer
**User Story:** As a user, I want to walk through the model, so that I feel present at the location.

#### Acceptance Criteria
1. The viewer SHALL load the destination `.glb`/`.gltf` with GLTFLoader and show a loading progress indicator.
2. The viewer SHALL support first-person movement with WASD and mouse look on desktop, touch controls (virtual joystick and drag-look) on mobile, and teleport movement by selecting a floor point.
3. IF model loading fails THEN the system SHALL show an error message and a link back to the destination page.
4. The viewer SHALL target 60 FPS and the scene SHALL be ready in under 5 seconds on a mid-range phone on a typical connection.
5. Assets (audio, images) SHALL be loaded lazily.

### Requirement 6: Interactive hotspots
**User Story:** As a user, I want to tap markers, so that I can learn about each point of interest.

#### Acceptance Criteria
1. The viewer SHALL render a clickable marker at each hotspot's (x, y, z) position.
2. WHEN a marker is clicked or tapped THEN the system SHALL show a panel with title, historical information, image, interesting facts and audio narration controls.
3. WHEN another hotspot is opened or the panel is closed THEN the system SHALL stop the current audio.
4. IF a hotspot has no image or audio THEN the panel SHALL omit that element without error.

### Requirement 7: VR mode
**User Story:** As a Cardboard user, I want stereoscopic VR, so that I can look around naturally.

#### Acceptance Criteria
1. The viewer SHALL show an "Enter VR Experience" button.
2. WHEN WebXR `immersive-vr` is supported THEN the button SHALL start an XR session.
3. IF WebXR is unavailable THEN the system SHALL fall back to split-screen stereoscopic rendering with gyroscope head tracking (requesting DeviceOrientation permission where required).
4. VR mode SHALL work on Android smartphones with Google Cardboard.

### Requirement 8: Reusable Three.js modules
#### Acceptance Criteria
1. The frontend SHALL provide separate ES modules: `SceneManager`, `ModelLoader`, `CameraController`, `MovementSystem`, `HotspotManager`, `VRController`.

### Requirement 9: Deployment
#### Acceptance Criteria
1. The app SHALL be deployable to Render, Railway or PythonAnywhere, with secrets read from environment variables.
2. A README SHALL contain setup instructions.

## Additional requirements (added during the build)

### Requirement 10: Costume Contest theme
**User Story:** As a Kiroween judge, I want a haunting but purposeful interface, so that the design supports the experience.
1. The viewer SHALL default to night mode (dark scene, fog, lantern light, fireflies) with a day toggle.
2. Ghost stories SHALL be labelled as folklore, and sensitive areas SHALL be introduced respectfully.
3. The UI SHALL honour `prefers-reduced-motion`.

### Requirement 11: Judge and demo access
1. WHEN `DEMO_LOGIN=1` THEN the system SHALL offer "Continue as demo visitor" without any OAuth keys.
2. WHEN `DEMO_ADMIN_KEY` is set THEN `/login-demo-admin?key=<key>` SHALL sign in an admin; with no key the route SHALL return 404.

### Requirement 12: Hosting
1. The app SHALL run under gunicorn (`wsgi:app --preload`) behind HTTPS in production; WebXR, device sensors and secure cookies require HTTPS (`localhost` also counts as secure).
2. A live URL and a public GitHub repo with an OSI licence SHALL be available for Kiroween judging.

### Requirement 13: Two ways to explore
**User Story:** As a visitor, I want to choose between steering myself and being guided, so that I can either roam freely or sit back (for example in a headset).
1. WHEN the viewer opens (without `?mode=free`) THEN the system SHALL offer "Explore on your own" and "Guided night tour"; `?mode=guided` SHALL highlight the guided option, and `?mode=free` SHALL skip the choice.
2. In guided mode the visitor SHALL NOT be able to move, but SHALL be able to look around freely (mouse, touch, gyroscope, headset).
3. The guided tour SHALL walk a route computed on the 3D model, stop at each of the ten hotspots in story order, open the story panel with narration, and continue when the narration ends (with intro and outro narration).
4. The visitor SHALL be able to pause, resume, skip to the previous or next stop, and switch to free exploration at any time; at the end an end card SHALL offer free exploration, a restart, or going back.
5. WHEN a headset or Cardboard mode is active THEN the guide SHALL move between stops with fades instead of continuous walking (comfort).
6. The routes SHALL NOT pass through walls, over steep slopes or into the sea.

### Requirement 14: Night atmosphere, low passages and folklore effects (added 2026-12-02)
#### Acceptance Criteria
1. Night SHALL be the default. The visitor SHALL be able to switch the head lamp on or off (button, key L) and the choice SHALL be remembered.
2. Rooms and tunnels SHALL be darker than the open ground, and the lamp SHALL light what is ahead.
3. WHEN a crawl passage or a ladder exists in the model (nodes `crawl_<n>_a/_b`, `ladder_<n>_bottom/_top/_exit`) THEN the visitor SHALL be able to crouch through the passage and climb the ladder in both directions, and SHALL NOT be able to fall more than 2 m in one step.
4. "Spooky mode" SHALL add rare, staged folklore effects (footsteps behind, whispers, knocks, a creaking door, the night falling quiet, lamp dips, a figure seen far off that vanishes when approached, and, added 2026-12-03, a headless soldier who appears about 5 m away between two falters of the lamp and is gone a moment later (at most once every 8 minutes, no wound or blood), and a shop-window soldier mannequin whose head has turned to watch the visitor whenever they look back) at night only. It SHALL be switchable (button, key G, `?haunt=0`), SHALL be silent during narration, story panels, the help screen and the opening flight, SHALL be stopped at once with its sounds when day mode is chosen, and SHALL respect reduced motion (no lamp dips, no advancing figure).
5. The effects SHALL use no third-party media, SHALL NOT name real people or imitate suffering, and the help text SHALL say they are staged.
6. (added 2026-12-02) WHEN walking freely THEN the visitor SHALL be able to jump (Space, touch Jump button) about 1 m, to get past low obstacles and small ledges. Tall walls SHALL still block, indoor ceilings SHALL stop the head, and the jump SHALL be off in crawls, on ladders, in the guided tour and during the opening flight. WHEN the visitor keeps pushing into an obstacle THEN the viewer SHALL suggest the jump (at most twice per visit).

