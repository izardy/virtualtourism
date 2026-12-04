// Haunting: rare, unpredictable "night folklore" effects for free walks at night: footsteps that follow you, whispers
// behind you, knocking, a creaking door, the night going quiet, the lamp dimming, a pale figure seen far off that
// is gone when you come close, the Headless Sentinel standing 5 m away for a moment between two falters of the lamp,
// and a soldier mannequin whose head turns to watch you while you are not looking (the
// model's anim_mannequin_head_<n> nodes; it only ever moves unseen, and turns back once you have left).
//
// They are staged effects inspired by the local legend of Bukit Hantu (Ghost Hill), and the viewer says so (help text).
// Rules: rare (about one every 2 minutes, after a quiet start), never over the narration, the tour stops, the
// opening flight or a story panel, and nothing that mimics the suffering of the people held here: no screams, no gore.
// Something to see comes at least every third effect outdoors (the figure, the Sentinel or a mannequin), so a visit is
// not only sounds; where no place for it is found the night just goes quiet, and it is tried again later.
//
// Everything is made in the browser: sounds are synthesised with Web Audio (no audio files, no licences) and the
// figure is a soft silhouette painted on a canvas. A director (update()) owns the timing; each effect is a small
// object with update(dt) -> true when it is finished. Debug: ?haunt=fast (events within seconds), ?haunt=0 (off),
// and window.__vt.haunt.trigger('footsteps' | 'whisper' | 'knock' | 'creak' | 'hush' | 'sighting' | 'flicker').
import * as THREE from 'three';

const rnd = (a, b) => a + Math.random() * (b - a);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

export class Haunting {
  /**
   * @param {{sm, move, cam, amb, world, allowed: () => boolean, mode?: 'normal'|'fast'}} o
   *   allowed(): false while the narration, a story panel, the tour stops, the intro or the day mode is on.
   */
  constructor({ sm, move, cam, amb, world, allowed, mode = 'normal', ghost = null }) {
    Object.assign(this, { sm, move, cam, amb, allowedFn: allowed });
    this.ghostCfg = ghost; this.ghost = null; this.sentinelNext = 0;   // the Headless Sentinel: loaded at the first night, then at most once every 8 minutes
    this.enabled = true;
    this.fast = mode === 'fast';
    this.reduced = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.cur = null; this.count = 0; this.last = '';
    this.sinceSeen = 0; this.retrySeen = false; this.seenTries = 0;   // effects since something was last seen; a seen effect that found no place
    this.cool = this.fast ? 6 : rnd(60, 100);                       // a quiet start
    this.needWalk = this.fast ? 0 : 40;                              // metres walked before the first event
    this.walked = 0; this.speed = 0; this.trail = [];
    this.ctx = null; this.fig = null; this.hushT = 0; this.errors = 0; this._fk = null;      // _fk: seconds into a lamp dip
    this._prev = new THREE.Vector3().copy(move.pos);
    this._v = new THREE.Vector3(); this._w = new THREE.Vector3(); this._u = new THREE.Vector3();
    this._ray = new THREE.Raycaster();
    // what can hide a figure: walls, floors and terrain, and the thin walls and roofs the model bakes as decoration
    this._solids = [...(world.colliders || []), ...(world.walkables || [])];
    world.root.traverse((o) => { if (o.isMesh && !o.isInstancedMesh && /^deco_twin_/.test(o.name || '')) this._solids.push(o); });
    // and the trees (Poly Haven meshes, some instanced): a figure "seen" through a canopy was in fact hidden by it
    world.root.traverse((o) => { if (o.isMesh && /tree/i.test(o.name || '') && !this._solids.includes(o)) this._solids.push(o); });
    // mannequin heads the model keeps as their own nodes (twin_build.py: anim_mannequin_head_<n>, origin at the neck)
    this.heads = [];
    world.root.traverse((o) => {
      if (!/^anim_mannequin_head_\d+$/.test(o.name || '') || (o.parent && /^anim_mannequin_head_/.test(o.parent.name || ''))) return;   // not its per-material child meshes
      const pos = o.getWorldPosition(new THREE.Vector3()), q0 = o.quaternion.clone();
      const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(o.getWorldQuaternion(new THREE.Quaternion()));   // Blender -y = glTF +z
      this.heads.push({ o, pos, q0, yaw0: Math.atan2(fwd.x, fwd.z), turned: false });
    });
  }

  /** The nearest mannequin head within `r` metres of the visitor, or null. */
  _nearHead(r) {
    let best = null, bd = r; const p = this.move.pos;
    for (const hd of this.heads) { const d = Math.hypot(hd.pos.x - p.x, hd.pos.z - p.z); if (d < bd) { bd = d; best = hd; } }
    return best;
  }

  /** Turn a head about the vertical to look at the visitor (at most `lim` radians from where it faces). */
  _aimHead(hd, lim = 1.3) {
    this.sm.camera.getWorldPosition(this._u);
    let d = Math.atan2(this._u.x - hd.pos.x, this._u.z - hd.pos.z) - hd.yaw0;
    d = Math.atan2(Math.sin(d), Math.cos(d)); d = clamp(d, -lim, lim);
    hd.o.quaternion.setFromAxisAngle(this._w.set(0, 1, 0), d).multiply(hd.q0); hd.turned = true;
  }

  /** Heads left turned by an effect that ended go back to how they stood, but only while nobody is looking at them. */
  _restoreHeads() {
    for (const hd of this.heads) {
      if (hd.turned && !hd.hold && !(this._inView(hd.pos, 1.05) && this._clear(hd.pos, 0))) { hd.o.quaternion.copy(hd.q0); hd.turned = false; }
    }
  }

  // ------------------------------------------------------------------ director
  setEnabled(on) { this.enabled = on; if (!on) this._abort(); }

  update(dt) {
    if (this.errors > 3) return;
    try {
      this._track(dt);
      if (this._audio()) this._listener();
      if (this.hushT > 0 && (this.hushT -= dt) <= 0) this.amb.setHush(1);
      if (this._fk !== null) { this._fk += dt; this._dim(this._fk); if (this._fk > 2.8) this._fk = null; }
      if (this.heads.length && (this._hr = (this._hr || 0) - dt) <= 0) { this._hr = 0.5; this._restoreHeads(); }
      const ok = this.enabled && this.allowedFn();
      if (ok && !this._ghostP && this.ghostCfg && this.ghostCfg.url) this._ghostP = this._loadGhost();   // fetch it quietly, once
      if (this.cur) {
        if (!ok) { this._abort(); return; }                          // the story or the tour needs the stage
        if (this.cur.update(dt)) this._finish();
        return;
      }
      if (!ok) return;
      if (this.walked < this.needWalk) return;
      if ((this.cool -= dt) <= 0) this._start(this._choose());
    } catch (e) { this.errors++; console.warn('haunting', e); this._abort(); }
  }

