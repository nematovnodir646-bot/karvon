# sakkiz yangi mashina: o'lchamga keltirish (norm8) va material tasnifi (TASNIF8). Materiallar raqam bilan: ex_<mashina>.npz dagi tartib
from sinf import *
G_ = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0.]])
def norm8(car, kesh=True, xom=False): # xom: Ghost uchun ko'zgusiz (g'ildirak belgilari to'g'ri turadi)
    import os
    if kesh and os.path.exists(D + f'nm_{car}.npz'): d = np.load(D + f'nm_{car}.npz'); s = Soup(d['P'], d['N'], np.zeros((len(d['P']), 0)), d['M'], d['O'], d['mats'], d['objs']); s = f2kes(s) if car == 'f2' else lafag(s) if car == 'laf' else s; return s if car != 'ghost' or xom else gpan(kozgu(s))
    s = load(car)
    if car == 'mistral': s.lin(G_, (.118, 0, 0))
    if car == 'amg': s.lin(100 * G_, (-.075, 0, 0))
    if car == 'ghost': s.lin(1.02 * G_, (.20425 * 1.02, .0427 * 1.02, 0))
    if car == 'f2': s.lin(.5641 * np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]), (.1764, .006, 0))
    if car == 'laf': s.lin(np.diag([1.0135, 1, 1]) @ np.array([[-.42, 0, 0], [0, 0, .385], [0, .375, 0.]]), (.21375, -.4516, -1.037))
    if car == 'mie': s.lin(.001112 * np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]), (2.46265, .3466, 0))
    if car == 'genesis': s.lin(.98 * G_, (.00525 * .98, .1215 * .98, 0))
    if car == 'brabus': s.lin(1.03 * G_, (-.0695 * 1.03, -.0778 * 1.03, 0))
    n0 = np.linalg.norm(s.N, axis=2).min(1) < .5 # normali yo'q uchburchaklarga yuza normali
    if n0.any(): g = np.cross(s.P[n0, 1] - s.P[n0, 0], s.P[n0, 2] - s.P[n0, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); s.N[n0] = np.repeat(g[:, None], 3, 1)
    return s if car != 'ghost' or xom or not kesh else gpan(kozgu(s))
def f2kes(s): # old va orqa qo'zg'almas richaglar kesiladi (osma o'zimizniki), kuzovdagi teshiklari yopiladi
    from collections import defaultdict; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    p = s.P.mean(1); az = np.abs(s.P[:, :, 2]).max(1); am = np.abs(p[:, 2]); O = (s.O == 0) & (s.M == 3); q = np.round(s.P.reshape(-1, 3) / 2e-5).astype(np.int64); _, u = np.unique(q, axis=0, return_inverse=True); u = u.ravel().reshape(-1, 3); V = np.zeros((u.max() + 1, 3)); V[u.ravel()] = s.P.reshape(-1, 3)
    k1 = O & (p[:, 0] > -1.78) & (p[:, 0] < -1.0) & (p[:, 1] > .17) & (p[:, 1] < .60) & (az > .485); w = O & (p[:, 0] > 1.2) & (p[:, 0] < 1.85) & (am > .16) & (am < .70); j = np.flatnonzero(w); J = u[j]; n = u.max() + 1; _, l = connected_components(coo_matrix((np.ones(len(J) * 2), (np.r_[J[:, 0], J[:, 1]], np.r_[J[:, 1], J[:, 2]])), shape=(n, n)), False); l = l[J[:, 0]]; k2 = np.zeros(len(p), bool)
    for c in np.unique(l):
        i = j[l == c]; Q = s.P[i].reshape(-1, 3)
        if np.abs(Q[:, 2]).max() > .55 and Q[:, 1].min() > .3: k2[i] = True
    k2 |= w & (p[:, 1] > .31) & (p[:, 1] < .60) & (am > .17); e = lambda I: np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); T, M_ = [], []; k = k1 | k2
    for kk, mt in ((k1, (3,)), (k2, (0, 3, 4))):
        b = {(min(x), max(x)) for x in e(u[~k & (s.O == 0) & np.isin(s.M, mt)]).tolist()}; B = {tuple(sorted(x)) for x in e(u[kk]).tolist()} & b; nb = defaultdict(list); [(nb[x].append(y), nb[y].append(x)) for x, y in B]; seen = set()
        for v in list(nb):
            if v in seen: continue
            L = [v]; seen.add(v)
            while True:
                w = [x for x in nb[L[-1]] if x not in seen]
                if not w: break
                L.append(w[0]); seen.add(w[0])
            if len(L) > 5: P = V[L]; c = P.mean(0); T += [[c, P[i], P[(i + 1) % len(L)]] for i in range(len(L))]; M_ += [mt[0]] * len(L)
    T = np.array(T, 'f4'); g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); f = (g[:, 2] * np.sign(T[:, 0, 2])) < 0; T[f] = T[f][:, ::-1]; g[f] *= -1; n = len(T); s = s.sel(~k); print('f2: richaglar', int(k1.sum()), int(k2.sum()), 'yopildi', n); return Soup(np.concatenate([s.P, T]), np.concatenate([s.N, np.repeat(g[:, None], 3, 1).astype('f4')]), np.zeros((len(s.P) + n, 0)), np.r_[s.M, np.array(M_, int)], np.r_[s.O, np.zeros(n, int)], s.mats, s.objs)
