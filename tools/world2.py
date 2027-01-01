# 2-bosqich: daryo, shaharlar, yo'llar tarmog'i
import numpy as np, math, sys, json, time
from scipy import ndimage as nd
from noise import fbm, ss
from roadlib import *
OUT=sys.argv[1]; t0=time.time()
d=np.load(OUT+'/w1.npz'); h=np.load(OUT+'/h1.npy').astype(np.float64); lake=d['lake']; LAKE=62.0
ax=(np.arange(N)+0.5)*C-HALF; X,Z=np.meshgrid(ax,ax)
def at(x,z,a=None): return float(samp(h if a is None else a,[x],[z])[0])
def flat(cx,cz,r,fall,y=None,rect=None,ang=0):
    global h
    if rect is None: D=np.hypot(X-cx,Z-cz)-r
    else:
        ca,sa=math.cos(ang),math.sin(ang); u=(X-cx)*ca+(Z-cz)*sa; v=-(X-cx)*sa+(Z-cz)*ca
        D=np.maximum(np.abs(u)-rect[0],np.abs(v)-rect[1])
    if y is None: y=float(h[D<0].mean())
    w=ss(fall,0,D); h=h*(1-w)+y*w; return y
SITES={}
SITES['oldcity']=(-2620,330,flat(-2620,330,400,260))
MC=(2170,480); MA=math.radians(-6); MR=(760,520)
SITES['city']=(MC[0],MC[1],flat(MC[0],MC[1],0,320,rect=MR,ang=MA))
SITES['festival']=(-40,480,flat(-40,480,230,200))
SITES['village1']=(-1060,560,flat(-1060,560,130,160))
SITES['village2']=(-1330,-1560,flat(-1330,-1560,110,150))
print('sites',{k:round(v[2],1) for k,v in SITES.items()})
# daryo
rv=spline([(-600,-870),(-760,-880),(-1100,-960),(-1500,-860),(-1880,-690),(-2070,-430),(-2110,-80),(-2090,330),(-2110,700),(-2290,1050),(-2480,1420),(-2820,1720),(-3060,2040)],4.0)
rt=samp(nd.gaussian_filter(h,4),rv[:,0],rv[:,1]); wl=np.minimum.accumulate(np.minimum(rt-2.0,43.5)); wl=nd.gaussian_filter1d(wl,40,mode='nearest'); wl=np.minimum.accumulate(wl)
RH=11.0+3.0*np.sin(np.arange(len(rv))*0.021)+np.clip((np.arange(len(rv))-len(rv)+90)/90,0,1)*52
bd=np.full((N,N),1e9); bw=np.zeros((N,N)); bh=np.zeros((N,N))
from scipy.spatial import cKDTree
T=cKDTree(rv); sel=(X<-450)&(X>-3400)&(Z>-1150)&(Z<2350); dd,ii=T.query(np.c_[X[sel],Z[sel]],distance_upper_bound=150); ok=np.isfinite(dd)
ja,ia=np.nonzero(sel); ja=ja[ok]; ia=ia[ok]; dd=dd[ok]; ii=ii[ok]
hwv=RH[ii]; wlv=wl[ii]; e=dd-hwv; cur=h[ja,ia]
bed=wlv-0.6-2.0*np.clip(1-dd/hwv,0,1)**0.7; bank=np.maximum(cur,wlv+0.9)
tgt=np.where(e<0,bed,np.where(e<16,wlv-0.6+(bank-wlv+0.6)*ss(0,16,e),cur+(bank-cur)*ss(60,16,e)))
h[ja,ia]=tgt; river=np.zeros((N,N),bool); river[ja[e<1],ia[e<1]]=True
print('river',len(rv)*4,'m', wl[0].round(1),wl[-1].round(1), round(time.time()-t0,1))
hs=nd.gaussian_filter(h,3.0)
CLS={'hwy':(7.6,45,.055),'reg':(4.7,32,.075),'mtn':(4.1,16,.115),'main':(8.0,60,.05),'str':(4.6,60,.05),'old':(3.9,30,.07),'dirt':(3.3,14,.15),'run':(18.,80,.02)}
R=[]; NAME={}
def add(name,cls,q,closed=False,p0=None,p1=None,sig=None,maxg=None):
    hw,sg,mg=CLS[cls]; y=samp(hs,q[:,0],q[:,1])
    # suv ustida: qirg'oq balandligidan past tushmasin
    wat=samp(lake.astype(float),q[:,0],q[:,1])>0.2; y=np.where(wat,LAKE+(11.0 if name=='kopri' else 4.5),y)
    rvn=samp(river.astype(float),q[:,0],q[:,1])>0.05
    if rvn.any():
        k=np.array([wl[np.argmin((rv[:,0]-a)**2+(rv[:,1]-b)**2)] for a,b in q[rvn]]); y[rvn]=np.maximum(y[rvn],k+4.6)
        yy=nd.grey_dilation(np.where(rvn,y,-99),size=23); y=np.maximum(y,np.where(yy>0,yy-1.0,y))
    p=profile(y,sig or sg,maxg or mg,4.0,closed,p0,p1)
    k=nd.gaussian_filter1d(curv(q,closed),4,mode='wrap' if closed else 'nearest')
    bmax={'hwy':.065,'reg':.06,'mtn':.07,'dirt':.06}.get(cls,0); bank=-np.clip(k*{'hwy':24,'reg':10,'mtn':3.4,'dirt':2.8}.get(cls,0),-bmax,bmax) # tashqi tomon baland
    n=len(q)
    if not closed: r=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))*4/40,0,1); bank*=r
    o=dict(name=name,cls=cls,q=q,y=p,hw=np.full(n,hw),bank=bank,closed=closed); R.append(o); NAME[name]=o; return o