  /** Start an effect by name now, ignoring the timers (for testing and for ?haunt=fast). */
  trigger(name) { this._abort(); this._audio(); this._start(name); return this.cur ? this.cur.name : null; }

  status() { return { enabled: this.enabled, fast: this.fast, cooldown: Math.round(this.cool), event: this.cur && this.cur.name, count: this.count, walked: Math.round(this.walked) }; }

  _choose() {
    const indoor = (this.sm._indoor || 0) > 0.55, quiet = !this.ctx || this.amb.muted;
    const W = indoor
      ? { footsteps: 2, whisper: 2.5, knock: 3, creak: 2, flicker: 2, hush: 0.5 }
      : { footsteps: 3, whisper: 2, knock: 1, creak: 0.3, flicker: 1, hush: 1.5, sighting: this.count >= 1 || this.fast ? 2.5 : 0,
          mannequin: this._nearHead(16) ? 4 : 0,
          sentinel: this.ghost && performance.now() > this.sentinelNext && !this.reduced && (this.count >= 1 || this.fast) ? 1.6 : 0 };
    if (quiet) for (const k of Object.keys(W)) if (k !== 'sighting' && k !== 'flicker' && k !== 'mannequin' && k !== 'sentinel') delete W[k];   // sound off: only what can be seen
    if (this.reduced || this.sm.lampOn === false || !this.sm.night) delete W.flicker;
    // something to see, not only to hear: after two effects with nothing seen (or when a sighting found no place and is
    // retried), outdoors the next one is a sighting, the Sentinel or a mannequin whenever one of them is possible
    const SEEN = ['sighting', 'sentinel', 'mannequin'];
    if (!indoor && (this.retrySeen || this.sinceSeen >= 2) && SEEN.some((k) => W[k] > 0)) for (const k of Object.keys(W)) if (!SEEN.includes(k)) delete W[k];
    if (Object.keys(W).filter((k) => W[k] > 0).length > 1) delete W[this.last];
    const keys = Object.keys(W).filter((k) => W[k] > 0);
    if (!keys.length) return 'whisper';
    let r = Math.random() * keys.reduce((s, k) => s + W[k], 0);
    for (const k of keys) { if ((r -= W[k]) <= 0) return k; }
    return keys[0];
  }

  _start(name) {
    const make = EVENTS[name]; if (!make) return;
    this.cur = make(this); this.cur.name = name; this.last = name; this.count++;
  }

  _finish() {
    const name = this.cur && this.cur.name, fizzled = this.cur && this.cur.fizzled;     // fizzled: no spot found, try again soon
    const seen = this.cur && this.cur.shown, wantSeen = ['sighting', 'sentinel', 'mannequin'].includes(name);
    if (seen) { this.sinceSeen = 0; this.retrySeen = false; this.seenTries = 0; }
    else if (wantSeen && fizzled) this.retrySeen = ++this.seenTries < 3;            // no place here: try again a little later, twice
    else if (!fizzled) { this.sinceSeen++; this.seenTries = 0; }
    this._cleanup(); this.cur = null;
    this.cool = fizzled ? (this.fast ? 4 : this.retrySeen ? rnd(25, 45) : rnd(12, 25)) : this.fast ? rnd(10, 18) : rnd(80, 170) + (name === 'sighting' ? 60 : 0);
  }

  _abort() { if (this.cur) { this._cleanup(); this._silence(); this.cur = null; this.cool = Math.max(this.cool, this.fast ? 8 : 30); } }

  _cleanup() {
    if (this.cur && this.cur.end) this.cur.end();
    this.sm.setLampFlicker(1); this._fk = null; this._unhush();
    if (this.fig) this.fig.visible = false;
  }

  /** Cut every sound still ringing from an effect that was stopped (day mode, a story starting): fade the old output out
   *  at once and give later effects a fresh one, so a scheduled whisper tail or low swell cannot come back. */
  _silence() {
    if (!this.ctx || !this.out) return;
    const old = [this.out, this.revIn, this._rg, this.rev], t = this.ctx.currentTime;
    for (const g of [this.out, this.revIn]) { g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(0, t, 0.04); }   // the direct sound and what feeds the reverb
    setTimeout(() => old.forEach((n) => { try { n.disconnect(); } catch (_) { /* gone */ } }), 2500);                 // the old reverb tail dies with it
    this._chain();
  }

  _hush(level, seconds) { this.amb.setHush(level); this.hushT = seconds; }
  _unhush() { this.amb.setHush(1); this.hushT = 0; }
  _flickerStart() { if (!this.reduced && this.sm.night && this.sm.lampOn !== false) this._fk = 0; }

  // ------------------------------------------------------------------ the visitor's movement
  _track(dt) {
    const p = this.move.pos, d = Math.hypot(p.x - this._prev.x, p.z - this._prev.z);
    if (d > 4) { this._prev.copy(p); this.trail.length = 0; return; }                     // a teleport: start a new trail
    this.speed += (d / Math.max(dt, 1e-3) - this.speed) * Math.min(1, dt * 4);
    this.walked += d;
    const last = this.trail[this.trail.length - 1];
    if (!last || Math.hypot(p.x - last.x, p.z - last.z) >= 0.3) { this.trail.push({ x: p.x, y: p.y, z: p.z }); if (this.trail.length > 160) this.trail.shift(); }
    this._prev.copy(p);
  }

  /** The point `dist` metres back along the way the visitor walked: where something following would be. */
  _behind(dist, out) {
    const p = this.move.pos; let acc = 0, px = p.x, pz = p.z;
    for (let i = this.trail.length - 1; i >= 0; i--) {
      const t = this.trail[i], seg = Math.hypot(t.x - px, t.z - pz);
      if (acc + seg >= dist) { const f = (dist - acc) / (seg || 1); return out.set(px + (t.x - px) * f, t.y + 0.1, pz + (t.z - pz) * f); }
      acc += seg; px = t.x; pz = t.z;
    }
    const f = this.cam.flatForward(this._w);
    return out.set(p.x - f.x * dist, p.y + 0.1, p.z - f.z * dist);
  }

