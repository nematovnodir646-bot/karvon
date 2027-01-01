# Daraxtlar: haqiqiy o'lchovlar bo'yicha (Tallo bazasi: balandlik, tana diametri, toj radiusi) shox-shabba tuzilishi va barg tutamlari. Chiqish: veg.png
# usage: daraxt.py CHIQISH_PAPKA
import sys, os, math, numpy as np
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pack import pack; from trees import rock
KAT = ['chinor', 'terak', 'gul', 'buta', 'tol', 'qaragay', 'archa', 'saksovul', 'yulgun', 'qamish', 'yongoq', 'qayin', 'paporot', 'chinorF', 'terakF', 'gulF', 'tolF', 'yongoqF', 'qayinF', 'butaF']; CELL = {k: i for i, k in enumerate(KAT)}
TUR = dict(chinor=32, terak=33, gul=34, buta=35, tol=36, qaragay=37, archa=38, saksovul=39, yulgun=40, qamish=41, yongoq=42, qayin=43, paporot=44); BARK = dict(chinor=12, terak=13, tol=13, qaragay=14, archa=14, orik=15, saksovul=14, rock=16, qayin=17, yongoq=13)
UP = np.array([0., 1, 0]); nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
class M:
    def __init__(s): s.br = []; s.L = [[], []] # tanalar; ikki darajadagi barg yuzalari
    def card(s, lod, p, d, w, h, kat, n, c, rc): s.L[lod].append((p, d, w, h, CELL[kat], TUR[kat.rstrip('F')], n, c, rc))
def bez(p0, p1, p2, p3, n): t = np.linspace(0, 1, n + 1)[:, None]; return p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3
def tutamlar(r, hb, H, R, prof, rc, N, ich=.30, yas=1., c0=np.zeros(3)): # toj ichida bir-biridan uzoqroq joylashgan tutam markazlari
    k = 9000; t = r.uniform(0, 1, k); f = np.array([prof(x) for x in t]); q = r.uniform(0, 1, k) < f / f.max(); t, f = t[q], f[q]; a = r.uniform(0, 6.2832, len(t)); w = 1 + .17 * np.sin(a * 2 + r.uniform(0, 6)) + .11 * np.sin(a * 3 + t * 5 + r.uniform(0, 6)); ro = np.maximum(0, R * f * w - rc * .62) * np.sqrt(r.uniform(ich, 1, len(t))); y = hb + (H - hb) * t; y = np.clip(y, hb + rc * .5, H - rc * .55 * yas); P = np.stack([np.cos(a) * ro, y, np.sin(a) * ro], 1) + c0; out = [np.array([0, H - rc * .6 * yas, 0]) + c0 * 1.]; D = np.array([1, 1 / yas, 1]); d = rc * 1.45
    while len(out) < N and d > rc * .4:
        for p in P:
            if len(out) >= N: break
            if min(np.sum(((p - q) * D) ** 2) for q in out) > d * d: out.append(p)
        d *= .88
    return np.array(out[:N])
def skelet(r, tana, C, hb, tik, rt, e=2.3, bk='terak', m=None, qalin=1.): # tutamlarni tanaga ulaydigan shoxlar: eng yaqin tabiiy ulanish, qalinligi quvur qoidasi bilan
    P = [p for p in tana]; par = [i - 1 for i in range(len(tana))]; D = [nz(tana[min(i + 1, len(tana) - 1)] - tana[max(i - 1, 0)]) for i in range(len(tana))]; ch = [list(range(len(tana)))]
    for c in sorted(C, key=lambda c: c[1] * .6 + math.hypot(c[0], c[2])):
        A = np.array(P); v = c - A; L = np.linalg.norm(v, axis=1); hz = np.hypot(v[:, 0], v[:, 2]); cs = np.sum(nz(v) * np.array(D), 1); cost = L * (1 + .55 * (1 - cs)) + 3. * np.maximum(0, tik * hz - v[:, 1]) + 9. * np.maximum(0, hb - A[:, 1]); i = int(np.argmin(cost)); L = L[i]
        if L < .25: continue
        out = nz(np.array([c[0], 0, c[2]]) + 1e-6); g = bez(A[i], A[i] + nz(np.array(D[i]) * .75 + nz(v[i]) * .8) * L * .36, c - nz(out * .55 + UP * .55 + nz(v[i]) * .6) * L * .30, c, max(3, min(8, int(L / .55) + 2))); g[1:-1] += r.normal(0, .028 * L / 2, g[1:-1].shape); idx = [i]
        for q in range(1, len(g)): P.append(g[q]); par.append(idx[-1]); D.append(nz(g[min(q + 1, len(g) - 1)] - g[q - 1])); idx.append(len(P) - 1)
        ch.append(idx)
    n = len(P); W = np.zeros(n); kid = np.zeros(n, int)
    for i in range(n):
        if par[i] >= 0: kid[par[i]] += 1
    for i in range(n - 1, 0, -1): W[i] += 1. if kid[i] == 0 else .12; W[par[i]] += W[i]
    W[0] += .1; Rr = W ** (1 / e); bh = min(range(len(tana)), key=lambda i: abs(P[i][1] - 1.3)); Rr = np.maximum(Rr * rt / Rr[bh] * np.where(np.arange(n) < len(tana), 1, qalin), .006); P = np.array(P); m = m or M()
    for k, q in enumerate(ch): R = Rr[q].copy(); R[0] = min(R[0], R[1] * 1.45) if k else R[0]; m.br.append((P[q], R, 0 if k == 0 else 1 if R[1] > .045 else 2, bk))
    return m