def near(rn,pt):
    o=NAME[rn]; q=o['q']; i=int(np.argmin((q[:,0]-pt[0])**2+(q[:,1]-pt[1])**2)); t=tang(q,o['closed'])[i]; return o,i,q[i],t
def tj(rn,pt,toward):
    o,i,p,t=near(rn,pt); nrm=np.array([-t[1],t[0]]); 
    if nrm@(np.array(toward)-p)<0: nrm=-nrm
    return p,nrm,float(o['y'][i])
def route(name,cls,a,b,mids=(),smooth_sig=5,astar=None,**kw):
    # a,b: ('road',pt) -> T-tutashuv; yoki nuqta
    pts=[]; p0=p1=None; hw=CLS[cls][0]
    first=mids[0] if mids else (b[1] if isinstance(b[0],str) else b); last=mids[-1] if mids else (a[1] if isinstance(a[0],str) else a)
    if isinstance(a[0],str): p,nr,p0=tj(a[0],a[1],first); A=[p,p+nr*22,p+nr*44]; ha=math.atan2(nr[1],nr[0])
    else: A=[np.array(a,float)]; ha=None
    if isinstance(b[0],str): p,nr,p1=tj(b[0],b[1],last); B=[p+nr*44,p+nr*22,p]; hb=math.atan2(-nr[1],-nr[0])
    else: B=[np.array(b,float)]; hb=None
    if astar:
        P=[A[-1]]+[np.array(m,float) for m in mids]+[B[0]]; seg=[]; th=ha if ha is not None else math.atan2(P[1][1]-P[0][1],P[1][0]-P[0][0])
        for i in range(len(P)-1):
            last_=i==len(P)-2
            r,n=hybrid(hs,COST,P[i][0],P[i][1],th,P[i+1][0],P[i+1][1],hb if (last_ and hb is not None) else 0.0,last_ and hb is not None,astar.get('L',18.),astar.get('r',24.),astar.get('g0',.075),astar.get('g1',.035),astar.get('wg',5.),astar.get('wc',.25),astar.get('cell',11.),9000000)
            if len(r)==0: print('  !! path fail',name,i,n); r=np.array([P[i],P[i+1]])
            else: th=math.atan2(r[-1][1]-r[-2][1],r[-1][0]-r[-2][0])
            seg.append(r[:-1] if not last_ else r)
        q=np.vstack([np.array(A[:-1]).reshape(-1,2)]+seg+[np.array(B[1:]).reshape(-1,2)])
        keep=[0]
        for i in range(1,len(q)):
            if np.hypot(*(q[i]-q[keep[-1]]))>5 or i==len(q)-1: keep.append(i)
        q=resample(q[keep],4.0); q=smooth(q,astar.get('sm',3.2)); q=resample(q,4.0)
    else:
        q=spline(np.vstack([A,np.array(mids,float).reshape(-1,2),B]),4.0)
    o=add(name,cls,q,p0=p0,p1=p1,**kw); g=np.abs(np.gradient(o['y'],4)).max(); print(f"  {name:10s} {cls:4s} {len(q)*4/1000:.2f} km  y {o['y'].min():.0f}-{o['y'].max():.0f}  g {g:.3f}  Rmin {1/np.abs(curv(q)[2:-2]).max():.0f}  t {time.time()-t0:.0f}"); return o
