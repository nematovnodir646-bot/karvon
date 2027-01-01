# Bamper to'plamlari: old lab / splitter, yon etak, orqa lab / diffuzor, kanardlar, arka kengaytirgichlari. Faqat z >= 0 yarmi
from xarita import *
def ol(a, s): return gf(np.asarray(a, 'f8'), s, mode='nearest')
SIL = dict(laf=5, ghost=6, brabus=6, maybach=6, han=4, vaz=9) # old lab chizig'i qo'shimcha silliqlanadigan mashinalar
UZIQ = dict(rennsport=(70, 70)) # arkasi uzuq mashinalar: kengaytirgich boshlanadigan burchak [old, orqa], gradus
SIM = dict(laf=(.74,)) # splitter tayanch simlarining |z| o'rni (qolganida .235 va .50)
class Chiziq: # tana bo'ylab yuradigan chiziq: C(s) = (x,z), n(s) tashqi normal, yb(s) kuzovning pastki cheti, yuz(y) -> shu balandlikdagi yuzaning C dan chuqurligi
    def __init__(s, p, joy, n=41, band=.085, tek=0., chet=.012):
        s.p = p; s.joy = joy; m = p.m
        if joy != 'yon':
            q = p.old if joy == 'old' else p.orqa; yb, E0, j = p.past(q); xa, X = p.oxir(q); e = int(np.argmax(X * q['yon'] < xa * q['yon'])); R = q['R']; B = np.array([np.nanmax(R[i, j[i]:j[i] + int(band / p.dy) + 1]) for i in range(len(j))]); th = q['th']
            yb = ol(md(yb[:e], 5, mode='nearest'), 2.5); s.sil = SIL.get(m.n, 0) if joy == 'old' else 0; yb = ol(mn(yb, 2 * s.sil + 1, mode='nearest'), s.sil) if s.sil else yb; E = ol(mx(md(B[:e], 5, mode='nearest'), 3, mode='nearest'), 2.2); t2 = np.concatenate([-th[1:4][::-1], th[:e]]); c0 = q['c'] + q['yon'] * E * np.cos(th[:e]); c1 = E * np.sin(th[:e])
            P = np.stack([c0, c1], 1); L = yoy(P); s.L = float(L[-1]) - chet; u = np.linspace(0, s.L, n); s.u = u; s.th = np.interp(u, L, th[:e]); s.C = np.stack([np.interp(u, L, c0), np.interp(u, L, c1)], 1); s.yb = np.interp(u, L, yb); s.q = q; s.yon = q['yon']; T = np.gradient(np.concatenate([(s.C[1:3] * [1, -1])[::-1], s.C]), axis=0)[2:]; T = ol(T.T, 1.).T; T[0] = [0, 1]; T = bir(T); s.n = np.stack([T[:, 1], -T[:, 0]], 1) * s.yon
        else:
            xa, xb = p.xf - p.rf - chet, p.xo + p.ro + chet; x = np.linspace(xa, xb, 161); Z = np.where(np.isfinite(z := p.m.ot(np.stack(np.broadcast_arrays(x[:, None], p.Y[None], 2.), -1).reshape(-1, 3), [0, 0, -1], p.ks).reshape(161, -1)) & (z < 1.7), 2. - z, np.nan); k = p.Y < p.ymin + .32; E0 = np.nanmax(np.where(k, Z, np.nan), 1); ok = Z > (E0 - .09)[:, None]; j = np.argmax(ok, 1); B = np.array([np.nanmax(Z[i, j[i]:j[i] + int(band / p.dy) + 1]) for i in range(161)]); yb = md(p.Y[j], 9, mode='nearest'); yb = ol(mn(mx(yb, 47, mode='nearest'), 47, mode='nearest') if m.n == 'brabus' else yb, 4); s.sil = 0; E = ol(mx(md(B, 7, mode='nearest'), 5, mode='nearest'), 5); u = np.linspace(xa, xb, n); s.u = xa - u; s.L = xa - xb; s.C = np.stack([u, np.interp(-u, -x, E)], 1); s.yb = np.interp(-u, -x, yb); T = bir(np.gradient(s.C, axis=0)); s.n = np.stack([T[:, 1], -T[:, 0]], 1); s.n *= np.sign(s.n[:, 1:]); s.yon = 0
        s.t = s.u / s.L
    def yuz(s, y): # balandlik y(s) dagi yuza: C dan normal bo'ylab masofa (manfiy = ichkarida)
        y = np.broadcast_to(np.asarray(y, 'f8'), s.t.shape); o = np.stack([s.C[:, 0] + s.n[:, 0] * .35, y, s.C[:, 1] + s.n[:, 1] * .35], 1); d = np.stack([-s.n[:, 0], 0 * y, -s.n[:, 1]], 1); t = s.p.m.ot(o, d, s.p.ks); return np.where(np.isfinite(t), .35 - t, np.nan)
    def nuq(s, U, Y): # kesim nuqtalari (n, m) -> (n, m, 3)
        U, Y = np.broadcast_arrays(np.asarray(U, 'f8'), np.asarray(Y, 'f8')); return np.stack([s.C[:, :1] + s.n[:, :1] * U, Y, s.C[:, 1:] + s.n[:, 1:] * U], -1)
