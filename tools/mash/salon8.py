# salon: yangi sakkiz mashina. O'z saloni bor modellar: ko'rinadigan qismi olinadi, yengillashtiriladi, rul o'z o'qiga keltiriladi; LaFerrari va Formula 2 kabinasi yasaladi -> sal_<mashina>.pkl
import sys, time, pickle
from sinf import *; from mz import *; from yasa import *; from sinf8 import W8S, EYE8, DY8
car = sys.argv[1]; T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:5.1f}s]', car, *a, flush=True); EYE = EYE8[car]; dy = DY8.get(car, 0)
EK = dict( # jonli ekranlar: [x, y, z, eni, bo'yi, qiyalik, tur] (tur 1 - markaziy ekran), DY8 siz
    amg=[[.0752, .7722, -.4018, .1250, .0990, -.0873, 0]],
    ghost=[[.6500, 1.0385, -.4023, .2860, .0960, -.4600, 0], [.5990, 1.0190, -.0007, .2440, .1180, -.6946, 1]],
    brabus=[[.5735, 1.3040, -.4256, .2981, .1020, -.2760, 0], [.5735, 1.3030, -.0279, .2981, .1098, -.2752, 1]],
    genesis=[[.4560, .8752, -.3716, .2680, .0860, 0, 0]],
    mie=[[.8510, .7694, -.4043, .3110, .0900, -.1302, 0, 0, [[.0085, 0, .0363, 0], [-.0032, .0777, .0229, 0], [-.0032, -.0777, .0229, 0], [-.0219, .1318, .0230, 0], [-.0219, -.1318, .0230, 0]]], [.6325, .6290, 0, .1929, .3412, -1.2994, 1]], # beshta dumaloq asbob
    mistral=[[.8013, .7829, -.3900, .3240, .1700, -.3030, 0, 0, [[.0285, 0, .0555, 0], [-.0301, .1070, .0540, -.0104], [-.0301, -.1070, .0540, -.0104]]]]) # uchta dumaloq asbob: [tik, yon, radius, chuqurlik]
OCHIQ = car in ('mistral', 'f2') # tomi yo'q: salon tashqaridan ham ko'p ko'rinadi
d = np.load(D + f'pre_{car}.npz'); G = {g: tuple(d[f'{g}_{q}'] for q in 'VNCI') for g in range(6) if f'{g}_V' in d}; SL = lambda q: q[0][q[3]]
def rul_joyi(q): # chambarak tekisligi va markazi -> (markaz, qiyalik, radius); GT rullarida faqat dastak qismi bo'yicha
    V = q[0].astype('f8'); k_ = np.isin(q[2][q[3][:, 0]], [K['AA']]) if car in ('genesis', 'amg') else np.ones(len(q[3]), bool); V = V[np.unique(q[3][k_])]; T = q[0].astype('f8')[q[3][k_]]; w = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); P = T.mean(1); m = np.ones(len(P), bool)
    for _ in range(4):
        c = (P[m] * w[m, None]).sum(0) / w[m].sum(); X = (P[m] - c) * np.sqrt(w[m, None]); n = np.linalg.svd(X, full_matrices=False)[2][2]; n = n * (-1 if n[0] > 0 else 1); n[2] = 0; n /= np.linalg.norm(n); a = np.arctan2(-n[1], -n[0]); L = P @ rot('z', a); u = (L[:, 1].min() + L[:, 1].max()) / 2; z = (L[:, 2].min() + L[:, 2].max()) / 2; r = np.hypot(L[:, 1] - u, L[:, 2] - z); m = r > np.quantile(r, .985) * .80
    L = V @ rot('z', a); r = np.hypot(L[:, 1] - u, L[:, 2] - z); k = r > r.max() * .86; x = np.median(L[k, 0]); return np.array([x, u, z]) @ rot('z', a).T, float(a), float(r.max())
