# Mashina kuzovi: balandlik-maydonlar kesishmasi (silliq max) -> marching cubes -> soddalashtirish -> proyeksiyali SDF niqoblar
# o'qlar: x oldinga, y yuqoriga, z yon (simmetrik). birlik: metr
import numpy as np, fast_simplification as fs
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator, CubicSpline, Akima1DInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter
def cur(p, k='a'): p = np.array(sorted(p), float); f = (Akima1DInterpolator if k == 'a' and len(p) > 4 else PchipInterpolator)(p[:, 0], p[:, 1]); a, b = p[0], p[-1]; return lambda x: np.where(x < a[0], a[1], np.where(x > b[0], b[1], np.nan_to_num(f(np.clip(x, a[0], b[0])))))
def table(rows, kx='c'): # rows: [(kalit, [(t, v)...])] -> f(key, t) ikki o'lchamli interpolyatsiya
    ks = np.array([r[0] for r in rows], float); cs = [cur(r[1]) for r in rows]
    o = np.argsort(ks); ks = ks[o]; cs = [cs[i] for i in o]
    def f(K, Tt):
        K, Tt = np.broadcast_arrays(np.asarray(K, float), np.asarray(Tt, float)); sh = K.shape; K, Tt = np.clip(K.ravel(), ks[0], ks[-1]), Tt.ravel(); V = np.stack([c(Tt) for c in cs]); g = PchipInterpolator(ks, V, axis=0) if kx == 'p' or len(ks) < 4 else Akima1DInterpolator(ks, V, axis=0)
        i = np.clip(np.searchsorted(ks, K, 'right') - 1, 0, len(ks) - 2); j = np.arange(len(K)); d = K - ks[i]; c = g.c; return (((c[0][i, j] * d + c[1][i, j]) * d + c[2][i, j]) * d + c[3][i, j]).reshape(sh)
    return f
def crease(rows, yc, kx='c'): # yon sirt: xarakter chizig'i (yc) bo'ylab buzilmasdan interpolyatsiya
    Y = cur(yc); lo, hi = rows[0][1][0][0], 1.4; w = lambda y, c: np.where(y < c, lo + (y - lo) * (.7 - lo) / (c - lo), .7 + (y - c) * (hi - .7) / (hi - c)); R = [(k, [(float(w(np.array(a, float), Y(np.array(k, float)))), b) for a, b in r]) for k, r in rows]; f = table(R, kx); return lambda x, y: f(x, w(y, Y(x)))
def smax(a, b, r): h = np.maximum(r - np.abs(a - b), 0) / r; return np.maximum(a, b) + h * h * r * .25
def smin(a, b, r): return -smax(-a, -b, r)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def sdpoly(P, X, Y, r=0.): # ko'pburchak SDF; r — burchak yumaloqlash
    P = np.array(P, float); X, Y = np.broadcast_arrays(X, Y)
    if r: # ichkariga siljitib, keyin tashqariga
        A = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) / 2; e = np.roll(P, -1, 0) - P; n = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None] * np.sign(A); Q = []
        for i in range(len(P)): n0, n1 = n[i - 1], n[i]; m = n0 + n1; Q.append(P[i] - m / max(np.dot(m, m) / 2, .25) * r)
        P = np.array(Q)
    d = np.full(X.shape, 1e9, np.float32); s = np.ones(X.shape, np.float32)
    for i in range(len(P)):
        a, b = P[i], P[i - 1]; ex, ey = b - a; wx, wy = X - a[0], Y - a[1]; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2); c = np.stack([Y >= a[1], Y < b[1], ex * wy > ey * wx]); s = np.where(c.all(0) | (~c).all(0), -s, s)
    return s * np.sqrt(d) - r
def sdline(P, X, Y):
    P = np.array(P, float); d = np.full(X.shape, 1e9, np.float32)
    for a, b in zip(P[:-1], P[1:]): e = b - a; wx, wy = X - a[0], Y - a[1]; t = np.clip((wx * e[0] + wy * e[1]) / (e @ e + 1e-12), 0, 1); d = np.minimum(d, np.hypot(wx - e[0] * t, wy - e[1] * t))
    return d
