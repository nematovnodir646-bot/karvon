// Yo'llar: ko'ndalang kesimli mesh, protsedura chiziqlar, ho'llik va aks; to'siqlar, chiroqlar
import { T, U, Q, R, mat, pick, BLEND, G_TE, kopMesh } from './gfx.js';
import { FS_ALL, G_ALL } from './terrain.js'; import { HEAD, TERR, SSR, LAMPS } from './glsl.js'; import { cast } from './shadows.js';
export const HW = [7.6, 4.7, 4.1, 8, 4.6, 3.9, 3.3, 18];
const VS = HEAD + /* glsl */`in vec3 position; in vec4 aS; in vec4 aN; uniform mat4 viewMatrix,projectionMatrix; out vec3 vP,vN; out vec4 vS; out float vD; flat out int vC; void main(){ vP=position; vN=aN.xyz; vS=aS; vC=int(aN.w*127.+.5); vec4 v=viewMatrix*vec4(position,1.); vD=-v.z; gl_Position=projectionMatrix*v; }`;
export const ROADFS = /* glsl */`
float aaL(float x,float w,float fw){ return sat((w-abs(x))/fw+.5); } // chiziq (antialias)
float aaD(float d,float per,float on,float fw){ float t=abs(fract(d/per)-.5)*per; return sat((on*.5-t)/fw+.5); }
vec4 roadMarks(int c,float s,float d,float j,float eo,vec2 fw){ // rgb, a
  float a=0.; vec3 col=vec3(.62); float as=abs(s); float fx=max(fw.x,.012),fy=max(fw.y,.02); float ok=smoothstep(.1,.5,eo); float jn=smoothstep(5.,7.,j);
  if(c==0){ a=max(a,aaL(as-.17,.065,fx)*jn); a=max(a,aaL(as-3.72,.06,fx)*aaD(d,12.,4.,fy)*jn); a=max(a,aaL(as-7.05,.075,fx)*ok); }
  else if(c==1){ float so=smoothstep(34.,30.,j); a=max(a,aaL(s,.06,fx)*max(aaD(d,9.,3.,fy),so)*jn); a=max(a,aaL(as-4.25,.06,fx)*ok); }
  else if(c==2){ a=max(a,aaL(as-.13,.05,fx)*jn*.8); a=max(a,aaL(as-3.72,.055,fx)*ok*.9); }
  else if(c==3){ a=max(a,aaL(as-.16,.06,fx)*smoothstep(8.,10.,j)); a=max(a,aaL(as-3.85,.06,fx)*aaD(d,8.,3.,fy)*smoothstep(9.,11.,j)); a=max(a,aaL(as-7.55,.06,fx)*smoothstep(8.,10.,j)*ok*.8);
    float z=aaL(j-10.6,1.7,fy)*sat((.26-abs(fract(s/1.1)-.5))*1.1/fx+.5)*step(as,7.4); a=max(a,z*step(1.,eo)); a=max(a,aaL(j-13.4,.2,fy)*step(.2,as)*step(as,7.4)); }
  else if(c==4){ a=max(a,aaL(s,.05,fx)*aaD(d,6.,2.,fy)*smoothstep(6.,8.,j)*.85); float z=aaL(j-8.6,1.4,fy)*sat((.26-abs(fract(s/1.)-.5))/fx+.5)*step(as,4.1); a=max(a,z*step(1.,eo)); }
  else if(c==7){ a=max(a,aaL(s,.45,fx)*aaD(d,60.,34.,fy)); a=max(a,aaL(as-16.6,.45,fx)); }
  return vec4(col,a); }
`;
const FS = FS_ALL + TERR + SSR + LAMPS + ROADFS + /* glsl */`in vec3 vP,vN; in vec4 vS; in float vD; flat in int vC; layout(location=0) out vec4 o; uniform float uHW[8];
const int WC=0;
void main(){ int c=vC; float s=vS.x,d=vS.y,j=vS.z,eo=vS.w; float w=uHW[c]; float e=abs(s)-w; bool walk=(c==3||c==4); 
#if KES>0
 if(e>0.&&eo<-.02) discard; if(c==6&&e>-.2&&eo<.0) discard;
#endif

 vec3 V=vP-uCam; float dist=length(V); V/=dist; vec3 dX=dFdx(vP),dY=dFdy(vP); vec2 dx=dX.xz,dy=dY.xz; vec2 fw=vec2(fwidth(s),fwidth(d)); float mv=textureLod(uDet,vP.xz/61.,0.).g,mv2=textureLod(uDet,vP.xz/17.,0.).r; float far=smoothstep(18.,120.,dist);
 Surf S; S.metal=0.; S.emi=vec3(0.); S.trans=0.; S.spec=1.; S.ao=1.; vec3 N=normalize(vN); float pud=0.; float wet=uWet; float smooth_=0.;
 float edgeN=(mv2-.5)*.5; bool paved=e<(walk?0.:(c==6?.3:.12+edgeN*.5)); 
 if(paved||(walk&&e<3.62)){ Mat m; vec3 n; float R0=.8;
  if(walk&&e>=0.){ if(e<.2){ m=layT(16,vP.xz,2.6,dx,dy,mv2,far); m.a*=.95; R0=.8; if(e<.06){ m.n=vec3(0.,0.,1.); m.a*=.72; } } else { int l=c==3?17:16; m=layT(l,vP.xz,l==17?3.1:2.7,dx,dy,mv2,1.); m=lay(l,vP.xz/(l==17?3.1:2.7),dx/(l==17?3.1:2.7),dy/(l==17?3.1:2.7)); m.a=mix(m.a,vec3(lum(m.a))*vec3(1.12,1.,.86),.5)*1.15; R0=.75; } m.a*=.82+.3*mv; }
  else if(c==5){ m=lay(15,vec2(s,d)/2.6,vec2(dFdx(s),dFdx(d))/2.6,vec2(dFdy(s),dFdy(d))/2.6); m.a*=.62+.4*mv; R0=.62; m.a=mix(m.a,m.a*vec3(1.15,.98,.78),.6); }
  else if(c==6){ m=layT(14,vP.xz,3.4,dx,dy,mv2,far); float rut=exp(-pow((abs(s)-1.05)/.42,2.)); m.a=m.a*mix(1.35,.95,rut)*vec3(.92,1.05,1.12); R0=.93; float g=smoothstep(.42,.1,abs(s))*smoothstep(.45,.7,mv2+mv*.3)+smoothstep(-.7,.2,e); if(g>.01){ float lu; Surf t=terrainSurf(vP,dist,lu); float k=smoothstep(.3,.7,g+(m.h-.5)*.4); m.a=mix(m.a,t.alb,k*.85); } wet*=.6; }
  else if(c==7){ m=layT(16,vP.xz,5.,dx,dy,mv2,far); m.a=m.a*.75+.02; float jx=min(abs(fract(s/6.)-.5),.5)*6.,jy=abs(fract(d/7.5)-.5)*7.5; m.a*=1.-.55*max(sat((.03-abs(jx-3.))/max(fw.x,.02)+.5)*step(2.9,jx),sat((.03-abs(jy-3.75))/max(fw.y,.02)+.5)*step(3.6,jy)); R0=.8; m.a=mix(m.a,vec3(.035),smoothstep(7.,1.,abs(s))*smoothstep(260.,60.,min(d,600.))*.45*mv); }
  else { bool rough=(c==2||c==1); int l=rough?13:12; m=layT(l,vP.xz,l==12?3.8:3.,dx,dy,mv2,far); float g=lum(m.a); m.a=mix(m.a,vec3(g),.62)*(c==0?1.0:c==3?1.05:1.22); 
   float lane=c==0?abs(abs(abs(s)-1.95)-0.)*0.+min(abs(abs(s)-1.95),abs(abs(s)-5.45)):c==3?min(abs(abs(s)-1.95),abs(abs(s)-5.7)):abs(abs(s)-w*.46); float trk=exp(-pow((lane-.78)/.34,2.)); m.a*=1.+trk*(c==2?.10:-.14)*(.6+.8*mv); smooth_=trk*.10; m.a*=.86+.28*mv; 
   float ptc=step(.86,hash12(floor(vec2(d/7.3,s/2.35+floor(d/7.3)*3.1))+float(c)*7.)); if(c!=0||mv>.55) m.a*=mix(1.,.66,ptc*.8*(c==0?.4:1.)); // yamoqlar
   float ck=0.; if(Q_D>0){ vec2 q=vec2(s,d)*vec2(.9,.55); float a=textureLod(uDet,q/23.,0.).r,b=textureLod(uDet,q/11.+.3,0.).r; float r=abs(a-b); float fk=max(fw.x,fw.y); ck=smoothstep(.012+fk*.05,.004,r)*smoothstep(.45,.75,mv+(c==2?.18:c==1?.1:-.08))*smoothstep(60.,20.,dist); m.a*=1.-.62*ck; } R0=.86-smooth_; m.n.xy*=.75; } 
  n=m.n; float mk=0.; if(!walk||e<0.){ vec4 k=roadMarks(c,s,d,j,eo,fw); float worn=smoothstep(.18,.55,m.h+.35*(1.-mv2)+(c==0?.28:c==3?.2:.08)); mk=k.a*mix(.45,1.,worn)*(c==5||c==6?0.:1.); m.a=mix(m.a,k.rgb*(.82+.25*mv),mk*.92); R0=mix(R0,.55,mk); }
  float dst=smoothstep(-1.1,.1,e+edgeN)*(walk?.25:.75)*smoothstep(-.3,.6,eo); if(c<5) m.a=mix(m.a,vec3(.235,.19,.135),dst*.55*smoothstep(.2,.8,mv2+.2)*(1.-uWet*.5)); 
  vec4 sk=vec4(0.); if(e<0.){ vec2 su=(vP.xz-uSkR.xy)/uSkR.z+.5; if(all(lessThan(abs(su-.5),vec2(.49)))) sk=textureLod(uSkid,su,0.); m.a=mix(m.a,vec3(.018),sk.r*.8*(c==6?.35:1.)); R0=mix(R0,.6,sk.r*.6); }
  // suv: ho'l yuza va ko'lmaklar
  if(wet>.01){ float pn=textureLod(uDet,vP.xz/37.+.2,0.).g*.65+textureLod(uDet,vP.xz/9.,0.).r*.35; float dip=walk&&e>-.9&&e<0.?.22:0.; pud=smoothstep(.62-.16*wet,.70-.12*wet,pn+dip-(m.h-.5)*.05)*smoothstep(.25,.8,wet)*smoothstep(.94,.99,N.y)*(c==6?.8:1.); float fl=wet*smoothstep(1.,.15,m.h); m.a*=mix(1.,.46,wet*.9); R0=mix(R0,mix(.34,.16,wet*(.4+.6*fl)),wet*.85); R0=mix(R0,.035,pud); n.xy*=1.-.85*pud; n.xy*=1.-.35*wet; m.a*=1.-.35*pud; }
  vec3 tx=vec3(1.,0.,0.); N=normalize(N+vec3(n.x,0.,-n.y)*(c==5?.9:.6)*(1.-far*.6)); if(c<5&&e>=0.&&walk&&e<.05) N=normalize(vN);
  if(pud>.01&&uRain>.01&&dist<60.){ vec2 q=vP.xz*3.1; vec2 ii=floor(q); vec3 h=vec3(hash22(ii),hash12(ii+7.)); vec2 f=fract(q)-.5-(h.xy-.5)*.5; float tt=fract(uTime*1.6+h.z); float r=length(f); float rp=sin((r-tt*.5)*42.)*smoothstep(.09,.0,abs(r-tt*.45))*(1.-tt); N=normalize(N+vec3(f.x,0.,f.y)/max(r,.02)*rp*.35*uRain*pud); }
  S.alb=m.a; S.N=N; S.rough=R0; S.ao=mix(1.,.55+.45*smoothstep(0.,.4,m.h),1.-far)*(walk&&e>-.25&&e<0.?.75+.25*smoothstep(0.,-.25,e):1.); S.spec=mix(1.,.6,pud);
 } else { float lu; S=terrainSurf(vP,dist,lu); if(c==6){ } else { Mat g=layT(c==5?14:13,vP.xz,2.3,dx,dy,mv2,far); float k=smoothstep(1.5,.35,e+edgeN*1.6+(S.ao-.5)*.4); vec3 ga=c==5?mix(g.a,lum(g.a)*vec3(1.30,1.08,.80),.85)*1.7:mix(g.a*3.1,vec3(.21,.175,.13),.45); ga*=mix(1.,.55,uWet); S.alb=mix(S.alb,ga,k); S.N=normalize(mix(S.N,normalize(N+vec3(g.n.x,0.,-g.n.y)*.8),k)); } }
 vec3 col=shade(S,vP,-V,vD,gl_FragCoord.xy,0.);
#if SSR_N>0
 if(uWet>.05&&S.rough<.36&&paved){ vec3 Rr=reflect(V,normalize(mix(vec3(0.,1.,0.),S.N,mix(.35,1.,pud)))); Rr.y=abs(Rr.y); vec4 r=ssr(vP,normalize(Rr),90.,ign(gl_FragCoord.xy+mod(uFrame,16.)*5.588238)); float nv=max(dot(S.N,-V),.02); vec3 F=envBRDF(vec3(.03),S.rough,nv); vec3 sk=textureLod(uSkyCube,Rr,S.rough*6.).rgb; col+=(r.rgb-sk)*F*r.a*mix(.75,1.,pud); }
#endif
 if(uWet>.05&&uNight>.03&&(paved||walk)&&c!=6) col+=lampSpec(vP,normalize(mix(vec3(0.,1.,0.),S.N,mix(.30,1.,pud))),-V,mix(max(S.rough,.17+.10*far),.07,pud),.025)*smoothstep(.05,.5,uWet)*mix(.55,1.,pud);
 col=applyAir(col,vP,V,dist); o=vec4(min(max(col,vec3(0.)),vec3(400.)),0.); }`;
