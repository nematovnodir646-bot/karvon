# teksturadagi rang chegaralarini geometriyaga aylantirish: uchburchaklar UV tekisligida rang hududlari bo'yicha kesiladi
import numpy as np; from manifold3d import CrossSection as CS, triangulate
def yorliq(img, ranglar): # eng yaqin rang raqami (sRGB 0..1)
    d = ((img[:, :, None] - np.asarray(ranglar, 'f4')[None, None]) ** 2).sum(-1); return d.argmin(-1)
def tozala(L, n, kichik=12, med=3): # yakka piksellar va mayda orollarni yo'qotish
    import scipy.ndimage as nd
    if med > 1: F = np.stack([nd.uniform_filter((L == i).astype('f4'), med) for i in range(n)]); L = F.argmax(0)
    for i in range(n):
        l, k = nd.label(L == i)
        if not k: continue
        s = np.bincount(l.ravel()); m = (s < kichik)[l] & (l > 0)
        if m.any(): _, (a, b) = nd.distance_transform_edt(m, return_indices=True); L = np.where(m, L[a, b], L)
    return L
def konturlar(m, sigma=.7, tol=.35, kat=1): # ikkilik maska -> piksel birligidagi CrossSection (y pastga)
    import scipy.ndimage as nd; from skimage.measure import find_contours, approximate_polygon
    a = np.pad(m.astype('f4'), 4, mode='edge'); a = nd.zoom(a, kat, order=1) if kat > 1 else a; a = nd.gaussian_filter(a, sigma * kat) if sigma else a; a = np.pad(a, 2, constant_values=0); P = []
    for c in find_contours(a, .5):
        c = approximate_polygon((c - 2) / kat - 4, tol)
        if len(c) > 3: P.append(np.stack([c[:-1, 1] + .5, c[:-1, 0] + .5], 1))
    if not P: return None
    ar = sum(float((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) for p in P); return CS(P if ar > 0 else [p[::-1] for p in P]) # tashqi konturlar musbat, teshiklar manfiy yo'nalishda
def kes_tx(P, N, UV, L, n, sigma=.7, tol=.35, ham=None): # -> P, N, UV, yorliq (har uchburchak bitta rangda). L: yorliqlar rasmi (H,W), n: nechta; 0 - fon
    H, W = L.shape; ham = ham or {}; R = [None] + [konturlar(L == i, ham.get(i, (sigma, tol))[0], ham.get(i, (sigma, tol))[1]) for i in range(1, n)]; uv = UV - np.floor(UV.min(1, keepdims=True) + 1e-4); q = np.stack([uv[..., 0] * W, (1 - uv[..., 1]) * H], -1).astype('f8')
    ch = np.zeros((H, W), 'i4'); ch[:, 1:] |= L[:, 1:] != L[:, :-1]; ch[1:] |= L[1:] != L[:-1]; import scipy.ndimage as nd; ch = nd.binary_dilation(ch > 0, iterations=2); I = np.pad(ch.astype('i8').cumsum(0).cumsum(1), ((1, 0), (1, 0))); lo = np.clip(np.floor(q.min(1)).astype(int) - 1, 0, [W - 1, H - 1]); hi = np.clip(np.ceil(q.max(1)).astype(int) + 1, 1, [W, H]); bor = I[hi[:, 1], hi[:, 0]] - I[lo[:, 1], hi[:, 0]] - I[hi[:, 1], lo[:, 0]] + I[lo[:, 1], lo[:, 0]] > 0; c = q.mean(1); lb = L[np.clip(c[:, 1].astype(int), 0, H - 1), np.clip(c[:, 0].astype(int), 0, W - 1)]
    oP, oN, oU, oL = [P[~bor]], [N[~bor]], [UV[~bor]], [lb[~bor]]; e = lambda a, b: (a[0] * b[1] - a[1] * b[0])
    for t in np.flatnonzero(bor):
        T = q[t]; ar = e(T[1] - T[0], T[2] - T[0])
        if abs(ar) < 1e-7: oP.append(P[t][None]); oN.append(N[t][None]); oU.append(UV[t][None]); oL.append(lb[t][None]); continue
        rem = CS([T if ar > 0 else T[::-1]]); part = []
        for i in range(1, n):
            if R[i] is None: continue
            a = rem ^ R[i]
            if not a.is_empty(): part.append((i, a)); rem = rem - R[i]
        part.append((0, rem))
        for i, s in part:
            pl = [p for p in s.to_polygons() if len(p) > 2]
            if not pl: continue
            V = np.concatenate(pl); tr = np.asarray(triangulate(pl)); 
            if not len(tr): continue
            X = V[tr]; d = np.abs((X[:, 1, 0] - X[:, 0, 0]) * (X[:, 2, 1] - X[:, 0, 1]) - (X[:, 1, 1] - X[:, 0, 1]) * (X[:, 2, 0] - X[:, 0, 0])); X = X[d > 1e-5]
            if not len(X): continue
            r = X - T[0]; a, b = T[1] - T[0], T[2] - T[0]; w1 = (r[..., 0] * b[1] - r[..., 1] * b[0]) / ar; w2 = (a[0] * r[..., 1] - a[1] * r[..., 0]) / ar; w = np.stack([1 - w1 - w2, w1, w2], -1)
            if ar < 0: w = w[:, ::-1]
            m = w @ N[t]; m /= np.maximum(np.linalg.norm(m, axis=-1, keepdims=True), 1e-9); oP.append((w @ P[t]).astype('f4')); oN.append(m.astype('f4')); oU.append((w @ UV[t]).astype('f4')); oL.append(np.full(len(X), i))
    return np.concatenate(oP).astype('f4'), np.concatenate(oN).astype('f4'), np.concatenate(oU).astype('f4'), np.concatenate(oL)
def almashtir(s, k, L, sinflar, **kw): # s: Soup; k ichidagi uchburchaklar kesiladi, yangi material 'K:<sinf>[:guruh]' beriladi. sinflar: yorliq -> 'DR' | 'GB:1' | None (tashlanadi)
    from km import Soup; P, N, U, l = kes_tx(s.P[k], s.N[k], s.UV[k], L, len(sinflar), **kw); mats = list(s.mats); M = np.zeros(len(P), s.M.dtype); O = np.full(len(P), s.O[k][0] if k.any() else 0); ok = np.ones(len(P), bool)
    for i, c in enumerate(sinflar):
        if c is None: ok &= l != i; continue
        m = 'K:' + c; mats = mats if m in mats else mats + [m]; M[l == i] = mats.index(m)
    q = Soup(np.concatenate([s.P[~k], P[ok]]), np.concatenate([s.N[~k], N[ok]]), np.concatenate([s.UV[~k], U[ok]]), np.concatenate([s.M[~k], M[ok]]), np.concatenate([s.O[~k], O[ok]]), mats, s.objs); print('   kesildi', int(k.sum()), '->', int(ok.sum())); return q
