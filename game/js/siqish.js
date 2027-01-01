// Yer va bino rasmlarini o'yin yuklanayotganda videokartaning o'zida siqish: xotira va o'qish yuki to'rt barobar kamayadi.
// Rang + balandlik (A.rgb, N.b) bitta BC7 yoki ASTC 4x4 blokka, normal (N.rg) BC5 yoki EAC RG11 blokka yoziladi. Blok 16 nuqta = 16 bayt.
// Natija aslidan farq qilsa yoki brauzer formatni bilmasa, siqilmagan rasm qoladi.
import { R, caps } from './gfx.js';
const VS = `#version 300 es
void main(){ gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.); }`;
const BOSH = `#version 300 es
precision highp float; precision highp int; precision highp sampler2DArray; precision highp usampler2D;
uniform sampler2DArray uA,uN; uniform ivec4 uK; layout(location=0) out uvec4 o; // uK: daraja, birinchi qatlam, qatlamdagi bloklar, o'lcham
ivec3 joy(int i){ ivec2 p=ivec2(gl_FragCoord.xy); return ivec3(min(ivec2(p.x,p.y%uK.z)*4+ivec2(i&3,i>>2),ivec2(uK.w-1)),uK.y+p.y/uK.z); }
`;
// to'rt kanalli bloklar uchun umumiy: asosiy yo'nalish, chekka ranglar, eng kichik kvadratlar bilan tuzatish
const RANG = `vec4 W=vec4(1.,1.,1.,.42),P[16];
void oqi(){ for(int i=0;i<16;i++){ ivec3 q=joy(i); P[i]=vec4(texelFetch(uA,q,uK.x).rgb,texelFetch(uN,q,uK.x).b)*255.; } }
void chekka(out vec4 a,out vec4 b){ vec4 m=vec4(0.); for(int i=0;i<16;i++) m+=P[i]; m/=16.; mat4 C=mat4(0.); for(int i=0;i<16;i++){ vec4 d=(P[i]-m)*W; C+=outerProduct(d,d); }
 vec4 v=C[0]; float k=C[0][0]; if(C[1][1]>k){ k=C[1][1]; v=C[1]; } if(C[2][2]>k){ k=C[2][2]; v=C[2]; } if(C[3][3]>k){ k=C[3][3]; v=C[3]; } if(k<.02){ a=b=m; return; }
 for(int i=0;i<6;i++){ v=C*v; vec4 q=abs(v); v/=max(max(q.x,q.y),max(q.z,q.w)); } v=normalize(v); float t0=1e9,t1=-1e9; for(int i=0;i<16;i++){ float t=dot((P[i]-m)*W,v); t0=min(t0,t); t1=max(t1,t); } a=clamp(m+v*t0/W,0.,255.); b=clamp(m+v*t1/W,0.,255.); }
bool tuzat(float w[16],inout vec4 a,inout vec4 b){ float A=0.,B=0.,C=0.; vec4 X=vec4(0.),Y=vec4(0.); for(int i=0;i<16;i++){ float t=w[i],s=1.-t; A+=s*s; B+=s*t; C+=t*t; X+=P[i]*s; Y+=P[i]*t; } float D=A*C-B*B; if(D<.01) return false; a=clamp((X*C-Y*B)/D,0.,255.); b=clamp((Y*A-X*B)/D,0.,255.); return true; }
`;
const BC7 = BOSH + RANG + `
const float J[16]=float[16](0.,4.,9.,13.,17.,21.,26.,30.,34.,38.,43.,47.,51.,55.,60.,64.);
void kv(vec4 e,out uvec4 q,out uint p,out vec4 r){ float b=1e9; for(int k=0;k<2;k++){ vec4 z=clamp(floor((e-float(k))*.5+.5),0.,127.),y=z*2.+float(k),d=(y-e)*W; float s=dot(d,d); if(s<b){ b=s; q=uvec4(z); p=uint(k); r=y; } } }
float bah(vec4 a,vec4 b,out uint n[16],out float w[16]){ vec4 d=(b-a)*W; float L=dot(d,d),s=0.; for(int i=0;i<16;i++){ float t=L>0.?clamp(dot((P[i]-a)*W,d)/L,0.,1.):0.; int k=int(t*15.+.5); n[i]=uint(k); w[i]=J[k]/64.; vec4 z=(mix(a,b,w[i])-P[i])*W; s+=dot(z,z); } return s; }
const float J5[4]=float[4](0.,21.,43.,64.);
uint L[4]; void yoz(uint v,int h,int n){ int j=h>>5,s=h&31; L[j]|=v<<s; if(s+n>32) L[j+1]|=v>>(32-s); }
float besh(out uvec4 A,out uvec4 B,out uint n[16],out uint m[16]){
 vec4 a,b; W.a=.02; chekka(a,b); W.a=0.; float w[16],e=1e30; uvec3 qa,qb; for(int t=0;t<2;t++){ uvec3 x=uvec3(clamp(floor(a.rgb/255.*127.+.5),0.,127.)),z=uvec3(clamp(floor(b.rgb/255.*127.+.5),0.,127.)); vec3 r0=vec3(x<<1|x>>6),r1=vec3(z<<1|z>>6),d=r1-r0; float L=dot(d,d),s=0.; uint k[16]; for(int i=0;i<16;i++){ int g=L>0.?int(clamp(dot(P[i].rgb-r0,d)/L,0.,1.)*3.+.5):0; k[i]=uint(g); w[i]=J5[g]/64.; vec3 q=mix(r0,r1,w[i])-P[i].rgb; s+=dot(q,q); } if(s<e){ e=s; A.rgb=x; B.rgb=z; n=k; } if(!tuzat(w,a,b)) break; }
 float lo=255.,hi=0.; for(int i=0;i<16;i++){ lo=min(lo,P[i].a); hi=max(hi,P[i].a); } a=vec4(lo); b=vec4(hi); float f=1e30; for(int t=0;t<2;t++){ float x=floor(a.a+.5),z=floor(b.a+.5),L=z-x,s=0.; uint k[16]; for(int i=0;i<16;i++){ int g=abs(L)>0.?int(clamp((P[i].a-x)/L,0.,1.)*3.+.5):0; k[i]=uint(g); w[i]=J5[g]/64.; float q=mix(x,z,w[i])-P[i].a; s+=q*q; } if(s<f){ f=s; A.a=uint(x); B.a=uint(z); m=k; } if(!tuzat(w,a,b)) break; }
 W.a=.42; return e+f*W.a*W.a; }
void main(){ oqi(); vec4 a,b,ra,rb; chekka(a,b); uvec4 q0,q1,Q0,Q1; uint p0,p1,S0,S1,n[16],M[16]; float w[16],bs=1e30; for(int t=0;t<3;t++){ kv(a,q0,p0,ra); kv(b,q1,p1,rb); float s=bah(ra,rb,n,w); if(s<bs){ bs=s; Q0=q0; Q1=q1; S0=p0; S1=p1; M=n; } if(s<1.||!tuzat(w,a,b)) break; }
 if(bs>24.){ uint h[16]; if(besh(q0,q1,n,h)<bs){ if(n[0]>1u){ uvec3 z=q0.rgb; q0.rgb=q1.rgb; q1.rgb=z; for(int i=0;i<16;i++) n[i]=3u-n[i]; } if(h[0]>1u){ uint z=q0.a; q0.a=q1.a; q1.a=z; for(int i=0;i<16;i++) h[i]=3u-h[i]; } L[0]=32u; L[1]=L[2]=L[3]=0u; for(int c=0;c<3;c++){ yoz(q0[c],8+14*c,7); yoz(q1[c],15+14*c,7); } yoz(q0.a,50,8); yoz(q1.a,58,8); yoz(n[0],66,1); yoz(h[0],97,1); for(int i=1;i<16;i++){ yoz(n[i],65+2*i,2); yoz(h[i],96+2*i,2); } o=uvec4(L[0],L[1],L[2],L[3]); return; } }
 if(M[0]>7u){ uvec4 z=Q0; Q0=Q1; Q1=z; uint y=S0; S0=S1; S1=y; for(int i=0;i<16;i++) M[i]=15u-M[i]; }
 o.x=64u|Q0.r<<7|Q1.r<<14|Q0.g<<21|(Q1.g&15u)<<28; o.y=Q1.g>>4|Q0.b<<3|Q1.b<<10|Q0.a<<17|Q1.a<<24|S0<<31; o.z=S1|M[0]<<1; for(int i=1;i<8;i++) o.z|=M[i]<<(4*i); o.w=0u; for(int i=0;i<8;i++) o.w|=M[8+i]<<(4*i); }`;
