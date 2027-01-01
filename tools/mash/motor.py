# kuch qismi: dvigatel, uzatmalar qutisi, vallar, chiqarish, sovitish. Mashina koordinatasi: x oldinga, y tepaga, z o'ngga
# python motor.py <mashina>  ->  mot_<mashina>.pkl (V,N,C,I,A)
from yasa import *; import pickle, time
D = 'ish/work/mash/'
X_, Y_, Z_ = np.eye(3)
class Loc: # joylashtirilgan yig'uvchi: mahalliy (x, u, w) -> mashina
    def __init__(s, q, R=None, t=(0, 0, 0), mz=1): s.q, s.R, s.t, s.m = q, np.eye(3) if R is None else nv(R), nv(t), mz
    def __call__(s, m, cls):
        P = tri(m).astype('f8') if isinstance(m, MF) else np.asarray(m, 'f8')
        if s.m < 0: P = P * [1, 1, -1]; P = P[:, ::-1]
        s.q((P @ s.R.T + s.t).astype('f4'), cls); return s
    def p(s, a): return (nv(a) * [1, 1, s.m]) @ s.R.T + s.t
def quvur(q, P, r, cls, n=14, k=8, caps=True): P = nv(P); q(sweep(spl(P, k) if len(P) > 2 else np.linspace(P[0], P[1], 3), r if np.isscalar(r) else np.interp(np.linspace(0, 1, (len(P) - 1) * k + 1 if len(P) > 2 else 3), np.linspace(0, 1, len(r)), r), n, caps=caps), cls)
def boltlar(q, L, d, r=.0062, h=.007, cls='SH'): d = nv(d); [q(cyl(nv(p), nv(p) + d * h, r, n=6), cls) for p in L]
def shkiv(q, c, r, w, ax=(1, 0, 0), cls='SH', hub='EN', ari=5): # tasma shkivi
    c, ax = nv(c), nv(ax); F = fr(ax); g = [(0, -w / 2), (r * .55, -w / 2), (r * .6, -w * .15), (r * .84, -w * .15), (r * .86, -w / 2), (r, -w / 2)]; z = np.linspace(-w * .42, w * .42, ari * 2 + 1); g += [(r - (.0025 if i % 2 else 0), a) for i, a in enumerate(z)]; g += [(r, w / 2), (r * .86, w / 2), (r * .84, w * .15), (r * .6, w * .15), (r * .5, w / 2 + .004), (0, w / 2 + .004)]; q(lathe(g, 36) @ F.T + c, cls); q(cyl(c, c + ax * (w / 2 + .012), r * .22, n=6), hub)
