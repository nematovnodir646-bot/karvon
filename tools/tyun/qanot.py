# Qanotlar: lab (yukxona qirrasidagi past lab), sport (ikki oyoqli past qanot), GT (oqqush bo'yinli baland qanot). Faqat o'ng yarmi (z >= 0), chapi o'yinda ko'zguda
from yuk import *; from asbob import *
from scipy.ndimage import gaussian_filter1d as gf, median_filter as md
# material: 0 kuzov bo'yog'i, 1 asosiy pardoz (karbon/bo'yoq/urg'u/qora), 2 karbon, 3 xira qora, 4 yaltiroq qora, 5 alyuminiy, 6 bolt, 7 urg'u
TOMLI = ('arslon', 'chavandoz', 'furgon', 'brabus') # qanot tomga o'rnatiladi
class Kuz:
    def __init__(s, m): s.m = m; P = m.M['kuzov'][0]; s.x0, s.x1 = float(P[:, 0].min()), float(P[:, 0].max()); s.y0 = float(P[:, 1].min())
    def ust(s, x, z, y=3.): x, z = np.broadcast_arrays(np.asarray(x, 'f8'), np.asarray(z, 'f8')); t = s.m.ot(np.stack([x.ravel(), np.full(x.size, y), z.ravel()], 1), [0, -1, 0], ('kuzov', 'oyna')); return (y - t).reshape(x.shape)
    def tag(s, x, z): x, z = np.broadcast_arrays(np.asarray(x, 'f8'), np.asarray(z, 'f8')); t = s.m.ot(np.stack([x.ravel(), np.full(x.size, -1.), z.ravel()], 1), [0, 1, 0], ('kuzov', 'oyna')); return (-1 + t).reshape(x.shape)
    def yon(s, x, y, z=1.8): x, y = np.broadcast_arrays(np.asarray(x, 'f8'), np.asarray(y, 'f8')); t = s.m.ot(np.stack([x.ravel(), y.ravel(), np.full(x.size, z)], 1), [0, 0, -1], ('kuzov', 'oyna')); return (z - t).reshape(x.shape)
    def orqa(s, y, z): y, z = np.broadcast_arrays(np.asarray(y, 'f8'), np.asarray(z, 'f8')); t = s.m.ot(np.stack([np.full(y.size, -4.), y.ravel(), z.ravel()], 1), [1, 0, 0], ('kuzov', 'oyna')); return (-4 + t).reshape(y.shape)
    def kesim(s, z, xa=-.9, n=420): # orqa tomonning ustki profili: (x, y), oldindan orqaga, so'ng orqa yuzadan pastga
        x = np.linspace(xa, s.x0 - .01, n); y = s.ust(x, z); ok = np.isfinite(y) & (y > .3); p = np.stack([x[ok], y[ok]], 1); return p
    def qirra(s, z, b=45, xa=-.9): # yukxona (yoki tom) orqa qirrasi: b burchakdagi eng chekka nuqta
        p = s.kesim(z, xa); d = A([-np.cos(np.radians(b)), np.sin(np.radians(b))]); return p[np.argmax(p @ d)] if len(p) > 3 else A([0., -9.])
