// Model mashinalar shaderlari: sinf raqami (material) bo'yicha bo'yoq, karbon, panjara, chiroq, shina, disk, salon
import { FS_ALL } from './terrain.js'; import { COM } from './car.js';
// joylashuv to'ri uGr = [qadam, siljish]: odatda 0,08 mm; uzun mashinalarning kuzovida o'ziniki (paketdagi gr), g'ildirak va osmada hammada bir xil
export const VSM = /* glsl */`precision highp float; precision highp int; in uvec4 aP; in uvec2 aN; uniform mat4 modelMatrix,viewMatrix,projectionMatrix; uniform vec3 uCam; uniform vec2 uGr; out vec3 vW,vL,vN,vG,vE; out float vO,vD; flat out int vM;
#ifdef TEK
in vec2 aU; uniform vec2 uTs; out vec2 vT; flat out int vF; // salon rasmi: joyi va shu nuqta rasmli ekani
#endif
#ifdef SUYAK
uniform mat4 uB[SUYAK];
#endif
void main(){ vec3 P=vec3(aP.xyz)*uGr.x+uGr.y; vec2 e=vec2(aN)/32767.5-1.; vec3 n=vec3(e,1.-abs(e.x)-abs(e.y)); float t=max(-n.z,0.); n.x+=n.x>=0.?-t:t; n.y+=n.y>=0.?-t:t; n=normalize(n); int w=int(aP.w); vM=w&63; vO=float((w>>6)&63)/63.; vL=P; vG=n;
#ifdef TEK
 vT=aU*uTs.x+uTs.y; vF=w>>12;
#endif
#ifdef SUYAK
 mat4 B=uB[w>>12]; P=(B*vec4(P,1.)).xyz; n=normalize(mat3(B)*n);
#endif
 vec4 W=modelMatrix*vec4(P,1.); vW=W.xyz; mat3 m=mat3(modelMatrix); vN=m*n; vE=(uCam-W.xyz)*m; vec4 q=viewMatrix*W; vD=-q.z; gl_Position=projectionMatrix*q; }`;