  /** A point `dist` metres from the head, `angle` radians from straight ahead (positive turns left; 3.14 = behind). */
  _around(angle, dist, out, height = 0) {
    const f = this.cam.flatForward(this._w), c = Math.cos(angle), s = Math.sin(angle);
    this.sm.camera.getWorldPosition(this._u);
    return out.set(this._u.x + (f.x * c + f.z * s) * dist, this._u.y + height, this._u.z + (-f.x * s + f.z * c) * dist);
  }

  /** Is this world point inside the camera's view (horizontally, a little inside the edge)? */
  _inView(pos, margin = 0.9) {
    const cam = this.sm.camera, half = Math.atan(Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2) * (cam.aspect || 1.6));
    const f = this.cam.flatForward(this._w); cam.getWorldPosition(this._u);
    const dx = pos.x - this._u.x, dz = pos.z - this._u.z, d = Math.hypot(dx, dz) || 1;
    return Math.acos(clamp((f.x * dx + f.z * dz) / d, -1, 1)) < half * margin;
  }

  /** The head and the upper body at `pos` can be seen from the eye: the head and at least one shoulder (up to three
   *  rays). The feet may be hidden by a rise in the ground or a low wall: requiring them too (until Dec 2026) found a
   *  place for the figure in only about one look in ten on this hilly, built-up site, so it was almost never seen. */
  _clearBody(pos) {
    this.sm.camera.getWorldPosition(this._u);
    const dx = pos.x - this._u.x, dz = pos.z - this._u.z, d = Math.hypot(dx, dz) || 1, px = -dz / d * 0.45, pz = dx / d * 0.45;
    return this._clear(pos, 1.7) && (this._clear(pos, 1.1, px, pz) || this._clear(pos, 1.1, -px, -pz));
  }

  /** Nothing solid between the eye and `pos` (raised by `up`, moved sideways by sx, sz)? One ray over the whole model: use sparingly. */
  _clear(pos, up, sx = 0, sz = 0) {
    this.sm.camera.getWorldPosition(this._u); this._v.set(pos.x + sx, pos.y + up, pos.z + sz).sub(this._u);
    const d = this._v.length(); if (d < 1) return true;
    this._ray.set(this._u, this._v.divideScalar(d)); this._ray.far = d - 0.8;
    return this._ray.intersectObjects(this._solids, false).length === 0;
  }

  // ------------------------------------------------------------------ audio
  _audio() {
    if (this.ctx) return true;
    const a = this.amb; if (!a.ctx || !a.master) return false;
    const ctx = this.ctx = a.ctx;
    const n = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate), d = n.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.noise = n;
    const len = Math.floor(ctx.sampleRate * 1.8), ir = this._ir = ctx.createBuffer(2, len, ctx.sampleRate);   // a damp stone room
    for (let c = 0; c < 2; c++) { const x = ir.getChannelData(c); for (let i = 0; i < len; i++) x[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 2.6); }
    this._chain();
    return true;
  }

  /** The output chain every effect plays through: out (to the ambience master, so Sound off mutes it) and a reverb send. */
  _chain() {
    const ctx = this.ctx;
    this.out = ctx.createGain(); this.out.gain.value = 0.9; this.out.connect(this.amb.master);
    this.rev = ctx.createConvolver(); this.rev.buffer = this._ir;
    this.revIn = ctx.createGain(); this.revIn.connect(this.rev);
    this._rg = ctx.createGain(); this._rg.gain.value = 0.55; this.rev.connect(this._rg); this._rg.connect(this.out);
  }

  _listener() {
    const l = this.ctx.listener, c = this.sm.camera, t = this.ctx.currentTime;
    c.getWorldPosition(this._v); c.getWorldDirection(this._w);
    if (l.positionX) {
      l.positionX.setValueAtTime(this._v.x, t); l.positionY.setValueAtTime(this._v.y, t); l.positionZ.setValueAtTime(this._v.z, t);
      l.forwardX.setValueAtTime(this._w.x, t); l.forwardY.setValueAtTime(this._w.y, t); l.forwardZ.setValueAtTime(this._w.z, t);
      l.upX.setValueAtTime(0, t); l.upY.setValueAtTime(1, t); l.upZ.setValueAtTime(0, t);
    } else { l.setPosition(this._v.x, this._v.y, this._v.z); l.setOrientation(this._w.x, this._w.y, this._w.z, 0, 1, 0); }
  }

  /** A sound source at a world position (3-D, with a send to the reverb). Free it a few seconds after the sound ends. */
  _panner(pos, { rev = 0.3, ref = 1.5, hold = 4 } = {}) {
    const ctx = this.ctx, p = ctx.createPanner();
    p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = ref; p.rolloffFactor = 1.1; p.maxDistance = 200;
    if (p.positionX) { p.positionX.value = pos.x; p.positionY.value = pos.y; p.positionZ.value = pos.z; } else p.setPosition(pos.x, pos.y, pos.z);
    const send = ctx.createGain(); send.gain.value = rev;
    p.connect(this.out); p.connect(send); send.connect(this.revIn);
    setTimeout(() => { try { p.disconnect(); send.disconnect(); } catch (_) { /* already gone */ } }, (hold + 2.5) * 1000);
    return p;
  }

  _noise(t, dur, dest) {
    const s = this.ctx.createBufferSource(); s.buffer = this.noise; s.loop = true;
    s.start(t, Math.random() * 1.5); s.stop(t + dur + 0.05); s.connect(dest); return s;
  }

  _env(g, t, peak, attack, decay) {
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(Math.max(peak, 0.0002), t + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t + attack + decay);
  }

  /** One footstep: a dull thud plus either a gravel crunch (outdoors) or a hard tick (stone, concrete). */
  _step(pos, vol, hard) {
    const ctx = this.ctx, t = ctx.currentTime + 0.01, p = this._panner(pos, { rev: hard ? 0.8 : 0.3, ref: 1.2, hold: 1 });
    const o = ctx.createOscillator(), og = ctx.createGain();
    o.frequency.setValueAtTime(rnd(105, 150), t); o.frequency.exponentialRampToValueAtTime(50, t + 0.1);
    this._env(og, t, 0.7 * vol, 0.006, 0.15); o.connect(og); og.connect(p); o.start(t); o.stop(t + 0.22);
    const grains = hard ? [0] : [0, 0.05, 0.085];
    grains.forEach((off, i) => {
      const bp = ctx.createBiquadFilter(), ng = ctx.createGain();
      bp.type = 'bandpass'; bp.frequency.value = hard ? rnd(2200, 3400) : rnd(1300, 2800); bp.Q.value = 0.7;
      this._env(ng, t + off, (i ? 0.4 : 1.1) * vol, 0.004, hard ? 0.05 : 0.07);
      this._noise(t + off, 0.14, bp); bp.connect(ng); ng.connect(p);
    });
  }

  /** A whisper: breath through two moving vowel-like filters, a few syllables long. `voiced` adds a faint hum under it. */
  _whisper(pos, { voiced = false, dur = rnd(1.4, 2.4), vol = 1 } = {}) {
    const ctx = this.ctx, t = ctx.currentTime + 0.02, p = this._panner(pos, { rev: 0.5, ref: 0.8, hold: dur });
    const env = ctx.createGain(); env.gain.value = 0.0001; env.connect(p);
    const mix = ctx.createGain(), formant = (gain) => {
      const f = ctx.createBiquadFilter(), g = ctx.createGain(); f.type = 'bandpass'; f.Q.value = 5; g.gain.value = gain;
      mix.connect(f); f.connect(g); g.connect(env); return f;
    };
    const f1 = formant(3.2), f2 = formant(2.2);                   // two resonances that glide between vowel-like sounds
    this._noise(t, dur, mix);
    if (voiced) {
      const o = ctx.createOscillator(), vg = ctx.createGain(); o.type = 'sawtooth';
      o.frequency.setValueAtTime(rnd(105, 135), t); o.frequency.linearRampToValueAtTime(rnd(82, 108), t + dur);
      vg.gain.value = 0.05; o.connect(vg); vg.connect(mix); o.start(t); o.stop(t + dur + 0.05);
    }
    let tt = t + 0.05; const n = Math.round(rnd(3, 6));
    for (let i = 0; i < n && tt < t + dur; i++) {
      const len = rnd(0.14, 0.3);
      f1.frequency.setTargetAtTime(rnd(380, 780), tt, 0.03); f2.frequency.setTargetAtTime(rnd(1100, 2500), tt, 0.03);
      env.gain.setTargetAtTime(0.5 * vol * rnd(0.6, 1), tt, 0.03); env.gain.setTargetAtTime(0.0001, tt + len, 0.05);
      tt += len + rnd(0.04, 0.14);
    }
  }

  /** Knocks on a wall or a door: a low thump with a woody tap. */
  _knock(pos, times = [0, 0.32, 0.64], vol = 1) {
    const ctx = this.ctx, t = ctx.currentTime + 0.02, p = this._panner(pos, { rev: 0.6, ref: 2, hold: 2 });
    times.forEach((off) => {
      const tt = t + off, o = ctx.createOscillator(), og = ctx.createGain();
      o.frequency.setValueAtTime(rnd(170, 210), tt); o.frequency.exponentialRampToValueAtTime(75, tt + 0.1);
      this._env(og, tt, 0.8 * vol, 0.004, 0.2); o.connect(og); og.connect(p); o.start(tt); o.stop(tt + 0.3);
      const bp = ctx.createBiquadFilter(), ng = ctx.createGain(); bp.type = 'bandpass'; bp.frequency.value = rnd(420, 620); bp.Q.value = 1.2;
      this._env(ng, tt, 0.7 * vol, 0.003, 0.06); this._noise(tt, 0.12, bp); bp.connect(ng); ng.connect(p);
    });
  }

  /** A slow hinge creak: a gliding sawtooth through a narrow filter with a rattle in the amplitude. */
  _creak(pos, vol = 1) {
    const ctx = this.ctx, dur = rnd(1.3, 2.4), t = ctx.currentTime + 0.02, p = this._panner(pos, { rev: 0.6, ref: 2, hold: dur });
    const o = ctx.createOscillator(), f0 = rnd(150, 230); o.type = 'sawtooth';
    o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f0 * rnd(1.7, 2.6), t + dur * 0.55);
    o.frequency.exponentialRampToValueAtTime(f0 * rnd(0.9, 1.3), t + dur);
    const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = rnd(700, 1100); bp.Q.value = 9;
    const am = ctx.createGain(), mk = ctx.createGain(); am.gain.value = 0.65; mk.gain.value = 14;     // make-up: the narrow filter takes most of the level
    const lfo = ctx.createOscillator(), ld = ctx.createGain(); lfo.frequency.value = rnd(13, 20); ld.gain.value = 0.35; lfo.connect(ld); ld.connect(am.gain);
    const env = ctx.createGain(); env.gain.setValueAtTime(0.0001, t); env.gain.exponentialRampToValueAtTime(0.19 * vol, t + 0.2);
    env.gain.setValueAtTime(0.19 * vol, t + dur - 0.35); env.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(bp); bp.connect(mk); mk.connect(am); am.connect(env); env.connect(p);
    o.start(t); o.stop(t + dur + 0.05); lfo.start(t); lfo.stop(t + dur + 0.05);
  }

  /** A low swell felt more than heard: two close sine tones that beat slowly, with a harmonic that small speakers can play. */
  _drone(dur, vol = 1) {
    const ctx = this.ctx, t = ctx.currentTime + 0.02, env = ctx.createGain();
    env.gain.setValueAtTime(0.0001, t); env.gain.exponentialRampToValueAtTime(0.085 * vol, t + dur * 0.45); env.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 260; lp.connect(env); env.connect(this.out);
    [[46, 'sine', 1], [49.5, 'sine', 1], [92, 'triangle', 0.3], [99, 'triangle', 0.25]].forEach(([f, type, g]) => {
      const o = ctx.createOscillator(), og = ctx.createGain(); o.type = type; o.frequency.value = f; og.gain.value = g;
      o.connect(og); og.connect(lp); o.start(t); o.stop(t + dur + 0.1);
    });
  }

  // ------------------------------------------------------------------ the figure
  _figure() {
    if (this.fig) return this.fig;
    const c = document.createElement('canvas'); c.width = 128; c.height = 256;
    const g = c.getContext('2d'), col = 'rgba(214,228,242,1)';
    const halo = g.createRadialGradient(64, 120, 10, 64, 120, 120); halo.addColorStop(0, 'rgba(150,185,215,0.20)'); halo.addColorStop(1, 'rgba(150,185,215,0)');
    g.fillStyle = halo; g.fillRect(0, 0, 128, 256);                                              // a faint glow round it, so it is noticed from far off
    g.shadowColor = col; g.shadowBlur = 11; g.fillStyle = col;
    g.beginPath(); g.ellipse(64, 44, 15, 19, 0, 0, Math.PI * 2); g.fill();                       // head
    g.beginPath(); g.moveTo(53, 60); g.quadraticCurveTo(64, 67, 75, 60);                          // neck, shoulders, long coat
    g.quadraticCurveTo(102, 66, 107, 100); g.lineTo(103, 150); g.quadraticCurveTo(99, 228, 109, 250);
    g.lineTo(19, 250); g.quadraticCurveTo(29, 228, 25, 150); g.lineTo(21, 100); g.quadraticCurveTo(26, 66, 53, 60); g.fill();
    g.shadowBlur = 0; g.globalCompositeOperation = 'destination-in';                              // it thins into mist at the bottom
    const lg = g.createLinearGradient(0, 0, 0, 256); lg.addColorStop(0, 'rgba(0,0,0,1)'); lg.addColorStop(0.55, 'rgba(0,0,0,0.85)'); lg.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = lg; g.fillRect(0, 0, 128, 256);
    g.globalCompositeOperation = 'destination-out'; g.fillStyle = 'rgba(0,0,0,0.85)';             // dark hollows where the eyes would be
    g.beginPath(); g.ellipse(57, 42, 3.4, 5, 0, 0, Math.PI * 2); g.ellipse(71, 42, 3.4, 5, 0, 0, Math.PI * 2); g.fill();
    const geo = new THREE.PlaneGeometry(1.1, 2.2); geo.translate(0, 1.1, 0);                      // origin at the feet; a little too tall
    const mat = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity: 0, depthWrite: false, color: 0xb9cde0 });
    this.fig = new THREE.Mesh(geo, mat); this.fig.visible = false; this.fig.renderOrder = 4; this.fig.frustumCulled = false;
    this.sm.scene.add(this.fig);
    return this.fig;
  }

  /** One attempt to find open ground 19 to 44 m away, inside the view but off-centre, that the visitor can see. */
  _spot(out) {
    const cam = this.sm.camera, half = Math.atan(Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2) * (cam.aspect || 1.6));
    const a = (Math.random() < 0.5 ? -1 : 1) * rnd(0.2, 0.8) * half, d = rnd(19, 44), f = this.cam.flatForward(this._w);
    const c = Math.cos(a), s = Math.sin(a), p = this.move.pos;
    const x = p.x + (f.x * c + f.z * s) * d, z = p.z + (-f.x * s + f.z * c) * d;
    const gy = this.move.groundAt(x, z, p.y + 20, 60);
    if (gy === null || Math.abs(gy - p.y) > 9) return false;
    out.set(x, gy, z);
    return this._open(out) && this._clearBody(out);
  }

  /** Is the sky (not ground or a building) behind a figure at `pos`, as seen from the camera? One ray: use sparingly. */
  _skyBehind(pos) {
    this.sm.camera.getWorldPosition(this._u); this._v.set(pos.x, pos.y + 1.7, pos.z).sub(this._u);
    const d = this._v.length(); this._ray.set(this._u, this._v.divideScalar(d)); this._ray.far = 600;
    return !this._ray.intersectObjects(this._solids, false).some((h) => h.distance > d + 1.5);
  }

  /** Open sky above `pos` (no roof within 7 m)? A figure must stand outdoors, not inside a building seen through a window. */
  _open(pos) {
    this._v.set(pos.x, pos.y + 0.3, pos.z); this._w.set(0, 1, 0);
    this._ray.set(this._v, this._w); this._ray.far = 7;
    return this._ray.intersectObjects(this._solids, false).length === 0;
  }
}

