// KARVON — shader kutubxonasi (WebGL2 / GLSL ES 3.00)
export const HEAD = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp samplerCube; precision highp sampler2DArray; precision highp sampler3D; precision highp sampler2DShadow; precision highp sampler2DArrayShadow;
#define PI 3.14159265359
#define sat(x) clamp(x,0.,1.)
float hash12(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 hash22(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
vec4 hash42(vec2 p){ vec4 q=fract(vec4(p.xyxy)*vec4(.1031,.1030,.0973,.1099)); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
float vnoise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),f.x),f.y); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float lum(vec3 c){ return dot(c,vec3(.2126,.7152,.0722)); }
mat2 rot2(float a){ float c=cos(a),s=sin(a); return mat2(c,s,-s,c); }
`;

// ---- kamera/kadr uniformlari ----
export const FRAME = /* glsl */`
uniform vec3 uCam; uniform float uTime; uniform vec2 uMb; uniform vec4 uRes,uFoc; uniform float uFrame;
uniform vec3 uSunDir, uLDir, uLCol; uniform float uNight; uniform float uWet; uniform float uRain;
`;

// ---- atmosfera: LUT namunasi + havo perspektivasi ----
export const ATMOS = /* glsl */`
uniform sampler2D uSkyLUT; uniform samplerCube uSkyCube; uniform vec4 uFog; uniform vec3 uFogTint; uniform vec3 uAirSun; uniform float uSkyMul;
vec2 skyUV(vec3 d){ float el=asin(clamp(d.y,-1.,1.)); float v=.5+.5*sign(el)*sqrt(abs(el)/(PI*.5)); float a=atan(d.x,-d.z)-atan(uSunDir.x,-uSunDir.z); return vec2(fract(a/(2.*PI)+.5),v); }
vec3 skyLUT(vec3 d){ return textureLod(uSkyLUT,skyUV(d),0.).rgb*uSkyMul; }
float hg(float c,float g){ float g2=g*g; return (1.-g2)/(4.*PI*pow(max(1.+g2-2.*g*c,1e-4),1.5)); }
// uFog: x zichlik (tuman), y balandlik so'nishi, z pastki sath, w havo ko'paytmasi
vec3 fogTrans(vec3 a,vec3 b,float d){
  vec3 ray=vec3(5.8e-6,13.5e-6,33.1e-6)*2.1*uFog.w; float mie=9.e-6*uFog.w;
  float dy=b.y-a.y; float k=uFog.y; float ha=exp(-max(a.y-uFog.z,-40.)*k), hb=exp(-max(b.y-uFog.z,-40.)*k);
  float avg=abs(dy)>.5?abs((ha-hb)/(dy*k)):ha; avg=min(avg,1.6);
  return exp(-(ray+mie+vec3(uFog.x*avg))*d);
}
vec3 applyAir(vec3 c,vec3 P,vec3 V,float d){ // V: kameradan nuqtaga
  vec3 T=fogTrans(uCam,P,d); vec3 h=normalize(vec3(V.x,max(V.y,.0)*.6+.035,V.z)); vec3 S=skyLUT(h);
  float cs=dot(V,uSunDir); S+=uAirSun*hg(cs,.72)*.35;
  float fogA=1.-exp(-uFog.x*d*.6); S=mix(S,S*uFogTint*1.0+lum(S)*uFogTint*.25,sat(fogA));
  return c*T+S*(1.-T);
}
`;

// ---- soyalar: kaskad + relyef soyasi + bulut soyasi ----
export const SHADOW = /* glsl */`
uniform sampler2DArrayShadow uShTex; uniform mat4 uSM[4]; uniform vec4 uSplit; uniform vec4 uShP; // x: texel, y: kuch, z: yumshoqlik
uniform sampler2D uTerrSh; uniform sampler2D uWeather; uniform vec4 uCloudP; // x coverage, y ofsX, z ofsZ, w kuch
float cloudShadow(vec3 P){
  vec2 q=P.xz+uLDir.xz/max(uLDir.y,.12)*1900.; float c=textureLod(uWeather,(q+uCloudP.yz)/19000.,0.).r*.62+textureLod(uWeather,(q+uCloudP.yz)/5300.+.37,1.).g*.38;
  float s=smoothstep(1.-uCloudP.x-.04,1.-uCloudP.x+.17,c); return 1.-s*uCloudP.w;
}
float terrShadow(vec3 P){ vec2 uv=P.xz/8192.+.5; if(any(greaterThan(abs(uv-.5),vec2(.499)))) return 1.; float h=textureLod(uTerrSh,uv,0.).r; return sat((P.y+3.-h)/9.); }
float csmTap(vec3 q,float c,float phi,float r){
  float s=0.; 
  for(int i=0;i<SH_TAPS;i++){ float a=float(i)*2.39996+phi; vec2 o=vec2(cos(a),sin(a))*sqrt((float(i)+.5)/float(SH_TAPS))*r; s+=texture(uShTex,vec4(q.xy+o,c,q.z)); }
  return s/float(SH_TAPS);
}
float csm(vec3 P,vec3 N,float vd,vec2 frag){
  if(vd>uSplit.w) return 1.; int c=vd<uSplit.x?0:vd<uSplit.y?1:vd<uSplit.z?2:3;
  float j=ign(frag+mod(uFrame,8.)*5.588238); 
  float f=c==0?uSplit.x:c==1?uSplit.y:c==2?uSplit.z:uSplit.w; if(c<3&&vd>f*(.88+.12*j)) c++;
  float ts=uShP.w*(c==0?1.:c==1?3.4:c==2?11.:38.); vec3 q3=P+N*ts*(1.3+1.5*sat(1.-dot(N,uLDir)));
  vec4 q=uSM[c]*vec4(q3,1.);
  float s=csmTap(q.xyz,float(c),j*6.2832,uShP.x*(c==0?2.6:c==1?1.9:1.4)*uShP.z);
  return mix(s,1.,c==3?smoothstep(uSplit.w*.8,uSplit.w,vd):0.);
}
float sunShadow(vec3 P,vec3 N,float vd,vec2 frag){ float t=terrShadow(P)*cloudShadow(P); if(t<.004) return 0.; return t*csm(P,N,vd,frag); }
`;

// ---- yorug'lik ----
export const LIGHT = /* glsl */`
uniform sampler2D uLamp; uniform vec4 uHeadP[4]; uniform vec4 uHeadD[4]; uniform vec3 uHeadC; uniform float uAOon; uniform sampler2D uPrevAO; uniform mat4 uPrevVP;
struct Surf{ vec3 alb; vec3 N; float rough; float metal; float ao; vec3 emi; float trans; float spec; };
float D_GGX(float nh,float a){ float a2=a*a; float d=nh*nh*(a2-1.)+1.; return a2/(PI*d*d+1e-7); }
float V_Sm(float nv,float nl,float a){ float a2=a*a; return .5/(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2)+1e-5); }
vec3 F_S(vec3 f0,float vh){ float f=pow(1.-vh,5.); return f+f0*(1.-f); }
vec3 envBRDF(vec3 f0,float r,float nv){ vec4 c0=vec4(-1.,-.0275,-.572,.022),c1=vec4(1.,.0425,1.04,-.04); vec4 q=r*c0+c1; float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y; vec2 AB=vec2(-1.04,1.04)*a+q.zw; return f0*AB.x+AB.y; }
vec3 brdf(Surf s,vec3 V,vec3 L,float wrap){
  vec3 H=normalize(V+L); float nl=dot(s.N,L),nv=max(dot(s.N,V),.02),nh=sat(dot(s.N,H)),vh=sat(dot(V,H)); float a=max(s.rough*s.rough,.003);
  vec3 f0=mix(vec3(.04*s.spec),s.alb,s.metal); float nl1=sat(nl); vec3 F=wrap>0.?f0+(vec3(.10)-f0)*pow(1.-vh,5.):F_S(f0,vh); vec3 sp=F*D_GGX(nh,a)*V_Sm(nv,max(nl1,.001),a);
  float dw=sat((nl+wrap)/((1.+wrap)*(1.+wrap))); vec3 df=s.alb*(1.-s.metal)/PI; vec3 r=(df*(1.-F)*(wrap>0.?dw:nl1)+sp*nl1);
  if(s.trans>0.){ float t=pow(sat(dot(-V,L)),3.)*.9+.28; r+=s.alb*vec3(1.05,1.12,.55)*s.trans*t*sat(.35-nl*.65)/PI; }
  return r;
}
vec3 skyIrr(vec3 N){ return (textureLod(uSkyCube,N,5.).rgb*.55+textureLod(uSkyCube,normalize(N+vec3(0.,.35,0.)),6.).rgb*.45)*(1.+uNight*uNight*1.5); } // tunda relyef butunlay qorayib ketmasin
vec3 lampLight(vec3 P,vec3 N){ if(uNight<.02) return vec3(0.); vec2 uv=P.xz/8192.+.5; vec4 l=texture(uLamp,uv); float h=P.y-l.a*450.; h=h>0.?h:max(0.,-h-13.); return l.rgb*l.rgb*uNight*22.*(.35+.65*sat(N.y*.7+.3))/(1.+h*h*.022); }
vec3 heads(Surf s,vec3 P,vec3 V){
  vec3 c=vec3(0.); if(uNight<.02&&uFog.x<.0012) return c;
  for(int i=0;i<4;i++){ if(uHeadP[i].w<=0.) continue; vec3 L=uHeadP[i].xyz-P; float d2=dot(L,L); float d=sqrt(d2); if(d>130.) continue; L/=d;
    vec3 D=uHeadD[i].xyz; float cs=dot(-L,D); vec3 rt=normalize(cross(D,vec3(0.,1.,0.))); vec3 up=cross(rt,D); vec2 q=vec2(dot(-L,rt),dot(-L,up))/max(cs,.01);
    float hot=exp(-dot(q*vec2(3.2,7.),q*vec2(3.2,7.))); float sp=exp(-dot(q*vec2(1.25,4.2),q*vec2(1.25,4.2))); float cut=smoothstep(.085,.015,q.y); float I=(hot*2.6+sp*.75)*mix(.1,1.,cut)*step(.0,cs);
    I*=mix(1.,clamp(d2/600.,.03,1.),smoothstep(.12,.5,dot(s.N,L))*(1.-min(s.trans,1.))); // yaqin mashina orqasi va devor oqarib ketmasin
    c+=brdf(s,V,L,0.)*uHeadC*uHeadP[i].w*I/(1.+d2*.0042)*smoothstep(130.,60.,d); }
  return c;
}
float screenAO(vec3 P){ if(uAOon<.5) return 1.; vec4 q=uPrevVP*vec4(P,1.); vec3 n=q.xyz/q.w; if(q.w<0.||any(greaterThan(abs(n.xy),vec2(.995)))) return 1.; vec2 a=textureLod(uPrevAO,n.xy*.5+.5,0.).rg; return mix(1.,a.r,step(abs(a.g-q.w),.35+q.w*.04)); }
float gSh=1.; vec3 gOf=vec3(0.); // daraxt tojining o'z soyasi va soya xaritasida qidirish nuqtasining quyosh tomonga siljishi
vec3 shade(Surf s,vec3 P,vec3 V,float vd,vec2 frag,float wrap){
  float sh=gSh*sunShadow(P+gOf,s.N,vd,frag); float ao=min(s.ao,1.)*screenAO(P); vec3 c=brdf(s,V,uLDir,wrap)*uLCol*sh;
  vec3 f0=mix(vec3(.04*s.spec),s.alb,s.metal); float nv=max(dot(s.N,V),s.trans>0.?.55:.02); vec3 R=reflect(-V,s.N); /* barglar har tomonga qaragan: toj chetida osmon aksi oqarib ketmaydi */
  vec3 irr=skyIrr(s.N),irb=s.trans>0.?skyIrr(-s.N):vec3(0.); if(abs(s.trans-.55)<.02){ irr=mix(irr,vec3(dot(irr,vec3(.2126,.7152,.0722)))*vec3(1.03,1.,.95),.72); irb=mix(irb,vec3(dot(irb,vec3(.2126,.7152,.0722)))*vec3(1.03,1.,.95),.72); } /* gul ichida yorug'lik ko'p marta sochiladi: soyasi ko'karib ketmaydi */ vec3 ll=lampLight(P,s.N)*(1.-.62*min(s.trans,1.)); vec3 kd=s.alb*(1.-s.metal); vec3 mao=max(vec3(ao),((ao*(2.04*kd-.33)+(-4.8*kd+.64))*ao+(2.75*kd+.69))*ao);
  c+=(kd*irr+mix(kd,vec3(dot(kd,vec3(.2126,.7152,.0722))),.18+.34*min(s.trans,1.))*ll)*mao; if(s.trans>0.) c+=kd*irb*s.trans*.35*ao;
  float so=sat(pow(nv+ao,exp2(-16.*s.rough-1.))-1.+ao); c+=textureLod(uSkyCube,R,s.rough*6.).rgb*envBRDF(f0,s.rough,nv)*so*sat(1.+R.y*2.);
  c+=heads(s,P,V); return c+s.emi;
}
`;

// ---- relyef balandligi va materiali ----
export const HEIGHT = /* glsl */`
uniform sampler2D uHt; uniform sampler2D uDet; uniform sampler2D uM3;
float hT(ivec2 i){ return texelFetch(uHt,clamp(i,ivec2(0),ivec2(2047)),0).r; }
float hBil(vec2 p){ vec2 f=(p+4096.)/4.-.5; ivec2 i=ivec2(floor(f)); f=fract(f); return mix(mix(hT(i),hT(i+ivec2(1,0)),f.x),mix(hT(i+ivec2(0,1)),hT(i+ivec2(1,1)),f.x),f.y); }
vec4 crw(float t){ float t2=t*t,t3=t2*t; return vec4(-.5*t3+t2-.5*t,1.5*t3-2.5*t2+1.,-1.5*t3+2.*t2+.5*t,.5*t3-.5*t2); }
float hCub(vec2 p){ vec2 f=(p+4096.)/4.-.5; ivec2 i=ivec2(floor(f)); f=fract(f); vec4 a=crw(f.x),b=crw(f.y); float s=0.;
  for(int y=0;y<4;y++){ vec4 r=vec4(hT(i+ivec2(-1,y-1)),hT(i+ivec2(0,y-1)),hT(i+ivec2(1,y-1)),hT(i+ivec2(2,y-1))); s+=dot(r,a)*b[y]; } return s; }