const PR = [0, 3, 5, 1, 4, 6, 8, 7]; // kesishganda ustunlik
export const LMN = () => [6, 10, 16, 16][Q.i];
// Uzoqdagi yo'l bo'lagi uchun indeks: o'sha nuqtalar, faqat kerakli qatorlar. Tashlab ketilgan qator asl joyidan `t` metrdan ortiq siljimaydi
function siyrak(P, A, n, M, w, S, kes, t, uzoq) {
  const us = []; for (let m = 0; m < M; m++) { const e = Math.abs(S[m]) - w; if (uzoq ? Math.abs(e) < .001 || m === 0 || m === M - 1 : S[m] === 0 || Math.abs(e) < .001 || (e > .1 && e < .3) || (e > 2.5 && e < 3.7) || m === 0 || m === M - 1) us.push(m); }
  const R0 = [0], I = [], ok = (a, b) => { for (let k = a + 1; k < b; k++) { const f = (A[k * M * 4 + 1] - A[a * M * 4 + 1]) / Math.max(1e-6, A[b * M * 4 + 1] - A[a * M * 4 + 1]); for (const m of us) { const i = (k * M + m) * 3, p = (a * M + m) * 3, q = (b * M + m) * 3; for (let j = 0; j < 3; j++) if (Math.abs(P[p + j] + (P[q + j] - P[p + j]) * f - P[i + j]) > t) return false; const E = (k * M + m) * 4 + 3, ea = A[(a * M + m) * 4 + 3], eb = A[(b * M + m) * 4 + 3]; if (Math.min(ea, eb, A[E]) < 3 && Math.abs(ea + (eb - ea) * f - A[E]) > (kes ? .25 : 1) * (uzoq ? 3 : 1)) return false; } } return true; };
  for (let a = 0; a < n;) { let b = Math.min(n, a + 1); while (b < n && b - a < 32 && ok(a, b + 1)) b++; R0.push(b); a = b; }
  for (let i = 0; i + 1 < R0.length; i++) for (let m = 0; m + 1 < us.length; m++) { const a = R0[i] * M + us[m], b = R0[i] * M + us[m + 1], c = R0[i + 1] * M + us[m], e = R0[i + 1] * M + us[m + 1]; I.push(a, b, c, b, e, c); } return I;
}
export class Roads {
  constructor(W, scene) {
    this.W = W; this.scene = scene; this.u = { uHW: { value: HW }, ...pick(...G_ALL, G_TE, 'uPCol uPDep uPVPj uZnf uLP uLC') };
    // KES: faqat chorraha, ko'prik va so'qmoq bo'laklarida piksel kesiladi; qolganida videokarta yashirin yuzani o'zi tashlab yuboradi
    this.mats = PR.map((p, c) => [0, 1].map(kes => mat(VS, FS, this.u, { defines: { KES: kes, SH_TAPS: Q.taps, SSR_N: Q.ssr ? 22 : 0, Q_D: Q.detail, LMN: LMN() }, name: 'road', set: { polygonOffset: true, polygonOffsetFactor: -.6 - (8 - p) * .35, polygonOffsetUnits: -2 - (8 - p) * 3 } }))); this.group = new T.Object3D(); this.group.isLOD = true; this.group.autoUpdate = true; this.group.update = cam => this.tanla(cam); /* har chizishdan oldin (asosiy, aks) shu kamera uchun */ this.uz = 1e9; this.kk = 1; scene.add(this.group); this.build();
  }
  build() {
    const W = this.W, g = {}, q = {}; const CH = 64, BL = this.BL = [];
    for (const r of W.R) { const w = r.w, walk = r.c === 3 || r.c === 4; const off = walk ? [0, w * .5, w, w + .06, w + .2, w + 3.6, w + 5.6] : r.c === 7 ? [0, 9, w, w + .9, w + 2.6, w + 5.6] : [0, w * .5, w, w + .9, w + 2.6, w + 4, w + 5.6]; const S = [...off.slice(1).reverse().map(v => -v), ...off]; const M = S.length, seg = r.loop ? r.l : r.l - 1;
      const yy = new Float32Array(r.l * M), px = new Float32Array(r.l * M), pz = new Float32Array(r.l * M), eo = new Float32Array(r.l * M);
      for (let i = 0; i < r.l; i++) { const k = r.o + i, nx = W.rn[k * 2], nz = W.rn[k * 2 + 1], cv = W.rk[k]; const br = W.rf[k] & 1; for (let m = 0; m < M; m++) { let s = S[m]; if (cv * s < -.55 && Math.abs(s) > w) s = Math.sign(s) * Math.max(w, .55 / Math.abs(cv)); const x = W.rx[k] + nx * s, z = W.rz[k] + nz * s, a = i * M + m; px[a] = x; pz[a] = z; const e = Math.abs(s) - w; let y; if (e <= .0001) y = W.ry[k] + s * W.rb[k]; else if (br) y = W.ry[k] + s * W.rb[k] - (e > 1 ? .3 : 0); else { W.ground(x, z, W.ry[k] + 1.2, g); y = g.h; if (walk && m > 0 && Math.abs(e - .06) < .01) y = W.ry[k] + s * W.rb[k] + (W.rj[k] > 6 ? .14 : 0); } yy[a] = y; eo[a] = W.rj[k] > 60 ? 20 : W.other(x, z, r.id, y, k); } }
      for (let c0 = 0; c0 < seg; c0 += CH) { const n = Math.min(CH, seg - c0), P = new Float32Array((n + 1) * M * 3), A = new Float32Array((n + 1) * M * 4), Nn = new Int8Array((n + 1) * M * 4), I = []; let kes = r.c === 6 ? 1 : 0;
        for (let i = 0; i <= n; i++) { const ii = (c0 + i) % r.l, k = r.o + ii, prv = r.loop ? (ii + r.l - 1) % r.l : Math.max(0, ii - 1), nxt = r.loop ? (ii + 1) % r.l : Math.min(r.l - 1, ii + 1); const d = c0 + i >= r.l ? r.len : W.rd[k]; for (let m = 0; m < M; m++) { const a = ii * M + m, v = i * M + m; P[v * 3] = px[a]; P[v * 3 + 1] = yy[a]; P[v * 3 + 2] = pz[a]; const e = Math.abs(S[m]) - w; const br = (W.rf[k] & 1) && e > .5 && !(e > 1 && 0); A[v * 4] = S[m]; A[v * 4 + 1] = d; A[v * 4 + 2] = Math.min(W.rj[k], 200); A[v * 4 + 3] = br ? -1 : eo[a]; if (A[v * 4 + 3] < 0) kes = 1;
          const ax = px[prv * M + m], ay = yy[prv * M + m], az = pz[prv * M + m], bx = px[nxt * M + m], by = yy[nxt * M + m], bz = pz[nxt * M + m]; const m0 = Math.max(0, m - 1), m1 = Math.min(M - 1, m + 1); let ux = px[ii * M + m1] - px[ii * M + m0], uy = yy[ii * M + m1] - yy[ii * M + m0], uz = pz[ii * M + m1] - pz[ii * M + m0]; if (e <= .01) { ux = W.rn[k * 2]; uz = W.rn[k * 2 + 1]; uy = W.rb[k]; } const tx = bx - ax, ty = by - ay, tz = bz - az; let nx = ty * uz - tz * uy, ny = tz * ux - tx * uz, nz = tx * uy - ty * ux; if (ny < 0) { nx = -nx; ny = -ny; nz = -nz; } const L = Math.hypot(nx, ny, nz) || 1; Nn[v * 4] = nx / L * 127; Nn[v * 4 + 1] = ny / L * 127; Nn[v * 4 + 2] = nz / L * 127; Nn[v * 4 + 3] = r.c; } }
        for (let i = 0; i < n; i++) for (let m = 0; m < M - 1; m++) { const a = i * M + m, b = a + 1, c = a + M, e = c + 1; I.push(a, b, c, b, e, c); }
        BL.push({ c: r.c, kes, P, A, Nn, I: [I, siyrak(P, A, n, M, w, S, kes, .05, 0), siyrak(P, A, n, M, w, S, kes, .3, 1)] }); } }
    this.jamla();
  }
  // hamma bo'lak bitta xotirada; har tur (qoplama, chorraha kesimi) uchun bitta shakl: ko'ringan bo'laklar masofaga qarab uch xil zichlikda
  jamla() {
    const BL = this.BL; BL.sort((a, b) => a.c - b.c || a.kes - b.kes); let nv = 0, ni = 0; for (const b of BL) { b.v = nv; nv += b.P.length / 3; for (const I of b.I) ni += I.length; } const P = new Float32Array(nv * 3), A = new Float32Array(nv * 4), N = new Int8Array(nv * 4), IX = new Uint32Array(ni); let o = 0; const guruh = []; let g = null;
    for (const b of BL) { P.set(b.P, b.v * 3); A.set(b.A, b.v * 4); N.set(b.Nn, b.v * 4); if (!g || g.c !== b.c || g.kes !== b.kes) guruh.push(g = { c: b.c, kes: b.kes, L: [] }); g.L.push(b); }
    for (const g of guruh) for (let l = 0; l < 3; l++) for (const b of g.L) { (b.o ??= [])[l] = o; (b.n ??= [])[l] = b.I[l].length; for (const i of b.I[l]) IX[o++] = i + b.v; }
    const S = this.sp = new Float32Array(BL.length * 4), s = new T.Sphere(), bx = new T.Box3(), v = new T.Vector3(); BL.forEach((b, k) => { bx.makeEmpty(); for (let i = 0; i < b.P.length; i += 3) bx.expandByPoint(v.set(b.P[i], b.P[i + 1], b.P[i + 2])); bx.getCenter(s.center); let r = 0; for (let i = 0; i < b.P.length; i += 3) r = Math.max(r, s.center.distanceToSquared(v.set(b.P[i], b.P[i + 1], b.P[i + 2]))); S.set([s.center.x, s.center.y, s.center.z, Math.sqrt(r)], k * 4); b.k = k; });
    const G = this.geo = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(P, 3)); G.setAttribute('aS', new T.BufferAttribute(A, 4)); G.setAttribute('aN', new T.BufferAttribute(N, 4, true)); G.setIndex(new T.BufferAttribute(IX, 1)); G.boundingSphere = new T.Sphere(new T.Vector3(), 1e5);
    this.gr = guruh.map(g => { const me = kopMesh(G, this.mats[g.c][g.kes], g.L.length + 1); me.renderOrder = 3 + PR[g.c] * .01; this.group.add(me); return { me, L: g.L.map(b => ({ k: b.k, o: b.o, n: b.n })) }; }); this.BL = null; this.fr = new T.Frustum(); this.pm = new T.Matrix4();
  }
  tanla(cam) {
    const S = this.sp, F = this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), cam.coordinateSystem, cam.reversedDepth).planes, e = cam.matrixWorld.elements, x = e[12], y = e[13], z = e[14], zm = cam.projectionMatrix.elements[5] / 1.6 * this.kk, d1 = 230 * zm * (Q.far ?? 1), d2 = 1100 * zm * (Q.far ?? 1), uz = this.uz;
    for (const { me, L } of this.gr) { me.bosh(); for (const b of L) { const i = b.k * 4, cx = S[i], cy = S[i + 1], cz = S[i + 2], r = S[i + 3]; let k = 0; for (; k < 6; k++) { const p = F[k], n = p.normal; if (n.x * cx + n.y * cy + n.z * cz + p.constant < -r) break; } if (k < 6) continue; const d = Math.hypot(cx - x, cy - y, cz - z) - r; if (d > uz) continue; const l = d < d1 ? 0 : d < d2 ? 1 : 2; me.qosh(b.o[l], b.n[l]); } me.visible = me.soni() > 0; }
  }
}
