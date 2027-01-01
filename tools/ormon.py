# O'rmonlar, bog'lar, yo'l bo'yi daraxtlari, butalar va toshlar joylashuvi. usage: ormon.py WORK ESKI_M1 CHIQISH [olib_tashlash.json]
# Joylashuv tabiatdagidek: qoraqarag'ay shimoliy yonbag'irlarda, archa quruq janubiy yonbag'irda, yong'oqzor tog' etagida, to'qay suv bo'yida, saksovul cho'lda.
import sys, os, json, pickle, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pack import pack
WK, M1, OUT = sys.argv[1:4]; h = np.load(WK + '/h2.npy').astype(np.float32); d2, d3 = np.load(WK + '/w2.npz'), np.load(WK + '/w3.npz'); best, river, lake = d2['best'], d2['river'], d2['lake']
lush, frs, fld, sand, salt, can, slope, dw = (d3[k].astype(np.float32) for k in ('lush', 'frs', 'fld', 'sand', 'salt', 'can', 'slope', 'dw')); P = pickle.load(open(WK + '/roads.pkl', 'rb')); R, MC, MA = P['R'], P['MC'], P['MA']; r = np.random.default_rng(2077)
NM = ['chinorA', 'chinorB', 'terakA', 'terakB', 'gulA', 'gulB', 'tol', 'qaragayA', 'qaragayB', 'archaA', 'archaB', 'saksovul', 'buta', 'yulgun', 'qamish', 'toshA', 'toshB', 'toshC', 'qaragayC', 'yongoqA', 'yongoqB', 'qayinA', 'qayinB', 'paporot']; T = {n: i for i, n in enumerate(NM)}
RAD = dict(chinorA=5.6, chinorB=4.6, terakA=1.8, terakB=1.6, gulA=2.5, gulB=2.2, tol=3.7, qaragayA=2.0, qaragayB=1.75, archaA=1.8, archaB=1.4, saksovul=1.6, buta=1.0, yulgun=1.1, qamish=.7, toshA=.8, toshB=.9, toshC=.7, qaragayC=1.2, yongoqA=4.3, yongoqB=3.3, qayinA=2.2, qayinB=2.1, paporot=.62); RD = np.array([RAD[n] for n in NM])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def S(a, x, z): return a[np.clip(((z + 4096) / 4).astype(int), 0, 2047), np.clip(((x + 4096) / 4).astype(int), 0, 2047)]
def noise(x, z, f, sd): g = np.random.default_rng(sd).random((64, 64)); u, v = x / f, z / f; i, j = np.floor(u).astype(int), np.floor(v).astype(int); u, v = u - i, v - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); q = lambda a, b: g[(j + b) % 64, (i + a) % 64]; return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v
fbm = lambda x, z, f, sd: noise(x, z, f, sd) * .52 + noise(x, z, f * .41, sd + 100) * .31 + noise(x, z, f * .16, sd + 200) * .17
yd = nd.distance_transform_edt(best > 0).astype(np.float32) * 4 # yo'l chetigacha masofa
gz = nd.gaussian_filter(np.gradient(h, 4, axis=0), 3); gx = nd.gaussian_filter(np.gradient(h, 4, axis=1), 3); shim = (gz / np.maximum(np.hypot(gx, gz), .08)).astype(np.float32) # +1: shimolga qaragan yonbag'ir
def yolgacha(nom): # shu nomdagi yo'llargacha masofa
    m = np.ones((2048, 2048), bool)
    for q in R:
        if q['name'] in nom: X = np.asarray(q['q']); m[((X[:, 1] + 4096) / 4).astype(int).clip(0, 2047), ((X[:, 0] + 4096) / 4).astype(int).clip(0, 2047)] = False
    return nd.distance_transform_edt(m).astype(np.float32) * 4