def cost():
    c=np.zeros((N,N),np.float64); c[nd.binary_dilation(lake,iterations=4)]+=3; c[lake]+=60; c[nd.binary_dilation(river,iterations=2)]+=25
    rd=np.zeros((N,N),bool)
    for o in R: 
        i=((o['q']+HALF)/C).astype(int); rd[np.clip(i[:,1],0,N-1),np.clip(i[:,0],0,N-1)]=True
    D=nd.distance_transform_edt(~rd)*C; c+=6*ss(45,14,D); return c
# R1 katta halqa
q=spline([(0,870),(-700,935),(-1450,1010),(-1980,1090),(-2500,1150),(-3000,1040),(-3400,640),(-3470,100),(-3160,-360),(-2620,-520),(-2000,-420),(-1450,-250),(-900,-150),(-300,-130),(380,-70),(900,30),(1230,270),(1300,560),(1080,790),(560,850)],4.0,closed=True)
add('halqa','hwy',q,closed=True); print('ring',len(q)*4/1000)
COST=cost()
route('festival','reg',('halqa',(-190,900)),('halqa',(-190,-130)),[(-300,700),(-330,480),(-300,220)])
route('dam','reg',('halqa',(-420,-130)),(-520,-1150),[(-470,-330),(-552,-560),(-552,-700),(-552,-900),(-551,-1060)])
AS=dict(L=18.,r=30.,g0=.06,g1=.03,wg=6.,sm=4.5)
e=NAME['dam']['q'][-1]; 
COST=cost()
# ko'l yo'li: to'g'ondan shimolga, qo'ltiqni aylanib, sharqiy qirg'oq
i0=len(NAME['dam']['q'])
def lake_route():
    o=NAME['dam']; q0=o['q']; P=[(40,-1620),(330,-2150),(560,-2430),(1240,-2960),(1690,-3120),(1330,-2600),(690,-1960),(840,-1420),(1200,-800),(1500,-260)]
    segs=[q0]; th=math.atan2(*(q0[-1]-q0[-3])[::-1]); cur=q0[-1]
    for i,p in enumerate(P):
        r,n=hybrid(hs,COST,cur[0],cur[1],th,p[0],p[1],0.0,False,18.,30.,.055,.03,6.,.3,11.,9000000)
        if len(r)==0: print('fail lake',i); r=np.array([cur,p])
        th=math.atan2(r[-1][1]-r[-2][1],r[-1][0]-r[-2][0]); cur=r[-1]; segs.append(r[1:])
    segs.append(np.array([(1590,-120)])); q=resample(np.vstack(segs),4.0); q=resample(smooth(q,5),4.0); return q
q=lake_route(); R.remove(NAME['dam']); a=tj('halqa',(-420,-130),(-470,-330))[2]
CMA=MA
def cm(u,v): return (MC[0]+u*math.cos(MA)-v*math.sin(MA), MC[1]+u*math.sin(MA)+v*math.cos(MA))
# shahar ko'chalari
US=[-650,-390,-130,130,390,650]; VS=[-420,-210,0,210,420]; cy=SITES['city'][2]
pN=cm(-390,-420); q=np.vstack([q,spline([tuple(q[-1]),((q[-1][0]+pN[0])/2-20,(q[-1][1]+pN[1])/2),pN],4.0)[1:]]); q=resample(smooth(resample(q,4.0),4),4.0)
o=add('kol','reg',q,p0=a,p1=cy); print('  kol',len(q)*4/1000,'km y',o['y'].min().round(),o['y'].max().round(),'Rmin',round(1/np.abs(curv(q)[2:-2]).max()))
for k,v in enumerate(VS):
    q=resample(np.array([cm(US[0],v),cm(US[-1],v)]),4.0); add(f'cE{k}','main' if v==0 else 'str',q,p0=cy,p1=cy)
for k,u in enumerate(US):
    q=resample(np.array([cm(u,VS[0]),cm(u,VS[-1])]),4.0); add(f'cN{k}','main' if u==-130 else 'str',q,p0=cy,p1=cy)
