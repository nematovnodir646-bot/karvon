# Barg shodalari atlasi (5x4 katak, 512 px). Har barg egri yuza bo'lib chuqurlik buferiga chiziladi: normal va soya haqiqiy shakldan olinadi.
# usage: barg.py CHIQISH [ko'rish.jpg]
import sys, math, numpy as np
from PIL import Image
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
C = 512; SS = 2; S = C * SS; UP = np.array([0., 1, 0])
nz = lambda v: v / (np.linalg.norm(v) + 1e-12)
def rot(ax, a):
    c, s = math.cos(a), math.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
class Kanva: # o'lchamlar metrda: eni wm, bo'yi hm; x markazdan, y pastdan, z tomoshabinga
    def __init__(s, wm, hm): s.wm, s.hm = wm, hm; s.px = S / max(wm, hm); s.z = np.full(S * S, -1e9, np.float32); s.c = np.zeros((S * S, 3), np.float32); s.n = np.zeros((S * S, 3), np.float32)
    def splat(s, P, col, N):
        x = ((P[:, 0] / s.wm + .5) * S).astype(int); y = ((1 - P[:, 1] / s.hm) * S).astype(int); k = (x >= 1) & (x < S - 1) & (y >= 1) & (y < S - 1)
        if not k.any(): return
        i = y[k] * S + x[k]; z = P[k, 2]; o = np.argsort(z, kind='stable'); i, z = i[o], z[o]; m = z > s.z[i]; i, z = i[m], z[m]; s.z[i] = z; s.c[i] = col[k][o][m]; s.n[i] = N[k][o][m]
    def tola(s, a, b, r0, r1, col, n=None): # ingichka novda / igna
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / (L + 1e-9); nl = max(2, int(L * s.px * 1.5)); pr = max(r0, r1) * s.px; na = max(1, int(pr * 3.4)) | 1; t = np.repeat(np.linspace(0, 1, nl), na); q = np.tile(np.linspace(-1.35, 1.35, na) if na > 1 else [0.], nl); sd = nz(np.cross(d, [0, 0, 1.]) + 1e-6); f = nz(np.cross(sd, d)); f = f if f[2] > 0 else -f
        N = sd * np.sin(q)[:, None] + f * np.cos(q)[:, None]; R = (r0 + (r1 - r0) * t)[:, None]; P = a + (b - a) * t[:, None] + N * R; c = np.asarray(col, float); c = c if c.ndim == 1 else c[0] + (c[1] - c[0]) * t[:, None]; s.splat(P, np.broadcast_to(c, P.shape) * (.80 + .20 * N[:, 2:3]), N)
    def egri(s, pts, r0, r1, col):
        n = len(pts) - 1; [s.tola(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n, col) for i in range(n)]
    def tugat(s, ao=(.55, .06)):
        a = (s.z > -1e8).reshape(S, S).astype(np.float32); z = np.where(a > 0, s.z.reshape(S, S), 0.); oc = np.zeros_like(z)
        for sg, w, k in ((5, .30, .012), (14, .40, .03), (36, .45, .07)): g = nd.gaussian_filter(a, sg) + 1e-4; m = nd.gaussian_filter(z * a, sg) / g; oc += w * np.clip((m - z) / (k * max(s.wm, .6)), 0, 1) * np.clip(g * 1.3, 0, 1)
        A = np.clip(1 - oc, .12, 1); q = lambda v: v.reshape(C, SS, C, SS, -1).mean((1, 3)); al = q(a); c = q(s.c.reshape(S, S, 3) * a[..., None]) / np.maximum(al, 1e-3); n = q(s.n.reshape(S, S, 3) * a[..., None]) / np.maximum(al, 1e-3); A = q(A * a) / np.maximum(al, 1e-3); m = al[..., 0] > .02; c0, n0, A0 = c * m[..., None], n * m[..., None], A * m[..., None]; W = m.astype(float); cf, nf, af, wf = c0.copy(), n0.copy(), A0.copy(), W.copy()
        for sg in (1.5, 4, 12, 40): g = nd.gaussian_filter(W, sg)[..., None]; h = np.clip(1 - wf, 0, 1)[..., None] * (g > 1e-3); B = lambda v: np.stack([nd.gaussian_filter(v[..., i], sg) for i in range(v.shape[2])], 2) / np.maximum(g, 1e-3); cf += B(c0) * h; nf += B(n0) * h; af += B(A0) * h; wf = np.maximum(wf, (g[..., 0] > 1e-3).astype(float))
        return dict(c=np.clip(cf, 0, 255), a=al[..., 0] * 255, n=nf, ao=np.clip(af[..., 0], 0, 1), z=nd.zoom(z, .5, order=0))
