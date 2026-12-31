// Learn to fight: one thing at a time, and the next one opens only when the hands have done it.
// {L} and friends become the button's name on a phone and the key on a computer. mask = which buttons are awake.
import { B, HALF } from './sim.js';
const A = { L: B.L, H: B.H, P: B.P, G: B.G, BL: B.BL, D: B.D, J: B.J, U: B.U };
const calm = () => ({ f: 0, s: 0, b: 0 });
// walks up and throws one slow punch, then waits
const jabber = (s, m) => { const f = s.f[1], e = s.f[0], D = Math.hypot(e.x - f.x, e.z - f.z), I = calm(); m.w = (m.w || 0) + 1 / 60; if (D > 1.35) I.f = .7; else if (m.w > 1.5) { m.w = 0; I.b = B.L; } I.np = 1; return I; };
const place = (s, D) => { s.thr = s.pin = null; s.proj = []; s.zones = []; const [f, e] = s.f; f.x = -D / 2; e.x = D / 2; f.z = e.z = 0; for (const q of s.f) { q.y = q.vx = q.vy = q.vz = 0; q.inv = 0; q.stomped = 0; q.kicks = 0; s.set(q, 'idle'); } f.yaw = Math.PI / 2; e.yaw = -Math.PI / 2; };
export const STEPS = [
  { id: 'walk', btn: 'stick', n: 1, t: ['Walk', 'ඇවිදින්න'], d: ['Move with {stick}. Go any way you like.', '{stick} එකෙන් ඕන පැත්තකට යන්න.'], D: 3, tick: (s, m) => { const f = s.f[0]; m.v += Math.hypot(f.vx, f.vz) / 60; return m.v > 2.2; } },
  { id: 'run', btn: 'stick', n: 1, t: ['Run', 'දුවන්න'], d: ['Push {stick} all the way and keep it there. They run at once.', '{stick} එක අන්තිමටම තල්ලු කරලා තියාගෙන ඉන්න. එවෙලෙම දුවනවා.'], k: ['Hold {stick} towards the other fighter and keep it down. They run at once.', '{stick} එකක් තද කරගෙනම ඉන්න. එවෙලෙම දුවනවා.'], D: HALF * 2 - .8, tick: (s, m) => { m.v += s.f[0].sprint ? 1 / 60 : 0; return m.v > .5; } },
  { id: 'punch', btn: 'L', n: 3, on: ['L'], t: ['Punch', 'පන්ච්'], d: ['Get close and press {L}.', 'ළඟට ගිහින් {L} ඔබන්න.'], D: 1.7, ev: (e, s) => e.k === 'hit' && e.w === 1 },
  { id: 'kick', btn: 'H', n: 2, on: ['H'], t: ['Kick', 'කික්'], d: ['{H} is slower and hits harder.', '{H} ටිකක් හෙමින්, ඒත් සැරයි.'], D: 1.8, ev: (e, s) => e.k === 'hit' && e.w === 1 },
  { id: 'combo', btn: 'L', n: 1, on: ['L', 'H'], t: ['Combo', 'Combo එකක්'], d: ['Three in a row, quickly: {L} {L} {H}', 'දිගටම තුනක් ඉක්මනට: {L} {L} {H}'], D: 1.5, ev: (e, s) => e.k === 'hit' && e.w === 1 && e.combo >= 3 },
  { id: 'rush', btn: 'L', n: 1, on: ['L', 'H'], t: ['Running shot', 'දුවගෙන ගහන එක'], d: ['Run at them and press {L} on the way.', 'එයා පැත්තට දුවගෙන යන ගමන් {L} ඔබන්න.'], D: HALF * 2 - .8, tick: (s, m) => { const [f, e] = s.f, D = Math.hypot(e.x - f.x, e.z - f.z); m.n = D < 1.5 && !m.r && !s.thr ? (m.n || 0) + 1 / 60 : 0; if (m.n > 1) { m.n = 0; place(s, HALF * 2 - .8); } if (m.r && f.st !== 'rush' && !s.thr && (m.q = (m.q || 0) + 1 / 60) > 1.2) m.r = m.q = 0; return false; }, ev: (e, s, m) => { if (e.k === 'rush' && e.w === 0) m.r = 1, m.q = 0; return m.r && (e.k === 'hit' && e.w === 1 || s.thr?.type === 'spear'); } },
  { id: 'block', btn: 'BL', n: 2, on: ['BL'], t: ['Block', 'වළක්වන්න'], d: ['They will punch. Hold {BL} down.', 'එයා ගහනවා. {BL} තද කරගෙන ඉන්න.'], D: 2.2, ai: jabber, ev: (e, s) => (e.k === 'block' || e.k === 'parry') && e.w === 0 },
  { id: 'dodge', btn: 'D', n: 2, on: ['D'], t: ['Dodge', 'මඟහරින්න'], d: ['When the punch comes, press {D}.', 'පන්ච් එක එනකොටම {D} ඔබන්න.'], D: 2.2, ai: jabber, ev: (e, s) => e.k === 'dodge' && e.w === 0 },
  { id: 'grab', btn: 'G', n: 1, on: ['G'], t: ['Grab and slam', 'අල්ලලා බිම ගහන්න'], d: ['Stand close and press {G}.', 'ළඟටම ගිහින් {G} ඔබන්න.'], D: 1.6, tick: (s, m) => { if (s.thr?.a === 0) m.g = 1; return !!m.g && !s.thr; } },
  { id: 'power', btn: 'P', n: 2, on: ['P'], t: ['Power', 'බලය'], d: ['Press {P}. Try it again with {stick} forward or back: each way is a different power.', '{P} ඔබන්න. {stick} ඉස්සරහට හරි පස්සට හරි අල්ලන් ආයෙ ඔබන්න, වෙන වෙන බල එනවා.'], D: 2.4, ev: (e, s) => e.k === 'power' && e.w === 0 },
  { id: 'super', btn: 'U', n: 1, on: ['U'], t: ['Super shot', 'Super shot එක'], d: ['The ring is full. Get close and press {U}.', 'රවුම පිරිලා. ළඟට ගිහින් {U} ඔබන්න.'], D: 1.8, tick: (s, m) => { const f = s.f[0]; if (!m.c && f.st !== 'ult') f.rage = 100; }, ev: (e, s, m) => { if (e.k === 'cine') m.c = 1; return e.k === 'cineend'; } },
  { id: 'pin', btn: 'G', n: 1, on: ['G'], t: ['Pin', 'Pin කරන්න'], d: ['They are down. Press {G} and hold them for the count.', 'එයා බිම. ළඟට ගිහින් {G} ඔබලා count එක යනකම් තියාගන්න.'], D: 1.5, set: s => { s.set(s.f[1], 'down', 'down'); }, tick: (s, m) => { const e = s.f[1]; if (!s.pin && e.st !== 'down') s.set(e, 'down', 'down'); if (!s.pin) e.t = Math.min(e.t, .3); e.hp = e.max * .3; if (s.pin) { s.pin.m = 0; if (s.pin.n >= 2) { s.pin = null; place(s, 1.6); return true; } } } },
  { id: 'out', btn: 'mash', n: 1, on: ['L', 'H', 'G', 'P', 'BL', 'J'], t: ['Kick out', 'ගැලවෙන්න'], d: ['Now you are down. Tap fast before three!', 'දැන් ඔයා බිම. 3 වෙන්න කලින් ඉක්මනට ඔබන්න!'], D: 1.2, set: s => { s.set(s.f[0], 'down', 'down'); s.startHold(1, 0); s.pin.need = 7; }, tick: (s, m) => { if (s.pin && s.pin.t > 2.9) { s.pin.t = .3; s.pin.n = 0; } }, ev: (e, s) => e.k === 'kickout' },
];
export class Tutor {
  constructor(o) { this.o = o; this.i = -1; this.left = 0; this.over = 0; }
  begin(s) { s.phase = 'fight'; this.go(s, 0); }
  go(s, i) { const p = STEPS[this.i = i]; this.m = { v: 0 }; this.c = 0; this.wait = 0; if (!p) { this.over = 1; this.o.end(); return; } s.f.forEach(f => { f.hp = f.max; f.buf = 0; f.en = 100; f.cd = [0, 0, 0]; f.rage = p.id === 'super' ? 100 : Math.min(f.rage, 60); }); place(s, p.D); p.set?.(s); this.o.show(i, 0); }
  mask() { const p = STEPS[this.i]; if (!p || this.wait) return 0; return (p.on || []).reduce((a, k) => a | A[k], 0); }
  think(s) { const p = STEPS[this.i]; return p?.ai && !this.wait ? p.ai(s, this.m) : calm(); }
  hit(s) { const p = STEPS[this.i]; if (++this.c >= p.n) { this.wait = 1.15; this.o.good(this.i); } else this.o.show(this.i, this.c); }
  ev(e, s) { const p = STEPS[this.i]; if (p && !this.wait && p.ev?.(e, s, this.m)) this.hit(s); }
  tick(s) { const p = STEPS[this.i]; if (!p || s.cin) return; if (s.phase !== 'fight') { s.phase = 'fight'; s.f.forEach(q => { q.wins = 0; }); return this.go(s, this.i); } const f = s.f; if (s.pin && p.id !== 'pin' && p.id !== 'out') { s.pin = null; f.forEach(q => s.set(q, 'idle')); f[1].x += f[1].x > f[0].x ? .7 : -.7; } if (p.id !== 'super') f[0].rage = Math.min(f[0].rage, 60); f.forEach(q => { q.hp = Math.max(q.hp, q.max * .5); }); if (this.wait) { this.wait -= 1 / 60; if (this.wait <= 0 && !s.thr && !s.pin) this.go(s, this.i + 1); else if (this.wait <= 0) this.wait = .05; return; } if (p.tick?.(s, this.m) === true) this.hit(s); }
}
