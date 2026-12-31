// src/pano.js
var SC = {
  sigiriya: { n: 0, sun: [-0.62, 0.3, -0.72], sc: [7.5, 4.9, 2.7], top: [0.1, 0.24, 0.52], hor: [0.95, 0.66, 0.42], fog: [0.9, 0.66, 0.46], fd: 42e-5, cl: 0.5, amb: 1, exp: 0.62 },
  home: { n: 0, hm: 1, sun: [-0.5, 0.15, -0.8], sc: [8.4, 4.3, 1.9], top: [0.1, 0.17, 0.4], hor: [1.05, 0.58, 0.32], fog: [0.95, 0.58, 0.38], fd: 3e-4, cl: 0.54, amb: 1, exp: 0.66 },
  lanka: { n: 1, sun: [0.55, 0.13, -0.82], sc: [8.5, 3.6, 1.3], top: [0.055, 0.06, 0.17], hor: [1.05, 0.36, 0.13], fog: [0.62, 0.24, 0.15], fd: 34e-5, cl: 0.56, amb: 0.8, exp: 0.95 },
  knuckles: { n: 2, sun: [0.7, 0.36, -0.55], sc: [7.4, 6, 4.2], top: [0.12, 0.3, 0.62], hor: [0.8, 0.84, 0.88], fog: [0.74, 0.8, 0.88], fd: 4e-4, cl: 0.52, amb: 1.15, exp: 0.55 },
  mirissa: { n: 3, sun: [-0.45, 0.72, 0.4], sc: [7.6, 7, 6], top: [0.07, 0.27, 0.72], hor: [0.62, 0.8, 0.95], fog: [0.66, 0.8, 0.92], fd: 16e-5, cl: 0.47, amb: 1.2, exp: 0.5 },
  galle: { n: 4, sun: [-0.5, 0.2, -0.8], sc: [2, 2.3, 2.8], top: [0.045, 0.075, 0.11], hor: [0.3, 0.4, 0.48], fog: [0.22, 0.3, 0.36], fd: 11e-4, cl: 0.86, amb: 0.75, exp: 0.95 },
  colombo: { n: 5, sun: [0.34, 0.42, -0.84], sc: [0.62, 0.74, 1.1], top: [0.014, 0.024, 0.07], hor: [0.15, 0.15, 0.22], fog: [0.085, 0.095, 0.16], fd: 6e-4, cl: 0.46, amb: 0.55, exp: 1.35 },
  nagadeepa: { n: 6, sun: [0.25, 0.1, -0.94], sc: [7.5, 4.2, 2.9], top: [0.13, 0.2, 0.45], hor: [1, 0.56, 0.46], fog: [0.88, 0.58, 0.5], fd: 3e-4, cl: 0.54, amb: 1, exp: 0.62 },
  ritigala: { n: 7, sun: [-0.42, 0.62, -0.55], sc: [5.6, 5.6, 4], top: [0.2, 0.34, 0.42], hor: [0.62, 0.74, 0.66], fog: [0.44, 0.56, 0.48], fd: 75e-4, cl: 0.6, amb: 0.9, exp: 0.7 },
  ella: { n: 8, sun: [-0.55, 0.42, -0.5], sc: [7.4, 6, 4], top: [0.1, 0.28, 0.62], hor: [0.84, 0.84, 0.8], fog: [0.72, 0.8, 0.82], fd: 3e-4, cl: 0.5, amb: 1.1, exp: 0.58 },
  sripada: { n: 9, sun: [0.42, 0.055, -0.9], sc: [4.6, 2.2, 1.1], top: [0.03, 0.045, 0.13], hor: [0.62, 0.3, 0.22], fog: [0.24, 0.2, 0.3], fd: 26e-5, cl: 0.47, amb: 0.75, exp: 0.95 },
  horton: { n: 10, sun: [0.6, 0.3, -0.6], sc: [7.4, 5.8, 3.8], top: [0.1, 0.27, 0.6], hor: [0.86, 0.84, 0.82], fog: [0.76, 0.82, 0.9], fd: 34e-5, cl: 0.5, amb: 1.1, exp: 0.56 },
  port: { n: 11, sun: [-0.52, 0.07, -0.84], sc: [2.6, 1.2, 0.55], top: [0.03, 0.05, 0.15], hor: [0.52, 0.26, 0.24], fog: [0.26, 0.2, 0.3], fd: 42e-5, cl: 0.52, amb: 0.8, exp: 0.92 }
};
var FS = (c) => `#version 300 es
precision highp float; precision highp int; out vec4 O; uniform vec2 uO,uR,uJ; 
const int N=${c.n}, HM=${c.hm || 0}; const vec3 SD=normalize(vec3(${c.sun})), SCOL=vec3(${c.sc}), TOP=vec3(${c.top}), HOR=vec3(${c.hor}), FOG=vec3(${c.fog}); const float FD=float(${c.fd}), CL=float(${c.cl}), AMB=float(${c.amb});
float h1(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*1.7); }
vec2 h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float h3(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
vec3 nd(vec2 x){ vec2 i=floor(x),f=fract(x),u=f*f*f*(f*(f*6.-15.)+10.),du=30.*f*f*(f*(f-2.)+1.); float a=h1(i),b=h1(i+vec2(1,0)),c=h1(i+vec2(0,1)),d=h1(i+vec2(1,1)); return vec3(a+(b-a)*u.x+(c-a)*u.y+(a-b-c+d)*u.x*u.y, du*(vec2(b-a,c-a)+(a-b-c+d)*u.yx)); }
float n2(vec2 p){ return nd(p).x; } float fb(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n2(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float f3(vec3 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n3(p); p=p*2.03+vec3(3.1,1.7,9.2); a*=.5; } return s; }
const mat2 M=mat2(.8,-.6,.6,.8);
float ero(vec2 p,int oct){ float a=0.,b=1.; vec2 d=vec2(0.); for(int i=0;i<oct;i++){ vec3 n=nd(p); d+=n.yz; a+=b*n.x/(1.+dot(d,d)); b*=.5; p=M*p*2.; } return a; }
float sm(float a,float b,float x){ return smoothstep(a,b,x); }
float ground(vec2 p,int oct){ float r=length(p), k=0.;
  if(HM==1){ float l=length((p-vec2(30.,-238.))*vec2(.55,1.)); float s=sm(205.+(fb(p*.015)-.5)*60.,150.,l); k=-2.6+(fb(p*.004)-.5)*10.*sm(60.,400.,r)*(1.-s)-8.*s; k+=sm(2200.,4600.,r)*ero(p*.0007,oct)*520.; return k; }
  if(N==0){ k=-3.+ (fb(p*.004)-.5)*14.*sm(60.,400.,r); k+=sm(2600.,5200.,r)*ero(p*.0007,oct)*420.; return k; }
  if(N==1){ float f=sm(70.,900.,r)*(1.-exp(-pow(length((p-vec2(-10.,-390.))*vec2(.50,1.))/150.,4.))); return -14.*sm(16.,80.,r)-90.*sm(80.,420.,r)*(1.-sm(300.,900.,r))+f*ero(p*.0014+3.7,oct)*430.-110.*f; }
  if(N==2){ float f=sm(30.,500.,r); return -40.*sm(14.,60.,r)-230.*f+sm(200.,2200.,r)*ero(p*.00082+9.3,oct)*760.+sm(120.,600.,r)*ero(p*.0021+2.,oct)*110.; }
  if(N==3){ float s=p.y*.9+p.x*.12; float land=sm(18.,190.,s+(fb(p*.008)-.5)*60.); float hd=exp(-pow(length((p-vec2(430.,-330.))*vec2(1.,.62))/235.,2.))*98.+exp(-pow(length((p-vec2(-760.,-420.))*vec2(.6,1.1))/260.,2.))*120.+exp(-pow(length((p-vec2(-150.,-640.)))/58.,2.))*36.; return -1.2-sm(-14.,-120.,s)*7.-sm(-100.,-700.,s)*22.+land*(6.+fb(p*.006)*46.)+hd*(.65+.7*ero(p*.009,oct))+sm(1400.,3000.,p.y)*ero(p*.0011,oct)*380.; }
  if(N==4){ float s=p.y+20.; return -5.-sm(-5.,-60.,s)*18.+sm(40.,240.,s)*(6.+fb(p*.007)*22.)+exp(-pow(length((p-vec2(150.,-235.))*vec2(.8,1.))/64.,4.))*(38.+10.*(fb(p*.05)-.5)); }
  if(N==5) return -2.+sm(60.,300.,r)*fb(p*.01)*5.;
  if(N==6){ float isl=exp(-pow(length((p-vec2(150.,-420.))*vec2(.55,1.))/62.,2.))*9.+exp(-pow(length((p-vec2(-520.,-760.))*vec2(.35,1.))/90.,2.))*11.; return -4.2+isl+sm(30.,140.,p.y+fb(p*.02)*40.)*5.+(1.-sm(9.,26.,r))*2.6; }
  if(N==8){ float v=exp(-pow((p.y+128.+p.x*.10)/80.,2.))*sm(170.,80.,abs(p.x)), f=sm(24.,300.,r); return -1.5-30.*v*sm(20.,70.,r)-10.*f*(1.-sm(500.,1500.,r))+sm(250.,1900.,r)*ero(p*.00090+5.1,oct)*640.+sm(90.,420.,length(p-vec2(0.,-150.)))*ero(p*.0032+1.3,oct)*74.; }
  if(N==9){ float f=sm(20.,420.,r), q=length((p-vec2(-620.,-2500.))*vec2(1.,.9)); return -4.*sm(14.,60.,r)-90.*f+sm(200.,2400.,r)*ero(p*.00078+2.2,oct)*250.+max(0.,760.*exp(-pow(q/330.,.92))*(.93+.14*ero(p*.004,oct))-60.); }
  if(N==10){ float edge=p.y+74.+(fb(p*.016)-.5)*50., c=sm(6.,-26.,edge)*sm(520.,320.,abs(p.x)); float roll=sm(20.,220.,r)*(fb(p*.0062+1.)*34.-9.)+sm(700.,2600.,r)*ero(p*.0009+4.4,oct)*260.; return -1.2+roll*(1.-c)-c*(240.+sm(-20.,-500.,edge)*420.)+c*sm(700.,3000.,-p.y)*ero(p*.00085+8.,oct)*1350.; }
  if(N==11){ float s=-p.y; return -1.4-sm(16.,46.,s+abs(p.x)*.12)*9.+sm(692.,704.,s+(fb(p*.006)-.5)*8.)*13.+sm(30.,60.,p.y)*2.; }
  return -1.6+sm(18.,120.,r)*fb(p*.02)*16.+sm(60.,260.,r)*ero(p*.006,oct)*60.; }
float WL(){ return HM==1?-4.6:N==3?-3.2:N==4?-9.:N==6?-3.4:N==1?-138.:N==11?-4.4:-9999.; }
float veg(vec2 p,float g){ float r=length(p); if(HM==1) return sm(-3.9,-2.9,g)*sm(70.,110.,r)*(.35+.65*sm(.36,.5,fb(p*.006+4.))); if(N==0) return sm(58.,90.,r)*(.35+.65*sm(.36,.5,fb(p*.006+4.))); if(N==1) return sm(60.,120.,r)*sm(230.,120.,g)*.9; if(N==2) return sm(40.,110.,r)*sm(760.,520.,g); if(N==3) return sm(3.,8.,g)*sm(26.,60.,r); if(N==4) return sm(5.,9.,g)*sm(34.,60.,length(p-vec2(150.,-235.))); if(N==5) return sm(54.,80.,r)*sm(60.,96.,length(p-vec2(-70.,-330.)))*sm(44.,80.,length(p-vec2(285.,-430.))); if(N==6) return sm(.8,2.4,g)*sm(20.,50.,r); if(N==7) return sm(17.,24.,r); if(N==8) return sm(26.,60.,r)*sm(700.,460.,g)*(.25+.75*sm(.40,.52,fb(p*.010+3.)))*max(sm(9.,24.,-(p.y+128.+p.x*.10)),sm(66.,84.,abs(p.x)))*max(sm(-128.,-150.,p.y),sm(80.,110.,abs(p.x))); if(N==9) return sm(24.,60.,r)*sm(520.,400.,g); if(N==10) return sm(70.,130.,r)*max(sm(.56,.62,fb(p*.0085+6.)),sm(-60.,-130.,g)*sm(600.,420.,g+240.)); return 0.; }
vec3 canopy(vec2 p){ float S=N==7?6.5:N==2?9.:7.5; vec2 q=p/S,i=floor(q); float b=0.,id=0.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 g=i+vec2(x,y),o=h2(g); float d=length(q-g-.15-o*.7),R=.62+.28*h1(g+7.),v=sqrt(max(0.,1.-d*d/(R*R)))*(.55+.75*o.x); if(v>b){ b=v; id=h1(g+3.); } } return vec3(b*S*(N==7?1.7:.95),id,b); }
float mapG(vec2 p,int o){ float g=ground(p,o),v=veg(p,g); if(v>.02){ vec3 c=canopy(p); g+=v*(c.x+(n2(p*1.3)-.5)*1.6+(n2(p*4.)-.5)*.7); } return g; }
float bx(vec3 p,vec3 b){ vec3 q=abs(p)-b; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.); }
float cy(vec3 p,float r,float h){ vec2 d=abs(vec2(length(p.xz),p.y))-vec2(r,h); return min(max(d.x,d.y),0.)+length(max(d,0.)); }
float tower(vec3 p,float R,float H){ float d=1e5; float y=0.,r=R; for(int i=0;i<6;i++){ float h=H*(.24-float(i)*.03); d=min(d,bx(p-vec3(0,y+h*.5,0),vec3(r,h*.5,r))); vec3 e=p-vec3(0,y+h,0); d=min(d,bx(e,vec3(r*1.17,H*.010,r*1.17))); y+=h; r*=.78; } vec3 q=p-vec3(0,y,0); float dm=length(q*vec3(1,.8,1))-r*1.12; d=min(d,max(dm*.8,-q.y)); d=min(d,max(length(q.xz)-max(0.,r*.34*(1.-(q.y-r)/(H*.30))),max(-q.y+r*.5,q.y-r-H*.29))*.8); return d; }
float palace(vec3 p,float R,float H){ float d=1e5,y=0.,r=R; float an=atan(p.z,p.x),l=length(p.xz); float oc=l*cos(mod(an+.3927,.7854)-.3927); for(int i=0;i<6;i++){ float h=H*(.245-float(i)*.032); float body=max(oc-r*(1.-.06*(p.y-y)/h),abs(p.y-y-h*.5)-h*.5); d=min(d,body); float ry=p.y-y-h; float eave=max(oc-r*(1.30-.30*clamp((ry+H*.012)/(H*.045),0.,1.)),max(-ry-H*.012,ry-H*.034)); d=min(d,eave*.8); y+=h; r*=.79; }
  vec3 q=p-vec3(0,y+r*.3,0); d=min(d,max((length(q*vec3(1,.72,1))-r*1.05)*.8,-q.y)); d=min(d,max(l-max(0.,r*.30*(1.-(q.y-r*1.2)/(H*.20))),max(r*1.1-q.y,q.y-r*1.2-H*.20))*.8); return d; }
float stupa(vec3 p,float R){ float d=cy(p-vec3(0,R*.07,0),R*1.42,R*.07); d=min(d,cy(p-vec3(0,R*.2,0),R*1.2,R*.06)); d=min(d,max(length(p-vec3(0,R*.42,0))-R,-p.y)); d=min(d,bx(p-vec3(0,R*1.5,0),vec3(R*.26,R*.15,R*.26))); d=min(d,max(length(p.xz)-max(0.,R*.19*(1.-(p.y-R*1.6)/(R*1.15))),max(R*1.6-p.y,p.y-R*2.72))*.85); return d; }
int oid; float bid;
float obj(vec3 p){ float d=1e5; oid=0;
  if(N==0){ vec3 q=(p-(HM==1?vec3(-50.,-6.,-900.):vec3(-120.,-6.,-430.))); float a=atan(q.z*1.6,q.x),y=q.y; float R=118.*(1.+.07*sin(a*2.+.6))+ (y>70.?6.*sin((y-70.)*.03):(70.-y)*.30) + 9.*(fb(vec2(a*5.,y*.018))-.5)*2. + 5.*(fb(vec2(a*22.,y*.03))-.5); float s=length(q.xz*vec2(HM==1?.80:1.,1.55))-R; float top=y-176.-10.*fb(q.xz*.02); d=max(s*.55,top); d+=(n3(p*.12)-.5)*3.+(n3(p*.022)-.5)*26.; oid=1; if(HM==1){ float e=stupa(p-vec3(250.,-4.,-470.),24.); e=min(e,stupa(p-vec3(-215.,-4.,-520.),15.)); if(e<d){ d=e; oid=7; } } }
  if(N==1){ float far=length(p-vec3(-10.,20.,-370.))-330.; if(far>40.) d=far; else { for(int i=0;i<15;i++){ float f=float(i)-7.; float a=h1(vec2(f,3.)),b2=h1(vec2(f,11.)); vec3 c=vec3(f*31.-10.+(a-.5)*17.,-16.,-345.-b2*95.+f*f*1.3); float H=(i==7?160.:(78.+66.*h1(vec2(f,7.)))*(1.-abs(f)*.045)); vec3 q=p-c; float ca=cos(a*1.5),sa=sin(a*1.5); q.xz=mat2(ca,-sa,sa,ca)*q.xz; d=min(d,palace(q,i==7?19.:10.+6.*b2,H)); }
    vec3 w=p-vec3(-10.,-30.,-300.); float wl=bx(w,vec3(235.,38.,9.)); wl=min(wl,bx(vec3(mod(w.x+3.,6.)-3.,w.y-39.5,w.z-8.),vec3(1.7,2.4,1.))); float X=mod(w.x+29.,58.)-29.; wl=min(wl,max(cy(vec3(X,w.y-4.,w.z-4.),9.,46.),-100.)); wl=min(wl,length(vec3(X,(w.y-50.)*.8,w.z-4.))-9.6); wl=max(wl,abs(w.x)-250.); d=min(d,wl); } oid=2; }
  if(N==4){ d=stupa(p-vec3(150.,31.,-235.),15.); oid=7; }
  if(N==5){ vec3 a=p-vec3(-70.,-3.,-330.),b=p-vec3(285.,-3.,-430.),c=p-vec3(-430.,-3.,-330.),e=p-vec3(60.,-3.,560.); d=min(min(stupa(a,66.),stupa(b,52.)),min(stupa(c,44.),stupa(e,60.))); oid=5; }
  if(N==6){ d=stupa(p-vec3(150.,ground(vec2(150.,-420.),4)-1.,-420.),19.); d=min(d,stupa(p-vec3(-520.,5.,-760.),13.)); oid=7; }
  if(N==7){ vec3 q=p; float a=atan(q.x,q.z),r=length(q.xz); float s=6.283/14.; float f=mod(a+s*.5,s)-s*.5; float id=floor((a+s*.5)/s); vec3 c=vec3(sin(f)*r,q.y,cos(f)*r-15.5); float hh=3.+3.*h1(vec2(id,2.)); d=bx(c-vec3(0,-1.6+hh*.5,0),vec3(.30,hh*.5,.30))-.03; oid=8; float s2=6.283/34.,g=mod(a,s2)-s2*.5; float i2=floor(a/s2),rr=24.+16.*h1(vec2(i2,9.)); vec3 t=vec3(sin(g)*r,q.y,cos(g)*r-rr); float tr=length(t.xz+vec2(sin(t.y*.2+i2),cos(t.y*.17+i2*2.))*.5)-(.45+.5*h1(vec2(i2,4.)))*(1.+1.6*exp(-max(0.,t.y+1.)*.7)); tr=max(tr*.7,t.y-30.); if(tr<d){ d=tr; oid=9; } }
  if(N==8){ vec3 q=p-vec3(0.,0.,-128.); q.z+=q.x*.10+q.x*q.x*.0012; float top=17.; float dk=bx(q-vec3(0.,top-19.,0.),vec3(62.,19.,2.7)); float X=mod(q.x+6.2,12.4)-6.2; float ar=min(bx(vec3(X,q.y-(top-23.),0.),vec3(4.4,16.5,1.)),length(vec2(X,q.y-(top-6.5)))-4.4); d=max(dk,-ar); d=min(d,bx(q-vec3(0.,top+.45,0.),vec3(62.,.45,3.1))); oid=10; float tx=mod(q.x+30.,15.4)-7.7; float ty=bx(vec3(tx,q.y-top-3.1,q.z),vec3(7.2,1.75,1.45))-.12; ty=max(ty,abs(q.x+1.)-31.); if(ty<d){ d=ty; oid=11; } }
  if(N==11){ if(p.z<-725.&&p.z>-1000.&&p.y<330.){ float i=floor((p.x+31.)/62.),ed=31.-abs(p.x-i*62.)+7.; if(abs(i)<18.5) for(float k=0.;k<2.;k++){ float a=h1(vec2(i,3.+k*20.)),b=h1(vec2(i,7.+k*20.)),e=h1(vec2(i,11.+k*20.)); float H=(38.+150.*b*b)*(1.-.45*sm(5.,20.,abs(i+3.)))*(1.+k*.35); vec3 c=vec3(i*62.+(a-.5)*22.,H*.5+8.,-750.-e*70.-k*150.); float t=bx(p-c,vec3(11.+9.*a,H*.5,11.+8.*e)); if(t<d){ d=t; bid=i+k*50.; oid=12; } } d=min(d,ed); vec3 q=p-vec3(150.,8.,-820.); float r=length(q.xz), st=max(r-(5.+9.*exp(-q.y*.05)),q.y-205.), bu=length(vec3(q.x,(q.y-218.)*.62,q.z))-21.; bu=max(bu,q.y-236.); float an=max(r-.9,abs(q.y-262.)-30.); float l=min(min(st,bu),an)*.8; if(l<d){ d=l; oid=13; } } else if(p.z>=-725.) d=min(d,max(p.z+725.,p.y-330.)+2.); }
  return d; }
int mat; 
float march(vec3 ro,vec3 rd,float mx,int steps){ float t=.6; for(int i=0;i<steps;i++){ vec3 p=ro+rd*t; float g=p.y-mapG(p.xz,t>900.?5:8),o=obj(p); float d=min(g*.42,o); if(d<.0009*t){ if(N==11&&abs(p.x)>1130.&&p.y>5.) return -1.; mat=o<g*.42?1:0; return t; } t+=max(d,.0006*t); if(t>mx||(rd.y>.05&&p.y>(N==9?1700.:700.))) break; } return -1.; }
float shadow(vec3 ro){ float k=1.,t=2.; for(int i=0;i<60;i++){ vec3 p=ro+SD*t; float d=min(p.y-mapG(p.xz,5),obj(p)); k=min(k,10.*d/t); if(k<.01) break; t+=clamp(d*.6,1.,60.); if(t>1600.) break; } return clamp(k,0.,1.); }
vec3 skyc(vec3 d){ float y=max(d.y,0.); vec3 k=mix(HOR,TOP,1.-exp(-y*4.2)); float s=max(0.,dot(d,SD)); float w=N==4||N==5?.12:1.; k+=w*SCOL*(.035*pow(s,5.)+.10*pow(s,40.)+.5*pow(s,700.)); if(N!=4&&N!=5) k+=SCOL*9.*sm(.99985,.99995,s); if(N==5||N==9){ vec2 g=floor(d.xz/(d.y+.4)*330.); k+=step(.9975,h1(g))*h1(g+3.)*.5*sm(.1,.4,d.y); } return k; }
float den(vec3 p){ float h=(p.y-1500.)/1300.; vec3 q=p*.00042+vec3(${c.n}.7,0.,${c.n}.3); float n=f3(q)+.35*(f3(q*3.7)-.5); return clamp((n-(1.-CL)-.04)*3.4,0.,1.)*sm(0.,.18,h)*sm(1.,.45,h); }
vec4 clouds(vec3 d,float j){ if(d.y<.012) return vec4(0,0,0,1); float t0=1500./d.y,t1=min(2800./d.y,t0+9000.),s=(t1-t0)/46.,T=1.; vec3 c=vec3(0.); float cs=dot(d,SD),ph=.35+1.9*pow(max(0.,cs),6.)+.5*max(0.,cs); if(t0>60000.) return vec4(0,0,0,1);
  for(int i=0;i<46;i++){ vec3 p=d*(t0+s*(float(i)+j)); float e=den(p); if(e>.01){ float l=0.; for(int k=1;k<6;k++) l+=den(p+SD*float(k)*95.)*95.; float b=exp(-l*.0052)*(1.-.6*exp(-e*3.)); vec3 a=mix(HOR,TOP,.45)*1.05+HOR*.25; vec3 col=SCOL*b*ph*.34+a*(.35+.5*sm(1500.,2700.,p.y)); float q=exp(-e*s*.0042); c+=T*(1.-q)*col; T*=q; if(T<.02) break; } }
  float f=exp(-t0*.000040); c=mix(HOR*(1.-T),c,f); return vec4(c,T); }
vec3 sky(vec3 d,float j){ vec3 k=skyc(d); vec4 c=clouds(d,j); return k*c.a+c.rgb; }
vec3 fogc(vec3 d){ float s=max(0.,dot(d,SD)); return FOG+SCOL*(.05*pow(s,4.)+.07*pow(s,24.))*(N==4||N==5?.1:1.); }
vec3 wnorm(vec2 p,float t){ float e=.12+t*.0025,k=1./(1.+t*.004); vec2 a=vec2(e,0); float A=N==4?1.5:N==6?.10:.34; 
  #define WV(q) (fb((q)*vec2(.09,.16))*3.4*A+fb((q)*.6)*.55*A+n2((q)*3.)*.05*A)
  float h=WV(p); return normalize(vec3((h-WV(p+a))/e*k,1.,(h-WV(p+a.yx))/e*k)); }
vec3 shade(vec3 ro,vec3 rd,float t,float j){ vec3 p=ro+rd*t; float e=max(.05,t*.0011); int m=mat; vec3 n; float ao=1.; vec3 al; float back=0.;
  if(m==1){ vec2 a=vec2(e,0); float d0=obj(p); int id=oid; float bb=bid; n=normalize(vec3(obj(p+a.xyy)-d0,obj(p+a.yxy)-d0,obj(p+a.yyx)-d0)); oid=id; vec3 em=vec3(0);
    if(id==1){ float st=fb(vec2(p.y*.05,p.x*.012)); al=mix(vec3(.42,.21,.10),vec3(.62,.36,.18),st); al=mix(al,vec3(.09,.065,.05),sm(.52,.72,fb(vec2(atan(p.z+(HM==1?900.:430.),p.x+(HM==1?50.:120.))*34.,p.y*.012)))*.8); al=mix(al,vec3(.10,.15,.035),sm(.62,.85,n.y)*.95); al*=.75+.5*n3(p*.6); }
    if(id==2){ vec3 q=p; float bnd=sm(.35,.5,fract(q.y*.085)); al=mix(vec3(.20,.085,.06),vec3(.42,.25,.13),bnd*.45+.25*step(.7,n.y)); al*=.55+.75*n3(p*.5); al*=.75+.5*fb(vec2(q.x*.8,q.y*.10)); vec2 w=vec2(abs(n.x)>.6?q.z:q.x,q.y); vec2 k=vec2(.40,.24),c=floor(w*k),f=fract(w*k); float hh=h1(c+3.); vec2 z=vec2((f.x-.5)/.21,(f.y-.42)/.27); z.y=z.y>.35?z.y+(z.x*z.x)*.55:z.y; float wn=sm(1.05,.80,abs(z.x))*sm(1.05,.85,abs(z.y))*step(abs(n.y),.35)*step(.52+.3*n2(c*.13),hh)*step(-10.,q.y); em=mix(vec3(2.6,.85,.16),vec3(3.6,1.75,.55),h1(c+9.))*wn*(.35+.9*h1(c+5.)); al=mix(al,vec3(.02),wn*.5); if(q.z>-314.&&q.y<12.) em*=step(.80,h1(c+21.)); em+=vec3(.20,.055,.012)*exp(-max(0.,q.y-8.)*.05)*(.4+.9*n2(q.xy*.05)); al*=.45+.55*sm(-16.,40.,q.y); if(n.y>.35&&q.y>0.) al=mix(al,vec3(.72,.44,.13),.55); }
    if(id==3){ al=vec3(.78,.80,.78)*(.8+.2*n3(p*vec3(2.,.4,2.))); if(p.y>30.) em=vec3(6.,5.,3.)*step(abs(n.y),.5)*step(p.y,32.6); }
    if(id==4){ vec2 b=vec2(atan(p.x,-p.z)*88.,p.y)*vec2(.55,1.); b.x+=mod(floor(b.y),2.)*.5; vec2 f=fract(b); float mo=sm(.0,.08,f.x)*sm(.0,.1,f.y); al=mix(vec3(.10,.10,.09),vec3(.27,.26,.23)*(.65+.6*h1(floor(b))),mo); al=mix(al,vec3(.05,.08,.035),sm(.5,.75,fb(p.xy*.3+p.z*.2))*.6); }
    if(id==5){ al=vec3(.86,.85,.80)*(.88+.12*n3(p*.7)); float y=p.y+3.; float row=sm(.5,.15,abs(fract(y*.45)-.5))*step(y,17.)+sm(.9,.2,abs(y-26.)); float dt=sm(.42,.1,abs(fract(atan(p.x+70.,p.z+330.)*46.)-.5)); em=vec3(3.2,1.45,.38)*row*dt*1.5+vec3(.62,.30,.10)*exp(-y*.045); }
    if(id==7){ al=vec3(.88,.86,.82)*(.92+.08*n3(p)); }
    if(id==8){ al=mix(vec3(.24,.23,.20),vec3(.09,.15,.05),sm(.4,.62,f3(p*1.6)))*(.6+.7*n3(p*7.)); }
    if(id==10){ float y=p.y; vec2 b=vec2(p.x+p.z,y)*vec2(.9,1.5); b.x+=mod(floor(b.y),2.)*.5; float mo=sm(.0,.10,fract(b.x))*sm(.0,.14,fract(b.y)); al=mix(vec3(.20,.18,.15),vec3(.44,.36,.28)*(.75+.4*h1(floor(b))),mo); al=mix(al,vec3(.10,.12,.07),sm(.48,.72,fb(p.xy*.16))*.55); al*=1.-.35*sm(-6.,-24.,y); }
    if(id==11){ float y=p.y-17.; al=y<2.1?vec3(.05,.13,.36):y<3.9?mix(vec3(.05,.13,.36),vec3(.02,.03,.04),step(.35,fract(p.x*.62))):vec3(.42,.44,.46); if(y>2.0&&y<2.25) al=vec3(.72,.62,.20); }
    if(id==12){ vec2 w=vec2(abs(n.x)>.6?p.z:p.x,p.y)*vec2(.34,.30); vec2 f=fract(w), c=floor(w); float hh=h1(vec2(bb,1.)); al=mix(vec3(.10,.14,.20),vec3(.34,.30,.28),hh); float wn=step(.14,f.x)*step(.22,f.y)*step(abs(n.y),.4); al=mix(al,vec3(.04,.07,.11),wn*.8); float on=step(.74+.16*hh,h1(c+bb*7.)); em=wn*on*mix(vec3(2.6,1.5,.6),vec3(1.3,1.8,2.3),step(.72,h1(vec2(bb,5.))))*.85; }
    if(id==13){ float y=p.y-8.; al=vec3(.30,.32,.30); em=y>196.&&y<240.?mix(vec3(1.5,.22,1.1),vec3(2.4,.7,1.6),sm(.3,.7,fract(atan(p.z+820.,p.x-150.)*1.9))):y<=196.?vec3(.10,.60,.34)*(.5+.5*step(.5,fract(y*.06))):vec3(2.4,.3,.2)*step(286.,y); }
    if(id==9){ al=mix(vec3(.13,.095,.065),vec3(.07,.12,.04),sm(.45,.65,f3(p*vec3(1.4,.5,1.4))))*(.5+.8*n3(p*vec3(6.,1.2,6.))); }
    float sh=shadow(p+n*e*3.); vec3 amb=mix(HOR,TOP,.5+.5*n.y)*AMB*.75; float df=max(0.,dot(n,SD)); ao=.45+.55*clamp(obj(p+n*6.)/6.,0.,1.); return al*(SCOL*df*sh*.62+amb*ao+FOG*.18)+em; }
  float g=ground(p.xz,8),v=veg(p.xz,g); vec2 a=vec2(e,0); float h0=mapG(p.xz,9); n=normalize(vec3(h0-mapG(p.xz+a,9),e,h0-mapG(p.xz+a.yx,9)));
  vec3 grass=mix(vec3(.085,.105,.045),vec3(.20,.18,.095),fb(p.xz*.05)); if(N==2) grass=mix(vec3(.06,.10,.035),vec3(.13,.16,.06),fb(p.xz*.03)); vec3 rock=mix(vec3(.22,.18,.14),vec3(.40,.33,.27),fb(p.xz*.09+p.y*.05)); if(N==2) rock*=.42; al=mix(grass,rock,sm(.80,.55,n.y)); if(N==3||N==6||N==4) al=mix(N==4?vec3(.18,.16,.13):vec3(.80,.68,.48),al,sm(.5,3.6,g+n2(p.xz*.2)*1.5)); if(N==5) al=vec3(.03); if(N==9) rock*=.5; if(N==10) al=mix(mix(vec3(.10,.115,.035),vec3(.24,.21,.085),fb(p.xz*.05)),rock*.6,sm(.72,.5,n.y)); if(N==8) al=mix(mix(vec3(.035,.070,.020),vec3(.075,.115,.035),fb(p.xz*.04)),rock*.5,sm(.74,.52,n.y)); if(N==11) al=vec3(.16,.14,.12); if(N==7) al=mix(vec3(.10,.075,.04),vec3(.08,.13,.03),fb(p.xz*.4));
  if(v>.1){ vec3 c=canopy(p.xz); vec3 t1=mix(vec3(.028,.070,.012),vec3(.105,.165,.026),c.y),t2=mix(vec3(.16,.13,.03),vec3(.07,.15,.03),step(.2,h1(vec2(c.y*91.,2.)))); al=mix(al,mix(t1,t2,.35)*(.55+.9*n2(p.xz*2.2)),sm(.1,.4,v)); ao=.22+.78*sm(.05,.85,c.z); back=.35; }
  vec3 lm=vec3(0.); if(N==9&&t>900.){ float y=p.y, cx=-620.+(sin(y*.028)*58.+sin(y*.067+1.)*20.)*(1.-sm(110.,620.,y)*.8); float on=sm(9.,3.,abs(p.x-cx))*sm(10.,50.,y)*sm(.62,.30,abs(fract(y*.075)-.5)*2.)*step(p.z,-1400.)*step(-2560.,p.z); lm=vec3(5.5,3.4,1.5)*on; }
  float sh=shadow(p+vec3(0,e*2.+.4,0)); float df=max(0.,dot(n,SD)*(1.-back)+back*(.4+.6*max(0.,dot(rd,SD)))); vec3 amb=mix(HOR,TOP,.4+.4*n.y)*AMB*.8; return al*(SCOL*df*sh*mix(1.,ao,.6)+amb*ao)+lm; }
void main(){ vec2 uv=(gl_FragCoord.xy+uO+uJ)/uR; float lon=(uv.x-.5)*6.2831853,lat=(uv.y-.5)*3.14159265; vec3 rd=vec3(sin(lon)*cos(lat),sin(lat),-cos(lon)*cos(lat)),ro=vec3(0,1.6,0); float j=h1(gl_FragCoord.xy+uO+uJ*71.);
  float mx=N==7?400.:9000.; float t=march(ro,rd,mx,N==7?260:420),wl=WL(); vec3 c; float tw=rd.y<0.?(wl-ro.y)/rd.y:-1.; bool w=wl>-9000.&&tw>0.&&(t<0.||tw<t);
  if(w){ vec3 p=ro+rd*tw; vec3 n=wnorm(p.xz,tw); float gd=ground(p.xz,5),dp=max(0.,wl-gd); vec3 r=reflect(rd,n); r.y=abs(r.y)+.004; vec3 sk=skyc(normalize(r)); if(r.y>.02){ vec4 cc=clouds(normalize(r),j); sk=sk*cc.a+cc.rgb; } int m0=mat; float tr=march(p+vec3(0,.3,0),normalize(r),1400.,110); if(tr>0.){ vec3 q=shade(p,normalize(r),tr,j); sk=mix(q,fogc(r),1.-exp(-tr*FD)); }
    float fr=.02+.98*pow(1.-max(0.,dot(-rd,n)),5.); fr=min(fr,.85); vec3 deep=N==3?vec3(.004,.105,.165):N==4?vec3(.012,.032,.038):N==6?vec3(.02,.09,.11):N==11?vec3(.012,.05,.085):vec3(.05,.02,.02),shal=N==3?vec3(.10,.62,.58):N==6?vec3(.22,.38,.34):vec3(.05,.12,.11); vec3 b=mix(shal,deep,1.-exp(-dp*(N==3?.17:.35))); if(N==3||N==6) b=mix(vec3(.75,.68,.50),b,sm(.0,1.6,dp)); b*=SCOL*.105+HOR*.32*AMB; vec3 h=normalize(SD-rd); c=mix(b,sk,fr)+SCOL*pow(max(0.,dot(n,h)),420.)*(N==4?.0:2.2);
    float fm=0.; if(N==3||N==4){ fm=sm(1.5,.0,dp+(fb(p.xz*.14)-.5)*2.6)*sm(.36,.62,fb(p.xz*.75)); fm=max(fm,sm(.66,.80,fb(p.xz*vec2(.045,.12)))*sm(.45,.7,fb(p.xz*.9))*(N==4?1.:.25)); } c=mix(c,(SCOL*.13+HOR*.55),fm*.85); t=tw; }
  else if(t>0.) c=shade(ro,rd,t,j); else { c=sky(rd,j); if(N==7){ float a=lon; float lf=fb(vec2(lon*9.,lat*9.)); float cov=sm(.30,.50,lf+ (1.-sm(.1,1.2,lat))*.36-.10); vec3 leaf=mix(vec3(.02,.05,.01),vec3(.20,.32,.05),pow(n2(vec2(lon*60.,lat*60.)),2.)*(.5+1.5*pow(max(0.,dot(rd,SD)),3.))); c=mix(c,mix(leaf,FOG,.35),cov*sm(.0,.12,lat)); } }
  if(t>0.){ float hf=exp(-max(0.,(ro+rd*t).y+(N==2?170.:0.))*(N==2?.0045:.0022)); float f=1.-exp(-t*FD*(.45+(N==2?1.9:1.1)*hf)); if(N==2||N==1||N==8||N==9||N==10){ vec3 p=ro+rd*t; float mist=sm(.45,.75,f3(vec3(p.xz*.0016,2.)))*sm(N==2?-20.:20.,N==2?-190.:-110.,p.y)*sm(150.,900.,t); f=max(f,mist*.88); } c=mix(c,fogc(rd),f); }
  c=max(c,0.)*float(${c.exp}); c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.); float lu=dot(c,vec3(.2126,.7152,.0722)); c=clamp(mix(vec3(lu),c,1.14),0.,1.); O=vec4(pow(c,vec3(1./2.2)),1.); }`;