# barg qirralari: |x| <= w(y) (uzunligi 1 ga nisbatan)
EN = dict(terak=lambda y, x: .44 * np.clip(np.where(y < .30, np.sqrt(np.clip(y / .30, 0, 1)), ((1 - y) / .70) ** .92), 0, 1), orik=lambda y, x: .29 * np.sin(math.pi * np.clip(y, 0, 1) ** .85) ** .8, tol=lambda y, x: .075 * np.sin(math.pi * np.clip(y, 0, 1) ** .8) ** .7, yongoq=lambda y, x: .215 * np.sin(math.pi * np.clip(y, 0, 1) ** .9) ** .75, qayin=lambda y, x: (.36 + .022 * np.sin(y * 62)) * np.clip(np.where(y < .33, (y / .33) ** .55, ((1 - y) / .67) ** .8), 0, 1), par=lambda y, x: .24 * np.clip(1 - y, 0, 1) ** .5)
def barg(K, kind, p, a, L, r, col, tilt=0., roll=0., fold=.35, curl=.5):
    wm = .62 if kind == 'chinor' else .46 if kind == 'terak' else .39 if kind == 'qayin' else .3 if kind in ('orik', 'par') else .22 if kind == 'yongoq' else .08; nv = max(5, int(L * K.px * 1.55)); nu = max(3, int(L * wm * 2 * K.px * 1.55)); v, u = np.meshgrid(np.linspace(0, 1, nv), np.linspace(-wm, wm, nu), indexing='ij')
    if kind == 'chinor': # panjasimon: beshta bo'lak
        y0 = v - .30; th = np.arctan2(u, y0 + 1e-9); rr = np.hypot(u, y0); l = np.zeros_like(u)
        for c, h, w in ((0, .70, .44), (.92, .62, .40), (-.92, .62, .40), (1.92, .44, .40), (-1.92, .44, .40)): d = np.abs((th - c + math.pi) % (2 * math.pi) - math.pi); l = np.maximum(l, h * np.clip(1 - d / w, 0, 1) ** .56)
        m = rr < np.maximum(l + .020 * np.sin(th * 23), .35); vein = np.zeros_like(u)
        for c in (0, .92, -.92, 1.92, -1.92): d = np.abs((th - c + math.pi) % (2 * math.pi) - math.pi); vein = np.maximum(vein, np.exp(-(d * np.maximum(rr, .06) / .013) ** 2))
    else: w = EN[kind](v, u); m = np.abs(u) <= w; vein = np.exp(-(u / (.030 if kind != 'tol' else .012)) ** 2) * .9 + .35 * np.clip(np.sin((v - np.abs(u) * 1.1) * 48), 0, 1) ** 3 * (np.abs(u) < w * .9) * (kind != 'tol')
    f = fold * (1 if kind != 'chinor' else .5); c = curl + 1e-4; X = u; Z = f * np.abs(u) - (1 - np.cos(c * v)) / c - (u * u * .8 if kind == 'chinor' else 0) + .03 * np.sin(v * 9 + r.uniform(0, 6)) * np.abs(u) * 3; Y = np.sin(c * v) / c; P = np.stack([X, Y, Z], -1); M = rot('z', a) @ rot('x', tilt) @ rot('y', roll); P = P @ M.T * L; du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12; bk = N[..., 2] < 0; N = np.where(bk[..., None], -N, N)
    g = (1 + .16 * vein + .05 * np.sin(v * 7 + u * 5 + r.uniform(0, 6)))[..., None]; cc = np.asarray(col, float) * g; cc = np.where(bk[..., None], cc * .93 + 16, cc) * (.95 + .10 * v[..., None]); K.splat((P + np.asarray(p, float))[m], cc[m], N[m])
