# g'ildirak: disk (rim) modeldan, shina va tormoz diski o'zimizniki; support modeldan (M4 uchun yasaladi)
import sys; from sinf import *; from mz import *
W = dict( # har o'q: manba markazi (load koordinatasi emas, quyidagi src orqali), tyre r, tyre eni, disk qirrasi radiusi, tormoz diski r1,r0
    m4=[dict(R=.3305, w=.255, rr=.2535, d=(.190, .112)), dict(R=.3375, w=.275, rr=.2535, d=(.185, .118))],
    svj=[dict(R=.3305, w=.255, rr=.2665, d=(.200, .122)), dict(R=.3555, w=.355, rr=.2795, d=(.190, .122))],
    t4=[dict(R=.3432, w=.255, rr=.2912, d=(.199, .122)), dict(R=.3809, w=.355, rr=.3040, d=(.190, .122))],
    chiron=[dict(R=.3395, w=.285, rr=.2665, d=(.210, .128)), dict(R=.3555, w=.355, rr=.2795, d=(.200, .128))],
    r8=[dict(R=.3260, w=.315, rr=.2530, d=(.190, .118)), dict(R=.3500, w=.330, rr=.2640, d=(.178, .114))], # poyga: 18 dyuym, po'lat disk 380 / 356 mm
    m3=[dict(R=.3254, w=.285, rr=.2500, d=(.190, .118)), dict(R=.3356, w=.300, rr=.2545, d=(.166, .104))], # 380 / 332 mm
    agera=[dict(R=.3320, w=.265, rr=.2620, d=(.1985, .124)), dict(R=.3520, w=.345, rr=.2760, d=(.190, .122))]) # 397 / 380 mm
YANGI = ('r8', 'm3', 'agera')
def komp(P): # uchburchak -> bog'langan bo'lak raqami
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components; q = np.round(P.reshape(-1, 3) / 2e-5).astype(np.int64); _, u = np.unique(q, axis=0, return_inverse=True); u = u.ravel().reshape(-1, 3); n = u.max() + 1; e = np.concatenate([u[:, [0, 1]], u[:, [1, 2]]]); return connected_components(sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1][u[:, 0]]
def nomla(s): # bo'laklarni o'lchamiga qarab nomlash: tyre, disk, rim, bell, bolt, nut, belgi, cal
    l = komp(s.P); r = np.hypot(s.P[..., 0], s.P[..., 1]); M = np.zeros(len(s.P), 'i4'); L = ['tyre', 'disk', 'rim', 'bell', 'bolt', 'nut', 'belgi', 'cal']; cal = s.om('Brake*', 'Koenisegg-wheelbrake*') | s.mm('Chrome_red')
    for k in np.unique(l):
        i = l == k; a, b, z = r[i].min(), r[i].max(), np.ptp(s.P[i][..., 2]); M[i] = 7 if cal[i].any() else 0 if b > .30 else 1 if s.mm('Disk', 'Bremsscheibe')[i].any() or (b > .17 and z < .02) else 2 if b > .24 else 6 if a > 1e-4 and b < .021 and z < .006 else 5 if b < .045 else 4 if i.sum() < 400 else 3
    s.M, s.mats = M, L; return s