def tolda(a, v, mn_=-9.): a = np.where(np.isfinite(a), a, v); return np.maximum(a, mn_)
def lab_kes(c, h, f, d=.13, tag=.012, past=.0): # yuzaga yopishgan lab: h balandlik(s), f chiqish(s)
    yb = c.yb - past; h = np.broadcast_to(h, yb.shape); f = np.broadcast_to(f, yb.shape); ut = ol(np.minimum(tolda(c.yuz(yb + h - .002), -.03, -.035), .02), max(1.5, c.sil)) + .0035; k = lambda *a: np.stack([np.broadcast_to(q, yb.shape) for q in a], 1); um = np.maximum(ut * .4, .001) + .004
    U = k(ut - .022, ut - .001, ut + .0022, lerp(ut, um, .55) + .0035 + .06 * f, um + .16 * f, um + .42 * f, f - .004, f, f - .0015, -.045, -d, -d, -.05); Y = k(yb + h - .003, yb + h, yb + h - .0035, yb + h * .66, yb + h * .36, yb + h * .16, yb - .001, yb - .0055, yb - tag, yb - tag, yb - .004, yb + .006, yb + h * .4); return U, Y
TQ = dict(m4=[(0, .399, .262)], bori=[(.556, .759, .408)], chavandoz=[(0, .72, .312)], furgon=[(0, .72, .342)], ghost=[(.385, .60, .290)]) # tutun quvuri (yoki to'sin) ostki cheti: z0, z1, y
TOLIQ = ('m4', 'lochin', 'bori', 'arslon', 'chavandoz', 'safar', 'furgon', 'brabus', 'ghost', 'vaz', 'cobalt', 'han', 'maybach') # to'liq diffuzor qo'yiladiganlar; qolganida zavod diffuzori qoladi va unga qanotchalar qo'shiladi
def orqa_chiziq(p, n=41, chet=.012): # orqa bamper bo'ylab toza chiziq: rejada qavariq qobiq, balandlikda silliq
    from scipy.spatial import ConvexHull
    c = Chiziq(p, 'orqa', n, chet=chet); q = p.orqa; yb, E0, j = p.past(q); xa, X = p.oxir(q); e = int(np.argmax(X * q['yon'] < xa * q['yon'])); yt = np.quantile(yb[:e], .8) + .03; k = (p.Y > yt) & (p.Y < yt + .15); E = np.nanmax(np.where(k, q['R'], np.nan), 1); th = q['th']; ok = np.isfinite(E); x = q['c'] - E * np.cos(th); z = E * np.sin(th); ok &= x < p.xo - p.ro * .6; P = np.concatenate([np.stack([x[ok], z[ok]], 1), np.stack([x[ok], -z[ok]], 1)]); H = P[ConvexHull(P).vertices]; H = np.concatenate([H, H[:1]])
    d = np.stack([-np.cos(th), np.sin(th)], 1); o = A([q['c'], 0]); R = np.zeros(len(th)) # nur-ko'pburchak kesishuvi
    for a, b in zip(H[:-1], H[1:]): e1 = b - a; den = d[:, 0] * e1[1] - d[:, 1] * e1[0]; w = a - o; t = (w[0] * e1[1] - w[1] * e1[0]) / np.where(np.abs(den) < 1e-12, 1e-12, den); u = (w[0] * d[:, 1] - w[1] * d[:, 0]) / np.where(np.abs(den) < 1e-12, 1e-12, den); R = np.where((t > 0) & (u >= 0) & (u <= 1), np.maximum(R, t), R)
    Xh = q['c'] - R * np.cos(th); e = int(np.argmax(Xh > xa)); R = ol(R, 1.5); c0, c1 = q['c'] - R[:e] * np.cos(th[:e]), R[:e] * np.sin(th[:e]); L = yoy(np.stack([c0, c1], 1)); s_ = np.linspace(0, L[-1] - chet, n); c.u = s_; c.L = float(s_[-1]); c.t = s_ / c.L; c.C = np.stack([np.interp(s_, L, c0), np.interp(s_, L, c1)], 1); T = np.gradient(np.concatenate([(c.C[1:3] * [1, -1])[::-1], c.C]), axis=0)[2:]; T = ol(T.T, 1.).T; T[0] = [0, 1]; T = bir(T); c.n = np.stack([T[:, 1], -T[:, 0]], 1) * -1
    y = mn(md(yb[:e], 9, mode='nearest'), 9, mode='nearest'); y = np.interp(s_, L, y); zz = c.C[:, 1]; lim = np.full(n, 9.)
    for z0, z1, yy in TQ.get(p.m.n, ()): lim = np.minimum(lim, np.where((zz > z0 - .035) & (zz < z1 + .035), yy - .006, 9))
    c.lim = lim; y = np.minimum(y, lim - .012)
    for _ in range(3): y = np.minimum(ol(y, 2.6), lim - .012)
    c.yb = y; return c
