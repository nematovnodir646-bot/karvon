# Barcha sonli ma'lumot PNG ichida saqlanadi (brauzer DecompressionStream bilan ochadi)
import numpy as np, zlib, struct, json
def png(path,a,level=9):
    a=np.asarray(a); H,W=a.shape[:2]; ch=1 if a.ndim==2 else a.shape[2]
    bd=16 if a.dtype==np.uint16 else 8; ct={1:0,3:2,4:6}[ch]
    raw=a.astype('>u2').tobytes() if bd==16 else a.astype(np.uint8).tobytes()
    bpp=ch*bd//8; R=np.frombuffer(raw,np.uint8).reshape(H,W*bpp).astype(np.int16)
    up=np.vstack([np.zeros((1,W*bpp),np.int16),R[:-1]]); lf=np.hstack([np.zeros((H,bpp),np.int16),R[:,:-bpp]]); ul=np.hstack([np.zeros((H,bpp),np.int16),up[:,:-bpp]])
    p=lf+up-ul; pa=abs(p-lf); pb=abs(p-up); pc=abs(p-ul); pr=np.where((pa<=pb)&(pa<=pc),lf,np.where(pb<=pc,up,ul))
    C=[R,R-lf,R-up,R-((lf+up)>>1),R-pr]; C=[(c&255).astype(np.uint8) for c in C]
    sc=np.stack([np.abs(c.astype(np.int8).astype(np.int16)).sum(1) for c in C]); f=np.argmin(sc,0)
    out=bytearray()
    for y in range(H): out.append(int(f[y])); out+=C[f[y]][y].tobytes()
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,bd,ct,0,0,0))+chunk(b'IDAT',zlib.compress(bytes(out),level))+chunk(b'IEND',b''))
def pack(path,arrays,meta=None,W=2048):
    # {nom: massiv} -> bitta kulrang PNG; bayt-tekisliklar (hi/lo) alohida
    hd=[]; body=b''
    for k,a in arrays.items():
        a=np.ascontiguousarray(a); d=a.dtype; b=a.tobytes()
        if d.itemsize>1: b=np.frombuffer(b,np.uint8).reshape(-1,d.itemsize).T.tobytes()
        hd.append(dict(n=k,t=d.name,s=list(a.shape),o=len(body),b=len(b))); body+=b
    h=json.dumps(dict(a=hd,m=meta or {}),separators=(',',':')).encode(); buf=struct.pack('<I',len(h))+h+body
    H=(len(buf)+W-1)//W; buf+=b'\0'*(H*W-len(buf)); png(path,np.frombuffer(buf,np.uint8).reshape(H,W))
def unpack(path):
    # pack() ning teskarisi -> ({nom: massiv}, meta)
    from PIL import Image; Image.MAX_IMAGE_PIXELS=None; b=np.asarray(Image.open(path)).tobytes(); n=struct.unpack('<I',b[:4])[0]; h=json.loads(b[4:4+n]); o=4+n; A={}
    for a in h['a']:
        d=np.dtype(a['t']); r=np.frombuffer(b,np.uint8,a['b'],o+a['o']); r=r.reshape(d.itemsize,-1).T if d.itemsize>1 else r; A[a['n']]=np.frombuffer(r.tobytes(),d).reshape(a['s']).copy()
    return A,h['m']
