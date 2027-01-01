# Tyuning disklari: 8 xil gardish. Birlik: gardish radiusi .25, o'q z, tashqi yuz +z, labi |z| .1435; mashinaga moslash o'yinda masshtab bilan
# material uyalari: 0 asosiy rang, 1 sayqallangan lab, 2 qoramtir, 3 gaykalar, 4 markaz qopqog'i
import sys, time, numpy as np
sys.path[:0] = ['tools', 'tools/mash', 'tools/tyun']
from asbob import *
NOM = ['beshlik', 'oltilik', 'onlik', 'tor', 'turbo', 'chuqur', 'girih', 'suzani']; TPI = 2 * np.pi
def aylan(rows, seg, yuq=None): # aylanma ochiq yuza; yuq=(i, nr, nz): i-qatordagi normal shu tomonga qaraydi
    p = A(rows, 'f8'); t = np.linspace(0, TPI, seg + 1); S = np.stack([p[:, None, 0] * np.cos(t), p[:, None, 0] * np.sin(t), np.repeat(p[:, None, 1], seg + 1, 1)], -1); a, b, c, d = S[:-1, :-1], S[1:, :-1], S[1:, 1:], S[:-1, 1:]; T = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)]); g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.linalg.norm(g, axis=1) > 1e-13; T, g = T[k], g[k]
    i, nr, nz = yuq or (0, 0, 1); m = (p[i] + p[i + 1]) / 2; e = A([m[0], 0, m[1]]); q = np.argmin(np.linalg.norm(T.mean(1) - e, axis=1)); c = T[q].mean(0); u = c[:2] / max(np.linalg.norm(c[:2]), 1e-9); return T if g[q] @ A([u[0] * nr, u[1] * nr, nz]) > 0 else T[:, ::-1]
def bur(T, n, o=0.): # n marta aylantirib takrorlash
    a = np.arange(n) * TPI / n + o; c, s = np.cos(a), np.sin(a); R = np.zeros((n, 3, 3)); R[:, 0, 0] = c; R[:, 0, 1] = -s; R[:, 1, 0] = s; R[:, 1, 1] = c; R[:, 2, 2] = 1; return np.einsum('nij,tkj->ntki', R, T).reshape(-1, 3, 3)
def ozgu(T): return (T * [1, -1, 1])[:, ::-1]
KS = { # kesim shakllari: (yon, balandlik) -1..1; balandlik 1 = yuz tekisligi
    'yassi': [(-.72, -1), (-1, -.55), (-1, .30), (-.66, 1), (.66, 1), (1, .30), (1, -.55), (.72, -1)], 'qirra': [(-.80, -1), (-1, -.5), (-1, .15), (-.30, 1), (.30, 1), (1, .15), (1, -.5), (.80, -1)],
    'oluk': [(-.72, -1), (-1, -.5), (-1, .35), (-.76, 1), (-.42, 1), (-.30, 'g'), (.30, 'g'), (.42, 1), (.76, 1), (1, .35), (1, -.5), (.72, -1)], 'sodda': [(-1, -1), (-1, .3), (-.6, 1), (.6, 1), (1, .3), (1, -1)]}
def kegay(X, Y, zt, hw, th, ks='yassi', g=0., q=(0, 0)): # o'q chizig'i (X,Y), yuz balandligi zt, yarim eni hw, qalinligi th
    X, Y, zt, hw, th, g = [np.broadcast_to(np.asarray(v, 'f8'), np.shape(X)) for v in (X, Y, zt, hw, th, g)]; t = bir(np.stack([np.gradient(X), np.gradient(Y)], 1)); n = np.stack([-t[:, 1], t[:, 0]], 1); S = []
    for a, b in KS[ks]: z = zt - g if b == 'g' else zt - th * (1 - b) / 2; S.append(np.stack([X + n[:, 0] * hw * a, Y + n[:, 1] * hw * a, z], 1))
    return loft(np.stack(S, 1), q)
