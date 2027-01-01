# sakkiz yangi mashina g'ildiraklari: manba bo'laklari (mahalliy: markaz 0, z tashqariga) va sozlamalar
from sinf8 import *; from mz import *
def yon(s, k, x, r=.46): c = s.P.mean(1); return s.sel(k & (c[:, 2] > 0) & (np.abs(c[:, 0] - x) < r)) # o'ng tomondagi (z>0) bo'laklar
def markaz(t): q = t.P.reshape(-1, 3); return (q.min(0) + q.max(0)) / 2
# har mashina: (old, orqa) hub x; M -> nom lug'ati; shina bo'lagi
WX = dict(mistral=1.355, amg=1.315, ghost=1.634, f2=1.5716, laf=1.3155, mie=1.4528, genesis=1.3924, brabus=1.4352)
NM = dict(
    mistral={52: 'rim', 51: 'cr', 50: 'gb', 48: 'nut', 49: 'disk', 54: 'bell', 53: 'tyre', 41: 'cal', 2: 'cal', 3: 'belgi', 46: 'cal'},
    amg={75: 'rim', 74: 'tyre', 8: 'disk', 22: 'cal', 23: 'cal', 77: 'cal'},
    ghost={0: 'gb', 1: 'rim', 64: 'tyre', 65: 'nut', 66: 'bell', 67: 'disk', 68: 'cal', 69: 'cal'},
    f2={13: 'rim', 12: 'tyre', 9: 'cal', 10: 'bell', 11: 'nut'},
    laf={1: 'rim', 2: 'belgi', 0: 'tyre'},
    mie={63: 'rim', 64: 'tyre', 65: 'cf', 69: 'cf', 70: 'gb', 71: 'ac', 59: 'cal', 60: 'nut', 61: 'nut', 62: 'nut', 67: 'nut', 68: 'nut'},
    genesis={46: 'rim', 21: 'gb', 51: 'tyre', 23: 'disk', 24: 'cal'},
    brabus={145: 'cf', 146: 'rim', 147: 'ac', 148: 'tyre', 150: 'disk', 151: 'disk'})
from gild9 import WX9, W89, RC9, OWN9, DISK9, YUZ9, src9, xom9
WX.update(WX9)
def src8(car, ax, s=None):
    if car in WX9: return src9(car, ax, xom9(car))
    s = norm8(car) if s is None else s; nm = NM[car]; k = np.isin(s.M, list(nm)); 
    if car == 'ghost': k &= s.om('rrghost_wheel_c*', 'Object_4*', 'amdb11*') & ~s.om('rrghost_wheel_c.004')
    x = WX[car] * (1 if ax == 0 else -1); w = yon(s, k, x); L = sorted(set(nm.values())); t = w.sel(np.isin(w.M, [i for i, n in nm.items() if n == 'tyre'])); c = markaz(t); w.P = (w.P - c.astype('f4')); M = np.zeros(len(w.P), 'i4')
    for i, n in nm.items(): M[w.M == i] = L.index(n)
    w.M = M; w.mats = L; w.c = c; return w