def rul_ol():
    q = G[4]; wc, a, R0 = rul_joyi(q); V = ((q[0] - wc) @ rot('z', a)).astype('f4'); N = (q[1] @ rot('z', a)).astype('f4'); V, N, C, I = V, N, q[2], q[3]; R_ = Ray(np.ascontiguousarray(V[I], 'f4')); k = visible(V, I, R_, [(-.45, .10, 0), (-.40, .18, .15), (-.40, .18, -.15)], nd=40); V, N, C, I = compact(V, N, C, I[k])
    (V, N, C, I), _ = tashqariga(V, N, C, I, R_); (V, N, C, I), nq = ikki_qavat(V, N, C, I, R_, Ray, [K[x] for x in ('LE', 'LA', 'AA', 'IP', 'IM')], d0=.0022, lim=.16); log('rul ikki qavat', nq)
    for e in (2.5e-4, 4e-4, 6e-4, 9e-4, 1.3e-3, 1.8e-3):
        V, N, C, I = simp(V, N, C, I, e, wn=.010)
        if len(I) < 6200: break
    I = orient(V, N, I); A = bake(V, N, I, Ray(np.ascontiguousarray(V[I], 'f4')), rays=36, dist=.12); log('rul', len(q[3]), '->', len(I), 'markaz', wc.round(4).tolist(), 'qiyalik', round(a, 4), 'R', round(R0, 3)); return (V, N, C, I, A), wc, a
def salon_ol(maqsad=50000):
    V, N, C, I = G[2]; ko = [EYE, (EYE[0] + .12, EYE[1] - .04, EYE[2]), (EYE[0] - .1, EYE[1] + .05, EYE[2] * .4), (EYE[0], EYE[1], -EYE[2]), (EYE[0] - .35, EYE[1] + .06, 0)] + ([(EYE[0] - 1.0, EYE[1], s * .38) for s in (1, -1)] if car in ('ghost', 'brabus', 'mie') else [])
    R_ = Ray(np.ascontiguousarray(np.concatenate([SL(G[g]) for g in (0, 2, 3, 5) if g in G]), 'f4')); k = visible(V, I, R_, ko, nd=36); n0 = len(I); V, N, C, I = compact(V, N, C, I[k]); n1 = len(I)
    (V, N, C, I), u = tashqariga(V, N, C, I, R_); wn = .012
    for e in (4e-4, 6e-4, 9e-4, 1.2e-3, 1.6e-3, 2.2e-3, 3e-3):
        V, N, C, I = simp(V, N, C, I, e, wn=wn)
        if len(I) < maqsad: break
        wn = max(.005, wn * .85)
    log('salon', n0, 'ko‘rinadigan', n1, 'teskari', round(u, 3), '->', len(I), 'aniqlik', e); return V, N, C, I
def ekran_chiz(ek):
    E_ = []
    for x, y, z, w, h, a, k, *dd in ek:
        if len(dd) > 1: # dumaloq oynachalar
            for v_, u_, r_, n_ in dd[1]: t_ = np.linspace(0, 2 * np.pi, 33); p_ = np.stack([0 * t_ - n_ - .0015, v_ + r_ * np.sin(t_), u_ + r_ * np.cos(t_)], 1) @ rot('z', a).T + nv([x, y, z]); m_ = nv([-n_ - .0015, v_, u_]) @ rot('z', a).T + nv([x, y, z]); E_ += [np.stack([m_, p_[i], p_[i + 1]]) for i in range(32)]
            continue
        q = nv([[0, -h / 2, -w / 2], [0, -h / 2, w / 2], [0, h / 2, w / 2], [0, h / 2, -w / 2]]) @ rot('z', a).T + nv([x, y, z]) + rot('z', a) @ nv([-.0015, 0, 0]); E_ += [q[[0, 1, 2]], q[[0, 2, 3]]]
    return np.stack(E_).astype('f4')
