# Daraxt, buta va tosh modellari (2 LOD): o'z generatorim. Chiqish: veg.png paketi
import sys, math, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from pack import pack
CELL = dict(chinor=0, terak=1, gul=2, orik=3, tol=4, qaragay=5, archa=6, saksovul=7, yulgun=8, qamish=9); BARK = dict(chinor=12, terak=13, tol=13, qaragay=14, archa=14, orik=15, saksovul=14, rock=16)
nz = lambda v: v / (np.linalg.norm(v) + 1e-9); UP = np.array([0., 1, 0])
def frame(d): a = nz(np.cross(d, UP if abs(d[1]) < .95 else np.array([1., 0, 0]))); return a, np.cross(d, a)
def branch(r, p, d, L, r0, r1, n, gn, force=(0, 0, 0), up=0.):
    P = [p.copy()]; R = [r0]; d = nz(d); F = np.array(force, float)
    for i in range(n): d = nz(d + r.normal(0, gn, 3) + F / n + UP * up / n); p = p + d * L / n; P.append(p.copy()); R.append(r0 + (r1 - r0) * ((i + 1) / n) ** .85)
    return np.array(P), np.array(R)
def at(P, t): f = t * (len(P) - 1); i = min(int(f), len(P) - 2); return P[i] + (P[i + 1] - P[i]) * (f - i), nz(P[i + 1] - P[i])
def side(r, d, ang, az): a, b = frame(d); s = a * math.cos(az) + b * math.sin(az); return nz(d * math.cos(ang) + s * math.sin(ang))
class M:
    def __init__(s): s.br = []; s.cards = []
    def tube(s, P, R, k, lv, bk): s.br.append((P, R, k, lv, bk))
    def card(s, p, d, w, h, cell, n=None, off=0.): s.cards.append((np.array(p, float), nz(np.array(d, float)), w, h, cell, n, off))
def chinor(r, H=17., W=1.):
    m = M(); P, R = branch(r, np.zeros(3), UP + r.normal(0, .04, 3), 4.6, .52, .40, 6, .03); m.tube(P, R, 10, 0, 'chinor'); top = P[-1]; k = 6; a0 = r.uniform(0, 6.28)
    for i in range(k):
        an = r.uniform(.5, .98) if i < k - 1 else .16; d = side(r, UP, an, a0 + i * 6.283 / (k - 1) + r.normal(0, .2)); L = r.uniform(7., 9.2) * W * H / 17; Q, S = branch(r, top - UP * r.uniform(0, 1.3), d, L, .27, .07, 8, .085, up=.5); m.tube(Q, S, 7, 1, 'chinor')
        for j in range(9):
            t = .24 + .74 * j / 9 + r.uniform(0, .05); p, dd = at(Q, min(t, 1)); d2 = side(r, dd, r.uniform(.6, 1.15), j * 2.4 + r.uniform(0, .8)); L2 = (1.12 - .55 * t) * r.uniform(2.9, 4.3) * W; Q2, S2 = branch(r, p, d2, L2, .095, .025, 5, .12, up=.35); m.tube(Q2, S2, 4, 2, 'chinor')
            for q in range(15): t2 = r.uniform(.25, 1.0); p2, d3 = at(Q2, t2); m.card(p2 + r.normal(0, .16, 3), side(r, d3, r.uniform(.2, 1.3), r.uniform(0, 6.28)) + UP * .15, *(np.array([1.30, 1.42]) * r.uniform(.85, 1.2)), 'chinor')
    return m, dict(c=(0, H * .60, 0), e=(7.4 * W, H * .42, 7.4 * W))
def terak(r, H=21.):
    m = M(); P, R = branch(r, np.zeros(3), UP, H * .97, .27, .03, 14, .012); m.tube(P, R, 8, 0, 'terak'); n = 66
    for i in range(n):
        t = .085 + .87 * (i / n) ** .95; p, d = at(P, t); L = (4.0 * (1 - t) ** .55 + .7) * r.uniform(.8, 1.12) * H / 21; dd = side(r, UP, r.uniform(.30, .46), i * 2.4 + r.uniform(0, .5)); Q, S = branch(r, p, dd, L, .055 * (1.1 - t), .012, 4, .05, up=.9); m.tube(Q, S, 4, 2, 'terak')
        for q in range(13): t2 = r.uniform(.12, 1.); p2, d3 = at(Q, t2); m.card(p2 + r.normal(0, .08, 3), side(r, d3, r.uniform(.2, .95), r.uniform(0, 6.28)), *(np.array([.80, .92]) * r.uniform(.8, 1.2)), 'terak')
    return m, dict(c=(0, H * .52, 0), e=(1.75, H * .5, 1.75))
