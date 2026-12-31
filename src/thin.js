// Fewer triangles for the gear a fighter carries. Phones get about a tenth of what a PC draws; the outline stays the same.
import * as THREE from 'three';
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { MeshoptSimplifier as M } from 'three/examples/jsm/libs/meshopt_simplifier.module.js';
export const thinReady = () => M.ready;
const count = g => (g.index ? g.index.count : g.attributes.position.count) / 3;
export function thin(root, max, err = .03) {
  if (!M.supported) return; const L = []; root.traverse(o => { if (o.isMesh && o.visible && !o.isInstancedMesh && (!o.isSkinnedMesh || o.userData.own && !FULL.has(o.geometry)) && o.geometry?.attributes.position) L.push(o); });
  const seen = new Map(); let sum = 0; for (const o of L) sum += count(o.geometry); if (sum <= max) return; const k = max / sum;
  for (const o of L) { const g0 = o.geometry, n = count(g0); if (n < 90) continue; let g = seen.get(g0); if (!g) { g = g0.index ? g0.clone() : mergeVertices(g0, 1e-5); const p = g.attributes.position; let P = p.array; if (!(P instanceof Float32Array) || p.isInterleavedBufferAttribute || p.itemSize !== 3) { P = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { P[i * 3] = p.getX(i); P[i * 3 + 1] = p.getY(i); P[i * 3 + 2] = p.getZ(i); } }
      const I = new Uint32Array(g.index.array), want = Math.max(60, Math.floor(n * k)) * 3; let [r] = M.simplify(I, P, 3, want, err); if (err > .01 && r.length > want * 1.6) { const s = M.simplify(I, P, 3, want, err * 4)[0]; if (s.length > 60) r = s; }
      g.setIndex(new THREE.BufferAttribute(p.count > 65535 ? new Uint32Array(r) : new Uint16Array(r), 1)); g.userData = g0.userData; seen.set(g0, g); }
    o.geometry = g; }
}
// Bodies, cloth and hair: the points stay, only the list of triangles gets shorter, so it costs no memory. The full list comes back while someone is being dressed, because cloth is cut from the body.
export const FULL = new WeakMap(), fat = P => { for (const g of [...Object.values(P.parts), P.neckless]) { const f = g && FULL.get(g); if (f) g.setIndex(f.full); } };
export function lean(meshes, k0) {
  if (!M.supported) return; for (const o of meshes) { const g = o.geometry, k = /teeth/.test(o.name) ? k0 * .4 : k0; /* 7000 triangles of teeth behind closed lips */ if (!o.isSkinnedMesh || !g?.index || /eye/.test(o.name) || g.index.count < 900) continue;
    let f = FULL.get(g); if (!f) FULL.set(g, f = { full: g.index, by: {} }); if (!f.by[k]) { const I = new Uint32Array(f.full.array), A = g.attributes, n = A.position.count, V = new Float32Array(n * 6), L = new Uint8Array(n), c = A.cut?.array; /* hems and seams stay as they are; elsewhere nothing moves more than a millimetre or two, or skin comes through the cloth */
      for (let i = 0; i < n; i++) { V[i * 6] = A.normal.getX(i); V[i * 6 + 1] = A.normal.getY(i); V[i * 6 + 2] = A.normal.getZ(i); V[i * 6 + 3] = A.uv ? A.uv.getX(i) : 0; V[i * 6 + 4] = A.uv ? A.uv.getY(i) : 0; if (c) { V[i * 6 + 5] = Math.min(.1, c[i]) * 10; if (c[i] < .025) L[i] = 1; } }
      if (c) for (let t = 0; t < I.length; t += 3) if (c[I[t]] < .025 || c[I[t + 1]] < .025 || c[I[t + 2]] < .025) L[I[t]] = L[I[t + 1]] = L[I[t + 2]] = 1;
      const r = M.simplifyWithAttributes(I, A.position.array, 3, V, 6, [.15, .15, .15, .2, .2, .5], L, Math.floor(I.length / 3 * k) * 3, k < .4 ? .004 : .0012)[0]; f.by[k] = new THREE.BufferAttribute(g.attributes.position.count > 65535 ? new Uint32Array(r) : new Uint16Array(r), 1); }
    g.setIndex(f.by[k]); }
}
