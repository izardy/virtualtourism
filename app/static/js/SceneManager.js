// SceneManager: renderer, camera rig, lights, night/day atmosphere, render loop.
import * as THREE from 'three';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';

export class SceneManager {
  constructor(container) {
    this.container = container;
    this.isMobile = /Android|iPhone|iPad|iPod|Mobi/i.test(navigator.userAgent) || (('ontouchstart' in window) && Math.min(screen.width, screen.height) < 900);
    this.maxPixelRatio = this.isMobile ? 1.5 : 2;

    this.renderer = new THREE.WebGLRenderer({ antialias: !this.isMobile, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.maxPixelRatio));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.05;
    container.appendChild(this.renderer.domElement);

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(72, 1, 0.1, 700);
    // rig = the player's body (position + yaw). camera = the head (pitch, eye height, XR pose).
    this.rig = new THREE.Group();
    this.rig.add(this.camera);
    this.scene.add(this.rig);

    this.hemi = new THREE.HemisphereLight(0x9fb8ff, 0x1c2a1c, 0.6);
    this.sun = new THREE.DirectionalLight(0xbfd8ff, 1.0);
    this.sun.position.set(150, 110, -25);
    // the visitor's head lamp: a fairly narrow beam with a soft edge, from the forehead, aimed a little down so its pool
    // of light shows on the ground ahead
    this.torch = new THREE.SpotLight(0xffe2b8, 0, 34, Math.PI / 5.2, 0.75, 1.5);
    this.torch.position.set(0, 0.08, 0);
    this.torch.target.position.set(0, -0.9, -6);
    this.camera.add(this.torch, this.torch.target);
    this.scene.add(this.hemi, this.sun);

    this.fireflies = this._makeFireflies();
    this.rig.add(this.fireflies);
    this.moonDir = new THREE.Vector3(150, 110, -25).normalize();       // over the sea (east)
    this.moon = this._makeMoon();
    this.scene.add(this.moon);
    this.env = { night: null, day: null };

    this.updaters = [];
    this.clock = new THREE.Clock();
    this.renderFn = () => this.renderer.render(this.scene, this.camera);
    this.night = true;
    this.setNight(true);
    this.resize();
    window.addEventListener('resize', () => this.resize());
    window.addEventListener('orientationchange', () => setTimeout(() => this.resize(), 250));
    this.renderer.setAnimationLoop(() => this._tick());

    // simple frame-time statistics for the adaptive quality check
    this.frameTimes = [];
  }

  onUpdate(fn) { this.updaters.push(fn); }

  resize() {
    const w = this.container.clientWidth || window.innerWidth, h = this.container.clientHeight || window.innerHeight;
    this.renderer.setSize(w, h);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    if (this.onResize) this.onResize(w, h);
  }

  setQuality(pixelRatio, fireflies) {
    this.renderer.setPixelRatio(pixelRatio);
    this.fireflies.visible = fireflies;
    this.resize();
  }

  setNight(on) {
    this.night = on;
    const e = this.env[on ? 'night' : 'day'];
    if (on) {
      this.scene.background = e ? e.bg : new THREE.Color(0x050b16);
      this.scene.backgroundIntensity = 0.22;
      this.scene.environment = e ? e.pmrem : null;
      this.scene.fog = new THREE.FogExp2(0x060d18, 0.014);
      this.hemi.color.set(0x8fa8e8); this.sun.color.set(0xa9c6ff);   // moonlight
      this._base = { hemi: 0.10, sun: 0.42, env: 0.07, torch: 55 };
      this.renderer.toneMappingExposure = 0.95;
    } else {
      this.scene.background = e ? e.bg : new THREE.Color(0x8ec7e6);
      this.scene.backgroundIntensity = 1.0;
      this.scene.environment = e ? e.pmrem : null;                     // the puresky HDRI has a strong sun
      this.scene.fog = new THREE.FogExp2(0xa9c4d8, 0.0035);
      this.hemi.color.set(0xdff1ff); this.sun.color.set(0xfff2d6);
      this._base = { hemi: 0.45, sun: 1.9, env: 0.55, torch: 0 };
      this.renderer.toneMappingExposure = 0.9;
    }
    this.moon.visible = on;
    this.fireflies.material.opacity = on ? 0.9 : 0;
    this._applyLights();
  }

  /**
   * How enclosed the visitor is: 0 in the open, about 0.6 under a veranda roof, 1 in a closed room or tunnel. There
   * are no shadows, so without this the moon and sky light rooms and tunnels as brightly as the open ground.
   */
  setIndoor(c) { this._indoorTarget = Math.max(0, Math.min(1, c)); }

  /** The visitor's head lamp on or off (HUD button "Lamp", key L). */
  setLamp(on) { this.lampOn = on; this._applyLights(); }