def orik(r, H=5.6, cell='gul'):
    m = M(); P, R = branch(r, np.zeros(3), UP + r.normal(0, .08, 3), 1.25, .15, .125, 4, .05); m.tube(P, R, 8, 0, 'orik'); a0 = r.uniform(0, 6)
    for i in range(6):
        d = side(r, UP, r.uniform(.5, 1.0) if i < 5 else .1, a0 + i * 1.256 + r.normal(0, .2)); Q, S = branch(r, P[-1] - UP * r.uniform(0, .3), d, r.uniform(2.3, 3.0) * H / 5.6, .085, .022, 7, .13, up=.45); m.tube(Q, S, 5, 1, 'orik')
        for j in range(8):
            t = .22 + .76 * j / 8; p, dd = at(Q, t); Q2, S2 = branch(r, p, side(r, dd, r.uniform(.6, 1.1), j * 2.4 + r.uniform(0, 1)), r.uniform(.9, 1.5) * (1.2 - .5 * t), .026, .008, 4, .12, up=.25); m.tube(Q2, S2, 3, 2, 'orik')
            for q in range(12): p2, d3 = at(Q2, r.uniform(.12, 1.)); m.card(p2 + r.normal(0, .05, 3), side(r, d3, r.uniform(.1, 1.2), r.uniform(0, 6.28)), *(np.array([.62, .70]) * r.uniform(.8, 1.2)), cell)
    return m, dict(c=(0, H * .60, 0), e=(2.9, H * .42, 2.9))
def tol(r, H=9.5):
    m = M(); P, R = branch(r, np.zeros(3), UP + r.normal(0, .1, 3), 3.0, .36, .28, 5, .06); m.tube(P, R, 9, 0, 'tol'); a0 = r.uniform(0, 6)
    for i in range(7):
        d = side(r, UP, r.uniform(.4, .85) if i < 6 else .1, a0 + i * 1.05 + r.normal(0, .2)); Q, S = branch(r, P[-1] - UP * r.uniform(0, .5), d, r.uniform(4.2, 5.6), .16, .035, 8, .09, up=.1, force=(0, -.35, 0)); m.tube(Q, S, 6, 1, 'tol')
        for j in range(11):
            t = .3 + .7 * j / 11; p, dd = at(Q, t); Q2, S2 = branch(r, p, side(r, dd, r.uniform(.5, 1.1), j * 2.4), r.uniform(1.1, 2.0), .03, .01, 4, .08, force=(0, -1.0, 0)); m.tube(Q2, S2, 3, 2, 'tol')
            for q in range(9): p2, d3 = at(Q2, r.uniform(.1, 1)); m.card(p2, np.array([r.normal(0, .16), -1, r.normal(0, .16)]), .85 * r.uniform(.8, 1.2), 2.0 * r.uniform(.7, 1.25), 'tol')
    return m, dict(c=(0, H * .58, 0), e=(5.4, H * .45, 5.4))
def qaragay(r, H=22., W=1.):
    m = M(); P, R = branch(r, np.zeros(3), UP, H, .30, .02, 14, .008); m.tube(P, R, 8, 0, 'qaragay'); y = 1.3; k = 0
    while y < H * .985:
        t = y / H; L = (3.7 * (1 - t) ** .82 + .28) * W * H / 22; nb = 6 if t < .8 else 5
        for i in range(nb):
            az = k * .55 + i * 6.283 / nb + r.normal(0, .12); d = np.array([math.cos(az), -.30 + .55 * t, math.sin(az)]); l = L * r.uniform(.78, 1.12); Q, S = branch(r, np.array([0, y + r.uniform(-.18, .18), 0]), d, l, .04 * (1.1 - t), .008, 3, .02, up=.28); 
            if l > 1.2: m.tube(Q, S, 3, 2, 'qaragay')
            nc = 3 if l > 2.2 else 2 if l > 1 else 1
            for q in range(nc):
                p2, d3 = at(Q, .10 + .62 * q / nc); w = min(1.75, l * .85) * (1 - .16 * q); hh = min(2.1, l * (1 - .55 * q / nc)) * 1.05; sidev = np.cross(d3, UP); n = nz(np.cross(sidev, d3) + sidev * r.normal(0, .35)); m.card(p2, d3 + r.normal(0, .10, 3), w, hh, 'qaragay', n)
        y += .62 * (1 - .45 * t); k += 1
    m.card((0, H * .955, 0), UP, .7, 1.3, 'qaragay'); return m, dict(c=(0, H * .42, 0), e=(3.4 * W, H * .55, 3.4 * W), cone=1)