# o'yindagi o'lchamlar: R - shina radiusi, w - eni, rr - disk qirrasi, d - tormoz diski (tashqi, ichki radius), hz - hub z (tashqi yuza kuzov bilan baravar)
W8 = dict(
    mistral=[dict(R=.3395, w=.285, rr=.2665, d=(.210, .128), hz=.8675), dict(R=.3555, w=.355, rr=.2795, d=(.200, .128), hz=.8305)],
    amg=[dict(R=.3400, w=.325, rr=.2480, d=(.195, .120), hz=.8575), dict(R=.3535, w=.335, rr=.2560, d=(.1775, .114), hz=.8525)],
    ghost=[dict(R=.3800, w=.265, rr=.3000, d=(.205, .130), hz=.8075), dict(R=.3800, w=.290, rr=.3000, d=(.200, .130), hz=.7950)],
    f2=[dict(R=.3350, w=.305, rr=.2400, d=(.139, .080), hz=.7975), dict(R=.3430, w=.380, rr=.2400, d=(.139, .080), hz=.7600)],
    laf=[dict(R=.3280, w=.270, rr=.2560, d=(.199, .124), hz=.8650), dict(R=.3420, w=.345, rr=.2680, d=(.190, .122), hz=.8125)],
    mie=[dict(R=.3586, w=.275, rr=.3120, d=(.205, .125), hz=.8505), dict(R=.3679, w=.315, rr=.3220, d=(.200, .125), hz=.8365)],
    genesis=[dict(R=.3445, w=.300, rr=.2560, d=(.190, .118), hz=.8350), dict(R=.3445, w=.300, rr=.2560, d=(.178, .114), hz=.8350)],
    brabus=[dict(R=.4120, w=.300, rr=.3180, d=(.204, .128), hz=.8540), dict(R=.4120, w=.355, rr=.3180, d=(.200, .128), hz=.8305)])
RC = dict( # bo'lak nomi -> sinf (yo'q bo'lsa tashlanadi)
    mistral=dict(rim='RA', gb='RB', cr='CR', nut='AL'), amg=dict(rim='RA'), ghost=dict(rim='RA', gb='RB'), f2=dict(rim='RA', nut='S1'), laf=dict(rim='RA', belgi='EO'),
    mie=dict(rim='RA', cf='CF', gb='GB', ac='IL', cap='GB', nut='AL'), genesis=dict(rim='RA', gb='GB'), brabus=dict(rim='RA', cf='CF', ac='S1'))
