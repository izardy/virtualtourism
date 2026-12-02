# Requirements: MVP Content (Muzium Perang Penang)

## Introduction
The MVP ships with one fully populated destination, Muzium Perang Penang (War Museum Penang), Malaysia, a former British coastal fortress (Batu Maung, built in the 1930s and used during World War II). Content must be factually careful and suitable for a demo.

## Requirements

### Requirement 1: Destination profile
#### Acceptance Criteria
1. The seed SHALL include name, description (historical overview), location (Batu Maung, Penang, Malaysia), category (Museum / Historical Landmark), thumbnail, hero image and model path.
2. The historical description SHALL be verified against reliable sources before release, and unverifiable claims SHALL be avoided or worded as local lore (for example the folklore around the site).

### Requirement 2: Ten hotspots
#### Acceptance Criteria
1. The seed SHALL include exactly these hotspots: Main Entrance, Japanese Tunnel, Command Centre, Observation Tower, Prison Area, Underground Bunker, Memorial Zone, Weapons Display, Lookout Point, Escape Route.
2. Each hotspot SHALL have a title, historical description, interesting facts, 3D position, image path and audio path.
3. Hotspot positions SHALL lie inside the placeholder model's bounds and be reachable by teleport.

### Requirement 3: Narration
#### Acceptance Criteria
1. Each hotspot SHALL have a short narration script (about 20 to 40 seconds) with a matching audio file.
2. WHEN real recordings are not available THEN the system SHALL use sample audio files (TTS-generated or placeholder) with the same file names.
3. The narration scripts SHALL be stored in the repo as text for later re-recording.

### Requirement 4: Images
#### Acceptance Criteria
1. The seed SHALL reference a thumbnail, hero image and one image per hotspot, all optimized (under about 300 KB each).
2. All images SHALL be either original, generated placeholders or licensed for use; sources and licenses SHALL be recorded in `static/images/CREDITS.md`.

### Requirement 5: Language
#### Acceptance Criteria
1. MVP content SHALL be in English. The structure SHALL not prevent adding Malay, Mandarin or Japanese later.

### Requirement 6: Stories tied to the digital twin (added 2026-11-29)
#### Acceptance Criteria
1. Each hotspot story SHALL name the twin structure it describes. The structure SHALL be the one the survey names (for example the survey's "timber lookout tower" B05 for Lookout Point).
2. WHEN a story's structure changes THEN its description, facts, narration and image SHALL be updated together. An image showing a different place SHALL be removed.
3. Facts SHALL come from the survey's recorded evidence or the cited sources (content design, "Site facts from the twin survey"), with the same hedging used in the seed.

### Requirement 7: Folklore effects (added 2026-12-02)
#### Acceptance Criteria
1. Eerie night effects SHALL be staged and rare, labelled as folklore in the help text, and SHALL be switchable by the visitor (button, key G, `?haunt=0`).
2. They SHALL NOT name real people, imitate suffering (no screams, cries or gore), or play over the narration, a story panel, the help screen or the opening flight.
3. They SHALL use no third-party media: sounds are synthesised in the browser and the figure is drawn in code.
4. Destinations where such effects do not suit SHALL be able to turn them off through the theme (`haunt="off"`).