def archa(r, H=5.2):
    m = M(); st = 3
    for i in range(st):
        d = side(r, UP, r.uniform(.08, .35), i * 2.1); P, R = branch(r, np.array([r.normal(0, .12), 0, r.normal(0, .12)]), d, H * r.uniform(.72, .9), .12, .03, 7, .07, up=.3); m.tube(P, R, 6, 0, 'archa')
        for j in range(20):
            t = .10 + .88 * j / 20; p, dd = at(P, t); L = (1.55 * (1 - t) ** .7 + .25) * r.uniform(.8, 1.2); Q, S = branch(r, p, side(r, UP, r.uniform(.6, 1.15), j * 2.4 + i), L, .035, .01, 3, .1, up=.5); m.tube(Q, S, 3, 2, 'archa')
            for q in range(7): p2, d3 = at(Q, r.uniform(.2, 1)); m.card(p2 + r.normal(0, .06, 3), side(r, nz(d3 + UP * .8), r.uniform(.05, .6), r.uniform(0, 6.28)), *(np.array([.95, 1.05]) * r.uniform(.75, 1.15)), 'archa')
    return m, dict(c=(0, H * .48, 0), e=(2.0, H * .5, 2.0))
def saksovul(r, H=2.8):
    m = M()
    for i in range(5):
        d = side(r, UP, r.uniform(.35, .95), i * 1.26 + r.normal(0, .3)); P, R = branch(r, np.zeros(3), d, H * r.uniform(.65, .95), .085, .02, 8, .20, up=.55); m.tube(P, R, 5, 0, 'saksovul')
        for j in range(7):
            t = .3 + .68 * j / 7; p, dd = at(P, t); Q, S = branch(r, p, side(r, dd, r.uniform(.5, 1.1), j * 2.4), r.uniform(.4, .8), .022, .007, 4, .2, up=.4); m.tube(Q, S, 3, 2, 'saksovul')
            for q in range(5): p2, d3 = at(Q, r.uniform(.1, 1)); m.card(p2, side(r, nz(d3 + UP * .5), r.uniform(.1, .8), r.uniform(0, 6.28)), *(np.array([1.0, .95]) * r.uniform(.8, 1.2)), 'saksovul')
    return m, dict(c=(0, H * .55, 0), e=(1.9, H * .5, 1.9))
def buta(r, cell='orik', n=34, H=1.25, w=.95):
    m = M()
    for i in range(n): az = i * 2.4 + r.uniform(0, .5); el = r.uniform(.05, 1.05); d = np.array([math.cos(az) * math.sin(el), math.cos(el), math.sin(az) * math.sin(el)]); m.card(np.array([math.cos(az), 0, math.sin(az)]) * r.uniform(0, .22) * H + UP * -.06, d, w * r.uniform(.75, 1.15), H * r.uniform(.75, 1.12), cell)
    return m, dict(c=(0, H * .35, 0), e=(H * .9, H * .7, H * .9))
def qamish(r):
    m = M()
    for i in range(9): a = i * 2.4; m.card(np.array([math.cos(a), 0, math.sin(a)]) * r.uniform(.1, .8) - UP * .05, UP + r.normal(0, .07, 3), 1.5 * r.uniform(.8, 1.2), 2.3 * r.uniform(.75, 1.15), 'qamish', np.array([math.cos(a * 1.7), .3, math.sin(a * 1.7)]))
    return m, dict(c=(0, 1, 0), e=(1.4, 1.4, 1.4))
