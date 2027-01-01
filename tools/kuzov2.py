# O'z mashinalarimizning yaqin (LOD0) kuzovi: mayda to'rda hisoblanadi, o'tkir qirralarda normal ikkiga ajratiladi (tish-tish chetlar va dog'li soyalar yo'qoladi).
# Old lab va yon etak SDF o'rniga to'g'ridan-to'g'ri chiziladi. LOD1, LOD2, niqob va qolgan detallar o'zgarmaydi. ishlatish: kuzov2.py <eski pkl jildi> <yangi pkl jildi> <mashina...>
import sys, pickle, time, numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
import cars, carparts as cp
from carlib import Body, split
def qirra(v, n, f, ao, burch=30, guruh=42, aniq=None): # burchagi keskin joyda uchni nusxalash: har tomon o'z normali bilan
    a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).astype(np.float64); A = np.linalg.norm(a, axis=1) + 1e-18; fn = a / A[:, None]; d = np.stack([np.einsum('ij,ij->i', n[f[:, k]], fn) for k in range(3)], 1); bad = np.zeros(len(v), bool); bad[f[(d < np.cos(np.radians(burch)))]] = True
    inc = {}; [inc.setdefault(int(i), []).append((t, k)) for k in range(3) for t, i in enumerate(f[:, k]) if bad[i]]; f = f.copy(); V, N, O = [v], [n], [ao]; nx = len(v); X = []; ct = v[f].mean(1); cg = np.cos(np.radians(guruh)); W = np.minimum(A, np.median(A) * 4)
    for i, L in inc.items():
        T = np.array([t for t, _ in L]); D = ct[T] - v[i]
        if ((D @ n[i]) / (np.linalg.norm(D, axis=1) + 1e-9)).mean() > -.08: continue # ichki (botiq) burchak: silliq normal qoladi
        M = fn[T]; S = (M @ M.T) > cg; g = (S * W[T][None]) @ M; l = np.linalg.norm(g, axis=1)[:, None]; g = np.where(l > 1e-9, g / (l + 1e-20), n[i]); g = np.where((np.einsum('ij,j->i', g, n[i]) > np.cos(np.radians(burch * .6)))[:, None], n[i], g); q = np.round(g * 24).astype(int); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel()
        for k in range(len(u)):
            m = g[inv == k].mean(0); l = np.linalg.norm(m); m = m / l if l > .1 else n[i]
            X.append((i if k == 0 else nx, *(ct[T[np.flatnonzero(inv == k)]].mean(0) - v[i])))
            if k == 0: N[0][i] = m; continue
            V.append(v[i:i + 1]); N.append(m[None].astype(np.float32)); O.append(ao[i:i + 1])
            for j in np.flatnonzero(inv == k): t, c = L[j]; f[t, c] = nx
            nx += 1
    q = nx - len(v); V, N, O = np.concatenate(V), np.concatenate(N), np.concatenate(O)
    if aniq is not None and X: # qirra yonidagi normal: qirradan 8 mm ichkarida formuladan olinadi (to'r pog'onalari soyada ko'rinmasin)
        X = np.array(X); i = X[:, 0].astype(int); d = X[:, 1:]; l = np.linalg.norm(d, axis=1)[:, None] + 1e-9; m = aniq(V[i] + d * np.minimum(1, .008 / l)); ok = np.einsum('ij,ij->i', m, N[i]) > np.cos(np.radians(35)); N[i[ok]] = m[ok]
    return V, N, O, f, q
