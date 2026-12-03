// Radar: a small round map in the corner (GTA San Andreas style). The map turns with the view, the visitor's arrow
// stays in the middle pointing up, "N" rides on the rim, the stories are numbered dots (dimmed once heard, the next
// guided-tour stop rings), and a waypoint picked in the Places drawer shows as a red cross. Anything out of range is
// pinned to the rim in its direction.
//
// The map picture is taken once, while the viewer starts: an orthographic camera looks straight down on the whole
// model under plain white light, and the pixels are toned to the night palette on a 2D canvas. So it always matches
// the model, works for any destination and needs no download. Drawing each frame is a rotated drawImage on a small
// 2D canvas, about 20 times a second.
import * as THREE from 'three';

const TAU = Math.PI * 2;

export class Radar {
  /**
   * @param {SceneManager} sm @param {object} world the loaded model (walkables, chunks, root)
   * @param {HTMLCanvasElement} canvas the radar's canvas (its CSS size decides the drawing size)
   * @param {{range?: number}} opts range = metres from the centre to the rim
   */
  constructor(sm, world, canvas, opts = {}) {
    this.sm = sm; this.world = world; this.cv = canvas; this.g = canvas.getContext('2d');
    this.range = opts.range || 65;
    this.hotspots = []; this.visited = new Set(); this.next = -1;
    this.waypoint = null; this.onArrive = null;
    this.visible = true; this._t = 0;
    this._dir = new THREE.Vector3(); this._eye = new THREE.Vector3();
  }

  /** Take the top-down picture of the model. Call once after the model is in the scene, before markers are added. */
  bake(px = 1024) {
    const { scene, renderer, hemi, sun, torch, fireflies, moon } = this.sm;
    const box = new THREE.Box3();
    (this.world.walkables.length ? this.world.walkables : [this.world.root]).forEach((o) => box.expandByObject(o));
    const c = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3());
    const half = Math.max(size.x, size.z) / 2 + 10;
    const cam = new THREE.OrthographicCamera(-half, half, half, -half, 1, size.y + 800);
    cam.position.set(c.x, box.max.y + 300, c.z); cam.up.set(0, 0, -1); cam.lookAt(c.x, box.min.y, c.z);   // north at the top

    // plain, even light from above; no fog, sky, lamp or fireflies
    const keep = { fog: scene.fog, bg: scene.background, env: scene.environment, hemi: hemi.intensity, hc: hemi.color.clone(),
      hg: hemi.groundColor.clone(), sun: sun.intensity, sc: sun.color.clone(), sp: sun.position.clone(), torch: torch.intensity,
      ff: fireflies.visible, moon: moon.visible, chunks: (this.world.chunks || []).map((k) => k.visible), tm: renderer.toneMapping };
    scene.fog = null; scene.background = new THREE.Color(0x0a192f); scene.environment = null;
    hemi.color.set(0xffffff); hemi.groundColor.set(0x8a8a8a); hemi.intensity = 2.2;
    sun.color.set(0xffffff); sun.intensity = 1.6; sun.position.set(c.x + 60, box.max.y + 400, c.z + 40);
    torch.intensity = 0; fireflies.visible = false; moon.visible = false;
    (this.world.chunks || []).forEach((k) => { k.visible = true; });
    const rt = new THREE.WebGLRenderTarget(px, px); rt.texture.colorSpace = THREE.SRGBColorSpace;
    renderer.setRenderTarget(rt); renderer.render(scene, cam); renderer.setRenderTarget(null);
    const buf = new Uint8Array(px * px * 4);
    renderer.readRenderTargetPixels(rt, 0, 0, px, px, buf);
    rt.dispose();
    scene.fog = keep.fog; scene.background = keep.bg; scene.environment = keep.env;
    hemi.intensity = keep.hemi; hemi.color.copy(keep.hc); hemi.groundColor.copy(keep.hg);
    sun.intensity = keep.sun; sun.color.copy(keep.sc); sun.position.copy(keep.sp); torch.intensity = keep.torch;
    fireflies.visible = keep.ff; moon.visible = keep.moon;
    (this.world.chunks || []).forEach((k, i) => { k.visible = keep.chunks[i]; });