// ---------------------------------------------------------------------- the effects
// Each takes the Haunting instance and returns { update(dt) -> true when finished, end()? }.
const EVENTS = {
  // The Headless Sentinel (folklore): once in a visit, outdoors at night. The night goes quiet, the head lamp falters, and
  // when it steadies a headless soldier stands about 5 m away, in plain view, perfectly still. A moment later the lamp
  // falters again and he is gone in a breath of mist. Never with reduced motion (it depends on the lamp flicker).
  sentinel(h) {
    const G = h.ghost, p = new THREE.Vector3(); let state = 'hush', t = 0, tries = 0, op = 0, shown = false;
    const lampKeys = [[0, 1], [0.12, 0.2], [0.26, 0.85], [0.4, 0.06], [0.95, 0.06], [1.15, 1]];      // two falters, then light
    const outKeys = [[0, 1], [0.1, 0.25], [0.22, 0.8], [0.32, 0.05], [0.9, 0.05], [1.1, 1]];
    const lamp = (keys, k) => { let v = 1; for (let i = 1; i < keys.length; i++) if (k <= keys[i][0]) { const [a, va] = keys[i - 1], [b, vb] = keys[i]; v = va + (vb - va) * (k - a) / (b - a); break; } h.sm.setLampFlicker(k > keys[keys.length - 1][0] ? 1 : v); };
    const find = () => {                                                       // ahead, a little off centre, on open ground, nothing between
      const f = h.cam.flatForward(h._w), here = h.move.pos;
      for (const [ang, d] of [[0.12, 5], [-0.12, 5], [0.25, 5.5], [-0.25, 5.5], [0, 4.6], [0.35, 6], [-0.35, 6], [0, 7], [0.45, 4.2], [-0.45, 4.2], [0.18, 8], [-0.18, 8]]) {
        const c = Math.cos(ang), s = Math.sin(ang), x = here.x + (f.x * c + f.z * s) * d, z = here.z + (-f.x * s + f.z * c) * d;
        const gy = h.move.groundAt(x, z, here.y + 3, 8);
        if (gy === null || Math.abs(gy - here.y) > 1.2) continue;
        p.set(x, gy, z);
        if (h._clear(p, 1.7) && h._clear(p, 0.4) && h._open(p)) return true;
      }
      return false;
    };
    const ev = {
      debug: () => ({ state, t: +t.toFixed(2), visible: G && G.root.visible, at: G && G.root.position.toArray().map((n) => +n.toFixed(2)) }),   // for tests
      end() { if (G) { G.root.visible = false; G.setOpacity(0); } h.sm.setLampFlicker(1); if (shown) h.sentinelNext = performance.now() + (h.fast ? 20000 : 480000); },
      update(dt) {
        if (!G) { ev.fizzled = true; return true; }
        if ((h.sm._indoor || 0) > 0.4) { ev.fizzled = true; return true; }   // outdoors only
        t += dt; if (G.root.visible) G.animate(dt);
        if (state === 'hush') {                                               // the insects and the waves stop first
          if (t - dt <= 0) h._hush(0.06, 7);
          if (t > 1.6) { if (find()) { state = 'falter'; t = 0; } else if (++tries > 40) { ev.fizzled = true; return true; } }
          return false;
        }
        if (state === 'falter') {                                             // the lamp falters; in the dark, he is there
          lamp(lampKeys, t);
          if (!G.root.visible && t > 0.5) {
            h.sm.camera.getWorldPosition(h._u); G.root.position.copy(p);
            G.root.rotation.y = Math.atan2(h._u.x - p.x, h._u.z - p.z); G.root.visible = true; shown = true; ev.shown = true; op = 1; G.setOpacity(1);
            if (h.ctx) h._drone(5, 0.9);
          }
          if (t > 1.15) { state = 'stand'; t = 0; h.sm.setLampFlicker(1); }
          return false;
        }
        if (state === 'stand') {                                              // perfectly still, a faint shimmer only
          G.setOpacity(0.9 + 0.1 * Math.sin(t * 9));
          if (t > 1.6) { state = 'gone'; t = 0; }
          return false;
        }
        lamp(outKeys, t);                                                     // 'gone': the lamp falters once more and he dissolves
        op = Math.max(0, 1 - t / 0.45); G.setOpacity(op);
        if (op === 0 && G.root.visible) {
          G.root.visible = false;
          if (h.ctx) { h._around(rnd(2.5, 3.1) * (Math.random() < 0.5 ? -1 : 1), 1.0, h._v); h._whisper(h._v, { voiced: true, vol: 0.7, dur: 1.3 }); }
        }
        if (t > 2.6) { h._unhush(); return true; }
        return false;
      },
    };
    return ev;
  },

  // A shop-window soldier at the plaza. Look away and its head has turned to watch you; look again and it is still
  // watching, and each time you look away it follows you a little further. Walk away and it is back as it was.
  mannequin(h) {
    const hd = h._nearHead(16); let state = 'wait', t = 0, seenT = 0, unseenT = 0, losT = 0, seen = false, hushed = false;
    const ev = {
      debug: () => ({ state, seen, t: +t.toFixed(1), unseenT: +unseenT.toFixed(1), turned: !!(hd && hd.turned) }),   // for tests
      end() { if (hd) hd.hold = false; },                                       // turned back once nobody is looking
      update(dt) {
        if (!hd) { ev.fizzled = true; return true; }
        t += dt;
        const d = Math.hypot(hd.pos.x - h.move.pos.x, hd.pos.z - h.move.pos.z);
        if ((losT -= dt) <= 0) { losT = 0.25; seen = h._inView(hd.pos, 1.05) && h._clear(hd.pos, 0); }   // 4 rays a second at most
        if (state === 'wait') {                                                 // it only moves while nobody is looking
          if (d > 22 || t > 30) { ev.fizzled = true; return true; }
          unseenT = seen ? 0 : unseenT + dt;
          if (unseenT > 1.4 && d > 2.5) { hd.hold = true; h._aimHead(hd); state = 'turned'; t = 0; if (h.ctx) h._creak(hd.pos, 0.16); }
          return false;
        }
        if (seen) {
          seenT += dt; unseenT = 0; ev.shown = true;
          if (!hushed && seenT > 0.3) { hushed = true; h._hush(0.3, 3); if (h.ctx && Math.random() < 0.35) h._whisper(h._around(rnd(2.4, 3.0) * (Math.random() < 0.5 ? -1 : 1), 1.0, h._v), { vol: 0.5, dur: 1.2 }); }
        } else { unseenT += dt; if (unseenT > 0.8) h._aimHead(hd); }          // follows you, but never while watched
        return d > 25 || t > 50;
      },
    };
    return ev;
  },

  // Something walks behind you, a few metres back, where you walked. It keeps your pace, comes a little closer, and
  // stops when you stop or the moment you turn round to look.
  footsteps(h) {
    const hard = (h.sm._indoor || 0) > 0.5, maxSteps = Math.round(rnd(14, 24)), interval = rnd(0.42, 0.5), pos = new THREE.Vector3();
    let steps = 0, dist = rnd(5, 6.5), next = 0, walkT = 0, wait = 0, stillN = 0, ending = 0, lookT = 0;
    return {
      update(dt) {
        if (steps === 0 && walkT < 2.2) {                                       // wait until the visitor is really walking
          walkT = h.speed > 1.5 ? walkT + dt : 0; return (wait += dt) > 25;
        }
        if (ending > 0) return (ending -= dt) <= 0;
        next -= dt;
        h._behind(dist, pos); h.sm.camera.getWorldPosition(h._v); h.sm.camera.getWorldDirection(h._u);
        const dx = pos.x - h._v.x, dz = pos.z - h._v.z, d = Math.hypot(dx, dz) || 1, fl = Math.hypot(h._u.x, h._u.z) || 1;
        lookT = (h._u.x * dx + h._u.z * dz) / (fl * d) > 0.82 ? lookT + dt : 0;   // looking at where it is, within about 35 degrees
        if (steps >= 4 && lookT > 0.45) { h._hush(0.25, 2.5); ending = 1.8; return false; }   // you turned: it stops dead
        if (next > 0) return false;
        if (h.speed < 0.4) stillN++;
        if (stillN > 2 || steps >= maxSteps) {                                  // you stopped, and so did it, right behind you
          h._hush(0.3, 2.5); ending = 1.6;
          if (Math.random() < 0.4) h._whisper(h._around(rnd(2.5, 3.1) * (Math.random() < 0.5 ? -1 : 1), 1.0, h._v), { voiced: true, vol: 0.7 });
          return false;
        }
        steps++; dist = Math.max(2.3, dist - (h.speed < 0.4 ? 0.5 : 0.16));
        h._behind(dist, pos); pos.x += rnd(-0.35, 0.35); pos.z += rnd(-0.35, 0.35);
        h._step(pos, clamp(1.15 - dist * 0.07, 0.35, 1), hard); next = interval * rnd(0.95, 1.08);
        return false;
      },
    };
  },

  // A whisper at the ear, a little behind, as if someone leaned in.
  whisper(h) {
    const side = Math.random() < 0.5 ? -1 : 1, dur = rnd(1.4, 2.4), pos = new THREE.Vector3();
    h._around(side * rnd(1.9, 2.7), rnd(0.7, 1.3), pos);
    h._hush(0.35, dur + 1.2); h._whisper(pos, { voiced: Math.random() < 0.5, dur });
    if (Math.random() < 0.35) h._flickerStart();
    let t = 0;
    return { update(dt) { return (t += dt) > Math.max(dur + 1.5, 3); } };
  },

  // Knocking from the wall or ground beside or behind you; once in a while the third knock comes late.
  knock(h) {
    const pos = new THREE.Vector3(), side = Math.random() < 0.5 ? -1 : 1;
    h._around(side * rnd(1.0, 2.6), rnd(3, 7), pos, rnd(-0.3, 0.4));
    let t = 0, did = false; const lead = Math.random() < 0.3 ? 1.5 : 0.2;
    if (lead > 1) h._hush(0.3, 3);
    return {
      update(dt) {
        t += dt;
        if (!did && t >= lead) { did = true; h._knock(pos, Math.random() < 0.3 ? [0, 0.3, 1.5] : [0, 0.33, 0.66]); }
        return t > lead + 3;
      },
    };
  },

  // A door creaking somewhere near.
  creak(h) {
    const pos = new THREE.Vector3(); h._around(rnd(-2.4, 2.4), rnd(4, 9), pos);
    h._creak(pos); let t = 0;
    return { update(dt) { return (t += dt) > 3.2; } };
  },

  // The insects, waves and wind stop together. Half the time nothing follows, which is worse.
  hush(h) {
    const dur = rnd(6, 9); let t = 0, did = false; h._hush(0.08, dur + 2);
    return {
      update(dt) {
        t += dt;
        if (!did && t > dur - 0.5) {
          did = true; const pos = new THREE.Vector3(), r = Math.random();
          if (r < 0.25) { h._around(rnd(2.2, 3.1) * (Math.random() < 0.5 ? -1 : 1), 5, pos); h._knock(pos, [0], 0.7); }
          else if (r < 0.5) { h._around(rnd(2.2, 3.1) * (Math.random() < 0.5 ? -1 : 1), 1.1, pos); h._whisper(pos, { voiced: true, vol: 0.6 }); }
        }
        return t > dur + 2.5;
      },
    };
  },

  // The lamp dims twice, slowly (never a strobe), while something is breathed behind you.
  flicker(h) {
    const pos = new THREE.Vector3(); let t = 0, w = false; h._flickerStart();
    return {
      update(dt) {
        t += dt;
        if (!w && t > 0.4) { w = true; if (h.ctx && Math.random() < 0.6) h._whisper(h._around(rnd(2, 3) * (Math.random() < 0.5 ? -1 : 1), 1.1, pos), { vol: 0.6 }); }
        return t > 3;
      },
    };
  },

  // A pale figure stands far off, at the edge of the light and the fog. Look away and it is closer. Walk towards it
  // and it is gone, with a breath behind you. Stare and it dissolves like mist.
  sighting(h) {
    const fig = h._figure(), spot = new THREE.Vector3(), pos = new THREE.Vector3();
    let state = 'prelude', t = 0, op = 0, tries = 0, seenT = 0, unseenT = 0, adv = 0, total = 0, losT = 0, visible = true, droned = false, fadeLen = 2.5, vReason = '', vo = 0;
    const vanish = (why, len) => { vReason = why; state = 'vanish'; t = 0; fadeLen = len; vo = fig.material.opacity; h._unhush(); };
    let strength = 0.6;                                                              // how opaque it gets
    const place = (p) => {
      fig.position.copy(p); h.sm.camera.getWorldPosition(h._v); fig.rotation.y = Math.atan2(h._v.x - p.x, h._v.z - p.z);
      const sky = h._skyBehind(p);                                                   // against the sky a pale figure is lost: it becomes a shadow
      fig.material.color.set(sky ? 0x04070b : 0xb9cde0); strength = sky ? 0.85 : 0.6;
    };
    const ev = {
      debug: () => ({ state, unseenT: +unseenT.toFixed(2), seenT: +seenT.toFixed(2), adv, visible, total: +total.toFixed(1) }),   // for tests
      end() { fig.visible = false; fig.material.opacity = 0; },
      update(dt) {
        t += dt; total += dt;
        if ((h.sm._indoor || 0) > 0.4) return true;                                 // never indoors
        if (state === 'prelude') {                                                  // the night goes quiet first
          if (t - dt <= 0) h._hush(0.12, 8);
          if (t > 1.9) state = 'find';
          return false;
        }
        if (state === 'find') {                                                     // one attempt per frame (each is a ray over the model)
          if (h._spot(spot)) { place(spot); fig.visible = true; state = 'fadein'; t = 0; ev.shown = true; if (h.ctx && !droned) { droned = true; h._drone(8); } }
          else if (++tries > 60) { ev.fizzled = true; return true; }                // the quiet alone, and another try soon
          return false;
        }
        const dist = Math.hypot(fig.position.x - h.move.pos.x, fig.position.z - h.move.pos.z);
        const flick = strength * (1 + 0.2 * Math.sin(total * 2.1) + 0.1 * Math.sin(total * 0.9 + 1.3));   // slow, never a strobe
        fig.scale.y = 1 + 0.015 * Math.sin(total * 1.3);
        if (state === 'fadein') {
          op = Math.min(1, op + dt / 2.5); fig.material.opacity = op * flick;
          if (op >= 1) state = 'watch';
          return false;
        }
        if (state === 'watch') {
          fig.material.opacity = flick;
          const inView = h._inView(fig.position);
          if ((losT -= dt) <= 0) { losT = 0.5; visible = inView && h._clear(fig.position, 1.7); }    // 2 rays a second at most
          if (dist < 16) { vanish('close', 0.5); h._onClose(); return false; }
          if (visible) { seenT += dt; unseenT = 0; } else { unseenT += dt; seenT = 0; }
          if (!visible && unseenT > 1.1 && adv < 2 && !h.reduced && dist > 24) {   // look away and back: it is nearer
            adv++; unseenT = -1.5;
            const k = Math.max(21, dist * 0.76) / dist; pos.set(h.move.pos.x + (fig.position.x - h.move.pos.x) * k, 0, h.move.pos.z + (fig.position.z - h.move.pos.z) * k);
            const gy = h.move.groundAt(pos.x, pos.z, h.move.pos.y + 20, 60);
            if (gy !== null && Math.abs(gy - h.move.pos.y) < 7) { pos.y = gy; if (h._clear(pos, 1.7)) place(pos); }   // only where it can be seen
          }
          if (unseenT > 8) vanish('away', 1.2);
          else if (seenT > 12) vanish('stare', 3);
          else if (total > 75) vanish('late', 2);
          return false;
        }
        fig.material.opacity = vo * Math.max(0, 1 - t / fadeLen);                    // vanish
        return t > (vReason === 'close' ? 3 : fadeLen + 0.2);                        // 'close': stay for the breath and the lamp dip
      },
    };
    return ev;
  },
};