def src(car, ax): # -> Soup mahalliy koordinatada: z tashqariga, markaz 0
    s = load(car)
    if car == 'm4': s.lin(FY * 1.0165); s = s.sel(s.om('Rim', 'Rim_cap')); c = np.array([1.553, .370, -.724]); s.P -= c.astype('f4'); s = s.sel(np.hypot(s.P[..., 0], s.P[..., 1]).max(1) < .30); s.lin(np.diag([-1, 1, -1.])); return s
    if car == 'svj':
        s.lin(FY * (2.70 / 2.68), (-1.35, 0, 0)); w = s.sel(s.om('Ghost-wheel.Ft.R' if ax == 0 else 'Ghost-wheel.Bk.R')); b = s.sel(s.om('GhostBreaks')); cx = 1.3525 if ax == 0 else -1.35; b = b.sel((np.abs(b.P[..., 0].mean(1) - cx) < .4) & (b.P[..., 2].mean(1) > 0)); q = w.sel(w.mm('zTireRubber')).P.reshape(-1, 3); c = (q.min(0) + q.max(0)) / 2; s = cat(w, b); s.P -= c.astype('f4'); return s
    if car == 't4':
        s.lin(FX * .91); L = ('Circle.008', 'uploads files 4507650 AL13.067', 'uploads files 4507650 AL13.068', 'uploads files 4507650 AL13.043', 'Plane.010') if ax == 0 else ('Circle.003', 'uploads files 4507650 AL13.001', 'uploads files 4507650 AL13.002', 'uploads files 4507650 AL13.003', 'Plane.014'); s = s.sel(s.om(*L)); s = s.sel(s.P[..., 2].mean(1) > 0); q = s.sel(s.om('Plane.010', 'Plane.014')).P.reshape(-1, 3); c = (q.min(0) + q.max(0)) / 2; s.P -= c.astype('f4'); return s
    if car in YANGI:
        k, o = dict(r8=(.71864, (('Wheel Front L', 'Brake front L'), ('Wheel back L', 'Brake back L'))), m3=(.49685, (('Felge_FR.001',), ('Felge_FR.002',))), agera=(.11773, (('Koenisegg-wheel.Ft.R', 'Koenisegg-wheelbrake.Ft.R'), ('Koenisegg-wheel.Bk.R', 'Koenisegg-wheelbrake.Bk.R'))))[car]; s.lin(FY * k); s = s.sel(s.om(*o[ax])); l = komp(s.P); t = np.argmax([np.ptp(s.P[l == i][..., 0]) for i in range(l.max() + 1)]); q = s.P[l == t].reshape(-1, 3); s.P -= ((q.min(0) + q.max(0)) / 2).astype('f4'); return nomla(s)
    if car == 'chiron':
        s.lin(FY); s = s.sel(s.om('Cube.046_Cube.063') if ax == 0 else s.om('Cube.039')); 
        if ax: s.lin(ry(-.16787)); s = s.sel(s.P[..., 2].mean(1) > s.P[..., 2].mean())
        q = s.sel(s.mm('tyre*')).P.reshape(-1, 3); c = (q.min(0) + q.max(0)) / 2; s.P -= c.astype('f4')
        if not ax: # rul burilgan: shina o'qini topib to'g'rilash
            q = s.sel(s.mm('tyre*')).P.reshape(-1, 3); q = q - q.mean(0); e, v = np.linalg.eigh(q.T @ q); n = v[:, 0]; n *= np.sign(n[2]); s.lin(ry(-np.arctan2(n[0], n[2]))); 
        q = s.sel(s.mm('tyre*')).P.reshape(-1, 3); s.P -= ((q.min(0) + q.max(0)) / 2).astype('f4'); s.lin(np.eye(3) * .3512); return s
ZD = dict(m4=(-.010, -.008), svj=(-.0185, -.0195), t4=(.034, .062), chiron=(.036, .038), r8=(.075, .080), m3=(.064, .068), agera=(.052, .070)) # tormoz diski tekisligi
def rimcls(car, s): # material -> sinf
    m = s.mm; C = np.full(len(s.P), K['RA'])
    if car == 'm4': C[m('rim_screw.001')] = K['MB']; C[s.om('Rim_cap')] = 255
    if car == 'svj': C[m('zBlackSteel')] = K['RB']; C[m('zChromeBling')] = K['CR']; C[m('zBlueTrim')] = K['AC']; C[m('zTire*')] = 255
    if car == 't4': C[m('Material.031', 'Material.043')] = K['AC']; C[m('Material.016', 'Material.045', 'Green*', 'Brake*')] = 255
    if car == 'chiron': C[m('rim_blue*')] = K['RB']; C[m('Nut*')] = K['AL']; C[m('silver_door*')] = K['CR']; C[m('tyre*', 'brake_disk*', 'wheel_joint*', 'cALL*')] = 255
    if car in YANGI: C[m('tyre', 'disk', 'cal')] = 255; C[m('bell')] = K['MB']; C[m('bolt')] = K['SH']; C[m('nut')] = K['AL' if car != 'r8' else 'CR']; C[m('belgi')] = K['EO']
    return C
