# Poly Haven (CC0) skan materiallarini o'yin uchun tayyorlash: albedo.webp + nh.jpg (normal.xy + balandlik)
import numpy as np, sys, glob, os, json, concurrent.futures as cf
from PIL import Image
SRC=sys.argv[1]; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
TER=['leafy_grass','withered_grass','mud_forest','rock_face_03','rocks_ground_02','snow_02','aerial_beach_01','mud_cracked_dry_03','cliff_side','brown_mud_dry','rocky_trail','aerial_rocks_02']
ROAD=['asphalt_pit_lane','tarred_gravel','gravel_road','cobblestone_floor_04','concrete_pavement_02','rectangular_paving']
ARCH=['clay_block_wall','yellow_bricks','sandstone_blocks_05','white_stucco','plastered_wall_03','concrete_wall_008','corrugated_iron_02','rusty_metal_02','clay_roof_tiles_02','worn_plaster_wall','rusty_painted_metal','clay_plaster','japanese_sycamore','bark_willow','pine_bark','sakura_bark','rock_face_03']
def f(n,*k):
    for m in k:
        g=sorted(glob.glob(f'{SRC}/{n}__{n}_{m}_1k.*'))
        if g: return g[0]
def im(p,mode,s):
    a=Image.open(p); 
    if mode=='L' and a.mode in('I;16','I;16B','I'): a=Image.fromarray((np.asarray(a).astype(np.float32)/257).clip(0,255).astype(np.uint8))
    return np.asarray(a.convert(mode).resize((s,s),Image.LANCZOS)).astype(np.float32)
def one(a):
    grp,i,n,s=a
    d=f(n,'diff','col','col_01','diff_01'); nn=f(n,'nor_gl'); h=f(n,'disp'); r=f(n,'rough')
    if not d or not nn: return n,None
    A=im(d,'RGB',s); Nn=im(nn,'RGB',s); H=im(h,'L',s) if h else A.mean(2)
    lo,hi=np.percentile(H,[1,99]); H=np.clip((H-lo)/max(hi-lo,1),0,1)*255
    Image.fromarray(A.clip(0,255).astype(np.uint8)).save(f'{OUT}/{grp}{i}_a.webp',quality=80 if s>=1024 else 84,method=6)
    Image.fromarray(np.dstack([Nn[...,0],Nn[...,1],H]).clip(0,255).astype(np.uint8)).save(f'{OUT}/{grp}{i}_n.jpg',quality=80,subsampling=0,optimize=True)
    R=im(r,'L',64) if r else np.array([200.]); lin=((A/255)**2.2).mean((0,1))
    return n,dict(mean=[round(float(v),4) for v in lin],rough=round(float(R.mean()/255),3))
jobs=[('t',i,n,1024) for i,n in enumerate(TER)]+[('r',i,n,1024) for i,n in enumerate(ROAD)]+[('a',i,n,512) for i,n in enumerate(ARCH)]
with cf.ProcessPoolExecutor(4) as ex: res=list(ex.map(one,jobs))
info={}
for (g,i,n,s),(m,v) in zip(jobs,res):
    info.setdefault(g,[]).append(dict(n=n,**(v or {}))); 
    if v is None: print('MISSING',n)
json.dump(info,open(OUT+'/tex.json','w')); 
sz={g:round(sum(os.path.getsize(p) for p in glob.glob(f'{OUT}/{g}[0-9]*'))/1e6,2) for g in 'tra'}; print(sz); print(json.dumps(info['t'])[:900])