def fence(c, u, y0, H, i0, t=.0052, yot=.10): # chiziqning oxirgi qismidagi tik to'siq: H(s) balandlik, yot: tashqariga og'ish
    s = slice(i0, None); U = np.broadcast_to(u, c.t.shape); Y = np.broadcast_to(y0, c.t.shape); H = np.maximum(np.broadcast_to(H, c.t.shape), .002); P = c.nuq(np.stack([U - t, U, U + yot * H, U + yot * H - .0012, U - t + yot * H + .0012, U - t + yot * H], 1), np.stack([Y, Y, Y + H - .0015, Y + H, Y + H, Y + H - .0015], 1)); return loft(P[s])
def old_splitter(t, p, kuch=1.): # poyga splitteri: yassi plita, tik to'siq, tayanch sim, kanardlar
    c = Chiziq(p, 'old', 45); m = p.m; yp = max(float(c.yb.min()) - .016, min(p.ymin - .002, .05) if p.ymin < .06 else .058); pr = (.052 + .024 * ss(.45, .92, c.t)) * kuch; h = .0055; xg = p.xf + m.ty[0][0] + .035 # shinaga tegmasin
    ich = np.full(c.t.shape, -.30); k = (c.C[:, 0] - xg) / np.maximum(c.n[:, 0], .05); ich = np.maximum(ich, -np.maximum(k, .004)); ich = ol(ich, 1.)
    P = c.nuq(np.stack([ich, pr - .006, pr - .0015, pr, pr - .0015, pr - .006, ich], 1), np.stack([yp - h + 0 * pr, yp - h + 0 * pr, yp - h * .6 + 0 * pr, yp + 0 * pr, yp + h * .6 + 0 * pr, yp + h + 0 * pr, yp + h + 0 * pr], 1)); t.q(loft(P, (0, 1)), 1, 30)
    # plita ustidan bamper ostigacha qora devor
    yk = c.yb + .014; uk = tolda(c.yuz(yk), -.03, -.05); uk = ol(np.minimum(uk, .0), 1.5) - .004; Q = c.nuq(np.stack([np.minimum(uk, pr - .02), uk, uk - .05, uk - .06], 1), np.stack([yp + 0 * pr, yk + .004, yk + .004, yp + 0 * pr], 1)); t.q(loft(Q, (0, 1)), 3, 40)
    H = .092 * kuch * ss(.80, .93, c.t) * (1 - .25 * ss(.965, 1, c.t)); t.q(fence(c, pr - .003, yp, H, int(.80 * 44)), 1, 30) # chetki to'siq
    for zq in SIM.get(m.n, (.235, .50)): # tayanch simlar
        i = int(np.argmin(np.abs(c.C[:, 1] - zq))); a = None
        for dy in (.17, .15, .19, .21, .13, .23, .11):
            u = c.yuz(np.full(45, yp + dy))[i]; ub = c.yuz(np.full(45, yp + dy + .02))[i]
            if np.isfinite(u) and u > -.075 and np.isfinite(ub) and abs(ub - u) < .03: a = (u, yp + dy); break
        if a is None: continue
        g = lambda u, y: A([c.C[i, 0] + c.n[i, 0] * u, y, c.C[i, 1] + c.n[i, 1] * u]); A0 = g(pr[i] * .62, yp + h); A1 = g(a[0] - .004, a[1]); d = bir(A1 - A0); t.q(nay([A0, lerp(A0, A1, .5), A1], .0033, 6), 5, 50, 0, 1); [t.q(nay([q, q + e * .010, q + e * .020], .0072, 7), 6, 40, 0, 0) for q, e in ((A0 - d * .002, d), (A1, -d))]
    kanard(t, c, yp)