dK = yolgacha(['kol', 'halqa', 'eskiWE', 'eskiNS']); dO = yolgacha(['ormon']); dT = yolgacha(['dovon', 'kol', 'choqqi', 'yaylov', 'kopri']); ca, sa = np.cos(MA), np.sin(MA)
def excl(x, z, k=1.):
    dx, dz = x - MC[0], z - MC[1]; u, v = dx * ca + dz * sa, -dx * sa + dz * ca; e = (abs(u) < 792) & (abs(v) < 552)
    for cx, cz, q in ((-2620, 330, 345), (-1060, 560, 165), (-1330, -1560, 150), (-40, 480, 175), (-2650, 2700, 95), (1817, -1100, 60)): e |= np.hypot(x - cx, z - cz) < q * k
    return e | ((abs(x + 552) < 60) & (z > -1130) & (z < -610))
def ok(x, z, md, wat=1.2): return (S(best, x, z) > md) & ~excl(x, z) & ~S(lake, x, z) & ~S(river, x, z) & (S(dw, x, z) > wat)
dsu = nd.distance_transform_edt(~(lake | river)).astype(np.float32) * 4 # suvgacha
oyna = lambda x, z: 1 - ss(120, 80, S(dsu, x, z)) * ss(105, 70, S(dK, x, z)) * ss(.40, .50, noise(x, z, 190, 71)) # yo'l bilan suv orasidagi ochiq joylar: ko'l va daryo ko'rinib tursin
grid = lambda d, j=1.: (lambda i, k: ((-4060 + (i + .5) * d + r.uniform(-.5, .5, i.shape) * d * j).ravel(), (-4060 + (k + .5) * d + r.uniform(-.5, .5, i.shape) * d * j).ravel()))(*np.meshgrid(np.arange(int(8120 / d)), np.arange(int(8120 / d))))
gr = lambda x, z: (S(lush, x, z) > .22) & (S(sand, x, z) < .2) & (S(salt, x, z) < .1) & (S(can, x, z) < .2)
OUTS = [] # (x, z, tur, o'lcham, guruh): guruh 1 = o'rmon (yer to'shamasi o'zgaradi)
def add(x, z, names, sc, p=None, g=0, t=None):
    n = len(x); t = r.choice([T[a] for a in names], n, p=p) if t is None else t; s = r.uniform(sc[0], sc[1], n) if isinstance(sc, tuple) else sc; OUTS.append(np.column_stack([x, z, t, s, np.full(n, g)]))
def siyrak(k=.62): # oxirgi guruhda va oldingilari bilan juda yaqin turganlarini tashlash (toj radiusi bo'yicha)
    A = OUTS.pop(); o = r.permutation(len(A)); A = A[o]; o = np.argsort(-RD[A[:, 2].astype(int)] * A[:, 3], kind='stable'); A = A[o]; ra = RD[A[:, 2].astype(int)] * A[:, 3] * k; live = np.ones(len(A), bool)
    if OUTS: B = np.concatenate(OUTS); rb = RD[B[:, 2].astype(int)] * B[:, 3] * k; tb = cKDTree(B[:, :2]); d, j = tb.query(A[:, :2], k=4, distance_upper_bound=9.); j2 = np.minimum(j, len(B) - 1); live &= ~((d < ra[:, None] * .8 + rb[j2] * .8) & (j < len(B))).any(1)
    A, ra = A[live], ra[live]; tr = cKDTree(A[:, :2]); pr = tr.query_pairs(float(np.percentile(ra, 99.5)) * 2, output_type='ndarray'); d = np.hypot(*(A[pr[:, 0], :2] - A[pr[:, 1], :2]).T); pr = np.sort(pr[d < ra[pr[:, 0]] + ra[pr[:, 1]]], 1); dead = np.zeros(len(A), bool); done = np.zeros(len(A), bool)
    for _ in range(12): # kichik raqamli (katta daraxt) yutadi
        e = pr[~dead[pr[:, 0]] & ~dead[pr[:, 1]]]
        if not len(e): break
        has = np.zeros(len(A), bool); has[e[:, 1]] = True; win = ~has & ~dead; dead[e[win[e[:, 0]], 1]] = True
    OUTS.append(A[~dead]); return int((~dead).sum())
