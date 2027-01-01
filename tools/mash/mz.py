# to'r amallari: payvandlash, soddalashtirish, ko'rinmas yuzalarni olish, AO, qadoqlash
import numpy as np, meshoptimizer as mo
from km import Ray
ABS, LOCK, PRUNE, REG, PERM = 4, 1, 8, 16, 32
import ctypes as ct; from meshoptimizer._loader import lib
_f = lib.meshopt_simplifyWithAttributes; _P = ct.c_void_p; _Z = ct.c_size_t
_f.argtypes = [_P, _P, _Z, _P, _Z, _Z, _P, _Z, _P, _Z, _P, _Z, ct.c_float, ct.c_uint, _P]; _f.restype = _Z
def weld(P, N, C, eps=2e-5):
    p = P.reshape(-1, 3); n = N.reshape(-1, 3); c = np.repeat(C, 3); r = np.random.default_rng(5).integers(1, 2**62, 7, dtype=np.int64) | 1
    with np.errstate(over='ignore'): h = (np.round(p / eps).astype(np.int64) * r[:3]).sum(1) + (np.round(n * 250).astype(np.int64) * r[3:6]).sum(1) + c.astype(np.int64) * r[6]
    _, i, inv = np.unique(h, return_index=True, return_inverse=True); I = inv.reshape(-1, 3).astype(np.uint32); V = p[i].astype('f4'); k = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); return V, n[i].astype('f4'), c[i].astype('i4'), I[k]
def compact(V, N, C, I, *X):
    u, inv = np.unique(I, return_inverse=True); return (V[u], N[u], C[u], inv.reshape(-1, 3).astype(np.uint32), *[x[u] for x in X])
def simp(V, N, C, I, err, target=0, wn=.002, opt=0, lock=None):
    if len(I) < 4: return V, N, C, I
    d = np.zeros(I.size, 'u4'); re = np.zeros(1, 'f4'); V = np.ascontiguousarray(V, 'f4'); N = np.ascontiguousarray(N, 'f4')
    J = np.ascontiguousarray(I, 'u4'); w = np.full(3, wn, 'f4'); lk = None if lock is None else np.ascontiguousarray(lock, 'u1'); n = _f(d.ctypes.data, J.ctypes.data, J.size, V.ctypes.data, len(V), 12, N.ctypes.data, 12, w.ctypes.data, 3, None if lk is None else lk.ctypes.data, int(target) * 3, err, ABS | opt, re.ctypes.data); return compact(V, N, C, d[:n].reshape(-1, 3))
def join(L): # [(V,N,C,I)]
    o = 0; A = [[], [], [], []]
    for V, N, C, I in L: A[0].append(V); A[1].append(N); A[2].append(C); A[3].append(I + np.uint32(o)); o += len(V)
    return tuple(np.concatenate(a) if a else a for a in A)
def orient(V, N, I): # uchburchak yo'nalishi normal bilan mos bo'lsin
    g = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); f = (g * N[I].sum(1)).sum(1) < 0; I = I.copy(); I[f] = I[f][:, ::-1]; return I