def barglar(r, m, C, rc, kat, ny, nf, wh, cx, dh=.35, dy=.25, yoy=.25, yas=1., s=1., sf=2.15, wf=None): # har tutamga: ny yaqin shoda (LOD0), nf uzoq tutam (LOD1)
    far = kat + 'F'
    for c in C:
        o = np.array([c[0] - cx[0], (c[1] - cx[1]) * .5, c[2] - cx[2]]); ot = nz(o) if np.linalg.norm(o) > .2 else UP * 1.
        for i in range(ny):
            v = nz(r.normal(0, 1, 3) + ot * .55 + UP * .1); p = c + v * np.array([1, yas, 1]) * rc * r.uniform(.05, .52); d = nz(v + ot * dh + UP * dy + r.normal(0, yoy, 3)); q = r.uniform(.82, 1.16) * s; m.card(0, p - d * wh[1] * q * .10, d, wh[0] * q, wh[1] * q, kat, ot * .7 + UP * .35 + r.normal(0, .85, 3), c, rc)
        W = (wf or rc * sf); q = r.uniform(.9, 1.1); m.card(0, c - UP * W * yas * .42, UP + r.normal(0, .2, 3), W * .84, W * yas * .84, far, nz(r.normal(0, 1, 3) + ot * .4), c, rc)
        for i in range(nf): a = r.uniform(0, 3.14) if i else 0; d = nz(UP + r.normal(0, .35, 3) * (yas < 1.2)); q = r.uniform(.92, 1.14) * W; m.card(1, c - d * q * yas * .5, d, q, q * yas, far, (ot if i == 0 else nz(np.cross(ot, UP + .01) + r.normal(0, .35, 3)) if i == 1 else UP * 1. + r.normal(0, .5, 3)), c, rc)
def tana(r, h, n, lean, j): P = [np.zeros(3)]; d = nz(UP + np.array([lean[0], 0, lean[1]])); [P.append(P[-1] + nz(d + r.normal(0, j, 3) * np.array([1, .2, 1])) * h / n) for _ in range(n)]; return np.array(P)
def keng(r, H, R, hb, rt, rc, N, kat, bk, ny, nf, wh, prof, tik=.10, ich=.28, exc=0., s=1., e=2.3, dh=.35, dy=.25, j=.05): # keng tojli bargli daraxt
    C = tutamlar(r, hb, H, R, prof, rc, N, ich); T = tana(r, hb + (H - hb) * exc if exc else hb * 1.05, 10 if exc else 5, r.normal(0, .05, 2), j); m = skelet(r, T, C, hb * .92, tik, rt, e, bk); c = (0, hb + (H - hb) * .42, 0); barglar(r, m, C, rc, kat, ny, nf, wh, c, dh, dy, s=s); return m, dict(c=c, e=(R, (H - hb) * .58, R))
