# hamma qismlarni o'yin fayliga yig'ish: game/data/<mashina>.png
import sys, os, json, pickle; sys.path.insert(0, 'tools'); from sinf import *; from mz import *; from pack import pack
car = sys.argv[1]; d = np.load(D + f'lod_{car}.npz'); G = pickle.load(open(D + f'gil_{car}.pkl', 'rb')); H = pickle.load(open(D + f'osm_{car}.pkl', 'rb')); (IV, IN, IC, II, IA), SW, sm = pickle.load(open(D + f'sal_{car}.pkl', 'rb')); out = {}; M = {}
from sinf8 import W8S, GR8; N8 = car in W8S
XW = (W8S[car][0][0], *[round((q[2] + q[3]) / 2, 4) for q in W8S[car]]) if N8 else dict(m4=(1.406, .765, .775), svj=(1.35, .86, .84), t4=(1.356, .8775, .8275), chiron=(1.3555, .8745, .833), r8=(1.325, .7775, .783), m3=(1.3825, .8155, .806), agera=(1.331, .8425, .8175))[car]
get = lambda k: tuple(d[k + q] for q in 'VNCI') + (d[k + 'A'],) if k + 'V' in d else None
def cat5(L): V, N, C, I = join([q[:4] for q in L]); return V, N, C, I, np.concatenate([q[4] for q in L])
def taxta(): # tag plitasi (Chiron va TYPE 4 osti ochiq): kuzovning pastki chizig'idan 3 sm ichkarida
    Y = dict(chiron=.135, t4=.140, m3=.085, ghost=.205, brabus=.400, huayra=.092)[car]; Vb, _, _, Ib, _ = get('g0_'); R = Ray(np.ascontiguousarray(Vb[Ib], 'f4')); xs = np.linspace(Vb[:, 0].min() + .02, Vb[:, 0].max() - .02, 120) if car != 'brabus' else np.linspace(-.90, .90, 60); W = np.full(len(xs), .9 if car != 'brabus' else .78)
    for y in (Y + .015, Y + .05, Y + .09, Y + .13, Y + .18):
        i, t, _, _ = R.hit(np.stack([xs, np.full(len(xs), y), np.full(len(xs), 1.6)], 1), np.tile([0, 0, -1.], (len(xs), 1))); z = np.where(i >= 0, 1.6 - t, 9); W = np.minimum(W, np.where(z < .25, .60, z) - .03)
    for wx in (XW[0], -XW[0]): W = np.where(np.abs(xs - wx) < .40, np.minimum(W, .60), W)
    f = [R.hit(np.array([[3. * s, Y + .06, z] for z in np.linspace(0, .9, 19)]), np.tile([-s, 0, 0.], (19, 1))) for s in (1, -1)]; zz = np.linspace(0, .9, 19)
    for (i, t, _, _), s in zip(f, (1, -1)): # old va orqa bamper chizig'i
        e = np.where(i >= 0, 3 - t, 0) - .04; lim = np.array([zz[(e < abs(x)) & (zz > 0)].min(initial=.95) - .05 if x * s > .5 else 9 for x in xs]); W = np.minimum(W, lim)
    W = np.minimum.reduce([np.roll(W, k) for k in (-1, 0, 1)]); k = W > .05; xs, W = xs[k], W[k]; P = []
    for x0, x1, a, b in zip(xs[:-1], xs[1:], W[:-1], W[1:]):
        for y, f_ in ((Y, 0), (Y + .012, 1)): q = [[x0, y, -a], [x1, y, -b], [x1, y, b], [x0, y, a]]; q = q[::-1] if f_ else q; P += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        for s in (1, -1): q = [[x0, Y, s * a], [x1, Y, s * b], [x1, Y + .012, s * b], [x0, Y + .012, s * a]]; q = q if s > 0 else q[::-1]; P += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    P = np.array(P, 'f4'); q = weld(P, silliq(P, 30), np.full(len(P), K['VO'])); q = simp(*q, 1e-3, wn=.01); return (*q, np.full(len(q[0]), .30, 'f4'))
