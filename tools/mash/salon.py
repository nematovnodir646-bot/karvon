# salon: SVJ va Chiron uchun to'liq, M4 uchun panel/rul/o'rindiq, T4 uchun ekran va mayda narsalar -> sal_<mashina>.pkl
import sys, time, pickle; sys.path.insert(0, 'tools'); from sinf import *; from yasa import *; from mz import *; from carlib import smin, smax, ss, sdpoly, cur; from carparts import rb, cap, ell, cyx, cyy
car = sys.argv[1]; T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:5.1f}s]', car, *a, flush=True)
EYE = dict(m4=(-.235, 1.095, -.42), svj=(-.06, .925, -.36), t4=(.12, .925, -.336), chiron=(-.06, .955, -.36), r8=(.02, .950, -.36), m3=(-.25, .985, -.38), agera=(-.075, .935, -.374)).get(car) or __import__('sinf8').EYE8[car]; hx, hy, hz = EYE; WC = nv([.500, .612, 0]) if car == 'f2' else nv([hx + .505, hy - .265, hz]) if car not in ('t4', 'agera') else nv([.700, .700, -.336]) if car == 't4' else nv([.4175, .7270, -.3862]); TILT = -.30 if car == 'f2' else -.38 if car not in ('t4', 'agera') else -.353 if car == 't4' else -.2553
OUT = [] # (V,N,C,I)
def add(m, cls, ang=38, err=3e-4, tf=None): # qattiq jism yoki sho'rva
    P = tri(m) if isinstance(m, MF) else np.asarray(m, 'f4'); 
    if tf is not None: P = tf(P)
    assert len(P), cls
    OUT.append(simp(*weld(P, silliq(P, ang), np.full(len(P), K[cls])), err, wn=.02))
mn = lambda *a: np.minimum.reduce(np.broadcast_arrays(*a)); mx = lambda *a: np.maximum.reduce(np.broadcast_arrays(*a))
class Q_: # nuqta maydonlari
    def __init__(s, V, N): s.x, s.y, s.z = V.astype('f8').T; s.nx, s.ny, s.nz = N.astype('f8').T; s.a = np.abs(s.z); s.an = np.abs(s.nz)
def addf(f, bx, base, rules=(), h=.006, err=5e-4, crop=None, sym=False): # SDF; rules: [(sinf, maydon(c) > 0)] - ketma-ket, chegaralar aniq kesiladi
    V, N, T = sdf(f, bx, h, 0); C = np.full(len(T), K[base])
    if crop: V, N, T, C, I = kes(V, N, T, C, crop(Q_(V, N))); T, C = T[I], C[I]
    for cl, g in rules: V, N, T, C, I = kes(V, N, T, C, g(Q_(V, N))); C[I] = K[cl]
    q = simp(*weld(V[T], N[T], C), err, wn=.02); OUT.append(q)
    if sym: OUT.append((q[0] * [1, 1, -1], q[1] * [1, 1, -1], q[2], q[3][:, ::-1]))
def tilt(P, c=WC, a=TILT): return (P @ rot('z', a).T + nv(c)).astype('f4') # mahalliy: x haydovchidan uzoqlashadi, yuzasi -x ga qaragan
# ---------- rul (mahalliy: markaz 0, tekislik yz, haydovchi -x tomonda) ----------
def rul(st):
    q = Qur(); t = np.linspace(0, 2 * np.pi, 97)[:-1]; fl = dict(m4=0, svj=.030, t4=0, chiron=.020)[st]; R = dict(m4=.183, svj=.178, chiron=.180)[st]; y = R * np.sin(t); z = R * np.cos(t); 
    if fl: y = -smax(-y, -(R - fl) * np.ones_like(y), .030) if False else np.where(y < 0, -(lambda u: u - np.maximum(0, u - (R - fl)) * .92)(-y), y)
    rr = .0148 + .0028 * np.exp(-((np.mod(t + np.pi / 2, 2 * np.pi) - np.pi / 2 - .45) / .22) ** 2) + .0028 * np.exp(-((np.mod(t + np.pi / 2, 2 * np.pi) - np.pi / 2 - np.pi + .45) / .22) ** 2); path = np.stack([0 * y, y, z], 1); a = np.linspace(0, 2 * np.pi, 14, endpoint=False); ring = sweep(path, rr, 14, closed=True); c = ring.mean(1); th = np.arctan2(c[:, 1], c[:, 2]); side = np.abs(np.abs(th) - np.pi / 2) > .62
    for k, cl in ((side, 'AA' if st != 'm4' else 'LE'), (~side, 'LE')): q(ring[k], cl)
    if st in ('svj', 'm4'): k = np.linspace(np.pi / 2 - .045, np.pi / 2 + .045, 6); q(sweep(np.stack([0 * k, R * np.sin(k), R * np.cos(k)], 1), .0158, 14), 'AC')
    s = lambda y0, z0, y1, z1, w0, w1, x0=.012, x1=.004, th=.012: hull(*[cyl((x - th / 2, yy, zz), (x + th / 2, yy, zz), w, w * .92, 14) for x, yy, zz, w in ((x0, y0, z0, w0), (x1, y1, z1, w1))])
    if st == 'm4':
        q(uni(*[uni(s(.012, sg * .04, .020, sg * .172, .024, .013), s(-.022, sg * .035, -.010, sg * .172, .013, .009)) for sg in (1, -1)]), 'IP'); q(uni(s(-.03, .016, -.172, .024, .012, .008), s(-.03, -.016, -.172, -.024, .012, .008)), 'IM'); hub = lambda X, Y, Z: smax(np.hypot(Y + .004, Z) - .064, np.abs(X + .012) - .026 + 2.2 * (Y * Y + Z * Z), .012)
        for sg in (1, -1): q(uni(*[box((-.004, .018 + dy, sg * .108 + dz), (.010, .013, .018), bev=.002) for dy in (-.010, .010) for dz in (-.012, .012)]), 'GB'); q(sweep(spl([(-.002, .034, sg * .066), (.001, .038, sg * .12), (.0, .036, sg * .166)], 6), .0022, 8), 'CR')
        q(cyl((-.0445, -.004, 0), (-.041, -.004, 0), .0185, n=28), 'RN'); q(cyl((-.043, -.004, 0), (-.030, -.004, 0), .0200, n=28), 'CR')
    if st == 'svj':
        q(uni(*[hull(s(.018, sg * .05, .028, sg * .166, .020, .010), s(-.012, sg * .05, -.004, sg * .166, .016, .008)) for sg in (1, -1)]), 'CF'); q(uni(*[s(-.035, sg * .030, -.140, sg * .050, .012, .010) for sg in (1, -1)]), 'CF'); hub = lambda X, Y, Z: np.maximum(sdpoly([(-.058, .040), (.058, .040), (.070, .010), (.040, -.052), (-.040, -.052), (-.070, .010)], Z, Y, .012), np.abs(X + .010) - .026 + 1.6 * (Y * Y + Z * Z))
        q(prism([(-.014, .016), (.014, .016), (.013, -.004), (0, -.020), (-.013, -.004)], .004).transform(np.concatenate([rot('y', -np.pi / 2), nv([[-.0375], [0], [0]])], 1)), 'CR')
        for sg in (1, -1): q(uni(cyl((-.006, .012, sg * .104), (.004, .012, sg * .104), .010, n=16), cyl((-.004, -.004, sg * .124), (.004, -.004, sg * .124), .007, n=12)), 'IM')
        q(uni(cyl((-.008, -.085, .040), (.004, -.085, .040), .011, n=18)), 'AC')
    if st == 'chiron':
        q(uni(*[hull(s(.010, sg * .05, .012, sg * .168, .019, .012), s(-.004, sg * .05, .0, sg * .168, .019, .012)) for sg in (1, -1)]), 'AL'); q(s(-.03, 0, -.152, 0, .022, .018), 'AL'); hub = lambda X, Y, Z: smax(np.hypot(Y / 1.08, Z) - .058, np.abs(X + .012) - .024 + 2.4 * (Y * Y + Z * Z), .012); q(cyl((-.041, 0, 0), (-.036, 0, 0), .020, n=28).scale((1, .72, 1)), 'B1')
        for sg in (1, -1): q(cyl((-.012, .004, sg * .108), (.0, .004, sg * .108), .0125, n=20), 'GB'); q(cyl((-.013, .004, sg * .108), (-.0125, .004, sg * .108), .0085, n=16), 'IM')
        q(uni(*[cyl((-.010, -.105, sg * .012), (.0, -.105, sg * .012), .0085, n=16) for sg in (1, -1)]), 'AC')
    V, N, T = sdf(hub, ((-.05, .03), (-.09, .09), (-.09, .09)), .004, 2.5e-4); q(V[T], 'LE')
    for sg in (1, -1): # lepestoklar
        w = 1.35 if st == 'svj' else 1.; q(prism([(.0, -.018), (.052, -.030 * w), (.062, -.008), (.060, .034 * w), (.046, .050 * w), (.0, .020)], .004).transform(np.concatenate([rot('x', 0) @ np.stack([nv([0, 0, 1]) * sg, nv([0, 1, 0]), nv([1, 0, 0])], 1), nv([[.030], [.004], [sg * .088]])], 1)) if sg > 0 else prism([(-a, b) for a, b in [(.0, -.018), (.052, -.030 * w), (.062, -.008), (.060, .034 * w), (.046, .050 * w), (.0, .020)]], .004).transform(np.concatenate([np.stack([nv([0, 0, 1]), nv([0, 1, 0]), nv([1, 0, 0])], 1), nv([[.030], [.004], [-.088]])], 1)), 'CF' if st != 'm4' else 'IM')
    return q.mesh(ang=42, err=2e-4, rays=36, dist=.10)[:5]