def support(zd, r1): # M4 uchun to'rt porshenli support (sdf), burchak 180
    from yasa import sdf; import sys; sys.path.insert(0, 'tools'); from carlib import smin, smax
    def f(X, Y, Z):
        X, Y, Z = np.broadcast_arrays(X, Y, Z); r = np.hypot(X, Y); a = np.arctan2(Y, -X) * (r1 - .02); z = Z - zd; az = np.abs(z); q = lambda x, h, k: np.abs(x) - h + k
        def rb(x, y, w, h, k): p = [np.maximum(q(v, e, k), 0) for v, e in zip((x, y, w), h)]; return np.sqrt(p[0] ** 2 + p[1] ** 2 + p[2] ** 2) + np.minimum(np.maximum(np.maximum(q(x, h[0], k), q(y, h[1], k)), q(w, h[2], k)), 0) - k
        b = rb(r - (r1 - .030), a, z, (.046, .092, .050), .014); pi = np.maximum(np.hypot(r - (r1 - .036), np.abs(a) - .041) - .0265, az - .0565); b = smin(b, pi, .010); rib = rb(r - (r1 + .013), np.abs(a) - .052, z, (.006, .010, .044), .004); b = smin(b, rib, .006); slot = np.maximum(r - (r1 + .004), az - .0205); b = smax(b, -slot, .003); win = rb(r - (r1 - .005), a, z, (.09, .026, .033), .006); b = smax(b, -win, .004); g = np.maximum(np.abs(np.hypot(r - (r1 - .036), np.abs(a) - .041) - .019) - .0012, .0545 - az); return smax(b, -g, .001)
    V, N, I = sdf(f, ((-r1 - .03, -r1 * .52), (-.115, .115), (zd - .062, zd + .062)), .0028, 2.5e-4); return V, N, np.full(len(V), K['CA'], 'i4'), I