def astar(): # ichki qora qatlam: panellar orasidagi tirqishlardan yorug'lik o'tmasin (faqat yaqin nusxada)
    V, N, C, I, A = get('l1_'); R = Ray(np.ascontiguousarray(np.concatenate([V[I]] + ([d['g1_V'][d['g1_I']]] if 'g1_V' in d else [])), 'f4')); T = V[I]; c = T.mean(1); n = N[I].mean(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); k = np.isin(C[I[:, 0]], [K['PA'], K['PB'], K['CF']]) & (np.abs(c[:, 2]) < .93)
    i, t, _, _ = R.hit((c - n * 2e-3).astype('f4'), -n.astype('f4')); k &= (i < 0) | (t > .05); g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); k &= (np.abs((g[:, None] * N[I]).sum(2)) > .8).all(1); V, N, C, I = compact(V, N, C, I[k]); V = (V - N * .011).astype('f4'); v0, n0, _, i0, _ = get('g0_'); i0 = orient(v0, n0, i0); T0 = v0[i0]; G0 = np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0]); G0 /= np.maximum(np.linalg.norm(G0, axis=1, keepdims=True), 1e-14); R0 = Ray(np.ascontiguousarray(T0, 'f4')); T = V[I]; n = N[I]; ok = np.ones(len(I), bool)
    for wt in ([1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3, 1 / 3, 1 / 3], [.5, .5, 0], [0, .5, .5], [.5, 0, .5]): # yaqin nusxadan tashqariga chiqqan bo'laklar olib tashlanadi
        a = np.array(wt)[None, :, None]; p = (T * a).sum(1); q = (n * a).sum(1); q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); i, t, _, _ = R0.hit(p, q); ok &= (i >= 0) & (t > .0025) & (t < .045) & ((G0[np.maximum(i, 0)] * q).sum(1) > .3)
    V, N, C, I = compact(V, N, C, I[ok]); return V, N, np.full(len(V), K['VO']), I, np.full(len(V), .02, 'f4')
fl = [taxta()] if car in ('chiron', 't4', 'm3', 'ghost', 'brabus', 'huayra') else []; ich = astar(); print('astar', len(ich[3]), 'taxta', len(fl[0][3]) if fl else 0)
def bolak(k, box, dan, ga): # shu quti ichida to'liq yotgan bog'langan bo'lakning sinfini almashtirish
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    V, C, I = d[k + 'V'], d[k + 'C'].copy(), d[k + 'I']; u, iv = np.unique(np.round(V, 4), axis=0, return_inverse=True); iv = iv.ravel(); J = iv[I]; _, l = connected_components(coo_matrix((np.ones(len(J) * 2), (np.r_[J[:, 0], J[:, 1]], np.r_[J[:, 1], J[:, 2]])), shape=(len(u),) * 2), False); l = l[iv]; a = np.abs(V[:, 2]); ok = (V[:, 0] >= box[0]) & (V[:, 0] <= box[1]) & (V[:, 1] >= box[2]) & (V[:, 1] <= box[3]) & (a >= box[4]) & (a <= box[5]); bad = np.unique(l[~ok]); s = ok & ~np.isin(l, bad) & (C == K[dan]); C[s] = K[ga]; print('bolak', k, dan, '->', ga, int(s.sum())); d[k + 'C'] = C
if car in ('ghost', 'brabus'): # orqadagi oq chiroqlar kunduzgi chiroq emas: orqaga yurish chirog'i (oq plastik) yoki mayda qism (kulrang)
    d = dict(d)
    for k in ('g0_', 'g5_', 'l1_', 'l2_'):
        if k + 'C' in d: V, C = d[k + 'V'], d[k + 'C'].copy(); s = (C == K['DR']) & (V[:, 0] < -.8); C[s] = K['LB']; C[s & (np.abs(V[:, 2]) > .6)] = K['B2']; d[k + 'C'] = C; print('orqa chiroq', k, int(s.sum()))