def ustun(): # rul ustuni va dastaklar
    a = WC + rot('z', TILT) @ nv([.022, 0, 0]); b = WC + rot('z', TILT) @ nv([.30, 0, 0]); q = uni(cyl(a, a + (b - a) * .5, .036, .046, 24), cyl(a + (b - a) * .45, b, .046, .055, 24)); add(q, 'IP')
    for s in (1, -1): p = a + rot('z', TILT) @ nv([.045, .012, 0]); e = p + nv([-.015, .02, s * .155]); add(uni(cyl(p, e, .0055, .0075, 12), hull(ball(e, .008, 10), ball(e + nv([0, .002, s * .03]), .0085, 10))), 'IP')
# ---------- o'rindiq (mahalliy: H nuqta (0,0,0), oldinga +x) ----------
def orindiq(c, st, zs=(1, -1)):
    rec = .36; ca, sa = np.cos(rec), np.sin(rec)
    def back(X, Y, Z, off=0): u = (Y + .03) * ca - (X + .16) * sa * -1 * -1 if False else (Y + .03) * ca + (-(X + .16)) * sa; v = (X + .16) * ca + (Y + .03) * sa; return u, v
    def f(X, Y, Z):
        X, Y, Z = np.broadcast_arrays(X, Y, Z); az = np.abs(Z); x1 = X; y1 = Y - .13 * X; cush = rb((.17, -.075, 0), (.265, .062, .205), .05)(x1, y1, Z); bol = rb((.16, -.030, .218), (.25, .070, .040), .034)(x1, y1, az); d = smin(cush, bol, .05); u = (Y + .06) * ca - (X + .15) * sa; v = (X + .15) * ca + (Y + .06) * sa # u: suyanchiq bo'ylab yuqoriga, v: oldinga
        wd = .205 + .035 * ss(.10, .30, u) * ss(.62, .42, u) - .105 * ss(.46, .66, u); th = .055 - .012 * ss(.3, .7, u); b = np.maximum(np.maximum(np.abs(v + .025 + .03 * ss(.55, .25, u) * ss(.05, .2, u)) - th, az - wd), np.maximum(-u - .03, u - .79)); q1, q2, q3 = np.abs(v + .02) - th + .035, az - wd + .045, np.abs(u - .37) - .42 + .06; b = np.sqrt(np.maximum(q1, 0) ** 2 + np.maximum(q2, 0) ** 2 + np.maximum(q3, 0) ** 2) + np.minimum(np.maximum(np.maximum(q1, q2), q3), 0) - .038; bb = np.sqrt(np.maximum(np.abs(u - .27) - .19, 0) ** 2 + ((v - .035) / 1.25) ** 2 + (az - wd - .005) ** 2) - .036; b = smin(b, bb, .05); return smin(d, b, .045)
    def uv(c): return (c.y + .06) * ca - (c.x + .15) * sa, (c.x + .15) * ca + (c.y + .06) * sa
    def ins(c): u, v = uv(c); return mn(.150 - .055 * ss(.42, .60, u) - c.a, mx(mn(v + .02, u - .05), mn((c.ny - .4) * .05, c.x + .10, .12 - u)), (mx(c.nx * ca + c.ny * sa, c.ny) - .35) * .05)
    def bk(c): u, v = uv(c); return mn(-.045 - v, u - .02)
    n0 = len(OUT); addf(f, ((-.62, .47), (-.20, .74), (-.29, .29)), 'LE', [('AA' if st == 'svj' else 'LA', ins), ('CF' if st != 'm4' else 'IP', bk)], .009, 7e-4); q = OUT.pop()
    for s in zs: OUT.append(((q[0] + nv([c[0], c[1], s * abs(c[2])])).astype('f4'), q[1], q[2], q[3]))