def lafag(s): # LaFerrari: kapot, tom va eshik ramkasi faylda teskari o'ralgan
    k = (s.O == 22) | np.isin(s.O, (9, 20)) & (s.M == 9); s.P[k] = s.P[k][:, ::-1]; s.N[k] = -s.N[k][:, ::-1]; return s
def gpan(s): # Ghost pastki panjarasi: mayda to'siqchalar o'rniga silliq yuza (naqshi shaderda)
    k = (s.M == 24) & (s.O == 41); T = []
    for sg, u0, u1, a, b, c, e in ((0, -.385, .385, 2.4725, .014, -.22, .2087), (1, .390, .835, 2.3701, .3059, -.6499, .145), (-1, .390, .835, 2.3701, .3059, -.6499, .145)):
        U = np.linspace(u0, u1, 25); Y = np.linspace(.275, .440, 5); u, y = np.meshgrid(U, Y); w = np.abs(u); x = a + b * w + c * w * w + e * (y - .35) - .006; P = np.stack([x, y, u * (sg or 1)], -1); q = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3); q = q if sg >= 0 else q[:, ::-1]; T += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    T = np.concatenate(T).astype('f4'); g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); f = g[:, 0] < 0; T[f] = T[f][:, ::-1]; g[f] *= -1; g /= np.linalg.norm(g, axis=1, keepdims=True); n = len(T); s = s.sel(~k); return Soup(np.concatenate([s.P, T]), np.concatenate([s.N, np.repeat(g[:, None], 3, 1).astype('f4')]), np.zeros((len(s.P) + n, 0)), np.r_[s.M, np.full(n, 24)], np.r_[s.O, np.full(n, 41)], s.mats, s.objs)
def kozgu(s): # Ghost faylda rul o'ngda: z bo'yicha ko'zgu, yozuv va belgilar o'z joyida qayta teskari qilinadi
    s.lin(np.diag([1, 1, -1.])); return s
class Cl8(Cls): # raqamli tanlash: M(34) material, O(5) obyekt
    def M(c, *i): return np.isin(c.s.M, i)
    def O(c, *i): return np.isin(c.s.O, i)
    def rest(c, cls, g=0): c.put(c.c < 0, cls, g)
