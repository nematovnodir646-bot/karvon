# salon (to'qqiz yangi mashina): teksturali uchburchaklar UV bilan birga yengillashtiriladi, rul o'z o'qiga keltiriladi -> sal_<mashina>.pkl
# ((V,N,C,I,A), (rul V,N,C,I,A), md): md['u'], md['su'] - UV (0..1), md['t'], md['st'] - teksturali nuqtalar, md['tx'] - JPEG baytlari, md['uv'] - [masshtab, siljish]
import sys, io, time, pickle; sys.path[:0] = ['tools/mash', 'tools/mash9']
import salon8 as S8; from salon8 import *; from sinf9 import *; from mz import _f, ABS, fib; from PIL import Image; import sinf9
def paylash(P, N, U, C, T, eps=2e-5): # nuqtalarni birlashtirish: joy + normal + uv + sinf
    p, n, u = P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2); c = np.repeat(C.astype(np.int64) * 4 + T, 3); r = np.random.default_rng(5).integers(1, 2 ** 62, 9, dtype=np.int64) | 1; t3 = np.repeat(T > 0, 3)
    with np.errstate(over='ignore'): h = (np.round(p / eps).astype(np.int64) * r[:3]).sum(1) + (np.round(n * 250).astype(np.int64) * r[3:6]).sum(1) + c * r[6] + np.where(t3[:, None], np.round(u * 16384).astype(np.int64), 0) @ r[7:9]
    _, i, inv = np.unique(h, return_index=True, return_inverse=True); I = inv.reshape(-1, 3).astype(np.uint32); k = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); return p[i].astype('f4'), n[i].astype('f4'), np.where(t3[:, None], u, 0)[i].astype('f4'), np.repeat(C, 3)[i].astype('i4'), np.repeat(T, 3)[i].astype('i4'), I[k]
def ixcham(Q, I): u, inv = np.unique(I, return_inverse=True); return [x[u] for x in Q], inv.reshape(-1, 3).astype(np.uint32)
def simp5(Q, I, err, target=0, wn=.012, wu=.30, opt=0): # Q = [V, N, U, C, T]
    V, N, U = Q[0], Q[1], Q[2]; A = np.ascontiguousarray(np.concatenate([N, U], 1), 'f4'); V = np.ascontiguousarray(V, 'f4'); J = np.ascontiguousarray(I, 'u4'); d = np.zeros(I.size, 'u4'); re = np.zeros(1, 'f4'); w = np.array([wn] * 3 + [wu] * 2, 'f4'); n = _f(d.ctypes.data, J.ctypes.data, J.size, V.ctypes.data, len(V), 12, A.ctypes.data, 20, w.ctypes.data, 5, None, int(target) * 3, err, ABS | opt, re.ctypes.data); return ixcham(Q, d[:n].reshape(-1, 3))
def ochiq_tomon(P, N, R, nd=48, eps=4e-4): # yuza qaysi tomondan ochiq bo'lsa, normal va yo'nalish o'sha tomonga (bir xil o'ralgan qo'shnilar birga) -> P, N, teskari
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components; g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]).astype('f8'); L = np.linalg.norm(g, axis=1, keepdims=True); g /= np.maximum(L, 1e-14); ar = L[:, 0] / 2; nt = len(P); F = np.zeros(nt); B = np.zeros(nt); W = np.array([[1 / 3] * 3, [.7, .15, .15], [.15, .7, .15], [.15, .15, .7]]); c4 = [(P * w[None, :, None]).sum(1) for w in W]
    for k, d in enumerate(fib(nd)): q = g @ d; s = np.where(q > 0, 1., -1.); h = np.asarray(R.occ((c4[k % 4] + g * (s * eps)[:, None]).astype('f4'), np.tile(d, (nt, 1)).astype('f4'))) < 0; a = np.abs(q) * h; F += np.where(q > 0, a, 0); B += np.where(q > 0, 0, a)
    _, u = np.unique(np.round(P.reshape(-1, 3) / 2e-5).astype(np.int64), axis=0, return_inverse=True); J = u.ravel().reshape(-1, 3); nv = J.max() + 1; e = np.concatenate([J[:, [0, 1]], J[:, [1, 2]], J[:, [2, 0]]]).astype(np.int64); t = np.tile(np.arange(nt), 3); k1 = e[:, 0] * nv + e[:, 1]; k2 = e[:, 1] * nv + e[:, 0]; o = np.argsort(k1); ks = k1[o]; j = np.minimum(np.searchsorted(ks, k2), len(ks) - 1); m = ks[j] == k2; nc, l = connected_components(sp.coo_matrix((np.ones(m.sum()), (t[m], t[o[j[m]]])), (nt, nt)), directed=False)
    f = np.bincount(l, F * ar, nc); b = np.bincount(l, B * ar, nc); sg = np.where((g * N.sum(1)).sum(1) < 0, -1., 1.); v = np.bincount(l, sg * ar, nc); ps = np.where(b > f * 1.25, -1., np.where(f > b * 1.25, 1., np.where(v < 0, -1., 1.))); s = ps[l]; D = g * s[:, None]; n = N.astype('f8').copy(); dt = (n * D[:, None]).sum(2); n[dt < -.02] *= -1; dt = np.abs(dt); k = np.where(dt < .12, .35, 0.); n = n + D[:, None] * k[:, :, None]; n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); return n.astype('f4'), s < 0