def curve(P, n=8): # nuqtalardan silliq siniq chiziq
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, t[-1], (len(P) - 1) * n + 1); return np.stack([PchipInterpolator(t, P[:, k])(u) for k in (0, 1)], 1)
def disp(P, X, Y, depth, bev=.02, r=.01): # mayda (<1.6 sm) o'yiqlar geometriyada emas, shaderda
    if depth < .016: return 0. * np.asarray(X + Y)
    bev = max(bev, .017); return depth * ss(bev, -bev, sdpoly(P, X, Y, r) + bev)
class Body:
    def __init__(s, sp, h=.0115): s.sp = sp; s.h = h; b = sp['box']; s.ax = [np.arange(b[i][0], b[i][1] + h, h, dtype=np.float32) for i in range(3)]; s.field()
    def field(s):
        sp = s.sp; x, y, z = s.ax; h = s.h; az = np.abs(z); XY = np.meshgrid(x, y, indexing='ij'); XZ = np.meshgrid(x, az, indexing='ij'); YZ = np.meshgrid(y, az, indexing='ij')
        def nrm(f, e): a, b = np.gradient(f, h); return 1 / np.sqrt(1 + np.minimum(a * a + b * b, 9)).astype(np.float32)
        def mk(f, a, b): return np.asarray(f(a, b), np.float32)
        top = mk(sp['top'], *XZ); side = mk(sp['side'], *XY); fr = mk(sp['front'], *YZ); re = mk(sp['rear'], *YZ); bot = mk(sp['bot'], *XZ); X, Y, Z = x[:, None, None], y[None, :, None], az[None, None, :]
        r = sp.get('r', (.05, .10, .10, .03)); g = (Y - top[:, None, :]) * nrm(top, 0)[:, None, :]; g2 = (Z - side[:, :, None]) * nrm(side, 0)[:, :, None]; F = smax(g, g2, np.float32(r[0])); g = (X - fr[None]) * nrm(fr, 0)[None]; F = smax(F, g, np.float32(r[1])); g = (re[None] - X) * nrm(re, 0)[None]; F = smax(F, g, np.float32(r[2]))
        if 'roof' in sp: roof = mk(sp['roof'], *XZ); cab = mk(sp['cab'], *XY); C = smax((Y - roof[:, None, :]) * nrm(roof, 0)[:, None, :], (Z - cab[:, :, None]) * nrm(cab, 0)[:, :, None], np.float32(sp.get('rc', .07))); C = np.maximum(C, sp.get('cy', .5) - Y); F = smin(F, C, np.float32(sp.get('rj', .035)))
        for f in sp.get('add', []): F = smin(F, f(X, Y, Z).astype(np.float32), np.float32(.02))
        F = smax(F, (bot[:, None, :] - Y), np.float32(r[3]))
        for wx, wy, ra, zi in sp['wells']: c = ra - np.hypot(X - wx, Y - wy); c = np.minimum(c, Z - zi).astype(np.float32); F = smax(F, c, np.float32(.012))
        for f in sp.get('sub', []): F = smax(F, -f(X, Y, Z).astype(np.float32), np.float32(.012))
        s.F = F.astype(np.float32)
    def samp(s, P, o=1): return map_coordinates(s.F, [(P[:, i] - s.ax[i][0]) / s.h for i in range(3)], order=o, mode='nearest')
    def grad(s, P, e=.008): return np.stack([s.samp(P + d) - s.samp(P - d) for d in np.eye(3) * e], 1)
    # aniq maydon: nuqtalarda formulaning o'zi hisoblanadi (panjara shovqinisiz) -> tekis akslar
    def nk(s, P, e=.004):
        sp = s.sp; x, y, z = P[:, 0], P[:, 1], np.abs(P[:, 2]); K = {}
        def g(k, f, a, b): da = (f(a + e, b) - f(a - e, b)) / (2 * e); db = (f(a, b + e) - f(a, b - e)) / (2 * e); K[k] = 1 / np.sqrt(1 + np.minimum(da * da + db * db, 9))
        g('top', sp['top'], x, z); g('side', sp['side'], x, y); g('front', sp['front'], y, z); g('rear', sp['rear'], y, z)
        if 'roof' in sp: g('roof', sp['roof'], x, z); g('cab', sp['cab'], x, y)
        return K
    def pt(s, P, K):
        sp = s.sp; X, Y, Z = P[:, 0], P[:, 1], np.abs(P[:, 2]); r = sp.get('r', (.05, .10, .10, .03)); F = smax((Y - sp['top'](X, Z)) * K['top'], (Z - sp['side'](X, Y)) * K['side'], r[0]); F = smax(F, (X - sp['front'](Y, Z)) * K['front'], r[1]); F = smax(F, (sp['rear'](Y, Z) - X) * K['rear'], r[2])
        if 'roof' in sp: C = smax((Y - sp['roof'](X, Z)) * K['roof'], (Z - sp['cab'](X, Y)) * K['cab'], sp.get('rc', .07)); F = smin(F, np.maximum(C, sp.get('cy', .5) - Y), sp.get('rj', .035))
        for f in sp.get('add', []): F = smin(F, f(X, Y, Z), .02)
        F = smax(F, sp['bot'](X, Z) - Y, r[3])
        for wx, wy, ra, zi in sp['wells']: F = smax(F, np.minimum(ra - np.hypot(X - wx, Y - wy), Z - zi), .012)
        for f in sp.get('sub', []): F = smax(F, -f(X, Y, Z), .012)
        return F
    def surf(s, v, it=2, e=.0022):
        v = v.astype(np.float64)
        for k in range(it + 1):
            K = s.nk(v); g = np.stack([s.pt(v + d, K) - s.pt(v - d, K) for d in np.eye(3) * e], 1) / (2 * e); L = np.linalg.norm(g, axis=1) + 1e-9; n = g / L[:, None]
            if k < it: v = v - n * np.clip(s.pt(v, K) / np.maximum(L, .4), -.004, .004)[:, None]
        return v.astype(np.float32), n.astype(np.float32)
    def mesh(s, targets, lmax=(.09, .2, .6)):
        V, Fc, _, _ = marching_cubes(s.F, 0., spacing=(s.h,) * 3); V += [a[0] for a in s.ax]; V = V.astype(np.float32); out = []; print('  mc', len(V), len(Fc))
        for q, t in enumerate(targets):
            v, f = fs.simplify(V, Fc.astype(np.int64), target_count=int(t), agg=5 if t > 12000 else 7 if t > 3000 else 9) if t < len(Fc) else (V, Fc)
            v, f = split(v, f, lmax[q]); v, n = s.surf(v)
            a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); m = np.einsum('ij,ij->i', a, n[f].mean(1)); f = f[:, ::-1] if np.median(m) < 0 else f; ao = np.ones(len(v))
            for d, k in ((.02, .10), (.05, .16), (.12, .24), (.26, .30), (.5, .24)): ao -= k * np.clip(1 - s.samp(v + n * d) / d, 0, 1)
            gd = np.clip((v[:, 1] - .02) / .5, 0, 1); ao *= np.where(n[:, 1] < 0, .35 + .65 * gd * (1 + n[:, 1]), 1) * (.62 + .38 * np.clip(v[:, 1] / .55, 0, 1)); out.append((v, n, np.clip(ao, .04, 1), f.astype(np.int32))); print('  lod', q, len(v), len(f))
        return out