export const VSMD = `precision highp float; precision highp int; in uvec4 aP; uniform vec2 uGr; uniform mat4 modelViewMatrix,projectionMatrix; void main(){ gl_Position=projectionMatrix*modelViewMatrix*vec4(vec3(aP.xyz)*uGr.x+uGr.y,1.); }`;
const MU = /* glsl */`in vec3 vE; uniform sampler2D uMt,uLivT; uniform vec3 uCol,uCol2,uColB,uColB2,uAcc,uRim,uRim2; uniform vec4 uPaint,uPaintB,uLiv,uXr,uRn,uWh; uniform vec2 uCc;
vec2 uvA(vec3 p,vec3 g){ vec3 a=abs(g); return a.y>.62?p.xz:a.x>.62?p.zy:p.xy; }
float mudN(vec3 p){ return textureLod(uDet,p.xy/1.7+p.z*.31,0.).r*.6+textureLod(uDet,(p.xy+p.zx*.7)/.43,0.).r*.4; }
// oq-qora teshikli so'nish: vaqt bo'yicha silliqlash uni yarim shaffof qiladi
void rentgen(float k,vec3 N,vec3 V){ if(k<=0.) return; float nv=abs(dot(N,V)); if(ign(gl_FragCoord.xy+mod(uFrame,8.)*5.588238)<k*(1.-.62*pow(1.-nv,3.))) discard; }
vec2 hexc(vec2 p){ vec2 r=vec2(1.,1.7320508),h=r*.5; vec2 a=mod(p,r)-h,b=mod(p-h,r)-h; return dot(a,a)<dot(b,b)?a:b; }
float hexd(vec2 p){ p=abs(p); return max(dot(p,vec2(.5,.8660254)),p.x); }
void karbon(inout Surf s,vec3 p,vec3 g,float px){ vec2 q=uvA(p,g)/.0058,i=floor(q),f=fract(q)-.5; float w=step(.5,fract((i.x+i.y)*.25+.01)),k=smoothstep(.62,.22,px/.0058); vec3 up=abs(s.N.y)>.7?vec3(1.,0.,0.):vec3(0.,1.,0.),t=normalize(cross(s.N,up)),b=cross(s.N,t); s.alb=mix(vec3(.021),mix(vec3(.010),vec3(.040),w)*(1.-.8*abs(w>.5?f.y:f.x)),k); s.metal=0.; s.spec=mix(1.,w>.5?2.2:.8,k); s.rough=.42; s.N=normalize(s.N+k*(w>.5?b*(f.y*.9+.16):t*(f.x*.9-.16))*.55); }
// panjara: old qirrasi va ichki devori parallaks bilan
float gPn=1.; // panjara: 1 sim, 0 teshik
void panjara(inout Surf s,inout float cc,vec3 p,vec3 g,float cell,float px,vec3 wr,float mt,int tur){ vec3 L=normalize(vE); vec2 u=uvA(p,g)/cell,dv=uvA(L,g)/max(abs(dot(L,g)),.22); float w=tur==0?.075:.15,q=px/cell,k=smoothstep(.75,.30,q); vec2 u0=tur==0?u:mat2(.7071,.7071,-.7071,.7071)*u*1.3; vec2 d2=tur==0?dv:mat2(.7071,.7071,-.7071,.7071)*dv*1.3; float d0=tur==0?hexd(hexc(u0)):max(abs(fract(u0.x)-.5),abs(fract(u0.y)-.5)); float a=smoothstep(.5-w-q*.8,.5-w+q*.8,d0),b=0.; for(int i=1;i<4;i++){ vec2 e=u0-d2*.34*float(i); float d1=tur==0?hexd(hexc(e)):max(abs(fract(e.x)-.5),abs(fract(e.y)-.5)); b=max(b,smoothstep(.5-w-q,.5-w+q,d1)*(1.-.27*float(i))); }
 a=mix(tur==0?.28:.45,a,k); b=mix(.3,b,k); s.alb=mix(vec3(.010)*b,wr,a); s.metal=mt*a; s.rough=mix(.8,.32,a); s.ao*=mix(.10+.35*b,1.,a); cc=.7*a; s.spec=mix(.3,1.,a); gPn=a; }
vec3 roundel(float r,vec2 q,float px){ float e=max(px,.0004); vec3 c=q.x*q.y>0.?vec3(.80,.81,.82):vec3(.012,.115,.46); c=mix(vec3(.72),c,smoothstep(-e,e,abs(r-.565)-.018)); c=mix(c,vec3(.008),smoothstep(.585-e,.585+e,r)); c=mix(c,vec3(.70),smoothstep(.955-e,.955+e,r)); return mix(c,vec3(.36,.38,.45),smoothstep(.25,.9,e)); }
// umumiy yakun: tubdagi yorug'lik uchun geometrik normal alohida
vec3 yuza(Surf s,vec3 V,vec3 Ng,vec3 Nc,float cc,float cr,float fl){ float sh=sunShadow(vW,Ng,vD,gl_FragCoord.xy); float ao=s.ao*screenAO(vW); vec3 H=normalize(V+uLDir); float nv=max(dot(s.N,V),.02),nc=max(dot(Nc,V),.02),nl=sat(dot(Nc,uLDir)); vec3 c=brdf(s,V,uLDir,0.)*uLCol*sh; if(fl>0.) c+=s.alb*fl*uLCol*sh*nl;
 vec3 f0=mix(vec3(.04*s.spec),s.alb,s.metal); vec3 irr=mix(skyIrr(s.N),skyIrr(vec3(0.,1.,0.))*.16+uLCol*max(uLDir.y,0.)*.05*(.35+.65*cloudShadow(vW)),smoothstep(.1,-.7,s.N.y))+lampLight(vW,s.N); c+=s.alb*(1.-s.metal)*irr*ao; float so=sat(pow(nv+ao,exp2(-16.*s.rough-1.))-1.+ao); c+=envR(reflect(-V,s.N),s.rough)*envBRDF(f0,s.rough,nv)*so;
 if(cc>0.){ float F=cc*(.04+.96*pow(1.-nc,5.)); float sc=sat(pow(nc+ao,.5)-1.+ao); vec3 r=reflect(-V,Nc); c*=1.-F; c+=envR(r,cr)*F*sc; float a=max(cr*cr,.012); float hv=sat(dot(H,V)); c+=min(uLCol*sh*nl*cc*(.04+.96*pow(1.-hv,5.))*D_GGX(sat(dot(Nc,H)),a)*V_Sm(nc,max(nl,.001),a),vec3(90.))*(1.-.75*uNight); }
 c+=heads(s,vW,V); return c+s.emi; }
void iflos(inout Surf s,inout float cc,float k0){ float mz=mudN(vL),low=smoothstep(.95,.12,vL.y+(mz-.5)*.6)*k0; float mud=smoothstep(.60,.42,mz+.62-uDirt.x*(.12+low*.56))*step(.01,uDirt.x)*gPn; float dst=uDirt.y*(.12+.42*low+.24*sat(s.N.y))*(.40+1.0*mz)*(1.-uWet*.8)*gPn; s.alb=mix(s.alb,vec3(.30,.235,.165),sat(dst)*.75); s.metal*=1.-sat(dst); cc*=1.-sat(dst)*.85; s.rough=mix(s.rough,.9,sat(dst)); s.alb=mix(s.alb,vec3(.105,.070,.042)*(.7+.6*mz),mud); s.metal*=1.-mud; cc*=1.-mud; s.rough=mix(s.rough,mix(.95,.4,uWet),mud); s.emi*=1.-.7*mud; }
`;
// kuzov, qanot, osma, dvigatel
export const FSK = FS_ALL + COM + MU + /* glsl */`uniform vec4 uKx,uGrd; // uGrd: birinchi rangdan ikkinchisiga silliq o'tish (x, y, |z| bo'yicha); uKx x: chiroq turi, y: panjara katagi, z: to'r katagi, w: qorong'ilashtirish
void main(){ vec3 Vr=vW-uCam; float d=length(Vr); Vr/=d; vec3 V=-Vr,N=normalize(vN),G=normalize(vG); bool in_=!gl_FrontFacing; if(in_){ N=-N; G=-G; } int m=vM;
#ifdef TAN
 rentgen(uXr.x,N,V);
#endif
 vec4 a=texelFetch(uMt,ivec2(0,m),0),b=texelFetch(uMt,ivec2(1,m),0),e=texelFetch(uMt,ivec2(2,m),0); Surf s; s.alb=a.rgb; s.rough=a.a; s.metal=b.x; s.N=N; s.ao=vO; s.emi=vec3(0.); s.trans=0.; s.spec=e.a; float cc=b.y,cr=b.z,fl=0.; int t=int(b.w+.5); float px=max(length(dFdx(vL)),length(dFdy(vL))); vec3 Nc=N; float up=0.;
 if(t<3){ if(t==0){} else if(in_){ s.alb=vec3(.020); s.rough=.75; s.metal=0.; cc=0.; s.ao*=.6; } else { bool A=t==1; vec4 pt=A?uPaint:uPaintB; s.alb=A?uCol:uColB; s.metal=pt.x; s.rough=pt.y; cc=A?uCc.x:uCc.y; if(A&&uGrd.x!=0.){ float q=smoothstep(0.,1.,dot(vec3(vL.xy,abs(vL.z)),uGrd.xyz)+uGrd.w); s.alb=mix(s.alb,uColB,q); } bool kb=cc>1.5; cc=min(cc,1.); cr=mix(.42,.02,sat(cc*1.4-.4)); vec3 g=abs(G); if(kb) karbon(s,vL,G,px);
#ifdef TAN
   if(uLiv.x>.5&&g.z>.35){ float yb=uLiv.y,hh=uLiv.z,vv=(vL.y-yb)/hh+.5+vL.x*.045,q=smoothstep(px*1.5,0.,abs(vv-.5)*hh-hh*.5); if(q>0.){ vec3 k=texture(uLivT,vec2(vL.x*.62*(vL.z>0.?1.:-1.),clamp(vv,.01,.99)*.5),uMb.y).rgb; float f=smoothstep(-1.75,-.7,vL.x)*smoothstep(1.7,.9,vL.x)*q; s.alb=mix(s.alb,k*k,f); s.metal*=1.-f; } }
   if(uLiv.x>1.5&&g.z<.45){ float q=smoothstep(px*1.5,0.,abs(abs(vL.z)-.24)-.115)*step(.35,vL.y); s.alb=mix(s.alb,uAcc,q); s.metal*=1.-q; }
   if(uLiv.w>0.&&g.z>.4&&abs(vL.x-.02)<.34){ vec2 q=vec2((vL.x-.02)*(vL.z>0.?1.:-1.),vL.y-uLiv.y); float r=length(q)/.205,f=smoothstep(px*6.,0.,r-1.); if(f>0.){ vec3 k=vec3(.86,.84,.78); float n=uLiv.w,n1=floor(n/10.),n2=n-n1*10.; vec2 w=q/vec2(.122,.257)+vec2(0.,.5); vec2 u=vec2(((w.x<0.?n1:n2)+fract(w.x))/10.,.5+clamp(1.-w.y,0.,1.)*.5); if(abs(w.x)<1.&&w.y>0.&&w.y<1.) k=mix(k,vec3(.02),texture(uLivT,u,uMb.y).a); k=mix(k,uAcc,smoothstep(.86,.88,r)*step(r,.96)); s.alb=mix(s.alb,k,f); s.metal*=1.-f; } }
#endif
   if(pt.z>0.&&vD<16.){ vec3 q=floor(vL*760.); vec3 h=vec3(hash22(q.xy+q.z*17.3),hash12(q.yz+q.x*3.1))-.5; vec3 fn=normalize(N+h*.62); float k=pow(sat(dot(fn,normalize(V+uLDir))),260.)*pt.z*4.,fp=sat(.0016/max(px,1e-5)); fl=k*fp*smoothstep(16.,5.,vD); s.N=normalize(N+h*.09*fp*pt.z); }
   if(!kb) s.alb=mix(s.alb,A?uCol2:uColB2,pow(1.-sat(dot(N,V)),2.2)*pt.w); } }
 else if(t==3){ if(in_){ s.alb=vec3(.016); s.rough=.8; cc=0.; } else karbon(s,vL,G,px); }
 else if(t==4) panjara(s,cc,vL,G,uKx.y,px,a.rgb,b.x,0); else if(t==5) panjara(s,cc,vL,G,uKx.z,px,a.rgb,b.x,1);
 else if(t==6){ float k=in_?0.:1.; vec2 q=fract(uvA(vL,G)/.006)-.5; s.alb*=.7+.6*smoothstep(.5,.1,length(q)); s.emi=vec3(1.,.97,.90)*uLit.x*30.*k; }
 else if(t==7){ s.emi=in_?vec3(0.):vec3(1.,1.04,1.12)*(4.5+uLit.x*8.)*uXr.w; }
 else if(t==8){ float dt=uKx.x>.5?mix(.50+.85*smoothstep(.52,.12,length(vec2(fract(vL.z/.0194)-.5,(vL.y-.634)/.0194))),.92,smoothstep(.003,.009,px)):.75+.25*smoothstep(.5,.2,length(fract(uvA(vL,G)/.0125)-.5)); s.emi=in_?vec3(0.):vec3(1.,.022,.012)*dt*(.9+uNight*4.+uLit.y*17.); }
 else if(t==9){ s.emi=in_?vec3(0.):vec3(1.,.03,.014)*uLit.y*18.; }
 else if(t==10){ s.alb=uAcc*a.rgb; }
 else if(t==11){ s.alb=uRim; } else if(t==12){ s.alb=uRim2; }
 else if(t==15){ vec2 q=vL.x>0.?vec2(vL.z,(vL.x-uRn.x)*uRn.z):vec2(vL.z,vL.y-uRn.y); s.alb=roundel(length(q)/uRn.w,q,px/uRn.w); }
 else if(t==16){ s.alb=uAcc; }
 else if(t==17){ vec2 q=uvA(vL,G); s.alb*=.85+.3*texture(uDet,q*7.).g; }
 else if(t==22){ vec2 q=uvA(vL,G); float n=textureLod(uDet,q*.33,3.).r*.5+textureLod(uDet,q*1.1,3.).r*.5; s.alb=mix(vec3(.52,.44,.35),mix(vec3(.44,.31,.27),vec3(.27,.29,.40),smoothstep(.50,.72,n)),smoothstep(.36,.60,n)); s.rough*=.85+.3*n; }
#ifdef TAN
 iflos(s,cc,1.); if(in_) s.ao*=.55;
#else
 float dk=mix(uKx.w,1.,uXr.x); s.ao*=dk; if(t!=10&&t!=16) s.alb*=mix(1.,.72+.5*texture(uDet,uvA(vL,G)*2.3).r,.6); { float k=sat(uDirt.x*.9+uDirt.y*.5)*smoothstep(.35,.75,mudN(vL)+.2)*(1.-uXr.x); s.alb=mix(s.alb,vec3(.16,.12,.08),k*.8); s.metal*=1.-k*.9; s.rough=mix(s.rough,.9,k); cc*=1.-k; }
#endif
 if(cc>0.||s.metal>.5) drop(Nc,cr,vL,G.y); vec3 c=yuza(s,V,N,Nc,cc,cr,fl);
#ifndef TAN
 if(uXr.x>.01){ c=mix(c,c*(.25+.75*vO*vO),uXr.x); c+=s.alb*(.5+.5*N.y)*uXr.x*.035*vO*(uLCol.g+.6); }
#endif
 o=fin(c,vW,Vr,d); }`;