q=cm(US[0],0); p,nr,p0=tj('halqa',(1300,500),q); q=spline([p,p+nr*20,q],4.0); add('cW','main',q,p0=p0,p1=cy)
COST=cost()
# cho'l yo'li
g=d['gorge']; gg=[tuple(x) for x in g[6::6]]
E1=cm(US[-1],0)
o=route('chol','reg',('halqa',(-1880,1080)),E1,[(-1900,1500),(-1820,1950),(-2020,2380),(-1980,2820),(-1560,3120),(-1120,3060),(-760,2760),(-200,2610),(420,2640),(980,2560),(1350,2290)]+gg+[(3000,1240),(2985,900),(2930,600)],sig=36)
COST=cost()
route('dovon','mtn',('halqa',(-2380,-490)),('kol',(330,-2150)),[(-1900,-980),(-1400,-1450),(-392,-2152)],astar=dict(L=16.,r=19.,g0=.088,g1=.03,wg=6.,wc=.15,sm=2.8,cell=10.))
COST=cost()
np.save(OUT+'/hs_tmp.npy',hs)
# cho'qqi: qo'lda chizilgan serpantin (12 burilish)
PA=np.array([905.,-1392.]); PB=np.array([1800.,-1105.]); PL=np.hypot(*(PB-PA)); pa=(PB-PA)/PL; pb=np.array([-pa[1],pa[0]])
PK=tuple(PB+pa*18); flat(PK[0],PK[1],36,50,y=416.0); hs=nd.gaussian_filter(h,2.2); SITES['peak']=(PK[0],PK[1],at(*PK))
rk=19.0; K=11; s0=118.0; ds=(PL-s0-52)/K; pts=[]; sg=-1
# har bir pog'ona: qiya to'g'ri chiziq + yarim aylana burilish
sA=s0; 
for k in range(K):
    wv=150*(1.0+0.13*math.sin(k*2.1)); wn=150*(1.0+0.13*math.sin((k+1)*2.1)); sB=sA+ds-2*rk
    v0=-sg*wv; v1=sg*wn
    n=8
    for t in (np.linspace(0.10,0.90,n) if k<K-1 else np.linspace(0.10,0.52,5)): pts.append((sA+(sB-sA)*t,v0+(v1-v0)*t))
    if k<K-1:
        for th in np.linspace(-90,90,7): r=math.radians(th); pts.append((sB+rk+rk*math.sin(r),v1*0.94+sg*rk*math.cos(r)))
        sA=sB+2*rk
    sg=-sg
