// MovementSystem: WASD / arrows, touch joystick, auto-walk (Cardboard), ground following, wall collisions, teleport.
import * as THREE from 'three';

export class MovementSystem {
  constructor(sm, cam, world) {
    this.sm = sm;
    this.cam = cam;
    this.walkables = world.walkables;
    this.colliders = world.colliders;
    this.pos = new THREE.Vector3();          // feet position (the rig position)
    this.keys = new Set();
    this.joy = { x: 0, y: 0 };               // joystick, -1..1 (y up = forward)
    this.autoWalk = false;
    this.speed = 3.4; this.runSpeed = 6.5;
    this.radius = 0.4;
    this.enabled = true;
    this.onTeleport = null;
    this._ray = new THREE.Raycaster();
    this._tmp = new THREE.Vector3();
    this._tween = null;
    this._frame = 0;
    // movement aids from the model (twin_build.py): crawl passages (the visitor crouches) and ladders (the visitor climbs)
    this.crawls = world.crawls || []; this.ladders = world.ladders || [];
    this.ladder = null; this.mode = 'walk'; this.onMode = null;     // onMode('walk' | 'crawl' | 'ladder')
    this.standEye = cam.eye; this.crawlEye = 0.55;
    // jump (Space, or the Jump button on a touch screen): about 1 m up and 0.85 s in the air. While airborne the wall rays
    // ride higher, so a kerb, a rail or a wall up to about 1.3 m can be vaulted and a ledge up to about 1.2 m climbed;
    // taller walls still block.
    this.jumpV = 4.7; this.gravity = 11; this.vy = 0; this.air = false; this.wantJump = false; this._jumpBuf = 0;
    this.ceilings = [];                                              // what a head can hit indoors (set by viewer.js)
    this.onJump = null; this.onLand = null; this.onBlocked = null;   // onBlocked: pushing into something for a while
    this._blockedT = 0; this._hints = 0; this._hintAt = -1e9; this._jumped = false;

    window.addEventListener('keydown', (e) => { if (!e.repeat) { this.keys.add(e.code); if (e.code === 'Space') this.wantJump = true; } if (['ArrowUp', 'ArrowDown', 'Space'].includes(e.code)) e.preventDefault(); });
    window.addEventListener('keyup', (e) => this.keys.delete(e.code));
    window.addEventListener('blur', () => this.keys.clear());
  }

  _groundHit(x, z, fromY, far) {
    this._ray.set(this._tmp.set(x, fromY, z), this._down || (this._down = new THREE.Vector3(0, -1, 0)));
    this._ray.far = far;
    const hit = this._ray.intersectObjects(this.walkables, false)[0];
    return hit ? hit.point.y : null;
  }

  /** Walkable height below (x, z). A doorway has a wall-thick gap between the room floor and the ground outside, so a
   *  miss looks 0.3 m around and takes the highest hit. */
  groundAt(x, z, fromY, far = 40) {
    const y = this._groundHit(x, z, fromY, far);
    if (y !== null) return y;
    let best = null;
    for (const [dx, dz] of [[0.3, 0], [-0.3, 0], [0, 0.3], [0, -0.3]]) {
      const v = this._groundHit(x + dx, z + dz, fromY, far);
      if (v !== null && (best === null || v > best)) best = v;
    }
    return best;
  }

  /** Put the visitor on the ground at (x, z); y is found by ray casting from high above. */
  placeAt(x, z, hintY = 30) {
    this.air = false; this.vy = 0;
    const y = this.groundAt(x, z, hintY + 60, 140);              // the ray starts 60 m up, so it must reach further than 40 m
    this.pos.set(x, y ?? hintY, z); this._targetY = this.pos.y;
    this.sm.rig.position.copy(this.pos);
  }

  /** The crawl passage at (x, y, z), or within half a metre of its ends (the visitor ducks before the opening), or null. */
  inCrawl(x, y, z) {
    for (const c of this.crawls) {
      const ax = c.a.x, az = c.a.z, bx = c.b.x, bz = c.b.z, len = Math.hypot(bx - ax, bz - az) || 1;
      const ux = (bx - ax) / len, uz = (bz - az) / len;
      const t = Math.max(-0.5, Math.min(len + 0.5, (x - ax) * ux + (z - az) * uz));
      const d = Math.hypot(x - (ax + ux * t), z - (az + uz * t));
      if (d < 0.6 && y > Math.min(c.a.y, c.b.y) - 0.9 && y < Math.max(c.a.y, c.b.y) + 0.6) return c;
    }
    return null;
  }

