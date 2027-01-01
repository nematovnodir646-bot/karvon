# Tyuning qismlarini o'yin formatiga yig'ish: har mashinaga bitta fayl (ty_<nom>.png) va umumiy disklar (ty_disk.png)
# Geometriya: faqat o'ng yarmi (z >= 0), model mashinalar formatida: joy 3xu16 (8e-5 m qadam, -2.6), normal 2xi16, so'z = uya | AO<<6 | tig'<<12
import pickle, time
from qanot import *; import bamper as bp; from xarita import Past; from km import Ray; from mz import *; import meshoptimizer as mo
from pack import pack
SH_, OF_ = 8e-5, -2.6
GRK = dict(ghost=(8.6e-5, -3.0), han=(8.5e-5, -2.75), u9=(8.2e-5, -2.60), maybach=(8.7e-5, -3.0)) # poyga qanoti kuzov setkasidan orqaga chiqib ketadi
def qoy(out, M, key, V, N, C, I, A_, SH_=SH_, OF_=OF_): # mz/qadoq.put bilan bir xil format
    B = C >> 6; C = C & 63; I = orient(V, N, I); d = np.empty(I.size, 'u4'); mo.optimize_vertex_cache(d, np.ascontiguousarray(I, 'u4').ravel(), len(d), len(V)); u, first = np.unique(d, return_index=True); o = u[np.argsort(first)]; inv = np.empty(len(V), 'i8'); inv[o] = np.arange(len(o)); d = inv[d]; V, N, C, A_, B = V[o], N[o], C[o], A_[o], B[o]; g = np.round((V - OF_) / SH_); assert g.min() >= 0 and g.max() < 65536, (key, V.min(0), V.max(0))
    out[key + '_p'] = g.astype(np.uint16).T.ravel(); out[key + '_n'] = oct16(N).T.ravel(); out[key + '_w'] = (C.astype(int) | (np.round(np.clip(A_, 0, 1) * 63).astype(int) << 6) | (B.astype(int) << 12)).astype(np.uint16); dl = np.diff(d, prepend=0); zz = np.where(dl >= 0, dl * 2, -dl * 2 - 1); out[key + '_i'] = zz.astype(np.uint16 if zz.max() < 65536 else np.uint32); M[key] = dict(v=len(V), t=len(d) // 3)
def oz_yarim(V, N, C, I): # ichida ko'rinmaydigan uchburchaklarni olish shart emas: qismlar kichik
    return compact(V, N, C, I)
def lodlar(t): # yaqin, o'rta, uzoq (soya ham shu)
    a = t.yig(0); b = t.yig(1); L = []
    for (V, N, C, I), err, wn, k in ((a, .00025, .0015, .45), (b, .0022, .004, .16), (b, .014, .020, .02)):
        lk = (np.abs(V[:, 2]) < 1e-4).astype('u1'); L.append(simp(V, N, C, I, err, int(len(a[3]) * k), wn, 0, lk))
    return L
def pishir(t, occ, dist=.9): # AO: mashina kuzovi + qismning ikki yarmi
    L = lodlar(t); V, N, C, I = L[0]; q = kozgu((V, N, C, I)); ray = Ray(np.ascontiguousarray(np.concatenate([occ, q[0][q[3]]]), 'f4')); a = bake(V, N, I, ray, rays=64, dist=dist, floor=.04); from scipy.spatial import cKDTree; T = cKDTree(np.column_stack([V, N * .02])); O = [(V, N, C, I, a)]
    for v, n, c, i in L[1:]: O.append((v, n, c, i, a[T.query(np.column_stack([v, n * .02]))[1]]))
    return O
def olib(M_, n, qutilar): # zavod qismlari: (qaysi to'r) -> olinadigan uchburchaklar oraliqlari [bosh, soni, ...]
    R = {}
    for k, (P, N, A_, C, I) in M_.items():
        z = np.abs(P[:, 2]); f = np.zeros(len(I), bool)
        for x0, x1, y0, y1, z0, z1, mt in qutilar: v = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1) & (z >= z0) & (z < z1) & np.isin(C, mt); f |= v[I].all(1)
        if f.any(): e = np.flatnonzero(np.diff(np.r_[0, f.astype(int), 0])); R[k] = [len(I)] + np.column_stack([e[::2], e[1::2] - e[::2]]).ravel().tolist()
    return R
