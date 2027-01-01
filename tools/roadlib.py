# Yo'l geometriyasi: hybrid-A* serpantin, splaynlar, profil, relyefga o'yish
import numpy as np, numba as nb, math, heapq
from scipy.interpolate import splprep, splev
from scipy import ndimage as nd
N=2048; C=4.0; HALF=N*C/2
def samp(h,x,z,order=1):
    return nd.map_coordinates(h,[(np.asarray(z)+HALF)/C-0.5,(np.asarray(x)+HALF)/C-0.5],order=order,mode='nearest')
@nb.njit(cache=True)
def _s(h,x,z):
    fx=(x+HALF)/C-0.5; fz=(z+HALF)/C-0.5
    if fx<1 or fz<1 or fx>N-3 or fz>N-3: return 1e4
    i=int(fx); j=int(fz); a=fx-i; b=fz-j
    return (h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b
@nb.njit(cache=True)
def hybrid(h,cost,sx,sz,sth,gx,gz,gth,usegth,L,rmin,g0,g1,wgrade,wcurv,cell,maxn):
    M=int(2*HALF/cell); TH=24
    K=np.array([0.0,1/(rmin*2.4),-1/(rmin*2.4),1/rmin,-1/rmin])
    best=np.full(M*M*TH,1e18,np.float32)
    cap=maxn; X=np.zeros(cap); Z=np.zeros(cap); T=np.zeros(cap); G=np.zeros(cap); P=np.full(cap,-1,np.int64)
    n=0; X[0]=sx; Z[0]=sz; T[0]=sth; n=1
    heap=[(math.hypot(gx-sx,gz-sz),0)]
    while heap:
        f,i=heapq.heappop(heap)
        x=X[i]; z=Z[i]; th=T[i]
        ci=int((x+HALF)/cell); cj=int((z+HALF)/cell); ct=int(((th/(2*math.pi))%1.0)*TH)%TH
        key=(cj*M+ci)*TH+ct
        if G[i]>best[key]+1e-3: continue
        d=math.hypot(gx-x,gz-z)
        if d<L*1.15:
            dth=abs((th-gth+math.pi)%(2*math.pi)-math.pi)
            if (not usegth) or dth<0.75: 
                m=1; k2=i
                while P[k2]>=0: k2=P[k2]; m+=1
                res=np.zeros((m,2)); k2=i
                for a in range(m-1,-1,-1): res[a,0]=X[k2]; res[a,1]=Z[k2]; k2=P[k2]
                return res,n
        y0=_s(h,x,z)
        for q in range(5):
            k=K[q]; nx=x; nz=z; nt=th
            for s in range(4):
                nt+=k*L/4*0.5; nx+=math.cos(nt)*L/4; nz+=math.sin(nt)*L/4; nt+=k*L/4*0.5
            y1=_s(h,nx,nz)
            if y1>5e3: continue
            mx=(x+nx)*0.5; mz=(z+nz)*0.5; ym=_s(h,mx,mz)
            gr=max(abs(y1-y0),abs(ym-y0)*2*0.9,abs(y1-ym)*2*0.9)/L
            ex=max(0.0,gr-g0)/g1
            # ko'ndalang qiyalik
            nxn=-math.sin(nt); nzn=math.cos(nt); cs=abs(_s(h,nx+nxn*8,nz+nzn*8)-_s(h,nx-nxn*8,nz-nzn*8))/16
            c=L*(1+wgrade*ex*ex+gr*2.0+wcurv*abs(k)*rmin+0.9*cs*cs+_s(cost,nx,nz)+_s(cost,mx,mz))
            g=G[i]+c
            ci=int((nx+HALF)/cell); cj=int((nz+HALF)/cell); ct=int(((nt/(2*math.pi))%1.0)*TH)%TH
            if ci<0 or cj<0 or ci>=M or cj>=M: continue
            key=(cj*M+ci)*TH+ct
            if g<best[key]:
                best[key]=g
                if n>=cap: return np.zeros((0,2)),n
                X[n]=nx; Z[n]=nz; T[n]=nt; G[n]=g; P[n]=i
                dh=abs(_s(h,gx,gz)-y1)
                heapq.heappush(heap,(g+max(math.hypot(gx-nx,gz-nz),dh/0.085)*1.05,n)); n+=1
    return np.zeros((0,2)),n
def spline(P,ds=4.0,closed=False,s=0.0):
    P=np.asarray(P,float)
    if closed: P=np.vstack([P,P[:1]])
    k=min(3,len(P)-1)
    tck,u=splprep(P.T,s=s,k=k,per=closed)
    uu=np.linspace(0,1,max(400,len(P)*60)); q=np.array(splev(uu,tck)).T
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; n=max(3,int(round(d[-1]/ds))+1)
    t=np.linspace(0,d[-1],n); q=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]
    return q[:-1] if closed else q
