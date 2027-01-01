# 3-bosqich: ko'rinmas yuzalarni olish, 3 LOD, AO -> lod_<mashina>.npz
import sys, time; from sinf import *; from mz import *
car = sys.argv[1]; T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:5.1f}s]', car, *a, flush=True)
from sinf8 import W8S, EYE8; N8 = car in W8S
SPEC = dict(w=W8S[car], eye=EYE8[car], e0=3.2e-4, e1=9e-4, t=(17000, 3700)) if N8 else dict( # g'ildirak (x, r, z ichki, z tashqi) old/orqa; haydovchi ko'zi; aniqlik (m); LOD1/2 maqsad
    m4=dict(w=((1.406, .3306, .64, .90), (-1.406, .3376, .63, .912)), eye=(-.30, 1.10, -.38), e0=3.2e-4, e1=1.0e-3, t=(15000, 3400)),
    svj=dict(w=((1.35, .3305, .73, .99), (-1.35, .3555, .66, 1.017)), eye=(-.05, .93, -.36), e0=3.2e-4, e1=9e-4, t=(16000, 3600)),
    t4=dict(w=((1.356, .3462, .74, 1.005), (-1.356, .3829, .66, 1.005)), eye=(.06, .92, -.36), e0=3.2e-4, e1=1.0e-3, t=(15000, 3400)),
    chiron=dict(w=((1.3555, .3395, .73, 1.017), (-1.3555, .3555, .655, 1.0105)), eye=(.02, .97, -.36), e0=3.2e-4, e1=9e-4, t=(15000, 3400)),
    r8=dict(w=((1.325, .326, .60, .935), (-1.325, .350, .58, .953)), eye=(.02, .95, -.36), e0=3.2e-4, e1=9e-4, t=(16000, 3600)),
    m3=dict(w=((1.3825, .3254, .68, .958), (-1.3825, .3356, .68, .956)), eye=(-.25, 1.04, -.38), e0=3.2e-4, e1=9e-4, t=(16000, 3600)),
    agera=dict(w=((1.331, .330, .71, .975), (-1.331, .350, .64, .99)), eye=(-.05, .93, -.375), e0=3.2e-4, e1=9e-4, t=(16000, 3600)))[car]
