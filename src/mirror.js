// The floor as a mirror: the fight is drawn once more from below the ground, small, and the floor shader lays it into wet stone and puddles.
import * as THREE from 'three';
const BIAS = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1), f = new THREE.Vector3(), u = new THREE.Vector3(), t = new THREE.Vector3(), q = new THREE.Vector2(), old = new THREE.Color();
export class Mirror {
  constructor() { this.cam = new THREE.PerspectiveCamera(); this.rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: true }); this.m = new THREE.Matrix4(); this.k = 0; }
  // lvl 1: only the fighters and their powers. lvl 2: the whole place
  render(gl, ar, cam, lvl, keep) {
    const F = ar.floor, U = F?.material.userData.mir; if (!U) return; const on = lvl && F.visible && cam.position.y > .06; this.k += ((on ? 1 : 0) - this.k) * .2; U.uR.value = on ? 1 : 0; if (!on) return;
    gl.getDrawingBufferSize(q); const s = lvl > 1 ? .5 : .34, w = Math.max(2, q.x * s | 0), h = Math.max(2, q.y * s | 0); if (this.rt.width !== w || this.rt.height !== h) this.rt.setSize(w, h);
    const C = this.cam; cam.updateMatrixWorld(); f.set(0, 0, -1).transformDirection(cam.matrixWorld); u.set(0, 1, 0).transformDirection(cam.matrixWorld); C.position.set(cam.position.x, -cam.position.y, cam.position.z); C.up.set(u.x, -u.y, u.z); t.copy(C.position).add(f.set(f.x, -f.y, f.z)); C.lookAt(t); C.projectionMatrix.copy(cam.projectionMatrix); C.projectionMatrixInverse.copy(cam.projectionMatrixInverse); C.near = cam.near; C.far = cam.far; C.updateMatrixWorld(); C.matrixWorldInverse.copy(C.matrixWorld).invert();
    this.m.copy(BIAS).multiply(C.projectionMatrix).multiply(C.matrixWorldInverse); U.mR.value.copy(this.m); U.tR.value = this.rt.texture; U.pR.value.set(1 / w, 1 / h);
    const hid = []; for (const c of ar.s.children) if (c.visible && (c === F || lvl < 2 && c.isLight !== true && !keep.has(c))) { c.visible = false; hid.push(c); }
    const sm = gl.shadowMap, a = sm.autoUpdate, n = sm.needsUpdate, rt = gl.getRenderTarget(), al = gl.getClearAlpha(); gl.getClearColor(old); sm.autoUpdate = false; sm.needsUpdate = false; gl.setClearColor(0, 0); gl.setRenderTarget(this.rt); gl.clear(); gl.render(ar.s, C); gl.setRenderTarget(rt); gl.setClearColor(old, al); sm.autoUpdate = a; sm.needsUpdate = n; for (const c of hid) c.visible = true;
  }
}
export const mirU = () => ({ tR: { value: null }, mR: { value: new THREE.Matrix4() }, pR: { value: new THREE.Vector2(.01, .01) }, uR: { value: 0 }, uPd: { value: 0 } });
export const MIR_HEAD = 'uniform sampler2D tR; uniform mat4 mR; uniform vec2 pR; uniform float uR,uPd;';
export const MIR_BODY = `if(uR>0.){ vec4 rp=mR*vec4(vG.x,0.,-vG.y,1.); vec2 ru=rp.xy/rp.w+(normal.xy-nonPerturbedNormal.xy)*.05*(1.-pud); float dist=length(vViewPosition), sp=mix(7.,1.2,pud); vec4 rc=vec4(0.); for(int i=0;i<9;i++){ float a=float(i)*2.39996, f=sqrt(float(i)/9.); vec4 c=texture2D(tR,ru+vec2(cos(a),sin(a)*1.7)*f*sp*pR); rc+=vec4(min(c.rgb,vec3(4.)),c.a); } rc/=9.; float fr=pow(1.-clamp(dot(normalize(vViewPosition),nonPerturbedNormal),0.,1.),2.4), k=clamp(rc.a,0.,1.)*uR*mix(uPd*(.24+.50*fr),.42+.52*fr,pud)*(1.-smoothstep(16.,30.,dist)); outgoingLight=mix(outgoingLight,rc.rgb,clamp(k,0.,.92)); }
#include <opaque_fragment>`;
