# Fizik model yozuvlaridan o'yin ovoz jadvali: ohang + oqim shovqini + mexanik tovush, ekvalayzer, yengil to'yinish; 8 bitli siqilgan namunalar
import sys, os, json, numpy as np; from scipy import signal as sg, ndimage as nd
sys.path.insert(0,'tools'); from pack import pack
FO=32000; W=os.environ.get('OVOZ','ish/work/ovoz')
def sos(t,f,q=.707,g=0,fs=FO):
    w=2*np.pi*f/fs; c=np.cos(w); a=np.sin(w)/(2*q); A=10**(g/40)
    if t=='pk': b=[1+a*A,-2*c,1-a*A]; d=[1+a/A,-2*c,1-a/A]
    elif t in('ls','hs'):
        k=1 if t=='ls' else -1; s=2*np.sqrt(A)*a; b=[A*(A+1-k*(A-1)*c+s),2*k*A*(A-1-k*(A+1)*c),A*(A+1-k*(A-1)*c-s)]; d=[A+1+k*(A-1)*c+s,-2*k*(A-1+k*(A+1)*c),A+1+k*(A-1)*c-s]
    elif t=='lp': b=[(1-c)/2,1-c,(1-c)/2]; d=[1+a,-2*c,1-a]
    elif t=='hp': b=[(1+c)/2,-(1+c),(1+c)/2]; d=[1+a,-2*c,1-a]
    b=np.array(b)/d[0]; d=np.array(d)/d[0]; return np.r_[b,d][None]
def eq(x,L):
    for a in L: x=sg.sosfilt(sos(*a),x)
    return x
