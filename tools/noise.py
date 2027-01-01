# Umumiy shovqin funksiyalari (numba)
import numpy as np, numba as nb
@nb.njit(cache=True)
def _h(ix,iy,s):
    n=(ix*374761393+iy*668265263+s*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffffffff)/4294967295.0
@nb.njit(cache=True)
def _gn(x,y,s):
    ix=int(np.floor(x)); iy=int(np.floor(y)); fx=x-ix; fy=y-iy
    u=fx*fx*fx*(fx*(fx*6-15)+10); v=fy*fy*fy*(fy*(fy*6-15)+10)
    def g(i,j,dx,dy):
        a=_h(i,j,s)*6.283185307; return np.cos(a)*dx+np.sin(a)*dy
    a=g(ix,iy,fx,fy); b=g(ix+1,iy,fx-1,fy); c=g(ix,iy+1,fx,fy-1); d=g(ix+1,iy+1,fx-1,fy-1)
    return (a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v
@nb.njit(parallel=True,cache=True)
def fbm(X,Y,freq,octs,seed,lac=2.03,gain=0.5,ridged=False):
    H,W=X.shape; o=np.zeros((H,W),np.float32)
    for j in nb.prange(H):
        for i in range(W):
            a=1.0; f=freq; s=0.0; n=0.0; x=X[j,i]; y=Y[j,i]
            for k in range(octs):
                v=_gn(x*f+k*17.3,y*f-k*9.1,seed+k)*1.55
                if ridged: v=1-abs(v)*2; 
                s+=v*a; n+=a; a*=gain; f*=lac
            o[j,i]=s/n
    return o
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
@nb.njit(cache=True)
def droplets(h,hard,n,seed,cap=5.0,ero=0.32,dep=0.28,evap=0.018,inertia=0.06,life=70,grav=5.0,cell=4.0):
    # gidravlik eroziya: yomg'ir tomchilari
    H,W=h.shape; np.random.seed(seed)
    for it in range(n):
        x=np.random.random()*(W-6)+2; y=np.random.random()*(H-6)+2; dx=0.0; dy=0.0; v=1.0; w=1.0; sed=0.0
        if hard[int(y),int(x)]<=0.01: continue
        for k in range(life):
            ix=int(x); iy=int(y); fx=x-ix; fy=y-iy
            h00=h[iy,ix]; h10=h[iy,ix+1]; h01=h[iy+1,ix]; h11=h[iy+1,ix+1]
            gx=(h10-h00)*(1-fy)+(h11-h01)*fy; gy=(h01-h00)*(1-fx)+(h11-h10)*fx
            hh=h00*(1-fx)*(1-fy)+h10*fx*(1-fy)+h01*(1-fx)*fy+h11*fx*fy
            dx=dx*inertia-gx*(1-inertia); dy=dy*inertia-gy*(1-inertia)
            l=np.sqrt(dx*dx+dy*dy)
            if l<1e-6: break
            dx/=l; dy/=l; x+=dx; y+=dy
            if x<2 or y<2 or x>W-4 or y>H-4: break
            jx=int(x); jy=int(y); gx2=x-jx; gy2=y-jy
            nh=h[jy,jx]*(1-gx2)*(1-gy2)+h[jy,jx+1]*gx2*(1-gy2)+h[jy+1,jx]*(1-gx2)*gy2+h[jy+1,jx+1]*gx2*gy2
            dh=nh-hh
            c=max(-dh/cell,0.012)*v*w*cap
            if sed>c or dh>0:
                am=min(dh,sed) if dh>0 else (sed-c)*dep
                sed-=am
                h[iy,ix]+=am*(1-fx)*(1-fy); h[iy,ix+1]+=am*fx*(1-fy); h[iy+1,ix]+=am*(1-fx)*fy; h[iy+1,ix+1]+=am*fx*fy
            else:
                am=min((c-sed)*ero,-dh)*hard[iy,ix]
                sed+=am
                # 3x3 yumshoq cho'tka
                for q in range(-1,2):
                    for p in range(-1,2):
                        wt=0.25 if (p==0 and q==0) else (0.125 if p==0 or q==0 else 0.0625)
                        h[iy+q,ix+p]-=am*wt
            v=np.sqrt(max(v*v-dh/cell*grav*0.5,0.0)); v=min(v,6.0); w*=(1-evap)
