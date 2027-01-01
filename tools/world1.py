# 1-bosqich: relyef (haqiqiy DEM + protsedura)
import numpy as np, math, sys, time
from scipy import ndimage as nd
from noise import fbm, ss, droplets
DEM=sys.argv[1]; OUT=sys.argv[2]
N=2048; C=4.0; HALF=N*C/2
t0=time.time()
E=np.load(DEM)
ax=(np.arange(N)+0.5)*C-HALF; X,Z=np.meshgrid(ax,ax); X=X.astype(np.float32); Z=Z.astype(np.float32)
LAKE=62.0; MPP=7.15; LX,LY=2250.,1810.; GX,GZ=300.,-1150.; VS=0.25*1.38
def dem(X,Z):
    px=LX+(X-GX)/MPP; py=LY+(Z-GZ)/MPP
    return nd.map_coordinates(E,[py,px],order=3,mode='nearest').astype(np.float32)
# katta masshtab silliqlangan (SRTM shovqinini yo'qotish)
R=dem(X,Z)
real=(R-863.0)*VS+LAKE
real=nd.gaussian_filter(real,1.6)
# ko'l niqobi
flat=np.abs(R-863.0)<1.2
lab,n=nd.label(nd.binary_opening(flat,iterations=2)); sz=nd.sum(flat,lab,range(1,n+1)); lake=np.zeros_like(flat)
for i in range(n):
    if sz[i]>8000: lake|=lab==i+1
low=(real<LAKE+3.4)&(Z<-430)&(X>-560)&(X<1700)
lab,n=nd.label(low|lake); ids=np.unique(lab[lake]); lake=np.isin(lab,ids[ids>0])
lake=nd.binary_closing(nd.binary_opening(lake,iterations=3),iterations=6)
lake=nd.gaussian_filter(lake.astype(np.float32),5)>0.5
dist_in=nd.distance_transform_edt(lake)*C; dist_out=nd.distance_transform_edt(~lake)*C
# tekislik
n1=fbm(X,Z,1/1400,4,11); n2=fbm(X,Z,1/420,4,12); n3=fbm(X,Z,1/90,4,13)
plain=50-(Z/4096)*17+n1*9+n2*3.2+n3*0.5
adir=fbm(X,Z,1/760,3,71,ridged=False); ah=ss(-0.15,0.55,adir)*24*ss(-300,150,Z)*ss(1900,1450,Z)*(1-ss(-1500,-2050,X))*(1-ss(900,1300,X)*0.8)*(1-0.85*ss(420,260,np.hypot(X+40,Z-480)))
plain=plain+ah
w=ss(-60,-900,Z+n1*420+n2*160)                                   # shimol tog'lari
w=np.maximum(w, ss(3150,3950,X+n1*500)*ss(2300,900,Z+n2*300)*0.62)  # sharqiy tizma
w=np.maximum(w, ss(-3300,-4050,X+n1*400)*ss(300,-500,Z)*0.9)
rr=real.copy(); m=rr<LAKE+1; rr[m]=LAKE+1
h=plain*(1-w)+rr*w
h=np.where(h>420,420+(h-420)*1.08,h)
# mayda relyef
rg=fbm(X,Z,1/260,6,21,ridged=True); steep=np.clip(nd.gaussian_gradient_magnitude(h,3)/C,0,1.2)
h+=w*(rg-0.35)*26*ss(0.12,0.6,steep)*ss(LAKE+15,LAKE+90,h)
# qumtepalar
def dunes(X,Z):
    wx=fbm(X,Z,1/700,3,31)*260; wz=fbm(X,Z,1/330,3,32)*70
    a=math.radians(24); u=(X*math.cos(a)+Z*math.sin(a))+wx+wz
    lam=175.; p=(u/lam)%1.0; f=np.where(p<0.72,ss(0,0.72,p),1-((p-0.72)/0.28))
    amp=np.clip(fbm(X,Z,1/520,3,33)*1.5+0.75,0.12,1.5)
    b=math.radians(38); u2=(X*math.cos(b)+Z*math.sin(b))+fbm(X,Z,1/120,3,34)*60; q=(u2/38.)%1.0; f2=np.where(q<0.7,ss(0,0.7,q),1-(q-0.7)/0.3)
    return f*amp*13.5+f2*amp*1.5
dm=ss(1750,2350,Z+n1*380)*ss(900,250,X+n2*200)
D=nd.gaussian_filter(dunes(X,Z),1.0); h+=dm*D
# kanyon platosi (Ustyurt jarlari kabi)
import json
gorge=np.array([(1500,2150),(1850,2290),(2150,2180),(2420,2420),(2700,2500),(2900,2300),(2960,2030),(2890,1770),(2960,1500)],float)
def dpoly(P,X,Z):
    d=np.full(X.shape,1e9,np.float32)
    for (a,b) in zip(P[:-1],P[1:]):
        ab=b-a; t=np.clip(((X-a[0])*ab[0]+(Z-a[1])*ab[1])/(ab@ab),0,1)
        d=np.minimum(d,np.hypot(X-a[0]-t*ab[0],Z-a[1]-t*ab[1]))
    return d