def split(v, f, L, it=5): # uzun qirralarni ikkiga bo'lish
    v = v.astype(np.float64); f = f.astype(np.int64)
    for _ in range(it):
        E = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); K = np.sort(E, 1); k = K[:, 0] * len(v) + K[:, 1]; u, i, inv = np.unique(k, return_index=True, return_inverse=True); a, b = K[i, 0], K[i, 1]; lg = np.linalg.norm(v[a] - v[b], axis=1) > L
        if not lg.any(): break
        nid = np.full(len(u), -1, np.int64); nid[lg] = len(v) + np.arange(lg.sum()); v = np.concatenate([v, (v[a[lg]] + v[b[lg]]) / 2]); m = nid[inv].reshape(3, -1).T; c = (m >= 0).sum(1); R = [f[c == 0]]
        for j in range(3): # bitta qirra
            s1 = (c == 1) & (m[:, j] >= 0); A, B, C, M = f[s1, j], f[s1, (j + 1) % 3], f[s1, (j + 2) % 3], m[s1, j]; R += [np.stack([A, M, C], 1), np.stack([M, B, C], 1)]
            s2 = (c == 2) & (m[:, j] < 0); A, B, C, M1, M2 = f[s2, j], f[s2, (j + 1) % 3], f[s2, (j + 2) % 3], m[s2, (j + 1) % 3], m[s2, (j + 2) % 3]; d1 = np.linalg.norm(v[A] - v[M1], axis=1) < np.linalg.norm(v[B] - v[M2], axis=1); R += [np.stack([M2, M1, C], 1), np.where(d1[:, None], np.stack([A, B, M1], 1), np.stack([A, B, M2], 1)), np.where(d1[:, None], np.stack([A, M1, M2], 1), np.stack([B, M1, M2], 1))]
        s3 = c == 3; A, B, C = f[s3].T; M0, M1, M2 = m[s3].T; R += [np.stack([A, M0, M2], 1), np.stack([M0, B, M1], 1), np.stack([M2, M1, C], 1), np.stack([M0, M1, M2], 1)]; f = np.concatenate(R)
    return v, f
