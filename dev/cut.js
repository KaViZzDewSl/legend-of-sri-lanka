// Dev only: full-body cut-outs with a clear background for the select and VS screens.
import * as THREE from 'three'; import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { FighterView, preload } from '../src/view.js'; import { texReady } from '../src/human.js'; import { byId } from '../src/roster.js';
const W = 1800, H = 2000, gl = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); gl.setPixelRatio(1); gl.setSize(W, H, false); gl.setClearColor(0, 0); gl.shadowMap.enabled = true; gl.shadowMap.type = 2; gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;
const s = new THREE.Scene(), env = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), .04).texture; s.environment = env; s.environmentIntensity = .34;
const L = (c, i, x, y, z) => { const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); s.add(l); return l; }, key = L('#ffe2b8', 3.4, 2.6, 3.6, 3.4); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -1.6, right: 1.6, top: 2.8, bottom: -.3 }); key.shadow.bias = -.0004; key.shadow.normalBias = .012; const r1 = L('#fff', 4.5, -3, 2.6, -2.6), r2 = L('#ffb060', 3.2, 3, 2.2, -3);
const cam = new THREE.PerspectiveCamera(22, W / H, .1, 40);
export async function cut(id, clip = 'idle', t = .5, yaw = .55, o = {}) {
  await preload(id); const v = new FighterView(id, s, 1), f = { x: 0, y: 0, z: 0, yaw, st: 'idle', t, hp: 100, vx: 0, vz: 0, clip }; v.headT = v.headK = id === 'ravana' ? 1 : 0; await texReady(); r1.color.set(byId[id].c[0]).lerp(new THREE.Color('#fff'), .45);
  v.ov = { clip, ct: 0, x: 0, y: 0, z: 0, yaw, hold: 1 }; for (let i = 0; i < 60; i++) { v.ov.ct = t * Math.min(1, (i + 1) / 40); v.update(1 / 60, f, {}, false, null); v.headK = v.headT; }
  const D = 4.55, sp = 2 * D * Math.tan(11 * Math.PI / 180), look = (x, y) => { cam.position.set(x, y - .12, D); cam.lookAt(x, y, 0); }, hd = v.bone('head'), hp = v.bone('hips'), T = document.createElement('canvas'), tc = T.getContext('2d', { willReadFrequently: true }); T.width = 180; T.height = 200;
  let cx = hd.x * .6 + hp.x * .4, cy = hd.y - .45; look(cx, cy); s.updateMatrixWorld(true); gl.render(s, cam); await new Promise(r => setTimeout(r, 250)); gl.render(s, cam); tc.clearRect(0, 0, 180, 200); tc.drawImage(gl.domElement, 0, 0, 180, 200); const d = tc.getImageData(0, 0, 180, 200).data, hx = 90 + (hd.x - cx) / sp * 200 | 0; let top = 0; o: for (; top < 199; top++) for (let q = hx - 12; q < hx + 12; q++) if (d[(top * 180 + q) * 4 + 3] > 90) break o;
  cy = cy + sp * (.5 - top / 200) - sp * (.5 - .045); look(cx, cy); gl.render(s, cam);
  const C = document.createElement('canvas'); C.width = 900; C.height = 1000; const x = C.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(gl.domElement, 0, 0, 900, 1000); x.globalCompositeOperation = 'destination-in'; const g = x.createLinearGradient(0, 860, 0, 1000); g.addColorStop(0, '#000'); g.addColorStop(1, '#0000'); x.fillStyle = g; x.fillRect(0, 0, 900, 1000); v.dispose(); return C;
}
window.cut = cut;