def rang(r, base, k=.10, sariq=.0): # har barg biroz boshqacha rangda
    b = np.asarray(base, float) * (1 + r.normal(0, k)); h = r.normal(0, .05); b = b * np.array([1 + h * 1.4, 1, 1 - h]); return np.clip(b if r.uniform() > sariq else b * np.array([1.35, 1.12, .72]), 0, 250)
def egrilik(r, p, d, L, n, j, up=0.):
    P = [np.array(p, float)]; d = nz(np.array(d, float))
    for i in range(n): d = nz(d + r.normal(0, j, 3) + UP * up / n); P.append(P[-1] + d * L / n)
    return P
YOG = (92, 74, 54)
def shoda(r, kind, wm, hm, base, L, nt, step, spread, tw, droop=0., pet=.25, side=.42, col2=None, tl=.45, main=.88, lv=1.):
    """o'q novda, yon novdachalar va ulardagi barglar"""
    K = Kanva(wm, hm); ax = egrilik(r, (r.uniform(-.02, .02), 0, -.02), (r.normal(0, .06), 1, .1), hm * main, 9, .07); K.egri(ax, tw, tw * .45, YOG if col2 is None else col2); T = [(ax, 1.)]
    at = lambda P, t: (P[min(int(t * (len(P) - 1)), len(P) - 2)] + (P[min(int(t * (len(P) - 1)), len(P) - 2) + 1] - P[min(int(t * (len(P) - 1)), len(P) - 2)]) * (t * (len(P) - 1) - min(int(t * (len(P) - 1)), len(P) - 2)), nz(P[min(int(t * (len(P) - 1)), len(P) - 2) + 1] - P[min(int(t * (len(P) - 1)), len(P) - 2)]))
    for i in range(nt):
        t = .06 + .84 * i / nt + r.uniform(-.02, .02); p, d = at(ax, t); s = 1 if i % 2 else -1; an = r.uniform(.55, 1.05) * spread; dd = nz(rot('z', -s * an) @ d + np.array([0, 0, r.uniform(-.55, .75)])); LL = side * wm * (1.12 - .55 * t) * r.uniform(.8, 1.18); q = egrilik(r, p, dd, LL, 6, .10, up=-droop + .12); K.egri(q, tw * .5, tw * .22, col2 or YOG); T.append((q, 1.))
    for P, w in T:
        LT = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1)); n = max(2, int(LT / step * w)); s = 1
        for i in range(n + 1):
            t = min(.999, .10 + .90 * i / n) if len(T) > 1 and P is not ax else min(.999, .22 + .78 * i / n); p, d = at(P, t); s = -s; a0 = math.atan2(-d[0], d[1]); a = a0 - s * r.uniform(.45, 1.25) if i < n else a0 + r.normal(0, .3); ll = L * lv * r.uniform(.70, 1.16); pp = p + np.array([0, 0, r.uniform(-.2, .9) * L * .6]); q = pp + np.array([-math.sin(a), math.cos(a), r.uniform(-.2, .5)]) * ll * pet; K.tola(p, q, tw * .16, tw * .12, np.asarray(base) * .9); barg(K, kind, q, a - (droop * .5 * np.sign(math.sin(a) + 1e-9) * -1 if droop else 0), ll, r, rang(r, base, .10, .02), tilt=r.normal(-.12, tl), roll=r.normal(0, tl), fold=r.uniform(.15, .5), curl=r.uniform(.1, .9))
    return K
