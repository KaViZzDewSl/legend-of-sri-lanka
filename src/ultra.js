// Extra passes for strong graphics cards: shade where things touch, and a lens that keeps the fight sharp and lets the background go soft.
import * as THREE from 'three';
import { Pass, FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
const VS = 'varying vec2 u; void main(){u=uv; gl_Position=vec4(position.xy,0.,1.);}', POS = 'uniform sampler2D dep; uniform mat4 pi; vec3 P(vec2 q){ vec4 a=pi*vec4(vec3(q,texture2D(dep,q).r)*2.-1.,1.); return a.xyz/a.w; }';
const N = 12, mk = (f, u) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: f, depthTest: false, depthWrite: false });
export class Ultra extends Pass {
  constructor(cam, w, h, max = 0) {
    super(); this.max = max; this.one = new THREE.DepthTexture(1, 1); this.one.compareFunction = THREE.LessEqualCompare; const X = this.X = { sm: { value: this.one }, sM: { value: new THREE.Matrix4() }, ci: { value: cam.matrixWorld }, sv: { value: new THREE.Vector3(0, 1, 0) }, cK: { value: 0 }, vK: { value: 0 } }; this.cam = cam; this.ao = new THREE.WebGLRenderTarget(w >> 1, h >> 1, { depthBuffer: false }); this.focus = 4; this.rt = new THREE.WebGLRenderTarget(w >> 2, h >> 2, { depthBuffer: false }); this.sun = new THREE.Vector3(0, 0, 0); this.rays = 0;
    const d = { value: null }, pi = { value: cam.projectionMatrixInverse }, pj = { value: cam.projectionMatrix }, px = { value: new THREE.Vector2(1 / w, 1 / h) }; this.d = d; this.px = px;
    this.A = mk(`${max ? 'uniform highp sampler2DShadow sm; uniform mat4 sM,ci; uniform vec3 sv; uniform float cK,vK;' : ''} varying vec2 u; uniform mat4 pj; uniform vec2 px; ${POS} ${max ? `
      float VOL(vec3 p,vec2 fc){ if(vK<=0.) return 0.; float L=min(length(p),13.), s=0., j=fract(52.9829189*fract(dot(fc,vec2(.06711056,.00583715)))); vec3 d=normalize(p); for(int i=0;i<18;i++){ float z=L*(float(i)+j)/18.; vec3 w=(ci*vec4(d*z,1.)).xyz; vec4 c=sM*vec4(w,1.); c.xyz/=c.w; float lit=(c.x<0.||c.x>1.||c.y<0.||c.y>1.||c.z>1.)?1.:texture(sm,vec3(c.xy,c.z-.0015)); s+=lit*exp(-max(0.,w.y)*.42); } return clamp(s/18.*L/13.,0.,1.); }` : ''}
      void main(){ vec3 p=P(u); if(-p.z>26.){ gl_FragColor=vec4(1.,1.,0.,1.); ${max ? 'gl_FragColor.b=VOL(p,gl_FragCoord.xy);' : ''} return; }
        vec2 e=px*2.; vec3 r=P(u+vec2(e.x,0.)),l=P(u-vec2(e.x,0.)),t=P(u+vec2(0.,e.y)),b=P(u-vec2(0.,e.y)); vec3 dx=abs(r.z-p.z)<abs(p.z-l.z)?r-p:p-l, dy=abs(t.z-p.z)<abs(p.z-b.z)?t-p:p-b; vec3 n=normalize(cross(dx,dy));
        vec2 c=mod(floor(gl_FragCoord.xy),4.); float a0=(c.x*4.+c.y)/16.*6.2832, j=fract(dot(c,vec2(.375,.71))+.13), s=0.; float R=.34, k=R*pj[1][1]*.5/-p.z; vec2 as=vec2(px.x/px.y,1.); k=min(k,.16);
        for(int i=0;i<${N};i++){ float f=(float(i)+j)/${N}., g=a0+float(i)*2.39996; vec3 v=P(u+vec2(cos(g),sin(g))*as*k*f)-p; float L=dot(v,v); s+=max(0.,dot(v,n)-.012+p.z*.0012)/(L+.0015)*max(0.,1.-L/(R*R))*sqrt(L); }
        float cs=1.; ${max ? `if(cK>0.&&dot(n,sv)>.02){ float hit=0.; for(int i=0;i<14;i++){ float f=(float(i)+j)/14.; vec3 q=p+n*.006+sv*(.012+.20*f*f); vec4 s4=pj*vec4(q,1.); vec2 uv=s4.xy/s4.w*.5+.5; if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.) break; float dz=P(uv).z-q.z; if(dz>.006&&dz<.11){ hit=max(hit,1.-f*.8); break; } } cs=1.-hit*cK; }` : ''}
        gl_FragColor=vec4(clamp(1.-s*2.1/${N}.,0.,1.),cs,${max ? 'VOL(p,gl_FragCoord.xy)' : '0.'},1.); }`, { dep: d, pi, pj, px, ...(max ? X : {}) });
    this.B = mk(`varying vec2 u; uniform sampler2D tex,ao; uniform vec2 px; uniform float fc,on,aoK; uniform vec3 vC; uniform sampler2D ry; ${POS}
      float coc(float z){ return clamp((z-fc-1.9)/11.,0.,1.); }
      void main(){ float z=-P(u).z, w=0.; vec3 a=vec3(0.); vec2 e=px*2., o=(floor(u/e)+.5)*e; for(int x=0;x<4;x++) for(int y=0;y<4;y++){ vec2 q=o+(vec2(x,y)-1.)*e; float d=-P(q).z, k=max(.0001,1.-abs(d-z)*5.); a+=texture2D(ao,q).rgb*k; w+=k; } a/=w; float cs=a.g, vo=a.b; a=vec3(mix(1.,a.r,(1.-smoothstep(16.,26.,z))*aoK)); a*=mix(vec3(.50,.52,.58),vec3(1.),cs);
        vec3 c=texture2D(tex,u).rgb; float r=coc(z)*on; if(r>.03){ vec3 s=c; float n=1.; float rad=r*4.6/1080./px.y; for(int i=0;i<22;i++){ float f=sqrt((float(i)+.5)/22.), g=float(i)*2.39996; vec2 q=u+vec2(cos(g),sin(g))*f*rad*px; float k=coc(-P(q).z); k=k>=r*.6?1.:k*k; vec3 t=min(texture2D(tex,q).rgb,vec3(6.)); s+=t*k; n+=k; } c=s/n; }
        float l=dot(c,vec3(.33)); gl_FragColor=vec4(c*mix(vec3(a.r*.94+.02,a.g*.96+.01,a.b)*1.,vec3(1.),smoothstep(1.,3.,l))+texture2D(ry,u).rgb*vec3(1.,.86,.66)*.34+vC*vo,1.); }`, { vC: { value: new THREE.Vector3() }, aoK: { value: 1 }, ry: { value: this.rt.texture }, tex: { value: null }, ao: { value: this.ao.texture }, dep: d, pi, px, fc: { value: 4 }, on: { value: 1 } });
    