var q = new URLSearchParams(location.search);
var W0 = +(q.get("w") || 1024);
var T = 128;
var AA = +(q.get("aa") || 1);
var tick = () => new Promise((r) => {
  const c = new MessageChannel();
  c.port1.onmessage = r;
  c.port2.postMessage(0);
});
async function pano(name, W = W0, x0 = 0, x1 = 1, base = null) {
  if (q.has("over") && !base) {
    const im = new Image();
    im.src = "/t/bg-" + name + ".webp";
    await im.decode();
    return pano(name, W, 0.375, 0.625, im);
  }
  if (q.has("front") && !base && W > 1024) return pano(name, W, 0.34, 0.66, await pano(name, 1024));
  const H = W / 2;
  const c = SC[name], cv = document.createElement("canvas");
  cv.width = cv.height = T;
  const g = cv.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false }), sh = (t, s) => {
    const o = g.createShader(t);
    g.shaderSource(o, s);
    g.compileShader(o);
    if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(o));
    return o;
  }, p = g.createProgram();
  const f = (a) => a.map((v) => v.toFixed(5)).join(",");
  const src = FS({ ...c, sun: f(c.sun), sc: f(c.sc), top: f(c.top), hor: f(c.hor), fog: f(c.fog) });
  g.attachShader(p, sh(g.VERTEX_SHADER, "#version 300 es\nvoid main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); gl_Position=vec4(p,0.,1.); }"));
  g.attachShader(p, sh(g.FRAGMENT_SHADER, src));
  g.linkProgram(p);
  if (!g.getProgramParameter(p, g.LINK_STATUS)) throw Error("link " + g.getProgramInfoLog(p));
  g.useProgram(p);
  g.viewport(0, 0, T, T);
  const u = (n) => g.getUniformLocation(p, n), out = document.createElement("canvas");
  out.width = W;
  out.height = H;
  const x = out.getContext("2d"), px = new Uint8Array(T * T * 4);
  g.uniform2f(u("uR"), W, H);
  const y0 = Math.floor(H * 0.42 / T) * T, y1 = Math.min(H, Math.ceil(H * 0.88 / T) * T);
  for (let y = y0; y < y1; y += T) for (let X = Math.floor(x0 * W / T) * T; X < x1 * W; X += T) {
    const ac = new Float32Array(T * T * 3);
    for (let s = 0; s < AA; s++) {
      g.uniform2f(u("uO"), X, y);
      g.uniform2f(u("uJ"), AA > 1 ? [0.25, -0.25, -0.25, 0.25][s & 3] : 0, AA > 1 ? [-0.12, -0.38, 0.12, 0.38][s & 3] : 0);
      g.drawArrays(g.TRIANGLES, 0, 3);
      g.readPixels(0, 0, T, T, g.RGBA, g.UNSIGNED_BYTE, px);
      for (let i = 0; i < T * T; i++) for (let k = 0; k < 3; k++) ac[i * 3 + k] += px[i * 4 + k];
    }
    const im = x.createImageData(T, T);
    for (let r = 0; r < T; r++) for (let i = 0; i < T; i++) {
      const a = (r * T + i) * 3, b = ((T - 1 - r) * T + i) * 4;
      for (let k = 0; k < 3; k++) im.data[b + k] = ac[a + k] / AA + 0.5;
      im.data[b + 3] = 255;
    }
    x.putImageData(im, X, H - y - T);
    if (X % (T * 4) === 0) {
      document.title = name + " " + ((y - y0) / (y1 - y0) * 100 | 0) + "%";
      await tick();
    }
  }
  const o2 = document.createElement("canvas");
  o2.width = W;
  o2.height = y1 - y0;
  if (base) o2.getContext("2d").drawImage(base, 0, 0, W, y1 - y0);
  o2.getContext("2d").drawImage(out, 0, H - y1, W, y1 - y0, 0, 0, W, y1 - y0);
  console.log("range", y0 / H, y1 / H);
  return o2;
}
document.body.style.cssText = "margin:0;background:#222;color:#fff";
for (const n of (q.get("s") || "sigiriya").split(",")) {
  try {
    const t0 = performance.now(), c = await pano(n);
    c.style.cssText = "width:100%;display:block";
    document.body.append(c);
    if (q.has("save")) {
      const b = await new Promise((r) => c.toBlob(r, "image/webp", 0.88));
      await fetch("/portraits/pano-" + n + ".webp", { method: "POST", body: b });
      console.log(n, "saved", b.size, performance.now() - t0 | 0);
    } else console.log(n, performance.now() - t0 | 0);
  } catch (e) {
    console.error(n, e.message.slice(0, 600));
    document.body.append(n + e.message.slice(0, 900));
  }
}
document.title = "pano done";
export {
  pano
};