def yongoq(r): # patsimon murakkab barg: 5-7 bargcha
    K = Kanva(1.35, 1.45); ax = egrilik(r, (0, 0, -.03), (0, 1, .1), .95, 7, .07); K.egri(ax, .010, .005, YOG); src = [(ax, t, s) for t, s in zip(np.linspace(.14, 1, 12), [1, -1] * 6)]
    for i in range(8):
        p = ax[1 + i * 6 // 8]; s = 1 if i % 2 else -1; q = egrilik(r, p, rot('z', -s * r.uniform(.6, 1.05)) @ np.array([0, 1, r.uniform(-.4, .5)]), r.uniform(.30, .50), 4, .1, up=.1); K.egri(q, .006, .003, YOG); src += [(q, t, sg) for t, sg in zip(np.linspace(.35, 1, 4), [1, -1] * 3)]
    for P, t, s in src:
        f = t * (len(P) - 1); i = min(int(f), len(P) - 2); p = P[i] + (P[i + 1] - P[i]) * (f - i); d = nz(P[i + 1] - P[i]); a = math.atan2(-d[0], d[1]) - s * r.uniform(.35, 1.2) * (t < .97); L = r.uniform(.26, .37); dd = np.array([-math.sin(a), math.cos(a), r.uniform(-.1, .55)]); rc = egrilik(r, p + np.array([0, 0, r.uniform(0, .10)]), dd, L, 6, .05, up=-.45); K.egri(rc, .0026, .0014, (112, 128, 58)); cb = rang(r, (92, 126, 46), .09); nl = r.integers(2, 4)
        for j in range(nl):
            k = .30 + .55 * j / nl; f = k * 6; i = min(int(f), 5); pp = rc[i] + (rc[i + 1] - rc[i]) * (f - i); d = nz(rc[i + 1] - rc[i]); a1 = math.atan2(-d[0], d[1])
            for sg in (-1, 1): barg(K, 'yongoq', pp, a1 - sg * r.uniform(.85, 1.15), L * r.uniform(.30, .38) * (.8 + .3 * k), r, cb * r.uniform(.93, 1.07), tilt=r.normal(-.25, .25), roll=r.normal(sg * .2, .3), fold=.3, curl=.6)
        d = nz(rc[-1] - rc[-2]); barg(K, 'yongoq', rc[-1], math.atan2(-d[0], d[1]), L * .42, r, cb * 1.04, tilt=r.normal(-.25, .25), roll=r.normal(0, .3), curl=.7)
    return K
def gul(r):
    K = Kanva(.72, .80); ax = egrilik(r, (0, 0, -.02), (0, 1, .1), .68, 9, .10); K.egri(ax, .0075, .003, (84, 62, 50)); T = [ax]
    for i in range(18): t = .06 + .86 * i / 18; f = t * 9; j = min(int(f), 8); p = ax[j] + (ax[j + 1] - ax[j]) * (f - j); s = 1 if i % 2 else -1; q = egrilik(r, p, rot('z', -s * r.uniform(.6, 1.15)) @ np.array([0, 1, r.uniform(-.7, .9)]), .30 * (1.1 - .5 * t) * r.uniform(.8, 1.2), 5, .12, up=.2); K.egri(q, .0035, .0016, (92, 66, 54)); T.append(q)
    def flower(p, sz, d):
        M = rot('z', r.uniform(0, 6.28)) @ rot('x', r.normal(0, .55)) @ rot('y', r.normal(0, .55)); pk = r.uniform(0, 1); c = np.array([253, 224 - 34 * pk, 231 - 24 * pk]) * r.uniform(.95, 1.0); n = max(5, int(sz * K.px * 1.6)); v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(-.42, .42, max(4, int(n * .85))), indexing='ij'); m = np.abs(u) <= .42 * np.sin(math.pi * np.clip(v, 0, 1) ** 1.35 * .93 + .06) ** .7
        for k in range(5): P = np.stack([u, v, .30 * v * v + .22 * u * u], -1) @ (M @ rot('z', k * 1.2566)).T * sz; N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12; N = np.where(N[..., 2:] < 0, -N, N); cc = c * (1 - np.array([.06, .30, .24]) * np.exp(-(v / .22) ** 2)[..., None]); K.splat((P + p)[m], cc[m], N[m])
        for k in range(7): a = r.uniform(0, 6.28); K.tola(p, p + M @ np.array([math.cos(a) * .32, math.sin(a) * .32, .45]) * sz, .0008, .0011, ((236, 190, 190), (232, 176, 92)))
        K.tola(p, p + M @ np.array([0, 0, .12]) * sz, sz * .13, sz * .10, (170, 66, 82))
    for P in T:
        LT = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1)); n = int(LT / .0096)
        for i in range(n): f = r.uniform(.04, .999) * (len(P) - 1); j = int(f); p = P[j] + (P[j + 1] - P[j]) * (f - j); o = nz(r.normal(0, 1, 3) + np.array([0, .1, .35])); q = p + o * r.uniform(.008, .022); K.tola(p, q, .0011, .0011, (128, 120, 72)); (flower(q, r.uniform(.0135, .0185), None) if r.uniform() < .86 else barg(K, 'orik', q, r.uniform(0, 6.28), r.uniform(.022, .036), r, rang(r, (136, 146, 66), .1), tilt=r.normal(0, .5), roll=r.normal(0, .5)))
    return K