def tur(names, p, n): return r.choice([T[a] for a in names], n, p=np.array(p) / np.sum(p))
# ---- 1. qatorlar: yo'l bo'ylari, dalalar cheti, bog'lar ----
def road(name, off, step, names, sc, prob, cond, sides=(1, -1), jit=.5, p=None, nz=None, yon=.25):
    m = 0
    for q in R:
        if not q['name'].startswith(name) or (name in ('cE', 'cN') and len(q['name']) != 3): continue
        X = np.asarray(q['q']); Y = np.asarray(q['y']); D = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; t = np.arange(step * .5, D[-1], step)
        for sd in sides:
            tt = t + (step * .5 if sd < 0 else 0) + r.uniform(-jit, jit, len(t)); x = np.interp(tt, D, X[:, 0]); z = np.interp(tt, D, X[:, 1]); y = np.interp(tt, D, Y); x1 = np.interp(tt + 1, D, X[:, 0]); z1 = np.interp(tt + 1, D, X[:, 1]); L = np.hypot(x1 - x, z1 - z) + 1e-6; nx, nn = -(z1 - z) / L, (x1 - x) / L; o = (np.interp(tt, D, np.broadcast_to(np.asarray(q['hw'], float), len(X))) + off) * sd + r.uniform(-yon, yon, len(t)); xx, zz = x + nx * o, z + nn * o
            k = (S(best, xx, zz) > off - yon - 1.65) & (abs(S(h, xx, zz) - y) < 1.9) & ~S(lake, xx, zz) & ~S(river, xx, zz) & cond(xx, zz) & (L > .5) & (r.random(len(xx)) < prob)
            if nz: k &= noise(xx, zz, nz[0], nz[1]) > nz[2]
            add(xx[k], zz[k], names, sc, p=p); m += k.sum()
    print(name, m, end='; ')