def yig(car, ax):
    import scipy.ndimage as nd; from yasa import lathe, cyl, tri, Qur, silliq, ball, rod, uni
    w = W[car][ax]; s = src(car, ax); C = rimcls(car, s); k = C != 255; rim = s.sel(k); Cr = C[k]; r = np.hypot(rim.P[..., 0], rim.P[..., 1]); R0 = np.quantile(r[Cr == K['RA' if car != 'svj' else 'RB']], .999); f = w['rr'] / R0; q = rim.P[(Cr == K['RA']) | (Cr == K['RB'])]; z0, z1 = q[..., 2].min(), q[..., 2].max(); hw = w['w'] / 2 * .90; TOLIQ = car in ('m4', 'svj', 'r8', 'm3'); fz = 2 * hw / (z1 - z0) if TOLIQ else f * (1.45 if car == 'agera' and ax else 1); zc = (z0 + z1) / 2 if TOLIQ else 0
    if car == 't4': zc = z1 - (hw + .012) / f
    if car == 'chiron': zc = z1 - (hw + .010) / f
    if car == 'agera': zc = z1 - (hw + .010) / fz
    rim.lin(np.diag([f, f, fz]), (0, 0, -zc * fz)); zd = ZD[car][ax]
    if car in YANGI: # disk tekisligi: support pastki kegaylarga tegmasin
        p = rim.P[(Cr == K['RA'])].reshape(-1, 3); rp = np.hypot(p[:, 0], p[:, 1]); k = (rp > w['d'][0] * .62) & (rp < w['d'][0] * 1.10) & (p[:, 2] > 0); zs = float(np.quantile(p[k, 2], .002)); zd = min(zd, zs - .035); print(car, ax, 'kegay orqasi z %.3f' % zs, 'disk z %.3f' % zd)
    if car == 'chiron': # EB belgisini to'g'rilash: x bo'yicha ko'zgu
        k = Cr == K['CR']; p = rim.P[k]; p[..., 0] *= -1; rim.P[k] = p[:, ::-1]; n = rim.N[k]; n[..., 0] *= -1; rim.N[k] = n[:, ::-1]
    fl = np.abs(rim.N - rim.N[:, :1]).max((1, 2)) < 2e-3
    if fl.mean() > .2: rim.N[fl] = silliq(rim.P, 38)[fl]
    if car == 't4': # ortiqcha mayda boltlar
        pass
    V, N, Q, I = weld(rim.P, rim.N, Cr); mb = np.isin(Q, [K['MB'], K['AL'], K['CR'], K['AC']]).astype('u1'); V, N, Q, I = simp(V, N, Q, I, 2.8e-4, wn=.02, lock=mb); mb = (~np.isin(Q, [K['MB'], K['AL'], K['CR'], K['AC']])).astype('u1'); V, N, Q, I = simp(V, N, Q, I, 9e-4, wn=.012, lock=mb); n0 = len(I)
    e = 4e-4
    while len(I) > 9000 and e < 2e-3: V, N, Q, I = simp(V, N, Q, I, e, target=8800, wn=.03); e *= 1.4
    hub = V[(np.hypot(V[:, 0], V[:, 1]) < .055)]; zh = float(np.quantile(hub[:, 2], .05)) if len(hub) else .03; zh = float(np.clip(zh, zd + .026, zd + .070)); r1, r0 = w['d']; t = .017 if ax == 0 or car != 'm4' else .013; q = Qur()
    q(lathe([(r0, zd + t), (r1 - .0015, zd + t), (r1, zd + t - .0015), (r1, zd + t * .45)], 56), 'DI'); q(lathe([(r1, zd + t * .45), (r1 - .014, zd + t * .45), (r1 - .014, zd - t * .45), (r1, zd - t * .45)], 56), 'VO'); q(lathe([(r1, zd - t * .45), (r1, zd - t + .0015), (r1 - .0015, zd - t), (r0, zd - t), (r0, zd + t)], 56), 'DI')
    q(lathe([(r0 + .005, zd + t * .5), (r0 + .005, zd + t * 1.06), (r0 - .012, zd + t * 1.10), (.084, max(zd + t * 1.2, zh - .012)), (.079, zh - .003), (.074, zh), (.030, zh), (.030, zh + .010), (.0005, zh + .010)], 40), 'AL'); q(uni(*[cyl((np.cos(a) * (r0 - .004), np.sin(a) * (r0 - .004), zd + t * .9), (np.cos(a) * (r0 - .004), np.sin(a) * (r0 - .004), zd + t * 1.35), .0045, n=8) for a in np.arange(10) * np.pi / 5]), 'SH')
    h, R, rr = w['w'] / 2, w['R'], w['rr'] - .004; half = [(rr * .975, h * .80), (rr - .004, h * .86), (rr + .004, h * .905), (rr + .012, h * .955), (rr + (R - rr) * .42, h * 1.0), (rr + (R - rr) * .66, h * .995), (R - .020, h * .965), (R - .010, h * .905), (R - .0035, h * .82), (R - .0012, h * .70), (R, h * .45), (R, 0)]; q(lathe(half + [(a, -b) for a, b in half[-2::-1]], 72)[:, ::-1] if False else lathe(half + [(a, -b) for a, b in half[-2::-1]], 72), 'TY')
    if car == 'm4': z = V[np.hypot(V[:, 0], V[:, 1]) < .036][:, 2].max() if (np.hypot(V[:, 0], V[:, 1]) < .036).any() else .09; z = max(z, .088 * fz - zc * fz); q(lathe([(.0335, z - .004), (.0335, z + .001), (.0320, z + .0022), (.0004, z + .0030)], 28), 'RN')
    if car in YANGI: q(lathe([(.0005, -.021), (.052, -.021), (.052, zd - t * .4), (r0 + .002, zd - t * .4)][::-1], 28), 'SH')
    if car == 'agera': zl = float(np.quantile(V[np.hypot(V[:, 0], V[:, 1]) > rr * .985][:, 2], .05)); q(lathe([(rr + .003, -h * .93), (rr - .006, -h * .915), (rr - .011, -h * .84), (rr - .020, -h * .70), (rr - .026, -h * .30), (rr - .026, zl - .060), (rr - .016, zl - .022), (rr - .006, zl + .002)], 64), 'RA')
    P, Cq, _ = q.soup(); Nq = np.concatenate([silliq(p, 50) for p in q.P]); g = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * P.mean(1) * [1, 1, 0]).sum(1); extra = weld(P, Nq, Cq); A = join([(V, N, Q, I), extra]); 
    ca = None
    if car == 'm4': ca = support(zd, r1)
    else:
        b = s.sel(s.mm('zBreaksGray', 'zBreaksBlack', 'Green*', 'cALL*', 'cal') | (s.mm('zBlueTrim') & s.om('GhostBreaks'))); f2 = dict(svj=r1 / (.166 if ax == 0 else .179), t4=r1 / .180, chiron=r1 / (.233 if ax == 0 else .245), r8=r1 / (.207, .222)[ax], m3=r1 / (.160, .165)[ax], agera=r1 / (.188, .198)[ax])[car]; b.lin(np.diag([f2, f2, 1.])); cz = b.P[..., 2]; r = np.hypot(b.P[..., 0], b.P[..., 1]).min(1); b = b.sel(r > .085); cz = (np.quantile(b.P[..., 2], .02) + np.quantile(b.P[..., 2], .98)) / 2; b.P[..., 2] += zd - cz; Cb = np.full(len(b.P), K['CA']); Cb[b.mm('zBreaksBlack')] = K['MB']; Cb[b.mm('zBlueTrim')] = K['AC'] if car != 'svj' else K['CR']; fl = np.abs(b.N - b.N[:, :1]).max((1, 2)) < 2e-3
        if fl.mean() > .2: b.N[fl] = silliq(b.P, 38)[fl]
        ca = simp(*weld(b.P, b.N, Cb), 4e-4, wn=.015); 
        if len(ca[3]) > 3200: ca = simp(*ca, 1.2e-3, target=3000, wn=.012)
    occ = np.concatenate([A[0][A[3]], ca[0][ca[3]]]); R_ = Ray(np.ascontiguousarray(occ, 'f4')); A = (*A, bake(A[0], A[1], A[3], R_, rays=40, dist=.30)); CA = (*ca, bake(ca[0], ca[1], ca[3], R_, rays=40, dist=.30)); rng = np.linspace(.01, w['rr'], 25); th = np.linspace(0, 2 * np.pi, 720, endpoint=False); X = np.stack(np.meshgrid(rng, th, indexing='ij'), -1).reshape(-1, 2); o = np.stack([X[:, 0] * np.cos(X[:, 1]), X[:, 0] * np.sin(X[:, 1]), np.full(len(X), .3)], 1); T = V[I]; i, tt, _, _ = Ray(np.ascontiguousarray(T, 'f4')).hit(o, np.tile([0, 0, -1.], (len(o), 1))); z = np.where(i >= 0, .3 - tt, -9); ok = (z > zd + .035).reshape(25, -1); z = z.reshape(25, -1); cov = ok.mean(1); zz = np.array([z[j][ok[j]].mean() if ok[j].any() else .06 for j in range(25)])
    kk = ~np.isin(Q[I[:, 0]], [K[x] for x in ('MB', 'AL', 'CR', 'AC')]); P1 = V[I[kk]]; from mz import silliq as sq; m1 = np.maximum(np.hypot(P1[..., 0], P1[..., 1]).min(1) > .12, P1[..., 2].max(1) > zd + .03); P1 = P1[m1]; c1 = Q[I[kk][m1][:, 0]]; c1 = np.where(c1 == K['RB'], K['RB'], K['RA']); q1 = weld(P1, np.zeros_like(P1), c1); e = 2.5e-3
    while len(q1[3]) > 950 and e < 3e-2: q1 = simp(*q1, e, target=880, wn=0, opt=PRUNE | PERM); e *= 1.6
    P1 = q1[0][q1[3]]; L1 = weld(P1, sq(P1, 55), q1[2][q1[3][:, 0]]); h1 = [half[0], half[3], half[5], half[8], half[11]]; t1 = weld(*(lambda p: (p, silliq(p, 60), np.full(len(p), K['TY'])))(lathe(h1 + [(a, -b) for a, b in h1[-2::-1]], 24))); L1 = join([L1, t1]); from scipy.spatial import cKDTree; a1 = A[4][cKDTree(A[0]).query(L1[0])[1]]
    print(car, ax, 'rim', n0, '->', len(I), 'shina+disk', len(extra[3]), 'support', len(ca[3]), 'LOD1', len(L1[3]), 'zh %.3f' % zh, 'z', rim.P[..., 2].min().round(3), rim.P[..., 2].max().round(3), 'cov', cov[::6].round(2)); return A, (*L1, a1), CA, dict(R=w['R'], w=w['w'], rr=w['rr'], d=w['d'], zd=zd, zh=zh, cov=[round(float(x), 3) for x in cov], cz=[round(float(x), 4) for x in zz])
