# Gallery: VirtualTourism · The Night Walk

Fifteen captures of the app as built on 2026-12-03: 8 on desktop, 4 on a phone and 3 in Cardboard VR. They come from
the real viewer running on a GPU (headless Microsoft Edge on an Apple M2). They were not edited, apart from JPEG
compression. The 3D site is an unofficial, provisional reconstruction of Muzium Perang Penang (see the main
[README](../../README.md)).

## Desktop

| | |
|---|---|
| ![Landing page](01-desktop-landing.jpg) | ![Destination page](02-desktop-destination.jpg) |
| **1. Landing page.** A Kiroween night skyline, the moon and "Walk real heritage sites, from anywhere". | **2. Destination page.** Muzium Perang Penang, with the guided night tour, free walk and VR buttons. |
| ![Opening flight over Malaysia](03-desktop-opening-flight-malaysia.jpg) | ![Opening flight over Penang](04-desktop-opening-flight-penang.jpg) |
| **3. Opening flight, part 1.** The visit starts high above Peninsular Malaysia as the voice says "This is Malaysia". | **4. Opening flight, part 2.** It zooms slowly to the state of Penang, then to the site and down to the gate. |
| ![The gate at night](05-desktop-gate-at-night.jpg) | ![Guided tour at the memorial](06-desktop-guided-tour-memorial.jpg) |
| **5. Night at the gate.** Moonlight, the head lamp, a glowing story marker and the radar in the corner. | **6. Guided night tour, stop 10.** The war memorial, with the story panel, facts and tour controls. |
| ![Radar waypoint](07-desktop-radar-waypoint.jpg) | ![Day mode](08-desktop-day-mode.jpg) |
| **7. Waypoints.** A place chosen in Places becomes a red cross on the radar, with its name and distance. | **8. Day mode.** The same entrance plaza by day, from the twin built from Street View and terrain data. |

## Phone

| | | | |
|---|---|---|---|
| ![Mobile landing](09-mobile-landing.jpg) | ![Mobile opening flight](10-mobile-opening-flight.jpg) | ![Mobile free walk](11-mobile-free-walk.jpg) | ![Mobile guided tour](12-mobile-guided-tour-landscape.jpg) |
| **9. Landing page** on a 390 px phone. | **10. Opening flight** over Penang, in portrait. | **11. Free walk** with the joystick, the Jump button and the radar, at the lookout tower. | **12. Guided tour in landscape**, at the Command Centre. |

## VR (Google Cardboard split-screen)

| |
|---|
| ![Cardboard at the gate](13-vr-cardboard-gate.jpg) |
| **13. Cardboard mode at the gate.** Stereo view with head tracking and gaze selection. The HUD and radar are hidden. |
| ![Cardboard at the lookout tower](14-vr-cardboard-lookout-tower.jpg) |
| **14. Guided tour in VR, the lookout tower.** In a headset the guide moves between stops with soft fades. |
| ![Cardboard at the memorial](15-vr-cardboard-memorial.jpg) |
| **15. Guided tour in VR, the memorial.** "To our glorious dead": the site is treated as a memorial. |

## Credits
- Photos inside the app (2: hero; 6: story image): "Penang War Museum 001.jpg" and "Penang War Museum 012.jpg" by
  LEE 003, CC BY 4.0, via Wikimedia Commons (see `app/static/images/CREDITS.md`).
- Satellite imagery (3, 4, 10): Sentinel-2 cloudless (https://s2maps.eu) by EOX IT Services GmbH (contains modified
  Copernicus Sentinel data 2016), CC BY 4.0. State borders: Natural Earth (public domain).
- 3D props, plants and textures: Poly Haven (CC0). The screenshots themselves are part of this repository (MIT).

## Retaking them
Run the app (`PORT=5055 .venv/bin/python app.py`), then drive the viewer with Playwright and Edge on the real GPU
(`--use-angle=metal`). Desktop shots are 1600 × 900; phone shots are 390 × 844 at 2× in portrait and 844 × 390 at 2×
in landscape. The viewer's debug handle `window.__vt` places the camera: `move.setPose`, `cam.setYaw`, `tour.goTo(k)`
and `vr._enterStereo()`. Use `?intro=0&haunt=0` for still shots. Retake them after visible changes.