// oynalar: 60 kabina, 61 fara shishasi, 62 qizil, 63 qora
export const FSO = FS_ALL + COM + MU + /* glsl */`void main(){ if(!gl_FrontFacing) discard; vec3 Vr=vW-uCam; float d=length(Vr); Vr/=d; vec3 V=-Vr,Ng=normalize(vN); rentgen(uXr.x,Ng,V); int m=vM; float rg=.02; drop(Ng,rg,vL,vG.y); float nv=sat(dot(Ng,V)),Fr=.045+.955*pow(1.-nv,5.); if(m==61||m==62) Fr*=.8; vec3 c=envR(reflect(-V,Ng),rg)*Fr*mix(1.,vO,.6); vec3 H=normalize(V+uLDir); float sh=sunShadow(vW,normalize(vN),vD,gl_FragCoord.xy); c+=min(uLCol*sh*Fr*D_GGX(sat(dot(Ng,H)),.012)*.25*sat(dot(Ng,uLDir)),vec3(80.))*(1.-.75*uNight);
 float ti=m==60?uLit.w:m==61?.05:m==62?.62:.90; float dst=sat(uDirt.y*.5+uDirt.x*.35)*smoothstep(.2,.8,mudN(vL)); vec3 lt=skyIrr(Ng)+uLCol*sh*sat(dot(Ng,uLDir))/PI; c+=vec3(.20,.16,.11)*lt*dst*.5+(m==62?vec3(.115,.0035,.003)*lt*.8+vec3(1.,.02,.01)*(uNight*.22+uLit.y*1.6):vec3(.006)*skyIrr(Ng))*ti; float al=ti+(1.-ti)*max(Fr,dst*.5); vec4 q=fin(c/max(al,.01),vW,Vr,d); o=vec4(q.rgb*al,al); }`;