gumbaz = lambda t: max(.05, (1 - abs(2 * (t ** .80) - .92) ** 2.3)) ** .55 if t < .999 else .05
def chinor(r, H=16., R=6.0, hb=3.3, rt=.31, N=56): return keng(r, H, R, hb, rt, 1.45, N, 'chinor', 'chinor', 25, 3, (1.35, 1.45), gumbaz, tik=.05, s=1.0, dh=.4)
def yongoq(r, H=13., R=4.6, hb=2.4, rt=.175, N=44): return keng(r, H, R, hb, rt, 1.32, N, 'yongoq', 'yongoq', 27, 3, (1.35, 1.45), gumbaz, tik=.18, s=.94)
def gul(r, H=4.9, R=2.6, hb=1.05, rt=.085, N=34): return keng(r, H, R, hb, rt, .66, N, 'gul', 'orik', 27, 3, (.72, .80), lambda t: gumbaz(t) * (.75 + .35 * t), tik=.30, s=1.0, dy=.45)
def terak(r, H=20., R=1.85, hb=1.7, rt=.15, N=58):
    pr = lambda t: min(1., (t / .16) ** .7) * (1 - t ** 2.1) ** .85 + .02; C = tutamlar(r, hb, H, R, pr, .78, N, .30, yas=1.75); T = tana(r, H * .95, 14, r.normal(0, .012, 2), .012); m = skelet(r, T, C, hb * .8, 1.5, rt, 2.0, 'terak', qalin=.8); c = (0, H * .5, 0); barglar(r, m, C, .78, 'terak', 24, 2, (.92, 1.10), c, dh=.25, dy=1.25, yoy=.22, yas=1.75, s=.98, sf=2.25); return m, dict(c=c, e=(R, H * .52, R))
