// The herd: water buffalo made of dust and gold light, for the herdsman demon.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
let G0, MT;
const blob = (x, y, z, sx, sy, sz, rx = 0) => { const g = new THREE.SphereGeometry(1, 22, 16); g.scale(sx, sy, sz); g.rotateX(rx); g.translate(x, y, z); return g; };
const limb = (p, r) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p.map(a => new THREE.Vector3(...a))), 14, r, 10);
const cone = (p, r0, r1, n = 26, m = 10) => { const c = new THREE.CatmullRomCurve3(p.map(a => new THREE.Vector3(...a))), g = new THREE.TubeGeometry(c, n, 1, m), q = g.attributes.position; for (let i = 0; i <= n; i++) { const o = c.getPointAt(i / n), r = r0 + (r1 - r0) * i / n; for (let j = 0; j <= m; j++) { const k = i * (m + 1) + j; q.setXYZ(k, o.x + (q.getX(k) - o.x) * r, o.y + (q.getY(k) - o.y) * r, o.z + (q.getZ(k) - o.z) * r); } } return g; };
// pull a pile of overlapping shapes onto one smooth skin: [centre, radii, tilt]
const B = [[0, 1.05, -.05, .36, .42, .82, 0], [0, 1.24, .48, .32, .42, .48, 0], [0, 1.08, -.58, .33, .38, .40, 0], [0, 1.16, .92, .19, .26, .42, -.35], [0, 1.06, 1.24, .15, .18, .27, .5], [0, .90, 1.44, .115, .11, .16, .5], [.15, .92, .48, .14, .30, .17, 0], [-.15, .92, .48, .14, .30, .17, 0], [.16, .95, -.58, .16, .32, .20, 0], [-.16, .95, -.58, .16, .32, .20, 0], [.19, 1.17, 1.10, .13, .045, .06, 0], [-.19, 1.17, 1.10, .13, .045, .06, 0]];
const field = (x, y, z) => { let s = 0; for (const [X, Y, Z, a, b, c, r] of B) { const cy = Math.cos(r), sy = Math.sin(r), py = y - Y, pz = z - Z, u = (x - X) / a, v = (py * cy + pz * sy) / b, w = (pz * cy - py * sy) / c, k = Math.hypot(u, v, w); s += Math.exp(-(k - 1) * Math.min(a, b, c) / .035); } return -.035 * Math.log(s + 1e-30); };
const skin = () => { const g = mergeGeometries(B.map(([x, y, z, a, b, c, r]) => { const q = new THREE.SphereGeometry(1, 34, 24); q.scale(a, b, c); q.rotateX(r); q.translate(x, y, z); return q; })), p = g.attributes.position, n = g.attributes.normal, e = .004, N = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); for (let k = 0; k < 9; k++) { const f = field(x, y, z); N.set(field(x + e, y, z) - f, field(x, y + e, z) - f, field(x, y, z + e) - f).divideScalar(e); const l = Math.max(.2, N.length()); N.normalize(); const m = Math.max(-.06, Math.min(.06, f / l)); x -= N.x * m; y -= N.y * m; z -= N.z * m; } p.setXYZ(i, x, y, z); n.setXYZ(i, N.x, N.y, N.z); } return g; };
function parts() {
  if (G0) return G0;
  const body = mergeGeometries([skin(), cone([[0, 1.2, -.92], [0, 1.0, -1.08], [.03, .6, -1.08]], .045, .02)]);
  const horn = mergeGeometries([1, -1].map(s => cone([[s * .11, 1.24, 1.13], [s * .36, 1.30, 1.04], [s * .56, 1.44, .86], [s * .50, 1.62, .66]], .062, .010)));
  const leg = f => mergeGeometries([cone(f ? [[0, 0, 0], [0, -.42, .02], [0, -.88, .0]] : [[0, 0, 0], [0, -.40, .10], [0, -.62, -.06], [0, -.90, -.02]], .135, .055), blob(0, -.93, .02, .072, .06, .09)]);
  const eye = mergeGeometries([1, -1].map(s => blob(s * .125, 1.11, 1.28, .022, .022, .028)));
  return G0 = { body, horn, fl: leg(1), bl: leg(0), eye };
}
const mat = () => MT ||= { b: new THREE.ShaderMaterial({ uniforms: { k: { value: 1 } }, vertexShader: 'varying vec3 n,v,w; void main(){ vec4 m=modelViewMatrix*vec4(position,1.); n=normalize(normalMatrix*normal); v=normalize(-m.xyz); w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*m; }', fragmentShader: 'varying vec3 n,v,w; uniform float k; float h(vec3 p){return fract(sin(dot(floor(p),vec3(12.9,78.2,37.7)))*43758.5);} void main(){ float d=max(0.,dot(normalize(n),v)), f=pow(1.-d,3.); vec3 c=mix(vec3(.035,.026,.022),vec3(.13,.10,.08),d*d); c+=vec3(.10,.07,.045)*max(0.,n.y)*(.7+.3*sin(w.y*90.+w.x*60.)); c+=vec3(1.,.58,.14)*f*1.1; gl_FragColor=vec4(c,1.); }' }), h: new THREE.MeshStandardMaterial({ color: '#cbb489', emissive: '#ffb030', emissiveIntensity: .5, roughness: .5 }), e: new THREE.MeshBasicMaterial({ color: '#ffd24a' }) };
export function bull() {
  const P = parts(), M = mat(), g = new THREE.Group(), L = []; const b = new THREE.Group(); b.add(new THREE.Mesh(P.body, M.b), new THREE.Mesh(P.horn, M.h), new THREE.Mesh(P.eye, M.e)); g.add(b);
  for (const [x, z, f] of [[.17, .50, 1], [-.17, .50, 1], [.17, -.58, 0], [-.17, -.58, 0]]) { const l = new THREE.Mesh(f ? P.fl : P.bl, M.b); l.position.set(x, .97, z); g.add(l); L.push(l); }
  // t: stride clock, k: 0 standing .. 1 full gallop
  g.userData.run = (t, k = 1) => { const a = t * 11; L[0].rotation.x = Math.sin(a) * .85 * k; L[1].rotation.x = Math.sin(a + .6) * .85 * k; L[2].rotation.x = Math.sin(a + 3.0) * .8 * k; L[3].rotation.x = Math.sin(a + 3.6) * .8 * k; b.position.y = Math.abs(Math.sin(a * .5 + .4)) * .10 * k; b.rotation.x = Math.sin(a + 1.2) * .09 * k + .10 * k; };
  g.scale.setScalar(1.08); return g;
}
