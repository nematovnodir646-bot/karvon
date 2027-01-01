# umumiy yordamchilar: xom uchburchaklarni o'yin koordinatasiga (x oldinga, y tepaga, z o'ngga) o'tkazish, tez rasm (embree)
import numpy as np, sys, struct, zlib
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
D = 'ish/work/mash/'
class Soup:
    def __init__(s, P, N, UV, M, O, mats, objs): s.P, s.N, s.UV, s.M, s.O, s.mats, s.objs = P, N, UV, M, O, list(mats), list(objs)
    def sel(s, k): return Soup(s.P[k], s.N[k], s.UV[k], s.M[k], s.O[k], s.mats, s.objs)
    def om(s, *names): return np.isin(s.O, [i for i, n in enumerate(s.objs) if n in names or any(q.endswith('*') and n.startswith(q[:-1]) for q in names)])
    def mm(s, *names): return np.isin(s.M, [i for i, n in enumerate(s.mats) if n in names or any(q.endswith('*') and n.startswith(q[:-1]) for q in names)])
    def lin(s, A, t=(0, 0, 0)): A = np.asarray(A, 'f8'); s.P = (s.P @ A.T + np.asarray(t)).astype('f4'); B = np.linalg.inv(A); n = s.N @ B; s.N = (n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)).astype('f4'); return s
def load(car): d = np.load(D + f'ex_{car}.npz'); return Soup(d['P'], d['N'], d['UV'], d['M'], d['O'], d['mats'], d['objs'])
def cat(*L):
    mats, objs = [], []; M, O = [], []
    for s in L:
        for a, b in ((s.mats, mats), (s.objs, objs)):
            for x in a:
                if x not in b: b.append(x)
        M.append(np.array([mats.index(x) for x in s.mats], 'i4')[s.M]); O.append(np.array([objs.index(x) for x in s.objs], 'i4')[s.O])
    return Soup(*(np.concatenate([getattr(s, k) for s in L]) for k in ('P', 'N', 'UV')), np.concatenate(M), np.concatenate(O), mats, objs)
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
FY = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], 'f8'); FX = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], 'f8') # old tomoni -Y / +X bo'lgan blend
class Ray:
    def __init__(s, P): s.sc = rs.EmbreeScene(); TriangleMesh(s.sc, np.ascontiguousarray(P, 'f4')); s.P = P
    def hit(s, o, d): r = s.sc.run(np.ascontiguousarray(o, 'f4'), np.ascontiguousarray(d, 'f4'), output=1); return r['primID'], r['tfar'], r['u'], r['v']
    def occ(s, o, d, t=None): return s.sc.run(np.ascontiguousarray(o, 'f4'), np.ascontiguousarray(d, 'f4'), dists=None if t is None else np.ascontiguousarray(t, 'f4'), query='OCCLUDED')
def png(path, a):
    a = np.asarray(a, np.uint8); H, W = a.shape[:2]; raw = b''.join(b'\0' + a[y].tobytes() for y in range(H)); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))
def cams(eye, to, fov, W, H, up=(0, 1, 0)):
    eye, to = np.array(eye, 'f8'), np.array(to, 'f8'); f = to - eye; f /= np.linalg.norm(f); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); t = np.tan(np.radians(fov) / 2); x = (np.arange(W) + .5) / W * 2 - 1; y = 1 - (np.arange(H) + .5) / H * 2
    d = f + (x[None, :, None] * r * t * W / H) + (y[:, None, None] * u * t); d = d.reshape(-1, 3); d /= np.linalg.norm(d, axis=1, keepdims=True); return np.broadcast_to(eye, d.shape).copy(), d