def mistral(s):
    c = Cl8(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(M(2, 3, 41, 46, 48, 49, 50, 51, 52, 53, 54), 'VO', 9); P(M(28, 43, 17, 10, 21, 22, 24, 5), 'VO', 9)
    c.grid(M(47) & B(x=(0, 9)), 'HX', .0165); c.grid(M(47) & B(x=(-1.3, 0), az=(.55, 1.2)), 'HX', .0165, -2); c.grid(M(47), 'HX', .0165)
    P(M(27) & B(x=(1.35, 9)), "LC", 1); P(M(27) & B(x=(-9, -1.4)), 'LR', 1); P(M(27), 'GL', 1); P(M(39, 45), 'LR', 1); P(M(55), 'MB', 5); P(O(101), 'CF', 3); P(O(90, 84, 95), 'AL', 3)
    rul = B(x=(.45, .69), y=(.56, .92), z=(-.60, -.18)) & (O(*range(51, 61)) | M(29)); P(rul & M(8), 'LA', 4); P(rul & M(6), 'CM', 4); P(rul & M(18), 'CR', 4); P(rul & M(25), 'BT', 4); P(rul & M(20), 'IP', 4); P(rul & M(13, 12), 'LE', 4); P(rul, 'IM', 4)
    P(O(48) | M(23) & B(x=(-.40, 0), y=(.2, .95), z=(.50, .74)), "SB", 2); P(M(6), 'CM', 2); P(M(7), 'AA', 2); P(M(8), 'LA', 2); P(M(13), 'LE', 2); P(M(12), 'LA', 2); P(M(33) & B(x=(-1, 9)), 'LA', 2); P(M(11), 'AA', 2); P(M(16), 'ST', 2); P(M(9, 29) & B(x=(-1, 9)), 'IM', 2); P(M(26), 'IM', 2); P(M(15), 'GB', 2); P(M(19), 'GB', 2)
    P(M(20) & B(x=(.25, 1.1), y=(.42, .95), z=(-.075, .075)), 'IM', 2); P(M(20), 'IP', 2); P(M(23) & B(x=(.52, .66), y=(.94, 1.03), z=(-.14, .14)), 'GB', 2); P(M(37) & B(z=(-.2, .2)), 'MI', 2)
    P(M(34), 'PA'); P(M(4), 'PB'); P(M(23), 'GB'); P(M(1, 14), 'VO'); P(M(0), 'B1'); P(M(18), 'CR'); P(M(30, 31), 'HX'); P(M(32, 33), 'MB'); P(M(35, 36), 'HL'); P(M(38), 'TL'); P(M(44), 'DR'); P(M(40), 'EO'); P(M(37), 'MI'); P(M(42), 'MB'); c.rest('MB'); return c
def amg(s):
    c = Cl8(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(M(0, 1, 2, 8, 22, 23, 29, 30, 31, 35, 37, 42, 43, 44, 45, *range(53, 63), 65, 67, 70, 74, 75, 76, 77) | O(106), 'VO', 9)
    P(M(12), 'GL', 1); P(M(16), 'LC', 1); P(M(11), 'LR', 1); P(M(9), 'GB'); P(O(38, 39), 'HL'); P(O(36, 37), 'DR'); P(O(34, 35), 'BL'); P(M(10), 'TL'); P(M(19), 'LB')
    P(M(20, 69) & B(x=(-9, -1.9), y=(1., 9)), 'CF', 3); P(M(15), 'AL', 3); P(O(*range(121, 127)), 'MB', 5)
    P(M(3, 4, 68), 'PA'); P(M(20), 'CF'); P(M(14, 21, 24), 'CR'); P(M(6), 'HX'); P(M(7) & B(x=(.55, .95)), 'HX'); P(M(7) & B(x=(2.05, 9), y=(.6, .66)), 'AL'); P(M(7) & B(y=(.36, .74), az=(.5, .66)) & (B(x=(1.2, 1.4)) | B(x=(-1.4, -1.2))), 'VO')
    P(M(25, 26), 'VO'); P(M(28), 'CM'); P(M(13), 'EX'); P(M(71), 'EI'); P(M(72), 'CM'); P(O(129, 137), 'MI'); P(M(66), 'S1')
    P(M(47), 'CF', 4); P(M(49), 'AA', 4); P(M(50), 'BT', 4); P(M(48), 'GB', 4); P(M(51), 'CR', 4)
    P(M(34, 64), 'IP', 2); P(M(33), 'IM', 2); P(M(38, 32), 'AA', 2); P(M(39), 'CF', 2); P(M(36), 'BT', 2); P(M(41), 'GB', 2); P(M(40, 63), 'SB', 2); P(M(52), 'IM', 2); P(M(46), 'MI', 2); c.rest('MB'); return c
def f2(s):
    c = Cl8(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(~O(0) | M(9, 10, 11, 12, 13), 'VO', 9)
    P(M(2), 'CM', 2); P(M(0), 'PA'); P(M(4), 'PB'); P(M(3), 'CF'); P(M(5), 'EX'); P(M(6), 'MI'); P(M(7), 'TL'); P(M(8), 'LR', 1); P(M(1), 'VO'); c.rest('MB'); return c
def laf(s):
    c = Cl8(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(M(0, 1, 2, 12) | O(*range(0, 4)) & ~M(3, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17), 'VO', 9)
    P(M(10), 'GL', 1); P(M(13), 'LC', 1); P(M(15), 'HX'); P(M(17), 'HX'); P(M(8), 'PA'); P(M(9) & O(20), 'PB'); P(M(9), 'CF'); P(M(11), 'MI'); P(M(16), 'VO'); P(M(14), 'EX'); P(M(6), 'TL'); P(M(7), 'BL'); P(M(3), 'VO'); P(M(4), 'LB'); P(M(5), 'HL'); c.rest('MB'); return c
def ghost(s):
    c = Cl8(s); M, O, P, B = c.M, c.O, c.put, c.box; E = O(54, 56, 58, 60)
    P(O(0, 1, 2, 3, *range(78, 89)) | O(5, *range(8, 37)) & ~O(30, 33) | M(20, 32, 35, 45, 50, 51, 53) & ~O(67) | M(58, 59, 60, 62) | M(37) & (B(x=(-9, -1.9)) | B(x=(1, 9))) | M(56, 36), 'VO', 9)
    rul = O(67, 89); P(rul & M(29), 'LE', 4); P(rul & M(53, 54), 'IM', 4); P(rul & M(0, 1), 'CR', 4); P(rul, 'GB', 4)
    P(M(52), 'GL', 1); P(M(21) & O(55, 57, 59, 61, 63, 64, 65, 66), 'GL', 1); P(M(21) & O(47, 48, 41), 'LC', 1); P(M(21) & O(49, 50), 'LR', 1); P(M(43), 'LR', 1); P(M(21) & O(43, 51), 'GB', 2)
    P(M(42), 'TL'); P(M(63), 'BL'); P(M(38), 'LB'); P(M(39), 'DR'); P(M(41), 'HL'); P(M(25, 22, 57, 23, 26), 'DR'); P(M(40), 'DR'); P(M(18), 'CR'); P(M(55) & B(y=(1.24, 9), z=(-.3, .3)), 'MI', 2); P(M(55), 'MI')
    P(O(71), 'MB', 5); P(M(10) & O(37, 38, 39, 42), 'EX'); P(M(24) & O(41), 'HX'); P(M(17), 'PA'); P(M(19), 'PB'); P(M(16), 'CR'); P(M(48), 'GB')
    P(M(29), 'LE', 2); P(M(28), 'KU', 2); P(M(30, 44), 'LA', 2); P(M(34), 'AA', 2); P(M(61), 'LE', 2); P(M(46), 'ST', 2); P(M(47), 'SB', 2); P(M(27), 'IP', 2); P(M(31, 33), 'GB', 2); P(M(49), 'IP', 2); P(M(37), 'AA', 2)
    for q, a, b, n in c.bol(M(10) & E): # eshik: tashqi xrom, ichki metall, qolgani rezina
        z0 = min(abs(a[2]), abs(b[2])); z1 = max(abs(a[2]), abs(b[2])); c.qoy(q, *(('CR',) if z0 > .795 and n > 40 and b[0] - a[0] > .1 or n > 1000 and a[1] > 1 else ('IM', 2) if z1 < .775 and b[1] < 1.06 else ('MB',)))
    P(M(10) & O(43, 51, 73, 74), 'IM', 2); P(M(10) & O(66), 'MB'); P(M(10) & O(77) & B(x=(-1.6, 1.2), y=(1.38, 1.6), az=(0, .5)), 'IP', 2); P(M(10) & O(77) & B(x=(-1.9, 1.2), y=(.2, .5), az=(0, .77)), 'IM', 2)
    for q, a, b, n in c.bol(M(10) & O(77)): z0 = min(abs(a[2]), abs(b[2])) if a[2] * b[2] > 0 else 0; c.qoy(q, *(('CR',) if a[1] > 1 and z0 > .6 and n > 300 else ('AL',) if b[1] < .4 and z0 > .7 else ('MB',)))
    P(M(24), 'GB'); P(M(10), 'CR'); P(M(11), 'MB'); c.rest('MB'); return c
def brabus(s):
    c = Cl8(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(O(37, 40, 69, 42, 47, 73, 75, *range(98, 217), 217, 219, 235, 237, 242, 243, 251, 253, 254, 262, *range(264, 276)) | M(53, 78, 79, 81, 82, 83, 84, 85, 86, 104, 127, 128, 129, *range(133, 145), 28, 30, 20, 10, 2), 'VO', 9)
    r = O(83); P(r & M(21, 18), 'LE', 4); P(r & M(22), 'IP', 4); P(r & M(26), 'CF', 4); P(r & M(25), 'IM', 4); P(r, 'BT', 4)
    P(M(130, 131, 105), 'GL', 1); P(M(63) & O(252), 'GL', 1); P(M(63) & (O(238, 240) | B(x=(-9, -1.9))), 'LR', 1); P(M(63, 69), 'LC', 1)
    P(M(113), 'MB', 5); P(O(89), 'CF', 3); P(M(120, 110, 44) & B(az=(.0, 9)) & ~O(88), 'MG'); P(M(106), 'PA'); P(M(111, 109, 16), 'CF'); P(M(87), 'VO'); P(M(122), 'RG'); P(M(121), 'DR'); P(M(66), 'DR'); P(M(68), 'HL'); P(M(60, 62, 65, 67), 'LB'); P(M(59, 61, 64, 125, 119), 'EO'); P(M(102, 103), 'TL'); P(M(101, 100), 'DR'); P(M(124), 'BL'); P(M(108), 'B2')
    P(M(46) & B(y=(1.6, 9), az=(0, .5)), 'MI', 2); P(M(46), 'MI'); P(M(17), 'EX'); P(M(14, 15) & O(81, 82), 'MB'); P(M(75), 'S1'); P(O(220), 'CR'); P(M(154) & B(z=(-.12, .12)), 'GB'); P(M(154, 115, 117, 116), 'CR'); P(M(107), 'GB'); P(M(73, 74), 'MB'); P(M(41), 'CR'); P(M(132), 'AL'); P(M(123), 'GB'); P(M(56), 'GB'); P(M(114), 'S1')
    i = O(84, 85, 86, 87, 88, 221, 222, 223, 224, 236, 250, 276)
    P(i & M(27), 'LE', 2); P(i & M(18, 42), 'LA', 2); P(i & M(26, 33, 40), 'CF', 2); P(i & M(25, 80), 'IM', 2); P(i & M(29, 57), 'AA', 2); P(i & M(63), 'GB', 2); P(i & M(47, 50, 51, 48), 'GB', 2); P(i & M(35, 32, 34), 'IL', 2); P(i & M(36, 38), 'IM', 2); P(i & M(52, 54), 'SB', 2); P(i & M(76), 'ST', 2); P(i & M(75, 49), 'S1', 2); P(i & M(39), 'IM', 2); P(i & M(45, 77), 'GB', 2); P(i & M(44), 'MG', 2); P(i & M(31), 'IP', 2); P(i, 'IP', 2)
    P(M(27), 'LE', 2); P(M(18, 42), 'LA', 2); P(M(43), 'IP', 2); c.rest('MB'); return c
def genesis(s):
    c = Cl8(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(M(3, 20, 21, 22, 23, 24, 46, 47, 49, 50, 51, 45) | O(4, 5, 105, 106, 107, 108, 109, 110, *range(159, 238)), 'VO', 9)
    P(M(18), 'GL', 1); P(M(15), 'LC', 1); P(M(8), 'LR', 1); P(O(0, 1, 2, 3), 'MB', 5); P(O(130, 131, 132, 133, 134, 135, 154, 155, 156, 157), 'CF', 3); P(M(2) & B(x=(-9, -2.3), y=(1.15, 9)), 'CR', 3); P(M(4) & B(x=(-9, -2.3), y=(1.0, 9)), 'B2', 3)
    P(O(550), 'AA', 4); P(O(551, 558, 556), 'IP', 4); P(O(552), 'IM', 4); P(O(553, 554, 555), 'CF', 4)
    P(M(6), 'PA'); P(M(13), 'HX'); P(M(12), 'CF'); P(M(5) & B(x=(-9, -1.9), y=(.55, .9)), 'GB'); P(M(5) & O(11, 12, 13), 'VO'); P(M(5), 'MB'); P(M(11), 'DR'); P(M(16), 'DR'); P(M(19), 'HL'); P(M(9, 10), 'TL'); P(M(7), 'BL'); P(O(*range(64, 77)), 'CR'); P(M(4), 'CR'); P(O(245), 'MB'); P(M(14), 'MB'); P(M(17) & B(az=(.6, 9)), 'MI')
    P(M(25), 'AA', 2); P(M(26), 'IP', 2); P(M(36), 'LE', 2); P(M(34), 'IP', 2); P(M(39, 44), 'IM', 2); P(M(30, 31), 'CF', 2); P(M(2), 'IM', 2); P(M(27, 1), 'SB', 2); P(M(42, 38, 28), 'S1', 2); P(M(41), 'ST', 2); P(M(29, 33), 'BT', 2); P(M(37), 'IM', 2); P(M(0, 35, 43), 'IP', 2); P(M(32, 40, 48), 'IM', 2); c.rest('MB'); return c
def mie(s):
    c = Cl8(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(O(*range(31, 63), 23) | M(75, 76, 101, 100, 87, 102, 73, 85, 66), 'VO', 9); P(M(85), 'IL', 4)
    P(O(92, 93, 97) & M(83), 'LE', 4); P(M(84), 'IM', 4); P(M(86), 'CR', 4)
    P(M(92), 'GL', 1); P(M(50), 'GB'); P(M(97), 'LC', 1); P(M(0), 'PA'); P(M(14, 55), 'CF'); P(M(15, 45, 16), 'MB'); P(M(48, 46, 47, 28, 51), 'GB'); P(M(94) & B(x=(-1, 9)), 'DR'); P(M(94), 'TL'); P(M(93), 'TL'); P(M(96, 98), 'CR'); P(M(99), 'HL'); P(M(95), 'BL'); P(M(52), 'MB'); P(M(53), 'GB'); P(M(54), 'CR'); P(M(56), 'CR'); P(M(57), 'VO'); P(M(62), 'LB')
    P(M(72), 'IM', 2); P(M(74), 'CF', 2); P(M(77, 80), 'LE', 2); P(M(78, 58), 'AA', 2); P(M(79), 'IP', 2); P(M(90), 'LA', 2); P(M(91, 88, 89), 'LE', 2); P(M(81, 82), 'IM', 2); c.rest('MB'); return c
TASNIF8 = dict(mistral=mistral, amg=amg, f2=f2, laf=laf, ghost=ghost, brabus=brabus, genesis=genesis, mie=mie)
DY8 = dict(mistral=.038, laf=.013) # kuzov balandligi (m), tasnifdan keyin qo'shiladi
W8S = dict( # g'ildirak: (x, r, z ichki, z tashqi) old/orqa
    mistral=((1.355, .3395, .725, 1.010), (-1.355, .3555, .653, 1.008)), amg=((1.315, .340, .695, 1.020), (-1.315, .3535, .685, 1.020)), ghost=((1.634, .380, .675, .940), (-1.634, .380, .650, .940)),
    f2=((1.5716, .335, .645, .950), (-1.5716, .343, .570, .950)), laf=((1.3155, .328, .730, 1.000), (-1.3155, .342, .640, .985)), mie=((1.4528, .3586, .713, .988), (-1.4528, .3679, .679, .994)),
    genesis=((1.3924, .3445, .685, .985), (-1.3924, .3445, .685, .985)), brabus=((1.4352, .412, .704, 1.004), (-1.4352, .412, .653, 1.008)))
EYE8 = dict(mistral=(-.03, 1.058, -.39), amg=(-.62, 1.0, -.405), ghost=(-.22, 1.17, -.41), f2=(.165, .800, 0), laf=(-.04, .940, -.36), mie=(-.02, 1.03, -.40), genesis=(-.48, 1.0, -.385), brabus=(-.28, 1.52, -.42))
GR8 = dict(ghost=(8.5e-5, -2.92), f2=(8.2e-5, -2.42), laf=(8.1e-5, -2.62), genesis=(8e-5, -2.65)) # uzun mashinalar: o'z o'lchov to'ri (qadam, siljish)
import os as _os; sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'mash9')) # to'qqiz yangi mashina: o'z qoidalari bilan shu jadvallarga qo'shiladi
import sinf9 as _9; TASNIF8.update(_9.TASNIF9); DY8.update(_9.DY9); W8S.update(_9.W9S); EYE8.update(_9.EYE9); GR8.update(_9.GR9); _norm8 = norm8
def norm8(car, kesh=True, xom=False): return _9.norm9(car, kesh) if car in _9.TASNIF9 else _norm8(car, kesh, xom)