float detH(vec2 p){ return textureLod(uDet,p/96.,0.).r-.5; }
float hGround(vec2 p){ float r=textureLod(uM3,p/8192.+.5,0.).b; return hCub(p)+detH(p)*.62*smoothstep(.10,.42,r); }
`;

export const TERR = /* glsl */`
uniform sampler2D uNrm; uniform sampler2DArray uM12; uniform sampler2D uSkid; uniform vec4 uSkR; uniform sampler2DArray uTA, uTN; uniform vec3 uTM[18]; uniform float uSnow;
struct Mat{ vec3 a; float h; vec3 n; };
vec3 srgb(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
Mat lay(int l,vec2 uv,vec2 dx,vec2 dy){ Mat m; dx*=uMb.x; dy*=uMb.x; vec4 a=textureGrad(uTA,vec3(uv,float(l)),dx,dy); vec3 n=textureGrad(uTN,vec3(uv,float(l)),dx,dy).rgb; m.a=srgb(a.rgb); m.n=vec3(n.rg*2.-1.,1.);
#ifdef SIQ
 m.h=a.a;
#else
 m.h=n.b;
#endif
 return m; }
// plitka takrorlanishini yo'qotish: ikki masshtab + burilgan namuna
Mat layT(int l,vec2 p,float s,vec2 dx,vec2 dy,float mv,float far){
  vec2 u=p/s; Mat a=lay(l,u,dx/s,dy/s); mat2 r=mat2(.8,.6,-.6,.8); vec2 u2=r*p/(s*2.7)+.31; Mat b=lay(l,u2,r*dx/(s*2.7),r*dy/(s*2.7)); b.n.xy=b.n.xy*r;
  float k=mix(smoothstep(.35,.65,mv+(a.h-b.h)*.5),.72,far); a.a=mix(a.a,b.a,k); a.h=mix(a.h,b.h,k); a.n=mix(a.n,b.n,k); return a;
}
vec3 tint(vec3 a,int l,vec3 c,float k){ return mix(a,a/max(uTM[l],vec3(.01))*c,k); }
vec3 grassCol(vec2 p,float lush,float mv){ vec3 dry=vec3(.27,.205,.092),mid=vec3(.135,.158,.045),wet=vec3(.062,.115,.024); vec3 c=lush<.5?mix(dry,mid,sat(lush*2.)):mix(mid,wet,sat(lush*2.-1.)); return c*(.78+.44*mv); }
// dala uchastkalari
vec4 field(vec2 p){ // rgb: rang, a: qator kuchi
  vec2 g=rot2(.21)*p; vec2 sz=vec2(210.,128.); vec2 c=floor(g/sz); vec2 f=fract(g/sz); g.y+=0.; float t=hash12(c+3.); vec2 e=min(f,1.-f)*sz; float ed=min(e.x,e.y);
  float row=(hash12(c+9.)>.5)?g.x:g.y; float w=.5+.5*sin(row*(6.2832/1.05)); vec3 col; float k=1.;
  if(t<.30) col=mix(vec3(.115,.070,.036),vec3(.075,.135,.03),smoothstep(.25,.6,w)); // paxta
  else if(t<.52) { col=vec3(.42,.29,.095)*(.86+.2*w); k=.4; }                        // bug'doy
  else if(t<.68) col=mix(vec3(.12,.075,.04),vec3(.17,.105,.055),w);                  // haydalgan yer
  else if(t<.80) col=mix(vec3(.08,.12,.03),vec3(.42,.27,.02),smoothstep(.35,.7,w));  // kungaboqar
  else col=mix(vec3(.10,.085,.035),vec3(.10,.17,.035),smoothstep(.2,.6,w));          // beda
  col=mix(vec3(.16,.13,.065),col,smoothstep(1.2,2.6,ed)); return vec4(col,k*smoothstep(1.2,2.6,ed)); }
Surf terrainSurf(vec3 P,float dist,out float lushO){ vec3 dX=dFdx(P),dY=dFdy(P);
  vec2 uv=P.xz/8192.+.5; vec2 dx=dX.xz,dy=dY.xz; vec3 m1=texture(uM12,vec3(uv,0.)).rgb,m2=texture(uM12,vec3(uv,1.)).rgb,m3=texture(uM3,uv).rgb;
  vec2 gr=texture(uNrm,uv).rg; vec2 dg=(texture(uDet,P.xz/96.).ba-.5)*.9*.62*smoothstep(.10,.42,m3.b)*smoothstep(900.,200.,dist); vec3 N=normalize(vec3(-gr.x-dg.x,1.,-gr.y-dg.y)); float slope=1.-N.y;
  float mv=textureLod(uDet,P.xz/610.,0.).g; float mv2=textureLod(uDet,P.xz/143.,0.).g; float far=smoothstep(18.,130.,dist);
  float lush=m1.r,forest=m1.g,fldm=m1.b,sand=m2.r,salt=m2.g,can=m2.b; lush=sat(lush+(mv2-.5)*.35); lushO=lush;
  float rockW=smoothstep(.16,.34,slope+(mv2-.5)*.10)*(1.-sand*.9); float cliff=rockW*can; rockW*=1.-can;
  float snowW=smoothstep(330.,430.,P.y+(mv-.5)*120.+(mv2-.5)*50.)*smoothstep(.46,.25,slope); snowW=max(snowW,uSnow*smoothstep(.4,.2,slope));
  float scree=smoothstep(.10,.2,slope)*(1.-rockW)*(1.-sand)*(1.-can)*.7+smoothstep(.55,.8,m3.g)*.4*(1.-sand)*(1.-salt);
  float grs=(1.-sand)*(1.-salt)*(1.-can*.85); float gw=grs*smoothstep(.22,.5,lush),dw=grs*(1.-smoothstep(.22,.5,lush)); 
  float ww[8]; int id[8]; ww[0]=gw*(1.-forest*.7); id[0]=0; ww[1]=dw; id[1]=1; ww[2]=forest*.9+0.; id[2]=2; ww[3]=sand; id[3]=6; ww[4]=salt*1.2; id[4]=7; ww[5]=scree; id[5]=4; ww[6]=can*(1.-cliff)*.8; id[6]=9; ww[7]=smoothstep(.09,.02,m3.b)*.0; id[7]=10;
  float rk=max(rockW,cliff); for(int i=0;i<8;i++) ww[i]*=(1.-rk);
  vec3 A=vec3(0.); vec3 n=vec3(0.); float hs=0.,W=0.; 
  float mx=0.; for(int i=0;i<8;i++) mx=max(mx,ww[i]);
  for(int i=0;i<8;i++){ float w=ww[i]; if(w<.06||w<mx*.14) continue; int l=id[i]; float sc=l==6?5.5:l==7?6.:l==0?3.2:l==2?3.6:4.4; Mat m=layT(l,P.xz,sc,dx,dy,mv2,far);
    if(l==0) m.a=tint(m.a,0,grassCol(P.xz,max(lush,.4),mv),.82); else if(l==1) m.a=tint(m.a,1,grassCol(P.xz,lush*.7,mv)*1.08,.72);
    else if(l==6) m.a=tint(m.a,6,mix(vec3(.50,.315,.165),vec3(.60,.43,.26),mv),.9); else if(l==7) m.a=tint(m.a,7,vec3(.62,.565,.49),.75); else if(l==9) m.a=tint(m.a,9,vec3(.40,.20,.105),.7);
    else if(l==2) m.a=m.a*2.1+vec3(.01,.012,.0); else if(l==4) m.a=tint(m.a,4,mix(vec3(.2,.175,.14),vec3(.27,.22,.16),mv),.6);
    float b=pow(w,1.5)*(.25+m.h); b=b*b; A+=m.a*b; n+=m.n*b; hs+=m.h*b; W+=b; }
  if(W>0.){ A/=W; n/=W; hs/=W; } 
  // lolazorlar uzoqdan qizg'ish ko'rinadi (yaqinda gullar mesh bilan chiziladi)
  if(lush>.3&&forest<.9&&rk<.9){ float pf=smoothstep(.60,.74,textureLod(uDet,P.xz/187.+.4,0.).g*.6+textureLod(uDet,P.xz/23.,0.).r*.4)*smoothstep(.3,.5,lush)*(1.-forest*.75)*(1.-smoothstep(.35,.65,fldm))*(1.-rk)*smoothstep(.28,.16,slope)*(1.-uSnow)*smoothstep(.10,.16,m3.b); if(pf>.01) A=mix(A,vec3(.40,.050,.024),pf*(.05+.33*smoothstep(35.,150.,dist))*smoothstep(.30,.62,textureLod(uDet,P.xz/4.3,0.).r)); }
  vec3 T=N; vec3 nn=normalize(vec3(N.x+n.x*.8,N.y,N.z-n.y*.8));
  if(rk>.01){ // uch tomonlama qoya
    vec3 bw=pow(abs(N),vec3(3.)); bw/=bw.x+bw.y+bw.z; float s1=can>.5?17.:11.; int l=can>.5?8:3; vec3 ra=vec3(0.); vec3 rn=vec3(0.); float rh=0.;
    if(bw.x>.08){ Mat m=lay(l,P.zy/s1,dX.zy/s1,dY.zy/s1); Mat q=lay(l,P.zy/(s1*4.3)+.2,dX.zy/(s1*4.3),dY.zy/(s1*4.3)); m.a=mix(m.a,q.a,.5); m.n=mix(m.n,q.n,.5); ra+=m.a*bw.x; rh+=m.h*bw.x; rn+=vec3(0.,m.n.y,m.n.x)*bw.x; }
    if(bw.z>.08){ Mat m=lay(l,P.xy/s1,dX.xy/s1,dY.xy/s1); Mat q=lay(l,P.xy/(s1*4.3)+.2,dX.xy/(s1*4.3),dY.xy/(s1*4.3)); m.a=mix(m.a,q.a,.5); m.n=mix(m.n,q.n,.5); ra+=m.a*bw.z; rh+=m.h*bw.z; rn+=vec3(m.n.x,m.n.y,0.)*bw.z; }
    if(bw.y>.08){ int l2=can>.5?9:11; Mat m=lay(l2,P.xz/14.,dx/14.,dy/14.); ra+=(can>.5?tint(m.a,9,vec3(.42,.2,.1),.8):m.a)*bw.y; rh+=m.h*bw.y; rn+=vec3(m.n.x,0.,-m.n.y)*bw.y; }
    float bz=max(bw.x*step(.08,bw.x)+bw.z*step(.08,bw.z)+bw.y*step(.08,bw.y),.01); ra/=bz; rh/=bz;
    if(can>.5){ float st=sin(P.y*.42+mv*5.)*.5+.5; float s2=sin(P.y*1.37+mv2*3.)*.5+.5; ra=ra/max(uTM[8],vec3(.01))*mix(mix(vec3(.50,.20,.085),vec3(.66,.42,.24),st),vec3(.74,.60,.46),s2*s2*.5); }
    else { vec3 rc=mix(vec3(.20,.175,.15),vec3(.30,.255,.205),mv); rc=mix(rc,vec3(.13,.135,.06),smoothstep(.55,.15,slope)*lush*.6); ra=ra/max(uTM[3],vec3(.01))*rc; }
    float k=smoothstep(.0,1.,sat(rk*1.6-.3+(rh-hs)*.5)); A=mix(A,ra,k); hs=mix(hs,rh,k); nn=normalize(mix(nn,normalize(N+rn*.9),k)); }
  float rough=.93; 
  if(fldm>.02){ vec4 f=field(P.xz); float k=smoothstep(.45,.75,fldm+(hs-.5)*.2); float d=lum(A)/max(lum(grassCol(P.xz,lush,mv)),.02); A=mix(A,f.rgb*(.7+.5*sat(d*.7))*(.85+.3*mv),k); }
  if(snowW>.01){ float k=smoothstep(.25,.75,snowW+(hs-.5)*-.5*(1.-snowW)); Mat m=layT(5,P.xz,5.,dx,dy,mv2,far); A=mix(A,m.a/max(uTM[5],vec3(.01))*vec3(.80,.83,.88),k); nn=normalize(mix(nn,normalize(vec3(N.x+m.n.x*.5,N.y,N.z-m.n.y*.5)),k)); rough=mix(rough,.62,k); }
  // yo'l cheti: chang va shag'al
  float rd=smoothstep(.105,.045,m3.b+(mv2-.5)*.05)*(1.-snowW); if(rd>.01&&dist<400.){ Mat m=layT(10,P.xz,3.,dx,dy,mv2,far); vec3 c=mix(m.a*.82,m.a*vec3(1.02,.92,.80),sand); c=mix(c,lum(c)*vec3(1.16,1.,.80),.65); float k=smoothstep(.3,.8,rd+(m.h-hs)*.6); A=mix(A,c,k*.85); }
  { vec2 su=(P.xz-uSkR.xy)/uSkR.z+.5; if(dist<90.&&all(lessThan(abs(su-.5),vec2(.49)))){ float e=1./2048.; float t=textureLod(uSkid,su,0.).g; float tx=textureLod(uSkid,su+vec2(e*1.5,0.),0.).g-textureLod(uSkid,su-vec2(e*1.5,0.),0.).g,ty=textureLod(uSkid,su+vec2(0.,e*1.5),0.).g-textureLod(uSkid,su-vec2(0.,e*1.5),0.).g; if(t+abs(tx)+abs(ty)>.004){ float k=1.-snowW*.3; A*=mix(vec3(1.),mix(vec3(.62,.58,.54),vec3(.80,.74,.68),sand+salt),t*k); if(snowW>.3) A=mix(A,vec3(.42,.42,.44),t*.55); nn=normalize(nn+vec3(tx,0.,ty)*.75); } } }
  float w=uWet*(1.-snowW); A*=mix(1.,.55,w*(1.-sand*.3)); rough=mix(rough,.55,w*.8);
  Surf s; s.alb=A; s.N=nn; s.rough=rough; s.metal=0.; s.ao=(.35+.65*m3.r)*mix(1.,.62+.38*smoothstep(.0,.55,hs),1.-far*.7); s.emi=vec3(0.); s.trans=0.; s.spec=1.; return s;
}
`;

// ---- ho'l yuzada ko'cha chiroqlarining cho'zilgan aksi (eng yaqin LMN ta chiroq, yaqindan uzoqqa saralangan) ----
export const LAMPS = /* glsl */`
uniform vec4 uLP[16]; uniform vec3 uLC[16];
vec3 lampSpec(vec3 P,vec3 N,vec3 V,float r,float f0){ vec3 c=vec3(0.); float a=max(r*r,.003),nv=max(dot(N,V),.02);
  for(int i=0;i<LMN;i++){ float w=uLP[i].w; if(w<=0.) break; vec3 L=uLP[i].xyz-P; float d2=dot(L,L); L*=inversesqrt(d2); float nl=dot(N,L); if(nl<=0.) continue; vec3 H=normalize(L+V); float F=f0+(1.-f0)*pow(1.-sat(dot(V,H)),5.); c+=uLC[i]*(w*F*D_GGX(sat(dot(N,H)),a)*V_Sm(nv,nl,a)*nl/(d2+40.)); }
  return min(c*uNight*420.,vec3(60.)); }
`;

// ---- ekran fazosidagi aks (oldingi kadrdan) ----
export const SSR = /* glsl */`
uniform sampler2D uPCol,uPDep; uniform mat4 uPVPj; uniform vec4 uZnf;
float linZ(float z){ return 2.*uZnf.x*uZnf.y/(uZnf.y+uZnf.x-(z*2.-1.)*(uZnf.y-uZnf.x)); }
vec4 ssr(vec3 P,vec3 Rd,float mx,float jt){
  float t=0.,dt=mx*.006; vec3 hit=vec3(-1.); float tp=0.; const int N=SSR_N;
  for(int i=0;i<N;i++){ tp=t; t+=dt*(i==0?jt+.2:1.); dt*=1.23; vec4 q=uPVPj*vec4(P+Rd*t,1.); if(q.w<uZnf.x) break; vec2 u=q.xy/q.w*.5+.5; if(any(greaterThan(abs(u-.5),vec2(.5)))) break; float z=linZ(textureLod(uPDep,u,0.).r); float df=q.w-z; 
    if(df>0.&&df<max(dt*1.6,.25+t*.03)){ float a=tp,b=t; for(int k=0;k<5;k++){ float m=(a+b)*.5; vec4 w=uPVPj*vec4(P+Rd*m,1.); vec2 u2=w.xy/w.w*.5+.5; if(w.w>linZ(textureLod(uPDep,u2,0.).r)) b=m; else a=m; } vec4 w=uPVPj*vec4(P+Rd*b,1.); u=w.xy/w.w*.5+.5; vec2 e=smoothstep(vec2(0.),vec2(.12),u)*smoothstep(vec2(0.),vec2(.12),1.-u); hit=vec3(u,e.x*e.y*smoothstep(1.,.6,t/mx*.6)); break; } }
  if(hit.x<0.) return vec4(0.); return vec4(min(textureLod(uPCol,hit.xy,0.).rgb,vec3(80.)),hit.z);
}
`;
