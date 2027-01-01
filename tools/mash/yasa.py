# qattiq jism yasash asboblari (manifold3d + marching cubes) -> uchburchak sho'rvasi (P, sinf, suyak)
import sys; sys.path.insert(0, 'tools'); import numpy as np
from manifold3d import Manifold as MF, CrossSection as CS, JoinType
from sinf import K; from mz import silliq, weld, simp, bake, join, compact; from km import Ray
nv = lambda a: np.asarray(a, 'f8')
def tri(m): g = m.to_mesh(); return np.asarray(g.vert_properties[:, :3], 'f4')[np.asarray(g.tri_verts)]
def fr(d): # d yo'nalishiga burish matritsasi (z -> d)
    d = nv(d); d = d / np.linalg.norm(d); a = np.array([0, 1., 0]) if abs(d[1]) < .9 else np.array([1., 0, 0]); x = np.cross(a, d); x /= np.linalg.norm(x); return np.stack([x, np.cross(d, x), d], 1)
def at(m, R, t): return m.transform(np.concatenate([nv(R), nv(t)[:, None]], 1))
def ball(p, r, n=16): return MF.sphere(r, n).translate(list(nv(p)))
def cyl(a, b, r, r2=None, n=20): a, b = nv(a), nv(b); L = np.linalg.norm(b - a); return at(MF.cylinder(L, r, r if r2 is None else r2, n), fr(b - a), a)
def rod(a, b, r, r2=None, n=14): return MF.batch_hull([ball(a, r, n), ball(b, r if r2 is None else r2, n)])
def hull(*m): return MF.batch_hull(list(m))
def uni(*m): return MF.batch_boolean(list(m), __import__('manifold3d').OpType.Add)
def box(c, s, R=None, bev=0): # s - to'liq o'lcham
    s = nv(s); m = MF.cube(list(s), True) if not bev else MF.batch_hull([MF.cube([s[0] - 2 * bev, s[1] - 2 * bev, s[2]], True), MF.cube([s[0], s[1] - 2 * bev, s[2] - 2 * bev], True), MF.cube([s[0] - 2 * bev, s[1], s[2] - 2 * bev], True)]); return at(m, np.eye(3) if R is None else R, c)
def rot(ax, a): c, s = np.cos(a), np.sin(a); return {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[ax]
def prism(poly, h, bev=0): # xy ko'pburchak, z bo'ylab markazlangan
    poly = np.asarray(poly, 'f8'); n = np.roll(poly, -1, 0); poly = poly[::-1] if (poly[:, 0] * n[:, 1] - poly[:, 1] * n[:, 0]).sum() < 0 else poly; c = CS([poly])
    if not bev: return c.extrude(h).translate([0, 0, -h / 2])
    i = c.offset(-bev, JoinType.Miter, 3.); return uni(c.extrude(h - 2 * bev).translate([0, 0, -h / 2 + bev]), *[MF.batch_hull([i.extrude(1e-4).translate([0, 0, s * (h / 2) - (1e-4 if s > 0 else 0)]), c.extrude(1e-4).translate([0, 0, s * (h / 2 - bev) - 5e-5])]) for s in (1, -1)]) if convex(poly) else c.extrude(h).translate([0, 0, -h / 2])
def convex(p): p = nv(p); d = np.roll(p, -1, 0) - p; e = np.roll(d, -1, 0); c = d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]; return (c >= -1e-12).all() or (c <= 1e-12).all()
def lathe(pr, n=48): # [(r,z)] yopiq bo'lmagan profil -> z o'qi atrofida; tashqi tomoni o'ngda; sho'rva
    pr = nv(pr); t = np.linspace(0, 2 * np.pi, n + 1); c, s = np.cos(t), np.sin(t); G = np.stack([pr[:, None, 0] * c, pr[:, None, 0] * s, np.repeat(pr[:, 1:2], n + 1, 1)], -1); a, b, d, e = G[:-1, :-1], G[:-1, 1:], G[1:, 1:], G[1:, :-1]; P = np.concatenate([np.stack([a, b, d], 2).reshape(-1, 3, 3), np.stack([a, d, e], 2).reshape(-1, 3, 3)]); A = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); return P[A > 1e-12].astype('f4')
def sweep(pts, r, n=10, closed=False, caps=True, prof=None): # yo'l bo'ylab quvur (parallel ko'chirish)
    Q = nv(pts); m = len(Q); r = np.broadcast_to(nv(r), (m,)); T = np.gradient(Q, axis=0) if not closed else np.roll(Q, -1, 0) - np.roll(Q, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); U = [u]
    for i in range(1, m): u = U[-1] - T[i] * (U[-1] @ T[i]); U.append(u / np.linalg.norm(u))
    U = np.array(U); W = np.cross(T, U); a = np.linspace(0, 2 * np.pi, n, endpoint=False); 
    if closed: # burilish xatosini tarqatish
        e = np.arctan2(U[0] @ W[-1], U[0] @ U[-1]); th = np.linspace(0, e, m)[:, None]; U, W = U * np.cos(th) + W * np.sin(th), W * np.cos(th) - U * np.sin(th)
    c = np.stack([np.cos(a), np.sin(a)], 1) if prof is None else nv(prof); n = len(c); G = Q[:, None] + (U[:, None] * c[None, :, :1] + W[:, None] * c[None, :, 1:]) * r[:, None, None]; H = np.roll(G, -1, 1); I = (np.arange(m), np.roll(np.arange(m), -1)) if closed else (np.arange(m - 1), np.arange(1, m)); A, B, D, E = G[I[0]], H[I[0]], H[I[1]], G[I[1]]; P = [np.stack([A, B, D], 2).reshape(-1, 3, 3), np.stack([A, D, E], 2).reshape(-1, 3, 3)]
    if caps and not closed:
        for i, s in ((0, -1), (m - 1, 1)): g = G[i]; h = np.roll(g, -1, 0); q = np.broadcast_to(Q[i], g.shape); P.append(np.stack([q, g, h] if s > 0 else [q, h, g], 1))
    return np.concatenate(P).astype('f4')