# E: chiqindi, I: havo so'rish va motor; nz: shovqin ulushi (to'liq gaz, gazsiz); dr: to'yinish; H: sokin -> qizil chiziqqacha balandlik
P={
 's55':dict(E=[('hp',34),('ls',150,.7,3),('pk',430,.9,4),('pk',1150,1.1,6),('hs',2800,.7,8)],nz=(.17,.12),dr=(1.15,.8),I=(.5,.40,.42),IE=[('hp',60),('pk',900,.8,3),('hs',3000,.7,2)],H=(.40,.50),L0=.42),
 'v12':dict(E=[('hp',38),('ls',170,.7,2),('pk',900,.8,3),('pk',2200,1.0,5),('hs',3600,.7,6)],nz=(.11,.10),dr=(1.30,.9),I=(1.,.14,.17),IE=[('hp',70),('pk',620,.8,3),('pk',1500,.9,3),('hs',3500,.7,2)],H=(.34,.62),L0=.46),
 'w16':dict(E=[('hp',30),('ls',140,.7,5),('pk',300,.8,3),('pk',900,.9,3),('hs',2600,.7,7)],nz=(.26,.16),dr=(1.0,.7),I=(.45,.55,.40),IE=[('hp',50),('pk',700,.7,2),('hs',3000,.7,1)],H=(.42,.48),L0=.44),
 't4':dict(E=[('hp',36),('ls',160,.7,1),('pk',700,.9,3),('pk',1700,1.0,6),('hs',3400,.7,7)],nz=(.14,.10),dr=(1.25,.85),I=(.6,.34,.34),IE=[('hp',60),('pk',1000,.8,3),('hs',3000,.7,2)],H=(.36,.58),L0=.42),
 'v10r':dict(E=[('hp',40),('ls',170,.7,1),('pk',760,.9,3),('pk',1850,1.0,6),('hs',3500,.7,7)],nz=(.12,.11),dr=(1.40,1.0),I=(.9,.16,.30),IE=[('hp',70),('pk',700,.8,3),('pk',1700,.9,3),('hs',3500,.7,3)],H=(.38,.62),L0=.46),
 'p65':dict(E=[('hp',38),('ls',160,.7,2),('pk',540,.9,3),('pk',1500,1.0,6),('hs',3200,.7,7)],nz=(.13,.12),dr=(1.45,1.0),I=(1.,.18,.28),IE=[('hp',70),('pk',640,.8,4),('pk',1600,.9,3),('hs',3300,.7,3)],H=(.38,.62),L0=.46),
 'kv8':dict(E=[('hp',32),('ls',140,.7,4),('pk',380,.9,3),('pk',1200,1.0,5),('hs',3000,.7,7)],nz=(.18,.13),dr=(1.30,.85),I=(.5,.44,.32),IE=[('hp',55),('pk',800,.8,3),('hs',3000,.7,2)],H=(.38,.58),L0=.42),
 'v12h':dict(E=[('hp',40),('ls',170,.7,1),('pk',900,.8,3),('pk',2300,1.0,5),('hs',3800,.7,7)],nz=(.11,.10),dr=(1.35,.95),I=(1.,.14,.17),IE=[('hp',70),('pk',620,.8,3),('pk',1700,.9,3),('hs',3600,.7,2)],H=(.34,.64),L0=.46),
 'v6t':dict(E=[('hp',38),('ls',160,.7,2),('pk',480,.9,4),('pk',1350,1.0,5),('hs',3000,.7,7)],nz=(.16,.12),dr=(1.35,.9),I=(.5,.36,.34),IE=[('hp',60),('pk',950,.8,3),('hs',3000,.7,2)],H=(.38,.58),L0=.42),
 'm159':dict(E=[('hp',32),('ls',130,.7,4),('pk',320,.9,3),('pk',1250,1.0,5),('hs',3000,.7,7)],nz=(.14,.13),dr=(1.50,1.05),I=(.8,.18,.26),IE=[('hp',65),('pk',560,.8,4),('pk',1500,.9,3),('hs',3200,.7,3)],H=(.42,.62),L0=.48),
 'v8b':dict(E=[('hp',30),('ls',130,.7,5),('pk',290,.9,3),('pk',1000,1.0,4),('hs',2700,.7,7)],nz=(.18,.13),dr=(1.25,.85),I=(.5,.46,.34),IE=[('hp',50),('pk',750,.8,3),('hs',2900,.7,2)],H=(.42,.54),L0=.44),
 'v12r':dict(E=[('hp',28),('ls',110,.7,4),('pk',240,.8,2),('hs',2200,.7,-2)],nz=(.20,.16),dr=(.60,.45),I=(.7,.5,.5),IE=[('hp',45),('pk',420,.8,2),('hs',2400,.7,-3)],H=(.24,.40),L0=.40),
 'f2':dict(E=[('hp',42),('ls',170,.7,1),('pk',620,.9,4),('pk',1700,1.0,5),('hs',3300,.7,7)],nz=(.17,.16),dr=(1.45,1.05),I=(.6,.34,.28),IE=[('hp',65),('pk',900,.8,3),('pk',1900,.9,3),('hs',3300,.7,3)],H=(.42,.62),L0=.46),
 'i4v':dict(E=[('hp',42),('ls',150,.7,3),('pk',330,.9,4),('pk',1050,1.0,3),('hs',2400,.7,2)],nz=(.22,.18),dr=(.95,.75),I=(1.,.34,.62),IE=[('hp',80),('pk',480,.8,4),('pk',1400,.9,3),('hs',3000,.7,3)],H=(.34,.50),L0=.46),
 'i4c':dict(E=[('hp',38),('ls',130,.7,3),('pk',260,.9,3),('hs',2200,.7,0)],nz=(.22,.17),dr=(.70,.55),I=(.9,.40,.50),IE=[('hp',70),('pk',560,.8,3),('hs',2800,.7,1)],H=(.28,.46),L0=.40),
 'm133':dict(E=[('hp',34),('ls',140,.7,4),('pk',340,.9,4),('pk',1150,1.0,5),('hs',2800,.7,7)],nz=(.20,.14),dr=(1.20,.82),I=(.5,.50,.38),IE=[('hp',60),('pk',900,.8,3),('hs',3000,.7,2)],H=(.38,.52),L0=.42),
 'm157':dict(E=[('hp',30),('ls',125,.7,5),('pk',300,.9,3),('pk',1050,1.0,4),('hs',2700,.7,7)],nz=(.17,.13),dr=(1.30,.90),I=(.5,.44,.32),IE=[('hp',50),('pk',720,.8,3),('hs',2900,.7,2)],H=(.40,.55),L0=.44),
 'mez':dict(E=[('hp',42),('ls',180,.7,0),('pk',820,.9,4),('pk',2050,1.0,6),('hs',3700,.7,7)],nz=(.13,.12),dr=(1.45,1.05),I=(1.,.20,.34),IE=[('hp',75),('pk',760,.8,4),('pk',1900,.9,4),('hs',3600,.7,3)],H=(.38,.64),L0=.46),
 'v12p':dict(E=[('hp',40),('ls',170,.7,1),('pk',980,.8,3),('pk',2450,1.0,5),('hs',3900,.7,7)],nz=(.11,.10),dr=(1.45,1.05),I=(1.,.15,.22),IE=[('hp',70),('pk',680,.8,3),('pk',1800,.9,3),('hs',3700,.7,2)],H=(.36,.66),L0=.48),
 'm279':dict(E=[('hp',28),('ls',115,.7,4),('pk',250,.8,3),('hs',2300,.7,0)],nz=(.19,.15),dr=(.72,.52),I=(.7,.5,.46),IE=[('hp',45),('pk',450,.8,2),('hs',2500,.7,-2)],H=(.26,.42),L0=.40)}