def qaragay(r): # archasimon (Tyanshan qoraqarag'ayi) shoxi: yon novdachalar va ignalar
    K = Kanva(1.55, 1.90); base = np.array((58, 84, 50.)); ax = egrilik(r, (0, 0, 0), (0, 1, 0), 1.80, 10, .025); K.egri(ax, .011, .004, (96, 74, 54)); T = [(ax, .0)]
    for i in range(38):
        t = .03 + .93 * i / 38; f = t * 10; j = min(int(f), 9); p = ax[j] + (ax[j + 1] - ax[j]) * (f - j); s = 1 if i % 2 else -1; L = (.74 * (1 - t) ** .72 + .07) * r.uniform(.78, 1.12); q = egrilik(r, p, rot('z', -s * r.uniform(.80, 1.08)) @ np.array([0, 1, r.uniform(-.28, .22)]), L, 7, .05, up=.10); K.egri(q, .005, .002, (104, 82, 58)); T.append((q, .5))
        for u in np.arange(.12, .96, .052 / max(L, .1)): f = u * 7; j = min(int(f), 6); pp = q[j] + (q[j + 1] - q[j]) * (f - j); s2 = 1 if r.uniform() < .5 else -1; l2 = L * .36 * (1 - u * .7) * r.uniform(.6, 1.2); d = nz(q[j + 1] - q[j]); T.append((egrilik(r, pp, rot('z', -s2 * r.uniform(.6, .95)) @ d + np.array([0, -.12, r.uniform(-.6, .15)]), l2, 3, .06), 1.))
    for P, lv in T:
        LT = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1)); n = int(LT * 900) + 3; dep = r.uniform(.72, 1.12); tip = r.uniform(.9, 1.35)
        for i in range(n):
            t = (i + r.uniform()) / n; f = t * (len(P) - 1); j = min(int(f), len(P) - 2); p = P[j] + (P[j + 1] - P[j]) * (f - j); d = nz(P[j + 1] - P[j]); a = r.uniform(0, 6.28); sd = nz(np.cross(d, [0, 0, 1.]) + 1e-6); ff = np.cross(sd, d); o = sd * math.cos(a) + ff * abs(math.sin(a)); nd_ = nz(d * r.uniform(.55, 1.0) + o * r.uniform(.6, 1.0)); l = r.uniform(.020, .031) * (1.1 - .25 * t); c = base * dep * r.uniform(.78, 1.22) * (1 + (tip - 1) * max(0, t - .6) * 2.2); K.tola(p, p + nd_ * l, .0016, .0009, c)
    return K
def archa(r, base=(78, 104, 64), dens=1.):
    K = Kanva(1.22, 1.14); base = np.array(base, float)
    def sub(p, d, L, lv, dd):
        m = max(3, int(L * 40)); q = egrilik(r, p, d, L, m, .10, up=.25)
        for i in range(m):
            K.tola(q[i], q[i + 1], .0058 if lv == 2 else .0034, .0030, base * dd * r.uniform(.80, 1.16) * (1 + .22 * (i == m - 1)) if lv < 2 else np.array((104, 84, 62)) * .9)
            if lv and i:
                for s in (-1, 1):
                    if r.uniform() < .86 * dens: d2 = nz(q[i + 1] - q[i]); sub(q[i], rot('z', -s * r.uniform(.4, .85)) @ d2 + np.array([0, 0, r.uniform(-.7, .8)]), L * r.uniform(.26, .44), lv - 1, r.uniform(.72, 1.18))
    for i in range(10): sub(np.array([r.uniform(-.05, .05), r.uniform(0, .34), r.uniform(-.05, .05)]), np.array([(i / 4.5 - 1) * .95 + r.normal(0, .08), 1, r.uniform(-.3, .4)]), r.uniform(.42, .62), 2, 1.)
    return K