def silliq9(s, c, k): # silliqlanmagan qismlarga silliq normal
    for o in np.unique(s.O[k]):
        i = np.flatnonzero(k & (s.O == o)); fl = np.abs(s.N[i] - s.N[i][:, :1]).max((1, 2)) < 2e-3
        if fl.mean() > .3: n = silliq(s.P[i], 42); s.N[i[fl]] = n[fl]
def atlas(car, s, k): # k - teksturali uchburchaklar; -> JPEG, UV (0..1), [masshtab, siljish]
    U = s.UV.copy(); ms = np.unique(s.M[k])
    if car == 'cla': return atlas_cla(s, k)
    a = np.clip(rasm9(car, s.mats, int(ms[0])), 0, 1); im = Image.fromarray((a * 255 + .5).astype('u1')); n = min(1024, max(512, im.size[0] if im.size[0] in (512, 1024) else 1024)); im = im.resize((n, n), Image.LANCZOS); uv = U[k]; lo = float(np.floor(uv.min() * 16) / 16); hi = float(np.ceil(uv.max() * 16) / 16); lo, hi = min(lo, 0.), max(hi, 1.); U[k] = (uv - lo) / (hi - lo); return im, U, [hi - lo, lo]
def atlas_cla(s, k): # to'rtta kichik rasm bitta atlasda: 0 tugmalar, 1 belgilar, 2 chok (ikki nusxa), 3 kamar (ikki nusxa)
    U = s.UV.copy(); A = np.zeros((1024, 1024, 3), 'f4') + .02; import glob; Y = 'ish/work/yangi9/cla/'; op = lambda n: np.asarray(Image.open(glob.glob(Y + '**/' + n, recursive=True)[0]).convert('RGBA').resize((512, 512), Image.LANCZOS), 'f4') / 255
    def qoy(nom, mats, r, c, kat, fon):
        q = op(nom); rgb = q[..., :3] * q[..., 3:] + np.asarray(fon) * (1 - q[..., 3:]) if fon is not None else q[..., :3]
        if kat == 2: rgb = np.concatenate([rgb[:, ::2], rgb[:, ::2]], 1)
        A[r * 512:r * 512 + 512, c * 512:c * 512 + 512] = rgb; i = np.flatnonzero(k & s.mm(*mats))
        if not len(i): return
        u = U[i]; u = u - np.floor(u.min(1, keepdims=True) + 1e-3); u[..., 0] = np.clip(u[..., 0] / kat, .002, .998); u[..., 1] = np.clip(u[..., 1], .002, .998); U[i] = np.stack([(u[..., 0] + c) / 2, (u[..., 1] + (1 - r)) / 2], -1)
    qoy('mercedes_cla45_dash_decals.png', ('decals_interior_emissive',), 0, 0, 1, (.035, .035, .037)); qoy('mercedes_cla45_details_diff.png', ('badge_alpha_normal',), 0, 1, 1, (.05, .05, .05)); qoy('leather_black_stitch_coloured_albedo.png', ('leather_black_stitch_coloured', 'fabric_suede_black_stitched_coloured1'), 1, 0, 2, None); qoy('seatbelt_02_diff.png', ('fabric_seatbelt_red',), 1, 1, 2, (.3, .02, .02)); return Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype('u1')), U, [1., 0.]