def bochka(T, l, lab=0, r0=None, z0=None): # yuqori lab + ichki bochka (faqat ko'rinadigan tomoni)
    seg = 24 if l else 64; ust = [(.2530, .1280), (.2552, .1335), (.2548, .1395), (.2515, .1435), (.2470, .1435), (.2435, .1405)] if not l else [(.2545, .1290), (.2545, .1420), (.2440, .1420)]
    if r0 is None: ich = [(.2418, .1290), (.2400, .1100), (.2375, .0850), (.2340, .0300), (.2335, -.0500), (.2370, -.0950), (.2430, -.1180), (.2450, -.1390), (.2540, -.1435)] if not l else [(.2395, .1000), (.2335, .0000), (.2430, -.1200), (.2540, -.1430)]; T.q(aylan(ust + ich, seg, (2, .3, 1)), lab, 40)
    else:
        T.q(aylan(ust + (r0 if not l else r0[::2] if len(r0) % 2 else r0[::2] + r0[-1:]), seg, (2, .3, 1)), 1, 40); T.q(aylan([(.2370, z0), (.2340, .0200), (.2335, -.0500), (.2370, -.0950), (.2430, -.1180), (.2450, -.1390), (.2540, -.1435)] if not l else [(.2370, z0), (.2335, .0000), (.2430, -.1200), (.2540, -.1430)], seg, (0, -1, 0)), 2, 40)
def gupchak(T, l, zh, R=.060, n=5, rg=.0385, o=0., zp=.036): # gupchak yuzi: teshiklar, gaykalar, qopqoq
    T.q(aylan([(.0004, zh + .0125), (.0150, zh + .0120), (.0192, zh + .0098), (.0208, zh + .0060), (.0210, zh - .001)] if not l else [(.0004, zh + .0125), (.0190, zh + .0110), (.0210, zh)], 10 if l else 28, (0, 0, 1)), 4, 42)
    if l: T.q(aylan([(.0200, zh + .003), (R - .004, zh), (R, zh - .010), (R, zp)], 16, (0, 0, 1)), 0, 40); return
    s = 40; a = np.linspace(0, TPI, s, endpoint=False); P = np.stack([np.cos(a), np.sin(a)], 1); b = np.linspace(0, TPI, 14, endpoint=False)[::-1]; C = np.stack([np.cos(b), np.sin(b)], 1); oi = np.arange(n) * TPI / n + o; M = np.stack([np.cos(oi), np.sin(oi)], 1) * rg; H1 = [m + C * .0104 for m in M]; zf = lambda p: np.full(len(p), zh + .0015); V, I = kopb(P * (R - .0035), [P[::-1] * .0205] + H1); c = V[I]; e1, e2 = c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]; cc = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; I = np.where((cc < 0)[:, None], I[:, ::-1], I); T.q(np.column_stack([V, zf(V)])[I], 0, 30)
    T.q(aylan([(R - .0035, zh + .0015), (R - .0008, zh - .0020), (R, zh - .0080), (R + .0015, zp)], s, (1, 1, .1)), 0, 40)
    for m, h in zip(M, H1):
        k = [np.column_stack([h, zf(h)]), np.column_stack([m + C * .0092, zf(h) - .0018]), np.column_stack([m + C * .0092, np.full(14, zh - .0110)])]; W_ = tor(np.stack(k), True); g = np.cross(W_[:, 1] - W_[:, 0], W_[:, 2] - W_[:, 0]); W_ = W_ if (g[:, :2] * (W_.mean(1)[:, :2] - m)).sum() < 0 else W_[:, ::-1]; T.q(W_, 0, 40); f = np.column_stack([m + C * .0093, np.full(14, zh - .0108)]); T.q(np.stack([np.broadcast_to(np.r_[m, zh - .0108], f.shape), np.roll(f, -1, 0), f], 1), 2, 30)
        x = np.linspace(0, TPI, 6, endpoint=False) + o; e = np.stack([np.cos(x), np.sin(x)], 1); S = np.stack([np.column_stack([m + e * r, np.full(6, z)]) for r, z in ((.0074, zh - .0110), (.0072, zh + .0045), (.0056, zh + .0068), (.0030, zh + .0070), (.0026, zh + .0040))]); W_ = tor(S, True); g = np.cross(W_[:, 1] - W_[:, 0], W_[:, 2] - W_[:, 0]); W_ = W_ if (g[:12, :2] * (W_[:12].mean(1)[:, :2] - m)).sum() > 0 else W_[:, ::-1]; T.q(W_, 3, 28)