W8.update(W89); RC.update(RC9)
NM['mie'] = {63: 'rim', 64: 'tyre', 65: 'cf', 69: 'cf', 61: 'cf', 70: 'gb', 71: 'ac', 60: 'cap', 62: 'cap', 67: 'bolt', 68: 'cf', 59: 'cal'}
def yig8(car, ax):
    from yasa import lathe, cyl, Qur, silliq, uni; from gildirak import komp, support; from mz import tashqariga; from scipy.spatial import cKDTree
    w = W8[car][ax]; s = src8(car, ax, None if car in WX9 else norm8(car, xom=True)); nm = np.array(s.mats)[s.M]; rc = RC[car]; r1, r0 = w['d']; tag = lambda *a: print(car, ax, *a)
    if car == 'mie': # boltlar: faqat markazdagilari; teshikli disk o'rniga o'zimizniki
        l = komp(s.P); k = nm == 'bolt'; rm = np.hypot(s.P[..., 0], s.P[..., 1]).max(1); u = np.unique(l[k]); mx = {i: rm[l == i].max() for i in u}; nm = nm.astype('U8'); nm[k & np.array([mx.get(i, 9) < .13 for i in l])] = 'nut'
    k = np.isin(nm, list(rc)) & (np.hypot(s.P[..., 0], s.P[..., 1]).max(1) < w['R'] * 1.02); rim = s.sel(k); Cr = np.array([K[rc[n]] for n in nm[k]]); r = np.hypot(rim.P[..., 0], rim.P[..., 1]); main = np.isin(Cr, [K['RA'], K['RB']]); f = w['rr'] / np.quantile(r[main], .9995); q = rim.P[main & (r.max(1) > .15)]; z0, z1 = np.quantile(q[..., 2], .0005), np.quantile(q[..., 2], .9995); hw = w['w'] / 2 * .90; fz = 2 * hw / (z1 - z0); zc = (z0 + z1) / 2; fz, zs_ = (f, hw - z1 * f) if car in YUZ9 else (fz, -zc * fz); rim.lin(np.diag([f, f, fz]), (0, 0, zs_))
    p = rim.P[np.isin(Cr, [K['RA'], K['CF']] if car == 'mie' else [K['RA']])].reshape(-1, 3); rp = np.hypot(p[:, 0], p[:, 1]); k = (rp > r1 * .62) & (rp < min(r1 * 1.08, w['rr'] - .035)) & (p[:, 2] > -.02); zs = float(np.quantile(p[k, 2], .002)) if k.any() else .09; g_ = np.stack(np.meshgrid(np.linspace(.004, .072, 9), np.linspace(0, 2 * np.pi, 48, endpoint=False), indexing='ij'), -1).reshape(-1, 2); i, tt, _, _ = Ray(np.ascontiguousarray(rim.P)).hit(np.stack([g_[:, 0] * np.cos(g_[:, 1]), g_[:, 0] * np.sin(g_[:, 1]), np.full(len(g_), .3)], 1), np.tile([0, 0, -1.], (len(g_), 1))); zf = float(np.quantile(.3 - tt[i >= 0], .12)) if (i >= 0).any() else .09; zd = float(np.clip(min(zs - .035, zf - .040), -.055, .08)); tag('markaz yuzasi z %.3f' % zf,'kegay orqasi z %.3f disk z %.3f f %.3f fz %.3f' % (zs, zd, f, fz))
    if car == 'f2': zd = .012
    qop = None
    if car == 'ghost': # RR qopqog'i aylanmaydi (haqiqiysidagidek doim tik turadi): support bilan bir guruhda
        k = np.hypot(rim.P[..., 0], rim.P[..., 1]).max(1) < .0555 * f; l = komp(rim.P); ok = np.array([k[l == i].all() for i in range(l.max() + 1)])[l]; qop = (rim.P[ok], rim.N[ok], np.where(Cr[ok] == K['RB'], K['GB'], K['CR'])); rim, Cr = rim.sel(~ok), Cr[~ok]
    fl = np.abs(rim.N - rim.N[:, :1]).max((1, 2)) < 2e-3
    if fl.mean() > .2: rim.N[fl] = silliq(rim.P, 38)[fl]
    if car in YUZ9: # halqa: tashqi labidan ichki labigacha
        a = w['rr']; B_ = lathe([(a * .988, hw * .985), (a * .962, hw * .90), (a * .945, hw * .66), (a * .905, hw * .42), (a * .905, -hw * .62), (a * .950, -hw * .80), (a * .962, -hw * .97), (a * .992, -hw), (a * .992, -hw * .78), (a * .955, -hw * .60), (a * .935, hw * .40), (a * .975, hw * .64), (a * .992, hw * .90), (a * .988, hw * .985)], 72); rim = Soup(np.concatenate([rim.P, B_]), np.concatenate([rim.N, silliq(B_, 35)]), None, np.zeros(len(rim.P) + len(B_), int), np.zeros(len(rim.P) + len(B_), int), [], []); Cr = np.concatenate([Cr, np.full(len(B_), K['RA'])])
    V, N, Q, I = weld(rim.P, rim.N, Cr); n0 = len(I); V, N, Q, I = simp(V, N, Q, I, 1.5e-4, wn=.03); R = Ray(np.ascontiguousarray(np.concatenate([V[I], lathe([(w['rr'] * 1.004, hw), (w['R'], hw), (w['R'], -hw), (w['rr'] * 1.004, -hw), (w['rr'] * 1.004, hw)], 48)]), 'f4')); (V, N, Q, I), tq = tashqariga(V, N, Q, I, R, nd=40); lk = (~np.isin(Q, [K['RA'], K['RB'], K['CF'], K['GB']])).astype('u1'); V, N, Q, I = simp(V, N, Q, I, 3.0e-4, wn=.02, lock=lk); n1 = len(I)
    v = visible(V, I, Ray(np.ascontiguousarray(np.concatenate([V[I], lathe([(w['rr'], -hw), (w['rr'] + .002, 0), (w['rr'], hw)], 48)]), 'f4')), nd=56); V, N, Q, I = compact(V, N, Q, I[v]); V, N, Q, I = simp(V, N, Q, I, 6.5e-4, wn=.014, lock=(1 - lk[:0]) if 0 else None); e = 7e-4; LIM = 11500
    while len(I) > LIM and e < 3e-3: V, N, Q, I = simp(V, N, Q, I, e, target=LIM - 300, wn=.03, opt=0 if e < 1.6e-3 else PERM); e *= 1.35
    hub = V[(np.hypot(V[:, 0], V[:, 1]) < .055)]; zh = float(np.quantile(hub[:, 2], .05)) if len(hub) else zd + .05; zh = float(np.clip(min(zh, zf - .006), zd + .024, zd + .080)); t = .017 if car != 'f2' else .014; q = Qur()
    q(lathe([(r0, zd + t), (r1 - .0015, zd + t), (r1, zd + t - .0015), (r1, zd + t * .45)], 56), 'DI'); q(lathe([(r1, zd + t * .45), (r1 - .014, zd + t * .45), (r1 - .014, zd - t * .45), (r1, zd - t * .45)], 56), 'VO'); q(lathe([(r1, zd - t * .45), (r1, zd - t + .0015), (r1 - .0015, zd - t), (r0, zd - t), (r0, zd + t)], 56), 'DI')
    bh = min(.084, r0 - .016); q(lathe([(r0 + .005, zd + t * .5), (r0 + .005, zd + t * 1.06), (r0 - .012, zd + t * 1.10), (bh, max(zd + t * 1.2, zh - .012)), (bh - .005, zh - .003), (bh - .010, zh), (.030, zh), (.030, zh + .010), (.0005, zh + .010)], 40), 'AL'); q(uni(*[cyl((np.cos(a) * (r0 - .004), np.sin(a) * (r0 - .004), zd + t * .9), (np.cos(a) * (r0 - .004), np.sin(a) * (r0 - .004), zd + t * 1.35), .0045, n=8) for a in np.arange(10) * np.pi / 5]), 'SH')
    h, R_, rr = w['w'] / 2, w['R'], w['rr'] - .004; half = [(rr * .975, h * .80), (rr - .004, h * .86), (rr + .004, h * .905), (rr + .012, h * .955), (rr + (R_ - rr) * .42, h * 1.0), (rr + (R_ - rr) * .66, h * .995), (R_ - .020, h * .965), (R_ - .010, h * .905), (R_ - .0035, h * .82), (R_ - .0012, h * .70), (R_, h * .45), (R_, 0)]; q(lathe(half + [(a, -b) for a, b in half[-2::-1]], 72), 'TY')
    q(lathe([(.0005, -.021), (.052, -.021), (.052, zd - t * .4), (r0 + .002, zd - t * .4)][::-1], 28), 'SH'); P, Cq, _ = q.soup(); Nq = np.concatenate([silliq(p, 50) for p in q.P]); extra = weld(P, Nq, Cq); A = join([(V, N, Q, I), extra])
    # support
    if car in ('laf', 'brabus', *OWN9) or not (nm == 'cal').any() and car in WX9: ca = support(zd, r1)
    elif car == 'f2': # tormoz havo qobig'i (aylanmaydi)
        b = s.sel(np.isin(nm, ['bell'])); b.lin(np.diag([.985 * w['rr'] / .2451, .985 * w['rr'] / .2451, fz])); fl = np.abs(b.N - b.N[:, :1]).max((1, 2)) < 2e-3; b.N[fl] = silliq(b.P, 38)[fl]; ca = simp(*weld(b.P, b.N, np.full(len(b.P), K['CM'])), 4e-4, wn=.015)
    else:
        b = s.sel(np.isin(nm, ['cal', 'belgi']) if car == 'mistral' else nm == 'cal'); l = komp(b.P); rq = np.hypot(b.P[..., 0], b.P[..., 1]); ok = np.array([rq[l == i].min() > .075 and rq[l == i].mean() > .12 for i in range(l.max() + 1)])[l]; b = b.sel(ok); disk = DISK9[car][ax] if car in DISK9 else dict(mistral=.2100, amg=.1938, ghost=.2107, mie=.2430, genesis=.1756)[car]; f2 = r1 / disk; b.lin(np.diag([f2, f2, 1.])); cz = (np.quantile(b.P[..., 2], .02) + np.quantile(b.P[..., 2], .98)) / 2; hz = (np.quantile(b.P[..., 2], .98) - np.quantile(b.P[..., 2], .02)) / 2; k = min(1, .068 / hz); b.lin(np.diag([1, 1, k]), (0, 0, zd - cz * k)); Cb = np.full(len(b.P), K['CA']); fl = np.abs(b.N - b.N[:, :1]).max((1, 2)) < 2e-3
        if car == 'mistral': Cb[np.array(b.mats)[b.M] == 'belgi'] = K['GB']
        if fl.mean() > .2: b.N[fl] = silliq(b.P, 38)[fl]
        ca = weld(b.P, b.N, Cb); ca, _ = tashqariga(*ca, Ray(np.ascontiguousarray(ca[0][ca[3]], 'f4'))); ca = simp(*ca, 4e-4, wn=.015)
        if len(ca[3]) > 3200: ca = simp(*ca, 1.2e-3, target=3000, wn=.012)
        cp = ca[0]; tag('support r %.3f..%.3f z %.3f..%.3f burchak %.0f' % (np.hypot(cp[:, 0], cp[:, 1]).min(), np.hypot(cp[:, 0], cp[:, 1]).max(), cp[:, 2].min(), cp[:, 2].max(), np.degrees(np.arctan2(cp[:, 1].mean(), cp[:, 0].mean()))))
    if qop: ca = join([ca, simp(*weld(*qop), 2e-4, wn=.03)])
    occ = np.concatenate([A[0][A[3]], ca[0][ca[3]]]); RR = Ray(np.ascontiguousarray(occ, 'f4')); A = (*A, bake(A[0], A[1], A[3], RR, rays=40, dist=.30)); CA = (*ca, bake(ca[0], ca[1], ca[3], RR, rays=40, dist=.30))
    rng = np.linspace(.01, w['rr'], 25); th = np.linspace(0, 2 * np.pi, 720, endpoint=False); X = np.stack(np.meshgrid(rng, th, indexing='ij'), -1).reshape(-1, 2); o = np.stack([X[:, 0] * np.cos(X[:, 1]), X[:, 0] * np.sin(X[:, 1]), np.full(len(X), .3)], 1); i, tt, _, _ = Ray(np.ascontiguousarray(V[I], 'f4')).hit(o, np.tile([0, 0, -1.], (len(o), 1))); z = np.where(i >= 0, .3 - tt, -9); ok = (z > zd + .035).reshape(25, -1); z = z.reshape(25, -1); cov = ok.mean(1); zz = np.array([z[j][ok[j]].mean() if ok[j].any() else .06 for j in range(25)])
    kk = ~np.isin(Q[I[:, 0]], [K[x] for x in ('MB', 'AL', 'CR', 'AC', 'S1', 'IL', 'EO')]); P1 = V[I[kk]]; m1 = np.maximum(np.hypot(P1[..., 0], P1[..., 1]).min(1) > .12, P1[..., 2].max(1) > zd + .03); P1 = P1[m1]; c1 = Q[I[kk][m1][:, 0]]; q1 = weld(P1, np.zeros_like(P1), c1); e = 2.5e-3
    while len(q1[3]) > 950 and e < 3e-2: q1 = simp(*q1, e, target=880, wn=0, opt=PRUNE | PERM); e *= 1.6
    P1 = q1[0][q1[3]]; L1 = weld(P1, silliq(P1, 55), q1[2][q1[3][:, 0]]); h1 = [half[0], half[3], half[5], half[8], half[11]]; t1 = weld(*(lambda p: (p, silliq(p, 60), np.full(len(p), K['TY'])))(lathe(h1 + [(a, -b) for a, b in h1[-2::-1]], 24))); L1 = join([L1, t1]); a1 = A[4][cKDTree(A[0]).query(L1[0])[1]]
    tag('rim', n0, '->', n1, '->', len(I), 'teskari %.2f' % tq, 'shina+disk', len(extra[3]), 'support', len(ca[3]), 'LOD1', len(L1[3]), 'zh %.3f' % zh, 'z', V[:, 2].min().round(3), V[:, 2].max().round(3), 'cov', cov[::6].round(2)); return A, (*L1, a1), CA, dict(R=w['R'], w=w['w'], rr=w['rr'], d=w['d'], zd=zd, zh=zh, cov=[round(float(x), 3) for x in cov], cz=[round(float(x), 4) for x in zz])