d = np.load(D + f'pre_{car}.npz'); G = {g: tuple(d[f'{g}_{q}'] for q in 'VNCI') for g in range(6) if f'{g}_V' in d}
def silindr(x, r, z0, z1, n=40): a = np.linspace(0, 2 * np.pi, n + 1)[:-1]; c = np.stack([x + r * np.cos(a), r + r * np.sin(a)], 1); p = lambda q, z: np.column_stack([q, np.full(len(q), z)]); b = np.roll(c, -1, 0); m = np.tile([x, r], (n, 1)); A, B, C_, D_ = p(c, z0), p(b, z0), p(b, z1), p(c, z1); return np.concatenate([np.stack([A, B, C_], 1), np.stack([A, C_, D_], 1), np.stack([p(m, z0), A, B], 1), np.stack([p(m, z1), D_, C_], 1)])
W = np.concatenate([silindr(x, r, s * a, s * b) for x, r, a, b in SPEC['w'] for s in (-1, 1)]).astype('f4')
op = [G[g][0][G[g][3]] for g in (0, 2, 3, 4, 5) if g in G]; occ = np.concatenate(op); R = Ray(occ); RW = Ray(np.concatenate([occ, W]))
# pastdan ochiqmi?
x, z = np.meshgrid(np.linspace(-1.9, 1.9, 60), np.linspace(-.7, .7, 24)); o = np.stack([x.ravel(), np.full(x.size, -.5), z.ravel()], 1); i, t, _, _ = R.hit(o, np.tile([0, 1., 0], (x.size, 1))); h = np.where(i >= 0, t - .5, 9); log('ostki yuza: <.35 m', (h < .35).mean().round(2), 'ochiq', (h > .5).mean().round(2)); 
eyes = [SPEC['eye'], (SPEC['eye'][0], SPEC['eye'][1], -SPEC['eye'][2]), (SPEC['eye'][0] - .3, SPEC['eye'][1] + .1, 0)]
PAINT = [K[k] for k in ('PA', 'PB', 'GL', 'B1', 'B2', 'B3', 'CR') + (('CF',) if car == 'm4' else ())]; MAYDA = [K[k] for k in ('TL', 'HL', 'LB', 'VO', 'MB', 'SH', 'AL', 'EV', 'RG', 'TB', 'BL')]; L0 = {}; out = {}; meta = {}
KATTA = {('maybach', 0): 92000, ('maybach', 1): 5200, ('cobalt', 0): 100000, ('cobalt', 1): 6000, ('rennsport', 0): 86000, ('rennsport', 1): 5200}
def tashqi(L, R, cls, lim, nd=64, ko_z=False): # ichki qatlam: tashqaridan deyarli ko'rinmaydigan bo'yoq/oyna uchburchaklari uzoq nusxalarda kerak emas
    V, N, C, I = L; T = V[I]; n = N[I].mean(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); f = np.zeros(len(I)) # yirik uchburchakning bir chekkasi ko'rinsa ham qoladi: 7 nuqtadan eng ochig'i
    for wt in ([1 / 3, 1 / 3, 1 / 3], [.86, .07, .07], [.07, .86, .07], [.07, .07, .86], [.47, .47, .06], [.06, .47, .47], [.47, .06, .47]):
        c = (T * np.array(wt)[None, :, None]).sum(1); a = np.zeros(len(I)); w = np.zeros(len(I))
        for d in fib(nd):
            if d[1] < -.12: continue
            q = np.flatnonzero((n @ d > .15) & (f < lim)); h = np.asarray(R.occ((c[q] + n[q] * 1.2e-3).astype('f4'), np.tile(d, (len(q), 1)).astype('f4'))) < 0; k = n[q] @ d; a[q] += h * k; w[q] += k
        f = np.maximum(f, a / np.maximum(w, 1e-6))
    k = (f >= lim) | (visible(V, I, R, eyes, nd=0) if ko_z else False) | ~np.isin(C[I[:, 0]], cls); log('ichki qatlam', (~k).sum(), '/', len(k)); return compact(V, N, C, I[k])
for g, (V, N, C, I) in G.items():
    if N8 and g in (2, 4): continue # salon va rul: salon8.py
    if g in (0, 3): v = visible(V, I, R, eyes); log('guruh', g, 'ko‘rinadigan', v.sum(), '/', len(v)); V, N, C, I = compact(V, N, C, I[v])
    V, N, C, I = simp(V, N, C, I, SPEC['e0'] if g < 2 or g == 3 else 6e-4, wn=.03)
    if (car, g) in KATTA and g == 0: log('avval', len(I)); V, N, C, I = tashqi((V, N, C, I), RW, [K['PA'], K['PB'], K['VO'], K['MB']], .03, nd=40, ko_z=True) # ko'rinmaydigan ichki qatlam avval olinadi, uchburchaklar ko'rinadigan yuzaga qoladi
    for e_, w_ in ((3.5e-4, .05), (4.5e-4, .040), (6.5e-4, .032), (9e-4, .024), (1.3e-3, .016)): # juda zich manbalar (Maybach, Cobalt, Rennsport)
        if len(I) > KATTA.get((car, g), 1e9): V, N, C, I = simp(V, N, C, I, e_, target=int(KATTA[car, g] * .97), wn=w_ if g == 0 else .012); log('katta', g, e_, len(I))
    lk = np.isin(C, PAINT).astype('u1'); n1 = len(I)
    if g == 0: V, N, C, I = simp(V, N, C, I, SPEC['e1'], wn=.02, lock=lk); V, N, C, I = simp(V, N, C, I, 2.2e-3, wn=.012, lock=(~np.isin(C, MAYDA)).astype('u1'))
    if g == 0 and car in ('chiron', 'genesis'): # notekis normalli mayda qismlar: joylashuv bo'yicha qayta silliqlash
        m = np.isin(C[I[:, 0]], [K[k] for k in (('CF', 'LB', 'HL', 'VO') if car == 'chiron' else ('VO',))]); P = V[I[m]]; q = simp(*weld(P, np.zeros_like(P), C[I[m][:, 0]]), 1.1e-3 if car == 'chiron' else 1.8e-3, wn=0); P = q[0][q[3]]; q = weld(P, silliq(P, 38), q[2][q[3][:, 0]]); log('qayta silliqlandi', m.sum(), '->', len(q[3])); V, N, C, I = join([compact(V, N, C, I[~m]), q])
    if g == 3: V, N, C, I = simp(V, N, C, I, 1.5e-3, wn=.012, lock=(~np.isin(C, MAYDA)).astype('u1'))
    if g == 0: V, N, C, I = tashqi((V, N, C, I), RW, [K['PA'], K['PB']], .04, ko_z=True)
    if g in (0, 1, 3): (V, N, C, I), u = tashqariga(V, N, C, I, RW if g != 1 else R); log('teskari yuzalar', g, round(u, 4))
    if g == 0: (V, N, C, I), u = ikki_qavat(V, N, C, I, RW, Ray, [K['PA'], K['PB'], K['CF']]); log('ikki qavat', u)
    log('guruh', g, n1, '->', len(I)); L0[g] = (V, N, C, I)