def kozgu(x, y, z=0, w=.115): # orqa ko'rinish ko'zgusi
    f = rb((x, y, z), (.013, .030, w), .012, 0, -.12); addf(f, ((x - .04, x + .04), (y - .05, y + .05), (z - w - .02, z + w + .02)), 'IP', [('MI', lambda c: mn((-c.nx - .75) * .02, .024 - np.abs(c.y - y), w - .008 - np.abs(c.z - z)))], .004, 3e-4); add(rod((x + .012, y + .01, z), (x + .07, y + .055, z), .008), 'IP')
def pedal(x, y, z, cl='IM'):
    for dz, w, h in ((.075, .052, .11), (-.03, .075, .065)): add(box((x, y, z + dz), (.008, h, w), rot('z', -.45), .002), cl); add(uni(*[box(nv([x, y, z + dz]) + rot('z', -.45) @ nv([-.005, k * h / 5, 0]), (.004, .006, w * .8), rot('z', -.45)) for k in (-1.6, -.5, .6, 1.7)]), 'RB2'); add(rod((x + .01, y + .02, z + dz), (x + .10, y + .22, z + dz), .007), 'IP')
def panjur(c, w, h, n=5, cl='IP', fr_='IM', a=0): # havo teshigi, -x ga qaragan
    R = rot('z', a); f = lambda p: nv(c) + R @ nv(p); add((box(f((0, 0, 0)), (.018, h, w), R, .003) - box(f((-.004, 0, 0)), (.030, h - .008, w - .008), R)), fr_); add(box(f((.012, 0, 0)), (.004, h - .004, w - .004), R), 'VO'); add(uni(*[box(f((.0, (i - (n - 1) / 2) * (h - .010) / n, 0)), (.014, .0016, w - .009), R @ rot('z', .35)) for i in range(n)], box(f((.004, 0, 0)), (.008, h - .008, .002), R)), cl)
def tugma(c, R, nx, nz, dx, dz, s, cl='IP', b=.0015): add(uni(*[box(nv(c) + R @ nv([(i - (nx - 1) / 2) * dx, 0, (j - (nz - 1) / 2) * dz]), s, R, b) for i in range(nx) for j in range(nz)]), cl)
def chok(P, r=.0011, s=1): add(sweep(spl(P, 7), r, 6), 'ST', 60, 1e-4) # ip choki
# ---------- mashinalar ----------
def tasma(pts, w=.023, k=(0, 0, 1)): # xavfsizlik kamari tasmasi (ikki tomonlama yupqa)
    p = spl(pts, 8); T_ = np.gradient(p, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); W_ = np.broadcast_to(nv(k), p.shape) if np.ndim(k) == 1 else k; W_ = W_ - T_ * (W_ * T_).sum(1, keepdims=True); W_ /= np.linalg.norm(W_, axis=1, keepdims=True); a, b = p + W_ * w, p - W_ * w; add(np.concatenate([np.stack([a[:-1], b[:-1], b[1:]], 1), np.stack([a[:-1], b[1:], a[1:]], 1)]), 'SB', 60, 1.5e-4)
def kamar(pts): # ustunga osilgan kamar (ikki tomonda) + qulfi
    for s in (1, -1): tasma([(x, y, z * s) for x, y, z in pts], .023, (1, 0, 0)); x, y, z = pts[0]; add(box((x, y + .01, (z + .012) * s), (.055, .05, .014), None, .004), 'IP'); x, y, z = pts[2]; add(box((x, y, (z - .006) * s), (.05, .075, .010), None, .003), 'IP'); add(box((x + .004, y + .055, (z - .006) * s), (.030, .05, .003)), 'IM')
def qulf(x, y, z):
    for s in (1, -1): add(box((x, y, z * s), (.045, .085, .022), rot('z', .25), .005), 'IP'); add(box((x - .008, y + .036, z * s), (.026, .016, .017), rot('z', .25), .002), 'S1')
def abzal(q, zc, c0=(.50, .93)): # poyga kamari: o'rindiq yuzasiga nur otib yotqiziladi
    V, N, C, I = q; R = Ray(np.ascontiguousarray(V[I], 'f4')); 
    def ot(phi, z): d = np.stack([np.cos(phi), np.sin(phi), 0 * phi], 1); o = np.stack([c0[0] + 0 * phi, c0[1] + 0 * phi, z + 0 * phi], 1); t = np.asarray(R.hit(o.astype('f4'), d.astype('f4'))[1], 'f8'); t = np.where(t < 1.5, t, np.nan); k = np.isfinite(t); t = np.interp(phi, phi[k], t[k]); return o + d * (t[:, None] - .005)
    ph = np.linspace(np.radians(192), np.radians(236), 9)
    for s in (1, -1): z = zc + s * np.linspace(.085, .035, 9); tasma(ot(ph, z), .024)
    e = ot(np.radians(nv([238., 240.])), zc + 0 * ph[:2])[0]; add(cyl(e - nv([.004, .006, 0]), e + nv([.012, .018, 0]), .034, .030, 24), 'IM'); add(cyl(e + nv([.012, .018, 0]), e + nv([.013, .0195, 0]), .020, n=20), 'S1')
    for s in (1, -1): zz = zc + s * np.linspace(.03, .185, 7); p = np.stack([np.linspace(e[0], e[0] - .10, 7), np.linspace(e[1], e[1] + .02, 7), zz], 1); d = nv([-.5, -.85, 0]); d /= np.linalg.norm(d); t = np.asarray(R.hit((p - d * .25).astype('f4'), np.tile(d, (7, 1)).astype('f4'))[1], 'f8'); p2 = p - d * .25 + d * (np.where(t < .5, t, .25)[:, None] - .005); tasma(p2, .024, (-.85, .5, 0))