  _setMode(m) { if (m !== this.mode) { this.mode = m; if (this.onMode) this.onMode(m); } }

  /** Start climbing when walking into the foot of a ladder, or into the shaft mouth from the top. */
  _ladderStart(dx, dz) {
    const d = Math.hypot(dx, dz) || 1, mx = dx / d, mz = dz / d, p = this.pos;
    for (const L of this.ladders) {
      const bx = L.bottom.x - p.x, bz = L.bottom.z - p.z, db = Math.hypot(bx, bz);
      if (db < 0.8 && Math.abs(p.y - L.bottom.y) < 0.6 && (db < 0.3 || (bx * mx + bz * mz) / db > 0.2)) return { L, up: true };
      const tx = L.top.x - p.x, tz = L.top.z - p.z, dt = Math.hypot(tx, tz) || 1;      // from the top: walk into the shaft mouth
      // a collar round the mouth keeps the visitor about 1.3 m out, so start from up to 1.6 m when heading into it
      if (dt < 1.6 && Math.abs(p.y - L.exit.y) < 0.8 && (dt < 0.2 || (tx * mx + tz * mz) / dt > 0.6)) return { L, up: false };
    }
    return null;
  }

  /** On a ladder: forward climbs on (up from the foot, down from the top), back reverses; the ends step off. */
  _climb(f, dt) {
    const { L, up } = this.ladder, p = this.pos;
    p.y += (up ? f : -f) * 1.3 * dt;
    p.x += (L.bottom.x - p.x) * Math.min(1, dt * 6); p.z += (L.bottom.z - p.z) * Math.min(1, dt * 6);
    if (p.y >= L.top.y) {                                              // at the top: step off onto the hillside
      p.y = L.top.y; this.ladder = null; this._setMode('walk'); this._ladderCool = 1.2;
      this._tween = { from: p.clone(), to: L.exit.clone(), t: 0 };
    } else if (p.y <= L.bottom.y) { p.y = L.bottom.y; this.ladder = null; this._ladderCool = 1.2; this._setMode(this.inCrawl(p.x, p.y, p.z) ? 'crawl' : 'walk'); }
    this._targetY = p.y;
  }

  /** Put the visitor at an exact position (used by the guided tour). */
  setPose(x, y, z) {
    this.ladder = null; this.air = false; this.vy = 0;
    this.pos.set(x, y, z); this._tween = null; this._targetY = y;
    this.sm.rig.position.copy(this.pos);
  }

  /** Smooth teleport to a point on the model (a ray-cast hit point or any x/z). */
  teleportTo(point, { yaw, above = 3 } = {}) {
    this.air = false; this.vy = 0;      // above: how far over point.y the ground ray starts (small for rooms under earth)
    const y = this.groundAt(point.x, point.z, point.y + above) ?? point.y;
    this._tween = { from: this.pos.clone(), to: new THREE.Vector3(point.x, y, point.z), t: 0, yaw };
    if (this.onTeleport) this.onTeleport();
  }

  _blocked(from, dir, dist, heights = [0.45, 1.2]) {
    if (!this.colliders.length) return false;
    for (const h of heights) {
      this._ray.set(this._tmp.set(from.x, from.y + h, from.z), dir);
      this._ray.far = dist + this.radius;
      if (this._ray.intersectObjects(this.colliders, false).length) return true;
    }
    return false;
  }

