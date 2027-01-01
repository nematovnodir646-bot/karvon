# yoz_qol.py: o'yin fayllari: data/qol.png (shakl, og'irlik, harakat jadvali, tana) va tex/qol_a.webp, tex/qol_n.webp
import sys, json, os; sys.path.insert(0, 'tools/qol'); sys.path.insert(1, 'tools'); sys.path.insert(2, 'tools/mash')
from yasa import *; import jadval as jd, meshoptimizer as mo; from PIL import Image; from pack import pack
from multiprocessing import Pool
CHIQ_D = sys.argv[1] if len(sys.argv) > 1 else S + '/work/qol/chiq'; os.makedirs(CHIQ_D, exist_ok=True)
def quat(R): # 3x3 -> (x,y,z,w)
    m = R; t = np.trace(m)
    if t > 0: s = np.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(1 + m[i, i] - m[j, j] - m[k, k]) * 2; q = [0] * 4; q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)
def oct2(n): a = n / np.abs(n).sum(1, keepdims=True); f = a[:, 2] < 0; x, y = a[:, 0].copy(), a[:, 1].copy(); return np.stack([np.where(f, (1 - np.abs(y)) * np.where(x >= 0, 1, -1), x), np.where(f, (1 - np.abs(x)) * np.where(y >= 0, 1, -1), y)], 1)
ss_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def morf(r): # gardish qalinligi bo'yicha siljish: dP/drho (bog'lash fazosida)
    L = []
    for rho in (.0150, .0235): a = tayyor(rho, False); PH = np.full_like(r['PH'], np.nan); PH[a['u']] = a['P']; L.append((rho, a['cn'], kaft(r, PH)[0]))
    k = (L[1][2] - L[0][2]) / (L[1][0] - L[0][0]); return k @ r['H'].T, (L[1][1] - L[0][1]) / (L[1][0] - L[0][0]), [x[1] for x in L]
def tekis(X, wrap): # bo'lakning normal'lari (chok birlashtirilgan)
    n = normal(X['V'], X['F'])
    if wrap: g = n.reshape(-1, wrap, 3); m = g[:, 0] + g[:, -1]; g[:, 0] = g[:, -1] = m; n = g.reshape(-1, 3)
    return n / np.linalg.norm(n, axis=1, keepdims=True)
def lod0(o, dM):
    r, y = o['r'], o['y']; f0 = ramka(r['S'], r['E'], r['W'])[1]; loc = lambda P: (P - r['E']) @ f0; L2 = y.L2; out = []
    K = o['kaft']; n = tekis(K, 0); key = {}; idx = np.zeros(K['F'].shape, int); vv, uu = [], []
    for i, (f, u) in enumerate(zip(K['F'], K['U'])):
        for j in range(4):
            k = (int(f[j]), round(float(u[j, 0]), 2), round(float(u[j, 1]), 2)); 
            if k not in key: key[k] = len(vv); vv.append(f[j]); uu.append(u[j])
            idx[i, j] = key[k]
    vv = np.array(vv); wh = ss_(.02, .98, K['w'][vv]); P = K['V'][vv]; t = np.clip(loc(P)[:, 0] / L2, 0, 1); t = np.where(wh > .0, 1, t); out.append((P, n[vv], np.array(uu), np.stack([0 * wh, 1 - wh, wh, t], 1), dM[vv], uch(idx)))
    M = o['manjet']; n = tekis(M, M['nf'] + 1); wh = ss_(-.036, .012, M['q']); out.append((M['V'], n, M['U'], np.stack([0 * wh, 1 - wh, wh, np.clip(1 + M['q'] / L2, 0, 1)], 1), np.zeros_like(M['V']), uch(M['F'])))
    Y = o['yeng']; m = len(Y['V']) // len(np.unique(Y['s'])); n = tekis(Y, m); s, wu, wf = og(r, y, Y['V']); s = Y['s']; a = ss_(-.052, .052, s - y.Lu); t = np.clip((s - y.Lu) / L2, 0, 1); out.append((Y['V'], n, Y['U'], np.stack([1 - a, a, 0 * a, t], 1), np.zeros_like(Y['V']), uch(Y['F'])))
    P, N, U, Wt, D, F = [], [], [], [], [], []; b = 0
    for p, n, u, w, d, f in out: P.append(loc(p)); N.append(n @ f0); U.append(u / 1024); Wt.append(w); D.append(d @ f0); F.append(f + b); b += len(p)
    return [np.concatenate(x) for x in (P, N, U, Wt, D, F)] + [len(out[0][5])]