def maydala(V, N, C, I, A, dA=.30, L0_=.045, mx=9000): # AO keskin o'zgargan uzun qirralarni o'rtasidan bo'lish (ikki tomondagi uchburchak birga)
    _, u = np.unique(np.round(V / 2e-5).astype(np.int64), axis=0, return_inverse=True); u = u.ravel(); E = np.stack([I, np.roll(I, -1, 1)], 2); l = np.linalg.norm(V[E[..., 0]] - V[E[..., 1]], axis=2); a = np.abs(A[E[..., 0]] - A[E[..., 1]]); key = np.minimum(u[E[..., 0]], u[E[..., 1]]) * (u.max() + 1) + np.maximum(u[E[..., 0]], u[E[..., 1]]); b = (a > dA) & (l > L0_); w = (a * l)[b]; ks = key[b]; o = np.argsort(-w)[:mx]; B = np.isin(key, ks[o]); n = B.sum(1); out = [I[n == 0]]; NV, NN, NC = [V], [N], [C]; c = len(V)
    def orta(i, j): # yangi nuqta (sinf va normal shu uchburchakniki)
        nonlocal c; m = N[i] + N[j]; NV.append((V[i] + V[j]) / 2); NN.append(m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)); NC.append(C[i]); r = np.arange(c, c + len(i)); c += len(i); return r
    for k in (1, 2, 3):
        t = np.flatnonzero(n == k)
        if not len(t): continue
        q, bb = I[t], B[t]; s = bb.argmax(1) if k == 1 else (~bb).argmax(1) if k == 2 else np.zeros(len(t), int); r = np.arange(len(t)); p = [q[r, (s + j) % 3] for j in range(3)] # k=1: 0-1 qirra; k=2: 0-1 qirra butun
        if k == 1: m = orta(p[0], p[1]); out += [np.stack([p[0], m, p[2]], 1), np.stack([m, p[1], p[2]], 1)]
        elif k == 2: m, h = orta(p[1], p[2]), orta(p[2], p[0]); out += [np.stack([p[0], p[1], m], 1), np.stack([p[0], m, h], 1), np.stack([h, m, p[2]], 1)]
        else: m, h, g = orta(p[0], p[1]), orta(p[1], p[2]), orta(p[2], p[0]); out += [np.stack([p[0], m, g], 1), np.stack([m, p[1], h], 1), np.stack([g, h, p[2]], 1), np.stack([m, h, g], 1)]
    V, N, C, I = np.concatenate(NV).astype('f4'), np.concatenate(NN).astype('f4'), np.concatenate(NC), np.concatenate(out).astype(np.uint32); return weld(V[I], N[I], C[I[:, 0]])