  _tryMove(dx, dz, dt) {
    const dist = Math.hypot(dx, dz);
    if (dist < 1e-5) return false;
    const dir = new THREE.Vector3(dx / dist, 0, dz / dist);
    const nx = this.pos.x + dx, nz = this.pos.z + dz;
    // in or at a crawl the ground ray starts under the passage roof (0.9 m), not 1.1 m up inside the roof slab
    const low = this.crawls.length > 0 && (this.inCrawl(nx, this.pos.y + 0.6, nz) || this.inCrawl(this.pos.x, this.pos.y, this.pos.z));
    const gy = this.groundAt(nx, nz, this.pos.y + (low ? 0.8 : 1.1));
    if (gy === null) return false;
    // crawl passages: walls are tested at crawling height, and the visitor can climb a sill of up to 0.75 m into one
    const crawl = this.crawls.length > 0 && (this.inCrawl(nx, gy, nz) || this.inCrawl(this.pos.x, this.pos.y, this.pos.z));
    const from = crawl ? this._tmp2 || (this._tmp2 = new THREE.Vector3()) : this.pos;
    // from the passage's own floor: at the opening the rays pass over the sill instead of hitting the wall under it
    if (crawl) from.set(this.pos.x, Math.max(this.pos.y, gy, Math.min(crawl.a.y, crawl.b.y)), this.pos.z);
    if (this._blocked(from, dir, dist, crawl ? [0.2, 0.55] : undefined)) return false;
    if (gy - this.pos.y > (crawl ? 0.75 : 0.35 + dist * 1.1)) return false;        // too steep to climb
    if (this.pos.y - gy > 2.0) return false;                          // a drop of more than 2 m (an open shaft): stop at the edge
    this.pos.x = nx; this.pos.z = nz;
    this._targetY = gy;
    return true;
  }

  update(dt) {
    const { rig } = this.sm;
    if (!this.enabled || this._tween) { this.wantJump = false; this._jumpBuf = 0; }
    if (this._tween) {
      const tw = this._tween; tw.t = Math.min(1, tw.t + dt / 0.35);
      const e = tw.t * tw.t * (3 - 2 * tw.t);
      this.pos.lerpVectors(tw.from, tw.to, e);
      this._targetY = this.pos.y;
      if (tw.yaw !== undefined) this.cam.setYaw(tw.yaw);
      if (tw.t >= 1) this._tween = null;
    } else if (this.enabled) {
      let f = 0, s = 0;
      const k = this.keys;
      if (k.has('KeyW') || k.has('ArrowUp')) f += 1;
      if (k.has('KeyS') || k.has('ArrowDown')) f -= 1;
      if (k.has('KeyD') || k.has('ArrowRight')) s += 1;
      if (k.has('KeyA') || k.has('ArrowLeft')) s -= 1;
      f += this.joy.y; s += this.joy.x;
      if (this.autoWalk) f = 1;
      if (this.ladder) { this._climb(Math.max(-1, Math.min(1, f)), dt); rig.position.copy(this.pos); this._eye(dt); return; }
      if (this.wantJump) { this._jumpBuf = 0.12; this.wantJump = false; }                 // a press just before landing still counts
      if (this._jumpBuf > 0) {
        this._jumpBuf -= dt;
        if (!this.air && this.mode === 'walk' && this._targetY !== undefined && Math.abs(this.pos.y - this._targetY) < 0.25) {
          this.air = true; this.vy = this.jumpV; this._jumpBuf = 0; this._jumped = true; if (this.onJump) this.onJump();
        }
      }
      const mag = Math.hypot(f, s);
      if (mag > 0.05) {
        if (mag > 1) { f /= mag; s /= mag; }
        const fwd = this.cam.flatForward(new THREE.Vector3());
        const right = new THREE.Vector3(-fwd.z, 0, fwd.x);
        let v = (k.has('ShiftLeft') || k.has('ShiftRight')) ? this.runSpeed : this.speed;
        if (this.mode === 'crawl') v *= 0.4;
        const dx = (fwd.x * f + right.x * s) * v * dt, dz = (fwd.z * f + right.z * s) * v * dt;
        this._ladderCool = Math.max(0, (this._ladderCool || 0) - dt);
        const lad = this.ladders.length && !this._ladderCool && !this.air ? this._ladderStart(dx, dz) : null;
        if (lad) {
          this.ladder = lad; this._setMode('ladder');
          if (!lad.up) { this.pos.set(lad.L.top.x, lad.L.top.y, lad.L.top.z); this._targetY = this.pos.y; }
        } else {
          // slide along walls: try the full move, then each axis on its own
          const px = this.pos.x, pz = this.pos.z;
          this._tryMove(dx, dz, dt) || this._tryMove(dx, 0, dt) || this._tryMove(0, dz, dt);
          // blocked: less than a third of the step made it (a slow slide along a wall counts too)
          const stuck = Math.hypot(this.pos.x - px, this.pos.z - pz) < Math.hypot(dx, dz) * 0.33;
          this._blockedT = stuck ? this._blockedT + dt : 0;
          this._blockedHint();
        }
      } else this._blockedT = 0;
      if (!this.ladder && !this.air && this.crawls.length) this._setMode(this.inCrawl(this.pos.x, this.pos.y, this.pos.z) ? 'crawl' : 'walk');
      if (this.air) this._fly(dt);
      else if (this._targetY !== undefined) this.pos.y += (this._targetY - this.pos.y) * Math.min(1, dt * 14);
      else { const gy = this.groundAt(this.pos.x, this.pos.z, this.pos.y + 1.5); if (gy !== null) this.pos.y = gy; }
    }
    rig.position.copy(this.pos);
    this._eye(dt);
  }