if __name__ == '__main__' and len(__import__('sys').argv) > 2 and __import__('sys').argv[2] == 'yig':
    import sys, pickle; from sinf import palet; from osma import korner; car = sys.argv[1]; O = [yig8(car, ax) for ax in (0, 1)]; pickle.dump(O, open(D + f'gil_{car}.pkl', 'wb')); im = []; pal = palet(); H = []; pal[K['S1']] = (.8, .05, .05); pal[K['EO']] = (.95, .8, .1); pal[K['IL']] = (.3, .8, 1)
    for ax in (0, 1):
        (V, N, C, I, A), L1, ca, md = O[ax]; sm, pts = korner(car, ax); H.append((sm, pts)); Z = [(V, N, C, I, A), ca, sm[:5]]; P = np.concatenate([a[0][a[3]] for a in Z]); Nn = np.concatenate([a[1][a[3]] for a in Z]); cl = np.concatenate([a[2][a[3][:, 0]] for a in Z]); ao = np.concatenate([a[4][a[3]].mean(1) for a in Z]); so = Soup(P, Nn, None, None, None, [], []); cc = pal[cl] * (.25 + .75 * ao[:, None])
        for eye, fv in (((0, .0, 1.6), 27), ((.75, .3, 1.15), 32), ((.6, .35, -1.35), 38)): im.append(shade(so, cc, eye, (0, .06 if eye[2] < 0 else 0, -.12 if eye[2] < 0 else 0), fv, 400, 400, ssaa=2))
    pickle.dump(H, open(D + f'osm_{car}.pkl', 'wb')); png(f'ish/shots/gy_{car}.png', np.concatenate(im, 1)); sys.exit()