Q=[PA+pa*a+pb*b for a,b in pts]
o,i,p0q,_=near('kol',tuple(PA+pa*70+pb*176)); p0q,nr,y0=tj('kol',tuple(p0q),PB)
q=np.vstack([[p0q,p0q+nr*18],Q,[PB-pa*16,PB+pa*4,PB+pa*18]]); q=resample(q,3.0); q=smooth(q,3.0); q=resample(q,4.0); q=resample(smooth(q,1.8),4.0)
o=add('choqqi','mtn',q,p0=y0,p1=416.0,sig=14,maxg=.125); print('  choqqi',len(q)*4/1000,'km y',o['y'].min().round(),o['y'].max().round(),'g',np.abs(np.gradient(o['y'],4)).max().round(3),'Rmin',round(1/np.abs(curv(q)[2:-2]).max()))
COST=cost()
route('kopri','reg',('halqa',(640,-30)),('kol',(1200,-800)),[(585,-300),(560,-560),(640,-760),(800,-815),(1000,-822)],sig=30)
COST=cost()
# eski shahar ko'chalari
OC=(-2620,330); oy=SITES['oldcity'][2]
route('eskiW','old',('halqa',(-3460,300)),(-2700,392),[(-3200,320),(-2950,380)],p1=None) if False else None
route('eskiNS','old',('halqa',(-2560,-510)),('halqa',(-2620,1150)),[(-2540,-200),(-2530,60),(-2548,250),(-2552,420),(-2590,650),(-2620,900)])
route('bogbon','str',('halqa',(-1120,970)),('halqa',(-820,-140)),[(-1120,760),(-1075,560),(-1000,330),(-860,90)])
route('eskiWE','old',('halqa',(-3440,360)),('bogbon',(-1080,570)),[(-3150,410),(-2860,392),(-2620,394),(-2400,372),(-2200,350),(-1980,360),(-1650,470),(-1400,560)])
# tuproq yo'llar
route('dala','dirt',('halqa',(120,868)),('chol',(80,2620)),[(180,1180),(-120,1500),(-260,1850),(60,2250)])
route('qum','dirt',('chol',(-1830,1900)),('chol',(-900,2880)),[(-1500,1880),(-1180,2100),(-1320,2450),(-1050,2650)])
FX,FZ=-2650.,2700.; SITES['fort']=(FX,FZ,at(FX,FZ))
a=np.linspace(0.0,1.6*math.pi,26); rr=np.linspace(250,96,26); sp=[(FX+math.cos(t)*r,FZ+math.sin(t)*r) for t,r in zip(a,rr)]
route('qala','dirt',('chol',(-2010,2600)),(FX-10,FZ+30),[(-2230,2640)]+sp[::3]+[(FX+10,FZ-70)],sig=10)
COST=cost()
route('plato','dirt',('chol',(1230,2400)),('chol',(3000,1230)),[(1900,2900),(2700,3050),(3300,2500),(3380,1700)],astar=dict(L=16.,r=17.,g0=.11,g1=.04,wg=5.,sm=2.6,cell=11.))
route('ormon','dirt',('kol',(-545,-560)),('kopri',(565,-560)),[(-150,-470),(250,-470)],astar=dict(L=14.,r=17.,g0=.11,g1=.04,wg=4.,sm=2.6,cell=10.))
COST=cost()
route('yaylov','dirt',('kol',(1690,-3120)),(2480,-3560),[],astar=dict(L=16.,r=17.,g0=.10,g1=.04,wg=5.,sm=2.6,cell=11.))
# uchish yo'lagi (sho'rxok)
q=resample(np.array([(-560.,3420.),(1650.,3420.)]),4.0); add('uchish','run',q)
route('shor1','reg',('chol',(-1000,2990)),(-560,3420),[(-830,3260),(-700,3400)]); route('shor2','reg',('chol',(900,2580)),(900,3402),[(900,3000)])
# relyefga o'yish
num=np.zeros((N,N)); den=np.zeros((N,N)); best=np.full((N,N),1e9); bid=np.zeros((N,N),np.int64); rid=np.full((N,N),-1)
h0=h.copy()
for ri,o in enumerate(R):
    q=o['q']; y=o['y']; 
    if o['closed']: q=np.vstack([q,q[:1]]); y=np.r_[y,y[:1]]; hw=np.r_[o['hw'],o['hw'][:1]]; bk=np.r_[o['bank'],o['bank'][:1]]
    else: hw=o['hw']; bk=o['bank']
    t=tang(q); nx,nz=-t[:,1],t[:,0]
    g0=samp(h0,q[:,0],q[:,1]); wat=(samp(lake.astype(float),q[:,0],q[:,1])>0.15)|(samp(river.astype(float),q[:,0],q[:,1])>0.15)
    br=((y-g0>9.0)&(o['cls'] in('hwy','reg','mtn'))&(o['name'] not in('choqqi',)))|(wat&(o['cls']!='dirt'))
    if o['name']=='kol': br&=~((q[:,1]>-1160)&(q[:,1]<-560)&(q[:,0]<-520))
    br=nd.binary_dilation(nd.binary_closing(br,iterations=6),iterations=3); lab,n=nd.label(br)
    for k in range(1,n+1):
        if (lab==k).sum()*4<36: br[lab==k]=False
    o['bridge']=br[:len(o['q'])]; rad=np.full(len(q),62.0); b0=best.copy()
    carve(h,num,den,q[:,0].copy(),q[:,1].copy(),y.copy(),hw.copy(),bk.copy(),nx.copy(),nz.copy(),br,rad,ri,best,bid,0,len(q)-1); rid[best<b0]=ri
    if br.any(): print('  bridge',o['name'],[(int(np.nonzero(lab==k)[0][0]),int((lab==k).sum()*4)) for k in range(1,n+1) if (lab==k).sum()*4>=28])
from roadlib import membrane
core=(den>0)&(best<3.2); zone=(den>0)&(best<54); delta=np.where(core,num-h,0.0)
delta=membrane(delta,core,zone,420); h2=h+delta
h2=np.where((best<0.8)&(den>0),h2-0.45,h2)
print('carved',round(time.time()-t0,1))
np.save(OUT+'/h2.npy',h2.astype(np.float32)); np.savez(OUT+'/w2.npz',best=best.astype(np.float32),rid=rid.astype(np.int16),river=river,rv=rv,wl=wl,RH=RH,lake=lake)
import pickle; pickle.dump(dict(R=R,SITES=SITES,MC=MC,MA=MA,US=US,VS=VS,MR=MR),open(OUT+'/roads.pkl','wb'))
print('total km',sum(len(o['q']) for o in R)*4/1000)