def soddala(v, n, ao, f, tgt, err=.0011, wn=.0030, wa=.010): # meshoptimizer: shakl + normal + soyalanishni birga saqlab soddalashtirish
    import os; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mash')); import mz; A = np.ascontiguousarray(np.concatenate([n, ao[:, None]], 1), 'f4'); V = np.ascontiguousarray(v, 'f4'); J = np.ascontiguousarray(f, 'u4'); d = np.zeros(J.size, 'u4'); re = np.zeros(1, 'f4'); w = np.array([wn, wn, wn, wa], 'f4')
    k = mz._f(d.ctypes.data, J.ctypes.data, J.size, V.ctypes.data, len(V), 12, A.ctypes.data, 16, w.ctypes.data, 4, None, int(tgt) * 3, err, mz.ABS, re.ctypes.data); u, inv = np.unique(d[:k], return_inverse=True); print('  soddalash', len(f), '->', k // 3, 'xato', round(float(re[0]) * 1000, 2), 'mm'); return v[u], n[u], ao[u], inv.reshape(-1, 3)
def soya(B, v, n):
    ao = np.ones(len(v))
    for d, k in ((.02, .10), (.05, .16), (.12, .24), (.26, .30), (.5, .24)): ao -= k * np.clip(1 - B.samp(v + n * d) / d, 0, 1)
    gd = np.clip((v[:, 1] - .02) / .5, 0, 1); ao *= np.where(n[:, 1] < 0, .35 + .65 * gd * (1 + n[:, 1]), 1) * (.62 + .38 * np.clip(v[:, 1] / .55, 0, 1)); return np.clip(ao, .04, 1).astype(np.float32)
def kuzov(sp, h, tgt, oraliq=240000):
    B = Body(sp, h); V, F, _, _ = marching_cubes(B.F, 0., spacing=(h,) * 3); V = (V + [a[0] for a in B.ax]).astype(np.float32); v, f = fs.simplify(V, F.astype(np.int64), target_count=oraliq, agg=3); v, n = B.surf(v)
    a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = f[:, ::-1] if np.median(np.einsum('ij,ij->i', a, n[f].mean(1))) < 0 else f; m0 = len(F); v, n, _, f, q = qirra(v, n.copy(), f, np.ones(len(v), np.float32), aniq=lambda P: B.surf(P, 0)[1])
    ao = soya(B, v, n); v, n, ao, f = soddala(v, n, ao, f, tgt); print('  mc', m0, '-> uch', len(v), 'uchburchak', len(f), 'ajratilgan', q); return B, (v, n, ao, f.astype(np.int32))
def chiziq(P, q): # siniq chiziqni teng qadamlarda qayta nuqtalash
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], q); return np.stack([np.interp(t, s, P[:, k]) for k in (0, 1)], 1)
def yumshat(P, r, it): # burchaklarni yumaloqlash (chetlari qotirilgan)
    for _ in range(it): P[1:-1] += r * ((P[:-2] + P[2:]) / 2 - P[1:-1])
    return P
def plita(P, y, t, ich, mat, tashqi): # P: tashqi chet (x, z) yo'li; qalinligi 2t, cheti yumaloq; ich: ichkariga kengligi
    q = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; N = np.stack([-T[:, 1], T[:, 0]], 1); N = N if np.einsum('ij,ij->i', N, tashqi(P)).mean() > 0 else -N
    e = t * 1.25; R = [(-ich, t, 0, 1), (-e * 1.6, t, 0, 1)] + [(-e + e * np.cos(b), t * np.sin(b), np.cos(b) / e, np.sin(b) / t) for b in np.radians([72, 48, 24, 0, -24, -48, -72])] + [(-e * 1.6, -t, 0, -1), (-ich, -t, 0, -1)]
    V, M, O = [], [], []
    for d, dy, a, b in R: l = np.hypot(a, b); a /= l; b /= l; V.append(np.stack([P[:, 0] + N[:, 0] * d, np.full(q, y + dy), P[:, 1] + N[:, 1] * d], 1)); M.append(np.stack([N[:, 0] * a, np.full(q, b), N[:, 1] * a], 1)); O.append(np.full(q, (.62 if d < -.05 else .95) if b > -.2 else .42))
    I = [(i * q + j, i * q + j + 1, i * q + q + j) for i in range(len(R) - 1) for j in range(q - 1)] + [(i * q + j + 1, i * q + q + j + 1, i * q + q + j) for i in range(len(R) - 1) for j in range(q - 1)]; V, M, O, I = np.concatenate(V).astype(np.float32), np.concatenate(M).astype(np.float32), np.concatenate(O).astype(np.float32), np.array(I, np.int32)
    a = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); ok = np.linalg.norm(a, axis=1) > 1e-10; I = I[ok]; a = a[ok]; I = I if np.median(np.einsum('ij,ij->i', a, M[I].mean(1))) > 0 else I[:, ::-1]; return V, M, O, np.full(len(V), mat, np.uint8), I