FARA = dict(lochin=(.47, .515, .708), bori=(.53, .575, .702), arslon=(.475, .775, .975), chavandoz=(.50, .585, .748), safar=(.45, .54, .70), furgon=(.42, .62, .79)) # o'z mashinalarimiz faralari: |z| dan boshlab, y oralig'i
def fara(c, y, I): # kanard ildizi faraga tushadimi
    n = c.p.m.n; z = c.C[I, 1]
    if n in FARA: z0, y0, y1 = FARA[n]; return bool(((z > z0 - .02) & (y[I] > y0 - .030) & (y[I] < y1 + .030)).any())
    o = np.stack([c.C[:, 0] + c.n[:, 0] * .35, y, c.C[:, 1] + c.n[:, 1] * .35], 1)[I]; d = np.stack([-c.n[:, 0], 0 * y, -c.n[:, 1]], 1)[I]; tg = c.p.m.ot(o, d, ('oyna',)); tk = c.p.m.ot(o, d, ('kuzov',)); return bool((tg < tk + .02).any())
def kanard(t, c, yp): # bamper burchagidagi ikki qanotcha: sirt eng silliq bo'lgan balandlik tanlanadi
    n = len(c.t); i0, i1 = int(.50 * (n - 1)), int(.93 * (n - 1)); I = np.arange(i0, i1 + 1); B = []
    ys = np.arange(yp + .125, yp + .46, .018); ko = .115 # orqaga ko'tarilish qiyaligi
    for y0 in ys:
        y = y0 + ko * (c.u - c.u[i0]); u = c.yuz(y)[I]; ok = np.isfinite(u); 
        if ok.mean() < .97 or np.nanmin(u) < -.20 or fara(c, y, I) or fara(c, y + .03, I): B.append(9.); continue
        B.append(float(np.abs(np.diff(u, 2)).max() * 6 + np.abs(np.diff(u)).max()))
    B = A(B); L = []
    for k in np.argsort(B):
        if B[k] < .14 and all(abs(ys[k] - ys[q]) > .098 for q in L): L.append(k)
        if len(L) == 2: break
    for k in L:
        y = ys[k] + ko * (c.u - c.u[i0]); u = ol(tolda(c.yuz(y), 0), .8); v = np.clip((c.u - c.u[i0]) / (c.u[i1] - c.u[i0]), 0, 1); w = .078 * np.sin(np.pi * np.clip(v, 0, 1) ** .8 * .62) ** .8 + .003; h = .0024; ku = .016 * ss(.2, 1, v); P = c.nuq(np.stack([u - .012, u + w * .7, u + w - .002, u + w, u + w - .002, u + w * .7, u - .012], 1), np.stack([y - h, y - h + ku * .35, y - h + ku, y + ku + .001, y + h + ku + .002, y + h + ku * .35, y + h], 1)); t.q(loft(P[I]), 1, 35); j = I[-1]; H = .030 * ss(.62, .95, v); t.q(fence_ij(c, u + w - .002, y + ku, H, int(.6 * (i1 - i0)) + i0, i1), 1, 30)
