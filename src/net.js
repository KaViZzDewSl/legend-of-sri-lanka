// Online play for up to four. The host runs the fight and sends snapshots; the guests send their stick and buttons.
// Three roads lead to every guest: a direct one (WebRTC), one through our own small server at the nearest Cloudflare place (server/relay), and one through public message servers far away. The last two always work, also between two mobile networks,
// so the lobby opens with whichever answers first and the game moves over to the direct one as soon as it is there.
let Peer; // opened only when somebody plays online: just loading it asks the browser for a phone line and takes seconds
const NEAR = 1; // our own relay (server/relay) is on Cloudflare; 0 = only the far servers
const PRE = 'rana-bima-4-', ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', LINE = ['network', 'server-error', 'socket-error', 'socket-closed', 'disconnected'], LOOK = 45000;
const STUN = [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }], BROKERS = ['wss://broker.emqx.io:8084/mqtt', 'wss://broker.hivemq.com:8884/mqtt'];
const en = new TextEncoder(), de = new TextDecoder(), rid = () => [...crypto.getRandomValues(new Uint8Array(8))].map(v => v.toString(16).padStart(2, '0')).join('');
// just enough MQTT to talk to a room. What is sent is encrypted with a key made from the room code
class Relay {
  constructor(url, room, topics, on) { this.url = url; this.room = room; this.topics = topics; this.on = on; this.q = Promise.resolve(); this.dq = Promise.resolve(); this.n = 0; this.open(); }
  str(s) { const b = en.encode(s); return [b.length >> 8, b.length & 255, ...b]; }
  pkt(h, body) { const L = []; let n = body.length; do { let b = n & 127; n >>= 7; if (n) b |= 128; L.push(b); } while (n); const o = new Uint8Array(1 + L.length + body.length); o[0] = h; o.set(L, 1); o.set(body, 1 + L.length); if (this.w?.readyState === 1) this.w.send(o); }
  open() {
    if (this.dead) return; let w; try { w = new WebSocket(this.url, 'mqtt'); } catch { return; } this.w = w; w.binaryType = 'arraybuffer'; let buf = new Uint8Array(0); const slow = setTimeout(() => { if (!this.ok) w.close(); }, 9000);
    w.onopen = () => this.pkt(0x10, [...this.str('MQTT'), 4, 2, 0, 60, ...this.str('rb' + rid())]);
    w.onmessage = e => { if (this.w !== w) return; this.rx = Date.now(); const a = new Uint8Array(e.data), b = new Uint8Array(buf.length + a.length); b.set(buf); b.set(a, buf.length); let p = 0;
      for (;;) { let i = p + 1, n = 0, m = 0, c; do { if (i >= b.length) { buf = b.slice(p); return; } c = b[i++]; n |= (c & 127) << m; m += 7; } while (c & 128 && m < 28); if (i + n > b.length) { buf = b.slice(p); return; } this.take(b[p], b.subarray(i, i + n)); p = i + n; if (p >= b.length) { buf = new Uint8Array(0); return; } } };
    w.onclose = () => { clearTimeout(slow); if (this.w !== w) return; this.ok = false; clearInterval(this.pi); if (!this.dead) this.re = setTimeout(() => this.open(), Math.min(8000, 600 * 2 ** this.n++)); };
  }
  take(h, b) {
    const t = h >> 4; if (t === 2) { if (b[1]) return this.w.close(); this.pkt(0x82, [0, 1, ...this.topics.flatMap(x => [...this.str(this.room.t + x), 0])]); }
    else if (t === 9) { this.ok = true; this.n = 0; clearInterval(this.pi); this.pi = setInterval(() => this.time(), 20000); this.time(); setTimeout(() => this.time(), 700); this.on.up?.(this); }
    else if (t === 13) { const v = performance.now() - this.t0; this.ms = Math.min(this.ms || 9e3, v); }
    else if (t === 3) { const n = b[0] << 8 | b[1]; this.unseal(b.slice(2 + n)); }
  }
  unseal(x) { if (x.length > 200000) return; this.dq = this.dq.then(async () => { try { const d = JSON.parse(de.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: x.subarray(0, 12) }, this.room.key, x.subarray(12)))); if (!this.dead) this.on.msg(d, this); } catch { } }); }
  send(x, d) { if (!this.ok) return; const s = en.encode(JSON.stringify(d)), iv = crypto.getRandomValues(new Uint8Array(12)); this.q = this.q.then(async () => { try { const c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, this.room.key, s)), b = new Uint8Array(12 + c.length); b.set(iv); b.set(c, 12); this.put(x, b); } catch { } }); }
  time() { this.t0 = performance.now(); this.pkt(0xC0, []); } // how far away this server is
  put(x, sealed) { this.pkt(0x30, [...this.str(this.room.t + x), ...sealed]); }
  get jam() { return (this.w?.bufferedAmount || 0) > 40000; }
  again() { this.ok = false; const w = this.w; this.w = null; clearInterval(this.pi); clearTimeout(this.re); if (w) { w.onclose = w.onmessage = null; w.close(); } this.n = 0; this.open(); }
  close() { this.q.then(() => { this.dead = true; clearInterval(this.pi); clearTimeout(this.re); this.w?.close(); }); }
}
// our own server, close by: the same parcels as Relay, without MQTT around them
class Near extends Relay {
  get near() { return true; }
  get ms() { return 1; }
  open() {
    if (this.dead) return; let w; try { w = new WebSocket(this.url); } catch { return; } this.w = w; w.binaryType = 'arraybuffer'; const slow = setTimeout(() => { if (!this.ok) w.close(); }, 9000);
    w.onopen = () => { if (this.w !== w) return; clearTimeout(slow); this.ok = true; this.n = 0; clearInterval(this.pi); this.pi = setInterval(() => { if (w.readyState === 1) w.send('p'); }, 20000); this.on.up?.(this); };
    w.onmessage = e => { if (this.w !== w || typeof e.data === 'string') return; this.rx = Date.now(); this.unseal(new Uint8Array(e.data)); };
    w.onclose = () => { clearTimeout(slow); if (this.w !== w) return; this.ok = false; clearInterval(this.pi); if (!this.dead && this.n < 6) this.re = setTimeout(() => this.open(), Math.min(8000, 600 * 2 ** this.n++)); };
  }
  put(x, sealed) { const t = en.encode(x), b = new Uint8Array(1 + t.length + sealed.length); b[0] = t.length; b.set(t, 1); b.set(sealed, 1 + t.length); if (this.w?.readyState === 1) this.w.send(b); }
}
export class Net {
  constructor(on, o = {}) {
    this.o = { pre: PRE, abc: ABC, len: 5, tag: '', ...o }; if (o.pre) this.o.tag = o.pre; this.on = on; this.tries = 0; this.links = new Map(); this.seq = 0; this.last = 0; this.quiet = 100000; this.max = o.max || 4; this.R = [];
    // only a page that is really closing says goodbye; switching to another app must not close the room
    addEventListener('pagehide', this.bye = e => { if (!e.persisted && !this.dead) this.close(); });
    // a phone freezes the game while another app is in front and the servers forget the room: sign in again on the way back
    this.see = () => { if (document.hidden) { this.away = Date.now(); return; } if (this.away && Date.now() - this.away > 2000) this.wake(); this.away = 0; };
    document.addEventListener('visibilitychange', this.see); addEventListener('online', this.up = () => this.wake());
  }
  get rtt() { let m = 0; for (const l of this.links.values()) m = Math.max(m, l.rtt); return m; }
  get fine() { return this.isHost ? this.shown : this.ok; }
  get direct() { return [...this.links.values()].every(l => l.rtc?.open); }
  fail(e) { if (this.dead || this.fine) return; clearTimeout(this.to); this.dead0 = 1; this.on.error?.(e?.type || 'failed'); }
  wake() { if (this.dead) return; for (const l of this.links.values()) l.rx = performance.now(); for (const r of this.R) r.again(); if (!this.p || !this.isHost && this.links.get(0)?.rtc?.open) return; if (this.p.open && !this.p.disconnected) this.p.disconnect(); this.tries = 0; this.again(0); }
  again(ms = Math.min(8000, 500 * 2 ** this.tries++)) { if (this.dead) return; clearTimeout(this.re); this.re = setTimeout(() => { if (this.dead) return; if (this.p.destroyed) this.start(); else if (this.p.disconnected) this.p.reconnect(); }, ms); }
  async start() {
    Peer ||= (await import('peerjs')).Peer; if (this.dead) return; const o = { config: { iceServers: STUN } }, p = this.p = this.isHost ? new Peer(this.o.pre + this.code, o) : new Peer(o), mine = f => e => { if (!this.dead && this.p === p) f(e); };
    p.on('open', mine(() => { this.tries = 0; if (this.isHost) { this.shown = 1; this.on.code?.(this.code); } else this.knock(); }));
    p.on('disconnected', mine(() => { if (this.fine) return this.isHost ? this.again() : 0; this.on.wait?.('line'); this.again(); }));
    p.on('error', mine(e => { if (LINE.includes(e.type)) { if (!this.fine) this.on.wait?.('line'); if (this.tries > 6 && !this.R.some(r => r.ok)) this.fail(e); return this.again(); } if (e.type === 'unavailable-id') { /* the server has not yet noticed that the old line is gone */ if (this.shown) return this.again(2500); this.newCode(); return this.again(0); } if (e.type === 'peer-unavailable') return this.miss(e); if (!this.R.some(r => r.ok)) this.fail(e); }));
    if (this.isHost) p.on('connection', mine(c => { const g = String(c.metadata?.g || ''); if (g) this.wire(c, g); else c.close(); }));
  }
  newCode() { this.code = [...crypto.getRandomValues(new Uint16Array(this.o.len))].map(v => this.o.abc[v % this.o.abc.length]).join(''); this.R.forEach(r => r.close()); this.R = []; this.relay(); }
  async relay() {
    if (!crypto.subtle || !globalThis.WebSocket) return; const code = this.code, h = async s => new Uint8Array(await crypto.subtle.digest('SHA-256', en.encode(s))), t = await h('rb4 room ' + this.o.tag + code), key = await crypto.subtle.importKey('raw', await h('rb4 key ' + this.o.tag + code), 'AES-GCM', false, ['encrypt', 'decrypt']); if (this.dead || this.code !== code) return;
    const room = { key, t: 'rbima4/' + [...t.subarray(0, 12)].map(v => v.toString(16).padStart(2, '0')).join('') + '/' };
    const near = NEAR && location.protocol === 'https:' ? [`wss://${location.host}/api/room/${room.t.split('/')[1]}?as=${this.isHost ? 'h' : this.g}`] : [];
    this.R = [...near, ...BROKERS].map((u, i) => new (i < near.length ? Near : Relay)(u, room, this.isHost ? ['h'] : ['a', this.g], this.isHost ? { up: () => { this.shown = 1; this.on.code?.(this.code); }, msg: (m, r) => this.heard(m, r) } : { up: r => this.hello(r), msg: (m, r) => this.fromHost(m, 0, r) }));
  }
  host() { this.isHost = true; this.slot = 0; this.ok = true; this.newCode(); this.start(); this.beat(); }
  join(code) { this.g = rid(); this.code = code.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, this.o.len); this.end = Date.now() + (this.o.look || LOOK); this.relay(); this.start(); this.hi = setInterval(() => { if (this.ok || this.dead) return clearInterval(this.hi); if (Date.now() > this.end) return this.fail({ type: 'peer-unavailable' }); this.R.forEach(r => this.hello(r)); }, 1500); }
  hello(r) { if (!this.dead && r.ok && !this.ok && !this.dead0) r.send('h', { g: this.g, d: { k: 'hello' } }); }
  // guest: the direct road. The friend may still be in the chat app where the code was sent, so keep knocking for a while
  knock() { if (this.dead || this.dead0 || this.links.get(0)?.rtc?.open) return; clearTimeout(this.to); this.wire(this.p.connect(this.o.pre + this.code, { reliable: !this.o.fast /* fast: a late packet never holds up the next one */, serialization: 'json', metadata: { g: this.g } })); this.to = setTimeout(() => this.miss({ type: 'timeout' }), 10000); }
  miss() { if (this.dead || this.dead0 || this.links.get(0)?.rtc?.open) return; clearTimeout(this.to); if (Date.now() > this.end) return; if (!this.ok) this.on.wait?.('room'); this.to = setTimeout(() => { if (this.p.open && !this.p.disconnected) this.knock(); else { this.again(0); this.to = setTimeout(() => this.miss(), 5000); } }, 2500); }
  wire(c, g) {
    c.on('open', () => { if (this.dead) return c.close(); if (g) { const l = this.admit(g, m => { if (c.open) c.send(m); }); if (!l) return setTimeout(() => c.close(), 400); l.rtc = c; this.greet(l); this.on.up?.(l.slot); } else { this.link0().rtc = c; clearTimeout(this.to); } });
    c.on('data', m => { if (g) this.heard({ ...m, g }); else this.fromHost(m, c); });
    const off = () => { for (const l of this.links.values()) if (l.rtc === c) { l.rtc = null; if (!l.relay && (this.isHost || !this.R.some(r => r.ok))) this.lose(l); } }; c.on('close', off); c.on('error', off);
  }
  link0() { let l = this.links.get(0); if (!l) this.links.set(0, l = { slot: 0, rx: performance.now(), rtt: 0, ev: [] }); return l; }
  admit(g, say) { for (const l of this.links.values()) if (l.g === g) return l; const s = [1, 2, 3].find(i => !this.links.has(i)); if (!s || this.links.size + 1 >= this.max || this.shut) { say({ n: 0, d: { k: 'no', why: this.shut ? 'busy' : 'full' } }); return null; } const l = { g, slot: s, rx: performance.now(), rtt: 0, ev: [] }; this.links.set(s, l); return l; }
  greet(l) { this.to1(l, { k: 'hi', slot: l.slot }); if (!l.in) { l.in = 1; this.on.join?.(l.slot); } }
  heard(m, r) { if (this.dead || !m || typeof m.d !== 'object' || !m.d || typeof m.g !== 'string') return; let l = [...this.links.values()].find(q => q.g === m.g); if (m.d.k === 'hello' && r) { l = this.admit(m.g, x => r.send(m.g, x)); if (l) { l.relay ||= r; this.greet(l); } return; } if (!l) return; if (r && l.relay !== r) l.relay = r; this.got(l, m.d); }
  fromHost(m, c, r) { if (this.dead || !m || typeof m.d !== 'object' || !m.d) return; const l = this.link0(), d = m.d; if (d.k === 'no') { if (!this.ok) this.fail({ type: d.why === 'busy' ? 'busy' : 'full' }); return; } if (r) { if (!l.relay || !l.relay.ok || r.ms < (l.relay.ms || 9e3) * .8) l.relay = r; } /* the same message can come by both roads */ if (m.n <= this.last && !this.o.fast) return; this.last = m.n; if (d.k === 'hi') { if (!this.ok) { this.ok = true; this.slot = d.slot | 0; clearInterval(this.hi); this.beat(); this.on.open?.(); } return; } if (this.ok) this.got(l, d); }
  got(l, d) { l.rx = performance.now(); if (d.k === 'bye') return this.lose(l); if (d.k === 'ping') return this.to1(l, { k: 'pong', t: d.t }); if (d.k === 'pong') { const q = performance.now() - d.t; l.rtt = !l.rtt || l.via !== !!l.rtc?.open ? q : l.rtt + (q - l.rtt) * .4; l.via = !!l.rtc?.open; return; } this.on.data?.(d, l.slot); }
  /* a killed app or a lost network says nothing, so enough quiet seconds count as gone. If this device itself was asleep, the count starts again */
  beat() { this.tk = performance.now(); this.pi = setInterval(() => { const n = performance.now(); this.closer(n); if (n - this.tk > 4000) for (const l of this.links.values()) l.rx = n; this.tk = n; for (const l of [...this.links.values()]) { if (n - l.rx > this.quiet) this.lose(l); else this.to1(l, { k: 'ping', t: n }); } }, 1500); }
  /* a guest who has to go through a server moves to the nearest one that answers; the host follows him there */
  closer(n) { if (this.isHost) return; const l = this.links.get(0); if (!l?.relay || l.rtc?.open) return; const b = this.R.filter(r => r.ok && r.ms).sort((x, y) => x.ms - y.ms)[0]; if (b && b !== l.relay && (!l.relay.ok || b.ms < (l.relay.ms || 9e3) * .8)) b.send('h', { g: this.g, d: { k: 'ping', t: n } }); }
  lose(l) { if (this.dead || this.links.get(l.slot) !== l) return; this.links.delete(l.slot); l.rtc?.close(); if (this.isHost) this.on.leave?.(l.slot); else this.on.close?.(); }
  to1(l, d) { const m = this.isHost ? { n: ++this.seq, d } : { d }; if (l.rtc?.open) l.rtc.send(m); else if (this.isHost) l.relay?.send(l.g, m); else (l.relay?.ok ? l.relay : this.R.find(r => r.ok))?.send('h', { g: this.g, d }); }
  // host: to everybody, guest: to the host
  send(d) { if (!this.isHost) { const l = this.links.get(0); if (l) this.to1(l, d); return; } const m = { n: ++this.seq, d }, S = new Set(); for (const l of this.links.values()) if (l.rtc?.open) l.rtc.send(m); else if (l.relay) S.add(l.relay); for (const r of S) r.send('a', m); }
  // the fight itself: thirty pictures a second on the direct road and on our own, fifteen on the far one. What happened in between is never dropped
  snap(d, e) { const n = ++this.seq, S = new Set(); for (const l of this.links.values()) if (l.rtc?.open) { l.ev.push(...e); if ((l.rtc.dataChannel?.bufferedAmount || 0) < 60000) { l.rtc.send({ n, d: { k: 's', d, e: l.ev } }); l.ev = []; } } else if (l.relay) S.add(l.relay); for (const r of S) { (r.ev ||= []).push(...e); if ((r.near || (r.k = (r.k || 0) + 1) % 2 === 0) && !r.jam) { r.send('a', { n, d: { k: 's', d, e: r.ev } }); r.ev = []; } } }
  input(d) { const l = this.links.get(0); if (!l) return; if (l.rtc?.open) return this.to1(l, d); this.pp = (this.pp || 0) | d.p; if ((this.ik = !this.ik) && !d.p && !l.relay?.near) return; this.to1(l, { ...d, p: this.pp }); this.pp = 0; }
  close() { if (this.dead) return; for (const l of this.links.values()) this.to1(l, { k: 'bye' }); this.dead = true; removeEventListener('pagehide', this.bye); document.removeEventListener('visibilitychange', this.see); removeEventListener('online', this.up); clearInterval(this.pi); clearInterval(this.hi); clearTimeout(this.to); clearTimeout(this.re); const p = this.p, L = [...this.links.values()]; this.R.forEach(r => r.close()); setTimeout(() => { L.forEach(l => l.rtc?.close()); p?.destroy(); }, 150); }
}