from scipy.interpolate import splprep,splev
tck,_=splprep(gorge.T,s=0,k=3); g2=np.array(splev(np.linspace(0,1,60),tck)).T
dg=dpoly(g2,X,Z)+n2*55+n3*22
pl=ss(1250,1900,X+n1*420+n2*150)*ss(1500,1950,Z+n1*260+n2*140)*ss(4300,3500,Z+n2*200)
P=np.minimum(pl, ss(27,125,dg))
def terr(t,k=4,s=0.72):
    v=t*k; b=np.floor(v); f=v-b; f=np.where(f<s,f/s*0.22,0.22+ss(s,1,f)*0.78); return (b+f)/k
pz=terr(P)*82+P*n3*5
h+=pz
# cho'qqi yonbag'ri: serpantin koridori (o'rtacha 35% qiyalik)
PA=np.array([905.,-1392.]); PB=np.array([1800.,-1105.]); PL=np.hypot(*(PB-PA)); pa=(PB-PA)/PL; pb=np.array([-pa[1],pa[0]])
su=((X-PA[0])*pa[0]+(Z-PA[1])*pa[1])/PL; sv=(X-PA[0])*pb[0]+(Z-PA[1])*pb[1]
ramp=70+345*np.clip(su,0,1.0)**1.06; det=h-nd.gaussian_filter(h,14)
cw=ss(330,190,np.abs(sv)+n2*40)*ss(-0.06,0.03,su)*ss(1.16,1.04,su); h=h*(1-cw)+(ramp+np.clip(det,-9,14)*0.55+n3*3)*cw
# sho'rxok (qurigan dengiz tubi)
sf=ss(1.0,0.75,np.sqrt(((X-560)/1420)**2+((Z-3420)/640)**2)+n2*0.10)
SALT=22.0; h=h*(1-sf)+(SALT+n3*0.05)*sf
# qal'a tepasi
FX,FZ=-2650.,2700.; df=np.hypot(X-FX,Z-FZ)+n3*14; h=h+ (ss(250,95,df)*36)
top=ss(120,85,df); h=h*(1-top)+(nd.map_coordinates(h,[[ (FZ+HALF)/C],[ (FX+HALF)/C]],order=1)[0])*top
# ko'l tubi va qirg'oq
bed=LAKE-np.minimum(20,dist_in*0.10+np.sqrt(dist_in)*0.35)
shore=ss(70,0,dist_out)
h=np.where(lake,bed,h*(1-shore*0.75)+np.minimum(h,LAKE+0.35+dist_out*0.10)*shore*0.75)
mz=ss(-120,-420,Z)*(X>-556)
lo=np.maximum(h,LAKE+0.25+np.minimum(dist_out*0.05,2.0)); k=ss(260,150,dist_out)*mz
h=np.where(~lake,h*(1-k)+lo*k,h)
near=ss(60,20,dist_out)*(X>-556)*(~lake); h=np.where(~lake,np.maximum(h,(LAKE+0.3)*near+h*(1-near)),h)
# to'g'on (tuproq to'g'on): cho'qqisi 66 m, g'arb tomoni pastga
dz=ss(-600,-650,Z)*ss(-1150,-1100,Z)
face=66-np.maximum(0,-560-X)/1.75
basin=44+np.maximum(0,np.abs(Z+870)-120)*0.10+np.maximum(0,-1000-X)*0.02
west=(X<-546)&(X>-1250)
hw=np.minimum(h,np.maximum(face,basin)); kk=ss(-1250,-900,X)*ss(-560,-680,Z)*ss(-1240,-1090,Z); h=np.where(west&(~lake),h*(1-kk)+hw*kk,h)
cr=(np.abs(X+552)<9)&(Z<-600)&(Z>-1140); h=np.where(cr,np.maximum(h,66),h); lake=lake&(X>-543)
np.savez(OUT+'/w1.npz',h=h.astype(np.float32),lake=lake,w=w.astype(np.float32),dune=dm.astype(np.float32),plateau=P.astype(np.float32),salt=sf.astype(np.float32),gorge=g2)
print('base',round(time.time()-t0,1),h.min(),h.max(),'lake area km2',lake.sum()*16/1e6)
# eroziya
hard=np.clip(w*1.0+np.clip(P*1.3,0,1)*0.55*(P>0.02),0,1)*(~lake)*(1-sf); hard=hard.astype(np.float32)
hh=h.astype(np.float64); droplets(hh,hard,1500000,5)
h=hh.astype(np.float32); print('erosion',round(time.time()-t0,1))
np.save(OUT+'/h1.npy',h)