def tasma(q, x, L, w=.024, t=.004, cls='RB2'): # shkivlar (z,y,r) atrofida tarang tasma
    from scipy.spatial import ConvexHull; a = np.linspace(0, 2 * np.pi, 64, endpoint=False); P = np.concatenate([np.stack([z + (r + t / 2) * np.cos(a), y + (r + t / 2) * np.sin(a)], 1) for z, y, r in L]); h = P[ConvexHull(P).vertices]; e = np.roll(h, -1, 0) - np.roll(h, 1, 0); n = np.stack([e[:, 1], -e[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); m = len(h)
    G = np.stack([np.concatenate([np.full((m, 1), x + sx * w / 2), (h + n * so * t / 2)[:, ::-1]], 1) for sx, so in ((-1, 1), (1, 1), (1, -1), (-1, -1))], 1); H = np.roll(G, -1, 0); P = []
    for i in range(4): j = (i + 1) % 4; P += [np.stack([G[:, i], G[:, j], H[:, j]], 1), np.stack([G[:, i], H[:, j], H[:, i]], 1)]
    q(np.concatenate(P), cls)
def turbo(q, c, ax, rot_=0., s=1., tw=1, act=True): # ax: kompressor tomoni; rot_: chiqish burchagi
    F = fr(ax) @ rot('z', rot_); L = Loc(q, F * s, c); t = np.linspace(0, 1, 40)
    def ulit(z, r0, r1, R, cls, out=.055, d=1): a = d * t * 5.9; r = r0 + (r1 - r0) * t ** .8; rho = R + r * .55; P = np.stack([rho * np.cos(a), rho * np.sin(a), np.full(40, z)], 1); T = P[-1] - P[-2]; T /= np.linalg.norm(T); P = np.concatenate([P, P[-1] + T * np.linspace(.01, out, 5)[:, None]]); L(sweep(P, np.concatenate([r, np.full(5, r1)]), 16), cls); e = P[-1]; L(cyl(e - T * .012, e, r1 * 1.28, n=20), cls); return L.p(e), F @ T
    o1 = ulit(.030, .011, .0235, .036, 'EP', d=tw); L(cyl([0, 0, .012], [0, 0, .046], .046, .040, 36), 'EP'); L(lathe([(.0, .052), (.024, .052), (.029, .060), (.029, .092), (.034, .098), (.034, .104), (.029, .104), (.026, .070), (.010, .064), (.0, .064)], 32), 'EP')
    for i in range(6): a = i * np.pi / 3; L(cyl([.043 * np.cos(a), .043 * np.sin(a), .004], [.043 * np.cos(a), .043 * np.sin(a), .013], .0042, n=6), 'SH')
    L(lathe([(0, -.030), (.040, -.030), (.040, -.022), (.026, -.018), (.026, .004), (.046, .006), (.046, .013), (0, .013)], 32), 'EN'); L(cyl([.0, .016, -.006], [.0, .052, -.006], .0085, n=14), 'EN'); L(cyl([.0, -.016, -.006], [.0, -.045, -.006], .010, n=14), 'EN')
    o2 = ulit(-.050, .013, .0255, .036, 'ET', .045, -tw); L(cyl([0, 0, -.070], [0, 0, -.030], .043, n=36), 'ET'); L(cyl([0, 0, -.094], [0, 0, -.066], .033, n=28), 'ET'); L(cyl([0, 0, -.098], [0, 0, -.090], .043, n=28), 'ET')
    if act: L(lathe([(0, .0), (.022, .0), (.026, .006), (.026, .030), (.020, .038), (0, .038)], 24) + np.array([-.082, .0, .018]), 'EP'); L(cyl([-.082, 0, .018], [-.070, 0, -.055], .0032, n=8), 'SH'); L(box([-.055, 0, -.056], (.036, .008, .008)), 'SH')
    return dict(ki=L.p([0, 0, .104]), ka=nv(ax) / np.linalg.norm(ax), ko=o1[0], kd=o1[1], ti=o2[0], td=o2[1], to=L.p([0, 0, -.098]), ta=-nv(ax) / np.linalg.norm(ax))
def bosh(L, xs, w, d0, h=.105, hc=.050, cov='EV', coil=True, flg=None, port=.021, vv=1): # silindrlar kallagi: xs silindr markazlari
    a, b = xs[0] - .075, xs[-1] + .075; c = (a + b) / 2; l = b - a; L(box([c, d0 + .001, 0], (l + .006, .003, w + .006)), 'SH'); m = box([c, d0 + h / 2, 0], (l, h, w), bev=.006)
    for x in np.linspace(a + .03, b - .03, len(xs) * 2 + 1): m = m - box([x, d0 + h * .45, w / 2], (.022, h * .55, .010)) - box([x, d0 + h * .45, -w / 2], (.022, h * .55, .010))
    L(m, 'EN'); z = w * .27; P = [(-w * .49, 0), (w * .49, 0), (w * .49, hc * .38), (w * .40, hc * .86), (w * .30, hc), (w * .16, hc * .94), (w * .10, hc * .66), (-w * .10, hc * .66), (-w * .16, hc * .94), (-w * .30, hc), (-w * .40, hc * .86), (-w * .49, hc * .38)]
    body = at(prism(P, l - .012), np.stack([[0, 0, -1.], [0, 1., 0], [1., 0, 0]], 1), [c, d0 + h, 0]); body = MF.batch_boolean([body, *[box([x, d0 + h + hc * .99, s * z], (.007, hc * .05, w * .24)) for x in np.linspace(a + .04, b - .04, len(xs) * 3) for s in (1, -1)]], __import__('manifold3d').OpType.Add); L(body, cov); L(box([c, d0 + h + .004, 0], (l - .002, .008, w * 1.02), bev=.002), cov)
    boltlar(L, [(x, d0 + h + .008, s * w * .497) for x in np.linspace(a + .02, b - .02, len(xs) + 2) for s in (1, -1)], Y_, .0048, .008)
    if coil:
        for x in xs: L(box([x, d0 + h + hc * .66 + .012, 0], (.040, .026, w * .17), bev=.004), 'MB'); L(box([x + .012, d0 + h + hc * .66 + .017, w * .07], (.018, .014, .020), bev=.002), 'RB2'); boltlar(L, [(x - .015, d0 + h + hc * .66 + .024, 0)], Y_, .004, .005)
    if vv:
        for s in (1, -1): L(cyl([b - .004, d0 + h * .86, s * z], [b + .020, d0 + h * .86, s * z], .043, .040, 32), 'EN'); L(cyl([b + .018, d0 + h * .86, s * z], [b + .028, d0 + h * .86, s * z], .017, n=20), 'EP'); boltlar(L, [(b + .018, d0 + h * .86 + .032 * np.sin(t), s * z + .032 * np.cos(t)) for t in np.arange(5) * 1.2566], X_, .004, .005)
    return a, b
def blok(L, xs, w, d0, skirt=.0): # silindrlar bloki (bir qator): tepasi d0, pasti tirsakli val o'qi
    a, b = xs[0] - .078, xs[-1] + .078; c = (a + b) / 2; l = b - a; m = uni(box([c, d0 * .62, 0], (l, d0 * .76, w), bev=.005), *[cyl([x, d0 * .36, 0], [x, d0 * .97, 0], w * .53, n=28) for x in xs]); m = m ^ box([c, d0 / 2, 0], (l, d0 * 2, w * 1.10)); L(m, 'EN')
    for x in (xs[:-1] + xs[1:]) / 2:
        for s in (1, -1): L(cyl([x, d0 * .62, s * w * .47], [x, d0 * .62, s * w * .522], .017, n=18), 'EP')
    for s in (1, -1): L(box([c, d0 * .86, s * w * .515], (l * .96, .014, .012), bev=.003), 'EN')
def quti(q, x0, x1, y, R, cls='EN', z=0, rib=9, sump=True, taper=.72): # uzatmalar qutisi: x0 dvigatel tomoni, x1 orqa/old uchi
    s = np.sign(x1 - x0); l = abs(x1 - x0); c = nv([0, y, z]); f = lambda k: c + X_ * (x0 + s * l * k); m = uni(cyl(f(0), f(.03), R[0] * 1.06, n=40), cyl(f(.02), f(.22), R[0], R[0] * .84, 40), hull(cyl(f(.20), f(.30), R[0] * .84, n=36), cyl(f(.62), f(.70), R[0] * taper, n=36)), cyl(f(.68), f(.92), R[0] * taper * .92, R[0] * .46, 32), cyl(f(.90), f(1), R[0] * .36, n=24)); q(m, cls)
    for k in np.linspace(.30, .66, max(2, rib // 3)): r = np.interp(k, [.26, .68], [R[0] * .84, R[0] * taper * 1.01]); q(cyl(f(k) - X_ * .004, f(k) + X_ * .004, r + .003, n=36), cls)
    for t in np.arange(16) * np.pi / 8 + .2: r0, r1 = R[0] * .84, R[0] * taper; u = Y_ * np.sin(t) + Z_ * np.cos(t); q(hull(*[box(f(k_) + u * r_, (.006, .006, .006)) for k_, r_ in ((.24, r0 - .004), (.24, r0 + .008), (.67, r1 - .006), (.67, r1 + .005))]), cls)
    q(hull(cyl(f(.36) + [0, R[0] * .55, 0], f(.36) + [0, R[0] * .98, 0], R[0] * .40, n=26), cyl(f(.52) + [0, R[0] * .5, 0], f(.52) + [0, R[0] * .92, 0], R[0] * .36, n=26)), 'MB')
    boltlar(q, [f(.03) + R[0] * .98 * (Y_ * np.sin(t) + Z_ * np.cos(t)) for t in np.arange(12) * np.pi / 6], X_ * s, .006, .009)
    if sump: q(box(f(.45) - Y_ * R[0] * .74, (l * .46, R[0] * .34, R[0] * 1.15), bev=.008), cls); [q(box(f(.45) + [k, -R[0] * .92, 0], (.006, .012, R[0] * 1.05)), cls) for k in np.linspace(-l * .20, l * .20, 10)]; q(cyl(f(.40) + [0, -R[0] * .5, R[0] * .80], f(.40) + [0, -R[0] * .5, R[0] * 1.02], .030, n=24), 'EP')
def diff(q, c, R=.105, side=.16, cls='EN', inx=1, rib=True): # bosh uzatma va differensial
    c = nv(c); m = uni(ball(c, R, 32) ^ box(c, (R * 1.7, R * 2, R * 1.75)), cyl(c, c + X_ * inx * R * 1.75, R * .62, R * .42, 28), cyl(c - Z_ * side, c + Z_ * side, R * .46, n=28), cyl(c - Z_ * side * .62, c + Z_ * side * .62, R * .74, R * .74, 32)); q(m, cls); [q(cyl(c + Z_ * s * side, c + Z_ * s * (side + .014), R * .56, n=28), 'SH') for s in (1, -1)]
    if rib: [q(box(c + [0, k, 0], (R * 2.02, .005, R * 1.2)), cls) for k in np.linspace(-R * .62, R * .62, 7)]
    boltlar(q, [c - X_ * inx * R * .84 + R * .60 * (Y_ * np.sin(t) + Z_ * np.cos(t)) for t in np.arange(8) * np.pi / 4], -X_ * inx, .006, .008); return c + X_ * inx * R * 1.75
def val(q, a, b, r=.032, cls='SH', cv=True): # kardan vali
    a, b = nv(a), nv(b); d = (b - a) / np.linalg.norm(b - a); q(cyl(a + d * .05, b - d * .05, r, n=26), cls)
    for p, s in ((a, 1), (b, -1)): q(cyl(p, p + d * s * .020, r * 1.55, n=26), 'SH'); q(cyl(p + d * s * .018, p + d * s * .055, r * 1.25, r * 1.02, 24), 'RB2' if cv else 'SH'); boltlar(q, [p + d * s * .020 + r * 1.3 * (np.cross(d, Y_) * np.cos(t) + np.cross(d, np.cross(d, Y_)) * np.sin(t)) for t in np.arange(6) * np.pi / 3], d * s, .005, .006)
def radiator(q, c, s, R=None, tank=.03, fan=0, core='MG', x=0): # s: (qalinlik, balandlik, en); mahalliy x - qalinlik
    L = Loc(q, R, c); L(box([0, 0, 0], (s[0] * .8, s[1], s[2] - 2 * tank)), core)
    for k in (1, -1): L(box([0, 0, k * (s[2] / 2 - tank / 2)], (s[0] * 1.15, s[1] * 1.02, tank), bev=.005), 'EP'); L(box([0, k * s[1] / 2, 0], (s[0] * 1.05, .010, s[2])), 'EP')
    if fan:
        n = fan; w = (s[2] - 2 * tank) / n; r = min(w, s[1]) * .46; x0 = -s[0] * .5 - .022; sh = box([x0, 0, 0], (.030, s[1] * .98, s[2] - 2 * tank), bev=.004)
        for i in range(n): z = (i - (n - 1) / 2) * w; sh = sh - cyl([x0 - .03, 0, z], [x0 + .03, 0, z], r, n=48)
        L(sh, 'MB')
        for i in range(n):
            z = (i - (n - 1) / 2) * w; L(cyl([x0 - .012, 0, z], [x0 + .012, 0, z], r * .30, n=28), 'MB'); L(lathe([(r * .94, -.010), (r * .97, -.010), (r * .97, .010), (r * .94, .010), (r * .94, -.010)], 48) @ fr(X_).T + nv([x0, 0, z]), 'MB')
            for j in range(7): a = j * 2 * np.pi / 7; u = nv([0, np.cos(a), np.sin(a)]); t = nv([0, -np.sin(a), np.cos(a)]); B = [u * r * k_ + t * (k2 * wd + k_ * r * .22) + X_ * k2 * .007 for k_, wd in ((.28, r * .13), (.65, r * .20), (.95, r * .17)) for k2 in (1, -1)]; L(uni(*[hull(*[ball(nv([x0, 0, z]) + p, .0018, 6) for p in B[i_:i_ + 4]]) for i_ in (0, 2)]), 'MB')
def glush(q, c, s, cls='EH', n=40, rib=True, R=None): # tovush so'ndirgich: oval kesimli
    c = nv(c); a = np.linspace(0, 2 * np.pi, n, endpoint=False); e = 2.6; P = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / e) * s[0] / 2, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / e) * s[1] / 2], 1); L = Loc(q, R, c); L(prism(P, s[2], .012), cls); zz = np.array([-.5, .5]) * (s[2] - .02); [L(prism(P * 1.03, .010).translate([0, 0, z]), cls) for z in (*zz, *(np.linspace(-.25, .25, 3) * s[2] if rib else ()))]
