// IntroMap: the first part of the opening flight. Satellite images of the country, the state and the site lie flat just
// above sea level, centred so they line up with the 3D model, and the camera zooms from the whole country down to the
// site. Data: static/data/<site>_intro_map.json, built by content/make_intro_map.py (images, extents in glTF metres,
// borders, labels, and cue times in seconds into the welcome voice). IntroFlight asks it for the camera pose.
//
// Drawing: the planes ignore depth and come last (renderOrder 100+), so they cover the whole model, including its
// transparent sea; from high up the moonlit model would look like a dark hole in the photo. They fade out by altitude
// (from about 1.4 km down to 250 m), and the 3D site takes their place. Labels come after them (200).
import * as THREE from 'three';

const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const loadImage = (src) => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });

export class IntroMap {
  /** @param {SceneManager} sm @param {object} data the intro map JSON @param {{lite?: boolean, base: string}} opts */
  constructor(sm, data, opts) {
    this.sm = sm; this.data = data; this.lite = !!opts.lite; this.base = opts.base;
    this.group = new THREE.Group(); this.group.name = 'intro_map'; this.group.visible = false;
    this.labels = []; this.planes = []; this.overlays = [];
    const c = data.cues || {};
    this.cues = { country: c.country ?? 2.6, state: c.state ?? 4, site: c.site ?? 6.3, descent: c.descent ?? 11 };
    this.duration = this.cues.descent;               // seconds of map flight before the descent to the entrance
    this.opacity = 1;
    this.fadeTop = 1400; this.fadeBottom = 250;      // altitudes (m above sea) where the images give way to the model
  }

  /** Load the images and build the planes and labels. Resolves false if anything fails (the old flight is used). */
  async load() {
    try {
      const L = this.data.levels, gy = this.data.ground_y;
      const night = this.sm.night;
      const imgs = await Promise.all(L.map((l) => loadImage(this.base + (this.lite ? l.image_lite : l.image))));
      // a large plane in the flat ocean colour of the mosaic, so the country image has no visible edge
      const sea = L[0].sea_rgb || [24, 44, 80], tint = night ? [0.5, 0.59, 0.81] : [1, 1, 1];
      const seaCol = new THREE.Color().setRGB(sea[0] / 255 * tint[0], sea[1] / 255 * tint[1], sea[2] / 255 * tint[2], THREE.SRGBColorSpace);
      const w0 = L[0].x1 - L[0].x0;
      this._plane(null, seaCol, { x0: L[0].x0 - 4 * w0, x1: L[0].x1 + 4 * w0, z0: L[0].z0 - 4 * w0, z1: L[0].z1 + 4 * w0 }, gy, 100);
      L.forEach((l, i) => {
        this._plane(this._tex(this._photo(imgs[i], true, night)), null, l, gy, 110 + i * 10);
        if (l.lines && l.lines.length) {             // borders on their own layer, so they can fade as the view zooms in
          const o = this._plane(this._tex(this._lines(imgs[i], l)), null, l, gy, 115 + i * 10);
          o.userData.hFull = this._fit(l).h;
          this.overlays.push(o);
        }
        this.labels.push(this._label(l, gy, i));
      });
      this.sm.scene.add(this.group);
      return true;
    } catch (e) { console.warn('intro map failed', e); return false; }
  }

  _tex(cv) {
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(4, this.sm.renderer.capabilities.getMaxAnisotropy());
    return t;
  }

  // the photo on a canvas: moonlit tint at night, feathered edges for the inner levels
  _photo(img, feather, night) {
    const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const g = cv.getContext('2d'), W = cv.width, H = cv.height;
    g.drawImage(img, 0, 0);
    if (night) {
      g.globalCompositeOperation = 'multiply'; g.fillStyle = '#8199d2'; g.fillRect(0, 0, W, H);
      g.globalCompositeOperation = 'source-over'; g.fillStyle = 'rgba(4,10,26,0.10)'; g.fillRect(0, 0, W, H);
    }
    if (feather) {                                    // soft edges, so an inner image blends into the one under it
      const f = 0.08;
      g.globalCompositeOperation = 'destination-out';
      const edge = (x0, y0, x1, y1, rx, ry, rw, rh) => {
        const gr = g.createLinearGradient(x0, y0, x1, y1); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
        g.fillStyle = gr; g.fillRect(rx, ry, rw, rh);
      };
      edge(0, 0, W * f, 0, 0, 0, W * f, H); edge(W, 0, W * (1 - f), 0, W * (1 - f), 0, W * f, H);
      edge(0, 0, 0, H * f, 0, 0, W, H * f); edge(0, H, 0, H * (1 - f), 0, H * (1 - f), W, H * f);
      g.globalCompositeOperation = 'source-over';
    }
    return cv;
  }