def m4():
    ustun(); kozgu(.315, 1.215, 0, .118); orindiq((-.06, .455, .42), 'm4'); kamar([(-.385, 1.095, .655), (-.375, .82, .742), (-.36, .44, .790)]); qulf(-.10, .50, .155)
    f = lambda X, Y, Z: smax(smin(rb((.525, .955, -.42), (.110, .050, .190), .040)(X, Y, Z), rb((.575, .92, -.42), (.09, .09, .20), .03)(X, Y, Z), .03), -rb((.404, .918, -.42), (.075, .056, .160), .022, 0, -.10)(X, Y, Z), .008); addf(f, ((.38, .70), (.81, 1.03), (-.64, -.20)), 'LE', [('GB', lambda c: mn(c.x - .462, (-c.nx - .7) * .02, .058 - np.abs(c.y - .917)))], .006, 4e-4)
    addf(rb((.505, 1.030, 0), (.010, .056, .130), .009, 0, -.10), ((.47, .54), (.96, 1.10), (-.15, .15)), 'GB', (), .0045, 3e-4) # erkin turgan ekran
    f = lambda X, Y, Z: smin(rb((.555, .80, 0), (.075, .165, .155), .03, 0, .10)(X, Y, Z), rb((.36, .52, 0), (.27, .045, .098), .03, 0, .10)(X, Y, Z), .10); addf(f, ((.05, .68), (.42, .99), (-.19, .19)), 'IP', [('CF', lambda c: mn((c.ny - .6) * .03, .070 - c.a, .66 - c.y)), ('GB', lambda c: mn((-c.nx - .6) * .03, .128 - c.a, c.y - .690, .938 - c.y))], .007, 5e-4); R = rot('z', .10)
    for s in (-1, 1): panjur((.470, .905, s * .060), .108, .046, 5, 'IP', 'IM', .10)
    panjur((.500, .915, -.655), .06, .055, 5, 'IP', 'IM', .06); panjur((.503, .915, .655), .10, .055, 5, 'IP', 'IM', .06); P = lambda y: .470 + (.905 - y) * -.10
    for y, n in ((.853, 7), (.835, 7)): add(uni(*[box((P(y) + .002, y, (i - (n - 1) / 2) * .030), (.008, .012, .026), R, .0015) for i in range(n)]), 'IP')
    for s in (-1, 1): add(uni(cyl((P(.785) + .010, .785, s * .085), (P(.785) - .016, .785, s * .085), .019, .0175, 24)), 'IP'); add(cyl((P(.785) - .016, .785, s * .085), (P(.785) - .0175, .785, s * .085), .0165, n=24), 'IM')
    add(box((P(.785) + .003, .785, 0), (.006, .030, .110), R, .001), 'S2'); add(box((P(.735) + .003, .735, 0), (.008, .010, .19), R, .001), 'IM')
    c = nv([.225, .548, .008]); add(uni(cyl(c, c + nv([-.004, .012, 0]), .040, .034, 28)), 'IM'); addf(lambda X, Y, Z: smin(cap(c + nv([0, .01, 0]), c + nv([-.012, .085, -.002]), .011, .013)(X, Y, Z), ell(c + nv([-.020, .098, -.003]), (.036, .018, .021))(X, Y, Z), .02), ((.15, .29), (.54, .68), (-.05, .06)), 'GB', [('LE', lambda q: q.y - .628)], .0035, 2.5e-4); add(cyl(c + nv([-.020, .114, -.003]), c + nv([-.020, .1165, -.003]), .010, n=18), 'AC')
    c = nv([.070, .520, .020]); add(cyl(c, c + nv([0, .030, 0]), .0265, .0250, 32), 'IP'); add(cyl(c + nv([0, .030, 0]), c + nv([0, .032, 0]), .0235, n=32), 'IM'); add(cyl(c - nv([0, .002, 0]), c + nv([0, .004, 0]), .036, n=32), 'CR'); tugma((.130, .531, .062), rot('z', .10), 4, 1, .024, .02, (.019, .008, .022), 'IP'); tugma((.15, .533, -.060), rot('z', .10), 5, 1, .022, .02, (.018, .008, .020), 'IP')
    addf(lambda X, Y, Z: smin(rb((-.17, .535, 0), (.155, .040, .095), .025)(X, Y, Z), rb((-.17, .43, 0), (.17, .09, .085), .03)(X, Y, Z), .02), ((-.37, .02), (.32, .60), (-.12, .12)), 'IP', [('LE', lambda c: c.y - .505)], .008, 5e-4) # tirsak qutisi
    addf(rb((.497, .845, .42), (.012, .026, .275), .008, 0, .06), ((.46, .53), (.80, .89), (.12, .72)), 'CF', (), .006, 3e-4); add(sweep(spl([(.488, .874, .15), (.487, .874, .42), (.490, .874, .69)], 8), .0018, 6), 'CR'); add(box((.505, .845, -.68), (.014, .044, .10), rot('z', .06), .003), 'CF')
    addf(lambda X, Y, Z: smin(rb((-.06, .640, .795), (.34, .038, .060), .030, .03, .03)(X, Y, Z), rb((.20, .70, .800), (.20, .022, .030), .015, 0, .10)(X, Y, Z), .03), ((-.44, .44), (.56, .78), (.70, .86)), 'IP', [('LE', lambda c: mn((c.ny - .4) * .03, .17 - c.x))], .008, 5e-4, sym=True)
    for s in (-1, 1): add(rod((.20, .775, s * .800), (.31, .785, s * .800), .009), 'IM'); add(sweep(spl([(-.30, .755, s * .817), (.05, .775, s * .815), (.42, .80, s * .800)], 8), .0055, 8), 'CF'); tugma((.21, .690, s * .752), rot('z', .08), 4, 1, .026, .02, (.020, .010, .016), 'IP'); add(cyl((.34, .47, s * .835), (.34, .47, s * .822), .075, .072, 32), 'IP'); add(cyl((.34, .47, s * .823), (.34, .47, s * .8205), .068, n=32), 'IM')
    pedal(.70, .37, -.40); add(box((.62, .30, -.60), (.06, .16, .07), rot('z', -.75), .004), 'IM'); chok([(.420, .985, -.235), (.415, .994, -.33), (.415, .996, -.42), (.415, .994, -.51), (.420, .985, -.605)])
    return dict(ek=[[.4625, .917, -.42, .300, .112, -.10, 0], [.4935, 1.0305, 0, .238, .096, -.10, 1]])
def t4orindiq(dx, harn=True, err=1.5e-3): # TYPE 4 o'rindiqlari (SVJ uchun ham)
    d = np.load(D + 'lod_t4.npz'); V, N, C, I = (d['g2_' + q] for q in 'VNCI'); c = V[I].mean(1); k = np.isin(C[I[:, 0]], [K['CF'], K['AA'], K['LE']]) & (c[:, 0] < .90) & (np.abs(c[:, 2]) > .10); q = simp(*compact(V, N, C, I[k]), err, wn=.008); q = ((q[0] + nv([dx, 0, 0])).astype('f4'), *q[1:]); return q