def krest(q, L, r, cls='AR', n=14): [q(rod(a, b, r, n=n), cls) for a, b in L]
def yozuv(q, txt, c, ex, ey, h, d=.0014, cls='EP', w='heavy'): # qabartma yozuv: ex o'ngga, ey tepaga
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; tp = TextPath((0, 0), txt, size=1, prop=FontProperties(family='DejaVu Sans', weight='bold')); P = [p for p in tp.to_polygons() if len(p) > 3]; ar = lambda p: ((p[:, 0] * np.roll(p[:, 1], -1)) - (np.roll(p[:, 0], -1) * p[:, 1])).sum() / 2; P = [p[:-1] if np.allclose(p[0], p[-1]) else p for p in P]; big = np.sign(ar(max(P, key=lambda p: abs(ar(p))))); m = CS([]) if 0 else None
    for p in P: p = p if big > 0 else p[::-1]; c_ = CS([p if ar(p) > 0 else p[::-1]]); m = c_ if m is None else (m + c_ if ar(p) > 0 else m - c_)
    b = m.bounds(); k = h / .73; m = m.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)).scale((k, k)).extrude(d); ex, ey = nv(ex), nv(ey); q(at(m, np.stack([ex, ey, np.cross(ex, ey)], 1), c), cls)
def reyka(q, x, y, z, r=.021): q(cyl([x, y, -z], [x, y, z], r, n=24), 'EN'); q(uni(cyl([x, y, -.12], [x, y, .10], r * 1.45, n=26), hull(cyl([x, y, -.16], [x, y, -.13], r * 1.5, n=24), ball([x - .03, y + .06, -.17], .020, 14))), 'EN'); q(cyl([x, y - .005, .05], [x + .001, y + .055, .05], .026, n=22), 'MB')
def kollektor(q, P0, d0, c, dc, r=.0165, r1=.030, cls='EH', L1=.10): # portlardan bitta quvurga
    c, dc = nv(c), nv(dc) / np.linalg.norm(dc); n = len(P0); u = np.cross(dc, [0, 1, 0]); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .1 else nv([1, 0, 0]); w = np.cross(dc, u); a0 = np.linspace(0, 2 * np.pi, n, endpoint=False) + .4
    for i, p in enumerate(P0): p = nv(p); e = c + (u * np.cos(a0[i]) + w * np.sin(a0[i])) * r * 1.05; k = np.linalg.norm(e - p); quvur(q, [p, p + nv(d0) * min(.055, k * .35), (p + nv(d0) * .07 + e - dc * .10) / 2, e - dc * .05, e], r, cls, 14, 7); q(cyl(p - nv(d0) * .002, p + nv(d0) * .007, r * 1.55, n=18), 'EN')
    q(cyl(c - dc * .015, c + dc * L1 * .6, r1 * 1.28, r1, 24), cls); q(cyl(c + dc * L1 * .5, c + dc * L1, r1, n=24), cls)
def tugat(q, car, err=8e-4):
    V, N, C, I, A, _ = q.mesh(36, err, rays=36, dist=.16); pickle.dump((V, N, C, I, A), open(D + f'mot_{car}.pkl', 'wb')); print(car, 'uchlar', len(V), 'uchburchak', len(I), V.min(0).round(2), V.max(0).round(2))