if car == 'svj': d = dict(d); [bolak(k, (1.890, 1.925, .508, .584, .670, .746), 'GB', 'HL') for k in ('g0_', 'l1_')] # faradagi linza
SH0, OF0 = 8e-5, -2.6; SHK, OFK = GR8.get(car, (SH0, OF0)) # uzun mashinaning kuzovi o'z to'rida, g'ildirak/osma/support hammada bir xil
SH_, OF_ = SH0, OF0 # hamma mashina va qism uchun bir xil o'lchov to'ri: 0,08 mm (shader ichida o'zgarmas)
FIN = {}
def put(key, q, B=None, UV=None): # UV = (u, teksturali nuqta belgisi): salon rasmi; joy 3xu16, normal 2xi16, sinf|AO|suyak u16, uchburchaklar zigzag
    SH_, OF_ = (SH0, OF0) if key[0] in 'rco' else (SHK, OFK); V, N, C, I, A = q; I = orient(V, N, I); FIN.update({key + '_V': V, key + '_N': N, key + '_C': C, key + '_I': I}); d = np.empty(I.size, 'u4'); mo.optimize_vertex_cache(d, np.ascontiguousarray(I, 'u4').ravel(), len(d), len(V)); u, first = np.unique(d, return_index=True); o = u[np.argsort(first)]; inv = np.empty(len(V), 'i8'); inv[o] = np.arange(len(o)); d = inv[d]; V, N, C, A = V[o], N[o], C[o], A[o]; g = np.round((V - OF_) / SH_); assert g.min() >= 0 and g.max() < 65536, (key, V.min(0), V.max(0))
    w = C.astype(int) | (np.round(np.clip(A, 0, 1) * 63).astype(int) << 6) | ((B[o].astype(int) if B is not None else 0) << 12); out[key + '_p'] = g.astype(np.uint16).T.ravel(); out[key + '_n'] = oct16(N).T.ravel(); out.update({key + '_u': np.round(np.clip(UV[0][o], 0, 1) * 65535).astype(np.uint16).T.ravel()} if UV else {}); w = w | ((UV[1][o] > 0).astype(int) << 12) if UV else w; out[key + '_w'] = w.astype(np.uint16); dl = np.diff(d, prepend=0); zz = np.where(dl >= 0, dl * 2, -dl * 2 - 1); out[key + '_i'] = zz.astype(np.uint16 if zz.max() < 65536 else np.uint32); c = (V.min(0) + V.max(0)) / 2; M[key] = dict(v=len(V), t=len(d) // 3, c=[round(float(x), 4) for x in c], r=round(float(np.linalg.norm(V - c, axis=1).max()), 4))
put('b0', cat5([get('g0_')] + ([get('g5_')] if get('g5_') else []) + fl + [ich])); put('b1', cat5([get('l1_')] + fl)); put('b2', cat5([get('l2_')] + fl))
put('g0', get('g1_')); put('g1', get('o1_')); put('g2', get('o2_'))
if get('g3_'): put('w0', get('g3_')); put('w1', get('q1_')); put('w2', get('q2_'))
TX = 'tx' in sm; put('in', (IV, IN, IC, II, IA), UV=(sm['u'], sm['t']) if TX else None); put('sw', SW, UV=(sm['su'], sm['st']) if TX else None)
if TX: out['tx'] = np.asarray(sm['tx'], np.uint8); M['uv'] = [float(x) for x in sm['uv']]
if 'uz' in sm: put('i1', sm['uz']) # ochiq mashinaning uzoqdagi saloni
if car in GR8: M['gr'] = [SHK, OFK]
for ax in (0, 1):
    A, L1, ca, md = G[ax]; put(f'r{ax}0', A); put(f'r{ax}1', L1); put(f'c{ax}', ca); (sv, sn, sc, si, sa, sb), pts = H[ax]; put(f'o{ax}', (sv, sn, sc, si, sa), sb); M[f'gm{ax}'] = md; M[f'os{ax}'] = {k: v for k, v in pts.items()}
if os.path.exists(D + f'mot_{car}.pkl'): q = pickle.load(open(D + f'mot_{car}.pkl', 'rb')); put('en', q[:5])
# chiroq, mo'ri, raqam joylari
V, N, C, I, A = get('g0_'); T = V[I]; cl = C[I[:, 0]]; c = T.mean(1); a = area(T)
def joy(ks, k2=None):
    k = np.isin(cl, [K[x] for x in ks]) & (k2 if k2 is not None else True)
    if not k.any(): return None
    q = c[k]; w = a[k][:, None]; r = q[:, 2] > .05; r = r if r.any() else np.ones(len(q), bool); m = (q[r] * w[r]).sum(0) / w[r].sum(); return m, q[r].min(0), q[r].max(0)
o1 = d['g1_V'][d['g1_I']]; oc = d['g1_C'][d['g1_I'][:, 0]]; hl = joy(('HL', 'DR'), c[:, 0] > 0); tl = joy(('TL', 'TB', 'BL'), c[:, 0] < 0)
if tl is None or car == 'svj': k = oc == K['LR']; q = o1[k].mean(1); q = q[q[:, 2] > 0]; tl = (q.mean(0), q.min(0), q.max(0)) if len(q) else tl
ex = joy(('EX', 'EI')); M['hl'] = [round(float(x), 3) for x in hl[0]] if hl else [1.95, .36, .16]; M['tl'] = [round(float(x), 3) for x in tl[0]]; e = c[np.isin(cl, [K['EX'], K['EI']])]; e = e[e[:, 2] > -.01]; from scipy.cluster.vq import kmeans2
zs = np.sort(e[:, 2]); cut = np.flatnonzero(np.diff(zs) > .025); gr = np.split(zs, cut + 1); M['ex'] = [[round(float(e[(e[:, 2] >= g[0]) & (e[:, 2] <= g[-1])][:, 0].min()), 3), round(float(e[(e[:, 2] >= g[0]) & (e[:, 2] <= g[-1])][:, 1].mean()), 3), round(float((g[0] + g[-1]) / 2), 3)] for g in gr if len(g) > 8]
R = Ray(np.ascontiguousarray(np.concatenate([T] + ([d['g3_V'][d['g3_I']]] if 'g3_V' in d else [])), 'f4'))
def raqam(s, y): # yuzaga tegib turadigan raqam: x va qiyalik
    z, v = np.meshgrid(np.linspace(-.26, .26, 27), np.linspace(-.0575, .0575, 9)); o = np.stack([np.full(z.size, s * 3.), y + v.ravel(), z.ravel()], 1); i, t, _, _ = R.hit(o, np.tile([-s, 0, 0.], (len(o), 1))); x = s * (3 - np.where(i >= 0, t, 9)); x = x.reshape(9, -1) * s; r = x.max(1); k = r > 0; p = np.polyfit(v[:, 0][k], r[k], 1); sl = 0. if s > 0 else float(np.clip(p[0], -.36, .36)); b = (r[k] - sl * v[:, 0][k]).max() + .006; return [round(s * b, 4), y, 0, round(float(np.arctan(sl)), 4)]
PL = dict(m4=((1, .42), (-1, .76)), svj=((1, .215, 2.4836, -.5404), (-1, .405, 2.300, .05)), t4=((1, .272), (-1, .50)), chiron=((-1, .443, 2.1865, .08),), r8=(), m3=(), agera=((-1, .605),), mistral=((-1, .500),), laf=((-1, .555),), ghost=((1, .478), (-1, .800)), brabus=((1, .512), (-1, .520)), mie=((-1, .392),), vaz=((1, .375), (-1, .565)), cobalt=((1, .525), (-1, .575)), cla=((1, .450), (-1, .830)), cls=((1, .445), (-1, .775)), han=((1, .455), (-1, .520)), maybach=((1, .420), (-1, .800)), u9=((-1, .640),)).get(car, ()); M['pl'] = [raqam(*q) if len(q) == 2 else [q[0] * q[2], q[1], 0, q[3]] for q in PL]
lo, hi = V.min(0), V.max(0); M.update(x0=float(lo[0]), x1=float(hi[0]), top=float(hi[1]), wd=float(np.abs(V[c.shape[0] * 0:, 2])[V[:, 1] < .70].max()), xw=XW, ek=sm['ek'], eye=sm['eye'], wc=sm['wc'], tilt=sm['tilt'])
if get('g3_'): w = d['g3_V']; M['wb'] = [w.min(0).round(3).tolist(), w.max(0).round(3).tolist()]
p = f'game/data/{car}.png'; pack(p + '.tmp', out, json.loads(json.dumps(M, default=lambda x: x.tolist() if hasattr(x, 'tolist') else float(x)))); os.replace(p + '.tmp', p)
print(car, round(os.path.getsize(p) / 1e6, 2), 'MB', {k: v['t'] for k, v in M.items() if isinstance(v, dict) and 't' in v}); print({k: M[k] for k in ('hl', 'tl', 'ex', 'pl', 'x0', 'x1', 'top', 'wd', 'wb') if k in M})
np.savez(D + f'fin_{car}.npz', **FIN) # tekshiruvlar uchun