  /** Dim the lamp without switching it off (1 = full, 0 = dark): the flicker of Haunting.js. */
  setLampFlicker(v) { this.lampFlicker = v; this._applyLights(); }

  _applyLights() {
    const b = this._base, c = this._indoor || 0;
    if (!b) return;
    this.sun.intensity = b.sun * (1 - 0.9 * c);
    this.hemi.intensity = b.hemi * (1 - 0.75 * c);
    this.scene.environmentIntensity = b.env * (1 - 0.7 * c);
    this.torch.intensity = (this.lampOn === false ? 0
      : this.night ? b.torch * (1 + 0.25 * c) : 45 * Math.max(0, c - 0.75) / 0.25) * (this.lampFlicker ?? 1);  // by day only in closed rooms and tunnels
  }

  /** Load the night and day sky maps (equirectangular .hdr). Falls back to flat colours until they arrive. */
  async loadEnvironments(nightUrl, dayUrl) {
    const pm = new THREE.PMREMGenerator(this.renderer);
    const load = async (url) => {
      const tex = await new RGBELoader().loadAsync(url);
      tex.mapping = THREE.EquirectangularReflectionMapping;
      return { bg: tex, pmrem: pm.fromEquirectangular(tex).texture };
    };
    try { this.env.night = await load(nightUrl); } catch (e) { console.warn('night sky failed', e); }
    try { this.env.day = await load(dayUrl); } catch (e) { console.warn('day sky failed', e); }
    pm.dispose();
    this.setNight(this.night);
  }

  _makeMoon() {
    const c = document.createElement('canvas'); c.width = c.height = 256;
    const g = c.getContext('2d'), grd = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    grd.addColorStop(0, 'rgba(255,255,246,1)'); grd.addColorStop(0.16, 'rgba(250,250,235,1)'); grd.addColorStop(0.2, 'rgba(210,225,255,.55)');
    grd.addColorStop(0.45, 'rgba(150,185,255,.16)'); grd.addColorStop(1, 'rgba(150,185,255,0)');
    g.fillStyle = grd; g.fillRect(0, 0, 256, 256);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, depthTest: false, fog: false, toneMapped: false }));
    s.scale.setScalar(110); s.renderOrder = -1; s.frustumCulled = false;
    return s;
  }

  _makeFireflies() {
    const n = 90, pos = new Float32Array(n * 3);
    this._ffSeed = [];
    for (let i = 0; i < n; i++) {
      this._ffSeed.push({ a: Math.random() * 6.28, r: 3 + Math.random() * 24, y: 0.4 + Math.random() * 3.2, s: 0.2 + Math.random() * 0.5 });
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const c = document.createElement('canvas'); c.width = c.height = 32;
    const ctx = c.getContext('2d'); const grd = ctx.createRadialGradient(16, 16, 0, 16, 16, 16);
    grd.addColorStop(0, 'rgba(210,245,255,1)'); grd.addColorStop(0.4, 'rgba(0,212,255,.5)'); grd.addColorStop(1, 'rgba(0,212,255,0)');
    ctx.fillStyle = grd; ctx.fillRect(0, 0, 32, 32);
    const m = new THREE.PointsMaterial({ size: 0.2, map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.9 });
    const pts = new THREE.Points(g, m);
    pts.frustumCulled = false;
    return pts;
  }

  _updateFireflies(t) {
    if (!this.fireflies.visible || !this.night) return;
    const p = this.fireflies.geometry.attributes.position;
    for (let i = 0; i < this._ffSeed.length; i++) {
      const s = this._ffSeed[i], a = s.a + t * s.s * 0.3;
      p.setXYZ(i, Math.cos(a) * s.r, s.y + Math.sin(t * s.s + i) * 0.5, Math.sin(a) * s.r);
    }
    p.needsUpdate = true;
  }

  _tick() {
    const dt = Math.min(this.clock.getDelta(), 0.1), t = this.clock.elapsedTime;
    const goal = this._indoorTarget || 0, cur = this._indoor || 0;            // eyes adjust over about a second
    if (Math.abs(goal - cur) > 0.002) { this._indoor = cur + (goal - cur) * Math.min(1, dt * 2.5); this._applyLights(); }
    this.frameTimes.push(dt); if (this.frameTimes.length > 240) this.frameTimes.shift();
    for (const fn of this.updaters) fn(dt, t);
    if (this.moon.visible) this.moon.position.copy(this.camera.getWorldPosition(this._wp || (this._wp = new THREE.Vector3()))).addScaledVector(this.moonDir, 420);
    this._updateFireflies(t);
    this.renderFn();
  }

  averageFps() {
    if (this.frameTimes.length < 30) return 60;
    return 1 / (this.frameTimes.reduce((a, b) => a + b, 0) / this.frameTimes.length);
  }
}