// g'ildirak: uWh=(gardish r, shina R, eni, aylanish xiraligi), uDk=(disk r1, r0, tekisligi, turi)
export const FSG = FS_ALL + COM + MU + /* glsl */`uniform vec4 uDk; uniform sampler2D uTyT; void main(){ vec3 Vr=vW-uCam; float d=length(Vr); Vr/=d; vec3 V=-Vr,N=normalize(vN); if(!gl_FrontFacing) N=-N; int m=vM; float r=length(vL.xy),an=atan(vL.y,vL.x); if(uWh.w>.5&&m!=40&&m!=13&&r<uWh.x*.95&&vL.z>uDk.z+.030) discard; 
#ifdef RENT
 if(m==40||m==10||m==11||m==22||m==7||m==43||m==49||m==4) rentgen(uXr.y,N,V);
#endif
 vec4 a=texelFetch(uMt,ivec2(0,m),0),b=texelFetch(uMt,ivec2(1,m),0),e=texelFetch(uMt,ivec2(2,m),0); Surf s; s.alb=a.rgb; s.rough=a.a; s.metal=b.x; s.N=N; s.ao=vO; s.emi=vec3(0.); s.trans=0.; s.spec=e.a; float cc=b.y,cr=b.z; int t=int(b.w+.5); float px=max(length(dFdx(vL)),length(dFdy(vL))); float di=uDirt.x*.8+uDirt.y*.5;
 if(t==11){ s.alb=uRim; } else if(t==12){ s.alb=uRim2; } else if(t==10){ s.alb=uAcc; } else if(t==15){ s.alb=roundel(r/.0335,vL.xy,px/.0335); }
 else if(t==13){ float zz=vL.z/uWh.z,az=abs(zz),q=(r-uWh.x)/(uWh.y-uWh.x),tr=smoothstep(uWh.y-.0125,uWh.y-.0085,r)*smoothstep(.505,.485,az),k=smoothstep(.012,.003,px)*(1.-uWh.w*.85); s.alb=vec3(.021); s.rough=.78; if(tr>.01){ float g1=min(abs(abs(zz)-.085),abs(abs(zz)-.25)),gr=smoothstep(.024,.014,g1); float n=62.,sd=fract(an/6.2832*n+az*2.1*sign(zz)+step(0.,zz)*.5); gr=max(gr,smoothstep(0.,.05,sd)*smoothstep(.17,.11,sd)*smoothstep(.27,.30,az)*k); float s2=fract(an/6.2832*n*.5-az*1.2); gr=max(gr,smoothstep(0.,.04,s2)*smoothstep(.10,.06,s2)*smoothstep(.10,.12,az)*smoothstep(.235,.22,az)*k*.7); s.ao*=1.-.78*gr*tr; s.alb*=1.-.4*gr*tr; s.alb+=.006*tr; }
  else { float ln=smoothstep(.022,.0,abs(q-.90)-.012)+smoothstep(.022,.0,abs(q-.12)-.016); s.alb*=1.+.5*ln; float rb=.5+.5*sin(r*2600.); s.alb*=1.+.10*(rb-.5)*k; if(q>.24&&q<.80&&k>.02&&vL.z>0.){ float x=fract(-an/6.2832*2.+.25); float h=texture(uTyT,vec2(x,1.-(q-.24)/.56),uMb.y).r; s.alb=mix(s.alb,vec3(.075),h*k); s.rough=mix(s.rough,.55,h*k); } s.ao*=mix(.6,1.,smoothstep(0.,.22,q)); }
  float mk=sat(uDirt.x*1.4+uDirt.y*.6)*(.55+.45*textureLod(uDet,vL.xy*2.1,0.).r); s.alb=mix(s.alb,vec3(.13,.092,.058),mk*(1.-uWet*.4)); di=0.; }
 else if(t==14){ bool kr=uDk.w>.5; vec3 al=kr?vec3(.125,.120,.115):vec3(.52,.50,.48); float sp=texture(uDet,vL.xy*21.).r; s.alb=al*(kr?.55+.9*sp:.92+.16*sin(r*5200.)); s.metal=kr?.35:1.; s.rough=kr?.40:.30; float h0=(r-uDk.y)/(uDk.x-uDk.y); float rw=floor(h0*6.),nh=48.; vec2 h=vec2(fract(an/6.2832*nh+rw*.37)-.5,fract(h0*6.)-.5)*vec2(r*6.2832/nh,(uDk.x-uDk.y)/6.); float ho=smoothstep(.0052,.0036,length(h))*smoothstep(.004,.0012,px)*(1.-uWh.w)*step(.05,h0)*step(h0,.95); s.alb*=1.-.92*ho; s.metal*=1.-ho; s.ao*=1.-.6*ho; float gl=uLit.z*uLit.z*smoothstep(.02,.35,h0)*smoothstep(1.05,.8,h0); s.emi=vec3(1.,.13,.012)*gl*(kr?1.1:.55); di*=.3; }
 if(di>0.){ float mz=textureLod(uDet,vL.xy/.9+vL.z,0.).r,k=sat(di*1.2)*smoothstep(.25,.8,mz+di*.35)*.8; s.alb=mix(s.alb,vec3(.17,.125,.082),k); s.metal*=1.-k; s.rough=mix(s.rough,.9,k); cc*=1.-k; }
 if(vL.z<uDk.z+.02&&m!=40) s.ao*=mix(.55,1.,uXr.x); vec3 Nc=N; if(cc>0.) drop(Nc,cr,vL,vG.y); vec3 c=yuza(s,V,N,Nc,cc,cr,0.); o=fin(c,vW,Vr,d); }`;