def resample(q,ds=4.0,closed=False):
    if closed: q=np.vstack([q,q[:1]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; n=max(3,int(round(d[-1]/ds))+1); t=np.linspace(0,d[-1],n)
    q=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]
    return q[:-1] if closed else q
def smooth(q,sig,closed=False,keep=True):
    m='wrap' if closed else 'nearest'
    if closed: return np.c_[nd.gaussian_filter1d(q[:,0],sig,mode=m),nd.gaussian_filter1d(q[:,1],sig,mode=m)]
    # uchlari qo'zg'almas: nuqtaviy aks (odd reflection)
    k=min(len(q)-1,int(sig*4)+1); a=2*q[0]-q[k:0:-1]; b=2*q[-1]-q[-2:-k-2:-1]; e=np.vstack([a,q,b])
    e=np.c_[nd.gaussian_filter1d(e[:,0],sig),nd.gaussian_filter1d(e[:,1],sig)]; return e[k:k+len(q)]
def curv(q,closed=False):
    if closed: a=np.roll(q,1,0); b=np.roll(q,-1,0)
    else: a=np.vstack([q[:1],q[:-1]]); b=np.vstack([q[1:],q[-1:]])
    d1=(b-a)/2; d2=b-2*q+a; L=np.hypot(*d1.T)+1e-9; k=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/L**3
    if not closed: k[0]=k[1]; k[-1]=k[-2]
    return k
def tang(q,closed=False):
    if closed: t=np.roll(q,-1,0)-np.roll(q,1,0)
    else: t=np.gradient(q,axis=0)
    return t/np.maximum(np.hypot(*t.T),1e-9)[:,None]
@nb.njit(cache=True)
def carve(h,num,den,rx,rz,ry,hw,bank,nxx,nzz,skip,rad,road_id,best,bid,s_first,s_last):
    # har bir katak uchun eng yaqin yo'l nuqtasi
    for i in range(s_first,s_last):
        if skip[i]: continue
        R=rad[i]; i0=max(0,int((min(rx[i],rx[i+1])-R+HALF)/C-1)); i1=min(N-1,int((max(rx[i],rx[i+1])+R+HALF)/C+1))
        j0=max(0,int((min(rz[i],rz[i+1])-R+HALF)/C-1)); j1=min(N-1,int((max(rz[i],rz[i+1])+R+HALF)/C+1))
        ax=rx[i]; az=rz[i]; bx=rx[i+1]-ax; bz=rz[i+1]-az; bb=bx*bx+bz*bz+1e-9
        for j in range(j0,j1+1):
            z=(j+0.5)*C-HALF
            for k in range(i0,i1+1):
                x=(k+0.5)*C-HALF
                t=((x-ax)*bx+(z-az)*bz)/bb; t=min(1.0,max(0.0,t))
                px=ax+bx*t; pz=az+bz*t; d=math.sqrt((x-px)**2+(z-pz)**2)
                w=hw[i]*(1-t)+hw[i+1]*t; e=d-w
                if e<R and e<best[j,k]:
                    best[j,k]=e; bid[j,k]=i
                    yy=ry[i]*(1-t)+ry[i+1]*t
                    nx=nxx[i]*(1-t)+nxx[i+1]*t; nz=nzz[i]*(1-t)+nzz[i+1]*t
                    s=(x-px)*nx+(z-pz)*nz; s=max(-w-1.5,min(w+1.5,s))
                    num[j,k]=yy+s*(bank[i]*(1-t)+bank[i+1]*t); den[j,k]=1
def profile(y,cls_sig,maxg,ds,closed=False,pin0=None,pin1=None,iters=60):
    # vertikal profil: silliqlash + qiyalik chegarasi
    m='wrap' if closed else 'nearest'
    p=nd.gaussian_filter1d(y,cls_sig/ds,mode=m)
    n=len(p)
    if closed:
        for _ in range(iters):
            for r in (1,-1):
                q=np.roll(p,r); p=np.clip(p,q-maxg*ds,q+maxg*ds)
        return nd.gaussian_filter1d(p,cls_sig/ds*0.6,mode=m)
    a=y[0] if pin0 is None else pin0; b=y[-1] if pin1 is None else pin1
    d=np.arange(n)*ds; blend=np.clip(cls_sig*3,60,n*ds*0.45)
    p=p+(a-p[0])*np.exp(-(d/blend)**2*2.5)+(b-p[-1])*np.exp(-((d[-1]-d)/blend)**2*2.5)
    fwd=p.copy()
    for i in range(1,n): fwd[i]=min(max(fwd[i],fwd[i-1]-maxg*ds),fwd[i-1]+maxg*ds)
    bwd=p.copy(); bwd[-1]=b
    for i in range(n-2,-1,-1): bwd[i]=min(max(bwd[i],bwd[i+1]-maxg*ds),bwd[i+1]+maxg*ds)
    t=np.linspace(0,1,n); t=t*t*(3-2*t); p=fwd*(1-t)+bwd*t
    k=max(2,int(cls_sig*0.45/ds)); e=np.r_[2*p[0]-p[k*4:0:-1],p,2*p[-1]-p[-2:-k*4-2:-1]] if n>k*4+2 else p
    if n>k*4+2: e=nd.gaussian_filter1d(e,k); p=e[k*4:k*4+n]
    p[0]=a; p[-1]=b
    return p
@nb.njit(cache=True)
def flood(h,cost,sx,sz,sth,L,rmin,g0,g1,wgrade,wcurv,cell,maxn,maxg):
    # berilgan nuqtadan yo'l bilan yetib borsa bo'ladigan joylar (narx xaritasi)
    M=int(2*HALF/cell); TH=24
    K=np.array([0.0,1/(rmin*2.4),-1/(rmin*2.4),1/rmin,-1/rmin])
    best=np.full(M*M*TH,1e18,np.float32); out=np.full((M,M),1e9,np.float32)
    X=np.zeros(maxn); Z=np.zeros(maxn); T=np.zeros(maxn); G=np.zeros(maxn); X[0]=sx; Z[0]=sz; T[0]=sth; n=1; heap=[(0.0,0)]
    while heap:
        f,i=heapq.heappop(heap); x=X[i]; z=Z[i]; th=T[i]
        ci=int((x+HALF)/cell); cj=int((z+HALF)/cell); ct=int(((th/(2*math.pi))%1.0)*TH)%TH; key=(cj*M+ci)*TH+ct
        if G[i]>best[key]+1e-3: continue
        if G[i]<out[cj,ci]: out[cj,ci]=G[i]
        if G[i]>maxg: break
        y0=_s(h,x,z)
        for q in range(5):
            k=K[q]; nx=x; nz=z; nt=th
            for s in range(4): nt+=k*L/8; nx+=math.cos(nt)*L/4; nz+=math.sin(nt)*L/4; nt+=k*L/8
            y1=_s(h,nx,nz)
            if y1>5e3: continue
            mx=(x+nx)*0.5; mz=(z+nz)*0.5; ym=_s(h,mx,mz); gr=max(abs(y1-y0),abs(ym-y0)*1.8,abs(y1-ym)*1.8)/L; ex=max(0.0,gr-g0)/g1
            nxn=-math.sin(nt); nzn=math.cos(nt); cs=abs(_s(h,nx+nxn*8,nz+nzn*8)-_s(h,nx-nxn*8,nz-nzn*8))/16
            g=G[i]+L*(1+wgrade*ex*ex+gr*2.0+wcurv*abs(k)*rmin+0.9*cs*cs+_s(cost,nx,nz)+_s(cost,mx,mz))
            ci=int((nx+HALF)/cell); cj=int((nz+HALF)/cell); ct=int(((nt/(2*math.pi))%1.0)*TH)%TH
            if ci<0 or cj<0 or ci>=M or cj>=M: continue
            key=(cj*M+ci)*TH+ct
            if g<best[key]:
                best[key]=g
                if n>=maxn: return out
                X[n]=nx; Z[n]=nz; T[n]=nt; G[n]=g; heapq.heappush(heap,(g,n)); n+=1
    return out
@nb.njit(cache=True)
def membrane(d,core,zone,it):
    # Laplas membranasi: yo'l balandligidan tabiiy relyefga silliq o'tish
    H,W=d.shape
    js,is_=np.nonzero(zone&~core); n=len(js); w=1.85
    for k in range(it):
        for p in range(n):
            q=p if k%2==0 else n-1-p
            j=js[q]; i=is_[q]
            if j<1 or i<1 or j>H-2 or i>W-2: continue
            a=0.25*(d[j-1,i]+d[j+1,i]+d[j,i-1]+d[j,i+1]); d[j,i]+=w*(a-d[j,i])
    return d