def fence_ij(c, u, y, H, a, b, t=.0045): H = np.maximum(H, .002); P = c.nuq(np.stack([u - t, u, u + .12 * H, u - t + .12 * H], 1), np.stack([y - .002, y - .002, y + H, y + H], 1)); return loft(P[a:b + 1])
def etak(t, p, keng=.056, kuch=1.): # keng yon etak: pichoq plita + yopishgan bort + orqa tik qanotcha
    c = Chiziq(p, 'yon', 41); yp = max(float(np.quantile(c.yb, .1)) - .012, .052 if p.ymin > .04 else .03); h = .0055; w = ss(0, .045, c.t) * ss(0, .02, 1 - c.t); f = keng * (.55 + .45 * ss(.0, .5, c.t)) * (.25 + .75 * w); P = c.nuq(np.stack([-.09 + 0 * f, f - .006, f - .0015, f, f - .0015, f - .006, -.09 + 0 * f], 1), np.stack([yp - h + 0 * f, yp - h + 0 * f, yp - h * .6 + 0 * f, yp + 0 * f, yp + h * .6 + 0 * f, yp + h + 0 * f, yp + h + 0 * f], 1)); t.q(loft(P), 1, 30)
    U, Y = lab_kes(c, .010 + .030 * w, .004 + .010 * w, .05, .004); t.q(loft(c.nuq(U, np.maximum(Y, yp))), 1, 34)
    H = .115 * kuch * ss(.80, .955, c.t) * (1 - .12 * ss(.97, 1, c.t)); t.q(fence(c, f - .003, yp, H, int(.80 * 40)), 1, 30); H = .040 * (1 - ss(.02, .16, c.t)) * ss(0, .01, c.t + .004); i1 = int(.18 * 40); t.q(fence_ij(c, f - .003, yp + 0 * f, H, 0, i1), 1, 30, 0, 0)