/** The lamp dips twice over about 2.6 s, smoothly (k = seconds since the start). */
Haunting.prototype._dim = function (k) {
  if (this.reduced) { this.sm.setLampFlicker(1); return; }
  const keys = [[0, 1], [0.3, 0.3], [0.9, 0.75], [1.4, 0.2], [2.1, 0.25], [2.7, 1]];
  let v = 1;
  for (let i = 1; i < keys.length; i++) {
    if (k <= keys[i][0]) { const [t0, v0] = keys[i - 1], [t1, v1] = keys[i]; v = v0 + (v1 - v0) * ((k - t0) / (t1 - t0)); break; }
  }
  this.sm.setLampFlicker(k > 2.7 ? 1 : v);
};

/** The figure was approached: a breath close behind, and sometimes the lamp dips. */
Haunting.prototype._loadGhost = async function () {
  // The Headless Sentinel (Hyper3D Rodin, see CREDITS.md): a separate 66 kB file, so it costs nothing until night falls.
  // Its look is made here: see-through, a faint cold glow from inside, and mist rising from the collar and sleeves.
  try {
    const [{ GLTFLoader }, { DRACOLoader }] = await Promise.all([import('three/addons/loaders/GLTFLoader.js'), import('three/addons/loaders/DRACOLoader.js')]);
    const l = new GLTFLoader(), d = new DRACOLoader(); d.setDecoderPath(this.ghostCfg.draco); l.setDRACOLoader(d);
    const g = await l.loadAsync(this.ghostCfg.url); d.dispose();
    const root = new THREE.Group(), body = g.scene;
    body.traverse((o) => {
      if (!o.isMesh) return;
      const src = o.material;
      o.material = new THREE.MeshStandardMaterial({ map: src.map, emissiveMap: src.map, emissive: 0x9fc7c0, emissiveIntensity: 0.55,
        color: 0xb8c8c4, roughness: 1, metalness: 0, transparent: true, opacity: 0, depthWrite: false });
      o.renderOrder = 5; o.frustumCulled = false;
    });
    root.add(body);
    // mist: pale vapour and black smoke from the empty collar, thinner wisps from the cuffs and boots (soft sprites)
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
    const gr = x.createRadialGradient(32, 32, 2, 32, 32, 30); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    const tex = new THREE.CanvasTexture(c), N = 70, pos = new Float32Array(N * 3), seed = [];
    const SRC = [[0, 1.72, 0, 0.07, 44], [0.33, 1.0, 0.02, 0.04, 5], [-0.33, 1.0, 0.02, 0.04, 5], [0.12, 0.1, 0, 0.06, 4], [-0.12, 0.1, 0, 0.06, 4]];
    let k = 0;
    for (const [sx, sy, sz, sr, n] of SRC) for (let i = 0; i < n && k < N; i++, k++) seed.push({ sx, sy, sz, sr, t: Math.random(), v: rnd(0.25, 0.5), dark: sy > 1.6 && i % 3 === 0 });
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pale = new THREE.PointsMaterial({ map: tex, size: 0.2, color: 0xcfe3df, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true });
    const mist = new THREE.Points(geo, pale); mist.renderOrder = 6; mist.frustumCulled = false; root.add(mist);
    const dgeo = new THREE.BufferGeometry(), dpos = new Float32Array(N * 3); dgeo.setAttribute('position', new THREE.BufferAttribute(dpos, 3));
    const dark = new THREE.Points(dgeo, new THREE.PointsMaterial({ map: tex, size: 0.62, color: 0x050607, transparent: true, opacity: 0, depthWrite: false, sizeAttenuation: true }));
    dark.renderOrder = 6; dark.frustumCulled = false; root.add(dark);
    root.visible = false; this.sm.scene.add(root);
    const mats = []; body.traverse((o) => { if (o.isMesh) mats.push(o.material); });
    this.ghost = {
      root, mats, mist, dark,
      setOpacity(a) { for (const m of mats) m.opacity = 0.62 * a; pale.opacity = 0.22 * a; dark.material.opacity = 0.6 * a; },
      animate(dt) {                                                  // the vapour rises and thins, then starts again
        for (let i = 0; i < seed.length; i++) {
          const s = seed[i]; s.t += dt * s.v; if (s.t > 1) s.t -= 1;
          const a = i * 2.39 + s.t * 2.0, r = s.sr * (1 + s.t * 2.2);
          const px = s.sx + Math.cos(a) * r, py = s.sy + s.t * (s.sy > 1.6 ? 0.75 : 0.35), pz = s.sz + Math.sin(a) * r;
          const arr = s.dark ? dpos : pos; arr[i * 3] = px; arr[i * 3 + 1] = py; arr[i * 3 + 2] = pz;
          (s.dark ? pos : dpos).set([0, -50, 0], i * 3);           // each sprite lives in one of the two clouds
        }
        geo.attributes.position.needsUpdate = true; dgeo.attributes.position.needsUpdate = true;
      },
    };
    return this.ghost;
  } catch (e) { console.warn('ghost model', e); this.ghostCfg = null; return null; }
};

/** The figure was approached: a breath close behind, and sometimes the lamp dips. */
Haunting.prototype._onClose = function () {
  if (this.ctx && Math.random() < 0.6) {
    this._around(rnd(2.5, 3.1) * (Math.random() < 0.5 ? -1 : 1), 1.0, this._v);
    this._whisper(this._v, { voiced: true, vol: 0.7, dur: 1.3 });
  }
  if (Math.random() < 0.4) this._flickerStart();
};