def tashqariga(V, N, C, I, R, nd=48, eps=4e-4): # yuza qaysi tomondan ko'proq ochiq bo'lsa, normal va yo'nalish o'sha tomonga; qaror bir xil o'ralgan qo'shni uchburchaklar to'plami uchun birga
    from scipy.sparse.csgraph import connected_components; import scipy.sparse as sp
    T = V[I]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype('f8'); L = np.linalg.norm(g, axis=1, keepdims=True); g /= np.maximum(L, 1e-14); ar = L[:, 0] / 2; nt = len(I); F = np.zeros(nt); B = np.zeros(nt); W = np.array([[1 / 3, 1 / 3, 1 / 3], [.7, .15, .15], [.15, .7, .15], [.15, .15, .7]]); P = [(T * w[None, :, None]).sum(1) for w in W]
    for k, d in enumerate(fib(nd)):
        c = P[k % 4]; q = g @ d; s = np.where(q > 0, 1., -1.); h = np.asarray(R.occ((c + g * (s * eps)[:, None]).astype('f4'), np.tile(d, (nt, 1)).astype('f4'))) < 0; a = np.abs(q) * h; F += np.where(q > 0, a, 0); B += np.where(q > 0, 0, a)
    _, u = np.unique(np.round(V / 2e-5).astype(np.int64), axis=0, return_inverse=True); J = u.ravel()[I]; nv = J.max() + 1; e = np.concatenate([J[:, [0, 1]], J[:, [1, 2]], J[:, [2, 0]]]).astype(np.int64); t = np.tile(np.arange(nt), 3); k1 = e[:, 0] * nv + e[:, 1]; k2 = e[:, 1] * nv + e[:, 0]; o = np.argsort(k1); ks = k1[o]; j = np.searchsorted(ks, k2); j = np.minimum(j, len(ks) - 1); m = ks[j] == k2; G = sp.coo_matrix((np.ones(m.sum()), (t[m], t[o[j[m]]])), (nt, nt)); nc, l = connected_components(G, directed=False)
    f = np.bincount(l, F * ar, nc); b = np.bincount(l, B * ar, nc); sg = np.where((g * N[I].sum(1)).sum(1) < 0, -1., 1.); v = np.bincount(l, sg * ar, nc); ps = np.where(b > f * 1.25, -1., np.where(f > b * 1.25, 1., np.where(v < 0, -1., 1.))); s = ps[l]; t = s != sg
    D = g * s[:, None]; n = N[I].astype('f8').copy(); dt = (n * D[:, None]).sum(2); n[dt < -.02] *= -1; dt = np.abs(dt); k = np.where(dt < .12, .35, 0.); n = n + D[:, None] * k[:, :, None]; n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    J = I.copy(); fl = s < 0; J[fl] = J[fl][:, ::-1]; n[fl] = n[fl][:, ::-1]; q = weld(V[J], n.astype('f4'), C[J[:, 0]]); return q, float(ar[t].sum() / ar.sum())
def ikki_qavat(V, N, C, I, R, Ray, cls, nd=48, d0=.0032, lim=.24): # tashqi teri ostiga yopishgan ichki teri (bir joyda ikki qavat) olib tashlanadi: aks holda qora dog' bo'lib ko'rinadi
    T = V[I]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype('f8'); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-14); g *= np.where((g * N[I].sum(1)).sum(1) < 0, -1., 1.)[:, None]; P = [(T * np.array(w)[None, :, None]).sum(1) for w in ([1 / 3, 1 / 3, 1 / 3], [.7, .15, .15], [.15, .7, .15], [.15, .15, .7])]; a = np.zeros(len(I)); w = np.zeros(len(I))
    for k, d in enumerate(fib(nd)): q = np.flatnonzero(g @ d > .1); c = P[k % 4][q]; h = np.asarray(R.occ((c + g[q] * 1e-3).astype('f4'), np.tile(d, (len(q), 1)).astype('f4'))) < 0; x = g[q] @ d; a[q] += h * x; w[q] += x
    a /= np.maximum(w, 1e-6); good = a > lim; que = np.flatnonzero(~good & np.isin(C[I[:, 0]], cls)); G = Ray(np.ascontiguousarray(T[good], 'f4')); n = np.zeros(len(que))
    for c in P:
        h = np.zeros(len(que), bool)
        for s in (1, -1): i, t, _, _ = G.hit((c[que] - g[que] * s * d0).astype('f4'), (g[que] * s).astype('f4')); h |= (i >= 0) & (t < 2 * d0)
        n += h
    k = np.ones(len(I), bool); k[que[n >= 3]] = False; return compact(V, N, C, I[k]), int((~k).sum())
