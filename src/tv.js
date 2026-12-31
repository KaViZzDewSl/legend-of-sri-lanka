// TV mode. The TV opens /tv, runs the game and shows a short code. A phone that types the code turns into a gamepad; a second phone is the second player.
// The phones send only what the thumbs do, straight over the home network (a data channel that never waits for a lost packet).
import qrcode from 'qrcode-generator'; import { Net } from './net.js';
export const TV = /[?&]tv\b/.test(location.search), OK = 1 << 20, BACK = 1 << 21, PAUSE = 1 << 22, GAME = OK - 1;
const OPT = { pre: 'legend-sl-tv-', abc: '0123456789', len: 4, max: 3, fast: 1, look: 20000 }, num = (v, a, b) => Math.min(b, Math.max(a, Math.floor(+v || 0)));
const ID = /^[A-Za-z0-9_-]{1,24}$/, ids = v => [...new Set((Array.isArray(v) ? v : []).filter(x => typeof x === 'string' && ID.test(x)))].slice(0, 60), map = (o, f) => Object.fromEntries(Object.entries(o && typeof o === 'object' ? o : {}).filter(([k]) => ID.test(k)).slice(0, 40).map(([k, v]) => [k, f(v)]).filter(e => e[1] !== undefined));
// a player's own things as they travel between phone and TV: only known fields, only plain numbers and names
export const trim = p => { p = p && typeof p === 'object' ? p : {}; const s = p.stat || {}; return { open: num(p.open, 0, 12), leaf: num(p.leaf, 0, 1e7), hi: num(p.hi, 0, 1e9), ad: num(p.ad, -9, 9), stars: (Array.isArray(p.stars) ? p.stars : []).slice(0, 12).map(v => num(v, 0, 3)), leg: map(p.leg, v => num(v, 0, 5)), got: ids(p.got), half: ids(p.half), belts: map(p.belts, v => typeof v === 'string' && ID.test(v) ? v : v ? 1 : undefined), stat: { t: num(s.t, 0, 1e9), f: num(s.f, 0, 1e7), w: num(s.w, 0, 1e7), cb: num(s.cb, 0, 9999), cn: num(s.cn, 0, 1e8), d: num(s.d, 0, 1e9), ...(s.old ? { old: 1 } : {}) } }; };
// what was won on the TV comes home; nothing the phone already had is ever lost
export const merge = (S, q) => { const p = trim(q), a = trim(S), k = Math.max(a.stars.length, p.stars.length); S.open = Math.max(a.open, p.open); S.leaf = p.leaf; S.hi = Math.max(a.hi, p.hi); S.stars = Array.from({ length: k }, (_, i) => Math.max(a.stars[i] || 0, p.stars[i] || 0)); S.leg = { ...a.leg }; for (const i in p.leg) S.leg[i] = Math.max(S.leg[i] || 0, p.leg[i]); S.got = [...new Set([...(S.got || []), ...p.got])]; S.half = [...new Set([...(S.half || []), ...p.half])]; S.belts = { ...(S.belts || {}), ...p.belts }; if (p.stat.f >= a.stat.f) S.stat = p.stat; };
export const qr = (text, dark = '#0b1720') => { const q = qrcode(0, 'M'); q.addData(text); q.make(); const n = q.getModuleCount(); let d = ''; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (q.isDark(y, x)) d += `M${x + 3} ${y + 3}h1v1h-1z`; return `<svg class="qr" viewBox="0 0 ${n + 6} ${n + 6}" shape-rendering="crispEdges" role="img" aria-label="QR"><path fill="#fff" d="M0 0h${n + 6}v${n + 6}H0z"/><path fill="${dark}" stroke="none" d="${d}"/></svg>`; };
// ---- the TV's end
export class Seats {
  constructor(on) {
    this.on = on; this.code = ''; this.v = [0, 1].map(() => ({ s: 0, n: '', x: 0, y: 0, b: 0, t: 0, t0: 0, q: 0, T: 0 })); this.st = {}; this.q = 0;
    const N = this.net = new Net({ code: c => { this.code = c; on.code(c); }, join: s => { const v = this.v.find(v => !v.s); if (v) Object.assign(v, { s, n: '', x: 0, y: 0, b: 0, t: 0, q: 0, me: 0, c: undefined }); }, up: () => this.say(), leave: s => { const i = this.v.findIndex(v => v.s === s); if (i < 0) return; const v = this.v[i]; v.s = v.x = v.y = v.b = v.t = 0; on.leave(i, v.n); this.say(); }, error() { }, data: (d, s) => this.got(d, s) }, OPT);
    N.quiet = 9000; N.host(); setInterval(() => this.say(), 1000);
  }
  got(d, s) {
    const i = this.v.findIndex(v => v.s === s), v = this.v[i]; if (!v) return;
    if (d.k === 'me') { if (!v.me) { v.me = 1; this.on.join(i, d); } this.say(); return; }
    if (d.k !== 'i' || !(d.n > v.q)) return; v.q = +d.n; const f = z => Math.min(1, Math.max(-1, +z || 0)), b = d.b | 0, n = b & ~v.b; v.x = f(d.x); v.y = f(d.y); v.b = b; if (n & GAME) { v.t |= n & GAME; v.t0 = performance.now() + 36; } this.at = performance.now(); if (n) this.on.press(i, n); const c = Array.isArray(d.c) ? d.c.map(Number) : 0; if (c && c[0] !== v.c) { const first = v.c === undefined && !c[0]; v.c = c[0]; if (!first) this.on.tap(i, c[1], c[2], Math.sign(c[3] || 0)); }
  }
  read(i) { const v = this.v[i]; if (!v?.s) return null; if (v.t && performance.now() > v.t0) v.t = 0; const o = v.o ||= { x: 0, y: 0, b: 0 }; o.x = v.x; o.y = v.y; o.b = v.b & GAME | v.t; return o; }
  set(st) { const k = JSON.stringify(st); if (k !== this.key) { this.key = k; this.st = st; this.say(); } }
  say() { if (this.net.links.size) this.net.send({ k: 'st', q: ++this.q, seats: this.v.map(v => v.s), ...this.st }); }
  buzz(i, ms) { const v = this.v[i], l = v?.s && this.net.links.get(v.s); if (l) this.net.to1(l, { k: 'v', ms }); }
  home(p) { const l = this.v[0].s && this.net.links.get(this.v[0].s); if (l) this.net.to1(l, { k: 'save', p }); }
}
// ---- the phone that runs the game while the TV only shows it: the second player's thumbs come by way of the TV
export class Two {
  constructor(on, say) { this.on = on; this.net = { send: say }; this.code = ''; this.v = [0, 1].map(() => ({ s: 0, n: '', x: 0, y: 0, b: 0, t: 0, t0: 0, q: 0, T: 0 })); this.v[1].s = 1; this.v[1].me = 1; this.st = {}; this.iv = setInterval(() => this.say(), 1000); }
  put(d) { const v = this.v[1]; if (d.s !== this.sl) { this.sl = d.s; v.q = 0; v.c = undefined; } if (d.d?.k === 'i') Seats.prototype.got.call(this, d.d, 1); }
  read(i) { if (performance.now() - (this.at || 0) > 1500) { const v = this.v[1]; v.x = v.y = v.b = v.t = 0; } /* a held stick says so five times a second: silence means the phone is gone */ return Seats.prototype.read.call(this, i); }
  set(st) { const k = JSON.stringify(st); if (k !== this.key) { this.key = k; this.st = st; this.say(); } }
  say() { this.net.send({ k: 'p2', ...this.st }); }
  buzz(i, ms) { if (i) this.net.send({ k: 'v2', ms }); }
  close() { clearInterval(this.iv); }
}
// ---- the phone's end
export class Pad {
  constructor(code, me, on) { this.code = code; this.me = me; this.on = on; this.n = 0; this.q = 0; this.last = ''; this.seat = -1; this.open(); this.iv = setInterval(() => { if (this.N?.ok && this.seat < 0 && !(performance.now() - this.at < 4000)) this.N.send(this.me()); if (this.busy > performance.now() || this.held) this.send(1); }, 200); }
  open() {
    if (this.dead) return; const N = this.N = new Net({ wait: k => this.on.wait(k), open: () => { this.live = 1; N.send(this.me()); }, error: e => { if (this.live) return this.again(); this.on.error(e); }, close: () => { if (this.N === N) { this.on.lost(); this.again(); } }, data: d => {
      if (d.k === 'sd') return this.on.sd?.(d); if (d.k === 'i2') return this.on.two?.(d); if (d.k === 'full') return this.on.error('full'); if (d.k === 'st') { if (d.q <= this.q) return; this.q = +d.q; if (d.cast) { this.at = performance.now(); return this.on.cast?.(d); } const i = (Array.isArray(d.seats) ? d.seats : []).indexOf(N.slot); if (i !== this.seat) { this.seat = i; if (i >= 0) this.on.ready(i); } this.on.state(d); } else if (d.k === 'v') this.on.buzz(Array.isArray(d.ms) ? d.ms.slice(0, 7).map(n => Math.min(320, Math.max(0, n | 0))) : Math.min(320, Math.max(0, d.ms | 0))); else if (d.k === 'save' && this.seat === 0) this.on.save(d.p); } }, OPT);
    N.quiet = 9000; N.join(this.code);
  }
  again() { const N = this.N; this.seat = -1; this.at = undefined; this.q = 0; this.last = ''; this.n = 0; if (N) { this.N = null; N.close(); } clearTimeout(this.re); this.re = setTimeout(() => this.open(), 700); }
  tap(v, n, d) { this.c = [(this.c?.[0] || 0) + 1, v, n, d || 0]; this.r ||= { x: 0, y: 0, b: 0 }; this.r.c = this.c; this.busy = performance.now() + 800; this.send(); }
  put(r) { this.r = { x: Math.round(r.x * 20) / 20, y: Math.round(r.y * 20) / 20, b: r.b | 0, ...(this.c && this.busy > performance.now() ? { c: this.c } : {}) }; const k = this.r.x + ',' + this.r.y, was = this.last.split('|'); this.held = this.r.x || this.r.y || this.r.b; if (k + '|' + this.r.b === this.last) return; if (!this.N?.links.get(0)?.rtc?.open && was[1] === String(this.r.b) && performance.now() - (this.sent || 0) < 60 && this.held) return; /* the slow road gets fewer stick moves */ this.last = k + '|' + this.r.b; this.busy = performance.now() + 800; this.send(); }
  send() { const l = this.N?.links.get(0); if (!l || !this.N.ok || !this.r) return; this.sent = performance.now(); this.N.to1(l, { k: 'i', n: ++this.n, ...this.r }); }
  get ms() { return Math.round(this.N?.links.get(0)?.rtt || 0); }
  get near() { return !!this.N?.links.get(0)?.rtc?.open; }
  close() { this.dead = 1; clearInterval(this.iv); clearTimeout(this.re); this.N?.close(); }
}