def diffuzor(t, p, b): # to'liq orqa diffuzor: lab + qiya tag + qanotchalar
    m = p.m; c = orqa_chiziq(p); w = ss(0, .04, 1 - c.t); hh = np.clip(np.minimum(.034, c.lim - c.yb - .004), .006, .034); hh = np.minimum(ol(hh, 1.2), np.maximum(c.lim - c.yb - .003, .005)); f = (.010 + .012 * ss(.4, .9, c.t)) if b == 1 else (.024 + .016 * ss(.4, .9, c.t)); U, Y = lab_kes(c, hh * (.3 + .7 * w), f * (.3 + .7 * w), .11, .012); t.q(loft(c.nuq(U, Y), (0, 1)), 1, 34)
    zd = m.zt[1] - m.ty[1][2] - .035; zz = np.linspace(0, zd, 15); xr = np.interp(zz, c.C[:, 1], c.C[:, 0]) + .006; yr = np.interp(zz, c.C[:, 1], c.yb) - .004; L = .50 if b == 1 else .66; k = Kuz(m); fl = np.nanmin(np.where((q := k.tag(np.linspace(p.xo + .25, p.xo + .9, 8)[:, None], np.linspace(0, zd, 5)[None])) > .02, q, np.nan)); fl = min(float(fl) - .003, float(yr.min()) - .035); v = np.linspace(0, 1, 11); X = xr[:, None] + L * (1 - v)[None]; Yt = fl + (yr[:, None] - fl) * (v ** 1.7)[None]; h = .004
    T = np.concatenate([np.stack([X, Yt + h, np.broadcast_to(zz[:, None], X.shape)], -1), np.stack([X, Yt - h, np.broadcast_to(zz[:, None], X.shape)], -1)[:, ::-1]], 1); t.q(loft(T, (0, 1)), 2 if b == 1 else 1, 30)
    fz = (.15, .40) if b == 1 else (.105, .265, .425); ext, dep = (.004, .0) if b == 1 else (.034, .016)
    for zq in tuple(fz) + (zd - .004,):
        x = np.interp(zq, zz, xr); Yq = A([np.interp(zq, zz, Yt[:, i]) for i in range(11)]); yuq = .040 * ss(L, L * .45, L * (1 - v)) if zq > zd - .01 else 0 * v; Xq = x + L * (1 - v); i0 = 2; bot = fl - dep; P = np.concatenate([np.stack([Xq[i0:], Yq[i0:] - .002 + yuq[i0:] + (np.maximum(0, Yq[-1] - Yq[i0:]) * .75 * ss(.0, .5, v[i0:]) if zq > zd - .01 else 0)], 1), [[x - ext * .35, Yq[-1] - .010], [x - ext, lerp(Yq[-1], bot, .55)], [x - ext * .75, bot + .012], [x - ext * .3 + .012, bot]], [[Xq[i0] + .05, fl - .001 - dep * .3]]]); r = np.zeros(len(P)); r[-4:-1] = .02, .016, .01; t.q(plita(yumaloq(P, r, 4), [0, 0, zq], [1, 0, 0], [0, 1, 0], .0065 if zq < zd - .01 else .008, .0015), 1, 30)
FZ = dict(svj=(.13, .36, .60), t4=(.09, .25, .66), chiron=(.31, .47, .64), r8=(.17, .34, .50), m3=(.15, .32), agera=(.20, .37, .54), mistral=(.38, .53, .68), laf=(.22, .34, .47), genesis=(.12, .33, .55), amg=(.10, .24, .42), mie=(.10, .34, .47), cla=(.14, .34), cls=(.16, .36), u9=(.12, .30, .52), rennsport=(.17, .36), huayra=(.14, .31, .48))
def qanotcha(t, p, b): # zavod diffuzori ostiga qo'shiladigan akula qanotchalari
    m = p.m; k = Kuz(m); zs = FZ[m.n]
    for zq in zs if b > 1 else zs[-2:]:
        xs = np.linspace(-2.6, -1.3, 131); yu = np.nanmin(np.stack([k.tag(xs, np.full(131, zq + e)) for e in (-.012, 0, .012)]), 0); ok = np.isfinite(yu) & (yu < .40) & (yu > .02); xe = xs[np.argmax(ok)]; q = ok & (xs < xe + .50) & (xs >= xe); X = xs[q]; Yu = md(yu[q], 3); low = float(np.quantile(Yu[X < xe + .10], .25)); old = float(Yu[X > X[-1] - .10].min()); LL = X[-1] - xe; d = .050 if b > 1 else .026; ex = .032 if b > 1 else .008; yb = max(min(low, old + .02) - d, .060); f = lambda x: lerp(low, old, (x - xe) / LL); em = .016
        P = A([[X[-1], old + em], [xe + .5 * LL, f(xe + .5 * LL) + em], [xe + .06, f(xe + .06) + em + .006], [xe - .004, low + em + .010], [xe - ex, lerp(low, yb, .42)], [xe - ex * .75, yb + .010], [xe - ex * .2 + .016, yb], [xe + .45 * LL, min(yb + .010, f(xe + .45 * LL) - .010)], [X[-1] - .03, old - .004]]); t.q(plita(yumaloq(P, [0, 0, 0, .008, .020, .012, .012, .05, .01], 4), [0, 0, zq], [1, 0, 0], [0, 1, 0], .007, .0015), 1, 30)
