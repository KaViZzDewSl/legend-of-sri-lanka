// The two of them face each other before the bell, and the last picture of a finish. Our own staging: over the shoulder, one face, the other face, then wide.
import * as THREE from 'three'; import { WINS } from './win.js'; import { VIS } from './fx.js';
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = u => (u = cl(u), u * u * (3 - 2 * u)), R = Math.random, F = Math.PI / 2;
const AX = 1.15, C1 = 1.5, C2 = 3.1, C3 = 4.7; export const MEET = 6.1;
// what each one does with the hands when the picture is on them; moves that need the whole body stay out of a close shot
const CLOSE = ['flex', 'cross2', 'point', 'beckon', 'chest', 'dustoff', 'laugh', 'ayu', 'roar', 'wave', 'raise', 'aimup'];
const act = id => WINS[id]?.k.map(q => q[1]).find(k => CLOSE.includes(k)) || 'cross2';
export function meet(S, t) { const B = S.V, wide = w => w.id === 'gurulu' || w.id === 'ravana', m = wide(B) && !wide(S.A) ? -1 : 1 /* never look past wings or ten heads */, s = t < C1 ? (m < 0 ? 1 : 0) : t < C2 ? 0 : 1, on = s ? B : S.A, q = s ? 1 : -1, k0 = t < C1 ? 0 : t < C2 ? C1 : C2;
  const h = on.d.scale || 1, stand = (w, x) => { S.put(w, x, 0, 0, 'i.stand2', t + (x > 0 ? 2 : 0), { yaw: x > 0 ? -F : F, eye: 1 }); };
  stand(S.A, -AX); stand(B, AX); for (const w of [S.A, B]) w.rig.plain = t < C3 ? 1 : 0;
  if (t >= C1 && t < C3) { const c = act(on.id); S.put(on, q * AX, 0, 0, c, t - k0, { yaw: -q * F, eye: 1 }); if (on.id === 'ravana') on.headT = 1; } else if (S.A.id === 'ravana' || B.id === 'ravana') (S.A.id === 'ravana' ? S.A : B).headT = 0;
  if (t >= C3) { S.put(S.A, -1.5, 0, 0, 'idle', t, { yaw: F }); S.put(B, 1.5, 0, 0, 'idle', t + .7, { yaw: -F }); }
  const hd = on.bone('head'), c = S.w(q * AX, 0, 0), want = hd.y + .06; S.hy = S.pt < k0 || !S.hy ? 1.6 * h : S.hy + (want - S.hy) * .08; if (S.pt < k0 + .05 && t > .05) S.hy = want; const H = S.hy, g = Math.max(1, h);
  if (t < C1 && wide(B) && m > 0) { const u = t / C1; S.cam(.5 - u * .5, 1.0 - u * .1, 5.4 - u * .4, 0, 1.35, 0, 38); }
  else if (t < C1) { const u = t / C1, bh = 1.6 * ((m < 0 ? S.A : B).d.scale || 1); S.cam(m * (AX + .95 - u * .12), Math.max(bh, H) + .02 - u * .04, .78 - u * .10, m * -AX, H - .30, 0, 30); } // the back of one is big and near, the other is small and sharp
  else if (t < C3) { const u = (t - k0) / 1.6; S.cam(q * (AX - (1.62 - u * .16) * g), H - .20 + u * .06, (.95 - u * .16) * g, q * AX, H - .17, 0, 33); }
  else { const u = sm((t - C3) / (MEET - C3)); S.cam(0, .42 + u * .34, 5.0 - u * .35, 0, 1.12, 0, 40); }
  S.at(.05, () => S.v.snd('drum')); S.at(C1, () => S.v.snd('bera1')); S.at(C2, () => S.v.snd('bera2')); S.at(C3, () => { S.v.snd('drum'); S.v.snd('bera3'); S.ar.cheer = .9; });
  if (t > C1 && t < C3 && R() < .35) { const p = S.w(q * (AX - .6) + (R() - .5), .5 + R() * 1.6, (R() - .5) * 1.6); S.fx.p(p.x, p.y, p.z, 0, .18, 0, { c: on.d.c[0], c2: on.d.c[1], size: .022, life: 1.6, drag: .3 }); }
  if (t > C3 + .05 && t < C3 + .5) { for (const x of [-1.5, 1.5]) { const p = S.w(x + (R() - .5) * .6, .04, (R() - .5) * .5); S.fx.smoke(p.x, p.y, p.z, '#d8c9ae', 1, .7, { size: .3 }); } }
  S.fx.light?.(c.x - (hd.x - c.x) * .5 - q * .9, H + .35, c.z + 1.3, '#ffd9b0', t < C3 ? 4 : 0, 6); }