// salon: deraza yorug'ligi, quyosh dog'lari (kuzov soyasi bilan), charm va plastik donasi
export const FSI = FS_ALL + COM + MU + /* glsl */`uniform float uIn; uniform sampler2D uGau;
#ifdef TEK
uniform sampler2D uTx; in vec2 vT; flat in int vF;
#endif
void main(){ vec3 Vr=vW-uCam; float d=length(Vr); Vr/=d; vec3 V=-Vr,N=normalize(vN),G=normalize(vG); if(!gl_FrontFacing){ N=-N; G=-G; } int m=vM; if(uIn<1.5) rentgen(uXr.x,N,V); vec4 a=texelFetch(uMt,ivec2(0,m),0),b=texelFetch(uMt,ivec2(1,m),0),e=texelFetch(uMt,ivec2(2,m),0); Surf s; s.alb=a.rgb; s.rough=a.a; s.metal=b.x; s.N=N; s.ao=vO; s.emi=vec3(0.); s.trans=0.; s.spec=e.a; float cc=b.y,cr=b.z; int t=int(b.w+.5); float px=max(length(dFdx(vL)),length(dFdy(vL)));
 if(t==1) s.alb=uCol; else if(t==2) s.alb=uColB; else if(t==3) karbon(s,vL,G,px); else if(t==10||t==21||t==16){ s.alb=uAcc; if(t==21){ vec2 q=uvA(vL,G); s.alb*=.7+.6*step(.35,fract((q.x+q.y)*70.)); } }
 else if(t==17||t==19){ vec2 q=uvA(vL,G); float k=smoothstep(.0035,.0008,px); vec2 u=q*(t==17?26.:44.); float h0=texture(uDet,u).g,hx=texture(uDet,u+vec2(.012,0.)).g,hy=texture(uDet,u+vec2(0.,.012)).g; vec3 up=abs(N.y)>.7?vec3(1.,0.,0.):vec3(0.,1.,0.),tn=normalize(cross(N,up)),bn=cross(N,tn); s.N=normalize(N+(tn*(h0-hx)+bn*(h0-hy))*(t==17?1.5:1.1)*k); s.alb*=.88+.24*h0; }
 else if(t==18){ float h=texture(uDet,uvA(vL,G)*31.).g; s.alb*=.7+.6*h; s.alb+=s.alb*1.2*pow(1.-sat(dot(N,V)),3.); }
 else if(t==20){ s.emi=e.rgb*(.35+1.1*(1.-uNight)); } else if(t==23){ vec2 q=uvA(vL,G); s.alb*=.75+.5*step(.5,fract((q.x+q.y)*260.)); }
#ifdef TEK
 if((vF&1)!=0){ vec3 q=texture(uTx,vec2(vT.x,1.-vT.y),uMb.y).rgb; s.alb=q*q*.92+.001; }
#endif
 float ao=s.ao; vec3 irr=mix(skyIrr(vec3(0.,1.,0.)),skyIrr(N),.35)*(.46+.58*max(N.y,0.)+.16*abs(N.x))*(uIn>1.5?1.55:1.); float sh=uIn>1.5||vD<14.?sunShadow(vW,N,vD,gl_FragCoord.xy):0.; vec3 L=uLCol*sh*.72; vec3 H=normalize(V+uLDir); float nv=max(dot(s.N,V),.02),nl=sat(dot(s.N,uLDir)); vec3 f0=mix(vec3(.04*s.spec),s.alb,s.metal);
 vec3 c=s.alb*(1.-s.metal)*(irr*ao*ao*.95+uLCol*max(uLDir.y,0.)*.028*ao*terrShadow(vW)*cloudShadow(vW)+vec3(.034,.028,.021)*uNight*ao+vec3(.008))+brdf(s,V,uLDir,0.)*L; float rf=mix(.22,.62,s.metal)*ao; c+=envR(reflect(-V,s.N),max(s.rough,.12))*envBRDF(f0,s.rough,nv)*rf; if(cc>0.) c+=envR(reflect(-V,N),cr+.05)*cc*(.04+.96*pow(1.-sat(dot(N,V)),5.))*ao*.42+min(L*cc*.04*D_GGX(sat(dot(N,H)),.02),vec3(30.)); if(m==39||m==9) c=envR(reflect(-V,N),.02)*.8; o=fin(c+s.emi,vW,Vr,d); }`;
