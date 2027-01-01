# 3-bosqich: niqoblar, makro xarita, yo'l grafi
import numpy as np, numba as nb, math, sys, json, pickle, time, os
from scipy import ndimage as nd
from PIL import Image
from noise import fbm, ss
from roadlib import *
from pack import png, pack
W=sys.argv[1]; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True); t0=time.time()
h=np.load(W+'/h2.npy').astype(np.float32); d=np.load(W+'/w1.npz'); d2=np.load(W+'/w2.npz'); P=pickle.load(open(W+'/roads.pkl','rb')); R=P['R']
lake=d2['lake']; river=d2['river']; best=d2['best']
ax=(np.arange(N)+0.5)*C-HALF; X,Z=np.meshgrid(ax,ax); X=X.astype(np.float32); Z=Z.astype(np.float32)
@nb.njit(parallel=True,cache=True)
def skyvis(h,dirs,steps,cell):
    H,W=h.shape; o=np.zeros((H,W),np.float32); nd_=len(dirs)
    for j in nb.prange(H):
        for i in range(W):
            s=0.0; y=h[j,i]
            for k in range(nd_):
                m=0.0; dx=math.cos(dirs[k]); dz=math.sin(dirs[k])
                for t in steps:
                    a=int(i+dx*t+0.5); b=int(j+dz*t+0.5)
                    if a<0 or b<0 or a>=W or b>=H: break
                    g=(h[b,a]-y)/(t*cell)
                    if g>m: m=g
                s+=1.0-m/math.sqrt(1+m*m)
            o[j,i]=s/nd_
    return o
@nb.njit(cache=True)
def flow(h,order):
    H,W=h.shape; A=np.ones(H*W,np.float32)
    for q in order:
        j=q//W; i=q%W
        if j<1 or i<1 or j>H-2 or i>W-2: continue
        bd=0.0; bi=-1
        for a in range(-1,2):
            for b in range(-1,2):
                if a==0 and b==0: continue
                g=(h[j,i]-h[j+a,i+b])/(1.4142 if a*b!=0 else 1.0)
                if g>bd: bd=g; bi=(j+a)*W+i+b
        if bi>=0: A[bi]+=A[q]
    return A.reshape(H,W)
ao=skyvis(h,np.arange(16)*2*np.pi/16+0.1,np.array([1,2,3,5,8,12,18,27,40,60,90,130.]),C)
hh=nd.gaussian_filter(h,1.0); fl=flow(hh,np.argsort(hh.ravel())[::-1]); fl=np.clip(np.log2(fl)/13,0,1); fl=nd.gaussian_filter(fl,0.8)
print('ao/flow',round(time.time()-t0,1))
gy,gx=np.gradient(nd.gaussian_filter(h,1.2),C); slope=np.hypot(gx,gy)
n1=fbm(X,Z,1/600,4,51); n2=fbm(X,Z,1/160,4,52); n3=fbm(X,Z,1/40,3,53)
water=lake|river; dw=nd.distance_transform_edt(~water)*C
sand=np.clip(d['dune']*1.15,0,1); salt=d['salt']; can=np.clip(ss(0.02,0.25,d['plateau']),0,1)
S=P['SITES']; oc=S['oldcity']; ci=S['city']; dO=np.hypot(X-oc[0],Z-oc[1])
arid=ss(900,1900,Z+n1*350)
lush=np.clip(0.62+n1*0.45+n2*0.22-arid*0.75+ss(160,20,dw)*0.55+ss(0.35,0.6,fl)*0.35-ss(200,420,h+n1*60)*0.45-ss(0.45,0.9,slope)*0.35,0,1)*(1-sand)*(1-salt)*(1-can*0.8)
lush*=1-0.75*ss(520,380,dO)
sand=np.clip(np.maximum(sand,ss(26,4,dw)*(~water)*0.8*(h<64)),0,1); 
# o'rmon zichligi: shimoliy yonbag'irlar, 70-330 m
north=np.clip(gy/np.maximum(slope,0.02),-1,1)   # gy>0: janubga ko'tariladi -> shimolga qaragan
frs=ss(0.05,0.45,n1+0.35*north+0.25*n2+0.1)*ss(72,110,h)*ss(345,270,h+n2*40)*ss(0.95,0.6,slope)*ss(2,10,best)*(1-can)*(Z<900)
frs=np.maximum(frs, ss(0.25,0.55,n2+0.4*n1)*ss(58,75,h)*ss(260,200,h)*ss(0.6,0.35,slope)*0.35*(Z<-150)*ss(2,10,best))
# dalalar
fld=ss(0.10,0.04,slope)*ss(-250,-60,Z+n1*120)*ss(1650,1350,Z+n1*150)*ss(560,640,dO)*ss(18,30,dw)*ss(10,16,best)*(X>-3700)*(X<3000)
def rect(cx,cz,a,hx,hz):
    ca,sa=math.cos(a),math.sin(a); u=(X-cx)*ca+(Z-cz)*sa; v=-(X-cx)*sa+(Z-cz)*ca; return np.maximum(np.abs(u)-hx,np.abs(v)-hz)