    this.C = mk(`varying vec2 u; uniform sampler2D tex; uniform vec3 sun; ${POS}
      void main(){ vec2 d=(sun.xy-u)/30.; vec2 q=u+d*fract(sin(dot(gl_FragCoord.xy,vec2(12.9,78.2)))*43758.5); vec3 s=vec3(0.); float w=1.; for(int i=0;i<30;i++){ if(q.x>=0.&&q.x<=1.&&q.y>=0.&&q.y<=1.){ float z=-P(q).z; vec3 c=min(texture2D(tex,q).rgb,vec3(3.)); s+=c*step(48.,abs(z))*smoothstep(.25,1.1,dot(c,vec3(.33)))*w; } w*=.955; q+=d; } gl_FragColor=vec4(s/30.*sun.z,1.); }`, { tex: { value: null }, dep: d, pi, sun: { value: this.sun } });
    this.q = new FullScreenQuad(this.A);
  }
  setSize(w, h) { this.ao.setSize(w >> 1, h >> 1); this.rt.setSize(w >> 2, h >> 2); this.px.value.set(1 / w, 1 / h); }
  render(gl, out, inp) { this.d.value = inp.depthTexture; this.q.material = this.A; gl.setRenderTarget(this.ao); this.q.render(gl); gl.setRenderTarget(this.rt); if (this.rays && this.sun.z > .01) { this.C.uniforms.tex.value = inp.texture; this.q.material = this.C; this.q.render(gl); } else { gl.clear(); } const u = this.B.uniforms; u.tex.value = inp.texture; u.fc.value = this.focus; this.q.material = this.B; gl.setRenderTarget(this.renderToScreen ? null : out); this.q.render(gl); }
  dispose() { this.one.dispose(); this.ao.dispose(); this.rt.dispose(); this.C.dispose(); this.A.dispose(); this.B.dispose(); this.q.dispose(); }
}
