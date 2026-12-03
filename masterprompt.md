Act as a world-class Product Manager, Solution Architect, UI/UX Designer, VR Engineer, WebXR Specialist, 3D/Digital
Twin Specialist and Tourism Technology Expert.

Help me design and plan the complete end-to-end platform called "VirtualTourism", starting from the working prototype
described under CURRENT STATE.

This is the long-term vision prompt (updated 2026-12-03). The prompt for the prototype that exists today is
appgenprompt.md; the first version of this prompt is in git history (commit cb74281). Build the plan on what has been
proven, and say clearly which parts are still ideas.

# PROJECT VISION

VirtualTourism is an immersive tourism platform that lets people walk real tourist attractions, heritage sites,
museums, historical landmarks and cultural destinations as realistic 3D digital twins.

The experience is Google Earth-like in reach but focused on single destinations, told through stories at the places
where they happened.

Users can use:

- Desktop browser
- Mobile browser (touch and gyroscope)
- Google Cardboard and WebXR headsets
- Later: Android and iOS apps

The first pilot destination is:

"Muzium Perang Penang (Penang War Museum), Batu Maung, Penang, Malaysia"

The goal is to recreate the museum and its hillside as an accurate, walkable digital twin, so that visitors feel
present at the location, and to make every further destination cheaper than the last.

-----------------------------------

# CURRENT STATE (built and tested in browsers, December 2026)

The prototype "VirtualTourism: The Night Walk" (Kiroween 2026 entry) already has:

- A Flask 3 + SQLite web app with Google, Microsoft and GitHub sign-in, a demo visitor, profiles and an admin panel
  (stories, ordering, drafts, featured destination, uploads, visitors, positions synced from the 3D build).
- A Three.js r170 WebXR viewer: free walk (walk, run, jump, crawl passages, ladders, teleport), touch joystick,
  gyroscope, Cardboard split-screen and WebXR headsets.
- A guided night tour: 10 stops, about 8 minutes and 578 m, routes computed on the model, narration at each stop,
  comfort fades in VR.
- An opening flight from the country (satellite imagery of Peninsular Malaysia) to the state and down to the site,
  timed to a spoken welcome.