rc=rect(P['MC'][0],P['MC'][1],P['MA'],*P['MR']); fld*=ss(20,60,rc)
for k,r in (('festival',250),('village1',190)): fld*=ss(r,r+40,np.hypot(X-S[k][0],Z-S[k][1]))
fld=np.where(fld>0.5,1,0).astype(np.float32); fld=nd.gaussian_filter(nd.binary_opening(fld>0.5,iterations=5).astype(np.float32),1.0)
def u8(a): return (np.clip(a,0,1)*255+0.5).astype(np.uint8)
def rgb(*a,s=None):
    im=Image.fromarray(np.dstack([u8(x) for x in a])); return im.resize((s,s),Image.BOX) if s else im
rgb(lush,frs,fld,s=1024).save(OUT+'/m1.webp',quality=88,method=6)
rgb(sand,salt,can,s=1024).save(OUT+'/m2.webp',quality=88,method=6)
rgb(np.clip((ao-0.25)/0.75,0,1),fl,np.clip(best/32,0,1)).save(OUT+'/m3.webp',quality=86,method=6)
np.savez(W+'/w3.npz',lush=lush,frs=frs,fld=fld,sand=sand,salt=salt,can=can,ao=ao,fl=fl,slope=slope,dw=dw,rc=rc,dO=dO)
HMIN=18.0; HR=float(np.ceil(h.max()-HMIN)+1); q=np.sqrt(np.clip((h-HMIN)/HR,0,1))*65535; png(OUT+'/height.png',np.round(q).astype(np.uint16))
print('height png',os.path.getsize(OUT+'/height.png')/1e6,'MB  HR',HR, round(time.time()-t0,1))
# uzoq manzara: 40 km x 40 km
E=np.load(sys.argv[3]); VN=512; VC=80.0; va=(np.arange(VN)+0.5)*VC-VN*VC/2; VX,VZ=np.meshgrid(va,va); VX=VX.astype(np.float32); VZ=VZ.astype(np.float32)
px=2250+(VX-300)/7.15; py=1810+(VZ+1150)/7.15; r=(nd.map_coordinates(nd.gaussian_filter(E,3),[py,px],order=1,mode='nearest')-863)*0.25*1.38+62
b1=fbm(VX,VZ,1/5200,4,61); b2=fbm(VX,VZ,1/1500,4,62)
wv=ss(0,-1000,VZ+b1*500); wv=np.maximum(wv,ss(3300,4600,VX+b1*600)*ss(2600,600,VZ)); wv=np.maximum(wv,ss(-3400,-4800,VX+b1*600)*ss(500,-600,VZ))
pv=38-np.clip(VZ/9000,-1,1)*12+b1*10+b2*4; ds_=ss(1700,2600,VZ+b1*400); pv=pv+ds_*(fbm(VX+VZ*0.5,VZ,1/600,3,63,ridged=True)*16)
mesa=ss(0.12,0.2,b1+0.25*b2-0.05)*ss(5200,8000,np.hypot(VX,VZ-1500))*ss(1500,3500,VZ); pv+=mesa*110
farS=ss(11000,17000,np.hypot(VX,VZ))*ss(-1500,2500,VZ); pv+=farS*np.clip(fbm(VX,VZ,1/4200,5,64,ridged=True)+0.15,0,1)*520
v=pv*(1-wv)+np.maximum(r,pv)*wv; v=np.where(v>420,420+(v-420)*1.08,v)
ins=(np.abs(VX)<4096)&(np.abs(VZ)<4096); mv=samp(nd.gaussian_filter(h,8),np.clip(VX,-4090,4090),np.clip(VZ,-4090,4090)); eb=ss(900,0,np.maximum(np.abs(VX),np.abs(VZ))-4096); v=v*(1-eb)+mv*eb; v=np.where(ins,mv,v)
VR=float(np.ceil(v.max())+1); png(OUT+'/vista.png',np.round(np.sqrt(np.clip(v/VR,0,1))*65535).astype(np.uint16)); 
rgb(np.clip(ds_*1.2,0,1),mesa,np.clip(wv,0,1),s=256).save(OUT+'/vm.webp',quality=85)
print('vista',os.path.getsize(OUT+'/vista.png')/1e6,VR)
# yo'l grafi: tutashuvlar
from scipy.spatial import cKDTree
allp=np.vstack([o['q'] for o in R]); own=np.concatenate([[k]*len(o['q']) for k,o in enumerate(R)]); idx=np.concatenate([np.arange(len(o['q'])) for o in R]); T=cKDTree(allp)
J=[]
def addj(p,lst):
    for j in J:
        if np.hypot(j['p'][0]-p[0],j['p'][1]-p[1])<9:
            for a in lst:
                if all(b[0]!=a[0] or abs(b[1]-a[1])>4 for b in j['l']): j['l'].append(a)
            return
    J.append(dict(p=[float(p[0]),float(p[1])],l=list(lst)))