def torlar(n): # o'yindagi hamma LOD to'rlari (kesish niqobi uchun)
    if n in OZ: m = ozlar()[1][n]; return {f'parts{l}': (lambda b: (kotar(n, b[0]),) + b[1:])(mesh_oz(f'{n}.parts{l}', m['parts'][l])) for l in (0, 1)}
    D, m = unpack(G + n + '.png'); return {k: mesh_mod(D, k, m[k], m.get('gr', (8e-5, -2.6))) for k in ('b0', 'b1', 'b2', 'g0', 'g1', 'g2')}
def mashina(n):
    t0 = time.time(); m = Mash(n, yalang=2); k = Kuz(m); p = Past(m); out, M = {}, dict(q=[], ol={}, ob={}); gr = GRK.get(n) or tuple(getattr(m, 'gr', (SH_, OF_)));
    if gr != (SH_, OF_): M['gr'] = list(gr) # uzunroq mashinalar: qismlar ham o'sha setkada
    occ = m.tri('kuzov', 'detal', 'oyna'); s = [n]
    ish = [('q1', lab(k, **LAB.get(n, {}))), ('q2', sport(k, **SPORT.get(n, {}))), ('q3', gt(k)), ('b1', bp.toplam(n, 1, m)), ('b2', bp.toplam(n, 2, m))]; f = Toplam(); bp.kengaytir(f, p); ish.append(('f', f))
    for key, t in ish:
        O = pishir(t, occ)
        if key[0] == 'q': i = t.info; M['q'].append(dict(pv=[round(float(x), 4) for x in i['pv']], zs=round(float(i['zs']), 3)) if 'pv' in i else {})
        for l, q in enumerate(O): qoy(out, M, f'{key}{l}', *q, *gr)
        s.append(key + ' ' + '/'.join(str(len(q[3]) * 2) for q in O))
    T = torlar(n); M['ol'] = olib(T, n, KES.get(n, ())); M['ob'] = olib(T, n, KESB.get(n, ())); M['oc'] = olib(T, n, KESC.get(n, ())); pack(G + f'ty_{n}.png.t', out, M); os.replace(G + f'ty_{n}.png.t', G + f'ty_{n}.png'); print(*s, 'ol', {k: sum(v[2::2]) for k, v in M['ol'].items()}, 'ob', {k: sum(v[2::2]) for k, v in M['ob'].items()}, 'oc', {k: sum(v[2::2]) for k, v in M['oc'].items()}, os.path.getsize(G + f'ty_{n}.png') // 1024, 'KB', round(time.time() - t0, 1), 's', flush=True)
def disklar():
    out, M = {}, dict(cov=[])
    for st in range(8):
        (L0, L1), (c, z) = pickle.load(open(W + f'disk{st}.pkl', 'rb')); r = np.hypot(L0[0][:, 0], L0[0][:, 1]); k = (r > .105) & (r < .226); T = L0[0][L0[3]]; zb = float(L0[0][k & (L0[0][:, 2] > .03)][:, 2].min()); M['cov'].append(dict(c=[round(float(x), 3) for x in c], z=[round(float(x), 4) for x in z], zb=round(zb, 4)))
        for l, (V, N, C, I, a) in enumerate((L0, L1)): qoy(out, M, f'd{st}{l}', V, N, C, I, a)
    pack(G + 'ty_disk.png.t', out, M); os.replace(G + 'ty_disk.png.t', G + 'ty_disk.png'); print('disk', [q['zb'] for q in M['cov']], [M[f'd{s}0']['t'] for s in range(8)], [M[f'd{s}1']['t'] for s in range(8)], os.path.getsize(G + 'ty_disk.png') // 1024, 'KB')
if __name__ == '__main__':
    for n in sys.argv[1:]: disklar() if n == 'disk' else mashina(n)