def shade(s, col, eye, to, fov=32, W=960, H=540, up=(0, 1, 0), ao=0, R=None, ssaa=1):
    W, H = W * ssaa, H * ssaa; R = R or Ray(s.P); o, d = cams(eye, to, fov, W, H, up); i, t, u, v = R.hit(o, d); h = i >= 0; im = np.zeros((W * H, 3)); im[:] = (.62, .68, .74); q = i[h]; w = np.stack([1 - u[h] - v[h], u[h], v[h]], 1)[:, :, None]; n = (s.N[q] * w).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); g = np.cross(s.P[q, 1] - s.P[q, 0], s.P[q, 2] - s.P[q, 0]); bk = (g * d[h]).sum(1) > 0; n = np.where((n * d[h]).sum(1)[:, None] > 0, -n, n)
    L = np.array([.45, .8, .35]); L /= np.linalg.norm(L); a = np.ones(len(q))
    if ao:
        rng = np.random.default_rng(1); p = o[h] + d[h] * (t[h][:, None] - 1e-3) + n * 1e-3; a[:] = 0
        for _ in range(ao): r = rng.normal(size=p.shape); r /= np.linalg.norm(r, axis=1, keepdims=True); r = r + n; r /= np.linalg.norm(r, axis=1, keepdims=True); a += np.asarray(R.occ(p, r, np.full(len(p), 1.5))) < 0
        a /= ao
    c = col[q] if col.ndim == 2 and len(col) == len(s.P) else np.asarray(col)[s.M[q]]; rf = 2 * (n * -d[h]).sum(1)[:, None] * n + d[h]; sp = np.clip((rf * L).sum(1), 0, 1) ** 60; k = (.30 + .25 * n[:, 1]) * a + .75 * np.clip((n * L).sum(1), 0, 1) * (.4 + .6 * a); im[h] = c * k[:, None] + sp[:, None] * .25; im[np.flatnonzero(h)[bk]] *= np.array([1, .8, .8]); im = im.reshape(H, W, 3)
    if ssaa > 1: im = im.reshape(H // ssaa, ssaa, W // ssaa, ssaa, 3).mean((1, 3))
    return (np.clip(im, 0, 1) ** (1 / 1.6) * 255).astype(np.uint8)
def palette(n, seed=3): r = np.random.default_rng(seed); h = (np.arange(n) * .61803) % 1; import colorsys; return np.array([colorsys.hsv_to_rgb(x, .55 + .4 * r.random(), .55 + .4 * r.random()) for x in h])
# har mashinani haqiqiy o'lchamga keltirish: x=0 g'ildiraklar orasi, y=0 yer
def _ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def warp(P, cx, cy, d, r0, r1, z0=.42, z1=.62): # g'ildirak arkasini markazdan tashqariga silliq kengaytirish
    q = P[..., :2] - np.array([cx, cy], 'f4'); r = np.hypot(q[..., 0], q[..., 1]); w = d * (1 - _ss(r0, r1, r)) * _ss(z0, z1, np.abs(P[..., 2])) / np.maximum(r, 1e-6); P[..., 0] += q[..., 0] * w; P[..., 1] += q[..., 1] * w
def norm(car):
    s = load(car)
    if car == 'm4': s.lin(np.diag([1, 1, 1.08]) @ FY * 1.0165, (-.1465, -.005, 0))
    if car == 'svj': s.lin(FY * (2.70 / 2.68), (-1.35, .030, 0)); warp(s.P, 1.345, .302, .032, .36, .62); warp(s.P, -1.355, .354, .006, .40, .62)
    if car == 't4': s.lin(FX * .91, (.13, .041, 0))
    if car == 'r8': s.lin(FY * .71864, (.07348, 0, 0))
    if car == 'm3': s.lin(FY * .49685, (1.08984, -.011, 0))
    if car == 'agera': s.lin(FY * .11773, (-1.331, .0085, -.0094))
    if car == 'chiron': s = s.sel(~s.mm('Studio_Lights*', 'sun', 'back_drop*', 'None', '-')); s.lin(FY); s.lin(np.eye(3), (4.818 - 7.72 / 2 * np.cos(.16787), 0, -.809 + 7.72 / 2 * np.sin(.16787))); s.lin(ry(-.16787) * .3512, (0, .0175, 0))
    return s
def info(s): p = s.P.reshape(-1, 3); return p.min(0).round(3), p.max(0).round(3)