for k,o in enumerate(R):
    if not o['closed']:
        for e in (0,len(o['q'])-1):
            p=o['q'][e]; c=[i for i in T.query_ball_point(p,7.0) if own[i]!=k]
            by={}
            for i in c:
                dd=np.hypot(*(allp[i]-p)); 
                if own[i] not in by or dd<by[own[i]][0]: by[own[i]]=(dd,int(idx[i]))
            if by: addj(p,[(k,e)]+[(int(m),v_[1]) for m,v_ in by.items()])
for a in range(len(R)):
    for b in range(a+1,len(R)):
        A=R[a]['q']; B=R[b]['q']; tb=cKDTree(B); dd,ii=tb.query(A,distance_upper_bound=4.5); c=np.nonzero(np.isfinite(dd))[0]
        if len(c)==0: continue
        for g in np.split(c,np.nonzero(np.diff(c)>6)[0]+1): i=g[np.argmin(dd[g])]; addj((A[i]+B[ii[i]])/2,[(a,int(i)),(b,int(ii[i]))])
print('junctions',len(J))
# har bir yo'l uchun tutashuvgacha masofa
arr={}; meta=[]; o0=0
ALL=dict(x=[],y=[],z=[],b=[],f=[],j=[])
CI=['hwy','reg','mtn','main','str','old','dirt','run']
h1=samp
for k,o in enumerate(R):
    q=o['q']; n=len(q); js=np.full(n,250.0)
    for jn in J:
        for (rk,i) in jn['l']:
            if rk!=k: continue
            oth=max([R[r2]['hw'][0] for r2,_ in jn['l'] if r2!=k] or [0]); dist=np.abs(np.arange(n)-i)*4.0
            if o['closed']: dist=np.minimum(dist,n*4.0-dist)
            js=np.minimum(js,np.maximum(0,dist-oth))
    # to'siq (guardrail): tashqi tomonda 8 m da >2.2 m pastlik
    t=tang(q,o['closed']); nx,nz=-t[:,1],t[:,0]; hw=o['hw']; f=np.zeros(n,np.int32); f|=np.where(o['bridge'],1,0)
    for sgn,bit in ((1,2),(-1,4)):
        e=hw+3; g=samp(h,q[:,0]+nx*sgn*(hw+9),q[:,1]+nz*sgn*(hw+9)); g2=samp(h,q[:,0]+nx*sgn*(hw+16),q[:,1]+nz*sgn*(hw+16)); drop=o['y']-np.minimum(g,g2+1.5)
        w_=samp(water.astype(np.float32),q[:,0]+nx*sgn*(hw+14),q[:,1]+nz*sgn*(hw+14))>0.3
        rail=((drop>2.6)|w_)&(o['cls'] in('hwy','reg','mtn'))&(js>14)
        rail=nd.binary_closing(np.r_[np.zeros(8,bool),rail,np.zeros(8,bool)],iterations=6)[8:-8]&(js>12); lab,m=nd.label(rail)
        for q_ in range(1,m+1):
            if (lab==q_).sum()<6: rail[lab==q_]=False
        f|=np.where(rail|(o['bridge']&(js>10)),bit,0)
    if o['name'] in('halqa',) : f|=8
    if o['cls'] in('main','str'): f|=8
    if o['name']=='kopri': f|=8
    for key,v_ in zip('xyzbfj',(q[:,0],o['y'],q[:,1],o['bank'],f,np.minimum(js,250))): ALL[key].append(v_)
    meta.append(dict(n=o['name'],c=CI.index(o['cls']),w=round(float(o['hw'][0]),2),o=o0,l=n,loop=int(o['closed']))); o0+=n
A={k:np.concatenate(v) for k,v in ALL.items()}
def d2(a,s): # ikkinchi tartibli delta (yaxshi siqiladi)
    q=np.round(a*s).astype(np.int64); return q
arr=dict(x=np.round(A['x']*100).astype(np.int32),y=np.round(A['y']*200).astype(np.int32),z=np.round(A['z']*100).astype(np.int32),b=np.round(A['b']*2000).astype(np.int16),f=A['f'].astype(np.uint8),j=np.round(A['j']).astype(np.uint8))
for k in 'xyz': arr[k]=np.diff(arr[k],prepend=0).astype(np.int32)
rv=d2['rv'] if not callable(d2) else np.load(W+'/w2.npz')['rv']; w2=np.load(W+'/w2.npz')
arr['rx']=np.round(rv[:,0]*10).astype(np.int16); arr['rz']=np.round(rv[:,1]*10).astype(np.int16); arr['ry']=np.round(w2['wl']*200).astype(np.int16); arr['rw']=np.round(w2['RH']*20).astype(np.int16)
sites={k:[round(float(x),2) for x in v] for k,v in S.items()}
pack(OUT+'/roads.png',arr,dict(roads=meta,J=[dict(p=[round(v,1) for v in j['p']],l=j['l']) for j in J],sites=sites,HMIN=HMIN,HR=HR,VR=VR,MC=P['MC'],MA=P['MA'],US=P['US'],VS=P['VS'],LAKE=62.0))
print('roads',o0,os.path.getsize(OUT+'/roads.png')/1e3,'KB',round(time.time()-t0,1)); print({k:os.path.getsize(OUT+'/'+k)//1000 for k in os.listdir(OUT)})