def qulf(T, l, z, r=.030): # markaziy poyga gaykasi
    x = np.linspace(0, TPI, 6, endpoint=False); e = np.stack([np.cos(x), np.sin(x)], 1); S = [(r * 1.40, z - .004), (r * 1.40, z + .003), (r * 1.12, z + .006), (r * 1.12, z + .022), (r * .98, z + .0275), (r * .66, z + .0275), (r * .60, z + .016)]
    T.q(aylan([(r * 1.46, z - .006), (r * 1.46, z + .003), (r * 1.38, z + .006), (r * 1.0, z + .006)], 12 if l else 32, (1, 1, 0)), 3, 35); W_ = tor(np.stack([np.column_stack([e * a, np.full(6, b)]) for a, b in S[2:]]), True); g = np.cross(W_[:, 1] - W_[:, 0], W_[:, 2] - W_[:, 0]); W_ = W_ if (g[:12, :2] * W_[:12].mean(1)[:, :2]).sum() > 0 else W_[:, ::-1]; T.q(W_, 3, 28); T.q(aylan([(.0004, z + .0165), (r * .62, z + .0165)], 6 if l else 20, (0, 0, 1)), 4, 30)
def boltlar(T, n, r, z, d=.0036, h=.0040, o=0.):
    for a in np.arange(n) * TPI / n + o: T.q(bolt(A([r * np.cos(a), r * np.sin(a), z]), [0, 0, 1], d, h, 5 if n > 20 else 6), 3, 28, 0, 0)