def fib(n): i = np.arange(n) + .5; z = 1 - 2 * i / n; a = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - z * z); return np.stack([r * np.cos(a), z, r * np.sin(a)], 1).astype('f4')
def visible(V, I, R, eyes=(), nd=40, chunk=400000): # tashqaridan (yoki ko'zdan) ko'rinadigan uchburchaklar; R - faqat noshaffof yuzalar
    T = V[I]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); D = fib(nd); vis = np.zeros(len(I), bool); W = np.array([[1/3, 1/3, 1/3], [.86, .07, .07], [.07, .86, .07], [.07, .07, .86], [.47, .47, .06], [.06, .47, .47], [.47, .06, .47]])
    for w in W:
        c = (T * w[None, :, None]).sum(1)
        for k, d in enumerate(D):
            q = np.flatnonzero(~vis)
            if not len(q): return vis
            s = np.sign(g[q] @ d); s[s == 0] = 1; o = c[q] + g[q] * s[:, None] * 2e-4; h = R.occ(o, np.tile(d, (len(q), 1)).astype('f4')); vis[q[np.asarray(h) < 0]] = True
        for e in eyes:
            q = np.flatnonzero(~vis); d = np.asarray(e, 'f4') - c[q]; L = np.linalg.norm(d, axis=1); d /= L[:, None]; s = np.sign((g[q] * d).sum(1)); s[s == 0] = 1; o = c[q] + g[q] * s[:, None] * 2e-4; h = R.occ(o, d, L); vis[q[np.asarray(h) < 0]] = True
    return vis