def arka_chet(p, a, n=73): # arka chetining radiusi (yon ko'rinishda) va kuzov yuzasi: phi 0 = oldinga, 90 = yuqoriga
    m = p.m; xc = m.wx[a]; yc = m.arka[a][0]; rt = m.ty[a][0]; ph = np.radians(np.linspace(-28, 208, n)); rr = np.arange(rt - .03, rt + .24, .004); X = xc + rr[None] * np.cos(ph)[:, None]; Y = yc + rr[None] * np.sin(ph)[:, None]; Z = 1.9 - m.ot(np.stack([X, Y, np.full(X.shape, 1.9)], -1).reshape(-1, 3), [0, 0, -1], ('kuzov',)).reshape(X.shape); Z = np.where(np.isfinite(Z) & (Z > .3), Z, np.nan)
    zr = np.nanmax(np.where(rr[None] < rt + .16, Z, np.nan), 1); ok = Z > (zr - .030)[:, None]; j = np.argmax(ok, 1); r0 = rr[j]; bor = np.isfinite(zr) & ok.any(1); return dict(xc=xc, yc=yc, ph=ph, rr=rr, Z=Z, r0=r0, zr=zr, bor=bor)
def kengaytir(t, p, iz=.036, wf=.088): # boltli arka kengaytirgichlari
    m = p.m
    for a in (0, 1):
        q = arka_chet(p, a); ph, r0, zr = q['ph'], ol(md(q['r0'], 7, mode='nearest'), 1.6), q['zr']; ys = q['yc'] + (r0 + .03) * np.sin(ph); yq = float(np.interp(0, [0, 1], [0, 1])) ; past = p.ymin + .035 if p.ymin > .06 else .085; yon = Chiziq(p, 'yon', 21); past = max(past, float(np.median(yon.yb)) + .012)
        k = q['bor'] & (ys > past); i = np.nonzero(k)[0]; mid = len(ph) // 2; i0 = mid
        uz = np.zeros(len(ph), bool) # arka cheti uzilgan joy (shamollatish tirqishi): kengaytirgich shu yerda tugaydi
        if m.n in UZIQ: rq = md(q['r0'], 3, mode='nearest'); zq_ = md(np.where(np.isfinite(zr), zr, 0), 3, mode='nearest'); uz[1:] = (np.abs(np.diff(rq)) > .010) | (np.abs(np.diff(zq_)) > .045)
        mid = int(np.argmin(np.abs(ph - np.radians(UZIQ.get(m.n, (90, 90))[a])))) if m.n in UZIQ else mid; i0 = mid
        while i0 > 0 and k[i0 - 1] and not uz[i0]: i0 -= 1
        i1 = mid
        while i1 < len(ph) - 1 and k[i1 + 1] and not uz[i1 + 1]: i1 += 1
        f = np.linspace(ph[i0], ph[i1], 49); R0 = np.interp(f, ph, r0); g = np.where(np.isfinite(q['Z']), q['Z'], 0) > (zr - .060)[:, None]; g |= q['rr'][None] < (r0 + .012)[:, None]; kw = np.array([q['rr'][np.argmin(b) - 1] if not b.all() else q['rr'][-1] for b in g]) - r0 - .010; kw = np.interp(f, ph, ol(mn(np.minimum(kw, wf), 5, mode='nearest'), 2.)); kw = np.minimum(np.maximum(kw, .030), max(.048, float(np.quantile(kw, .12)))); zt = m.zt[a] + iz + .012; e = np.stack([np.cos(f), np.sin(f)], 1); un = np.linspace(0, 1, 49); uch = np.minimum(ss(0, .10, un), ss(0, .10, 1 - un)); W_ = np.minimum(wf * (.62 + .38 * uch), kw); b1, b2 = W_ * .23, W_ * .43; P0 = lambda r: np.stack([q['xc'] + r * e[:, 0], q['yc'] + r * e[:, 1]], 1)
        def zb(r): P = P0(r); z = 1.9 - m.ot(np.column_stack([P, np.full(49, 1.9)]), [0, 0, -1], ('kuzov',)); z = np.where(np.isfinite(z) & (z > .3), z, np.nan); g = np.isfinite(z); z = np.interp(np.arange(49), np.nonzero(g)[0], z[g]); return ol(mx(md(z, 5, mode='nearest'), 3, mode='nearest'), 1.2)
        z1, z2, z3 = zb(R0 + W_), zb(R0 + W_ - b1), zb(R0 + W_ - b2); ze = np.minimum(zb(R0 + .014), zt); zo = np.maximum(zt - .012 * (1 - uch), np.maximum(z2, z3) + .012); S = []
        def q3(r, z): P = P0(r); return np.column_stack([P, z])
        cr = lambda v: lerp(R0 + W_ - b2, R0 + .002, v); cz = lambda v: lerp(z3 + .0065, zo, np.sin(v * np.pi / 2) ** .82)
        L = [q3(R0 + W_, z1 - .016), q3(R0 + W_, z1 + .0035), q3(R0 + W_ - .003, z1 + .0060), q3(R0 + W_ - b1, z2 + .0070), q3(cr(0.), z3 + .0075)] + [q3(cr(v), cz(v)) for v in (.10, .25, .45, .68, .88, 1.)] + [q3(R0 - .003, zo - .0025), q3(R0 - .005, zo - .010), q3(R0 - .004, np.maximum(ze - .06, 0)), q3(R0 + .02, np.maximum(ze - .07, 0))]
        t.q(loft(np.stack(L, 1)), 8 if a and m.n == 'chiron' else 7, 32); s = yoy(P0(R0 + W_ - b1 * .6)); nb = int(s[-1] / .115); zq = lerp(z1 + .006, z2 + .007, .5)
        for j in range(nb): v = (j + .5) / nb * s[-1]; i = int(np.argmin(np.abs(s - v))); P = P0(R0 + W_ - b1 * .6); g = A([P[i, 0], P[i, 1], zq[i]]); nz = bir(A([-(z1[i] - z2[i]) / b1[i] * e[i, 0], -(z1[i] - z2[i]) / b1[i] * e[i, 1], 1.])); t.q(bolt(g, nz, .0062, .0032), 6, 30, 0, 0)