if __name__ == '__main__':
    import sys; from PIL import Image
    for car in sys.argv[1:]:
        s = None if car in WX9 else norm8(car); im = []
        for ax in (0, 1):
            w = src8(car, ax, s); r = np.hypot(w.P[..., 0], w.P[..., 1]); print(car, ax, 'markaz', w.c.round(4))
            for i, n in enumerate(w.mats):
                q = w.M == i
                if q.any(): print('   %-6s %6d  r %.4f..%.4f  z %.4f..%.4f' % (n, q.sum(), r[q].min(), r[q].max(), w.P[q][..., 2].min(), w.P[q][..., 2].max()))
            pal = np.array([dict(rim=(.75, .75, .78), tyre=(.12, .12, .12), disk=(.6, .4, .4), cal=(.95, .5, .05), bell=(.3, .3, .5), nut=(.2, .7, .9), cr=(1, 1, 1), gb=(.1, .3, .2), cf=(.3, .1, .3), ac=(.9, .1, .1), belgi=(1, 1, 0), bolt=(.5, .9, .5), rb=(.25, .25, .3), yulduz=(1, 1, 0))[n] for n in w.mats]); R = Ray(np.ascontiguousarray(w.P))
            nt = w.sel(w.M != w.mats.index('tyre')); R2 = Ray(np.ascontiguousarray(nt.P)); im += [shade(w, pal, (.25, .15, 1.6), (0, 0, 0), 28, 420, 420, R=R, ssaa=2), shade(nt, pal, (.95, .35, .9), (0, 0, 0), 32, 420, 420, R=R2, ssaa=2), shade(nt, pal, (.7, .35, -1.2), (0, 0, 0), 32, 420, 420, R=R2, ssaa=2)]
        Image.fromarray(np.concatenate(im, 1)).save(f'ish/shots/w8_{car}.jpg', quality=88)
