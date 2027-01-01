# 2-bosqich: xom uchburchaklar -> o'yin uchun: tasnif, panjara yuzalari, ko'rinmasini olish, 3 LOD, AO. Natija: D/ty_<mashina>.npz (keyin yig.py qadoqlaydi)
import sys, time; from sinf import *; from mz import *
import scipy.ndimage as nd
car = sys.argv[1]; T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:5.1f}s]', car, *a, flush=True)
def gridsurf(t, cell, cls, etak=6): # panjara uchburchaklari -> silliq yupqa yuza; har qo'shni bo'lak alohida (etak < 0: kuzov terisidan chiqqan joyi butunlay olinadi)
    qat, etak = etak < 0, abs(etak)
    P = t.P; q = np.floor(P.mean(1) / .05).astype(int); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); from scipy.spatial import cKDTree; pr = np.array(list(cKDTree(u).query_pairs(1.8))); G = sp.coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (len(u), len(u))) if len(pr) else sp.coo_matrix((len(u), len(u))); nc, l = connected_components(G, directed=False); lt = l[inv]; out = []
    for j in range(nc):
        p = P[lt == j]; 
        if len(p) < 200: continue
        w = area(p); x = p.mean(1); c = (x * w[:, None]).sum(0) / w.sum(); M = ((x - c) * w[:, None]).T @ (x - c); e, v = np.linalg.eigh(M); n = v[:, 0]; ext = c - np.array([0., .45, 0]); n = n * np.sign(n @ (c * np.array([1, .2, 1])) or 1); a = np.cross([0, 1, 0], n); a /= np.linalg.norm(a); b = np.cross(n, a); f = np.stack([a, b, n], 1)
        q = (p - c) @ f; g = .005; lo = q.reshape(-1, 3).min(0) - .03; hi = q.reshape(-1, 3).max(0) + .03; W, H = np.ceil((hi - lo)[:2] / g).astype(int) + 1; occ = np.zeros((H, W)); hs = np.full((H, W), -9.)
        s = np.concatenate([(q * np.array(k)[None, :, None]).sum(1) for k in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.34, .33, .33))]); ij = np.round((s[:, :2] - lo[:2]) / g).astype(int); occ[ij[:, 1], ij[:, 0]] = 1; np.maximum.at(hs, (ij[:, 1], ij[:, 0]), s[:, 2])
        r = int(np.ceil(cell * .75 / g)); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; B = (xx * xx + yy * yy) <= r * r + 1; m = nd.binary_closing(np.pad(occ > 0, r + 2), B)[r + 2:-r - 2, r + 2:-r - 2]; hv = np.where(hs > -8, hs, 0); k = (hs > -8).astype(float); sg = cell / g * .7; hh = nd.gaussian_filter(hv, sg) / np.maximum(nd.gaussian_filter(k, sg), 1e-6)
        gy, gx = np.gradient(hh, g); mm = nd.binary_dilation(m, iterations=int(etak)) if etak else m.copy(); dd, (iy, ix) = nd.distance_transform_edt(~m, return_indices=True); skirt = dd * g; hh = np.where(m, hh, hh[iy, ix] - np.minimum(skirt, .04) ** 2 * 20 - skirt * .60); hh = np.where(mm, hh, 0); gy, gx = np.gradient(np.where(mm, hh, hh[iy, ix]), g); yy_, xx_ = np.nonzero(mm); p_ = np.stack([xx_ * g + lo[0], yy_ * g + lo[1], hh[mm]], 1) @ f.T + c; far = (skirt[mm] > .006); o1, t1, _, _ = RB.hit(p_ + n * .001, np.tile(n, (len(p_), 1))); o2, t2, _, _ = RB.hit(p_, np.tile(-n, (len(p_), 1))); ust = (far | qat) & ~((o1 >= 0) & (t1 < .10)) & (o2 >= 0) & (t2 < .035); mm[yy_[ust], xx_[ust]] = False; ust.any() and log('panjara etagi kuzov ustida', int(ust.sum()), 'olib tashlandi'); idx = np.full((H, W), -1); idx[mm] = np.arange(mm.sum()); Y, X = np.nonzero(mm); V = np.stack([X * g + lo[0], Y * g + lo[1], hh[mm]], 1) @ f.T + c; N = np.stack([-gx[mm], -gy[mm], np.ones(mm.sum())], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); N = N @ f.T; c4 = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); c4 = c4[(c4 >= 0).all(1)]; I = np.concatenate([c4[:, [0, 1, 2]], c4[:, [0, 2, 3]]]).astype(np.uint32); V, N, C, I = compact(V.astype('f4'), N.astype('f4'), np.full(len(V), K[cls]), I); out.append(simp(V, N, C, I, 1.2e-3, wn=.02)); a_, b_ = V.min(0).round(2), V.max(0).round(2); log('panjara', NOM[K[cls]], len(p), '->', len(out[-1][3]), a_, b_)
    return out
from sinf8 import norm8, TASNIF8, DY8; s = norm8(car) if car in TASNIF8 else norm(car)
if car == 'chiron': from orqa_chiron import tuzat; s = tuzat(s)
if car in ('r8', 'm3', 'agera'): from qosh import tuzat; s = tuzat(car, s)
c = (TASNIF8 if car in TASNIF8 else TASNIF)[car](s); log('uchburchak', len(s.P))
if car in DY8: s.P = s.P + np.array([0, DY8[car], 0], 'f4'); [setattr(q[0], 'P', q[0].P + np.array([0, DY8[car], 0], 'f4')) for q in c.lat]
for o in np.unique(s.O[c.g != 9]): # silliqlanmagan qismlarga silliq normal
    i = np.flatnonzero(s.O == o); fl = np.abs(s.N[i] - s.N[i][:, :1]).max((1, 2)) < 2e-3
    if fl.mean() > .3 and c.g[i[0]] != 9 and not (c.c[i] == 99).all(): n = silliq(s.P[i], 40 if car != 'svj' else 30); s.N[i[fl]] = n[fl]
if car in ('genesis', 'brabus'): k = np.isin(c.c, [K['PA'], K['PB']]) & (c.g == 0); s.N[k] = ogir(s.P[k], s.N[k]) # manbada bo'yoq normallari notekis: yassi panellar tekis, chetlari toza bo'lsin
log('normallar')
G = {}
for g in (0, 1, 2, 3, 4, 5):
    k = (c.g == g) & (c.c >= 0) & (c.c != 99)
    if k.any(): G[g] = weld(s.P[k], s.N[k], c.c[k])
RB = Ray(np.ascontiguousarray(s.P[(c.c != 99) & (c.g == 0)], 'f4')); lat = [x for (t, cls, cell, e_) in c.lat for x in gridsurf(t, cell, cls, 6 if e_ is True else e_)]; del s
PRE = dict(m4=1.2e-4, svj=1.5e-4, t4=2e-4, chiron=1.5e-4, r8=1.5e-4, m3=1.2e-4, agera=1.5e-4, huayra=6e-5, vaz=6e-5).get(car, 1.5e-4)
for g in G: V, N, C, I = G[g]; n0 = len(I); G[g] = simp(V, N, C, I, PRE if g in (0, 1) else 3e-4, wn=.03); log('guruh', g, n0, '->', len(G[g][3]))
if lat: G[0] = join([G[0], *lat])
np.savez(D + f'pre_{car}.npz', **{f'{g}_{q}': x for g, t in G.items() for q, x in zip('VNCI', t)}); log('tayyor')
