# chiz.py: qo'lqop, manjet va yeng teksturasi: T1 = normal xy + AO, T2 = urg'u rangi, yorqinlik (ildiz), g'adirlik
import sys, time; sys.path.insert(0, 'tools/qol')
from yasa import *; from PIL import Image, ImageDraw, ImageFont
SS = 2; N = 1024 * SS; SUR_ = 9.; g_ = np.random.default_rng(7); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mm = .001
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def raster(U, A): # U (t,3,2) piksel, A (t,3,k): nuqta qiymatlarini teksturaga yoyish
    k = A.shape[2]; M = np.zeros((N, N, k), 'f4'); I = np.full((N, N), -1, 'i4'); U = U * SS
    for t in range(len(U)):
        a, b, c = U[t]; x0, y0 = np.floor(U[t].min(0)).astype(int); x1, y1 = np.ceil(U[t].max(0)).astype(int) + 1; x0, y0 = max(x0, 0), max(y0, 0); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, min(x1, N)) + .5, np.arange(y0, min(y1, N)) + .5); w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; w0 = 1 - w1 - w2; q = (w0 > -.02) & (w1 > -.02) & (w2 > -.02)
        if q.any(): yy, xx = np.where(q); w = np.stack([w0[q], w1[q], w2[q]], 1); M[yy + y0, xx + x0] = w @ A[t]; I[yy + y0, xx + x0] = t
    return M, I
def tolat(M, I): # orol tashqarisini eng yaqin piksel bilan to'ldirish
    i = nd.distance_transform_edt(I < 0, return_distances=False, return_indices=True); return M[i[0], i[1]]
def metr(P, U): # uchburchak bo'yicha |dP/du|, |dP/dv| (m / piksel)
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; u1, u2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; d = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; d = np.where(np.abs(d) < 1e-9, 1e-9, d); a = (e1 * u2[:, 1:2] - e2 * u1[:, 1:2]) / d[:, None]; b = (e2 * u1[:, 0:1] - e1 * u2[:, 0:1]) / d[:, None]; return np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1)
def yozuv(t, h, tr=0): # oq-qora yozuv rasmi (h piksel balandlik)
    f = ImageFont.truetype(FONT, int(h * 1.38)); b = f.getbbox(t); im = Image.new('L', (b[2] - b[0] + 8 + tr * len(t), b[3] - b[1] + 8)); d = ImageDraw.Draw(im); x = 4 - b[0]
    for ch in t: d.text((x, 4 - b[1]), ch, 255, font=f); x += f.getlength(ch) + tr
    a = np.asarray(im, 'f4') / 255; k = np.where(a.any(0))[0]; r = np.where(a.any(1))[0]; return a[r[0]:r[-1] + 1, k[0]:k[-1] + 1]
def qoy(M, a, cx, cy, w, h, rot=0): # yozuvni joylash; rot 0: o'qish +x, tepasi -y; rot 1: o'qish +y, tepasi +x; flip lar tashqarida
    if rot: a = np.rot90(a, -1)
    im = np.asarray(Image.fromarray((a * 255).astype('u1')).resize((int(w), int(h)), Image.LANCZOS), 'f4') / 255; x, y = int(cx - w / 2), int(cy - h / 2); M[y:y + im.shape[0], x:x + im.shape[1]] = np.maximum(M[y:y + im.shape[0], x:x + im.shape[1]], im)
def aov(V, F, sc, n=96, far=.11, sgn=1): # nuqtadagi soya
    nn = normal(V, F) * sgn; R = Nur(sc); a = np.zeros(len(V)); g = np.random.default_rng(5)
    for _ in range(n): v = g.normal(size=V.shape); v /= np.linalg.norm(v, axis=1, keepdims=True); v = nn + v; v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9; i, tf, _, _ = R.otib(V + nn * .0009, v); a += np.where((i < 0) | (tf > far), 1, np.clip(tf / far, 0, 1) ** 1.5 * .8)
    return a / n