def soda(G, nk, k=.16): # uzoqdan: soddalashtirilgan
    P, N, U, Wt, D, F, _ = G; res = []; b = 0; parts = [F[:nk], F[nk:]]
    for f, tg in zip(parts, (k * .95, k * .75)):
        f = f.astype(np.uint32).ravel(); dst = np.zeros_like(f); V = P.astype('f4').copy(order='C'); n = mo.simplify(dst, f, V, target_index_count=int(len(f) * tg) // 3 * 3, target_error=.08); res.append(dst[:n].reshape(-1, 3))
    F = np.concatenate(res); u, i = np.unique(F, return_inverse=True); return [x[u] for x in (P, N, U, Wt, D)] + [i.reshape(-1, 3)]
def tartib(G): # videokarta keshi uchun
    P, N, U, Wt, D, F = G[:6]; f = F.astype(np.uint32).ravel(); d = np.zeros_like(f); mo.optimize_vertex_cache(d, f, len(f), len(P)); u, i = np.unique(d, return_index=True); o = u[np.argsort(i)]; r = np.full(len(P), -1); r[o] = np.arange(len(o)); return [x[o] for x in (P, N, U, Wt, D)] + [r[d].reshape(-1, 3)]
PS = 1.6e-5 # nuqta qadami: int16 ga +-0.52 m sig'adi (kaft tirsakdan 0.47 m gacha)
def yozish(A, k, G, dk): P, N, U, Wt, D, F = G; assert np.abs(P).max() < PS * 32700, np.abs(P).max(); A[k + '_p'] = np.round(P / PS).astype(np.int16); A[k + '_n'] = np.round(oct2(N) * 32767).astype(np.int16); A[k + '_u'] = np.round(np.clip(U, 0, 1) * 65535).astype(np.uint16); w = np.round(Wt * 255).astype(int); w[:, 1] = 255 - w[:, 0] - w[:, 2]; A[k + '_w'] = w.astype(np.uint8); A[k + '_d'] = np.round(np.clip(D / dk, -1, 1) * 127).astype(np.int8); A[k + '_i'] = F.astype(np.uint16).ravel()
def tana(): # qo'lsiz haydovchi: gavda, oyoq, dubulg'a, visor, kamar
    from carparts import ell, cap, rb, S_, smin, poly, join, enc
    ab = lambda f: (lambda X, Y, Z: f(X, Y, np.abs(Z)))
    tr = S_(.045, ell((-.025, -.345, 0), (.120, .195, .178)), cap((-.058, -.212, .150), (-.058, -.212, -.150), .066), ell((.015, -.500, 0), (.125, .150, .165)), ell((.050, -.610, 0), (.150, .115, .180)), ab(ell((-.062, -.238, .184), (.066, .078, .062))), cap((-.050, -.150, 0), (-.030, -.070, 0), .056)); leg = S_(.05, cap((.06, -.585, .10), (.52, -.50, .13), .085, .062), cap((.52, -.50, .13), (.80, -.78, .11), .058, .045)); boot = S_(.02, cap((.80, -.79, .11), (.90, -.72, .115), .040, .034))
    hel = lambda X, Y, Z: smin(ell((.0, .0, 0), (.150, .142, .125))(X, Y, Z), ell((.07, -.075, 0), (.10, .055, .085))(X, Y, Z), .04); vis = lambda X, Y, Z: np.maximum(hel(X, Y, Z) - .003, np.maximum(np.abs(Y - .012 + .12 * X) - .046, .035 - X))
    def tasma(z0, z1, w=.045, th=.0035, n=18): # kamar: gavda sirtiga yotqizilgan lenta (old pastdan yelka oshib orqaga)
        ph = np.radians(np.linspace(-68, 128, n)); V, N, O, T = [], [], [], []; c = np.array([-.035, -.30])
        for i, f in enumerate(ph):
            t = i / (n - 1); zc = z0 + (z1 - z0) * t; row = []
            for s in (-1, -.5, 0, .5, 1):
                z = zc + s * w / 2; d = np.array([np.cos(f), np.sin(f)]); r = np.linspace(.03, .50, 600); q = tr(c[0] + d[0] * r, c[1] + d[1] * r, np.full_like(r, z)); k = np.where(q < 0)[0]; r0 = r[k[-1]] if len(k) else .1; row.append([c[0] + d[0] * (r0 + th), c[1] + d[1] * (r0 + th), z])
            V.append(row)
        V = np.array(V); V[:, :, :2] = np.stack([np.stack([np.convolve(np.pad(V[:, j, k], 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid') for k in range(2)], 1) for j in range(5)], 1); dd = V[:, :, :2] - c; rr = np.linalg.norm(dd, axis=2); aa = np.arctan2(dd[:, :, 1], dd[:, :, 0]); rq = np.linspace(.03, .50, 600); rs = np.array([[(lambda k: rq[k[-1]] if len(k) else .1)(np.where(tr(c[0] + np.cos(aa[i, j]) * rq, c[1] + np.sin(aa[i, j]) * rq, np.full_like(rq, V[i, j, 2])) < 0)[0]) for j in range(5)] for i in range(n)]); V[:, :, :2] = c + dd / rr[:, :, None] * np.maximum(rr, rs + th)[:, :, None]; du = np.gradient(V, axis=0); dz = np.gradient(V, axis=1); nn = np.cross(dz, du); nn /= np.linalg.norm(nn, axis=2, keepdims=True); mid = V[:, 2].mean(0); nn *= np.sign((nn * (V - np.array([c[0], c[1], 0]) * [1, 1, 0] - [0, 0, 1] * V)).sum((1, 2)).sum())
        ed = np.concatenate([V[:, :1] - nn[:, :1] * .007, V, V[:, -1:] - nn[:, -1:] * .007], 1); en = np.concatenate([nn[:, :1] * .5 + [0, 0, -1], nn, nn[:, -1:] * .5 + [0, 0, 1]], 1); en /= np.linalg.norm(en, axis=2, keepdims=True); m = ed.shape[1]
        for i in range(n - 1):
            for j in range(m - 1): p = i * m + j; T += [[p, p + 1, p + m], [p + 1, p + m + 1, p + m]]
        T = np.array(T); P = ed.reshape(-1, 3); Nn = en.reshape(-1, 3); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); f = (g * Nn[T[:, 0]]).sum(1) < 0; T[f] = T[f][:, [0, 2, 1]]; return P.astype('f4'), Nn.astype('f4'), np.full(len(P), .85, 'f4'), np.full(len(P), 5), T
    hans = lambda X, Y, Z: np.maximum(np.maximum(np.abs(np.hypot((X + .035) * .95, Z) - .098) - .014, np.abs(Y + .125 + (X + .035) * .35) - .024), X - .045)
    L = [poly(tr, ((-.24, .26), (-.76, -.05), (-.28, .28)), .012, 1100, 11), poly(leg, ((-.06, .88), (-.86, -.40), (-.0, .24)), .012, 360, 11, True), poly(boot, ((.74, .96), (-.85, -.66), (.05, .18)), .008, 110, 2, True), tasma(.062, .088), tasma(-.062, -.088), poly(hans, ((-.16, .08), (-.20, -.05), (-.14, .14)), .007, 260, 1), poly(hel, ((-.18, .20), (-.16, .16), (-.15, .15)), .008, 900, 10), poly(vis, ((.02, .18), (-.07, .09), (-.15, .15)), .006, 400, 1)]; A = {}; m = enc(A, 'driver0', *join(L)); return A, m
def jadval(r, cnk):
    jd.CNK = cnk; cars = list(jd.B); 
    with Pool(4) as p: R = dict(zip(cars, p.map(jd.yech, cars)))
    F0 = ramka(r['S'], r['E'], r['W'])[1]; H0 = r['H']; T, mt = [], {}
    for c in cars:
        dx, L = R[c]; q0 = None; t0 = None; rows = []
        for x in L:
            RH = x['H'] @ H0.T; q = quat(RH); q = q if q0 is None or q @ q0 > 0 else -q; q0 = q; F1 = ramka(x['S'], x['E'], x['w'])[1]; g = quat(F1.T @ RH @ F0); t = 2 * np.arctan2(g[0], g[3]); t = (t + np.pi) % (2 * np.pi) - np.pi; t = t if t0 is None else t0 + ((t - t0 + np.pi) % (2 * np.pi) - np.pi); t0 = t; rows.append(np.concatenate([x['w'] * 1e4, x['S'] * 1e4, x['E'] * 1e4, q * 32767, [t * 1e4]]))
        T.append(np.array(rows)); mt[c] = [len(T) - 1, round(float(np.clip(dx - .02, 0, .08)), 4), round(float(L[13]['rho'] - .0178), 5), round(float(jd.G[c][1][2]), 4), round(max(abs(np.degrees(np.ptp([t_[13] for t_ in rows]) * 1e-4)), 0), 1)]
    return np.round(np.stack(T)).astype(np.int16), mt, R
if __name__ == '__main__':
    import time; t0 = time.time(); o = yasa(0); r = o['r']; dM, cnk, cn = morf(r); print('n siljishi', round(cnk, 3), np.round(cn, 4), 'morf max', np.abs(dM).max().round(2), round(time.time() - t0, 1)); G = lod0(o, dM); nk = G[6]; G1 = tartib(soda(G, nk)); G0 = tartib(G); print('LOD', len(G0[5]), len(G1[5])); dk = float(np.abs(G0[4]).max() * 1.01); A = {}; yozish(A, 'q0', G0, dk); yozish(A, 'q1', G1, dk); TB, mt, R = jadval(r, cnk); A['jad'] = TB; a, m = tana(); A.update(a); q = pickle.load(open(S + '/work/qol/qism.pkl', 'rb')); f0 = ramka(r['S'], r['E'], r['W']); y = o['y']
    # bog'lash matritsalari: nuqtalar bilak o'qlarida saqlangan
    U0, F0 = f0; meta = dict(ps=PS, dk=round(dk, 5), fi=[-1.95, 1.95, 27], cars=mt, U=np.round(U0.T @ F0, 6).ravel().tolist(), Us=np.round(U0.T @ (r['E'] - r['S']), 6).tolist(), H=np.round(F0, 6).ravel().tolist(), Hs=np.round((r['E'] - r['W']), 6).tolist(), drv=m, rC=[round(float(v), 5) for v in q['rC']], rS=[round(float(v), 5) for v in q['rS']]); pack(CHIQ_D + '/qol.png', A, meta); print('fayl', os.path.getsize(CHIQ_D + '/qol.png') // 1024, 'KB', 'tana', m['t'], round(time.time() - t0, 1), 's'); pickle.dump((R, mt), open(S + '/work/qol/R.pkl', 'wb'))
    for c, v in mt.items(): print(c.ljust(9), v)
    T1, T2 = (Image.open(S + '/work/qol/%s.png' % k) for k in ('T1', 'T2')); T1.save(CHIQ_D + '/qol_n.webp', quality=93, method=6, use_sharp_yuv=True); T2.save(CHIQ_D + '/qol_a.webp', lossless=True, quality=100, method=6); print({k: os.path.getsize(CHIQ_D + '/' + k) // 1024 for k in os.listdir(CHIQ_D)})