NAME={'s55':'m4','v12':'svj','w16':'chiron','t4':'t4','v10r':'r8','p65':'m3','kv8':'agera','v12h':'laf','v6t':'genesis','m159':'amg','v8b':'brabus','v12r':'ghost','f2':'f2','i4v':'vaz','i4c':'cobalt','m133':'cla','m157':'cls','mez':'rennsport','v12p':'huayra','m279':'maybach'}
RED={'s55':7600,'v12':8700,'w16':6800,'t4':9000,'v10r':8500,'p65':8750,'kv8':8250,'v12h':9250,'v6t':7300,'m159':7600,'v8b':6600,'v12r':6000,'f2':8900,'i4v':6200,'i4c':6500,'m133':6500,'m157':6400,'mez':9400,'v12p':9000,'m279':6000}
def rd(f): return np.fromfile(f'{W}/{f}.f32','f4').astype('f8')
def make(e,out=None):
    p=P[e]; R={}
    for y in(1,0):
        m=json.load(open(f'{W}/s_{e}_{y}.json')); No=np.array(m['No']); rv=np.array(m['revs']); st=np.r_[0,np.cumsum(No)]; ctr=(st[:-1]+st[1:])/2; n=st[-1]; t=np.arange(n)
        def lev(x,s=2.5): # davr bo'yicha tekislangan balandlik
            r=np.sqrt(np.add.reduceat(x*x,st[:-1])/No); return np.interp(t,ctr,np.exp(nd.gaussian_filter1d(np.log(r+1e-12),s,mode='nearest')))
        D={k:rd(f's_{e}_{y}_{k}') for k in('ex','en','it','iz','me')}; D={k:v/lev(v) for k,v in D.items()}; rq=np.interp(t,ctr,rv/RED[e])
        E=eq(D['ex'],p['E'] if y else p['E'][:-1]+[(p['E'][-1][0],p['E'][-1][1],.7,p['E'][-1][3]-4)]); E/=lev(E); Z=eq(D['en'],[('hp',160),('hs',2300,.6,-10),('lp',6500)]); E=E+Z/lev(Z)*p['nz'][1-y]*np.clip(.55+.9*rq,0,1.3); E/=lev(E); d=p['dr'][1-y]*np.clip(.5+.7*rq,0,1.15); E=np.tanh(E*d+.10)-np.tanh(.10); E=eq(E,[('hp',28),('lp',13000)]); E/=lev(E)
        a,b,c=p['I']; I=D['it']*a+D['iz']*b*np.clip(.3+rq,0,1.2)+D['me']*c*(1.35-.6*rq); I=eq(I,p['IE']); I/=lev(I); I=np.tanh(I*.8)/.8; I/=lev(I); R[y]=(E,I)
    pk=max(np.abs(np.concatenate([R[1][0],R[0][0]])).max(),1); pi=max(np.abs(np.concatenate([R[1][1],R[0][1]])).max(),1); lim=lambda x,k:np.tanh(x/k*1.0)*k if False else np.clip(x,-k,k)
    kE=np.percentile(np.abs(np.r_[R[1][0],R[0][0]]),99.98)*1.06; kI=np.percentile(np.abs(np.r_[R[1][1],R[0][1]]),99.98)*1.06; G=1.6
    q=lambda x,k:np.round(np.sign(x)*(np.minimum(np.abs(x)/k,1))**(1/G)*127).astype(np.int8)
    q0=np.fromfile(f'{W}/p_{e}.f32','f4').astype('f8'); L=len(q0)//12; pops=[]
    for v in range(6):
        x,z=q0[2*v*L:(2*v+1)*L],q0[(2*v+1)*L:(2*v+2)*L]; x=x/np.abs(x).max(); z=z/np.abs(z).max(); x=eq(x+z*.35,p['E'][:-1]+[('hs',2600,.7,5)]); x=x/np.sqrt((x**2).max()); x=np.tanh(x*2.2); x*=np.r_[np.ones(L-1600),np.linspace(1,0,1600)]; pops.append(x/np.abs(x).max())
    pops=np.array(pops); meta=dict(red=RED[e],k=[float(kE),float(kI)],g=G,h=list(p['H']),l0=p['L0'],pl=int(L),n=len(No))
    A=dict(e1=q(R[1][0],kE),e0=q(R[0][0],kE),i1=q(R[1][1],kI),i0=q(R[0][1],kI),pp=q(pops.ravel(),1.0),no=No.astype(np.uint16),rv=rv.astype(np.float32))
    f=out or f'game/data/ov_{NAME[e]}.png'; pack(f+'.t',A,meta); os.replace(f+'.t',f); return R,rv,No,meta,pops,os.path.getsize(f)
if __name__=='__main__':
    for e in sys.argv[1:] or P: R,rv,No,m,pp,sz=make(e); print(e,'fayl',sz,'k',[round(v,2) for v in m['k']],'davrlar',m['n'])
