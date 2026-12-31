// The same picture for less work, on every device: a lamp that is off, or behind a surface, is not worked out for it; fixed pieces of a place are joined; the sky is painted only where nothing stands before it.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { bake, held, sig } from './bake.js';
// 1. three.js works out all seven lamps at every pixel. A lamp that adds nothing (dark, or shining on the other side; skin lets light through a little past the edge, .24) is left out before its shine and its shadow are looked up: the sum stays exactly the same.
{
  const C = THREE.ShaderChunk, K = 'lights_fragment_begin', ON = `
#if defined( STANDARD ) && ! defined( USE_CLEARCOAT )
#define LIT ( directLight.color.r + directLight.color.g + directLight.color.b > 0.0 && dot( geometryNormal, directLight.direction ) > -0.25 )
#else
#define LIT true
#endif
`; let n = 0; const s = C[K].replace(/(get(?:Point|Spot|Directional)LightInfo\([^;]*;)([\s\S]*?)(RE_Direct\( directLight,[^;]*;)/g, (m, a, b, c) => { n++; return `${a}\n if ( LIT ) {${b}${c}\n }`; });
  if (n === 3) C[K] = s.replace('IncidentLight directLight;', 'IncidentLight directLight;\n' + ON);
}
// 2. everything of a place that never moves becomes a few big pieces
const look = o => { const m = o.material, q = m && !Array.isArray(m) ? [m.color?.getHex(), m.emissive?.getHex(), m.emissiveIntensity, m.opacity] : 0; return [...o.position.toArray(), ...o.quaternion.toArray(), ...o.scale.toArray(), o.visible, q].join(); };
export function settle(ar) {
  const s = ar.s, own = held(ar), mats = new Set(), all = []; s.traverse(o => { if (o !== s) all.push(o); });
  for (const v of Object.values(ar)) for (const q of [v].flat(2)) if (q?.isMaterial) mats.add(q);
  const was = all.map(look); for (const t of [.37, 1.9, 4.3, 11.1]) { for (const f of ar.anim) f(t, .016); all.forEach((o, i) => { if (look(o) !== was[i]) { own.add(o); if (o.material) mats.add(o.material); } }); } for (const f of ar.anim) f(0, .016);
  bake(s, own); s.updateMatrixWorld(true);
  const loose = new Set(), B = new Map(), go = (o, free) => { for (const c of [...o.children]) { const f = free && !own.has(c) && c.visible && !c.isLight; if (!f) loose.add(c); if (f && c.isMesh && !c.isSkinnedMesh && !c.isInstancedMesh && !c.children.length && !Array.isArray(c.material) && c.material.isMeshStandardMaterial && !c.material.transparent && c.onBeforeRender === THREE.Object3D.prototype.onBeforeRender && !c.morphTargetInfluences?.length && c.matrixWorld.determinant() > 0) { const g = c.geometry, k = (mats.has(c.material) ? c.material.uuid : sig(c.material)) + '#' + c.castShadow + c.receiveShadow + c.renderOrder + c.frustumCulled + '#' + Object.keys(g.attributes).sort().map(n => n + g.attributes[n].itemSize).join(); (B.get(k) || B.set(k, []).get(k)).push(c); } go(c, f); } }; go(s, true);
  let cut = 0; for (const L of B.values()) { if (L.length < 2) continue; const G = mergeGeometries(L.map(o => { const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); g.morphAttributes = {}; return g.applyMatrix4(o.matrixWorld); })); if (!G) continue; const a = L[0], m = new THREE.Mesh(G, a.material); m.castShadow = a.castShadow; m.receiveShadow = a.receiveShadow; m.renderOrder = a.renderOrder; m.frustumCulled = a.frustumCulled; for (const o of L) o.parent.remove(o); s.add(m); cut += L.length - 1; }
  const clear = o => { for (const c of [...o.children]) { clear(c); if (!loose.has(c) && !c.children.length && !own.has(c) && (c.isGroup || c.type === 'Object3D')) o.remove(c); } }; clear(s);
  s.traverse(o => { let f = o !== s && !o.isLight; for (let p = o; f && p && p !== s; p = p.parent) if (own.has(p) || loose.has(p)) f = false; if (f) { o.updateMatrix(); o.matrixAutoUpdate = false; } });
  if (ar.sky) ar.sky.renderOrder = 10; return cut;
}