def korinish(P, R, ko, nd): V = P.reshape(-1, 3); return visible(V, np.arange(len(V), dtype=np.uint32).reshape(-1, 3), R, ko, nd=nd)
def ol(P, N, U, C, T, R, maqsad, xat, wn=.012, log_=''): # ko'rinadigan, to'g'ri qaragan, yengillashtirilgan
    N, f = ochiq_tomon(P, N, R); P, N, U = P.copy(), N.copy(), U.copy(); P[f], N[f], U[f] = P[f][:, ::-1], N[f][:, ::-1], U[f][:, ::-1]; *Q, I = paylash(P, N, U, C, T); n0 = len(I)
    for e in xat:
        Q, I = simp5(Q, I, e, wn=wn)
        if len(I) < maqsad: break
        wn = max(.005, wn * .85)
    log(log_, n0, '->', len(I), 'aniqlik', e, 'teskari', round(float(f.mean()), 3)); return Q, I
def rasm_sal(nom, qat, koz, im=None, uv=None, W=960, H=600): # qat: [(P, N, rang(T,3), U | None)], teksturalilar har pikselda
    P = np.concatenate([q[0] for q in qat]).astype('f4'); N = np.concatenate([q[1] for q in qat]); cc = np.concatenate([q[2] for q in qat]); U = np.concatenate([q[3] if q[3] is not None else np.full((len(q[0]), 3, 2), -9.) for q in qat]); R = Ray(np.ascontiguousarray(P)); a = None if im is None else (np.asarray(im, 'f4') / 255) ** 2.0; out = []
    for e, t, fov in koz:
        w_, h_ = W * 2, H * 2; o, d = cams(e, t, fov, w_, h_); i, tt, u, v = R.hit(o, d); h = i >= 0; q = i[h]; w = np.stack([1 - u[h] - v[h], u[h], v[h]], 1)[:, :, None]; n = (N[q] * w).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n = np.where((n * d[h]).sum(1)[:, None] > 0, -n, n); c = cc[q].copy()
        if a is not None:
            z = (U[q] * w).sum(1); m = U[q][:, 0, 0] > -5; z = z[m] * uv[0] + uv[1]; hh, ww = a.shape[:2]; c[m] = a[np.minimum(((1 - z[:, 1]) % 1 * hh).astype(int), hh - 1), np.minimum((z[:, 0] % 1 * ww).astype(int), ww - 1)] * (.35 + .65 * c[m][:, :1])
        L = np.array([.45, .8, .35]); L /= np.linalg.norm(L); rf = 2 * (n * -d[h]).sum(1)[:, None] * n + d[h]; sp_ = np.clip((rf * L).sum(1), 0, 1) ** 40; k = (.42 + .30 * n[:, 1]) + .65 * np.clip((n * L).sum(1), 0, 1); x = np.zeros((w_ * h_, 3)); x[:] = (.55, .62, .70); x[h] = c * k[:, None] + sp_[:, None] * .08; out.append((np.clip(x.reshape(h_ // 2, 2, w_ // 2, 2, 3).mean((1, 3)), 0, 1) ** .5 * 255).astype('u1'))
    k = 2 if len(out) > 1 else 1; out += [np.zeros_like(out[0])] * (-len(out) % k); Image.fromarray(np.concatenate([np.concatenate(out[i:i + k], 1) for i in range(0, len(out), k)], 0)).save(f'ish/shots/{nom}.jpg', quality=88); log('rasm', nom)
def palet9():
    p = palet(); p[K['ST']] = (1, .4, .05); p[K['SB']] = (.25, .06, .05); p[K['LE']] = (.06, .055, .05); p[K['LA']] = (.50, .25, .10); p[K['IL']] = (.8, .9, 1); p[K['S1']] = (.7, .05, .04); p[K['BT']] = (.10, .10, .11); p[K['KU']] = (.42, .22, .10); p[K['EO']] = (.95, .6, .05); p[K['AA']] = (.09, .09, .10); p[K['IP']] = (.07, .07, .075); p[K['RO']] = (.05, .05, .055); return p
def yakun(car, IN, SW, wc, a, ek, im=None, uv=None, koz=None, qosh_md=None): # IN=(Q,I), SW=(Q,I) mahalliy
    (V, N, U, C, T), I = IN; (sV, sN, sU, sC, sT), sI = SW; I = orient(V, N, I); sI = orient(sV, sN, sI); occ = np.concatenate([SL(G[g]) for g in (0, 3) if g in G] + [V[I]]); A = bake(V, N, I, Ray(np.ascontiguousarray(occ, 'f4')), rays=40, dist=.9); sA = bake(sV, sN, sI, Ray(np.ascontiguousarray(sV[sI], 'f4')), rays=36, dist=.12); log('AO', len(V), len(I), A.mean().round(3), 'rul', len(sI), 'markaz', np.round(wc, 4).tolist(), 'qiyalik', round(float(a), 4)); md = dict(ek=ek, eye=EYE, wc=nv(wc).tolist(), tilt=float(a), u=U, su=sU, t=T, st=sT, **(qosh_md or {}))
    if im is not None: b = io.BytesIO(); im.save(b, 'JPEG', quality=87, subsampling=0, optimize=True); md['tx'] = np.frombuffer(b.getvalue(), 'u1'); md['uv'] = uv; log('tekstura', im.size, len(md['tx']) // 1024, 'KB')
    pickle.dump(((V, N, C, I, A), (sV, sN, sC, sI, sA), md), open(D + f'sal_{car}.pkl', 'wb')); print({NOM[x]: int(n) for x, n in zip(*np.unique(C[I[:, 0]], return_counts=True))}, 'teksturali', int((T[I[:, 0]] > 0).sum())); pal = palet9(); Rz = rot('z', a).T; E_ = ekran_chiz(ek) if ek else np.zeros((0, 3, 3)); g0 = G[0]; f = lambda U_, T_, I_: np.where((T_[I_[:, 0]] > 0)[:, None, None], U_[I_], -9.)
    col = pal[C[I[:, 0]]] * (.25 + .9 * A[I].mean(1)[:, None] ** .6); col = np.where((T[I[:, 0]] > 0)[:, None], A[I].mean(1)[:, None], col); sc = np.where((sT[sI[:, 0]] > 0)[:, None], .5 + .5 * sA[sI].mean(1)[:, None], pal[sC[sI[:, 0]]] * (.3 + .7 * sA[sI].mean(1)[:, None])); e = nv(EYE)
    qat = [(V[I], N[I], col, f(U, T, I)), ((sV @ Rz + wc)[sI], (sN @ Rz)[sI], sc, f(sU, sT, sI)), (g0[0][g0[3]], g0[1][g0[3]], np.tile([.16, .17, .18], (len(g0[3]), 1)), None)] + ([(E_, np.tile(nv([-1, 0, 0]), (len(E_), 3, 1)), np.tile([.05, .3, .5], (len(E_), 1)), None)] if len(E_) else [])
    rasm_sal(f'sl_{car}', qat, koz or [(e + nv([.02, 0, 0]), e + nv([1, -.22, .05]), 74), (e + nv([-.10, .02, -EYE[2] * 1.6]), e + nv([.75, -.40, -.05]), 74)], im, uv)
def rul_yig(P, N, U, C, T, ga=None): # g=4 uchburchaklari -> mahalliy rul
    q = weld(P, N, C); wc, a, R0 = rul_joyi(q) if ga is None else ga; M_ = rot('z', a); P = ((P - wc) @ M_).astype('f4'); N = (N @ M_).astype('f4'); R_ = Ray(np.ascontiguousarray(P)); k = korinish(P, R_, [(-.45, .10, 0), (-.40, .18, .15), (-.40, .18, -.15)], 40); Q, I = ol(P[k], N[k], U[k], C[k], T[k], R_, 6200, (2.5e-4, 4e-4, 6e-4, 9e-4, 1.3e-3, 1.8e-3), .010, 'rul'); log('rul R', round(float(R0), 3)); return (Q, I), wc, a
def manba(): # o'z saloni bor mashina: (salon uchburchaklari, rul uchburchaklari, rasm, uv)
    s = norm9(car); c = TASNIF9[car](s); s.P = s.P + np.array([0, dy, 0], 'f4'); k = np.isin(c.g, (2, 4)) & (c.c >= 0); silliq9(s, c, k); im = uv = None; U = s.UV if s.UV.ndim == 3 and s.UV.shape[1] == 3 else np.zeros((len(s.P), 3, 2), 'f4')
    if c.t.any(): im, U, uv = atlas(car, s, c.t)
    return s, c, U, im, uv
def kozgu_yuzi(c, n, w, h, r=.018): # ko'zgu shishasi: yumaloq burchakli tekis yuza, normali n
    n = nv(n) / np.linalg.norm(n); u = np.cross(nv([0, 1, 0]), n); u /= np.linalg.norm(u); v = np.cross(n, u); c = nv(c); q = []
    for a0, sx, sy in ((0, 1, 1), (90, -1, 1), (180, -1, -1), (270, 1, -1)):
        for a in np.radians(np.linspace(a0, a0 + 90, 6)): q.append(c + u * (sx * (w / 2 - r) + r * np.cos(a)) + v * (sy * (h / 2 - r) + r * np.sin(a)))
    q = nv(q); m = len(q); P = np.stack([np.tile(c, (m, 1)), q, np.roll(q, -1, 0)], 1).astype('f4'); return P, np.tile(n, (m, 3, 1)).astype('f4'), np.full(m, K['MI'])
QOSH = dict(cls=lambda: [kozgu_yuzi((.1862 - .0035, 1.222, -.002), (-.985, 0, -.174), .236, .050)])
MAQ = dict(vaz=16000, cobalt=36000, rennsport=46000, cla=46000)
if __name__ == '__main__':
    e = nv(EYE); ek9 = {}
    try: from ekran9 import EK9; ek9 = EK9
    except ImportError: pass
    s, c, U, im, uv = manba(); R_ = Ray(np.ascontiguousarray(np.concatenate([SL(G[g]) for g in (0, 2, 3, 5) if g in G]), 'f4')); ko = [EYE, (EYE[0] + .12, EYE[1] - .04, EYE[2]), (EYE[0] - .1, EYE[1] + .05, EYE[2] * .4), (EYE[0], EYE[1], -EYE[2]), (EYE[0] - .35, EYE[1] + .06, 0)] + ([(EYE[0] - 1.0, EYE[1], q * .38) for q in (1, -1)] if car in ('han', 'cla', 'cls', 'cobalt', 'vaz') else [])
    i = np.flatnonzero((c.g == 2) & (c.c >= 0)); v = korinish(s.P[i], R_, ko, 36); i = i[v]; log('salon ko‘rinadigan', int(v.sum()), '/', len(v)); IN = ol(s.P[i], s.N[i], U[i], c.c[i], c.t[i].astype(int), R_, MAQ.get(car, 44000), (4e-4, 6e-4, 9e-4, 1.2e-3, 1.6e-3, 2.2e-3, 3e-3), .012, 'salon'); j = np.flatnonzero((c.g == 4) & (c.c >= 0)); SW, wc, a = rul_yig(s.P[j], s.N[j], U[j], c.c[j], c.t[j].astype(int))
    if car == 'vaz': # o'rindiqlar va rul yangidan yasaladi
        import salon as SA, salon9k as kb; kb.ulash(vars(SA)); SA.OUT.clear(); kb.vaz(); (V, N, U_, C, T), I = IN; k = C[I[:, 0]] != K['LA']; q = join([(V, N, C, I[k]), *SA.OUT]); n = len(q[0]); Q, I = ixcham([q[0].astype('f4'), q[1].astype('f4'), np.zeros((n, 2), 'f4'), q[2], np.zeros(n, 'i4')], q[3]); IN = (Q, I); r = kb.rul('vaz'); n = len(r[0]); SW = ([r[0], r[1], np.zeros((n, 2), 'f4'), r[2], np.zeros(n, 'i4')], r[3]); log('VAZ: yangi o‘rindiq va rul', len(I), len(r[3]))
    for P_, N_, C_ in QOSH.get(car, list)(): # qo'shimcha yuzalar
        (V, N, U_, C, T), I = IN; n = len(P_) * 3; IN = ([np.concatenate([V, P_.reshape(-1, 3)]), np.concatenate([N, N_.reshape(-1, 3)]), np.concatenate([U_, np.zeros((n, 2), 'f4')]), np.concatenate([C, np.repeat(C_, 3)]).astype('i4'), np.concatenate([T, np.zeros(n, 'i4')]).astype('i4')], np.concatenate([I, (len(V) + np.arange(n)).reshape(-1, 3).astype(I.dtype)]))
    yakun(car, IN, SW, wc, a, ek9.get(car, []), im, uv)