def bake(V, N, I, R, rays=48, dist=1.1, spp=5, seed=2, reg=.12, floor=0.):
    # nuqtalarga eng kichik kvadratlar bilan tushirilgan ochiqlik (AO)
    import scipy.sparse as sp, scipy.sparse.linalg as sl
    rng = np.random.default_rng(seed); T = V[I]; A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; m = np.clip((A / max(np.median(A), 1e-9)) ** .5 * spp, 3, 24).astype(int); t = np.repeat(np.arange(len(I)), m); r = rng.random((len(t), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; w = np.stack([1 - r.sum(1), r[:, 0], r[:, 1]], 1); p = (T[t] * w[:, :, None]).sum(1); n = (N[I[t]] * w[:, :, None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); a = np.zeros(len(t)); D = fib(rays)
    o = (p + n * 1.5e-3).astype('f4')
    for k in range(rays): # kosinus taqsimoti: normal + birlik shar nuqtasi, har namunaga tasodifiy burilgan
        ax = rng.normal(size=(len(t), 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); d = n * 1.001 + ax; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); a += np.asarray(R.occ(o, d.astype('f4'), np.full(len(t), dist, 'f4'))) < 0
    a /= rays; ok = a > .02; W = np.where(ok, 1., .04) * np.repeat(A / m, m); W /= W.mean(); nv = len(V); J = sp.csr_matrix((w.ravel(), (np.repeat(np.arange(len(t)), 3), I[t].ravel())), (len(t), nv)); e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); L = sp.csr_matrix((np.concatenate([np.ones(len(e)), -np.ones(len(e))]), (np.tile(np.arange(len(e)), 2), np.concatenate([e[:, 0], e[:, 1]]))), (len(e), nv)); M = J.T @ sp.diags(W) @ J + reg * (L.T @ L) + sp.eye(nv) * 1e-4; b = J.T @ (W * a) + 1e-4 * .5; x, _ = sl.cg(M, b, x0=np.full(nv, .6), rtol=1e-4, maxiter=300); return np.clip(x, floor, 1)
def oct16(N): n = N / np.maximum(np.abs(N).sum(1, keepdims=True), 1e-9); x, y = n[:, 0].copy(), n[:, 1].copy(); b = n[:, 2] < 0; sx, sy = np.where(x >= 0, 1, -1), np.where(y >= 0, 1, -1); x[b], y[b] = ((1 - np.abs(n[:, 1])) * sx)[b], ((1 - np.abs(n[:, 0])) * sy)[b]; return np.round(np.stack([x, y], 1) * 32767).astype(np.int16)
def packm(out, key, V, N, C, I, A, B=None): # -> meta; tartib videokarta keshi uchun
    d = np.empty(I.size, 'u4'); mo.optimize_vertex_cache(d, np.ascontiguousarray(I, 'u4').ravel(), len(d), len(V)); u, first = np.unique(d, return_index=True); o = u[np.argsort(first)]; inv = np.empty(len(V), 'i8'); inv[o] = np.arange(len(o)); d = inv[d]; V, N, C, A = V[o], N[o], C[o], A[o]; lo = V.min(0); s = (V.max(0) - lo) / 65535; s = np.maximum(s, 1e-9); q = np.round((V - lo) / s).astype(np.uint16)
    out[key + '_p'] = q.T.ravel(); out[key + '_n'] = oct16(N).T.ravel(); out[key + '_a'] = np.round(np.clip(A, 0, 1) * 255).astype(np.uint8); out[key + '_m'] = C.astype(np.uint8); B is None or out.__setitem__(key + '_b', B[o].astype(np.uint8)); dl = np.diff(d, prepend=0); zz = np.where(dl >= 0, dl * 2, -dl * 2 - 1); out[key + '_i'] = zz.astype(np.uint16 if zz.max() < 65536 else np.uint32); return dict(v=len(V), t=len(d) // 3, s=[float(x) for x in s], lo=[round(float(x), 6) for x in lo], z=1)
def silliq(P, ang=38, eps=2e-5, yuza=0): # yuza yo'nalishlaridan burchak chegarasi bilan silliq normallar (uchburchak sho'rvasi uchun)
    T = len(P); g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]).astype('f8'); a = np.linalg.norm(g, axis=1, keepdims=True); fn = g / np.maximum(a, 1e-14); e = [P[:, (i + 1) % 3] - P[:, i] for i in range(3)]; E = [x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12) for x in e]; w = np.stack([np.arccos(np.clip(-(E[i] * E[i - 1]).sum(1), -1, 1)) for i in range(3)], 1).ravel() * np.repeat(a[:, 0] if yuza else np.minimum(a[:, 0], np.quantile(a, .98)) ** .5, 3); F = np.repeat(fn, 3, 0)
    q = np.round(P.reshape(-1, 3) / eps).astype(np.int64)
    with np.errstate(over='ignore'): h = q @ np.array([1000003, 736878700001, 91267309100003], np.int64)
    o = np.argsort(h, kind='stable'); hs = h[o]; st = np.flatnonzero(np.r_[True, hs[1:] != hs[:-1]]); n = np.diff(np.r_[st, len(hs)]); N = np.empty((3 * T, 3)); ca = np.cos(np.radians(ang))
    for k in np.unique(n):
        s = st[n == k]
        for b in range(0, len(s), max(1, 4000000 // (k * k))):
            i = o[s[b:b + max(1, 4000000 // (k * k)), None] + np.arange(k)]; f = F[i]; d = np.einsum('mix,mjx->mij', f, f); m = (d > ca) * w[i][:, None, :]; N[i] = np.einsum('mij,mjx->mix', m, f)
    l = np.linalg.norm(N, axis=1, keepdims=True); return np.where(l > 1e-9, N / np.maximum(l, 1e-9), F).reshape(T, 3, 3).astype('f4')
def ogir(P, N, ang=38): # yuzasi katta uchburchak yo'nalishi ustun bo'lgan silliq normallar: panel chetlaridagi "ezilgan" ko'rinish yo'qoladi. Teskari o'ralgan uchburchak eski normali bo'yicha to'g'rilab olinadi
    g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); f = (g * N.sum(1)).sum(1) < 0; Q = np.where(f[:, None, None], P[:, [0, 2, 1]], P); M = silliq(Q, ang, yuza=1); return np.where(f[:, None, None], M[:, [0, 2, 1]], M)
def yassimi(P, N): # normal har yuzada bir xilmi (silliqlanmagan)
    d = np.abs(N - N[:, :1]).max((1, 2)) < 2e-3; return d.mean()