  // borders in cyan on a transparent canvas the size of the photo; the highlighted state glows
  _lines(img, l) {
    const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const g = cv.getContext('2d'), W = cv.width, H = cv.height, k = W / 2048;
    const sx = W / (l.x1 - l.x0), sz = H / (l.z1 - l.z0), px = (p) => [(p[0] - l.x0) * sx, (p[1] - l.z0) * sz];
    g.lineJoin = 'round'; g.lineCap = 'round';
    for (const pass of [0, 1]) {                      // faint lines first, the highlighted state on top
      for (const ln of l.lines) {
        if (+ln.strong !== pass) continue;
        g.beginPath(); ln.pts.forEach((p, j) => { const [x, y] = px(p); j ? g.lineTo(x, y) : g.moveTo(x, y); });
        if (ln.strong) { g.shadowColor = 'rgba(0,212,255,0.9)'; g.shadowBlur = 10 * k; g.strokeStyle = 'rgba(140,240,255,0.95)'; g.lineWidth = 3 * k; }
        else { g.shadowBlur = 0; g.strokeStyle = 'rgba(0,212,255,0.42)'; g.lineWidth = 1.4 * k; }
        g.stroke();
      }
    }
    return cv;
  }

  _plane(tex, color, r, gy, order) {
    const m = new THREE.MeshBasicMaterial({ map: tex, color: color || 0xffffff, transparent: true, depthTest: false, depthWrite: false, fog: false, toneMapped: false });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(r.x1 - r.x0, r.z1 - r.z0), m);
    mesh.rotation.x = -Math.PI / 2; mesh.position.set((r.x0 + r.x1) / 2, gy, (r.z0 + r.z1) / 2);
    mesh.renderOrder = order; mesh.frustumCulled = false;
    this.group.add(mesh); this.planes.push(mesh);
    return mesh;
  }

  // a name over the map: title and a smaller line, cyan glow, always the same size on screen
  _label(l, gy, i) {
    const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 256;
    const g = cv.getContext('2d');
    g.textAlign = 'center'; g.textBaseline = 'middle';
    const title = l.label.split('').join(String.fromCharCode(8202));                 // letter spacing
    const fit = (txt, px, weight, family) => {                                        // shrink until it fits with a margin
      let s = px; do { g.font = `${weight} ${s}px ${family}`; s -= 4; } while (g.measureText(txt).width > 900 && s > 20);
    };
    g.shadowColor = 'rgba(0,212,255,0.85)'; g.shadowBlur = 18; g.fillStyle = '#ffffff';
    fit(title, 92, 600, '"Space Grotesk", "Inter", system-ui, sans-serif');
    g.fillText(title, 512, 104);
    if (l.sub) {
      g.shadowBlur = 8; g.fillStyle = 'rgba(170,238,255,0.95)';
      fit(l.sub, 44, 500, '"Inter", system-ui, sans-serif'); g.fillText(l.sub, 512, 190);
    }
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this._tex(cv), transparent: true, depthTest: false, depthWrite: false, fog: false, toneMapped: false, opacity: 0 }));
    s.position.set(l.label_xz[0], gy, l.label_xz[1]); s.renderOrder = 200; s.frustumCulled = false;
    s.center.set(0.5, i === 2 ? -0.35 : 0.5);         // the site's name sits just above the site, not on it
    this.group.add(s);
    return s;
  }

  /** Altitude above sea level that fits rectangle r (glTF metres) in the view, looking straight down. */
  _fit(r, zoom = 1) {
    const cam = this.sm.camera, tv = Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2);
    const w = Math.abs(r.x1 - r.x0) * zoom, h = Math.abs(r.z1 - r.z0) * zoom;
    return { x: (r.x0 + r.x1) / 2, z: (r.z0 + r.z1) / 2, h: Math.max(h / 2 / tv, w / 2 / (tv * cam.aspect)) };
  }

  /**
   * Key poses over time: country, slow drift, state, slow drift, site, then the hand-over point of the descent.
   * The map is north-up until the state; while zooming to the site it turns to the heading of the descent.
   * @param {THREE.Vector3} handoff where the descent starts (IntroFlight's first Bezier point)
   * @param {THREE.Vector3} lookSite what the descent looks at first
   */
  plan(handoff, lookSite) {
    const L = this.data.levels, c = this.cues, gy = this.data.ground_y;
    this.keys = [
      { t: 0, ...this._fit(L[0].focus, 1.12) },
      { t: c.state - 1.0, ...this._fit(L[0].focus, 1.0) },
      { t: c.state + 1.6, ...this._fit(L[1].focus, 1.0) },
      { t: c.site + 0.2, ...this._fit(L[1].focus, 0.88) },
      { t: c.descent - 1.8, ...this._fit(L[2].focus) },
      { t: c.descent, x: handoff.x, z: handoff.z, h: handoff.y - gy },
    ];
    const dx = lookSite.x - handoff.x, dz = lookSite.z - handoff.z;
    this.heading = Math.hypot(dx, dz) > 1e-3 ? Math.atan2(dx, -dz) : 0;   // 0 = north, +pi/2 = east
    this.labelWin = [[c.country - 1.4, c.state + 0.4], [c.state + 0.6, c.site + 1.6], [c.site + 2.0, c.descent - 0.2]];
  }

  /** Camera pose at time t (seconds): fills pos, look and up. The last segment tilts toward lookSite. */
  pose(t, pos, look, up, lookSite) {
    const K = this.keys, gy = this.data.ground_y;
    let i = 0; while (i < K.length - 2 && t > K[i + 1].t) i++;
    const a = K[i], b = K[i + 1], u = smooth(a.t, b.t, t);
    const h = Math.exp(Math.log(a.h) + (Math.log(b.h) - Math.log(a.h)) * u);
    let x, z;
    const r = b.h / a.h;
    if (Math.abs(1 - r) > 0.03) {                    // zoom toward the one ground point that stays still on screen
      const px = (b.x - a.x * r) / (1 - r), pz = (b.z - a.z * r) / (1 - r);
      x = px + (a.x - px) * h / a.h; z = pz + (a.z - pz) * h / a.h;
    } else { x = a.x + (b.x - a.x) * u; z = a.z + (b.z - a.z) * u; }
    pos.set(x, gy + h, z);
    // screen-up direction on the ground: north, turning to the descent's heading between the state and the site
    const yaw = this.heading * smooth(K[3].t, K[4].t, t);
    up.set(Math.sin(yaw), 0, -Math.cos(yaw));
    const d = this._d || (this._d = new THREE.Vector3()); d.set(0, -1, 0);
    if (i === K.length - 2) {
      const to = this._to || (this._to = new THREE.Vector3()); to.copy(lookSite).sub(pos).normalize();
      d.lerp(to, smooth(0.15, 1, u)).normalize();
    }
    look.copy(pos).addScaledVector(d, 100);
    return h;
  }

  /** Label and border fades for time t at altitude h; labels keep the same size on screen. */
  update(t, h) {
    this.setOpacity(smooth(this.fadeBottom, this.fadeTop, h));
    const cam = this.sm.camera, groundW = 2 * h * Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2) * cam.aspect;
    const w = Math.min(h * 0.55, groundW * 0.8);      // narrow phone screens: never wider than the view
    this.labels.forEach((s, i) => {
      const [t0, t1] = this.labelWin[i];
      s.material.opacity = this.opacity * smooth(t0, t0 + 0.8, t) * (1 - smooth(t1 - 0.8, t1, t));
      s.visible = s.material.opacity > 0.01;
      s.scale.set(w, w / 4, 1);
      // keep the words on screen: a label near the edge of a narrow view slides inwards (the view looks straight down)
      const v = this._v || (this._v = new THREE.Vector3()); v.copy(s.position).project(cam);
      const half = (w * 0.45) / (groundW / 2), over = Math.max(0, Math.abs(v.x) + half - 0.96);
      s.center.x = 0.5 + Math.sign(v.x) * over * (groundW / 2) / w;
    });
    this.overlays.forEach((o) => { o.material.opacity = this.opacity * smooth(0.06, 0.2, h / o.userData.hFull); });
  }

  setOpacity(o) {
    this.opacity = o;
    this.planes.forEach((p) => { if (!this.overlays.includes(p)) p.material.opacity = o; });
    this.group.visible = o > 0.01;
  }

  dispose() {
    this.sm.scene.remove(this.group);
    this.group.traverse((o) => { if (o.material) { if (o.material.map) o.material.map.dispose(); o.material.dispose(); } if (o.geometry) o.geometry.dispose(); });
  }
}