def qayin(r, H=14., R=2.35, hb=2.3, rt=.085, N=46, tn=1):
    pr = lambda t: min(1., (t / .30) ** .6) * (1 - t ** 2.) ** .75 + .03; m = M(); CC = []
    for i in range(tn):
        c0 = np.array([math.cos(i * 2.4) * .28, 0, math.sin(i * 2.4) * .28]) * (tn > 1); l = np.array([c0[0], c0[2]]) * .28; h = H * (1 - .14 * i); C = tutamlar(r, hb, h, R * (1 if tn == 1 else .8), pr, .82, N // tn, .28, 1.15, c0); C[:, 0] += l[0] * C[:, 1]; C[:, 2] += l[1] * C[:, 1]; T = tana(r, h * .93, 12, l + r.normal(0, .02, 2), .03) + c0; m = skelet(r, T, C, hb * .85, .55, rt * (1 - .15 * i), 2.0, 'qayin', m, qalin=.72); CC.append(C)
    C = np.concatenate(CC); c = (0, H * .55, 0); barglar(r, m, C, .82, 'qayin', 25, 2, (.95, 1.10), c, dh=.55, dy=-.42, yoy=.3, yas=1.15, s=1.0); return m, dict(c=c, e=(R, H * .45, R))
def tol(r, H=8.6, R=3.9, hb=2.3, rt=.21, N=40):
    pr = lambda t: gumbaz(min(1, .25 + t * .75)); C = tutamlar(r, hb + 1.1, H, R, pr, 1.05, N, .3); T = tana(r, hb, 5, r.normal(0, .06, 2), .06); m = skelet(r, T, C, hb * .9, .2, rt, 2.3, 'tol'); c = (0, H * .56, 0); barglar(r, m, C, 1.05, 'tol', 0, 1, (.9, 2.), c, wf=1.7); m.L[0] = [q for q in m.L[0]]
    for cc in C:
        o = nz(np.array([cc[0], 0, cc[2]]) + 1e-6)
        for i in range(13): a = r.uniform(0, 6.28); p = cc + np.array([math.cos(a), r.uniform(-.1, .6), math.sin(a)]) * r.uniform(.2, .95); L = min(r.uniform(1.7, 2.9), p[1] - r.uniform(.5, 1.1)); d = nz(-UP + o * .10 + r.normal(0, .09, 3)); m.card(0, p, d, .9 * r.uniform(.8, 1.15), max(.9, L), 'tol', np.array([math.cos(a), .1, math.sin(a)]) + r.normal(0, .5, 3), cc, 1.3)
        for i in range(3): a = i * 1.05 + r.uniform(0, .5); L = min(3.1, cc[1] - .7); m.card(1, cc + UP * .5, nz(-UP + o * .10), 1.9, L, 'tolF', np.array([math.cos(a), .1, math.sin(a)]), cc, 1.3)
    return m, dict(c=c, e=(R, H * .5, R))
def qaragay(r, H=22., R=2.05, rt=.155, y0=1.1, zich=1.): # Tyanshan qoraqarag'ayi: tor konus, shoxlari osilgan
    m = M(); T = tana(r, H, 12, r.normal(0, .008, 2), .006); Rr = rt * (1 - np.linspace(0, 1, 13)) ** .82 + .012; m.br.append((T, Rr, 0, 'qaragay')); at = lambda y: T[min(11, int(y / H * 12))] + (T[min(11, int(y / H * 12)) + 1] - T[min(11, int(y / H * 12))]) * (y / H * 12 - min(11, int(y / H * 12)))
    for lod, (st, sc) in enumerate(((.44 / zich, 1.06), (.80 / zich, 1.46))):
        y = y0; k = 0
        while y < H * .985:
            t = y / H; Lm = (R * (1 - t) ** .74 + .16) * (.62 + .38 * min(1, (t - y0 / H) / .10 + .35)); nb = (6 if t < .55 else 5 if t < .88 else 4) if lod == 0 else (5 if t < .8 else 3); az0 = r.uniform(0, 6.28)
            for i in range(nb):
                az = az0 + i * 6.2832 / nb + r.normal(0, .20); L = Lm * r.uniform(.74, 1.16); o = np.array([math.cos(az), 0, math.sin(az)]); an = -.42 + 1.05 * t ** 1.3 + r.normal(0, .10); d = nz(o + UP * math.tan(an)); p = at(y + r.uniform(-.2, .2) * st); sd = np.array([-o[2], 0, o[0]]); q = L * sc; c = p + d * L * .5
                if lod == 0 and L > .75 and i % 2 == 0: m.br.append((np.array([p, p + d * L * .5 - UP * .03 * L, p + d * L * .92 - UP * .02 * L]), np.array([.020 * (1.1 - t) + .006, .010, .004]), 2, 'qaragay'))
                n1 = nz(np.cross(sd, d)); n1 = n1 if n1[1] > 0 else -n1
                for ro in ((.34, -1.22) if lod == 0 else (1.02 * (1 if i % 2 else -1),)): ro = (ro + r.normal(0, .16)) * (1 if (i + k) % 2 else -1); tik = abs(math.sin(ro)); m.card(lod, p + d * L * .03 - UP * (.04 + .13 * tik) * L, d - UP * .10 * tik + r.normal(0, .05, 3), q * .90, q * 1.10, 'qaragay', n1 * math.cos(ro) + sd * math.sin(ro), c, L * .6)
                if L > 1.05 and lod == 0: a2 = az + .52 + r.normal(0, .1); o2 = np.array([math.cos(a2), 0, math.sin(a2)]); m.card(0, p + o2 * L * .04, nz(o2 + UP * (math.tan(an) - .22)), L * .80, L * .86, 'qaragay', UP * .55 + np.array([-o2[2], 0, o2[0]]) * r.choice([-1, 1]), c, L * .6)
            y += st * (1.12 - .62 * t); k += 1
        for a in (0, 1.57): m.card(lod, np.array([T[-1][0], H * .945, T[-1][2]]), UP, .42 * sc, 1.35, 'qaragay', np.array([math.cos(a), 0, math.sin(a)]), T[-1], 1.)
    return m, dict(c=(0, H * .40, 0), e=(R, H * .6, R), cone=H)
def archa(r, H=5.6, R=1.85, rt=.085, N=30, st=2):
    pr = lambda t: min(1., (t / .22 + .25) ** .7) * (1 - t ** 1.7) ** .7 + .04; C = tutamlar(r, .15, H, R, pr, .50, int(N * 1.35), .22, 1.35); m = M()
    for i in range(st): c0 = np.array([math.cos(i * 2.6), 0, math.sin(i * 2.6)]) * .12 * (st > 1); T = tana(r, H * .86 * (1 - .2 * i), 7, c0[[0, 2]] * 1.1, .05) + c0; m = skelet(r, T, C[i::st], .25, .75, rt * (1 - .2 * i), 2.2, 'archa', m)
    c = (0, H * .45, 0)
    for q in C:
        o = nz(np.array([q[0], .25, q[2]]) + 1e-6)
        for i in range(19): v = nz(r.normal(0, 1, 3) + o * .5); p = q + v * np.array([1, 1.5, 1]) * .62 * r.uniform(.05, .75); d = nz(v * .55 + UP * 1.25 + o * .35 + r.normal(0, .28, 3)); s = r.uniform(.42, 1.08) * (1 - .25 * p[1] / H); m.card(0, p - d * s * .18, d, s * .92, s * 1.2, 'archa', o * .7 + r.normal(0, .85, 3), q, 1.1)
        for i in range(3): a = i * 1.05 + r.uniform(0, .6); m.card(1, q - UP * .66, nz(UP + o * .2 + r.normal(0, .22, 3)), 1.22, 1.5, 'archa', np.array([math.cos(a), .15, math.sin(a)]), q, 1.1) if i < 2 or r.uniform() < .4 else None
    return m, dict(c=c, e=(R, H * .55, R))
def saksovul(r, H=2.9, R=1.7):
    m = M(); C = tutamlar(r, .5, H, R, lambda t: gumbaz(t), .52, 20, .3)
    for i in range(4): a = i * 1.57 + r.normal(0, .3); c0 = np.array([math.cos(a), 0, math.sin(a)]) * .10; T = tana(r, 1.0, 4, np.array([math.cos(a), math.sin(a)]) * .55, .16) + c0; m = skelet(r, T, C[i::4], .25, .1, .075, 2.0, 'saksovul', m)
    for q in C:
        o = nz(np.array([q[0], .3, q[2]]) + 1e-6)
        for i in range(17): v = nz(r.normal(0, 1, 3) + o * .5); d = nz(v + UP * .45 + r.normal(0, .2, 3)); s = r.uniform(.7, 1.05); m.card(0, q + v * .15 - d * s * .12, d, s, s * .95, 'saksovul', o * .6 + r.normal(0, .9, 3), q, .52)
        for i in range(3): a = i * 1.05; m.card(1, q - UP * .55, UP, 1.35, 1.3, 'saksovul', np.array([math.cos(a), .15, math.sin(a)]), q, .52)
    return m, dict(c=(0, H * .5, 0), e=(R, H * .55, R))
def buta(r, H=1.45, R=1.05, N=9, kat='buta', wh=(.85, 1.), n0=11, s=.62):
    m = M(); C = tutamlar(r, .1, H, R, lambda t: max(.1, 1 - t ** 2.2) ** .6, .42, N, .2)
    for q in C:
        o = nz(np.array([q[0], .35, q[2]]) + 1e-6); g = np.array([q[0] * .15, -.05, q[2] * .15]); m.br.append((bez(g, g + UP * .3, q - UP * .2, q, 3), np.array([.014, .011, .008, .005]), 2, 'orik'))
        for i in range(n0): v = nz(r.normal(0, 1, 3) + o * .6); d = nz(v + UP * .55 + r.normal(0, .2, 3)); k = r.uniform(.8, 1.2) * s; m.card(0, q + v * .12 - d * k * .15, d, wh[0] * k, wh[1] * k, kat, o * .6 + r.normal(0, .8, 3), q, .45)
        for i in range(2): a = i * 1.57 + r.uniform(0, .8); m.card(1, q - UP * .55, UP, 1.1, 1.1, 'butaF', np.array([math.cos(a), .15, math.sin(a)]), q, .45)
    return m, dict(c=(0, H * .4, 0), e=(R, H * .62, R))
def yulgun(r, H=2.5):
    m = M(); c = np.array([0, H * .5, 0])
    for lod, n in ((0, 13), (1, 4)):
        for i in range(n): a = i * 2.4 + r.uniform(0, .5); t = r.uniform(.05, .42) if lod == 0 else .1; o = np.array([math.cos(a), 0, math.sin(a)]); m.card(lod, o * r.uniform(0, .22) - UP * .08, nz(UP + o * t), 1.5 * r.uniform(.8, 1.15) * (1 + .15 * lod), H * r.uniform(.72, 1.06), 'yulgun', o + r.normal(0, .5, 3), c, 1.2)
    return m, dict(c=c, e=(1.4, H * .6, 1.4))
def qamish(r):
    m = M(); c = np.array([0, 1.1, 0])
    for lod, n in ((0, 9), (1, 4)):
        for i in range(n): a = i * 2.4; o = np.array([math.cos(a), 0, math.sin(a)]); m.card(lod, o * r.uniform(.1, .75) - UP * .06, UP + r.normal(0, .05, 3), 1.5 * r.uniform(.85, 1.2), 2.3 * r.uniform(.78, 1.12), 'qamish', np.array([math.cos(a * 1.7), .2, math.sin(a * 1.7)]), c, 1.3)
    return m, dict(c=c, e=(1.4, 1.4, 1.4))
def paporot(r):
    m = M(); c = np.array([0, .30, 0]); m.vay = []
    for i in range(13): a = i * 2.4 + r.uniform(-.25, .25); L = r.uniform(.74, 1.16) * (.72 if i > 9 else 1); m.vay.append((a, L, r.uniform(.82, 1.22) if i < 10 else 1.4, r.uniform(1.2, 1.75)))
    return m, dict(c=c, e=(.9, .6, .9))
def mesh(m, inf, lod, r):
    qm = sorted((b[1][0] for b in m.br if b[2]), reverse=True)[:10][-1:] or [0]; qm = max(qm[0], .02)
    P, UV, N, A, E, K, I = [], [], [], [], [], [], []; n0 = 0; c = np.array(inf['c'], float); e = np.array(inf['e'], float)
    for (Q, R, lv, bk) in m.br:
        if lod and lv and (lv > 1 or R[0] < qm): continue
        k = (10 if R[0] > .2 else 8) if lv == 0 else 5 if R[0] > .06 else 4 if R[0] > .03 else 3
        if lod: k = max(3, k // 2 + (1 if lv == 0 else 0)); st = 2 if len(Q) > 5 else 1; ix = sorted(set(list(range(0, len(Q), st)) + [len(Q) - 1])); Q, R = Q[ix], R[ix]
        elif lv == 0 and len(Q) > 1: Q = np.concatenate([[Q[0], Q[0] + (Q[1] - Q[0]) * min(.5, .28 / np.linalg.norm(Q[1] - Q[0]))], Q[1:]]); R = np.concatenate([[R[0], R[0] * .985], R[1:]])
        a = None; L = 0; rows = len(Q); ur = max(1, round(R[0] * 6.283 / .55)) if lv == 0 else 1
        for i in range(rows):
            d = nz(Q[min(i + 1, rows - 1)] - Q[max(i - 1, 0)]); b0 = nz(np.cross(d, UP if abs(d[1]) < .95 else np.array([1., 0, 0]))); a = nz((b0 if a is None else a) - d * np.dot(b0 if a is None else a, d)); b = np.cross(d, a); L += np.linalg.norm(Q[i] - Q[i - 1]) if i else 0; fl = 1 + (.62 * math.exp(-max(0, Q[i][1]) * 3.1) if lv == 0 else 0)
            for j in range(k + 1): t = j / k * 6.2832; nn = a * math.cos(t) + b * math.sin(t); rr = R[i] * fl * (1 + (.13 * math.sin(t * 5 + 1) * math.exp(-max(0, Q[i][1]) * 2.) if lv == 0 else 0)); P.append(Q[i] + nn * rr - (UP * .25 if i == 0 and lv == 0 else 0)); UV.append((j / k * ur, L / 1.1 % 7.)); N.append(nn); A.append(.62 if lv else .55 + .35 * min(1, Q[i][1] / 1.2)); E.append((0, 0, 0)); K.append(BARK[bk])
        for i in range(rows - 1):
            for j in range(k): x = n0 + i * (k + 1) + j; I += [x, x + 1, x + k + 1, x + 1, x + k + 2, x + k + 1]
        n0 += rows * (k + 1)
    for (a, L, el, cv) in getattr(m, 'vay', []): # paporotnik barglari: yoysimon tasma
        o = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-o[2], 0, o[0]]); sg = 4 if lod == 0 else 2; p = o * .03; an = el; cl = CELL['paporot']; cu, cv0 = cl % 5, cl // 5; ph = r.uniform()
        for i in range(sg + 1):
            t = i / sg; q = o * math.sin(cv * t) / cv * L * .98 + UP * L * (1.12 * math.sin(el) * t - .335 * cv * t * t); q = o * .03 + q + UP * .02
            for u in (0, 1): P.append(q + s * (u - .5) * .44 * L - UP * abs(u - .5) * .05 * L); UV.append(((cu + .01 + .98 * u) / 5, (cv0 + .01 + .98 * (1 - t)) / 4)); N.append(nz(UP + o * .9 * t + s * (u - .5) * .9)); A.append(.20 + .80 * t ** .8); E.append((.2 + .8 * t, ph, 1)); K.append(TUR['paporot'])
        for i in range(sg): x = n0 + i * 2; I += [x, x + 1, x + 3, x, x + 3, x + 2]
        n0 += 2 * (sg + 1)
    cs = m.L[lod]
    if cs:
        p = np.array([q[0] for q in cs]); d = nz(np.array([q[1] for q in cs], float)); w = np.array([q[2] for q in cs]); h = np.array([q[3] for q in cs]); cl = np.array([q[4] for q in cs]); kd = np.array([q[5] for q in cs]); n = np.array([q[6] for q in cs], float); cc = np.array([q[7] for q in cs], float); rc = np.array([q[8] for q in cs]); n = nz(n - d * np.sum(n * d, 1, keepdims=True)); s = np.cross(d, n); far = cl >= 13
        def tojn(q): # toj sirtining normali
            if 'cone' in inf: v = q * np.array([1, 0, 1]); return nz(nz(v) + UP * .34)
            return nz((q - c) / e ** 2 * e.max())
        ctr = p + d * h[:, None] * .5; T = cKDTree(ctr); ar = w * h * np.where(far, .8, .5); hx = nz(tojn(ctr) * .6 + UP * .75); Rm = 2.6 * np.median(rc) + .4
        def yopiq(q): # yuqori-tashqaridagi barglar qancha to'sadi
            o = np.zeros(len(q))
            for i, L in enumerate(T.query_ball_point(q, Rm)):
                v = ctr[L] - q[i]; l = np.linalg.norm(v, axis=1); g = np.maximum(0, (v @ hx[i]) / (l + 1e-6)); o[i] = np.sum(ar[L] * g * l * l / (l * l + .10) / (l * l + .35))
            return o
        o0, o1 = yopiq(p + d * h[:, None] * .15), yopiq(p + d * h[:, None] * .85); k = 1.05 / max(1e-3, np.percentile(np.r_[o0, o1], 55)); a0, a1 = np.exp(-o0 * k), np.exp(-o1 * k); mx = np.percentile(np.r_[a0, a1], 92); ao = lambda v: np.clip(lo + (1 - lo) * ((a0 * (1 - v) + a1 * v) / mx) ** .85, .2, 1); lo = .36 if 'cone' in inf else .27; fl = r.uniform(size=len(cs)) < .5; ph = r.uniform(size=len(cs)); cu, cv = cl % 5, cl // 5; V = []
        for (u, v) in ((0, 0), (1, 0), (1, 1), (0, 1)):
            q = p + s * ((u - .5) * w)[:, None] + d * (v * h)[:, None]; q = q - n * ((abs(u - .5) * 2) ** 2 * w * .12 + v * v * h * .06)[:, None]; uu = np.where(fl, 1 - u, u); sn = nz((q - cc) / rc[:, None] * .50 + tojn(q) * .75 + n * .18 + UP * .10); V.append((q, np.stack([(cu + .006 + .988 * uu) / 5, (cv + .006 + .988 * (1 - v)) / 4], 1), sn, ao(v), np.stack([np.full(len(cs), .25 + .75 * v), ph, np.ones(len(cs))], 1), kd))
        il = lambda i: np.stack([x[i] for x in V], 1).reshape((-1,) + V[0][i].shape[1:]); g = n0 + np.arange(len(cs))[:, None] * 4; P = (list(P) or [np.zeros((0, 3))]) and np.concatenate([np.array(P).reshape(-1, 3), il(0)]); UV = np.concatenate([np.array(UV).reshape(-1, 2), il(1)]); N = np.concatenate([np.array(N).reshape(-1, 3), il(2)]); A = np.concatenate([np.array(A).reshape(-1), il(3)]); E = np.concatenate([np.array(E).reshape(-1, 3), il(4)]); K = np.concatenate([np.array(K).reshape(-1), il(5)]); I = np.concatenate([np.array(I, int).reshape(-1), np.concatenate([g, g + 1, g + 2, g, g + 2, g + 3], 1).ravel()])
    return tuple(np.array(v, float) for v in (P, UV, N, A, E, K)) + (np.array(I, int),)