def surat(V, N, C, I, A, sw, wc, a, ek, nom, koz):
    pal = palet(); pal[K['ST']] = (1, .4, .05); pal[K['SB']] = (.55, .06, .05); pal[K['LE']] = (.20, .17, .16); pal[K['LA']] = (.55, .32, .16); pal[K['IL']] = (.8, .9, 1); pal[K['B1']] = (.6, .05, .05); pal[K['S1']] = (.7, .05, .04); pal[K['BT']] = (.3, .32, .36); pal[K['KU']] = (.42, .22, .10); Vs = (sw[0] @ rot('z', a).T + wc).astype('f4'); E_ = ekran_chiz(ek); g0 = G[0]
    P = np.concatenate([V[I], Vs[sw[3]], g0[0][g0[3]], E_]); Ns = np.concatenate([N[I], (sw[1] @ rot('z', a).T)[sw[3]].astype('f4'), g0[1][g0[3]], np.tile(nv([-1, 0, 0]).astype('f4'), (len(E_), 3, 1))]); cc = np.concatenate([pal[C[I[:, 0]]] * (.25 + .9 * A[I].mean(1)[:, None] ** .6), pal[sw[2][sw[3][:, 0]]] * (.3 + .7 * sw[4][sw[3]].mean(1)[:, None]), np.tile([.12, .12, .13], (len(g0[3]), 1)), np.tile([.1, .5, .75], (len(E_), 1))]); so = Soup(P, Ns, None, None, None, [], []); R_ = Ray(np.ascontiguousarray(P, 'f4')); im = [shade(so, cc, *q, 960, 600, R=R_, ssaa=2) for q in koz]; n = len(im); png(f'ish/shots/{nom}.png', np.concatenate([np.concatenate(im[i:i + 2], 1) for i in range(0, n, 2)], 0)); log('rasm', nom)
if __name__ == '__main__':
    e = nv(EYE)
    if car in ('laf', 'f2'): import salon8k as kb; kb.ulash(globals()); (V, N, C, I), sw, wc, a, ek = getattr(kb, car)()
    else: V, N, C, I = salon_ol(dict(amg=46000, genesis=46000, mistral=46000).get(car, 50000)); sw, wc, a = rul_ol(); ek = [[x, y + dy, *q] for x, y, *q in EK[car]]
    I = orient(V, N, I); occ = np.concatenate([SL(G[g]) for g in (0, 3) if g in G] + [V[I]]); A = bake(V, N, I, Ray(np.ascontiguousarray(occ, 'f4')), rays=40, dist=.9); log('AO', len(V), len(I), A.mean().round(3)); md = dict(ek=ek, eye=EYE, wc=nv(wc).tolist(), tilt=a)
    if OCHIQ: # ochiq mashina: uzoq nusxa uchun qo'pol salon
        c = C.copy(); v = simp(*weld(V[I], np.zeros_like(V[I]), c[I[:, 0]]), 1.6e-2, target=1500, wn=0, opt=PRUNE | PERM); P = v[0][v[3]]; q = weld(P, silliq(P, 45), v[2][v[3][:, 0]]); q = (*q[:3], orient(q[0], q[1], q[3])); md['uz'] = (*q, bake(q[0], q[1], q[3], Ray(np.ascontiguousarray(occ, 'f4')), rays=40, dist=.9)); log('uzoq salon', len(q[3]))
    pickle.dump(((V, N, C, I, A), sw, md), open(D + f'sal_{car}.pkl', 'wb')); print({NOM[x]: int(n) for x, n in zip(*np.unique(C[I[:, 0]], return_counts=True))})
    surat(V, N, C, I, A, sw, wc, a, ek, f'sl_{car}', [(e + nv([.02, 0, 0]), e + nv([1, -.22, .05]), 74), (e + nv([-.10, .02, -EYE[2] * 1.6 if car != 'f2' else .3]), e + nv([.75, -.40, -.05]), 74)])