const BC5 = BOSH + `
uvec2 bir(float v[16]){ float a=0.,b=255.; for(int i=0;i<16;i++){ a=max(a,v[i]); b=min(b,v[i]); } uvec2 r=uvec2(0u); float A=a,B=b,e0=1e30; for(int t=0;t<2;t++){ A=floor(A+.5); B=floor(B+.5); if(A<=B){ if(t==0) return uvec2(uint(A)|uint(A)<<8,0u); break; } float s=0.,x=0.,y=0.,z=0.,X=0.,Y=0.; uint q[16]; for(int i=0;i<16;i++){ float k=floor(clamp((v[i]-B)/(A-B),0.,1.)*7.+.5),w=k/7.,d=mix(B,A,w)-v[i]; s+=d*d; q[i]=k>6.5?0u:k<.5?1u:8u-uint(k); x+=w*w; y+=w*(1.-w); z+=(1.-w)*(1.-w); X+=v[i]*w; Y+=v[i]*(1.-w); }
  if(s<e0){ e0=s; r=uvec2(uint(A)|uint(B)<<8,0u); for(int i=0;i<16;i++){ int h=16+3*i; if(h<32) r.x|=q[i]<<h; if(h==31) r.y|=q[i]>>1; if(h>=32) r.y|=q[i]<<(h-32); } } float D=x*z-y*y; if(s<2.||D<.01) break; A=clamp((X*z-Y*y)/D,0.,255.); B=clamp((Y*x-X*y)/D,0.,255.); } return r; }
void main(){ float a[16],b[16]; for(int i=0;i<16;i++){ vec2 q=texelFetch(uN,joy(i),uK.x).rg*255.; a[i]=q.x; b[i]=q.y; } o=uvec4(bir(a),bir(b)); }`;
// ASTC 4x4, RGBA, og'irlik 3 bit (0x53), chekka ranglar 192 darajali: 8 qiymat = 48 bit + ikkita trit bloki (8 + 5 bit)
const ASTC = BOSH + RANG + `uniform usampler2D uQ; // 0-qator: 8 bitli qiymat -> trit<<6|bit, tiklangan qiymat; 1-qator: besh trit -> 8 bitli kod
uint L[4]; void yoz(uint v,int h,int n){ int j=h>>5,s=h&31; L[j]|=v<<s; if(s+n>32) L[j+1]|=v>>(32-s); }
void kv(vec4 e,out uvec4 q,out vec4 r){ for(int c=0;c<4;c++){ uvec4 z=texelFetch(uQ,ivec2(int(e[c]+.5),0),0); q[c]=z.r; r[c]=float(z.g); } }
const float J[8]=float[8](0.,9.,18.,27.,37.,46.,55.,64.);
float bah(vec4 a,vec4 b,out uint n[16],out float w[16]){ vec4 d=(b-a)*W; float K=dot(d,d),s=0.; for(int i=0;i<16;i++){ float t=K>0.?clamp(dot((P[i]-a)*W,d)/K,0.,1.):0.; int k=int(t*7.+.5); n[i]=uint(k); w[i]=J[k]/64.; vec4 z=(mix(a,b,w[i])-P[i])*W; s+=dot(z,z); } return s; }
void main(){ oqi(); vec4 a,b,ra,rb,Ra,Rb; chekka(a,b); uvec4 q0,q1,Q0,Q1; uint n[16],M[16]; float w[16],bs=1e30; for(int t=0;t<3;t++){ kv(a,q0,ra); kv(b,q1,rb); float s=bah(ra,rb,n,w); if(s<bs){ bs=s; Q0=q0; Q1=q1; Ra=ra; Rb=rb; M=n; } if(s<1.||!tuzat(w,a,b)) break; }
 if(Rb.r+Rb.g+Rb.b<Ra.r+Ra.g+Ra.b){ uvec4 z=Q0; Q0=Q1; Q1=z; for(int i=0;i<16;i++) M[i]=7u-M[i]; }
 for(int i=0;i<4;i++) L[i]=0u; yoz(83u|12u<<13,0,17); uint v[8]; for(int c=0;c<4;c++){ v[c*2]=Q0[c]; v[c*2+1]=Q1[c]; }
 int h=17; for(int k=0;k<8;k+=5){ uint i=0u,f=1u; for(int j=0;j<5&&k+j<8;j++){ i+=(v[k+j]>>6)*f; f*=3u; } uint T=texelFetch(uQ,ivec2(int(i),1),0).r; yoz(v[k]&63u,h,6); yoz(T&3u,h+6,2); yoz(v[k+1]&63u,h+8,6); yoz(T>>2&3u,h+14,2); yoz(v[k+2]&63u,h+16,6); yoz(T>>4&1u,h+22,1); if(k==0){ yoz(v[3]&63u,h+23,6); yoz(T>>5&3u,h+29,2); yoz(v[4]&63u,h+31,6); yoz(T>>7&1u,h+37,1); } h+=38; }
 for(int i=0;i<16;i++) for(int j=0;j<3;j++) if((M[i]>>j&1u)!=0u){ int q=127-3*i-j; L[q>>5]|=1u<<(q&31); } o=uvec4(L[0],L[1],L[2],L[3]); }`;