    // to a canvas, flipped (GL rows start at the bottom) and toned: low saturation, blue shadows, a little cyan
    const map = document.createElement('canvas'); map.width = map.height = px;
    const mg = map.getContext('2d'), img = mg.createImageData(px, px), d = img.data;
    for (let y = 0; y < px; y++) {
      for (let x = 0; x < px; x++) {
        const s = ((px - 1 - y) * px + x) * 4, t = (y * px + x) * 4;
        const r = buf[s], gg = buf[s + 1], b = buf[s + 2], l = 0.3 * r + 0.59 * gg + 0.11 * b;
        const k = 0.45;                                                          // keep 45 % of the colour
        d[t] = (l + (r - l) * k) * 0.78 + 6; d[t + 1] = (l + (gg - l) * k) * 0.86 + 14; d[t + 2] = (l + (b - l) * k) * 0.92 + 34;
        d[t + 3] = 255;
      }
    }
    mg.putImageData(img, 0, 0);
    this.map = map; this.mapRect = { x0: c.x - half, z0: c.z - half, size: 2 * half }; this.ppm = px / (2 * half);
  }

  setHotspots(list) { this.hotspots = list.map((h, i) => ({ i, x: h.position[0], z: h.position[2], title: h.title })); }
  setVisited(set) { this.visited = set; }
  /** Highlight the guided tour's next stop (index into the hotspots), or -1. */
  setNext(i) { this.next = i; }
  setWaypoint(x, z, label) { this.waypoint = { x, z, label }; this._arrived = false; }
  clearWaypoint() { this.waypoint = null; }

  /** Distance in metres from the visitor to the waypoint (horizontal), or null. */
  waypointDistance() {
    if (!this.waypoint) return null;
    this.sm.camera.getWorldPosition(this._eye);
    return Math.hypot(this.waypoint.x - this._eye.x, this.waypoint.z - this._eye.z);
  }

  update(dt) {
    const now = performance.now(); if (now - this._t < 45) return; this._t = now;   // about 20 a second, by the wall clock
    const cam = this.sm.camera;
    cam.getWorldPosition(this._eye); cam.getWorldDirection(this._dir);
    const px = this._eye.x, pz = this._eye.z;
    if (Math.hypot(this._dir.x, this._dir.z) > 1e-3) this.yaw = Math.atan2(-this._dir.x, -this._dir.z);
    const yaw = this.yaw || 0;
    if (this.waypoint) {
      this._wd = Math.hypot(this.waypoint.x - px, this.waypoint.z - pz);
      if (this._wd < 5 && !this._arrived) { this._arrived = true; const w = this.waypoint; this.waypoint = null; if (this.onArrive) this.onArrive(w); }
    }
    if (!this.visible || !this.map) return;
    this._draw(px, pz, yaw);
  }

  _draw(px, pz, yaw) {
    const cv = this.cv, g = this.g, dpr = Math.min(window.devicePixelRatio || 1, 2);
    const css = cv.clientWidth || 140, S = Math.round(css * dpr);
    if (cv.width !== S) { cv.width = cv.height = S; }
    const R = S / 2, rim = R - 2 * dpr, inner = rim - 3 * dpr, k = inner / this.range;   // pixels per metre on the radar
    g.clearRect(0, 0, S, S);
    g.save();
    g.beginPath(); g.arc(R, R, inner, 0, TAU); g.clip();
    g.fillStyle = '#081426'; g.fillRect(0, 0, S, S);
    // the map, turned so the view direction points up, centred on the visitor
    g.save();
    g.translate(R, R); g.rotate(yaw); g.scale(k / this.ppm, k / this.ppm);
    g.translate(-(px - this.mapRect.x0) * this.ppm, -(pz - this.mapRect.z0) * this.ppm);
    g.imageSmoothingEnabled = true; g.drawImage(this.map, 0, 0);
    g.restore();
    // a soft view cone ahead
    const cone = g.createRadialGradient(R, R, 0, R, R, inner * 0.9);
    cone.addColorStop(0, 'rgba(0,212,255,0.22)'); cone.addColorStop(1, 'rgba(0,212,255,0)');
    g.fillStyle = cone; g.beginPath(); g.moveTo(R, R); g.arc(R, R, inner * 0.9, -Math.PI / 2 - 0.55, -Math.PI / 2 + 0.55); g.closePath(); g.fill();
    // inner shade toward the edge
    const vig = g.createRadialGradient(R, R, inner * 0.6, R, R, inner);
    vig.addColorStop(0, 'rgba(4,10,22,0)'); vig.addColorStop(1, 'rgba(4,10,22,0.55)');
    g.fillStyle = vig; g.fillRect(0, 0, S, S);
    g.restore();

    // world (x, z) to radar pixels; beyond the rim it is pinned to the edge
    const cos = Math.cos(yaw), sin = Math.sin(yaw);
    const toRadar = (x, z, edge) => {
      const dx = (x - px) * k, dz = (z - pz) * k;
      let u = dx * cos - dz * sin, v = dx * sin + dz * cos;
      const r = Math.hypot(u, v), out = r > edge;
      if (out) { u *= edge / r; v *= edge / r; }
      return [R + u, R + v, out];
    };

    // rim
    g.lineWidth = 2 * dpr; g.strokeStyle = 'rgba(0,212,255,0.75)';
    g.shadowColor = 'rgba(0,212,255,0.6)'; g.shadowBlur = 6 * dpr;
    g.beginPath(); g.arc(R, R, rim - dpr, 0, TAU); g.stroke(); g.shadowBlur = 0;

    // stories
    const font = (w, s) => `${w} ${Math.round(s * dpr)}px Inter, system-ui, sans-serif`;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const h of this.hotspots) {
      const [x, y, out] = toRadar(h.x, h.z, inner - 7 * dpr);
      const seen = this.visited.has(h.i), nxt = h.i === this.next, rr = (out ? 5.5 : 7.5) * dpr;
      if (nxt) {
        const pulse = 0.5 + 0.5 * Math.sin(performance.now() / 260);
        g.strokeStyle = `rgba(255,255,255,${0.5 + 0.5 * pulse})`; g.lineWidth = 2 * dpr;
        g.beginPath(); g.arc(x, y, rr + (3 + 2 * pulse) * dpr, 0, TAU); g.stroke();
      }
      g.fillStyle = seen && !nxt ? 'rgba(0,150,185,0.55)' : 'rgba(0,212,255,0.95)';
      g.beginPath(); g.arc(x, y, rr, 0, TAU); g.fill();
      if (!out) { g.fillStyle = seen && !nxt ? 'rgba(10,25,47,0.8)' : '#0a192f'; g.font = font(700, 9); g.fillText(String(h.i + 1), x, y + 0.5 * dpr); }
    }

    // waypoint: a red cross (GTA style), on the rim when out of range
    if (this.waypoint) {
      const [x, y] = toRadar(this.waypoint.x, this.waypoint.z, inner - 7 * dpr), a = 5 * dpr;
      g.lineCap = 'round';
      g.strokeStyle = '#0a192f'; g.lineWidth = 5 * dpr;
      g.beginPath(); g.moveTo(x - a, y - a); g.lineTo(x + a, y + a); g.moveTo(x + a, y - a); g.lineTo(x - a, y + a); g.stroke();
      g.strokeStyle = '#ff4d5e'; g.lineWidth = 2.6 * dpr;
      g.beginPath(); g.moveTo(x - a, y - a); g.lineTo(x + a, y + a); g.moveTo(x + a, y - a); g.lineTo(x - a, y + a); g.stroke();
    }

    // the visitor: an arrow pointing up
    g.save(); g.translate(R, R);
    g.shadowColor = 'rgba(0,212,255,0.9)'; g.shadowBlur = 6 * dpr;
    g.fillStyle = '#ffffff'; g.strokeStyle = '#0a192f'; g.lineWidth = 1.5 * dpr;
    const s = dpr;
    g.beginPath(); g.moveTo(0, -9 * s); g.lineTo(6.5 * s, 7 * s); g.lineTo(0, 3.5 * s); g.lineTo(-6.5 * s, 7 * s); g.closePath();
    g.fill(); g.shadowBlur = 0; g.stroke();
    g.restore();

    // N on the rim, where north is
    const nx = R + Math.sin(yaw) * (rim - 1 * dpr), ny = R - Math.cos(yaw) * (rim - 1 * dpr);
    g.fillStyle = '#0a192f'; g.beginPath(); g.arc(nx, ny, 7.5 * dpr, 0, TAU); g.fill();
    g.strokeStyle = 'rgba(0,212,255,0.85)'; g.lineWidth = 1.2 * dpr; g.stroke();
    g.fillStyle = '#ffffff'; g.font = font(700, 10); g.fillText('N', nx, ny + 0.5 * dpr);
  }
}