def saksovul(r):
    K = Kanva(1.05, 1.0)
    def sub(p, d, L, lv):
        m = max(4, int(L * 26)); q = egrilik(r, p, d, L, m, .16, up=.1 - .5 * (lv == 0)); c = np.array((148, 154, 98) if lv < 2 else (140, 122, 96), float) * r.uniform(.78, 1.12); K.egri(q, .0052 if lv == 2 else .0027, .0018, c)
        if lv:
            for i in range(1, m):
                for s in ((-1, 1) if lv == 1 else (1 if i % 2 else -1,)): sub(q[i], rot('z', -s * r.uniform(.35, .8)) @ nz(q[i + 1] - q[i]) + np.array([0, 0, r.uniform(-.6, .7)]), L * r.uniform(.28, .48), lv - 1)
    for i in range(9): sub(np.array([r.uniform(-.06, .06), r.uniform(0, .2), 0]), np.array([(i / 4 - 1) * 1.0, 1, r.uniform(-.3, .4)]), r.uniform(.40, .60), 2)
    return K
def yulgun(r):
    K = Kanva(1.7, 2.1)
    for i in range(15):
        q = egrilik(r, (r.uniform(-.10, .10), r.uniform(0, .5), r.uniform(-.05, .05)), (((i % 15) / 7 - 1) * .75 + r.normal(0, .08), 1, r.uniform(-.2, .3)), r.uniform(1.0, 1.55), 9, .08, up=.0); K.egri(q, .010, .003, (128, 74, 60)); pk = r.uniform() < .72
        for t in np.linspace(.22, .99, 26):
            f = t * 9; j = min(int(f), 8); p = q[j] + (q[j + 1] - q[j]) * (f - j); s = 1 if r.uniform() < .5 else -1; L = r.uniform(.10, .24) * (1.15 - .5 * t); b = egrilik(r, p, rot('z', -s * r.uniform(.35, .9)) @ nz(q[j + 1] - q[j]) + np.array([0, 0, r.uniform(-.5, .6)]), L, 4, .10, up=-.1); m = int(L * 300); pn = pk and t > .42
            for u in range(m): f = (u + .5) / m * 4; j2 = min(int(f), 3); pp = b[j2] + (b[j2 + 1] - b[j2]) * (f - j2); o = nz(r.normal(0, 1, 3)) * r.uniform(.004, .013); K.tola(pp, pp + o, .0042, .0036, (np.array((222, 146, 170)) if pn else np.array((126, 144, 96))) * r.uniform(.75, 1.12))
    return K
def qamish(r):
    K = Kanva(1.5, 2.3)
    for i in range(46):
        x = r.uniform(-.62, .62); H = r.uniform(1.3, 2.05); q = egrilik(r, (x, 0, r.uniform(-.2, .2)), (r.normal(0, .07), 1, 0), H, 8, .03); gr = r.uniform() < .62; c = np.array((132, 142, 72) if gr else (176, 158, 100)) * r.uniform(.8, 1.1); K.egri(q, .0055, .003, c)
        for j in range(5):
            t = .15 + .15 * j + r.uniform(-.04, .04); p = q[min(7, int(t * 8))]; s = 1 if r.uniform() < .5 else -1; L = r.uniform(.35, .65); lf = egrilik(r, p, (s * r.uniform(.35, .7), 1, r.uniform(-.3, .3)), L, 7, .05, up=-1.3); [K.tola(lf[k], lf[k + 1], .0085 * (1 - k / 7) + .0012, .0085 * (1 - (k + 1) / 7) + .0012, c * r.uniform(.9, 1.12)) for k in range(7)]
        if r.uniform() < .55:
            for k in range(46): f = r.uniform(0, 1); p = q[-1] + np.array([0, -.03 + f * .22, 0]); K.tola(p, p + np.array([r.normal(0, .035) * (1.1 - f) + .02, r.uniform(.02, .06), r.normal(0, .02)]), .0032, .0015, np.array((156, 118, 84)) * r.uniform(.8, 1.2))
    return K