def svj():
    wall = cur([(0, .70), (.30, .715), (.44, .715), (.52, .675), (.58, .675), (.66, .715), (.72, .742), (.80, .79), (.90, .80)], 'p'); R = lambda Y: -.40 - .36 * np.maximum(Y - .32, 0) + .10 * ss(.35, .10, Y)
    dash = [(1.7, .690), (1.35, .738), (1.02, .745), (.86, .735), (.815, .705), (.82, .650), (.92, .565), (1.08, .51), (1.3, .49), (1.7, .49)]; cons = [(.95, .728), (.80, .706), (.62, .604), (.42, .490), (.20, .432), (-.16, .428), (-.36, .52), (-.5, .52), (-.5, .05), (1.4, .05), (1.4, .7)]
    def f(X, Y, Z):
        X, Y, Z = np.broadcast_arrays(X, Y, Z); az = np.abs(Z); c = smax(smax(.135 - Y, az - wall(Y).astype('f4'), .06), smax(X - 1.30, R(Y) - X, .05), .06); d = sdpoly(dash, X, Y, .018); co = smax(sdpoly(cons, X, Y, .02), az - (.150 + .035 * ss(.45, .80, X) - .03 * ss(.1, -.3, X)), .025); hood = rb((.925, .738, -.36), (.120, .050, .190), .035)(X, Y, Z); rec = rb((.795, .708, -.36), (.075, .062, .158), .018, 0, -.12)(X, Y, Z); d = smin(d, hood, .03); d = smin(d, co, .05); d = smax(d, -rec, .008); d = smin(d, smax(sdpoly([(.95, .73), (.80, .704), (.62, .602), (.42, .488), (.42, .3), (1, .3)], X, Y, .02), az - .205 + .10 * ss(.75, .45, X), .03), .02); return smax(c, -d, .02)
    belt = cur([(-.7, .93), (-.35, .868), (.15, .792), (.55, .728), (.9, .70), (1.3, .70)]); dr = lambda c: mn((c.an - .55) * .05, c.a - .60); co = lambda c: mn(.20 - c.a, c.y - .38, .84 - c.x, c.x + .45)
    addf(lambda X, Y, Z: -f(X, Y, Z), ((-.85, 1.55), (.08, .98), (-.84, .84)), 'IP', [('MB', lambda c: .16 - c.y), ('LE', lambda c: mn(c.x - .77, .95 - c.x, c.y - .60, .745 - c.y)), ('AA', lambda c: mn((c.ny - .45) * .03, c.x - .78, c.y - .66)), ('LE', dr), ('AA', lambda c: mn(dr(c), c.y - .30, .52 - c.y)), ('CF', lambda c: mn(c.a - .60, c.y - .572, .603 - c.y)), ('AA', lambda c: mn(c.a - .60, c.y - .70)), ('CF', co), ('AA', lambda c: mn(co(c), .115 - c.x, (c.ny - .3) * .03)), ('GB', lambda c: mn(co(c), .098 - c.a, c.x - .13, (c.ny - .25) * .03)), ('AA', lambda c: mn(-.30 - c.x, c.y - .55)), ('GB', lambda c: mn(.152 - np.abs(c.z + .36), c.x - .80, .9 - c.x, .058 - np.abs(c.y - .708), (-c.nx - .7) * .03))], .0115, 9e-4, crop=lambda c: mx(mn(belt(c.x) + .004 - c.y, .82 - c.a, c.x + .60), mn(-.40 - c.x, .97 - c.y)))
    ustun(); kozgu(.62, .985, 0, .105); pedal(.93, .27, -.36); th = np.arctan2(.708 - .492, .80 - .42); Rc = rot('z', th); p = lambda s, dz=0, up=0: nv([.80, .708, 0]) + Rc @ nv([-s, .003 + up, dz])
    add(box(p(.095), (.115, .006, .175), Rc, .002), 'GB')
    for i in range(6): add(uni(box(p(.185, (i - 2.5) * .031, .004), (.014, .010, .024), Rc, .002), cyl(p(.185, (i - 2.5) * .031, .008), p(.192, (i - 2.5) * .031, .026), .0035, .0045, 10)), 'IM')
    tugma(p(.222, 0, .003), Rc, 1, 7, .02, .027, (.017, .007, .023), 'IP'); hx6 = [(np.cos(a) * .032, np.sin(a) * .032) for a in np.arange(6) * np.pi / 3]; Rh = np.stack([Rc[:, 0], nv([0, 0, 1]), Rc[:, 1]], 1); Rh[:, 1] *= np.sign(np.linalg.det(Rh)); add(at(prism(hx6, .014, .003), Rh, p(.285, 0, .006)), 'IM'); add(at(prism([(a * .72, b * .72) for a, b in hx6], .020, .002), Rh, p(.285, 0, .008)), 'S1'); add(uni(box(p(.262, 0, .024), (.010, .012, .050), Rc, .003), box(p(.285, .028, .022), (.050, .006, .006), Rc, .002), box(p(.285, -.028, .022), (.050, .006, .006), Rc, .002)), 'S1')
    for s in (-1, 0, 1): add(at(prism([(a * .55, b * .55) for a, b in hx6], .010, .002), Rh, p(.330, s * .042, .004)), 'IM')
    tugma((.30, .460, 0), rot('z', .30), 2, 3, .045, .040, (.030, .008, .030), 'IP'); addf(rb((-.02, .450, 0), (.14, .024, .070), .020), ((-.20, .15), (.40, .50), (-.10, .10)), 'LE', (), .006, 4e-4)
    for z in (-.60, .60, .33): hxv = [(-.055, 0), (-.035, .030), (.035, .030), (.055, 0), (.035, -.030), (-.035, -.030)]; M = np.stack([nv([0, 0, 1]), nv([0, 1, 0]), nv([-1, 0, 0])], 1); c = nv([.832 if abs(z) > .5 else .818, .680, z]); add(at(prism(hxv, .020), M, c) - at(prism([(a * .86, b * .82) for a, b in hxv], .05), M, c), 'IM'); add(at(prism([(a * .9, b * .9) for a, b in hxv], .003), M, c + nv([.006, 0, 0])), 'VO'); add(uni(*[box(c + nv([.0, k * .012, 0]), (.012, .0018, .085 - abs(k) * .018), rot('z', .3)) for k in (-1.5, -.5, .5, 1.5)]), 'IP')
    for s in (-1, 1): add(sweep(spl([(-.18, .555, s * .668), (.12, .560, s * .655), (.40, .600, s * .672)], 8), .012, 10), 'AA'); add(sweep(spl([(-.25, .69, s * .725), (.25, .665, s * .715), (.72, .655, s * .712)], 8), .0055, 8), 'CF'); add(cyl((.62, .36, s * .722), (.62, .36, s * .708), .070, .066, 6), 'IP'); add(cyl((.62, .36, s * .709), (.62, .36, s * .706), .060, n=6), 'IM'); chok([(-.38, .635, s * .700), (.0, .64, s * .697), (.55, .625, s * .697)]); add(sweep(spl([(-.10, .42, s * .716), (-.08, .335, s * .716), (-.03, .305, s * .716)], 5), .007, 8), 'S1')
    chok([(.822, .733, .16), (.820, .735, .40), (.826, .733, .66)]); chok([(.815, .758, -.20), (.808, .774, -.28), (.806, .778, -.36), (.808, .774, -.44), (.815, .758, -.52)]); q = t4orindiq(-.17); OUT.append(q); abzal(q, .336, (.33, .93)); abzal(q, -.336, (.33, .93))
    return dict(ek=[[.8685, .7085, -.36, .282, .104, -.12, 0], [*(p(.095, 0, .0036)).tolist(), .150, .096, th - np.pi / 2, 1]])