inold = lambda x, z: gr(x, z) & (np.hypot(x + 2620, z - 330) > 335); ek = lambda x, z: gr(x, z) & ~excl(x, z)
road('halqa', 6.4, 7.8, ['terakA', 'terakB'], (.78, 1.18), .93, ek, nz=(330, 5, .56), jit=.9, yon=.45); road('halqa', 8., 17, ['chinorA', 'chinorB', 'yongoqA', 'gulA'], (.75, 1.08), .85, ek, nz=(210, 6, .42), p=[.34, .28, .16, .22], jit=3, yon=1.2)
road('kol', 5.4, 10, ['terakB', 'tol', 'gulA', 'qayinB', 'archaA'], (.8, 1.15), .8, ek, nz=(150, 7, .40), p=[.28, .16, .22, .20, .14], jit=2, yon=.8); road('eskiWE', 5.2, 11.5, ['chinorA', 'chinorB'], (.74, 1.), .93, inold, nz=(260, 8, .3)); road('eskiNS', 5.0, 8.4, ['terakA', 'gulB', 'terakB'], (.8, 1.05), .92, inold, nz=(180, 9, .35), p=[.5, .25, .25])
road('dala', 4.6, 7.4, ['terakB', 'terakA'], (.8, 1.1), .95, ek, nz=(200, 10, .4), jit=.8); road('bogbon', 4.4, 6.8, ['gulA', 'gulB'], (.88, 1.2), .95, ek, nz=(300, 11, .2)); road('dovon', 6, 12, ['gulA', 'archaA', 'qayinB'], (.8, 1.1), .8, lambda x, z: gr(x, z) & (S(h, x, z) < 150), nz=(140, 12, .45), jit=3, yon=1.); road('festival', 6, 11, ['chinorB', 'terakB', 'yongoqB'], (.8, 1.05), .85, ek, jit=2, nz=(160, 31, .35))
road('cE', 2.45, 13.5, ['chinorB'], (.62, .78), .97, lambda x, z: True); road('cN', 2.45, 13.5, ['terakB', 'chinorB'], (.55, .72), .97, lambda x, z: True, p=[.35, .65]); road('cW', 2.45, 12, ['chinorB'], (.66, .82), .95, lambda x, z: True); print()
c, s = np.cos(.21), np.sin(.21); hs = lambda a, b, q: (np.sin(a * 127.1 + b * 311.7 + q * 74.7) * 43758.5453) % 1; orch = np.zeros_like(best, bool); m = 0; w = lambda gx, gy: (gx * c + gy * s, -gx * s + gy * c)
for a in range(-24, 25):
    for b in range(-38, 39):
        cx, cz = w((a + .5) * 210, (b + .5) * 128)
        if abs(cx) > 4000 or abs(cz) > 4000: continue
        F = S(fld, np.array([cx]), np.array([cz]))[0]; near = min(np.hypot(cx + 1060, cz - 560), np.hypot(cx + 1330, cz + 1560) * .9, np.hypot(cx + 2620, cz - 330) * .75)
        if F > .5 and near < 620 and hs(a, b, 1) < .62: # bog'
            gx, gy = np.meshgrid(np.arange(8, 204, 6.6), np.arange(8, 122, 6.6)); gx, gy = gx.ravel() + r.normal(0, .3, gx.size) + a * 210, gy.ravel() + r.normal(0, .3, gy.size) + b * 128; x, z = w(gx, gy); k = ok(x, z, 4.5) & (S(slope, x, z) < .3) & (S(fld, x, z) > .25) & (r.random(len(x)) < .95); add(x[k], z[k], ['gulA', 'gulB'], (.78, 1.12)); m += k.sum(); gx, gy = np.meshgrid(np.arange(0, 210, 3.), np.arange(0, 128, 3.)); x, z = w(gx.ravel() + a * 210, gy.ravel() + b * 128); orch[np.clip(((z + 4096) / 4).astype(int), 0, 2047), np.clip(((x + 4096) / 4).astype(int), 0, 2047)] = True; continue
        for e in (0, 1): # ixota daraxtzorlari: bir yoki ikki qator, ba'zilari aralash
            q = hs(a, b, 3 + e)
            if q > .52: continue
            for row in range(2 if q < .20 else 1):
                if e == 0: gy = np.arange(3, 126, 5.0); gx = np.full_like(gy, 2. - row * 3.6)
                else: gx = np.arange(3, 208, 5.0); gy = np.full_like(gx, 2. - row * 3.6)
                x, z = w(gx + a * 210 + r.normal(0, .35, len(gx)), gy + b * 128 + r.normal(0, .35, len(gx))); k = ok(x, z, 6) & (S(fld, x, z) > .35) & (r.random(len(x)) < .92); add(x[k], z[k], ['terakA', 'terakB'] if q < .38 else ['chinorB', 'yongoqB', 'gulA', 'terakB'], (.70, 1.12), p=None if q < .38 else [.2, .2, .4, .2]); m += k.sum()
print('dala qatorlari va bog\'lar', m); Q0 = np.concatenate(OUTS); OUTS = [Q0]
# ---- 2. tog' o'rmoni: Tyanshan qoraqarag'ayi ----
nD = lambda x, z: ss(950, 420, S(yd, x, z)) # yo'ldan uzoqda siyrakroq (faqat uzoqdan ko'rinadi)
def qar(x, z): # qarag'ayzor qoplamasi 0..1
    H = S(h, x, z); sl = S(slope, x, z); n = fbm(x, z, 380, 1) + .13 * S(shim, x, z) * ss(.12, .4, sl) + .10 * ss(420, 60, S(dT, x, z)) + .02; return ss(.40, .50, n) * ss(80, 122, H + noise(x, z, 90, 3) * 30 - 15) * ss(352, 296, H + noise(x, z, 130, 4) * 60 - 30) * ss(1.28, .92, sl) * (S(can, x, z) < .3) * (S(sand, x, z) < .2) * ss(.10, .28, S(lush, x, z) + .15)