def yoy(p): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
def qob(z, y): # simmetrik yuqori qobiq (chuqurliklar ustidan tortilgan ip)
    Z = np.concatenate([-z[::-1], z]); Y = np.concatenate([y[::-1], y]); H = []
    for p in sorted(zip(Z, Y)):
        while len(H) > 1 and (H[-1][0] - H[-2][0]) * (p[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (p[0] - H[-2][0]) >= 0: H.pop()
        H.append(p)
    H = A(H); return np.interp(z, H[:, 0], H[:, 1])
SPORT = dict(mistral=dict(xw=-2.02)) # past sport qanotning joyi
LAB = dict(mistral=dict(zm=.90, b=62, qiya=9, tush=.2), brabus=dict(zm=.62), chiron=dict(zm=.90, b=62, qiya=9, tush=.2), svj=dict(zm=.84), t4=dict(kop=.62, zm=.90, qiya=4), agera=dict(kop=.62, zm=.86), chavandoz=dict(h=.034, L=.12, tush=.05), arslon=dict(h=.035, L=.12, tush=.05), furgon=dict(h=.035, L=.12, tush=.05), m3=dict(b=50))
def lab(k, h=.040, L=.105, e=.016, zm=1.05, b=45, mat=1, n=37, kop=.35, tush=.085, qiya=1.1): # orqa qirra bo'ylab past lab; kop: chuqur joyda ko'prik bo'lib ko'tarilishi
    zz = np.linspace(0, zm, 75); Q = A([k.qirra(q, b) for q in zz]); X = md(Q[:, 0], 7, mode='nearest'); Y = md(Q[:, 1], 7, mode='nearest'); dz = zz[1]; bad = (np.abs(np.gradient(Y, dz)) > qiya) | (np.abs(np.gradient(X, dz)) > qiya * 1.55) | (Y < Y[:12].max() - tush) | (Q[:, 1] < 0); bad &= zz > .22; i = np.argmax(bad) if bad.any() else len(zz); zz, X, Y = zz[:i], X[:i], Y[:i]; zm = zz[-1]; X, Y = (gf(q, 2.6, mode='nearest') for q in (X, Y)); X = np.minimum(X, 0); Yq = lerp(Y, qob(zz, Y), kop)
    z = zm * np.sin(np.linspace(0, 1, n) * np.pi / 2) ** .9; X, Y, Yq = (np.interp(z, zz, q) for q in (X, Y, Yq)); S = []; m = 12
    for i, q in enumerate(z):
        p = k.kesim(q); j = np.argmin(np.abs(p[:, 0] - X[i]) + 3 * np.maximum(0, np.abs(p[:, 1] - Y[i]) - .05)); a = yoy(p[:j + 1]); w = np.sqrt(np.clip(1 - (q / zm) ** 5, 0, 1)); hh = h + (Yq[i] - Y[i]); l = min((L + 1.1 * (Yq[i] - Y[i])) * (.35 + .65 * w), a[-1] * .9); u = np.linspace(0, 1, m); s = a[-1] - l * (1 - u); D = np.stack([np.interp(s, a, p[:j + 1, 0]), np.interp(s, a, p[:j + 1, 1])], 1); D[:, 1] = gf(D[:, 1], 1.2, mode='nearest')
        H = hh * w + .0015; up = D + np.stack([-(e + .25 * (hh - h)) * w * u ** 2, .0012 + H * u ** 2.2], 1); tip = up[-1]; E = D[-1] # uchi: yumaloq qirra, keyin tagidan kuzovga
        bk = A([[tip[0] - .0022, tip[1] - .0018], [tip[0] - .0016, tip[1] - .0052], [lerp(tip[0], E[0], .5) + .0015, lerp(tip[1], E[1], .55) - .004], [E[0] + .001, E[1] - .010 * w - .002], [E[0] + .02, E[1] - .016], [D[m // 2, 0], D[m // 2, 1] - .012], [D[0, 0] + .001, D[0, 1] - .006]]); c = np.concatenate([up, bk]); S.append(np.column_stack([c, np.full(len(c), q)]))
    S = A(S); S[..., :2] = gf(S[..., :2], .8, axis=0, mode='nearest'); T = loft(S, (0, 1)); t = Toplam(); t.q(T, mat, 32); t.info = dict(z=round(float(zm), 3), E=[round(float(X[0]), 3), round(float(Y[0]), 3)], kop=round(float((Yq - Y).max()), 3)); return t
def tig(zs, c, tc=.115, m=.060, dy=lambda z: 0 * z, bur=lambda z: 0 * z, n=26, gur=.010, zb=0., np_=20, dx=lambda z: 0 * z): # tig': pivot (0,0) = kesimning 0,30 c nuqtasi, ustki yuzada
    z = np.linspace(zb, zs, n); S = []
    for q in z:
        ch = c(q) if callable(c) else c; p = profil(ch, tc, m, np_, .005); x, y = -(p[:, 0] - .30 * ch), p[:, 1]; y0 = np.interp(.30 * ch, p[:np_][::-1, 0], p[:np_][::-1, 1]); y = y - y0; a = np.radians(bur(q)); X = x * np.cos(a) + y * np.sin(a); Y = -x * np.sin(a) + y * np.cos(a); S.append(np.stack([X + dx(q), Y + dy(q), np.full(len(X), q)], 1))
    S = A(S); T = [loft(S, (0, 1))]
    if gur: # orqa qirradagi Gurney qanotchasi
        G = []
        for i, q in enumerate(z): t = S[i][0]; f = bir(S[i][0] - S[i][2]); u = A([-f[1], f[0], 0]) * np.sign(-f[0]); u = u if u[1] > 0 else -u; b = t - f * .001; G.append([b - u * .002, b - f * .003 - u * .002, b - f * .003 + u * gur, b + u * gur])
        T.append(loft(A(G), (0, 1)))
    return T, S
def aylantir(T, a, p=(0, 0)): c, s = np.cos(a), np.sin(a); Q = T.copy(); x, y = T[..., 0] - p[0], T[..., 1] - p[1]; Q[..., 0] = x * c - y * s + p[0]; Q[..., 1] = x * s + y * c + p[1]; return Q
def tovon(k, x, z, lx=.075, lz=.026, t=.006, mat=5): # kuzovga mos tag plitasi + 4 bolt
    u = np.linspace(-lx, lx, 7); v = np.linspace(-lz, lz, 4); Y = k.ust(x + u[:, None], z + v[None]); Y = gf(gf(Y, 1, axis=0, mode='nearest'), 1, axis=1, mode='nearest'); c = yumaloq([[-lx, -lz], [lx, -lz], [lx, lz], [-lx, lz]], .012, 4)
    from scipy.interpolate import RectBivariateSpline as RB
    f = RB(x + u, z + v, Y, kx=3, ky=3); g = lambda p: np.stack([x + p[:, 0], f.ev(x + p[:, 0], z + p[:, 1]) + p[:, 2], z + p[:, 1]], 1); T = plita(c, [0, 0, 0], [1, 0, 0], [0, 1, 0], t, .0018, egri=lambda p: g(np.stack([p[:, 0], p[:, 1], p[:, 2] + t * .35], 1))); B = []
    for a in (-.72, .72): 
        for b in (-.55, .55): p = A([[a * lx, b * lz, t * .85]]); q = g(p)[0]; e = 1e-3; n = bir(A([-(f.ev(q[0] + e, q[2]) - f.ev(q[0] - e, q[2])) / 2 / e, 1, -(f.ev(q[0], q[2] + e) - f.ev(q[0], q[2] - e)) / 2 / e]).astype('f8')); B.append(bolt(q, n, .0052, .0035))
    return T, np.concatenate(B), f
def yol(P, n=40): # silliq egri (Catmull-Rom) nuqtalar orqali
    from scipy.interpolate import splprep, splev
    P = np.asarray(P, 'f8'); tck, _ = splprep(P.T, s=0, k=min(3, len(P) - 1)); return np.stack(splev(np.linspace(0, 1, n), tck), 1)
def lenta(C, w): # markaz chizig'i (x,y) va yarim kenglik -> kontur
    C = np.asarray(C, 'f8'); t = bir(np.gradient(C, axis=0)); n = np.stack([-t[:, 1], t[:, 0]], 1); w = np.broadcast_to(np.asarray(w, 'f8'), (len(C),))[:, None]; return np.concatenate([C + n * w, (C - n * w)[::-1]])
def gt(k, zs=.82, c=.29, yw=None, xw=None, zl=.40, xb=None, uzun=.36, bal=.158, lx=.08): # GT qanot
    m = k.m; t = Toplam(); E = k.qirra(0); tom = m.n in TOMLI; roof = float(np.nanmax(md(k.ust(np.linspace(-1.2, .3, 40), 0), 5, mode='nearest'))); xw = (E[0] + (.10 if tom else .15)) if xw is None else xw; yw = (E[1] + .20 if tom else max(roof - .03, E[1] + .23)) if yw is None else yw
    arch = lambda z: -.016 * (np.asarray(z) / zs) ** 2 + .004; bur = lambda z: 1.5 + 4.5 * ss(.25, .75, np.abs(z) / zs); T, S = tig(zs, lambda z: c * (1 + .05 * (1 - ss(.3, .8, abs(z) / zs))), dy=arch, bur=bur, n=22)
    for q in T: t.q(q + [xw, yw, 0], 1, 30, 1)
    # yon plita: yumaloq burchakli, tagida qirqimli, ikki tirqish
    y1, y0 = .048, .048 - bal; xa, xo = .30 * c + .035, -.70 * c - (uzun - c) + .01; P = yumaloq([[xa, y1 - .040], [xa - .085, y1 - .004], [xo, y1 + .012], [xo - .012, y0 + .075], [xo + .085, y0 + .012], [xa - .105, y0], [xa - .012, y0 + .052]], [.022, .06, .016, .03, .05, .05, .03], 6); hh = [yumaloq([[a, y1 - .028], [a - .014, y1 - .028], [a - .030, y1 - .012 - .0], [a - .016, y1 - .012]], .004, 3) for a in (xo + .115, xo + .085, xo + .055)]
    t.q(plita(P, [xw, yw + float(arch(zs)), zs + .003], [1, 0, 0], [0, 1, 0], .0065, .0016, hh), 1, 30, 1); 
    for a, b in ((.02, -.012), (-.09, -.010)): t.q(bolt(A([xw + a, yw + b + float(arch(zs)), zs + .0062]), A([0, 0, 1.]), .0055, .003), 6, 30, 1, 0)
    # oqqush bo'yni: kuzovdan ko'tarilib, tig'ning old qirrasidan aylanib ustiga o'rnashadi
    al = .30 * c; xb = xw + (.03 if tom else .05) if xb is None else xb; yb = float(k.ust(xb, zl)); sl = float(k.ust(xb + .05, zl) - k.ust(xb - .05, zl)) / .1; ya = yw + float(arch(zl)); f = xw + al + .055; H = ya - yb
    C = yol([[xb, yb - .004], [xb + (f - xb) * .55, yb + H * .33], [f, yb + H * .74], [f - .012, ya + .030], [xw + al * .55, ya + .046], [xw + .005, ya + .020], [xw - .045, ya + .004]], 46) if H > .16 else yol([[xb, yb - .004], [f, yb + H * .45], [f - .008, ya + .026], [xw + al * .55, ya + .042], [xw + .005, ya + .019], [xw - .045, ya + .004]], 40)
    u = np.linspace(0, 1, len(C)); wd = lerp(.036, .0165, ss(0, .55, u)) * (1 + .15 * ss(.8, 1, u)); O = lenta(C, wd); O[0, 1] = O[0, 1]; hl = []; s = yoy(C)
    for q, r in ((.13, .0150), (.24, .0125), (.345, .0105)): i = np.argmin(np.abs(s / s[-1] - q)); a = np.linspace(0, 2 * np.pi, 17)[:-1]; hl.append(C[i] + r * np.stack([np.cos(a), np.sin(a)], 1))
    t.q(plita(O, [0, 0, zl], [1, 0, 0], [0, 1, 0], .009, .0018, hl), 5, 30); Tt, B, _ = tovon(k, xb, zl, lx, .030, .007); t.q(Tt, 5, 30); t.q(B, 6, 30, 0, 0)
    for a in (.006, -.030): t.q(bolt(A([xw + a, ya + (.0225 if a > 0 else .0085), zl + .0048]), A([0, 0, 1.]), .0050, .003), 6, 30, 0, 0); 
    t.info = dict(pv=[xw, yw], zs=zs, E=E.tolist(), yb=yb); return t
def sport(k, zs=None, c=.215, yw=None, xw=None, zl=.46): # past sport qanot: uchlari pastga egilgan tig', ikki qanotsimon oyoq
    m = k.m; t = Toplam(); E = k.qirra(0); tom = m.n in TOMLI; El = k.qirra(zl); hw = .5 * (m.zt[1] + .9) if zs is None else zs; zs = min(.80, hw - .13) if zs is None else zs; xw = (E[0] + .115) if xw is None else xw
    arch = lambda z: -.004 * (np.asarray(z) / zs) ** 2 - .050 * ss(.80, 1.02, np.abs(z) / zs); ch = lambda z: c * (1 - .16 * ss(.55, 1, abs(z) / zs)); gz, gx = np.meshgrid(np.linspace(0, zs, 25), np.linspace(xw - .7 * c, xw + .3 * c, 9), indexing='ij'); q = k.ust(gx, gz); q = np.where(np.isfinite(q), q, 0) - arch(gz); yw = max(E[1] + (.12 if tom else .135), float(q.max()) + .075) if yw is None else yw; T, S = tig(zs, ch, .125, .050, arch, lambda z: 3. + 2 * ss(.4, 1, np.abs(z) / zs), 26, .006, dx=lambda z: .020 * ss(.3, 1, np.abs(z) / zs))
    for q in T: t.q(q + [xw, yw, 0], 1, 30, 1)
    # oyoq: kesimi tomchi, yuqoriga torayadi, orqaga egilgan
    xb = xw + .055; pr = profil(1., .15, 0., 14, .02); pr = np.stack([.5 - pr[:, 0], pr[:, 1]], 1); yb = float(k.ust(xb, zl)); ya = yw + float(arch(zl)) - .012; S = []
    for u in np.linspace(0, 1, 9): w = lerp(.150, .085, ss(0, .8, u)); th = lerp(.030, .020, u) / .15; x = lerp(xb, xw - .012, u ** 1.3); q = pr * [w, w * 1.0]; z = zl + q[:, 1] * (th * .15 / w / .15 * .9); X = x + q[:, 0]; Y = lerp(k.ust(X, z) - .006, np.full(len(X), ya), u) if u < 1 else np.full(len(X), ya); S.append(np.stack([X, Y, z], 1))
    t.q(loft(A(S), (0, 1)), 4, 40); t.info = dict(pv=[xw, yw], zs=zs, E=E.tolist()); return t
def kozgu(M): V, N, C, I = M; return np.concatenate([V, V * [1, 1, -1]]), np.concatenate([N, N * [1, 1, -1]]), np.concatenate([C, C]), np.concatenate([I, I[:, ::-1] + len(V)])
KR = A([0, 4, 4, 2, 1, 3, 3, 5], 'f4')
def korish(t): V, N, C, I = kozgu(t.yig()); return [(V, N, np.ones(len(V)), I, KR[C & 7])]