def paporot(r): # bitta barg (vayya)
    K = Kanva(.46, 1.05); ax = egrilik(r, (0, 0, 0), (.02, 1, 0), .98, 12, .015); K.egri(ax, .0050, .0016, (120, 112, 58)); n = 19
    for i in range(n):
        t = .10 + .885 * i / n; f = t * 12; j = min(int(f), 11); p = ax[j] + (ax[j + 1] - ax[j]) * (f - j); L = .262 * min(1, (t / .22) ** .6) * (1 - t) ** .86 + .012
        for s in (-1, 1):
            q = egrilik(r, p, (s * 1., .30 + .35 * t, r.uniform(-.12, .1)), L, 5, .03, up=.1); K.egri(q, .0020, .0009, (112, 126, 58)); m = max(3, int(L / .0092)); cb = np.array((104, 142, 54)) * r.uniform(.86, 1.12)
            for u in range(m):
                f = (u + .6) / m * 5; j2 = min(int(f), 4); pp = q[j2] + (q[j2 + 1] - q[j2]) * (f - j2); d = nz(q[j2 + 1] - q[j2]); a1 = math.atan2(-d[0], d[1])
                for sg in (-1, 1): barg(K, 'par', pp, a1 - sg * 1.15, (.0195 * (1 - .66 * u / m) + .003) * (.62 + .5 * (1 - t)), r, cb * r.uniform(.90, 1.08) * (.62 + .46 * min(1, 1.6 * u / m)), tilt=r.normal(0, .12), roll=0, fold=.2, curl=.4)
    return K
def dasta(D, r, wm, n, sc, up=0., tol=0.): # uzoq daraja: shodalardan yig'ilgan katta tutam (bargi kichik bo'lib qoladi)
    z = np.full((S, S), -1e9); c = np.zeros((S, S, 3)); nn = np.zeros((S, S, 3)); L = []
    for i in range(n): a = i * 2.39996 + r.uniform(-.3, .3); ro = math.sqrt((i + .5) / n); L.append((ro, a))
    for ro, a in L:
        an = math.atan2(math.sin(a), math.cos(a)) * (1 - up) if ro > .25 else r.uniform(-1, 1) * 3 * (1 - up); s = sc * r.uniform(.85, 1.15); fl = r.uniform(.72, 1); cx, cy = .5 + math.sin(a) * ro * .26, .5 + math.cos(a) * ro * .26 - tol * .1; W = int(S * s); yy, xx = np.mgrid[0:S, 0:S]; X, Y = (xx / S - cx) / s, ((1 - yy / S) - cy) / s; ca, sa = math.cos(an), math.sin(an); u, v = (X * ca - Y * sa) / fl, X * sa + Y * ca; v = v + .42; m = (np.abs(u) < .49) & (v > .01) & (v < .99); ui, vi = np.clip(((u + .5) * C).astype(int), 0, C - 1), np.clip(((1 - v) * C).astype(int), 0, C - 1); al = D['a'][vi, ui] > 118; dz = D['z'][vi, ui] * s * .8 + (1 - ro * ro) * .30 + r.uniform(0, .06) + (v - .5) * .12; k = m & al & (dz > z); z[k] = dz[k]; g = r.uniform(.90, 1.08); c[k] = D['c'][vi, ui][k] * g; q = D['n'][vi, ui]; Nx, Ny = q[..., 0] * ca + q[..., 1] * sa, -q[..., 0] * sa + q[..., 1] * ca; sn, cs = math.sin(a), math.cos(a); nn[k] = np.stack([Nx + sn * ro * .7, Ny + cs * ro * .7, q[..., 2]], -1)[k]
    K = Kanva(1., 1.); K.z = np.where(z > -1e8, z * .16, -1e9).ravel().astype(np.float32); K.c = c.reshape(-1, 3).astype(np.float32); nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-9; K.n = nn.reshape(-1, 3).astype(np.float32); return K.tugat()