def yong(x, z): # tog' etagi va adirlardagi bargli o'rmon qoplamasi
    H = S(h, x, z); sl = S(slope, x, z); o = ss(330, 170, S(dO, x, z)); n = fbm(x, z, 300, 21) + .30 * o + .05 * ss(300, 40, S(yd, x, z)) + .05 * ss(52, 66, H); return ss(.475, .555, n) * ss(45.5, 49, H) * ss(168, 118, H + noise(x, z, 110, 23) * 40 - 20) * ss(.72, .5, sl) * ss(.30, .45, S(lush, x, z)) * ss(.30, .12, S(fld, x, z)) * (S(sand, x, z) < .15) * (S(can, x, z) < .2) * (S(salt, x, z) < .05)
x, z = grid(3.7); q = qar(x, z); y = yong(x, z); n = nD(x, z); k = (r.random(len(x)) < q * oyna(x, z) * (1 / 78 + (1 / 27 - 1 / 78) * n) * 13.69 * (1 - .6 * y)) & ok(x, z, 3.6); x, z, q, n = x[k], z[k], q[k], n[k]; H = S(h, x, z); yosh = noise(x, z, 85, 5); u = r.random(len(x)); t = np.where(u < .14 + .40 * ss(.36, .2, yosh) + .25 * ss(.7, .2, q) + .2 * ss(270, 330, H), T['qaragayC'], np.where(r.random(len(x)) < .60 - .35 * ss(230, 310, H), T['qaragayA'], T['qaragayB'])); qa = (r.random(len(x)) < .16 * ss(230, 165, H) * ss(1.02, .55, q)); t = np.where(qa, np.where(r.random(len(x)) < .55, T['qayinA'], T['qayinB']), t); s_ = r.uniform(.78, 1.22, len(x)) * (1 - .22 * ss(250, 340, H)); s_ = np.where((t == T['qaragayC']), r.uniform(.45, 1.35, len(x)), s_); add(x, z, None, s_, g=1, t=t); print('qarag\'ayzor', len(x), '->', siyrak(.60))
# ---- 3. yong'oqzor, qayinzor, aralash o'rmon ----
x, z = grid(4.6); y = yong(x, z); k = (r.random(len(x)) < y * oyna(x, z) * (1 / 120 + (1 / 50 - 1 / 120) * nD(x, z)) * 21.16) & ok(x, z, 4.0) & (S(dw, x, z) > 5); x, z, y = x[k], z[k], y[k]; N = len(x); sp = noise(x, z, 230, 24) * .8 + noise(x, z, 70, 25) * .2; o = ss(330, 200, S(dO, x, z)); H = S(h, x, z)
t1 = tur(['qayinA', 'qayinB', 'yongoqB', 'gulA', 'buta'], [.40, .30, .10, .10, .10], N); t2 = tur(['yongoqA', 'yongoqB', 'gulB', 'chinorB', 'buta'], [.42, .32, .10, .08, .08], N); t3 = tur(['chinorA', 'chinorB', 'terakA', 'terakB', 'yongoqB', 'tol', 'gulA'], [.18, .20, .18, .14, .14, .05, .11], N); t = np.where(sp < .40, t1, np.where(sp < .60, t2, t3)); ig = r.random(N) < .46 * o + .30 * ss(85, 130, H); t = np.where(ig, tur(['qaragayA', 'qaragayB', 'qaragayC'], [.4, .35, .25], N), t); add(x, z, None, r.uniform(.74, 1.16, N), g=1, t=t); print('bargli o\'rmon', N, '->', siyrak(.62))
# ---- 4. to'qay: daryo va ko'l bo'yi ----
x, z = grid(4.2); d = S(dw, x, z); p = ss(1.5, 5, d) * ss(58, 16, d) * gr(x, z) * ss(.42, .54, fbm(x, z, 210, 13) + .04) * ss(.55, .35, S(slope, x, z)); k = (r.random(len(x)) < p * (.06 + .94 * oyna(x, z)) * 17.64 / 34) & ok(x, z, 5, 2.2); x, z = x[k], z[k]; add(x, z, ['tol', 'terakA', 'terakB', 'qayinB', 'yulgun', 'buta', 'yongoqB'], (.72, 1.16), p=[.24, .15, .15, .13, .11, .16, .06], g=1); print('to\'qay', len(x), '->', siyrak(.56))
x, z = grid(3.1); d = S(dw, x, z); k = (d < 6.5) & ~S(river, x, z) & (~S(lake, x, z) | (S(h, x, z) > 61.35)) & (S(salt, x, z) < .02) & (S(h, x, z) > 38) & (noise(x, z, 45, 14) > .52) & (r.random(len(x)) < .5) & (S(best, x, z) > 4) & (S(slope, x, z) < .3) & ~excl(x, z) & gr(x, z); add(x[k], z[k], ['qamish'], (.75, 1.3)); print('qamish', k.sum())
# ---- 5. archazor, yakka daraxtlar, yo'l yoqalari ----
x, z = grid(6.4); H = S(h, x, z); sl = S(slope, x, z); p = ss(72, 100, H) * ss(402, 350, H) * ss(.40, .56, fbm(x, z, 260, 33) - .10 * S(shim, x, z) * ss(.12, .4, sl) + .06) * (1 - S(sand, x, z)) * (S(can, x, z) < .5) * ss(1.22, .85, sl) * ss(.04, .16, sl) * (1 - .85 * qar(x, z)); k = (r.random(len(x)) < p * 40.96 / (250 - 145 * nD(x, z))) & ok(x, z, 3.4); add(x[k], z[k], ['archaA', 'archaB', 'buta'], (.62, 1.3), p=[.42, .38, .20], g=1); print('archazor', k.sum(), '->', siyrak(.7))
x, z = grid(26); k = (r.random(len(x)) < .36 * (S(lush, x, z) > .33) * (1 - S(fld, x, z)) * (S(h, x, z) < 150)) & ok(x, z, 6) & (S(slope, x, z) < .35); add(x[k], z[k], ['chinorA', 'yongoqA', 'gulA', 'tol', 'terakB', 'qayinA', 'archaA'], (.68, 1.1), p=[.18, .18, .26, .06, .14, .10, .08]); print('yakka', k.sum(), '->', siyrak(.7))
x, z = grid(5.2); d = S(yd, x, z); p = ss(3.8, 6, d) * ss(34, 14, d) * ek(x, z) * ss(.46, .58, noise(x, z, 95, 41) * .7 + noise(x, z, 30, 42) * .3) * (S(fld, x, z) < .85) * ss(.6, .4, S(slope, x, z)); k = (r.random(len(x)) < p * oyna(x, z) * 27.04 / 58) & ok(x, z, 4.2, 4); t = tur(['buta', 'gulA', 'gulB', 'yongoqB', 'terakB', 'chinorB', 'qayinB', 'archaB', 'tol'], [.36, .11, .10, .10, .09, .07, .08, .06, .03], k.sum()); add(x[k], z[k], None, r.uniform(.7, 1.15, k.sum()), t=t); print('yo\'l yoqasi', k.sum(), '->', siyrak(.62))
# ---- 5b. dasht: yo'l bo'yi ihota qatorlari, vohachalar, saksovulzor ----
dy = lambda x, z: (S(sand, x, z) < .30) & (S(salt, x, z) < .05) & (S(can, x, z) < .3) & (S(h, x, z) < 130) & (S(slope, x, z) < .28); quruq = lambda x, z: dy(x, z) & ~gr(x, z) & (S(fld, x, z) < .5) & ~excl(x, z); qy = lambda x, z: (S(sand, x, z) < .62) & (S(salt, x, z) < .05) & (S(can, x, z) < .3) & (S(slope, x, z) < .28) & ~gr(x, z) & ~excl(x, z)
road('dala', 4.8, 7.6, ['terakB', 'terakA', 'gulB'], (.70, 1.02), .92, qy, nz=(170, 63, .27), p=[.55, .25, .20], jit=.9, yon=.5); road('chol', 6.6, 8.2, ['terakB', 'chinorB', 'gulA'], (.66, .98), .90, qy, nz=(210, 64, .40), p=[.50, .25, .25], jit=1., yon=.6); road('qum', 5.4, 9, ['terakB', 'gulB', 'yulgun'], (.62, .95), .85, qy, nz=(150, 65, .34), jit=1.5, yon=.8); print()
gx, gz = grid(104); yq = S(yd, gx, gz); k = quruq(gx, gz) & (r.random(len(gx)) < .26 + .50 * ss(330, 90, yq)) & (yq > 16); m = 0; VX, VZ, VT, VS = [], [], [], []
for cx, cz in zip(gx[k], gz[k]):
    kd = r.random(); n = int(r.integers(7, 20)); R0 = r.uniform(8, 19); a = r.uniform(0, 6.283, n); d = R0 * np.sqrt(r.random(n)); nb = int(r.integers(4, 12)); ab = r.uniform(0, 6.283, nb); db = R0 * r.uniform(.8, 1.9, nb)
    nm = (['terakB', 'terakA', 'tol'], [.55, .35, .10]) if kd < .34 else (['gulA', 'gulB', 'chinorB'], [.45, .35, .20]) if kd < .62 else (['chinorB', 'yongoqB', 'terakB'], [.42, .33, .25]) if kd < .80 else (['saksovul', 'yulgun', 'gulB'], [.60, .22, .18])
    VX += [cx + np.cos(a) * d, cx + np.cos(ab) * db]; VZ += [cz + np.sin(a) * d, cz + np.sin(ab) * db]; VT += [tur(nm[0], nm[1], n), tur(['buta', 'yulgun', 'saksovul'], [.6, .22, .18], nb)]; VS += [r.uniform(.64, 1.04, n), r.uniform(.6, 1.3, nb)]