def chiron():
    wall = cur([(0, .69), (.28, .715), (.42, .72), (.50, .685), (.57, .680), (.66, .715), (.74, .760), (.84, .815), (.95, .82)], 'p'); R = lambda Y: -.43 - .30 * np.maximum(Y - .32, 0) + .10 * ss(.35, .10, Y)
    dash = [(1.5, .740), (1.22, .772), (.98, .776), (.86, .757), (.825, .722), (.835, .670), (.93, .590), (1.08, .54), (1.3, .52), (1.5, .52)]; spine = [(1.0, .770), (.815, .765), (.79, .745), (.70, .620), (.58, .505), (.44, .445), (.20, .422), (-.10, .422), (-.34, .54), (-.50, .60), (-.55, .60), (-.55, .05), (1.4, .05), (1.4, .73)]
    def f(X, Y, Z):
        X, Y, Z = np.broadcast_arrays(X, Y, Z); az = np.abs(Z); c = smax(smax(.150 - Y, az - wall(Y).astype('f4'), .08), smax(X - 1.18, R(Y) - X, .06), .08); d = sdpoly(dash, X, Y, .028); wd = .046 + .075 * ss(.30, -.02, X) + .05 * ss(.76, .95, X); co = smax(sdpoly(spine, X, Y, .02), az - wd, .022); low = smax(sdpoly([(1.2, .58), (.95, .54), (.60, .35), (.2, .325), (-.6, .36), (-.6, .05), (1.4, .05)], X, Y, .03), az - .135, .05); hood = rb((.935, .768, -.36), (.105, .046, .205), .040)(X, Y, Z); rec = rb((.812, .744, -.36), (.080, .062, .178), .030, 0, -.12)(X, Y, Z); d = smin(d, hood, .04); d = smax(d, -rec, .010); d = smin(smin(d, co, .03), low, .05); return smax(c, -d, .025)
    belt = cur([(-.7, .98), (-.42, .93), (-.1, .885), (.15, .850), (.55, .850), (.9, .80), (1.2, .78)]); dr = lambda c: mn((c.an - .5) * .05, c.a - .60); co = lambda c: mn(.130 - c.a, c.y - .40, .835 - c.x, c.x + .52)
    addf(lambda X, Y, Z: -f(X, Y, Z), ((-.85, 1.40), (.09, 1.02), (-.86, .86)), 'LE', [('MB', lambda c: .175 - c.y), ('LA', lambda c: mn(c.x - .78, .705 - c.y, c.y - .54)), ('LA', dr), ('LE', lambda c: mn(dr(c), c.y - .60)), ('IP', lambda c: mn(dr(c), .30 - c.y)), ('LA', lambda c: mn(-.33 - c.x, c.a - .135)), ('IP', co), ('GB', lambda c: mn(co(c), c.x - .30, .044 - c.a)), ('IM', lambda c: mn(co(c), c.x - .275, .034 - c.a)), ('LE', lambda c: mn(co(c), .275 - c.x, (c.ny - .3) * .03)), ('GB', lambda c: mn(.172 - np.abs(c.z + .36), c.x - .80, .905 - c.x, .057 - np.abs(c.y - .744), (-c.nx - .7) * .03))], .0115, 9e-4, crop=lambda c: mx(mn(belt(c.x) + .004 - c.y, .835 - c.a, c.x + .60), mn(-.42 - c.x, 1. - c.y)))
    ustun(); kozgu(.60, 1.005, 0, .105); pedal(.92, .29, -.36); orindiq((-.055, .300, .36), 'chiron'); kamar([(-.50, .90, .545), (-.475, .66, .640), (-.42, .36, .672)]); qulf(-.10, .37, .145)
    a, b = nv([.783, .725, 0]), nv([.612, .520, 0]); u = (b - a) / np.linalg.norm(b - a); nn = nv([u[1], -u[0], 0]); nn = nn if nn[0] < 0 else -nn
    for i in range(4): c = a + (b - a) * (.10 + i * .267) + nn * .002; add(cyl(c - nn * .006, c + nn * .022, .0225, .0205, 32), 'AL'); add(cyl(c + nn * .022, c + nn * .0235, .0170, n=28), 'S2'); add(cyl(c - nn * .006, c + nn * .004, .0265, n=32), 'CR')
    c = nv([.40, .446, 0]); addf(lambda X, Y, Z: smin(cap(c, c + nv([-.01, .055, 0]), .012, .014)(X, Y, Z), ell(c + nv([-.018, .070, 0]), (.036, .017, .020))(X, Y, Z), .02), ((.32, .46), (.43, .56), (-.05, .05)), 'GB', [('AL', lambda q: q.y - .490)], .0035, 2.5e-4); add(cyl((.31, .428, 0), (.305, .446, 0), .024, .022, 28), 'AL'); add(cyl((.305, .446, 0), (.3045, .4475, 0), .018, n=28), 'S1')
    pts = spl([(-.525, .60, 0), (-.60, .80, 0), (-.63, .97, 0), (-.56, 1.075, 0), (-.40, 1.118, 0), (-.10, 1.136, 0), (.20, 1.118, 0), (.44, 1.070, 0)], 8); add(sweep(pts, .013, 10), 'AL'); add(sweep(pts + nv([.004, -.009, 0]), .0075, 8), 'IL') # yorug'lik chizig'i
    for z in (-.625, .625, .25): c = nv([.848, .708, z]); add(cyl(c + nv([.012, 0, 0]), c - nv([.012, 0, 0]), .034, .032, 32) - cyl(c + nv([.0, 0, 0]), c - nv([.03, 0, 0]), .0275, n=32), 'AL'); add(uni(*[box(c + nv([.0, k * .011, 0]), (.012, .0016, .050 - abs(k) * .008), rot('z', .3)) for k in (-2, -1, 0, 1, 2)]), 'IP')
    add(sweep(spl([(.848, .693, .12), (.844, .695, .36), (.856, .690, .60)], 8), .0035, 8), 'AL')
    for s in (-1, 1): add(sweep(spl([(-.25, .555, s * .678), (.05, .560, s * .668), (.35, .620, s * .690), (.62, .700, s * .725)], 8), .013, 10), 'LE'); add(sweep(spl([(-.32, .640, s * .712), (.10, .650, s * .708), (.70, .735, s * .750)], 8), .0050, 8), 'AL'); add(cyl((.60, .40, s * .728), (.60, .40, s * .712), .075, .070, 36), 'AL'); add(cyl((.60, .40, s * .713), (.60, .40, s * .7095), .064, n=36), 'IP'); add(rod((.22, .70, s * .732), (.32, .715, s * .738), .008), 'AL'); chok([(-.38, .605, s * .698), (.0, .605, s * .692), (.45, .66, s * .712)])
    chok([(.832, .749, .10), (.829, .753, .36), (.838, .749, .66)]); chok([(.828, .786, -.18), (.820, .804, -.27), (.818, .808, -.36), (.820, .804, -.45), (.828, .786, -.54)])
    return dict(ek=[[.8840, .7445, -.36, .316, .104, -.12, 2]])