def halqa(T, l, rows, m=0): T.q(aylan(rows if not l else [rows[0], rows[len(rows) // 2], rows[-1]], 24 if l else 64, (len(rows) // 2 - 1 if not l else 0, 0, 1)), m, 32)
def disk(st, l=0): # -> Toplam
    T = Toplam(); U = lambda a, b, n: np.linspace(a, b, max(3, n // 2) if l else n); t_ = lambda u: np.clip((u - .05) / .195, 0, 1); ks = lambda k: 'sodda' if l else k
    if st == 0: # Beshlik: juft-juft ajralgan besh spitsa
        u = U(.040, .2435, 11); t = t_(u); o = .0100 + .0400 * ss(.050, .250, u) + .0045 * t; zt = .086 + .0455 * t ** 2.0; hw = .0108 - .0028 * ss(.05, .14, u) + .0046 * ss(.200, .2435, u); K = kegay(u, o, zt, hw, .0270 - .0065 * t, ks('yassi')); T.q(bur(np.concatenate([K, ozgu(K)]), 5), 0, 34); w = U(.040, .100, 5); T.q(bur(kegay(w, 0 * w, .0800 + .0455 * t_(w) ** 2, np.interp(w, u, o) - .003, .012, 'sodda'), 5), 0, 34); gupchak(T, l, .087, o=np.pi / 5); bochka(T, l)
    elif st == 1: # Oltilik: olti yo'g'on spitsa
        u = U(.040, .2430, 10); t = t_(u); hw = .0265 - .0085 * ss(.05, .120, u) + .0125 * ss(.165, .2430, u); zt = .1060 + .0225 * t ** 1.3; g = .0062 * ss(.120, .140, u) * ss(.234, .222, u); T.q(bur(kegay(u, 0 * u, zt, hw, .0300 - .006 * t, ks('oluk'), g), 6), 0, 34); gupchak(T, l, .1065, .0625, o=.1); bochka(T, l)
    elif st == 2: # O'nlik: o'nta ingichka spitsa
        u = U(.040, .2435, 11); t = t_(u); hw = .0098 - .0030 * ss(.05, .10, u) + .0062 * ss(.195, .2435, u); zt = .0850 + .0480 * t ** 1.8; T.q(bur(kegay(u, 0 * u, zt, hw, .0290 - .004 * t, ks('qirra')), 10, .157), 0, 34); gupchak(T, l, .0875, .0600); bochka(T, l)
    elif st == 3: # To'r: kesishgan ingichka spitsalar, sayqal lab
        u = U(.050, .2060, 8); ph = TPI / 14 * (u - .056) / .150; zt = .0935 + .004 * ss(.06, .20, u); K = kegay(u * np.cos(ph), u * np.sin(ph), zt, .0052 + .0020 * ss(.17, .206, u) + .0015 * ss(.08, .05, u), .0200, ks('qirra')); T.q(bur(np.concatenate([K, ozgu(K)]), 14), 0, 34); halqa(T, l, [(.1985, .0800), (.1985, .0950), (.2005, .0985), (.2045, .1000), (.2235, .1000), (.2255, .0985)]);
        if not l: boltlar(T, 28, .2140, .0999, .0032, .0040, TPI / 56)
        gupchak(T, l, .0930, .0600); bochka(T, l, 1, [(.2412, .1360), (.2372, .1260), (.2345, .1130), (.2325, .1010), (.2300, .0975), (.2240, .0970)], .0990)
    elif st == 4: # Turbo: ventilyatorli qopqoq
        n = 20; u = U(.080, .2290, 9); ph = 1.9 * (u - .09); w = TPI / n * u * .405; zt = .1100 + .0100 * ss(.09, .21, u); d = .0062 * ss(.080, .115, u); c = np.stack([np.cos(ph), np.sin(ph)], 1); nn = np.stack([-c[:, 1], c[:, 0]], 1); S = []
        for a, b in ((-1, -.5), (-1, .5), (-.5, .60), (.35, .56), (1, .5), (1, -.5)): S.append(np.column_stack([c * u[:, None] + nn * (w * a)[:, None], zt - d * a + .0044 * b]))
        T.q(bur(loft(np.stack(S, 1), (0, 0)), n), 0, 30); halqa(T, l, [(.0900, .0980), (.0895, .1075), (.0850, .1100), (.0620, .1040), (.0440, .1000), (.0360, .0990)][::-1]); halqa(T, l, [(.2230, .1040), (.2235, .1185), (.2260, .1215), (.2320, .1225), (.2440, .1225)]); qulf(T, l, .0990)
        if not l: boltlar(T, 10, .2335, .1224, .0036, .0040)
        bochka(T, l, 1, [(.2425, .1360), (.2415, .1210)], .1230)
    elif st == 5: # Chuqur lab
        u = U(.040, .1840, 9); hw = .0300 - .0060 * ss(.05, .10, u) + .0170 * ss(.125, .184, u); zt = .0835 + .0040 * ss(.06, .17, u); g = .0058 * ss(.066, .086, u) * ss(.170, .158, u); T.q(bur(kegay(u, 0 * u, zt, hw, .0230, ks('oluk'), g), 5), 0, 34); halqa(T, l, [(.1735, .0680), (.1735, .0850), (.1752, .0880), (.1790, .0895), (.2030, .0895), (.2055, .0880), (.2060, .0800)])
        if not l: boltlar(T, 30, .1915, .0894, .0032, .0038)
        gupchak(T, l, .0840, .0610, o=np.pi / 5); bochka(T, l, 1, [(.2405, .1340), (.2372, .1200), (.2352, .1030), (.2330, .0900), (.2285, .0830), (.2200, .0800), (.2050, .0795)], .0820)
    elif st == 6: # Girih: o'n qirrali yulduz panjarasi
        zf = lambda r: .0905 + .0400 * t_(r) ** 1.9; al = np.pi / 10; pk = lambda r, a: A([r * np.cos(a), r * np.sin(a)])
        def tasma(P, hw, th, dz=0., m=2): # tugun chiziqlari
            P = A(P); Q = np.concatenate([np.linspace(P[i], P[i + 1], (1 if l else m), endpoint=False) for i in range(len(P) - 1)] + [P[-1:]]); return kegay(Q[:, 0], Q[:, 1], zf(np.linalg.norm(Q, axis=1)) + dz, hw, th, ks('oluk'), .0024)
        K = tasma([pk(.2440, -.06), pk(.2340, 0), pk(.1560, al), pk(.1010, 2 * al), pk(.0560, 3.1 * al)], .0062, .0240); T.q(bur(np.concatenate([K, ozgu(K)]), 10), 0, 34); B = tasma([pk(.2440, al), pk(.2180, al), pk(.1870, .47 * al)], .0050, .0200, -.0016); T.q(bur(np.concatenate([B, ozgu(B)]), 10), 0, 34)
        if not l: boltlar(T, 10, .1560, float(zf(A(.156))) - .0004, .0040, .0034, al)
        gupchak(T, l, .0915, .0600, o=al); bochka(T, l)
    else: # Suzani: burama gulbarg spitsalar
        u = U(.044, .2435, 12); t = t_(u); f = lambda r: 5.0 * np.maximum(r - .050, 0) ** 1.12; ph = f(u); zt = .0920 + .0390 * t ** 1.7; hw = .0100 + .0040 * np.sin(np.clip((u - .06) / .15, 0, 1) * np.pi) + .0045 * ss(.205, .2435, u); T.q(bur(kegay(u * np.cos(ph), u * np.sin(ph), zt, hw, .0260 - .004 * t, ks('oluk'), .0040 * ss(.07, .10, u) * ss(.225, .200, u)), 8), 0, 34)
        v = U(.128, .2435, 8); q = (v - .128) / .1155; p2 = f(v) - TPI / 8 * .56 * ss(-.15, 1.05, q); zv = .0890 + .0390 * t_(v) ** 1.7 + .0025 * q; T.q(bur(kegay(v * np.cos(p2), v * np.sin(p2), zv, .0058 + .0045 * ss(.205, .2435, v), .0210, ks('qirra')), 8), 0, 34); gupchak(T, l, .0930, .0610); bochka(T, l)
    return T
def qoplam(V, I): # aylanish xiraligi uchun: 25 radiusda qoplanish ulushi va o'rtacha z
    from km import Ray; R = np.linspace(.01, .25, 25); th = np.linspace(0, TPI, 720, endpoint=False); o = np.stack([(R[:, None] * np.cos(th)).ravel(), (R[:, None] * np.sin(th)).ravel(), np.full(25 * 720, .3)], 1).astype('f4'); i, t, _, _ = Ray(np.ascontiguousarray(V[I], 'f4')).hit(o, np.tile(A([0, 0, -1], 'f4'), (len(o), 1))); z = np.where(np.asarray(i) >= 0, .3 - np.asarray(t), -9).reshape(25, 720); k = z > .055; return [round(float(x), 3) for x in k.mean(1)], [round(float(z[j][k[j]].mean()) if k[j].any() else .08, 4) for j in range(25)]
SHINA = [(.2462, .118), (.2490, .128), (.262, .139), (.292, .139), (.318, .130), (.330, .108), (.333, .06), (.333, -.06), (.330, -.108), (.318, -.130), (.262, -.139), (.236, -.118)]
def yasa(st):
    from km import Ray; V, N, C, I = disk(st, 0).yig(0); occ = np.concatenate([V[I], aylan(SHINA, 48), aylan([(.100, .010), (.180, .010)], 48)]); ray = Ray(np.ascontiguousarray(occ, 'f4')); Ao = bake(V, N, I, ray, rays=48, dist=.20, floor=.05); from scipy.spatial import cKDTree; V1, N1, C1, I1 = disk(st, 1).yig(1); a1 = Ao[cKDTree(V).query(V1)[1]]; return (V, N, C, I, Ao), (V1, N1, C1, I1, a1)
def korish(L, W=460, eye=((0, .05, 1.35), (.72, .28, 1.02)), fov=24.5):
    from yuk import view2, boya; sl = A([3, 8, 4, 7, 1], 'f4'); im = []
    for V, N, C, I, Ao in L:
        def yuza(ta): n = np.repeat(bir(np.cross(ta[:, 1] - ta[:, 0], ta[:, 2] - ta[:, 0]))[:, None], 3, 1).reshape(-1, 3); return ta.reshape(-1, 3), n, np.arange(len(ta) * 3).reshape(-1, 3)
        tv, tn, ti = yuza(aylan(SHINA, 72, (3, 0, 1))); dv, dn, di = yuza(aylan([(.09, .010), (.180, .010)], 48)); L2 = [(V, N, Ao, I, sl[C]), (tv, tn, np.full(len(tn), .8), ti, 9.), (dv, dn, np.full(len(dn), .45), di, 7.)]; im.append(np.concatenate([boya(view2(L2, np.array(e, float), (0, 0, .02), fov, W, W, 2)) for e in eye], 0))
    return np.concatenate(im, 1)
if __name__ == '__main__':
    from PIL import Image; import pickle; from yuk import W; t0 = time.time(); ish = [int(x) for x in sys.argv[2:]]; O = {}
    for st in ish: O[st] = yasa(st); q = qoplam(O[st][0][0], O[st][0][3]); print(NOM[st], 'tri', len(O[st][0][3]), len(O[st][1][3]), 'nuqta', len(O[st][0][0]), len(O[st][1][0]), 'qoplam', q[0][4::5], 'z', q[1][4::5], 'vaqt %.0f' % (time.time() - t0)); pickle.dump((O[st], q), open(W + f'disk{st}.pkl', 'wb'))
    Image.fromarray(np.concatenate([korish([O[s][0] for s in ish]), korish([O[s][1] for s in ish], eye=((.72, .28, 1.02),))], 0)).save(W + sys.argv[1], quality=90)