const EAC = BOSH + `
const int E[64]=int[64](3,6,9,15,3,7,10,13,2,5,8,13,2,4,6,13,3,6,8,12,3,7,9,11,4,7,8,11,3,5,8,11,2,6,8,10,2,5,8,10,2,4,8,10,2,5,7,10,3,4,7,10,1,2,3,10,4,6,8,9,3,5,7,9);
const int F[64]=int[64](2,5,8,14,2,6,9,12,1,4,7,12,1,3,5,12,2,5,7,11,2,6,8,10,3,6,7,10,2,4,7,10,1,5,7,9,1,4,7,9,1,3,7,9,1,4,6,9,2,3,6,9,0,1,2,9,3,5,7,8,2,4,6,8);
uint alm(uint v){ return v<<24|(v&0xff00u)<<8|(v>>8&0xff00u)|v>>24; }
uvec2 bir(float v[16]){ float a=0.,b=255.; for(int i=0;i<16;i++){ a=max(a,v[i]); b=min(b,v[i]); } float e0=1e30; uvec2 r=uvec2(0u); for(int t=0;t<16;t++){ float hi=float(F[t*4+3]),lo=-float(E[t*4+3]),m=max(1.,ceil((a-b)/(hi-lo)-.15)); if(m>15.) continue; float B=clamp(floor((a+b)*.5-(hi+lo)*.5*m+.5),0.,255.),s=0.; uint H=uint(B)<<24|uint(m)<<20|uint(t)<<16,G=0u;
  for(int i=0;i<16;i++){ float d=v[i]-B-.5,bs=1e9; uint k=0u; for(int j=0;j<8;j++){ float z=float(j<4?-E[t*4+j]:F[t*4+j-4])*m-d,y=z*z; if(y<bs){ bs=y; k=uint(j); } } s+=bs; int c=(i&3)*4+(i>>2),h=45-3*c; if(h>=32) H|=k<<(h-32); else { G|=k<<h; if(h>29) H|=k>>(32-h); } } if(s<e0){ e0=s; r=uvec2(alm(H),alm(G)); } } return r; }
void main(){ float a[16],b[16]; for(int i=0;i<16;i++){ vec2 q=texelFetch(uN,joy(i),uK.x).rg*255.875; a[i]=q.x; b[i]=q.y; } o=uvec4(bir(a),bir(b)); }`;
// siqilgan va asl rasm farqi (har qatlamda bir nechta joy, ikki xil kichraytirishda)
const FARQ = `#version 300 es
precision highp float; precision highp sampler2DArray; uniform sampler2DArray uA,uN,uC,uD; uniform vec2 uK; layout(location=0) out vec4 o;
void main(){ ivec2 p=ivec2(gl_FragCoord.xy); float l=p.x<32?0.:2.; vec3 q=vec3(fract(vec2(p.x&31,p.x&31)*vec2(.618034,.381966)+vec2(float(p.y)*.137,float(p.y)*.291)),float(p.y)); vec4 a=vec4(textureLod(uA,q,l).rgb,textureLod(uN,q,l).b),b=textureLod(uC,q,l); vec2 n=textureLod(uN,q,l).rg,m=textureLod(uD,q,l).rg; vec4 d=abs(a-b); vec2 e=abs(n-m); o=vec4(max(d.r,max(d.g,d.b)),d.a,max(e.x,e.y),1.); }`;
// ASTC jadvallari: 192 darajali qiymatlar va trit kodi (spetsifikatsiyadagi yechish tartibining teskarisi)
function jadval() {
  const J = new Uint32Array(256 * 2 * 4), un = (t, b) => { const A = b & 1 ? 511 : 0, f = b >> 1 & 31, B = f << 4 | f >> 4; let T = t * 5 + B; T ^= A; return A & 128 | T >> 2; };
  for (let v = 0; v < 256; v++) { let e = 1e9; for (let t = 0; t < 3; t++) for (let b = 0; b < 64; b++) { const u = un(t, b), d = Math.abs(u - v); if (d < e) { e = d; J[v * 4] = t << 6 | b; J[v * 4 + 1] = u; } } }
  for (let T = 255; T >= 0; T--) { const b = i => T >> i & 1; let C, t3, t4; if ((T >> 2 & 7) === 7) { C = (T >> 5 & 7) << 2 | T & 3; t4 = t3 = 2; } else { C = T & 31; if ((T >> 5 & 3) === 3) { t4 = 2; t3 = b(7); } else { t4 = b(7); t3 = T >> 5 & 3; } } const c = i => C >> i & 1; let t0, t1, t2; if ((C & 3) === 3) { t2 = 2; t1 = c(4); t0 = c(3) << 1 | c(2) & (1 - c(3)); } else if ((C >> 2 & 3) === 3) { t2 = 2; t1 = 2; t0 = C & 3; } else { t2 = c(4); t1 = C >> 2 & 3; t0 = c(1) << 1 | c(0) & (1 - c(1)); } J[(256 + t0 + 3 * t1 + 9 * t2 + 27 * t3 + 81 * t4) * 4] = T; }
  return J;
}
let S = null;
function tayyor() {
  if (S) return S; const gl = R.getContext(), x = n => gl.getExtension(n); let c = null;
  const b7 = x('EXT_texture_compression_bptc'), b5 = x('EXT_texture_compression_rgtc'), as = b7 && b5 ? null : x('WEBGL_compressed_texture_astc'), et = as && x('WEBGL_compressed_texture_etc');
  if (b7 && b5) c = { nom: 'bc7', fa: b7.COMPRESSED_RGBA_BPTC_UNORM_EXT, fn: b5.COMPRESSED_RED_GREEN_RGTC2_EXT, a: BC7, n: BC5 }; else if (as && et) c = { nom: 'astc', fa: as.COMPRESSED_RGBA_ASTC_4x4_KHR, fn: et.COMPRESSED_RG11_EAC, a: ASTC, n: EAC };
  if (c) { const pr = fs => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); gl.deleteShader(h); } gl.linkProgram(p); return p; }; c.pa = pr(c.a); c.pn = pr(c.n); c.pf = pr(FARQ); }
  return S = c ?? { nom: '' };
}
export function siqTayyor() { try { tayyor(); } catch { S = { nom: '' }; } } // shaderlar oldindan yig'ila boshlaydi
// A, N — ikkita GLArray (rang va normal). true bo'lsa ikkalasi ham siqilgan rasmga almashgan, balandlik A.a ga ko'chgan
export async function siq(A, N, nap, sinov) {
  const gl = R.getContext(), c = tayyor(); if (!c.nom || A.s !== N.s || A.n !== N.n) return false; const { s, n } = A, V = [], del = [];
  try {
    for (const p of [c.pa, c.pn, c.pf]) if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { console.warn(gl.getProgramInfoLog(p)); throw new Error('siqish shaderi'); }
    while (gl.getError()) { } const fb = gl.createFramebuffer(), pb = gl.createBuffer(), va = gl.createVertexArray(); del.push(() => { gl.deleteFramebuffer(fb); gl.deleteBuffer(pb); gl.deleteVertexArray(va); });
    if (c.nom === 'astc' && !c.q) { c.q = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, c.q); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32UI, 256, 2); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 256, 2, gl.RGBA_INTEGER, gl.UNSIGNED_INT, jadval()); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); }
    const H = Math.min(4096, caps.maxTex), qol = (p, u) => { gl.useProgram(p); [A.t, N.t, ...(u ?? [])].forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); }); ['uA', 'uN', 'uC', 'uD'].forEach((k, i) => gl.uniform1i(gl.getUniformLocation(p, k), i)); if (c.q && !u) { gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, c.q); gl.uniform1i(gl.getUniformLocation(p, 'uQ'), 4); } gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.CULL_FACE); gl.colorMask(true, true, true, true); gl.bindVertexArray(va); };
    for (const [p, f] of [[c.pa, c.fa], [c.pn, c.fn]]) {
      const t = gl.createTexture(); V.push(t); gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, A.lv, f, s, s, n); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.REPEAT]]) gl.texParameteri(gl.TEXTURE_2D_ARRAY, k, v); const e = gl.getExtension('EXT_texture_filter_anisotropic'); if (e && A.an > 1) gl.texParameterf(gl.TEXTURE_2D_ARRAY, e.TEXTURE_MAX_ANISOTROPY_EXT, A.an); if (gl.getError()) throw new Error('format');
      for (let l = 0; l < A.lv; l++) {
        const q = s >> l, b = Math.max(1, q >> 2), k = Math.min(n, Math.floor(H / b)), rb = gl.createTexture(); gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, rb); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32UI, b, b * k);
        for (let i = 0; i < n; i += k) {
          const m = Math.min(k, n - i), z = b * b * m * 16; gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, rb, 0); gl.viewport(0, 0, b, b * m); qol(p); gl.uniform4i(gl.getUniformLocation(p, 'uK'), l, i, b, q); gl.drawArrays(gl.TRIANGLES, 0, 3);
          gl.bindBuffer(gl.PIXEL_PACK_BUFFER, pb); gl.bufferData(gl.PIXEL_PACK_BUFFER, z, gl.STREAM_COPY); gl.pixelStorei(gl.PACK_ALIGNMENT, 4); gl.pixelStorei(gl.PACK_ROW_LENGTH, 0); gl.pixelStorei(gl.PACK_SKIP_PIXELS, 0); gl.pixelStorei(gl.PACK_SKIP_ROWS, 0); gl.readPixels(0, 0, b, b * m, gl.RGBA_INTEGER, gl.UNSIGNED_INT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);
          gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); for (const y of [gl.UNPACK_ROW_LENGTH, gl.UNPACK_SKIP_PIXELS, gl.UNPACK_SKIP_ROWS, gl.UNPACK_SKIP_IMAGES, gl.UNPACK_IMAGE_HEIGHT]) gl.pixelStorei(y, 0); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, pb); gl.compressedTexSubImage3D(gl.TEXTURE_2D_ARRAY, l, 0, 0, i, q, q, m, f, z, 0); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null);
          if (l < 2) { gl.flush(); R.state.reset(); await nap?.(); }
        }
        gl.deleteTexture(rb);
      }
    }
    // tekshiruv: aslidan uzoqlashgan bo'lsa siqilgani olinmaydi
    if (gl.getError()) throw new Error('siqish'); const ft = gl.createTexture(); del.push(() => gl.deleteTexture(ft)); gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, ft); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, 64, n); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, ft, 0); gl.viewport(0, 0, 64, n); qol(c.pf, V); gl.drawArrays(gl.TRIANGLES, 0, 3); const px = new Uint8Array(64 * n * 4); gl.readPixels(0, 0, 64, n, gl.RGBA, gl.UNSIGNED_BYTE, px); const o = [0, 0, 0]; let mx = 0; for (let y = 0; y < n; y++) { let r = 0; for (let x = 0; x < 64; x++) for (let k = 0; k < 3; k++) { const v = px[(y * 64 + x) * 4 + k]; o[k] += v / (64 * n); if (k !== 1) r += v / 128; } mx = Math.max(mx, r); }
    A.farq = [...o.map(v => +v.toFixed(2)), +mx.toFixed(2)]; if (gl.getError() || o[0] > 7 || o[1] > 18 || o[2] > 6 || mx > 14) throw new Error('farq ' + A.farq);
    if (sinov) { A.siq = V[0]; N.siq = V[1]; return c.nom; } [A, N].forEach((q, i) => { gl.deleteTexture(q.t); q.t = V[i]; R.properties.get(q.tex).__webglTexture = V[i]; }); return c.nom;
  } catch (e) { console.warn('rasm siqilmadi:', e.message); for (const t of V) gl.deleteTexture(t); return false; } finally { for (const f of del) f(); gl.bindVertexArray(null); gl.bindFramebuffer(gl.FRAMEBUFFER, null); R.state.reset(); }
}