KAT = ['chinor', 'terak', 'gul', 'buta', 'tol', 'qaragay', 'archa', 'saksovul', 'yulgun', 'qamish', 'yongoq', 'qayin', 'paporot', 'chinorF', 'terakF', 'gulF', 'tolF', 'yongoqF', 'qayinF', 'butaF']
def yasa(k):
    r = np.random.default_rng(sum(map(ord, k)) * 7 + 5)
    if k == 'chinor': return shoda(r, 'chinor', 1.35, 1.45, (112, 142, 54), .190, 12, .056, 1., .008, droop=.25, pet=.30, side=.40, tl=.5).tugat()
    if k == 'terak': return shoda(r, 'terak', .92, 1.10, (104, 140, 54), .080, 15, .0215, .85, .006, droop=.05, pet=.45, side=.42, tl=.55).tugat()
    if k == 'buta': return shoda(r, 'orik', .85, 1.0, (100, 126, 56), .061, 16, .0185, 1., .0055, droop=-.05, pet=.14, side=.46, tl=.5).tugat()
    if k == 'qayin': return shoda(r, 'qayin', .95, 1.10, (118, 150, 60), .058, 17, .0195, 1., .0045, droop=.55, pet=.36, side=.46, tl=.55, col2=(98, 66, 52)).tugat()
    if k == 'tol': # osilgan novdalar: katak tepasi pastga qaraydi
        K = Kanva(.90, 2.0)
        for i in range(15):
            q = egrilik(r, (r.uniform(-.33, .33), 0, r.uniform(-.1, .1)), (r.normal(0, .06), 1, 0), r.uniform(1.25, 1.9), 9, .035); K.egri(q, .0035, .0016, (150, 142, 70)); n = 62
            for j in range(n): f = (j + r.uniform()) / n * 8.99; m = int(f); p = q[m] + (q[m + 1] - q[m]) * (f - m); barg(K, 'tol', p, (1 if j % 2 else -1) * r.uniform(.12, .62), r.uniform(.075, .115), r, rang(r, (136, 160, 74), .10), tilt=r.normal(0, .35), roll=r.normal(0, .7), fold=.4, curl=r.uniform(0, .6))
        return K.tugat()
    if k in ('yongoq', 'gul', 'qaragay', 'archa', 'saksovul', 'yulgun', 'qamish', 'paporot'): return globals()[k](r).tugat()
    return None
if __name__ == '__main__':
    OUT = sys.argv[1]
    with ProcessPoolExecutor(4) as ex:
        near = dict(zip(KAT, ex.map(yasa, KAT))); FAR = dict(chinorF=('chinor', 13, .50, 0, 0), terakF=('terak', 15, .46, .55, 0), gulF=('gul', 14, .46, 0, 0), tolF=('tol', 9, .62, 1., 0), yongoqF=('yongoq', 13, .50, 0, 0), qayinF=('qayin', 15, .46, .2, 0), butaF=('buta', 14, .48, .5, 0)); J = {k: ex.submit(dasta, near[v[0]], np.random.default_rng(len(k) * 31 + v[1]), 1., v[1], v[2], v[3], v[4]) for k, v in FAR.items()}
        for k, j in J.items(): near[k] = j.result()
    A = np.zeros((C * 4, C * 5, 4), np.uint8); N = np.zeros((C * 4, C * 5, 3), np.uint8)
    for i, k in enumerate(KAT): d = near[k]; y, x = divmod(i, 5); sl = np.s_[y * C:(y + 1) * C, x * C:(x + 1) * C]; A[sl] = np.dstack([d['c'], d['a']]).clip(0, 255).round().astype(np.uint8); N[sl] = np.dstack([d['n'][..., 0] * 127 + 127.5, d['n'][..., 1] * 127 + 127.5, d['ao'] * 255]).clip(0, 255).round().astype(np.uint8); print(k, 'qoplash %.2f' % (d['a'].mean() / 255), 'rang', d['c'][d['a'] > 200].mean(0).round().astype(int).tolist(), 'ao %.2f' % d['ao'][d['a'] > 200].mean(), flush=True)
    im = Image.fromarray(A, 'RGBA'); im.save(OUT + '/leaf_a.webp', quality=84, method=5, exact=True); Image.fromarray(N).resize((C * 5 // 2, C * 2), Image.BOX).save(OUT + '/leaf_n.jpg', quality=88); import os; print({f: os.path.getsize(OUT + '/' + f) // 1000 for f in ('leaf_a.webp', 'leaf_n.jpg')}, 'KB')
    if len(sys.argv) > 2: bg = Image.new('RGBA', im.size, (120, 150, 190, 255)); bg.alpha_composite(im); bg.convert('RGB').resize((1750, 1400), Image.LANCZOS).save(sys.argv[2], quality=90)