// the finish is over: one last picture of the winner, low and near, with what is left behind them. Nobody moves, the lens creeps in and the dust hangs in the air
const ray = new THREE.Raycaster(), V3 = THREE.Vector3;
const hero = S => { const a = S.A, r = a.rig?.root?.position; if (!r || !a.g?.visible || a.visible === false) return 0; const hd = a.bone('head').clone(), H = hd.y - r.y; if (H < .9) return 0; const big = H / 1.62, yaw = a.ov?.yaw ?? S.yaw, props = []; for (const o of S.tmp) if (o.visible) o.traverse(m => { if (m.isMesh && m.visible && !m.isInstancedMesh && ![m.material].flat()[0]?.transparent) props.push(m); });
  for (const q of [.42, -.42, .85, -.85, 1.3, -1.3]) { const w = yaw + q, d = 2.85 * big, p = new V3(r.x + Math.sin(w) * d, r.y + .62 * big, r.z + Math.cos(w) * d); let ok = 1; for (const y of [H, H * .6]) { const e = new V3(hd.x, r.y + y, hd.z).sub(p), n = e.length(); ray.set(p, e.normalize()); ray.far = n; ray.near = 0; if (ray.intersectObjects(props, false).length) { ok = 0; break; } } if (!ok) continue;
    // the winner stands to one side; the side with the other one gets the room
    const v = S.V?.g?.visible ? S.V.bone('hips') : S.cl, sx = Math.cos(w), sz = -Math.sin(w), k = (v.x - r.x) * sx + (v.z - r.z) * sz >= 0 ? 1 : -1; return { p, l: new V3(r.x + sx * k * .5 * big, r.y + H * .72, r.z + sz * k * .5 * big), k }; } return 0; };
export function still(S, u, P, L) { if (S.hs === undefined) { S.hs = hero(S); S.v.cut = 1; } const s0 = S.hs; if (s0) { P.copy(s0.p); L.copy(s0.l); }
  if (s0) S.fx.light?.(P.x + (L.x - P.x) * .45, L.y + .9, P.z + (L.z - P.z) * .45, '#ffe2bd', 5, 6);
  const k = sm(u / 1.4) * .06 + u * .02, a = u * .05 * (s0?.k || 1), x = P.x - L.x, z = P.z - L.z, c = Math.cos(a), s = Math.sin(a); P.set(L.x + (x * c - z * s) * (1 - k), L.y + (P.y - L.y) * (1 - k), L.z + (x * s + z * c) * (1 - k));
  if (!S.motes) { S.motes = 1; const V = VIS[S.A.d.p[0].vis] || ['#ffe9b0', '#c98a3a']; for (let i = 0; i < 60; i++) { const f = .25 + R() * 1.1; S.fx.p(P.x + (L.x - P.x) * f + (R() - .5) * 2.6, L.y - 1.1 + R() * 2.2, P.z + (L.z - P.z) * f + (R() - .5) * 2.6, (R() - .5) * .05, .03 + R() * .06, (R() - .5) * .05, { c: V[0], c2: V[1], size: .014 + R() * .022, life: 3.2, drag: .1, g: 0 }); } }
  return s0 ? 37 : 0; }
// two short looks inside every entrance: the feet as they come onto the ground, and at the end the face, from a little below
const FT = .95, FC = 1.5;
export function looks(S, t, d) { const a = S.A, r = a.rig?.root?.position; if (!r || !a.g?.visible) return; const h = a.d.scale || 1, yaw = a.ov?.yaw ?? S.yaw;
  if (S.f0 === undefined && t > .3 && t < d - 3.2) { const f = a.bone('footL'), q = a.bone('hips'); if (Math.hypot(r.x, r.z) < 6.6 && f.y < .32 && q.y > .62 * h && Math.abs(q.y - f.y) > .5 * h) { S.f0 = t; S.v.cut = 1; } }
  if (S.f0 !== undefined && t < S.f0 + FT) { const u = (t - S.f0) / FT, w = yaw + .5 - u * .22, g = Math.max(1, h), R0 = 1.35 * g; S.cp.set(r.x + Math.sin(w) * R0, .17, r.z + Math.cos(w) * R0); S.cl.set(r.x, .30 * g + u * .1, r.z); S.fov = 40; return; }
  if (S.f0 !== undefined && !S.f1) { S.f1 = 1; S.v.cut = 1; }
  if (t > d - FC) { const hd = a.bone('head'); if (!S.f2) { S.f2 = hd.y > .8 ? 1 : 2; if (S.f2 === 1) { S.v.cut = 1; S.fh = hd.clone(); } } if (S.f2 === 1) { S.fh.lerp(hd, .1); const u = (t - d + FC) / FC, g = Math.max(1, h), w = yaw + .42 - u * .12, q = (1.30 - u * .16) * g; S.cp.set(S.fh.x + Math.sin(w) * q, S.fh.y - .20 * g, S.fh.z + Math.cos(w) * q); S.cl.set(S.fh.x, S.fh.y - .03, S.fh.z); S.fov = 33; } } }