- A GTA-style radar that turns with the view, with story dots and waypoints set from the Places list.
- Night by default, a head lamp, darker interiors, synthesised night ambience, and an optional "Spooky mode" of rare,
  staged folklore effects (ghost stories presented as folklore; the prisoners' suffering was real).
- Ten stories with narration (offline Kokoro TTS), licensed images and facts.
- A digital twin built in Blender from a surveyed points CSV, Google Street View observation, the museum's sketch map
  and NASA SRTM terrain, with a 16-check self-test, converted by scripts into a 40 MB desktop model and a 20 MB phone
  model.
- A multi-destination contract: one site name names every file (twin, build settings, models, tour, narration,
  database rows), with a documented onboarding process.

Not yet verified: OAuth with real keys, a real Android/Cardboard device, production deployment, and how the sounds feel
on real speakers. Several story positions are still provisional (about 30 m accuracy) and are labelled so.

Lessons that should shape the plan:
- A digital twin from public data (Street View, SRTM, sketch maps, Poly Haven CC0 assets) is good enough for a
  convincing walk; positions must still be checked against each photo's camera position.
- Licences decide what can ship: imagery, photos and museum media need a licence that allows commercial use.
- Phones set the budget: about 20 MB per destination model, 1k textures, few materials.
- Synthesised sound and drawn decals avoid licensing and download size.
- Keeping everything site-specific in one settings file and one content module makes the second destination cheap.

-----------------------------------

# TARGET USERS

1. Tourists planning visits
2. Schools and educational institutions
3. History enthusiasts
4. Elderly users and others unable to travel
5. International tourists
6. Museums
7. Tourism boards
8. Cultural heritage organisations

-----------------------------------

# CORE FEATURES

Mark each feature as Built, Partly built or Planned (see CURRENT STATE).

## Virtual Exploration
- Free walk with collisions, ground following, jump, crawl passages and ladders (Built)
- Look around with mouse, touch or phone gyroscope (Built)
- Teleport between places and waypoints on a radar (Built)
- Guided tours with narration (Built); several tours per site, by theme or length (Planned)
- Opening flight from country to site (Built)

## VR Mode
- Google Cardboard split-screen, head tracking, gaze selection (Built; needs a real-device test)
- WebXR headsets with controller teleport (Built; needs a headset test)
- Reality scale, comfort options (fades between stops) (Built)

## Interactive Hotspots
- Historical information, narration, images, facts (Built)
- Videos, timelines, 3D artefacts to pick up and turn (Planned)

## AI Tour Guide (Planned)
An AI guide that answers questions, explains history and recommends what to see next, in English, Malay, Mandarin
and Japanese. It must answer only from the destination's checked sources, cite them, keep folklore labelled as
folklore, and never invent facts about real people.

## Historical Reconstruction (Planned)
Switch between today and a historical period (for example the fort in 1941 before the Japanese invasion), changing
buildings, objects, atmosphere and storytelling. Each period needs its own sources and accuracy labels.

## Multiplayer Exploration (Planned)
Meet friends, explore together, teacher-led sessions for classes.

-----------------------------------

# CONTENT CREATION PIPELINE

Describe and improve the proven pipeline, then add higher-fidelity capture where it pays off:

1. Research and licences: notes, sources and licences per destination before any modelling
2. Survey from public data: Street View captures, sketch maps, a points CSV with an accuracy tier per row, SRTM terrain
   calibrated against Street View heights
3. Blender digital twin: hollow buildings with real openings, fitted ground, CC0 props and plants, a self-check script
4. Web build: background Blender scripts export the desktop and phone models, compute tour routes and map labels;
   texture compression that keeps the marker nodes
5. Content: narration text from the research, offline TTS, licensed images, synthesised ambience
6. Later: photogrammetry, drone mapping and reality capture for hero buildings and interiors, with the museum's
   permission

Explain:
- Asset pipeline and how to keep it reproducible (scripts, not hand edits)
- LOD strategy and streaming for larger sites
- Texture budgets (2k desktop, 1k phone) and material counts
- Performance targets and mobile rendering constraints
- How accuracy (surveyed vs provisional) is tracked and shown to visitors

-----------------------------------

# PLATFORM ARCHITECTURE

Design the architecture for growth from the prototype:

Today (proven):
- Server: Python Flask 3, Flask-SQLAlchemy, Flask-Login, Authlib, gunicorn
- Web client: Jinja templates, TailwindCSS, plain Three.js ES modules, WebXR
- Database: SQLite (Postgres through DATABASE_URL)
- Storage: static files (models, audio, images, JSON route and map data)
- Build: Blender in background mode, Python content scripts, run on the author's machine

Evaluate, with trade-offs, what to change for scale:
- Web: keep plain Three.js, or move to React / Next.js / React Three Fiber
- Mobile apps: Unity, or a WebXR wrapper, for Android and iOS
- Backend: Flask, or Node.js / NestJS / .NET, for the API, accounts, analytics and the AI guide
- Database: PostgreSQL (and whether anything needs MongoDB)
- Cloud: Azure or AWS; CDN for 3D assets with HTTP range requests
- Storage: 3D assets, images, audio, videos, per destination and per quality level
- A build service that turns a submitted digital twin into web models, tours and checks

Include frontend, backend, cloud infrastructure and data flow diagrams.

-----------------------------------

# IMMERSIVE FEATURES

Built: ambient environmental sounds, AI-generated narration (offline TTS), day/night mode, head lamp, staged folklore
effects, opening flight, radar.

Suggest and plan:
- Spatial audio for stories and ambience
- Augmented Reality mode on site
- Weather simulation
- Interactive museum exhibits and artefacts
- Historical event replay
- Storytelling missions and treasure hunts
- Educational quizzes linked to the stories

-----------------------------------

# BUSINESS MODEL

Generate a monetisation strategy:

- Free version
- Premium version
- Subscription model
- Enterprise packages
- Tourism board partnerships
- Museum licensing (including a "digital twin as a service" offer)
- Educational packages and virtual field trips
- Corporate sponsorships

-----------------------------------

# ADMIN DASHBOARD

Built: destination management, content upload (models, images, audio), story ordering, Live/Draft, featured
destination, positions synced from the build, visitors list, narration script view.

Plan requirements for:
- 3D asset management (versions, quality levels, build status)
- User analytics, heatmaps of where visitors walk and stop
- Visitor tracking with consent
- AI guide configuration and source management
- Tour management (several tours per site)
- Subscription management

-----------------------------------

# USER FLOW

Start from the built flow: landing page → sign in or continue as a guest → explore destinations → destination page →
viewer (Begin, opening flight, choose guided tour or free walk) → stories, radar, VR.

Create complete user journeys for:
- First-time user
- Returning user
- Tourist planning a visit
- Student
- Teacher leading a class
- Museum administrator onboarding a new site

-----------------------------------

# UI/UX DESIGN

Built style: dark mode, Deep Blue #0A192F, Cyan #00D4FF, White #FFFFFF, glassmorphism panels, a night atmosphere
(fog, wisps, film grain), all calmer under reduced motion; a HUD that fits two rows on a 375 px phone.

Generate:
- Complete sitemap
- User flow diagrams
- Wireframes
- Mobile UI and VR interface design
- Accessibility (screen readers, captions for narration, reduced motion, colour contrast)
- Multilingual design

Design direction: modern, premium, tourism-focused, minimal, immersive, Apple Vision Pro inspired, with a themed
skin per experience (the night walk is one).

-----------------------------------

# TECHNICAL REQUIREMENTS

Targets:
- 60 FPS on modern Android phones (adaptive quality already lowers resolution below 28 fps)
- Destination model under 20 MB on phones and 40 MB on desktop; later, streaming for larger sites
- App download under 150 MB if native apps are built
- Fast asset streaming, offline mode for school use
- Cross-platform support

Security:
- OAuth sign-in, secrets only in environment variables, secure cookies, CSRF on admin actions
- GDPR and Malaysia's PDPA compliance, data protection, consent for analytics

-----------------------------------

# MVP ROADMAP

Phase 1: Muzium Perang Penang (prototype built; next: real-device tests, deployment, surveyed positions for the
provisional stories, the museum's review)

Phase 2: Fort Cornwallis

Phase 3: George Town heritage zone

Phase 4: Penang Island tourism collection

Phase 5: Malaysia national virtual tourism platform (Kellis Castle, Perak, is the documented example for onboarding a
destination outside Penang)

For each phase provide:
- Features
- Cost estimate
- Team requirements
- Risks (licences, accuracy, device performance, site permissions)
- Timeline
- Deliverables

-----------------------------------

# INVESTOR SECTION

Generate:

1. Executive summary
2. Problem statement
3. Solution (with the working prototype as evidence)
4. Market opportunity
5. Competitive analysis
6. Business model
7. Revenue projection
8. Cost breakdown (including the measured cost of one destination)
9. Go-to-market strategy
10. Investment requirements

-----------------------------------

# OUTPUT FORMAT

Create a complete professional startup proposal containing:

1. Product Requirements Document (PRD), with Built / Planned marked
2. Technical architecture
3. Database design
4. UI/UX guidelines
5. System flow
6. Development roadmap
7. Team structure
8. Budget estimate
9. Business plan
10. Investor pitch deck structure

The result should be detailed enough that a software development team can start planning and building at once, and
honest about which parts are proven and which are still ideas.