// ekranlar (jonli rasm) — joylashuvi uv sifatida vL.xy da
export const VSE = `precision highp float; in vec3 position; in vec2 uv; uniform mat4 modelMatrix,viewMatrix,projectionMatrix; out vec3 vW,vL,vN,vG; out float vO,vD; flat out int vM; void main(){ vL=vec3(uv,0.); vG=vec3(0.,0.,1.); vO=1.; vM=0; vec4 W=modelMatrix*vec4(position,1.); vW=W.xyz; vN=mat3(modelMatrix)*vec3(-1.,0.,0.); vec4 q=viewMatrix*W; vD=-q.z; gl_Position=projectionMatrix*q; }`;
export const FSE = FS_ALL + COM + `uniform sampler2D uGau; uniform vec4 uXr; uniform float uIn; void main(){ vec3 Vr=vW-uCam; float d=length(Vr); Vr/=d; if(uXr.x>.01) discard; vec3 k=texture(uGau,vL.xy,uMb.y).rgb; vec3 N=normalize(vN),r=reflect(Vr,N); float F=.04+.96*pow(1.-sat(dot(-Vr,N)),5.); vec3 c=k*k*(uIn>1.5?.55+2.3*(1.-uNight):.5)+envR(r,.12)*F*.18; o=fin(c,vW,Vr,d); }`;