def ico(n):
    t = (1 + 5 ** .5) / 2; V = [nz(np.array(v, float)) for v in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]; F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        C = {}; G = []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in C: C[k] = len(V); V.append(nz(V[a] + V[b]))
            return C[k]
        for a, b, c in F: x, y, z = mid(a, b), mid(b, c), mid(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    return np.array(V), np.array(F)
def rock(seed, sq):
    r = np.random.default_rng(seed); pl = [(nz(r.normal(0, 1, 3) * np.array([1, .8, 1])), r.uniform(.52, .95)) for _ in range(17)]; ph = r.uniform(0, 6, 9); L = []
    for lv in (3, 1):
        V, F = ico(lv); q = V.copy(); d = np.ones(len(V)) * 1.25
        for n, o in pl: c = V @ n; d = np.where(c > .05, np.minimum(d, o / np.maximum(c, .05)), d)
        d += .035 * np.sin(V[:, 0] * 9 + ph[0]) * np.sin(V[:, 1] * 11 + ph[1]) * np.sin(V[:, 2] * 8 + ph[2]) + .018 * np.sin(V[:, 0] * 23 + ph[3]) * np.sin(V[:, 2] * 21 + ph[4]); q = V * d[:, None] * np.array(sq); q[:, 1] += sq[1] * .35; nn = np.zeros_like(q); fn = np.cross(q[F[:, 1]] - q[F[:, 0]], q[F[:, 2]] - q[F[:, 0]]); [np.add.at(nn, F[:, i], fn) for i in range(3)]; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
        a = np.clip(.45 + q[:, 1] / sq[1] * .5, .35, 1); L.append((q, np.stack([q[:, 0] + q[:, 1] * .3, q[:, 2] + q[:, 1] * .7], 1) / 1.6 % 1e9 + 3, nn, a, np.zeros((len(q), 3)), np.full(len(q), 16), F.ravel()))
    return L, float(max(sq) * 1.3), float(sq[1] * 1.6)
def mesh(m, inf, lod, r):
    P, UV, N, A, E, K, I = [], [], [], [], [], [], []; n0 = 0; c = np.array(inf['c'], float); e = np.array(inf['e'], float)
    for (Q, R, k, lv, bk) in m.br:
        if lod and (lv > 1 or R[0] < .03): continue
        if lod: k = max(3, k // 2 + (1 if lv == 0 else 0)); st = 2 if len(Q) > 5 else 1; idx = sorted(set(list(range(0, len(Q), st)) + [len(Q) - 1])); Q, R = Q[idx], R[idx]
        a = None; L = 0; rows = len(Q); ur = max(1, round(R[0] * 6.283 / .55)) if lv == 0 else 1
        for i in range(rows):
            d = nz(Q[min(i + 1, rows - 1)] - Q[max(i - 1, 0)]); a = nz((frame(d)[0] if a is None else a) - d * np.dot(frame(d)[0] if a is None else a, d)); b = np.cross(d, a); L += np.linalg.norm(Q[i] - Q[i - 1]) if i else 0; fl = 1 + (.55 * math.exp(-Q[i][1] * 2.2) if lv == 0 else 0)
            for j in range(k + 1): t = j / k * 6.2832; nn = a * math.cos(t) + b * math.sin(t); rr = R[i] * fl * (1 + (.10 * math.sin(t * 5 + 1) * math.exp(-Q[i][1] * 1.5) if lv == 0 else 0)); P.append(Q[i] + nn * rr); UV.append((j / k * ur, L / (.55 * 2) % 7.)); N.append(nn); A.append(.6 if lv else .85); E.append((0, 0, 0)); K.append(BARK[bk])
        for i in range(rows - 1):
            for j in range(k): x = n0 + i * (k + 1) + j; I += [x, x + 1, x + k + 1, x + 1, x + k + 2, x + k + 1]
        n0 += rows * (k + 1)
    cs = m.cards
    if lod: f = .34 if len(cs) > 200 else .5; pick = r.permutation(len(cs))[:int(len(cs) * f)]; cs = [cs[i] for i in pick]; sc = 1.62 if f < .4 else 1.35
    else: sc = 1
    for (p, d, w, h, cell, n, off) in cs:
        w, h = w * sc, h * sc; ctr = p + d * h * .5; out = (ctr - c) / e
        if inf.get('cone'): out = np.array([ctr[0] / max(.5, e[0] * (1 - ctr[1] / (c[1] * 2.4))), .35, ctr[2] / max(.5, e[2] * (1 - ctr[1] / (c[1] * 2.4)))])
        ro = np.linalg.norm(out); o = nz(out * e if not inf.get('cone') else out)
        if n is None: n = nz(np.cross(d, nz(np.cross(o + r.normal(0, .55, 3), d)))); 
        if np.dot(n, o) < 0: n = -n
        s = nz(np.cross(d, n)); ao = np.clip(.30 + .78 * min(ro, 1.05) ** 2 , .3, 1.) * (.80 + .20 * np.clip((ctr[1] - c[1]) / e[1] * .5 + .5, 0, 1)); cl = CELL[cell]; ph = r.uniform(0, 1); cu, cv = cl % 5, cl // 5; fl = r.uniform() < .5
        for (u, v) in ((0, 0), (1, 0), (1, 1), (0, 1)):
            q = p + s * (u - .5) * w + d * v * h; q = q - n * (abs(u - .5) * 2) ** 2 * w * .13 - n * v * v * h * .06; P.append(q); UV.append(((cu + .006 + .988 * (1 - u if fl else u)) / 5, (cv + .004 + .992 * (1 - v)) / 2)); q2 = (q - c) / e if not inf.get('cone') else out; sn = nz(q2 * (1 if inf.get('cone') else e) + 1e-6); N.append(nz(sn * .72 + n * .38 + UP * .10)); A.append(ao * (.86 + .14 * v)); E.append((.25 + .75 * v, ph, 1)); K.append(32 + cl)
        I += [n0, n0 + 1, n0 + 2, n0, n0 + 2, n0 + 3]; n0 += 4
    return tuple(np.array(v, float) for v in (P, UV, N, A, E, K)) + (np.array(I),)
JOBS = [('chinorA', chinor, 3, {}), ('chinorB', chinor, 9, dict(H=14., W=.85)), ('terakA', terak, 4, {}), ('terakB', terak, 21, dict(H=16.)), ('gulA', orik, 5, {}), ('gulB', orik, 15, dict(H=4.6)), ('tol', tol, 6, {}), ('qaragayA', qaragay, 7, {}), ('qaragayB', qaragay, 17, dict(H=15., W=1.08)), ('archaA', archa, 8, {}), ('archaB', archa, 18, dict(H=3.6)), ('saksovul', saksovul, 10, {}), ('buta', buta, 11, {}), ('yulgun', buta, 12, dict(cell='yulgun', n=30, H=2.1, w=1.7)), ('qamish', qamish, 13, {})]
def job(j):
    nm, f, s, kw = j; r = np.random.default_rng(s); m, inf = f(r, **kw); return nm, [mesh(m, inf, l, np.random.default_rng(s + 50 + l)) for l in (0, 1)]
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(job, JOBS))
    for i, (s, q) in enumerate(((1, (1., .72, .85)), (2, (1.25, .55, .95)), (5, (.8, .95, .75)))): L, _, _ = rock(s, q); res.append((f'tosh{"ABC"[i]}', L))
    arr = dict(p=[], u=[], n=[], e=[], i=[]); meta = []; vo = io = 0
    for nm, lods in res:
        P0 = lods[0][0]; ex_ = float(np.abs(np.concatenate([l[0] for l in lods])).max()) * 1.002; h = float(P0[:, 1].max()); rad = float(np.hypot(P0[:, 0], P0[:, 2]).max()); md = dict(n=nm, s=round(ex_, 4), h=round(h, 3), r=round(rad, 3), l=[])
        for (P, UV, N, A, E, K, I) in lods:
            arr['p'].append(np.column_stack([np.round(P / ex_ * 32767), K]).astype(np.int16).ravel()); arr['u'].append(np.round(np.clip(UV, 0, 7.999) / 8 * 65535).astype(np.uint16).ravel()); arr['n'].append(np.round(np.column_stack([N, A]) * 127).clip(-127, 127).astype(np.int8).ravel()); arr['e'].append(np.round(np.column_stack([E, np.zeros(len(E))]) * 255).astype(np.uint8).ravel()); arr['i'].append(I.astype(np.uint16)); md['l'].append([vo, len(P), io, len(I)]); vo += len(P); io += len(I)
        meta.append(md); print(nm, [(l[1], l[3] // 3) for l in md['l']], round(h, 1), round(rad, 1))
    out = sys.argv[1]; pack(out + '/veg.png', {k: np.concatenate(v) for k, v in arr.items()}, dict(models=meta)); import os; print(os.path.getsize(out + '/veg.png') / 1e6, 'MB')