def spl(P, n=8): # Katmull-Rom
    P = nv(P); Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); o = []
    for i in range(len(P) - 1): t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = Q[i:i + 4]; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o + [P[-1:]])
def coil(a, b, R, r, turns, n=22, k=8, flat=.75, taper=0.): # siqilgan uchli prujina a->b
    a, b = nv(a), nv(b); L = np.linalg.norm(b - a); F = fr(b - a); t = np.linspace(0, 1, int(turns * n) + 1); e = flat / turns; z = np.interp(t, [0, e, 1 - e, 1], [r, r * 2.1, L - r * 2.1, L - r]); from scipy.ndimage import gaussian_filter1d as gf; z = gf(z, n * .12, mode='nearest'); an = t * turns * 2 * np.pi; Rr = R * (1 - taper * np.sin(np.pi * t) ** 2 * 0 - taper * t); return sweep((np.stack([Rr * np.cos(an), Rr * np.sin(an), z], 1)) @ F.T + a, r, k)
class Qur: # yig'uvchi
    def __init__(s): s.P, s.C, s.B = [], [], []
    def __call__(s, m, cls, bone=0, ang=None): P = tri(m) if isinstance(m, MF) else np.asarray(m, 'f4'); assert len(P), cls; s.P.append(P); s.C.append(np.full(len(P), K[cls])); s.B.append(np.full(len(P), bone)); return s
    def soup(s): return np.concatenate(s.P), np.concatenate(s.C), np.concatenate(s.B)
    def mesh(s, ang=38, err=2.5e-4, wn=.02, rays=40, dist=.25, occ=None, floor=0): # -> V,N,C,I,A,bone
        N = np.concatenate([silliq(p, ang) for p in s.P]); P, C, B = s.soup(); V, N, Q, I = weld(P, N, C * 256 + B); n0 = len(I)
        if err: V, N, Q, I = simp(V, N, Q, I, err, wn=wn)
        O = P if occ is None else np.concatenate([P, occ]); A = bake(V, N, I, Ray(np.ascontiguousarray(O, 'f4')), rays=rays, dist=dist); return V, N, Q // 256, I, A, Q % 256
def ref(P, y=None): P = P.copy(); P[..., 2] *= -1; return P[:, ::-1]
def sdf(fn, box, h=.005, err=4e-4, k=0): # carparts.poly o'rnida: SDF -> silliq sho'rva + normal
    from skimage.measure import marching_cubes; A = [np.arange(b[0], b[1] + h, h, dtype='f4') for b in box]; F = np.broadcast_to(fn(A[0][:, None, None], A[1][None, :, None], A[2][None, None, :]), [len(a) for a in A]).astype('f4'); F = np.pad(F, 1, constant_values=h); V, T, _, _ = marching_cubes(F, 0., spacing=(h,) * 3); V = V.astype('f8') - h + np.array([a[0] for a in A]); ev = lambda P: np.broadcast_to(fn(P[:, 0], P[:, 1], P[:, 2]), len(P)).astype('f8'); e = .0008
    for i in range(3):
        G = np.stack([ev(V + d) - ev(V - d) for d in np.eye(3) * e], 1) / (2 * e); L = np.linalg.norm(G, axis=1); N = G / np.maximum(L, 1e-6)[:, None]
        if i < 2: V = V - np.clip(ev(V) / np.maximum(L, .4), -h * .6, h * .6)[:, None] * N
    T = T[:, ::-1] if np.median((np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T].mean(1)).sum(1)) < 0 else T; V, N, T = V.astype('f4'), N.astype('f4'), T.astype('u4')
    if err: V, N, _, T = simp(V, N, np.zeros(len(V), 'i4'), T, err, wn=.02)
    return V, N, T
def kes(V, N, T, C, g): # uchburchaklarni g=0 chizig'ida aniq kesish -> V,N,T,C, ichkari(g>0)
    s = g > 0; k = s[T].sum(1); X = (k == 1) | (k == 2); t = T[X].astype('i8'); kx = k[X]; lone = np.where((kx == 1)[:, None], s[t], ~s[t]).argmax(1); r = np.arange(len(t)); a, b, c = t[r, lone], t[r, (lone + 1) % 3], t[r, (lone + 2) % 3]; M = len(V); e = np.concatenate([np.minimum(a, b) * M + np.maximum(a, b), np.minimum(a, c) * M + np.maximum(a, c)]); u, inv = np.unique(e, return_inverse=True); i, j = u // M, u % M; w = np.clip(g[i] / (g[i] - g[j] + 1e-20), .01, .99)[:, None]; Vn = V[i] + (V[j] - V[i]) * w; Nn = N[i] + (N[j] - N[i]) * w; Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9); ab, ac = M + inv[:len(t)], M + inv[len(t):]; T2 = np.concatenate([T[~X].astype('i8'), np.stack([a, ab, ac], 1), np.stack([ab, b, c], 1), np.stack([ab, c, ac], 1)]); C2 = np.concatenate([C[~X], C[X], C[X], C[X]]); I = np.concatenate([k[~X] == 3, kx == 1, kx == 2, kx == 2]); return np.concatenate([V, Vn]).astype('f4'), np.concatenate([N, Nn]).astype('f4'), T2.astype('u4'), C2, I