if __name__ == '__main__':
    import pickle; car = sys.argv[1]; O = [yig(car, ax) for ax in (0, 1)]; pickle.dump(O, open(D + f'gil_{car}.pkl', 'wb')); from osma import korner; im = []; pal = palet(); H = []
    for ax in (0, 1):
        (V, N, C, I, A), L1, ca, md = O[ax]; sm, pts = korner(car, ax); H.append((sm, pts)); Z = [(V, N, C, I, A), ca, sm[:5]]; P = np.concatenate([a[0][a[3]] for a in Z]); Nn = np.concatenate([a[1][a[3]] for a in Z]); cl = np.concatenate([a[2][a[3][:, 0]] for a in Z]); ao = np.concatenate([a[4][a[3]].mean(1) for a in Z]); so = Soup(P, Nn, None, None, None, [], []); cc = pal[cl] * (.25 + .75 * ao[:, None])
        for eye, fv in (((0, .0, 1.6), 27), ((.75, .3, 1.15), 32), ((.6, .35, -1.35), 38)): im.append(shade(so, cc, eye, (0, .06 if eye[2] < 0 else 0, -.12 if eye[2] < 0 else 0), fv, 400, 400, ssaa=2))
    pickle.dump(H, open(D + f'osm_{car}.pkl', 'wb')); png(f'ish/shots/gy_{car}.png', np.concatenate(im, 1))
