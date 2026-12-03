#!/usr/bin/env python3
"""Build the opening flight's map: satellite images of the country, the state and the site, plus borders and labels.

Reads  INTRO_MAP in app/destinations/<site>.py
writes app/static/images/intro_map/<site>/{country,state,site}.jpg (+ _lite.jpg for phones)
       app/static/data/<site>_intro_map.json (image extents, borders and labels in the model's glTF metres)

The viewer (IntroMap.js, IntroFlight.js) lays the three images flat at sea level, centred so they line up with the 3D
model, and zooms from the country down to the site before the usual descent to the entrance.

Sources (both free to use, credited in the viewer and in app/static/images/CREDITS.md):
- Imagery: Sentinel-2 cloudless 2016 by EOX IT Services GmbH, CC BY 4.0 (layer "s2cloudless", EPSG:4326 WMS). Later
  years are CC BY-NC-SA: do not switch layers without checking the licence.
- Borders: Natural Earth 1:10m admin-1 states and provinces (public domain). Its coastline is generalised (about 1 km
  off), so the state level only draws the state's land borders, never its coast.

Run (Pillow in any venv, for example the Kokoro one):
    /tmp/kokoroenv/bin/python -m pip install pillow
    /tmp/kokoroenv/bin/python content/make_intro_map.py --site muzium_perang
Downloads are cached in ~/.cache/virtualtourism/.
"""
import argparse
import importlib.util
import json
import math
import os
import sys
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.expanduser("~/.cache/virtualtourism")
WMS = ("https://tiles.maps.eox.at/wms?service=WMS&version=1.1.1&request=GetMap&layers=s2cloudless&styles="
       "&srs=EPSG:4326&bbox={x0},{y0},{x1},{y1}&width={w}&height={h}&format=image/jpeg")
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces.geojson"
CREDIT = ("Satellite imagery: Sentinel-2 cloudless - https://s2maps.eu by EOX IT Services GmbH "
          "(Contains modified Copernicus Sentinel data 2016), CC BY 4.0 · Borders: Natural Earth")
M_PER_DEG_LAT = 110_580.0                       # at about 5° N; the twin's points CSV uses the same scale


def cached(name, url):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        print("downloading", name, "...")
        req = urllib.request.Request(url, headers={"User-Agent": "virtualtourism-intro-map"})
        with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
            f.write(r.read())
    return path


def fetch_image(tag, bbox, w):
    x0, y0, x1, y1 = bbox
    h = round(w * (y1 - y0) / (x1 - x0))       # square pixels in degrees; the viewer stretches to metres
    path = cached(f"s2c2016_{tag}_{x0}_{y0}_{x1}_{y1}_{w}.jpg", WMS.format(x0=x0, y0=y0, x1=x1, y1=y1, w=w, h=h))
    im = Image.open(path).convert("RGB")
    if im.size != (w, h):
        sys.exit(f"{tag}: unexpected image size {im.size} (the WMS may have refused the request)")
    return im


class Frame:
    """Longitude/latitude to the model's glTF metres (x east, z south), origin at the model's (0, 0)."""
    def __init__(self, lat0, lon0):
        self.lat0, self.lon0 = lat0, lon0
        self.kx = 111_320.0 * math.cos(math.radians(lat0))                 # m per degree of longitude

    def xz(self, lon, lat):
        return [round((lon - self.lon0) * self.kx, 1), round(-(lat - self.lat0) * M_PER_DEG_LAT, 1)]

    def rect(self, bbox):
        x0, y0, x1, y1 = bbox
        a, b = self.xz(x0, y1), self.xz(x1, y0)                           # north-west and south-east corners
        return {"x0": a[0], "z0": a[1], "x1": b[0], "z1": b[1]}


def thin(ring, frame, step):
    """Polyline in glTF metres, keeping a vertex only every `step` metres."""
    out = []
    for lon, lat in ring:
        p = frame.xz(lon, lat)
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= step:
            out.append(p)
    if len(out) > 1:
        out.append(frame.xz(*ring[-1]))
    return out