R_ = .064 # SDF qamrovi (m)
def masks(sp, W=1024): # 4 proyeksiya: yon(x,y) tepa(x,z) old(z,y) orqa(z,y); R shisha, G choklar, B qora, A chiroq
    (x0, x1), (y0, y1), (z0, z1) = sp['box']; z1 = max(z1, -z0); px = (x1 - x0) / W; hs, ht = int(round((y1 - y0) / px)), int(round(z1 / px)); wf = W // 2; pf = z1 / wf * 1.; hf = int(round((y1 - y0) / pf)); H = hs + ht + hf; A = np.zeros((H, W, 4), np.float32); m = sp['mask']
    def fill(o, X, Y, q):
        L = [np.full(X.shape, R_, np.float32) for _ in range(4)]
        for k, i in (('glass', 0), ('black', 2), ('light', 3)):
            for P in q.get(k, []): P, r = P if isinstance(P, tuple) else (P, .012); L[i] = np.minimum(L[i], sdpoly(P, X, Y, r))
        for P in q.get('hole', []): P, r = P if isinstance(P, tuple) else (P, .012); L[0] = np.maximum(L[0], -sdpoly(P, X, Y, r))
        for P in q.get('gap', []): L[1] = np.minimum(L[1], sdline(P, X, Y))
        for i, v in enumerate(L): A[o[0]:o[0] + X.shape[0], o[1]:o[1] + X.shape[1], i] = np.clip(v / R_ * .5 + .5, 0, 1) if i != 1 else np.clip(v / R_, 0, 1)
    Y, X = np.meshgrid(y1 - (np.arange(hs) + .5) * px, x0 + (np.arange(W) + .5) * px, indexing='ij'); fill((0, 0), X, Y, m['side']); Z, X = np.meshgrid((np.arange(ht) + .5) * px, x0 + (np.arange(W) + .5) * px, indexing='ij'); fill((hs, 0), X, Z, m['top'])
    Y, Z = np.meshgrid(y1 - (np.arange(hf) + .5) * pf, (np.arange(wf) + .5) * pf, indexing='ij'); fill((hs + ht, 0), Z, Y, m['front']); fill((hs + ht, wf), Z, Y, m['rear'])
    return (A * 255 + .5).astype(np.uint8), dict(x0=x0, x1=x1, y0=y0, y1=y1, z1=z1, W=W, H=H, hs=hs, ht=ht, hf=hf, px=px, pf=pf)