def t4():
    R = rot('z', -.17); add(box((.993, .752, -.336), (.012, .092, .262), R, .005), 'GB'); add(rod((1.0, .73, -.336), (1.06, .66, -.336), .014), 'IM'); add(box((1.01, .640, .0), (.010, .165, .088), rot('z', .62), .004), 'GB'); kozgu(.72, .945, 0, .10); pedal(1.02, .30, -.36); a = WC + rot('z', TILT) @ nv([.03, 0, 0]); add(cyl(a, nv([1.02, .585, -.336]), .034, .046, 24), 'IP')
    for s in (1, -1): add(box((.05, .46, s * .785), (1.9, .56, .008)), 'MB') # yon tirqishlarni to'sadi
    q = t4orindiq(0); abzal(q, .336); abzal(q, -.336)
    return dict(ek=[[.9862, .7532, -.336, .250, .080, -.17, 0], [*(nv([1.01, .640, .0]) + rot('z', .62) @ nv([-.0056, 0, 0])).tolist(), .078, .152, .62, 1]])
def ichiga(V, N, C, I, d, m=.016): # salon kuzovdan chiqib turmasin: har nuqta tashqi qobiqdan kamida m ichkarida
    sh = [d['g0_V'][d['g0_I']]] + ([d['g1_V'][d['g1_I']]] if 'g1_V' in d else []); R = Ray(np.ascontiguousarray(np.concatenate(sh), 'f4'))
    def yon(P): s = np.where(P[:, 2] < 0, -1., 1.); i, t, _, _ = R.hit(np.stack([P[:, 0], P[:, 1], 1.6 * s], 1), np.stack([0 * s, 0 * s, -s], 1)); return np.where(i >= 0, 1.6 - t, 9) - m, s
    def tepa(P): i, t, _, _ = R.hit(np.stack([P[:, 0], np.full(len(P), 2.2), P[:, 2]], 1), np.tile([0, -1., 0], (len(P), 1))); return np.where(i >= 0, 2.2 - t, 9) - m
    def chiq(P): z, _ = yon(P); y = tepa(P); return ((np.abs(P[:, 2]) > z) & (z > .30)) | ((P[:, 1] > y) & (P[:, 1] < y + .14))
    B = np.array([[1 / 3, 1 / 3, 1 / 3], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1, 0, 0], [0, 1, 0], [0, 0, 1]]); t0 = len(I)
    for _ in range(4): # faqat qobiqni kesib o'tadigan yirik uchburchaklarni maydalash
        T = V[I]; e = np.linalg.norm(T - np.roll(T, -1, 1), axis=2).max(1); big = np.flatnonzero(e > .05); 
        if not len(big): break
        q = chiq(np.einsum('kj,njc->nkc', B, T[big]).reshape(-1, 3)).reshape(-1, len(B)); bad = big[q.any(1)]
        if not len(bad): break
        kk = np.zeros(len(I), bool); kk[bad] = True; a, b, c = I[bad].T; n = len(V); mid = lambda p, q: ((V[p] + V[q]) / 2, N[p] + N[q], C[p]); M = [mid(a, b), mid(b, c), mid(c, a)]; k = len(a); V = np.concatenate([V] + [x[0] for x in M]).astype('f4'); N = np.concatenate([N] + [x[1] / np.maximum(np.linalg.norm(x[1], axis=1, keepdims=True), 1e-9) for x in M]).astype('f4'); C = np.concatenate([C] + [x[2] for x in M]); ab, bc, ca = (n + np.arange(k) + j * k for j in range(3))
        I = np.concatenate([I[~kk], np.stack([a, ab, ca], 1), np.stack([ab, b, bc], 1), np.stack([ca, bc, c], 1), np.stack([ab, bc, ca], 1)])
    V = V.astype('f8').copy(); n0 = 0; rep = []
    for it in range(3):
        z, s = yon(V); k = (np.abs(V[:, 2]) > z) & (z > .30)
        if it == 0 and k.any(): j = np.flatnonzero(k)[np.argsort((np.abs(V[:, 2]) - z)[k])[::-1][:3]]; rep = [(NOM[int(C[q])], V[q].round(2).tolist(), round(float(z[q]), 2)) for q in j]
        V[k, 2] = (z * s)[k]; n0 += k.sum(); y = tepa(V); k = (V[:, 1] > y) & (V[:, 1] < y + .14); V[k, 1] = y[k]; n0 += k.sum()
        for _ in range(40): # tom chetidan tashqarida qolgan nuqtalar: pastga emas, o'rtaga suriladi
            k = np.flatnonzero((V[:, 1] > tepa(V) + 1e-4) & (np.abs(V[:, 2]) > .3))
            if not len(k): break
            V[k, 2] -= np.sign(V[k, 2]) * .01
    V = V.astype('f4'); t1 = len(I); q = simp(*weld(V[I], N[I], C[I[:, 0]]), 4e-4, wn=.02); log('ichkariga', n0, 'nuqta', rep, 'uch', t0, t1, len(q[3])); return q