x, z, t, s_ = (np.concatenate(v) for v in (VX, VZ, VT, VS)); k = ok(x, z, 5) & dy(x, z); add(x[k], z[k], None, s_[k], t=t[k]); print('vohachalar', int(k.sum()), '->', siyrak(.6))
# ---- 6. o'rmon osti: paporotnik, buta, yosh qarag'ay (yo'l yaqinida) ----
x, z = grid(2.3); d = S(yd, x, z); k = (d < 46) & (d > 0); x, z, d = x[k], z[k], d[k]; f = np.maximum(qar(x, z), yong(x, z)); nn = noise(x, z, 26, 51) * .6 + noise(x, z, 9, 52) * .4; p = f * ss(46, 26, d) * ss(.40, .60, nn) * ss(.95, .7, S(slope, x, z)) * ss(330, 250, S(h, x, z)); u = r.random(len(x)); k = (u < p * .52) & ok(x, z, 1.7); t = np.where(r.random(len(x)) < .13, T['buta'], np.where(r.random(len(x)) < .06 * qar(x, z), T['qaragayC'], T['paporot'])); s_ = np.where(t == T['qaragayC'], r.uniform(.22, .5, len(x)), r.uniform(.65, 1.35, len(x))); add(x[k], z[k], None, s_[k], t=t[k]); print('o\'rmon osti', k.sum(), '->', siyrak(.42))
# ---- 7. butalar, cho'l ----
x, z = grid(9); H = S(h, x, z); p = ss(.42, .70, noise(x, z, 60, 15)) * (1 - S(sand, x, z)) * (1 - S(salt, x, z)) * (1 - S(fld, x, z)) * (H < 330) * np.clip((.9 - S(slope, x, z)) / .3, 0, 1); k = (r.random(len(x)) < p * .20) & ok(x, z, 2.4); add(x[k], z[k], ['buta', 'yulgun', 'archaB'], (.6, 1.5), p=[.84, .07, .09]); print('buta', k.sum(), '->', siyrak(.8))
x, z = grid(8.5); sd = S(sand, x, z); q = np.clip(sd * 1.6 + S(can, x, z) * .35, 0, 1) * (1 - S(salt, x, z)) * np.clip((.55 - S(slope, x, z)) / .3, 0, 1); p = q * (.13 * ss(.32, .62, noise(x, z, 95, 16)) + .52 * ss(.52, .68, fbm(x, z, 240, 61)) * (.30 + .70 * ss(700, 200, S(yd, x, z)))); k = (r.random(len(x)) < p) & ok(x, z, 3); add(x[k], z[k], ['saksovul', 'yulgun', 'buta'], (.6, 1.45), p=[.72, .12, .16]); print('saksovul', k.sum(), '->', siyrak(.7))
x, z = grid(14); st = S(salt, x, z); k = (st > .05) & (st < .6) & (r.random(len(x)) < .32) & ok(x, z, 4); add(x[k], z[k], ['yulgun', 'saksovul'], (.6, 1.3)); print('yulgun', k.sum())
# ---- 8. toshlar ----
x, z = grid(12); sl = S(slope, x, z); p = np.clip((sl - .16) / .4, 0, 1) * np.clip((1.3 - sl) / .4, 0, 1) * np.clip((noise(x, z, 70, 17) - .38) / .3, 0, 1) * (1 - S(sand, x, z) * .8) + (S(dw, x, z) < 14) * .10 * (1 - S(salt, x, z)); k = (r.random(len(x)) < p * .28) & (S(best, x, z) > 2.5) & ~excl(x, z); add(x[k], z[k], ['toshA', 'toshB', 'toshC'], np.clip(r.lognormal(-.55, .55, k.sum()), .25, 1.99)); print('tosh', k.sum())
A = np.concatenate(OUTS); A = A[(abs(A[:, 0]) < 4085) & (abs(A[:, 1]) < 4085)]; A[:, 3] = A[:, 3].clip(.2, 1.99)
# ---- yozish: 32 m kataklar; katak ichida 1/8 m aniqlik, burilish va tus o'yinda hisoblanadi ----
qx, qz = np.round((A[:, 0] + 4096) * 8).astype(int), np.round((A[:, 1] + 4096) * 8).astype(int); key = (qz >> 8) * 256 + (qx >> 8); o = np.lexsort((A[:, 3], A[:, 2], key)); A, qx, qz, key = A[o], qx[o], qz[o], key[o]
if len(sys.argv) > 4: bad = np.array(json.load(open(sys.argv[4])), int); k = np.ones(len(A), bool); k[bad] = False; print('olib tashlandi', len(bad)); A, qx, qz, key = A[k], qx[k], qz[k], key[k]
pack(OUT + '/scatter.png', dict(n=np.bincount(key, minlength=65536).astype(np.uint16), x=(qx & 255).astype(np.uint8), z=(qz & 255).astype(np.uint8), t=A[:, 2].astype(np.uint8), s=(np.round(A[:, 3] * 32).clip(1, 63) * 4).astype(np.uint8)), dict(n=len(A), v=2)); print('jami', len(A), {NM[i]: int((A[:, 2] == i).sum()) for i in range(24)}); print(round(os.path.getsize(OUT + '/scatter.png') / 1e3), 'KB', 'katakda eng ko\'p', np.bincount(key).max())
# ---- yer to'shamasi: o'rmon ostida ko'chat va xazon ----
f = np.zeros((1024, 1024)); k = A[:, 4] == 1; a = np.pi * (RD[A[k, 2].astype(int)] * A[k, 3] * 1.25) ** 2; np.add.at(f, (((A[k, 1] + 4096) / 8).astype(int), ((A[k, 0] + 4096) / 8).astype(int)), a); f = 1 - np.exp(-nd.gaussian_filter(f, 1.15) / 64); G = ss(.16, .66, f)
m1 = np.asarray(Image.open(M1).convert('RGB')).copy(); o2 = orch.reshape(1024, 2, 1024, 2).any((1, 3)); m1[..., 1] = np.round(G * 255); m1[..., 2] = np.where(o2, 0, m1[..., 2]); Image.fromarray(m1).save(OUT + '/m1.webp', quality=88, method=4); print('o\'rmon yeri %.2f km2 (avval %.2f)' % ((G > .4).sum() * 64e-6, (np.asarray(Image.open(M1).convert('RGB'))[..., 1] > 100).sum() * 64e-6)); np.save(WK + '/joy.npy', A)
