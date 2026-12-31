// The phone plays, the TV only shows it. The 3D picture and the sound go over the home Wi-Fi as video (WebRTC); bars, names and menus go as a copy of the page's own elements, so they stay sharp.
// Phone end: Cast. The TV end is tvscreen.js.
export const ICE = { iceServers: [{ urls: 'stun:stun.l.google.com:19302' }] };
const SKIP = new Set(['c', 'touch', 'edit', 'rot', 'padv', 'you']), DROP = /^(SCRIPT|STYLE|LINK|IFRAME|OBJECT|EMBED|VIDEO|AUDIO)$/;
// the connection's own description with every address in it, so one message is enough
export const gathered = (pc, ms = 1500) => new Promise(r => { if (pc.iceGatheringState === 'complete') return r(); const t = setTimeout(r, ms); pc.addEventListener('icegatheringstatechange', () => { if (pc.iceGatheringState === 'complete') { clearTimeout(t); r(); } }); });
// a home Wi-Fi can carry a sharp picture from the first second: without this the browser starts at a tenth of it and climbs slowly
const quick = s => s.replace(/(a=fmtp:(\d+) [^\r\n]*)/g, (m, l, n) => new RegExp('a=rtpmap:' + n + ' (H264|VP8|VP9|AV1)/', 'i').test(s) ? l + ';x-google-start-bitrate=9000;x-google-min-bitrate=3500;x-google-max-bitrate=16000' : m);
export class Cast {
  constructor(canvas, sound, say, on) { Object.assign(this, { canvas, sound, say, on }); this.id = Math.random().toString(36).slice(2, 10); this.ids = new WeakMap(); this.n = 0; this.start().catch(() => this.stop('failed')); }
  async start() {
    const pc = this.pc = new RTCPeerConnection(ICE), st = this.st = this.canvas.captureStream(), v = st.getVideoTracks()[0]; try { v.contentHint = 'motion'; } catch { }
    const t = pc.addTransceiver(v, { direction: 'sendonly', streams: [st] }); if (this.sound) { const a = this.sound.getAudioTracks()[0]; if (a) pc.addTransceiver(a, { direction: 'sendonly', streams: [st] }); }
    // H.264 first: phones make it and TVs read it in hardware
    try { const C = RTCRtpSender.getCapabilities('video').codecs; t.setCodecPreferences([...C.filter(c => /h264/i.test(c.mimeType)), ...C.filter(c => !/h264/i.test(c.mimeType))]); } catch { }
    const d = this.dc = pc.createDataChannel('ui', { ordered: true }); d.onopen = () => this.all(); d.onclose = () => { this.look?.disconnect(); };
    pc.onconnectionstatechange = () => { const s = pc.connectionState; if (s === 'connected') { this.up = 1; clearInterval(this.knock); this.tune(t.sender); this.on.up?.(); } else if (s === 'failed' || s === 'closed') this.stop('lost'); else if (s === 'disconnected') { clearTimeout(this.gone); this.gone = setTimeout(() => { if (pc.connectionState === 'disconnected') this.stop('lost'); }, 6000); } };
    await pc.setLocalDescription(await pc.createOffer()); await gathered(pc); if (this.dead) return; const go = () => { if (!this.ans) this.say({ k: 'sd', i: this.id, d: { type: 'offer', sdp: pc.localDescription.sdp } }); }; go(); let n = 0; this.knock = setInterval(() => { if (this.up) return clearInterval(this.knock); if (++n > 9) return this.stop('failed'); go(); }, 2000);
  }
  async tune(s) { try { const p = s.getParameters(); if (!p.encodings?.length) p.encodings = [{}]; Object.assign(p.encodings[0], { maxBitrate: 14e6, maxFramerate: 60, networkPriority: 'high', priority: 'high' }); p.degradationPreference = 'maintain-framerate'; await s.setParameters(p); } catch { } }
  async got(m) { if (m.i !== this.id || this.ans || m.d?.type !== 'answer') return; this.ans = 1; try { await this.pc.setRemoteDescription({ type: 'answer', sdp: quick(String(m.d.sdp)) }); } catch { this.ans = 0; } }
  // ---- the page
  key(e) { let i = this.ids.get(e); if (!i) this.ids.set(e, i = ++this.n); return i; }
  own(e) { for (let p = e; p; p = p.parentNode) { if (p === document.body) return 1; if (p.id && SKIP.has(p.id)) return 0; } return 0; }
  ser(e) { if (e.nodeType === 3) return e.data; if (e.nodeType !== 1 || DROP.test(e.tagName) || SKIP.has(e.id)) return null; const A = {}; for (const a of e.attributes) if (!a.name.startsWith('on')) A[a.name] = a.value; if (e.tagName === 'INPUT') A.value = e.value; const K = []; for (const c of e.childNodes) { const q = this.ser(c); if (q !== null && q !== '') K.push(q); } return [this.key(e), e.tagName, A, K]; }
  body() { const b = document.body, A = { class: b.className }; for (const a of b.attributes) if (a.name.startsWith('data-')) A[a.name] = a.value; return A; }
  all() { const w = innerWidth; this.put({ k: 'all', w, b: this.body(), v: document.documentElement.style.cssText, c: [...document.body.childNodes].map(c => this.ser(c)).filter(q => Array.isArray(q)) }); this.A = new Map(); this.K = new Set(); this.look?.disconnect(); this.look = new MutationObserver(L => this.seen(L)); this.look.observe(document.body, { childList: true, attributes: true, characterData: true, subtree: true }); }
  seen(L) { for (const m of L) { const e = m.target; if (m.type === 'attributes') { if (m.attributeName.startsWith('on')) continue; if (e !== document.body && !this.own(e)) continue; let s = this.A.get(e); if (!s) this.A.set(e, s = new Set()); s.add(m.attributeName); } else { const p = m.type === 'characterData' ? e.parentNode : e; if (p && this.own(p)) this.K.add(p); } } if (!this.t) this.t = setTimeout(() => this.flush(), 33); }
  flush() { this.t = 0; const d = this.dc; if (d?.readyState !== 'open') return; if (d.bufferedAmount > 400000) { this.t = setTimeout(() => this.flush(), 60); return; } const M = []; if (innerWidth !== this.w0) { this.w0 = innerWidth; M.push(['w', innerWidth]); }
    for (const p of this.K) { if (p !== document.body && !p.isConnected) continue; let up = 0; for (let q = p.parentNode; q; q = q.parentNode) if (this.K.has(q) && q !== document.body) { up = 1; break; } if (up) continue; M.push(['k', p === document.body ? 0 : this.key(p), [...p.childNodes].map(c => this.ser(c)).filter(q => q !== null)]); }
    for (const [e, s] of this.A) { if (!e.isConnected) continue; if (e === document.body) { M.push(['b', this.body()]); continue; } const i = this.ids.get(e); if (!i) continue; const o = {}; for (const n of s) o[n] = e.getAttribute(n); M.push(['a', i, o]); } this.A.clear(); this.K.clear(); if (M.length) this.put({ k: 'm', m: M }); }
  put(o) { const s = JSON.stringify(o), N = 15000, n = Math.ceil(s.length / N), i = this.q = (this.q || 0) + 1; if (n === 1) return this.dc.send(s); for (let k = 0; k < n; k++) this.dc.send('#' + i + ',' + k + ',' + n + '|' + s.slice(k * N, k * N + N)); }
  stop(why = '') { if (this.dead) return; this.dead = 1; clearInterval(this.knock); clearTimeout(this.gone); clearTimeout(this.t); this.look?.disconnect(); this.st?.getTracks().forEach(t => t.stop()); this.pc?.close(); this.on.end?.(why); }
}