MAYDA_AO = dict(r8=('CR', 'S1', 'AL', 'IM'), m3=('RN', 'S1', 'AL', 'IM'), agera=('EO',), mistral=('CR', 'B1', 'AL'), amg=('CR', 'S1', 'AL'), genesis=('CR',), brabus=('S1', 'CR'), mie=('CR',)).get(car); RA_ = RW
if MAYDA_AO: L_ = [L0[g][0][L0[g][3]][~np.isin(L0[g][2][L0[g][3][:, 0]], [K[x] for x in MAYDA_AO])] for g in (0, 3) if g in L0]; RA_ = Ray(np.ascontiguousarray(np.concatenate(L_ + ([op[1]] if 2 in G else []) + [W]), 'f4')) # belgi, qulf va tasmalar kuzovga dog' soya tashlamasin
for g in ((0, 3) if MAYDA_AO else ()):
    if g not in L0: continue
    for _ in range(3): q = L0[g]; n1 = len(q[3]); a = bake(q[0], q[1], q[3], RA_, rays=24, dist=1.0); L0[g] = maydala(*q, a); log('AO bo‘yicha maydalash', g, n1, '->', len(L0[g][3]))
for g, (V, N, C, I) in L0.items():
    A = bake(V, N, I, RA_ if g in (0, 3, 5) else R, rays=40 if g else 48, dist=1.0 if g in (0, 3) else .8); out[f'g{g}_V'], out[f'g{g}_N'], out[f'g{g}_C'], out[f'g{g}_I'], out[f'g{g}_A'] = V, N, C, I, A; log('AO', g, len(V), 'o‘rtacha', A.mean().round(3))
V, N, C, I = L0[0]; print({NOM[a]: int(n) for a, n in zip(*np.unique(C[I[:, 0]], return_counts=True))})
from scipy.spatial import cKDTree; from uzoqn import qayta
def uzoq(L, err, target, opt=0, ang=50): # faqat joylashuv bo'yicha soddalashtirib, normallarni asl modeldan qaytaramiz
    V, N, C, I = L; P = V[I]; c = C[I[:, 0]]; v, n, k, i = weld(P, np.zeros_like(P), c); v, n, k, i = simp(v, n, k, i, err, target=target, wn=0, opt=PRUNE | opt)
    if len(i) > target * 1.25: v, n, k, i = simp(v, n, k, i, err * 2.5, target=target, wn=0, opt=PRUNE | PERM)
    P = v[i]; c = k[i[:, 0]]; S = silliq(P, ang).reshape(-1, 3); d, j = cKDTree(V).query(P.reshape(-1, 3), k=8); w = (N[j] * S[:, None]).sum(2) - d * 2e3; b = j[np.arange(len(j)), w.argmax(1)]; q = N[b]; q = np.where(((q * S).sum(1) > .55)[:, None], q, S); return weld(P, q.reshape(-1, 3, 3).astype('f4'), c)
RG_ = Ray(np.concatenate([occ, G[1][0][G[1][3]]]) if 1 in G else occ); F0 = dict(L0)
if 1 in L0: F0[1] = tashqi(L0[1], RG_, [K[k] for k in ('GL', 'LC', 'LR', 'GD')], .22)
def ochiq(V, N, g): k = cKDTree(np.concatenate([L0[g][0], L0[g][1] * .02], 1)); return out[f'g{g}_A'][k.query(np.concatenate([V, N * .02], 1))[1]]
for l, tg in zip((1, 2), SPEC['t']):
    for g, key, e, t in ((0, 'l', (4e-3, 2.2e-2), tg), (1, 'o', (4e-3, 1.6e-2), (1200, 420)[l - 1]), (3, 'q', (3e-3, 1.5e-2), (900, 200)[l - 1])):
        if g not in L0: continue
        q = uzoq(F0[g], e[l - 1], t, PERM if l == 2 else 0); q, ul = qayta(q, L0[g]); [out.__setitem__(f'{key}{l}_{a}', x) for a, x in zip('VNCIA', (*q, ochiq(q[0], q[1], g)))]; log('LOD', l, key, len(q[3]), 'uch', len(q[0]))
np.savez(D + f'lod_{car}.npz', **out); log('tayyor')