  /** Start a jump (the touch Jump button; Space calls it through the key handler). */
  jump() { this.wantJump = true; }

  /** One frame in the air: gravity, a head bump indoors, and landing on whatever walkable surface is below. */
  _fly(dt) {
    this.vy -= this.gravity * dt;
    let ny = this.pos.y + this.vy * dt;
    if (this.vy > 0 && this.ceilings.length && (this.sm._indoor || 0) > 0.3) {               // indoors: do not jump through the ceiling
      this._ray.set(this._tmp.set(this.pos.x, this.pos.y + this.standEye, this.pos.z), this._up || (this._up = new THREE.Vector3(0, 1, 0)));
      this._ray.far = this.vy * dt + 0.25;
      if (this._ray.intersectObjects(this.ceilings, false).length) { this.vy = 0; ny = this.pos.y; }
    }
    const gy = this.groundAt(this.pos.x, this.pos.z, this.pos.y + 1.1);
    if (gy !== null) this._lastGy = gy;
    if (this.vy <= 0 && gy !== null && ny <= gy) { ny = gy; this._land(gy); }
    else if (gy === null && this._lastGy !== undefined && ny < this._lastGy - 3) { ny = this._lastGy; this._land(ny); }   // nothing below: back to the last floor
    this.pos.y = ny;
  }

  _land(gy) { this.air = false; this.vy = 0; this._targetY = gy; if (this.onLand) this.onLand(); }

  /** Pushing into something for over a second: tell the visitor about the jump, twice at most, never after they have jumped. */
  _blockedHint() {
    if (this._blockedT < 1.2 || this.air || this.autoWalk || this._jumped || !this.onBlocked || this._hints >= 2) return;
    const now = performance.now(); if (now - this._hintAt < 40000) return;
    this._hints++; this._hintAt = now; this._blockedT = 0; this.onBlocked();
  }

  /** Eye height eases down when crawling and back up when standing. */
  _eye(dt) {
    if (this.sm.renderer.xr.isPresenting) return;
    const goal = this.mode === 'crawl' ? this.crawlEye : this.standEye;
    if (Math.abs(this.cam.eye - goal) > 0.005) this.cam.eye += (goal - this.cam.eye) * Math.min(1, dt * 5);
  }

  /** Thumbstick locomotion for WebXR controllers. */
  xrAxes(dt, session) {
    if (!session) return;
    for (const src of session.inputSources) {
      const a = src.gamepad && src.gamepad.axes;
      if (!a || a.length < 4) continue;
      const x = a[2], y = a[3];
      if (src.handedness === 'left' && (Math.abs(x) > 0.15 || Math.abs(y) > 0.15)) { this.joy.x = x; this.joy.y = -y; this._xrJoy = true; }
      else if (src.handedness === 'left' && this._xrJoy) { this.joy.x = this.joy.y = 0; this._xrJoy = false; }
      if (src.handedness === 'right') {
        if (Math.abs(x) > 0.7 && !this._snap) { this.cam.setYaw(this.cam.yaw - Math.sign(x) * Math.PI / 6); this._snap = true; }
        else if (Math.abs(x) < 0.3) this._snap = false;
      }
    }
  }
}