def lab(sp, y, x0, zm, ext=.045, t=.011): # old lab: SDF dagi splitter() bilan bir xil o'lchamda, uchlari yumaloq
    z = np.linspace(-zm, zm, 241); xf = sp['front'](np.full_like(z, y + .03), np.abs(z)) + ext; P = np.stack([xf, z], 1); a = np.linspace(0, 1, 24)[:-1, None]; P = np.concatenate([np.array([[x0, -zm]]) * (1 - a) + P[0] * a, P, (P[-1] * (1 - a) + np.array([[x0, zm]]) * a)[1:], np.array([[x0, zm]])]); P = chiziq(P, 260); P = yumshat(P, .9, 26); return plita(chiziq(P, 112), y, t, .16, 4, lambda Q: Q - np.array([1.2, 0]))
def etak(sp, y, xa, xb, ext=.035, t=.012): # yon etak (o'ng tomoni)
    x = np.linspace(xa, xb, 161); zf = sp['side'](x, np.full_like(x, y + .03)) + ext; P = np.stack([x, zf], 1); zi = zf.min() - .11; a = np.linspace(0, 1, 16)[:-1, None]; P = np.concatenate([np.array([[xa, zi]]) * (1 - a) + P[0] * a, P, (P[-1] * (1 - a) + np.array([[xb, zi]]) * a)[1:], np.array([[xb, zi]])]); P = chiziq(P, 230); P = yumshat(P, .9, 18); return plita(chiziq(P, 72), y, t, .10, 4, lambda Q: Q - np.array([(xa + xb) / 2, .5]))
def detal(n, sp): # carparts dagi ro'yxat; splitter va skirt o'rniga silliq plita
    olin = {}; s0, k0 = cp.splitter, cp.skirt; cp.splitter = lambda *a, **k: ('LAB', a, k); cp.skirt = lambda *a, **k: ('ETAK', a, k)
    try: P = cp.PARTS[n](sp)
    finally: cp.splitter, cp.skirt = s0, k0
    R = []
    for p in P:
        if p[0] == 'LAB': R.append(lab(*p[1], **p[2]))
        elif p[0] == 'ETAK': v, m, o, mt, I = etak(*p[1], **p[2]); k = np.array([1, 1, -1], np.float32); R += [(v, m, o, mt, I), (v * k, m * k, o, mt, I[:, ::-1])]
        else: R.append(cp.poly(*p[:6]))
    return cp.join(R)
if __name__ == '__main__':
    d0, d1 = sys.argv[1:3]; TG = {}
    for n in sys.argv[3:]:
        t0 = time.time(); A, meta = pickle.load(open(f'{d0}/{n}.pkl', 'rb')); sp = cars.SPECS[n](); B, L = kuzov(sp, .0062, TG.get(n, 64000)); v, nn, ao, f = L; eski = (meta['body'][0]['t'], meta['parts'][0]['t']); meta['body'][0] = cp.enc(A, 'body0', v, nn, ao, None, f); meta['parts'][0] = cp.enc(A, 'parts0', *detal(n, sp)); pickle.dump((A, meta), open(f'{d1}/{n}.pkl', 'wb')); print(n, 'kuzov', eski[0], '->', meta['body'][0]['t'], 'detal', eski[1], '->', meta['parts'][0]['t'], round(time.time() - t0, 1), 's')