if __name__ == '__main__':
    if car in ('r8', 'm3', 'agera'): import salon_poyga as sp_; F_ = getattr(sp_, car); sp_.ulash(globals())
    if car in ('laf', 'f2'): import salon_poyga as sp_, salon8k as kb; sp_.ulash(globals()); kb.ulash({**{k: v for k, v in vars(sp_).items()}, **globals()}); F_ = getattr(kb, car)
    if car in ('huayra', 'maybach'): sys.path.insert(0, 'tools/mash9'); import salon_poyga as sp_, salon9k as kb; sp_.ulash(globals()); kb.ulash({**{k: v for k, v in vars(sp_).items()}, **globals()}); F_ = getattr(kb, car)
    md = (dict(m4=m4, svj=svj, t4=t4, chiron=chiron).get(car) or F_)(); log('yasaldi', len(OUT), sum(len(q[3]) for q in OUT)); d = np.load(D + f'lod_{car}.npz'); L = [tuple(np.asarray(x) for x in q) for q in OUT]
    if 'g2_V' in d: # modelning o'z saloni
        V, N, C, I = (d['g2_' + q] for q in 'VNCI'); p = V[I].mean(1); l = comps(V[I])
        if car == 'm4': bad = [j for j in range(l.max() + 1) if (lambda q: q[:, 0].min() > -.52 and q[:, 0].max() < .47 and q[:, 1].max() < 1.24 and q[:, 1].min() > .26)(p[l == j])]; k = ~(np.isin(l, bad) & (np.abs(p[:, 2]) > .125) & (np.abs(p[:, 2]) < .80)); log('eski o‘rindiqlar olindi', (~k).sum()); q = compact(V, N, C, I[k]); Vq = q[0]; c = Vq[q[3]].mean(1); Cq = np.full(len(c), K['IP']); Cq[(c[:, 1] > .955) & (c[:, 0] > .45)] = K['LE']; Cq[(c[:, 0] < -.45) & (c[:, 1] > .30)] = K['LE']; Cq[(c[:, 1] < .30)] = K['MB']; Cq[c[:, 1] > 1.2] = K['AA']; Cq[(np.abs(c[:, 2]) > .70) & (c[:, 1] > .40) & (c[:, 1] < .60)] = K['LE']; Cq[(c[:, 0] < -1.23) & (c[:, 1] > .90)] = K['AA']; L.append(weld(Vq[q[3]], q[1][q[3]], Cq))
        elif car == 'agera': L.append(sp_.agera_ichi(V, N, C, I, l))
        else: C = C.copy(); b = [j for j in range(l.max() + 1) if len(p[l == j]) and (lambda q: q[:, 0].min() > .85 and q[:, 0].max() > 1.18 and np.ptp(q[:, 2]) < .12)(p[l == j])]; C[np.unique(I[np.isin(l, b)])] = K['IP']; log('ustun qoraytirildi', len(b)); L.append(simp(V, N, C, I, 1.5e-3, wn=.008))
    V, N, C, I = join(L); V, N, C, I = ichiga(V, N, C, I, d) if car != 'f2' else (V, N, C, I); I = orient(V, N, I); occ = np.concatenate([d['g0_V'][d['g0_I']], V[I]]); A = bake(V, N, I, Ray(np.ascontiguousarray(occ, 'f4')), rays=40, dist=.9); log('salon', len(V), len(I), 'AO', A.mean().round(3))
    if car == 't4': V2, N2, C2, I2 = (d['g4_' + q] for q in 'VNCI'); c0 = nv([.850, .680, -.336]); S = (V2 - c0) @ rot('z', TILT); sw = (S.astype('f4'), (N2 @ rot('z', TILT)).astype('f4'), C2, I2); sw = (*sw, bake(sw[0], sw[1], sw[3], Ray(np.ascontiguousarray(sw[0][sw[3]], 'f4')), rays=36, dist=.10))
    elif car == 'agera': sw = sp_.rul_agera(d)
    else: sw = kb.rul(car) if car in ('laf', 'f2', 'huayra', 'maybach') else rul(car) if car not in ('r8', 'm3') else sp_.rul_gt(car)
    log('rul', len(sw[3])); md.update(eye=EYE, wc=WC.tolist(), tilt=TILT); md.update(kb.uzoq(V, N, C, I, occ) if car == 'f2' else {}); pickle.dump(((V, N, C, I, A), sw, md), open(D + f'sal_{car}.pkl', 'wb'))
    pal = palet(); pal[K['ST']] = (1, .4, .05); pal[K['SB']] = (.55, .06, .05); pal[K['LE']] = (.20, .17, .16); pal[K['LA']] = (.55, .32, .16); pal[K['IL']] = (.8, .9, 1); pal[K['B1']] = (.6, .05, .05); pal[K['S1']] = (.7, .05, .04); Vs = (sw[0] @ rot('z', TILT).T + WC).astype('f4'); E_ = []
    for x, y, z, w, h, a, k, *rl in md['ek']:
        if rl: c_ = WC + rot('z', TILT) @ nv([x, y, z]); (x, y, z), a = c_.tolist(), a + TILT # rulning o'zidagi ekran
        q = nv([[0, -h / 2, -w / 2], [0, -h / 2, w / 2], [0, h / 2, w / 2], [0, h / 2, -w / 2]]) @ rot('z', a).T + nv([x, y, z]) + rot('z', a) @ nv([-.0012, 0, 0]); E_ += [q[[0, 1, 2]], q[[0, 2, 3]]]
    E_ = np.stack(E_).astype('f4'); P = np.concatenate([V[I], Vs[sw[3]], d['g0_V'][d['g0_I']], E_]); Ns = np.concatenate([N[I], (sw[1] @ rot('z', TILT).T)[sw[3]].astype('f4'), d['g0_N'][d['g0_I']], np.tile(nv([-1, 0, 0]).astype('f4'), (len(E_), 3, 1))]); cc = np.concatenate([pal[C[I[:, 0]]] * (.25 + .9 * A[I].mean(1)[:, None] ** .6), pal[sw[2][sw[3][:, 0]]] * (.3 + .7 * sw[4][sw[3]].mean(1)[:, None]), np.tile([.12, .12, .13], (len(d['g0_I']), 1)), np.tile([.1, .5, .75], (len(E_), 1))]); so = Soup(P, Ns, None, None, None, [], []); R_ = Ray(np.ascontiguousarray(P, 'f4')); e = nv(EYE)
    im = [shade(so, cc, e + nv([.02, .0, 0]), e + nv([1, -.22, .05]), 74, 960, 600, R=R_, ssaa=2), shade(so, cc, e + nv([-.10, .02, .62]), e + nv([.75, -.40, -.05]), 74, 960, 600, R=R_, ssaa=2)]; png(f'ish/shots/sl_{car}.png', np.concatenate(im, 1)); log('rasm')