JOBS = [('chinorA', chinor, 3, {}), ('chinorB', chinor, 9, dict(H=13., R=4.8, hb=2.7, rt=.24, N=46)), ('terakA', terak, 4, {}), ('terakB', terak, 21, dict(H=15.5, R=1.6, rt=.125, N=46)), ('gulA', gul, 5, {}), ('gulB', gul, 15, dict(H=4.2, R=2.3, hb=.85, rt=.075, N=28)), ('tol', tol, 6, {}), ('qaragayA', qaragay, 7, {}), ('qaragayB', qaragay, 17, dict(H=15., R=1.75, rt=.115, y0=.7)), ('archaA', archa, 8, {}), ('archaB', archa, 18, dict(H=3.7, R=1.45, rt=.065, N=20, st=3)), ('saksovul', saksovul, 10, {}), ('buta', buta, 11, {}), ('yulgun', yulgun, 12, {}), ('qamish', qamish, 13, {}),
        ('qaragayC', qaragay, 27, dict(H=7.2, R=1.35, rt=.055, y0=.22, zich=1.35)), ('yongoqA', yongoq, 31, {}), ('yongoqB', yongoq, 33, dict(H=9.6, R=3.5, hb=1.7, rt=.13, N=34)), ('qayinA', qayin, 35, {}), ('qayinB', qayin, 37, dict(H=11., R=2.2, hb=1.7, rt=.07, N=44, tn=2)), ('paporot', paporot, 39, {})]