def rings(feature):
    g = feature["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return [r for poly in polys for r in poly]


def land_borders(feature, neighbours, tol=2e-4):
    """Parts of a state's outline it shares with other states (land borders, no coast)."""
    near = {(round(lon / tol), round(lat / tol)) for f in neighbours for r in rings(f) for lon, lat in r}
    runs = []
    for r in rings(feature):
        run = []
        for lon, lat in r:
            if (round(lon / tol), round(lat / tol)) in near:
                run.append((lon, lat))
            else:
                if len(run) > 1: runs.append(run)
                run = []
        if len(run) > 1: runs.append(run)
    return runs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="muzium_perang")
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location(a.site, os.path.join(ROOT, "app", "destinations", a.site + ".py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)   # plain dicts: no Flask needed
    cfg = mod.INTRO_MAP
    frame = Frame(*cfg["origin"])

    out_img = os.path.join(ROOT, "app", "static", "images", "intro_map", a.site)
    os.makedirs(out_img, exist_ok=True)
    ne = json.load(open(cached("ne_10m_admin_1.geojson", NE)))
    adm1 = {f["properties"]["name"]: f for f in ne["features"] if f["properties"].get("adm0_a3") == cfg["country"]["adm0"]}

    levels = []
    for tag in ("country", "state", "site"):
        lv = cfg[tag]
        if tag == "site":                                   # a square of half-size `half` metres around the origin
            dlon = lv["half"] / frame.kx; dlat = lv["half"] / M_PER_DEG_LAT
            lat0, lon0 = cfg["origin"]
            bbox = (round(lon0 - dlon, 5), round(lat0 - dlat, 5), round(lon0 + dlon, 5), round(lat0 + dlat, 5))
        else:
            bbox = lv["bbox"]
        im = fetch_image(tag, bbox, lv["px"])
        im.save(os.path.join(out_img, f"{tag}.jpg"), quality=82, optimize=True, progressive=True)
        im.resize((lv["px"] // 2, round(im.size[1] / 2)), Image.LANCZOS).save(
            os.path.join(out_img, f"{tag}_lite.jpg"), quality=80, optimize=True, progressive=True)
        entry = {"tag": tag, "image": f"images/intro_map/{a.site}/{tag}.jpg",
                 "image_lite": f"images/intro_map/{a.site}/{tag}_lite.jpg", **frame.rect(bbox), "lines": []}
        if tag == "country":
            px = im.getpixel((2, 2)); entry["sea_rgb"] = list(px)            # flat ocean colour of the mosaic
            for nm in cfg["country"]["regions"]:
                hl = nm == cfg["state"]["region"]
                for r in rings(adm1[nm]):
                    entry["lines"].append({"pts": thin(r, frame, 600), "strong": hl})
            entry["focus"] = frame.rect(cfg["country"]["focus"])
        elif tag == "state":
            me = adm1[cfg["state"]["region"]]
            others = [f for n, f in adm1.items() if n != cfg["state"]["region"]]
            for run in land_borders(me, others):
                entry["lines"].append({"pts": thin(run, frame, 60), "strong": True})
            entry["focus"] = frame.rect(cfg["state"]["focus"])
        else:
            entry["focus"] = frame.rect(bbox)
            entry["focus"].update({k: round(v * cfg["site"]["focus"], 1) for k, v in entry["focus"].items()})
        entry["label"] = lv["label"]; entry["sub"] = lv.get("sub", "")
        lx, ly = lv.get("label_at", (None, None))
        f = entry["focus"]
        entry["label_xz"] = frame.xz(lx, ly) if lx is not None else [(f["x0"] + f["x1"]) / 2, (f["z0"] + f["z1"]) / 2]
        levels.append(entry)
        kb = os.path.getsize(os.path.join(out_img, f"{tag}.jpg")) // 1024
        kl = os.path.getsize(os.path.join(out_img, f"{tag}_lite.jpg")) // 1024
        print(f"{tag:8s} bbox {bbox}  {im.size[0]}x{im.size[1]}  {kb} kB (lite {kl} kB)  "
              f"{(entry['x1'] - entry['x0']) / 1000:.1f} km wide, {len(entry['lines'])} lines")

    data = {"version": 1, "ground_y": cfg["ground_y"], "credit": CREDIT, "cues": cfg.get("cues", {}), "levels": levels}
    path = os.path.join(ROOT, "app", "static", "data", f"{a.site}_intro_map.json")
    json.dump(data, open(path, "w"), separators=(",", ":"))
    print("wrote", os.path.relpath(path, ROOT), os.path.getsize(path) // 1024, "kB")


if __name__ == "__main__":
    sys.exit(main())