def pastki(Y, y, s, f): # yeng past to'ri nuqta normallariga to'g'ri keladigan qiyalik: (dh/dx, dh/dy) metr/metr
    su = np.unique(Y['s']); n = len(su); G = Y['g'].reshape(n, -1); m = G.shape[1] - 1; r_ = np.concatenate([y.rad(np.full(m, a), Y['f'][:m]).mean(keepdims=True) for a in su]); dx = 2 * np.pi / m * r_[:, None]; C = G[:, :m]; gx = (np.roll(C, -1, 1) - np.roll(C, 1, 1)) / 2 / dx; gy = np.gradient(C, su, axis=0); gx, gy = (np.concatenate([a, a[:, :1]], 1) for a in (gx, gy)); ix = [np.interp(s, su, np.arange(n)), ((f - Y['f0']) / (2 * np.pi) % 1.0000001) * m]; return [nd.map_coordinates(a, ix, order=1, mode='nearest') for a in (gx, gy)]
def bajar(o, log=1):
    t0 = time.time(); r = o['r']; y = o['y']; K, Y, C = o['kaft'], o['yeng'], o['manjet']; H, W = r['H'], r['W']; from u2 import silq; ra, _ = silq(r['c'], r['dr'], r['rho'], .10); ra = ra @ H.T + W
    sc = np.concatenate([ra] + [X['V'][uch(X['F'])] for X in (K, Y, C)]); sg = {}
    for nm, X in (('kaft', K), ('yeng', Y), ('manjet', C)): nn = normal(X['V'], X['F']); X['ao'] = aov(X['V'], X['F'], sc); X['N'] = nn
    if log: print('ao', round(time.time() - t0, 1))
    hz = np.zeros((N, N), 'f4'); ur = np.zeros((N, N), 'f4'); yo = np.full((N, N), .036, 'f4'); gd = np.full((N, N), .85, 'f4'); ao = np.ones((N, N), 'f4'); mu = np.full((N, N), .0005, 'f4'); mv = np.full((N, N), .0005, 'f4'); I = np.full((N, N), -1, 'i4'); sh = lambda s, g=g_: (lambda n: (n / n.std()).astype('f4'))(nd.gaussian_filter(g.normal(size=(N, N)).astype('f4'), s)); mayda, orta, keng = sh(1.1), sh(7.), sh(30.)
    # ---- kaft
    nm = r['nm']; Wk = r['Wk'][K['u']]; wf = np.stack([Wk[:, [nm.index('finger%d-%d' % (f, k)) for k in (1, 2, 3)]].sum(1) for f in range(1, 6)], 1); Rn = -normal(K['R'], K['F']); T = uch(K['F']); q = np.concatenate([np.arange(len(K['F']))] * 2); UT = np.concatenate([K['U'][:, [0, 1, 2]], K['U'][:, [0, 2, 3]]]); at = np.concatenate([K['R'], Rn, wf, K['ao'][:, None]], 1); M, Ik = raster(UT, at[T]); a_, b_ = metr(K['V'][T], UT); k = Ik >= 0; m = M[k]; P, Nn, wF = m[:, :3], m[:, 3:6], m[:, 6:11]; Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); hh = np.zeros(len(P)); u_ = np.zeros(len(P)); yy = np.full(len(P), .040); gg = np.full(len(P), .88); A, B = P[:, 0] / mm, P[:, 1] / mm; ds = Nn[:, 2]; may, ort, kn = mayda[k], orta[k], keng[k]
    fi = np.argmax(wF, 1); fw = wF.max(1); bn = r['bn']; l = np.full(len(P), -99.); th = np.zeros(len(P)); rd = np.full(len(P), 9.); J2 = np.zeros(len(P)); J3 = np.zeros(len(P)); Lt = np.ones(len(P)); sd = np.zeros(len(P))
    for f in range(5): # barmoq bo'ylab koordinatalar
        pt = [bn['finger%d-%d' % (f + 1, i)]['h'] for i in (1, 2, 3)] + [bn['finger%d-3' % (f + 1)]['t']]; pt = np.array(pt); z = np.where((fi == f) & (fw > .35))[0]; Q = P[z]; best = np.full(len(z), 1e9); L0 = 0
        for i in range(3):
            v = pt[i + 1] - pt[i]; ln = np.linalg.norm(v); v = v / ln; t = np.clip((Q - pt[i]) @ v, 0 if i else -.03, ln if i < 2 else ln + .02); c = pt[i] + t[:, None] * v; e = Q - c; d = np.linalg.norm(e, axis=1); w = d < best; dn = np.array([0, 0, 1.]) if f else np.cross(v, r['bax']); dn = nz(dn - v * (dn @ v)); la = np.cross(v, dn); s = z[w]; best[w] = d[w]; l[s] = (L0 + t[w]) / mm; th[s] = np.degrees(np.arctan2(e[w] @ dn, e[w] @ la)); rd[s] = d[w] / mm; L0 += ln
        s = z; q1, q2 = np.linalg.norm(pt[1] - pt[0]) / mm, np.linalg.norm(pt[2] - pt[1]) / mm; J2[s], J3[s], Lt[s] = q1, q1 + q2, L0 / mm
    fg = st(.45, .62, fw) * (l > -20); thumb = fi == 0; dors = np.where(fg > .5, np.sin(np.radians(th)), ds) # 1 - orqa tomon
    # asosiy bo'laklar: kaft ichi - zamsha, orqasi - mato
    ich = st(.10, -.10, dors + .02 * ort * 0); yy = yy * (1 - ich) + .052 * ich; gg = gg * (1 - ich) + .95 * ich; hh += .00009 * may * ich + .00005 * may * (1 - ich) + .00010 * ort
    # yon choklar (barmoqning ikki yonida): tashqi qirrali chok
    yon = np.minimum(np.abs(np.abs(th) - 0), np.abs(np.abs(th) - 180)); dm = np.radians(yon) * rd; chok = fg * st(4, 10, l) * st(1.5, 4., Lt + 7 - l + 3); hh += chok * (.0010 * np.exp(-(dm / .85) ** 2) - .00035 * np.exp(-((dm - 2.0) / .8) ** 2)); tik = .5 + .5 * np.cos(l / 2.4 * 2 * np.pi); hh += chok * .00022 * tik * np.exp(-((dm - .1) / .8) ** 2); yy *= 1 - .35 * chok * np.exp(-((dm - 1.7) / .7) ** 2)
    # bo'g'im ustidagi qovurg'a (cho'ziluvchan) - PIP
    j2 = np.exp(-((l - J2) / 8.5) ** 4) * fg * st(.35, .75, dors); hh += j2 * .00042 * np.cos((l - J2) / 3.1 * 2 * np.pi); yy *= 1 - .25 * j2 * (.5 - .5 * np.cos((l - J2) / 3.1 * 2 * np.pi)); j3 = np.exp(-((l - J3) / 4.5) ** 4) * fg * st(.3, .7, dors) * ~thumb; hh += j3 * .00030 * np.cos((l - J3) / 3.0 * 2 * np.pi)
    # barmoq orqasidagi urg'u chizig'i (bo'g'imlar orasida)
    t1 = st(.0, 1.2, l - (J2 + 11)) * st(.0, 1.2, (J3 + np.where(thumb, 2, 9)) - l) * fg; t1 = np.where(thumb, st(0, 1.2, l - (J2 + 9)) * st(0, 1.2, (J2 + 27) - l) * fg, t1); wd = np.abs(np.radians(90 - th) * rd); p1 = t1 * st(.8, -.8, wd - np.where(thumb, 8.0, 5.0)); u_ = np.maximum(u_, p1); hh += .00055 * p1; yy = yy * (1 - p1) + .5 * p1; gg = gg * (1 - p1) + .55 * p1
    # qo'l orqasidagi urg'u panel: egri chegaralar
    lo = np.interp(A, [8, 40, 70, 92], [-17, -26, -33, -35]); hi = np.interp(A, [8, 34, 60, 92], [20, 33, 39, 43]); dc = np.minimum(np.minimum(B - lo, hi - B), np.minimum(A - 14, 86 - np.abs(B - 5) * .14 - A)); od = st(.15, .35, ds) * (1 - fg * st(-4, 4, l)); p2 = st(-.5, .5, dc) * od; u_ = np.maximum(u_, p2); yy = yy * (1 - p2) + .5 * p2; hh += .0007 * p2
    oq = np.exp(-((dc + 2.2) / 1.0) ** 4) * od; yy = yy * (1 - oq) + .62 * oq; u_ *= 1 - oq; hh += .00045 * oq # oq hoshiya
    for z0 in (2.6, 4.6): s_ = np.exp(-((dc - z0) / .45) ** 2) * od; pr = (A + B) if 0 else A * .8 + B * .9; hh += -.00022 * s_ + .00030 * s_ * (np.cos(pr / 2.6 * 2 * np.pi) > -.2); yy *= 1 + .25 * s_ * (np.cos(pr / 2.6 * 2 * np.pi) > -.2)
    # bo'g'im yostiqchalari (MCP): qirrali rezina
    for f in range(2, 6):
        c = bn['finger%d-1' % f]['h'] / mm; dx, dy = A - c[0] - 1.0, (B - c[1]) - (A - c[0]) * (.10 if f == 2 else -.05 if f == 3 else -.16 if f == 4 else -.24); sx, sy = (11.5, 7.6) if f < 5 else (9.5, 6.6); dd = np.sqrt(np.maximum(np.abs(dx) - sx + 4, 0) ** 2 + np.maximum(np.abs(dy) - sy + 4, 0) ** 2) - 4; p = st(.9, -1.3, dd) * st(.1, .35, ds + .25 * (l > 0)); hh += p * (.0019 - .00055 * (np.abs(((dx + 60) % 5.2) - 2.6) < .7) * st(0, -2.5, dd)); yy = yy * (1 - p) + .020 * p; gg = gg * (1 - p) + .46 * p; u_ *= 1 - p; ln = np.exp(-((dd - 1.6) / .8) ** 2) * st(.1, .35, ds) * .0003; hh -= ln
    # bosh barmoq va ko'rsatkich orasidagi tortilgan burmalar
    wb = np.exp(-(((A - 62) / 26) ** 2 + ((B - 46) / 15) ** 2)); hh += .0011 * wb * np.maximum(0, np.cos((A * .62 - B * .55 + 2.6 * kn) / 9.4 * 2 * np.pi)) ** 1.5; wb = np.exp(-(((A - 16) / 11) ** 2)) * (1 - fg); hh += .00085 * wb * np.maximum(0, np.cos((A + 3.0 * kn + .22 * B) / 8.4 * 2 * np.pi)) ** 1.4 # bilak oldi
    # kaft ichi: silikon naqsh (olti burchak) va bukilish chiziqlari
    hx = np.stack([A / 6.4, B / 6.4], 1); s1 = hx[:, 0] - hx[:, 1] / np.sqrt(3); s2 = 2 * hx[:, 1] / np.sqrt(3); fx, fy = s1 - np.round(s1), s2 - np.round(s2); hd = np.sqrt((fx + fy / 2) ** 2 + (fy * .866) ** 2) * 6.4; nq = st(2.1, 1.5, hd) * st(-.45, -.62, dors); yy = yy * (1 - nq) + .115 * nq; gg = gg * (1 - nq) + .42 * nq; hh += .00028 * nq
    for Jx in (0 * J2 + 2, J2, J3): b = np.exp(-((l - Jx) / 1.6) ** 2) * fg * st(-.2, -.6, dors); hh -= .0007 * b; yy *= 1 - .3 * b
    M2 = np.zeros((N, N, 7), 'f4'); M2[k] = np.stack([hh, u_, yy, gg, m[:, 11], a_[Ik[k]], b_[Ik[k]]], 1); E = tolat(M2, Ik); reg = np.zeros((N, N), bool); reg[:MY[0] * SS - 8, :(YX[0] - 6) * SS] = 1
    for X, j in ((hz, 0), (ur, 1), (yo, 2), (gd, 3), (ao, 4), (mu, 5), (mv, 6)): X[reg] = E[..., j][reg]
    if log: print('kaft', round(time.time() - t0, 1))
    # ---- manjet: x - aylana, y - bilakdan kaftga
    x0, x1, y0, y1 = [v * SS for v in (*MX, *MY)]; rg = (slice(y0 - 8, min(y1 + 12, N)), slice(max(x0 - 12, 0), x1 + 12)); py, px = np.mgrid[rg]; tx = np.clip((px + .5 - x0) / (x1 - x0), 0, 1); ty = np.clip((py + .5 - y0) / (y1 - y0), 0, 1); qq = np.interp(ty * C['L'][-1], C['L'], C['qq']) / mm; V = C['V'].reshape(len(C['qq']), C['nf'] + 1, 3); ay = np.linalg.norm(np.diff(V, axis=1), axis=2).sum(1); per = np.interp(ty * C['L'][-1], C['L'], ay) / mm; cx = (tx - .5) * per # mm, 0 - haydovchi ko'radigan tomon
    fl = C['ao'].reshape(len(C['qq']), -1); aa = nd.map_coordinates(fl, [np.interp(ty * C['L'][-1], C['L'], np.arange(len(C['qq']))), tx * C['nf']], order=1); h = np.zeros(tx.shape); yq = np.full(tx.shape, .034); uq = np.zeros(tx.shape); gq = np.full(tx.shape, .86)
    lent = st(-35.5, -34.0, qq) * st(-7.0, -8.6, qq); rib = (1 - lent) * st(-72, -69, qq) * st(10.5, 8.5, qq); h += rib * .00038 * np.cos(cx / 3.4 * 2 * np.pi); yq *= 1 - .22 * rib * (.5 - .5 * np.cos(cx / 3.4 * 2 * np.pi)); uq = np.maximum(uq, lent); yq = yq * (1 - lent) + .5 * lent; gq = gq * (1 - lent) + .62 * lent; pq = st(-72.5, -73.5, qq); uq = np.maximum(uq, pq); yq = np.where(pq > .5, .5, yq)
    for z0 in (-32.6, -10.6): s_ = np.exp(-((qq - z0) / .5) ** 2); tk = np.cos(cx / 2.7 * 2 * np.pi) > -.3; h += -.0002 * s_ + .00035 * s_ * tk; yq = yq + .12 * s_ * tk
    uc = np.exp(-((cx - per * .30) / .8) ** 2) * lent; h -= .0012 * uc; yq *= 1 - .6 * uc # tasma uchi
    MAT = np.zeros((N, N), 'f4'); th_ = 12.4 / 27 * (np.interp(-8.6, C['qq'] / mm, C['L'] / C['L'][-1]) - np.interp(-34, C['qq'] / mm, C['L'] / C['L'][-1])) * (y1 - y0); t = yozuv('KARVON', 60, 7); wpx = 11.6 * t.shape[1] / t.shape[0] / (np.interp(-21, C['qq'] / mm, ay) / mm) * (x1 - x0); yc = y0 + np.interp(-21.6, C['qq'] / mm, C['L'] / C['L'][-1]) * (y1 - y0); e = np.array([.063, .265, .185]); vd = nz(W - e); rt = nz(np.cross(vd, [0, 1., 0])); j = np.argmin(np.abs(C['qq'] + .021)); tg = V[j, C['nf'] // 2 + 2] - V[j, C['nf'] // 2 - 2]; dr = np.sign(tg @ rt); t = t[::-1] if 1 else t; t = t if dr > 0 else t[:, ::-1]; xm = (x0 + x1) / 2 - dr * SUR_ / (np.interp(-21, C['qq'] / mm, ay) / mm) * (x1 - x0); qoy(MAT, t, xm, yc, wpx, th_); mt = MAT[rg]; yq = yq * (1 - mt) + .80 * mt; uq *= 1 - mt; gq = gq * (1 - mt) + .5 * mt; h += .00035 * mt; rC = [(xm - wpx * .56) / N, (yc - th_ * .62) / N, (xm + wpx * .56) / N, (yc + th_ * .62) / N]
    h += .00005 * mayda[rg]; hz[rg], ur[rg], yo[rg], gd[rg], ao[rg] = h, uq, yq, gq, aa; mu[rg] = per * mm / (x1 - x0) * SS; mv[rg] = C['L'][-1] / (y1 - y0) * SS
    # ---- yeng: x - aylana, y - bo'ylab
    x0, x1, y0, y1 = [v * SS for v in (*YX, *YY)]; rg = (slice(max(y0 - 12, 0), N), slice(x0 - 10, N)); py, px = np.mgrid[rg]; tx = np.clip((px + .5 - x0) / (x1 - x0), 0, 1); ty = np.clip((py + .5 - y0) / (y1 - y0), 0, 1); s = -.045 + ty * (Y['s1'] + .045); f = Y['f0'] + tx * 2 * np.pi; Hs = np.concatenate([Y['Hs'], Y['Hs'][:, :1]], 1); ix = [(s - Y['sh'][0]) / (Y['sh'][1] - Y['sh'][0]), (f % (2 * np.pi)) / (2 * np.pi) * 428]; h = nd.map_coordinates(Hs, ix, order=3, mode='nearest'); Hb = nd.gaussian_filter(Y['Hs'], (2.2, 2.2), mode=('nearest', 'wrap')); Hw = nd.gaussian_filter(Y['Hs'], (9, 9), mode=('nearest', 'wrap')); w3 = lambda Z: nd.map_coordinates(np.concatenate([Z, Z[:, :1]], 1), ix, order=1, mode='nearest'); cav = np.clip((w3(Hw) - h) / .0032, -.6, 1); per = 2 * np.pi * y.rad(s.ravel(), f.ravel()).reshape(s.shape).mean(1, keepdims=True) / mm; cx = (tx - .5) * per
    GL = pastki(Y, y, s, f); na = len(np.unique(Y['s'])); fl = Y['ao'].reshape(na, -1); su = np.unique(Y['s']); aa = nd.map_coordinates(fl, [np.interp(s, su, np.arange(na)), tx * (fl.shape[1] - 1)], order=1); aa = aa * (1 - .55 * np.clip(cav, 0, 1)); yq = np.full(s.shape, .036); uq = np.zeros(s.shape); gq = np.full(s.shape, .88); c0 = 4.0; ch = np.abs(cx - c0); p = st(.7, -.7, ch - 13); uq = np.maximum(uq, p); yq = yq * (1 - p) + .5 * p; ow = np.exp(-((ch - 15.4) / 1.25) ** 4); yq = yq * (1 - ow) + .62 * ow; uq *= 1 - ow; h += .00025 * p + .0003 * ow
    for z0 in (11.2, 17.8): s_ = np.exp(-((ch - z0) / .8) ** 2); tk = np.cos(s / mm / 3.0 * 2 * np.pi) > -.3; h += -.00015 * s_ + .0003 * s_ * tk
    sk = np.exp(-((np.abs(cx) - per * .5 + 3) / 1.2) ** 2); h -= .0006 * sk; MAT = np.zeros((N, N), 'f4'); t = yozuv('KARVON', 60, 9); hp = 15.5 / per.mean() * (x1 - x0); ln = 15.5 * t.shape[1] / t.shape[0] * mm / (Y['s1'] + .045) * (y1 - y0); sc_ = y.Lu + .128; yc = y0 + (sc_ + .045) / (Y['s1'] + .045) * (y1 - y0); jj = len(su) // 2; m_ = y.nuq(np.array([sc_, sc_]), np.array([Y['fk'], Y['fk'] + .1])); tg = m_[1] - m_[0]; up = nz(np.cross(rt, vd)); dr = np.sign(tg @ (up - rt)); xc = (x0 + x1) / 2 + c0 / per.mean() * (x1 - x0); a = t.T # o'qish +y; tepasi -x
    a = a if dr < 0 else a[:, ::-1]; im = np.asarray(Image.fromarray((a * 255).astype('u1')).resize((int(hp), int(ln)), Image.LANCZOS), 'f4') / 255; yy0, xx0 = int(yc - ln / 2), int(xc - hp / 2); MAT[yy0:yy0 + im.shape[0], xx0:xx0 + im.shape[1]] = im; mt = MAT[rg]; yq = yq * (1 - mt) + .80 * mt; uq *= 1 - mt; gq = gq * (1 - mt) + .6 * mt; h += .0002 * mt; rS = [(xc - hp * .62) / N, (yc - ln * .53) / N, (xc + hp * .62) / N, (yc + ln * .53) / N]; h += .00006 * mayda[rg]
    hz[rg], ur[rg], yo[rg], gd[rg], ao[rg] = h, uq, yq, gq, aa; mu[rg] = (per * mm / (x1 - x0) * SS); mv[rg] = (Y['s1'] + .045) / (y1 - y0) * SS
    # ---- normal: balandlikdan
    gsx = np.zeros((N, N), 'f4'); gsy = np.zeros((N, N), 'f4'); gsx[rg], gsy[rg] = GL
    gx = (np.roll(hz, -1, 1) - np.roll(hz, 1, 1)) / 2 * SS / np.maximum(nd.uniform_filter(mu, 5), 1e-5); gy = (np.roll(hz, -1, 0) - np.roll(hz, 1, 0)) / 2 * SS / np.maximum(nd.uniform_filter(mv, 5), 1e-5); gx, gy = gx - gsx, gy - gsy; gx, gy = np.clip(gx, -1.6, 1.6), np.clip(gy, -1.6, 1.6); cv = np.clip((nd.gaussian_filter(hz, 5) - hz) / .0011, 0, 1); ao = ao * (1 - .45 * cv); kich = lambda X: X.reshape(1024, SS, 1024, SS).mean((1, 3)); gx, gy = kich(gx), kich(gy); l_ = np.sqrt(1 + gx * gx + gy * gy); T1 = np.stack([-gx / l_ * .5 + .5, -gy / l_ * .5 + .5, np.clip(kich(ao), 0, 1)], -1); T2 = np.stack([kich(ur), np.sqrt(np.clip(kich(yo), 0, 1)), kich(gd)], -1)
    if log: print('tayyor', round(time.time() - t0, 1), 'to\'rtburchaklar', np.round(rC, 4), np.round(rS, 4))
    return (T1 * 255 + .5).astype('u1'), (np.clip(T2, 0, 1) * 255 + .5).astype('u1'), rC, rS
if __name__ == '__main__':
    o = yasa(0); T1, T2, rC, rS = bajar(o); Image.fromarray(T1).save(S + '/work/qol/T1.png'); Image.fromarray(T2).save(S + '/work/qol/T2.png'); pickle.dump(dict(rC=rC, rS=rS, o={k: v for k, v in o.items() if k != 'y'}), open(S + '/work/qol/qism.pkl', 'wb')); Image.fromarray(np.concatenate([T1, T2], 1)).resize((1600, 800), Image.LANCZOS).save(S + '/shots/qol10.png')