def toplam(n, b, m=None): # b: 1 sport, 2 poyga (3 = poyga + kengaytirgich)
    m = m or Mash(n, yalang=2); p = Past(m); t = Toplam()
    if b == 1:
        for joy in ('old', 'yon'): c = Chiziq(p, joy); w = ss(0, .10, c.t) * ss(0, .06, 1 - c.t) if joy == 'yon' else ss(0, .05, 1 - c.t); U, Y = lab_kes(c, .012 + .043 * w, .004 + (.018 + .016 * ss(.35, .9, c.t)) * w); t.q(loft(c.nuq(U, Y), (1 if joy == 'yon' else 0, 1)), 1, 34)
    else: old_splitter(t, p); etak(t, p)
    (diffuzor if n in TOLIQ else qanotcha)(t, p, min(b, 2))
    if b == 3: kengaytir(t, p)
    return t
if __name__ == '__main__':
    import time; IM = []; b = int(sys.argv[2])
    for n in sys.argv[3:]: m = Mash(n, yalang=2); t0 = time.time(); t = toplam(n, b, m); IM.append(rasm(m, (((4.9, .95, 2.9), (1.0, .38, .1), 18), ((1.0, .95, 6), (.1, .42, 0), 26), ((-5.0, .85, 2.7), (-1.1, .38, .1), 18), ((-5.0, .30, .5), (-1.1, .38, .1), 22)), korish(t), W=640, H=330)); print(n, 'tri', sum(len(a[0]) for a in t.L) * 2, round(time.time() - t0, 1))
    Image.fromarray(np.concatenate(IM)).save(W + sys.argv[1], quality=88)