ORD = ['chinorA', 'chinorB', 'terakA', 'terakB', 'gulA', 'gulB', 'tol', 'qaragayA', 'qaragayB', 'archaA', 'archaB', 'saksovul', 'buta', 'yulgun', 'qamish', 'toshA', 'toshB', 'toshC', 'qaragayC', 'yongoqA', 'yongoqB', 'qayinA', 'qayinB', 'paporot']
def job(j): nm, f, s, kw = j; r = np.random.default_rng(s); m, inf = f(r, **kw); return nm, [mesh(m, inf, l, np.random.default_rng(s + 50 + l)) for l in (0, 1)]
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: res = dict(ex.map(job, JOBS))
    for i, (s, q) in enumerate(((1, (1., .72, .85)), (2, (1.25, .55, .95)), (5, (.8, .95, .75)))): res[f'tosh{"ABC"[i]}'] = [l[:1] + (np.asarray(l[1]) % 8,) + l[2:] for l in rock(s, q)[0]]
    arr = dict(p=[], u=[], n=[], e=[], i=[]); meta = []; vo = io = 0
    for nm in ORD:
        lods = res[nm]; ex_ = float(np.abs(np.concatenate([l[0] for l in lods])).max()) * 1.002; P0 = np.concatenate([l[0] for l in lods]); h = float(P0[:, 1].max()); rad = float(np.percentile(np.hypot(P0[:, 0], P0[:, 2]), 99.7)); md = dict(n=nm, s=round(ex_, 4), h=round(h, 3), r=round(rad, 3), l=[])
        for (P, UV, N, A, E, K, I) in lods:
            assert len(P) < 65536, nm; arr['p'].append(np.column_stack([np.round(P / ex_ * 32767), K]).astype(np.int16).ravel()); arr['u'].append(np.round(np.clip(UV, 0, 7.999) / 8 * 65535).astype(np.uint16).ravel()); arr['n'].append(np.round(np.column_stack([N, A]) * 127).clip(-127, 127).astype(np.int8).ravel()); arr['e'].append(np.round(np.column_stack([E, np.zeros(len(E))]) * 255).clip(0, 255).astype(np.uint8).ravel()); arr['i'].append(I.astype(np.uint16)); md['l'].append([vo, len(P), io, len(I)]); vo += len(P); io += len(I)
        meta.append(md); print(nm, [(l[1], l[3] // 3) for l in md['l']], 'h', round(h, 1), 'r', round(rad, 1), flush=True)
    out = sys.argv[1]; pack(out + '/veg.png', {k: np.concatenate(v) for k, v in arr.items()}, dict(models=meta)); print(os.path.getsize(out + '/veg.png') / 1e6, 'MB')
