# jadval.py: rul burchagi -> chap qo'l holati (yelka, tirsak, bilak, kaft) jadvali. O'ng qo'l - rulning teskari burchagidagi ko'zgusi
import sys, json; sys.path.insert(0, 'tools/qol'); from ik import S, G, nz, np
GR = json.load(open(S + '/work/qol/gardish.json')); TH = np.radians(np.arange(-60, 101, 5)); FI = np.linspace(-1.95, 1.95, 27)
L1, L2 = .275, .262; TAU = np.radians(30); C0 = np.array([.078, 0, -.0367]); RHO0 = .0178; CNK = -1.
# mashina: [tayanch burchak, sirpanish (1 - gardish butun), yelka balandligi tuzatmasi]
B = dict(r8=(18, 1), m3=(18, 1), m4=(25, 1), agera=(22, 1), svj=(25, 1), t4=(16, .45), chiron=(25, 1), mistral=(26, 1), amg=(0, .22), ghost=(25, 1), brabus=(25, 1), genesis=(2, .22), mie=(27, 1), laf=(20, 1), f2=(-4, .22))
B.update(vaz=(30, 1), cobalt=(24, 1), han=(18, 1), cla=(20, 1), cls=(20, 1), u9=(16, 1), rennsport=(0, .22), huayra=(18, 1), maybach=(25, 1))
WY = dict(han=-.055, huayra=-.050) # mspec.js dagi wy: rul panel ko'rinishi uchun pastroq
def oqi(c): from pack import unpack; M = unpack(f'game/data/{c}.png')[1]; w = [float(x) for x in M['wc']]; w[1] += WY.get(c, 0); return ([float(x) for x in M['eye']], w, float(M['tilt'])) # ko'z, rul markazi va qiyaligi paketdan
sys.path.insert(0, 'tools')
for c in ('vaz', 'cobalt', 'han', 'cla', 'cls', 'u9', 'rennsport', 'huayra', 'maybach'): G[c] = oqi(c)
for c in ('lochin', 'bori', 'arslon', 'chavandoz', 'safar', 'furgon'): B[c] = (25, 1)
H0 = dict(lochin=[-.30, .950, -.36], bori=[-.52, 1.055, -.36], arslon=[.04, 1.545, -.42], chavandoz=[-.20, 1.165, -.36], safar=[-.10, 1.215, -.36], furgon=[.72, 1.50, -.40])
for c, h in H0.items(): G[c] = (h, [h[0] + .505, h[1] - .265, h[2]], -.38)
def chiziq(car): # gardish markaz chizig'i: theta -> (r, x, rho)
    if car in H0: return lambda t: (.172, 0., .0160)
    q = np.array(GR[car]); ok = q[:, 0] > 0
    if car in ('t4', 'genesis', 'f2', 'amg'): ok &= (np.degrees(TH) >= -45) & (np.degrees(TH) <= dict(t4=60, genesis=30, f2=30, amg=22)[car])
    if car == 'rennsport': ok &= np.abs(np.degrees(TH)) <= 21
    t0 = TH[ok]; r, x, h = q[ok].T; k = np.array([.25, .5, .25]); sm = lambda v: np.convolve(np.pad(v, 1, mode='edge'), k, 'valid'); r, x, h = sm(sm(r)), sm(sm(x)), sm(sm(h)); return lambda t: (np.interp(t, t0, r), np.interp(t, t0, x), np.interp(t, t0, h))
def toy(x, a, m): return x if x <= a else a + (m - a) * np.tanh((x - a) / (m - a)) # to'yinish
def burch(car, fi): # chap qo'l: (dunyo burchagi, gardishdagi burchagi)
    tb, sl = B[car]; tb = np.radians(tb); w = toy(fi, .95, 1.42) if fi > 0 else -toy(-fi, .80, 1.22); w = fi + (w - fi) * sl; return tb + w, tb + w - fi
def kaft(car, ch, fi, al): # chap kaft: o'qlari (ustunlar a, b, n; det -1) va bilak nuqtasi, mashina o'qlarida
    _, wc, tilt = G[car]; tw, tr = burch(car, fi); e = .02; r, x, rho = ch(tr); r1, x1, _ = ch(tr + e); r0, x0, _ = ch(tr - e); dr, dx = (r1 - r0) / 2 / e, (x1 - x0) / 2 / e
    c, s = np.cos(tw), np.sin(tw); ir = np.array([0, s, -c]); it = np.array([0, c, s]); P = ir * r + [x, 0, 0]; d = nz(it * r + ir * dr + [dx, 0, 0]); f = np.array([1., 0, 0]); f = nz(f - d * (f @ d)); o = np.cross(d, f); o = o if o @ ir > 0 else -o # o - tashqariga
    u = f * np.cos(al) - o * np.sin(al); n = o * np.cos(al) + f * np.sin(al); a = u * np.cos(TAU) + d * np.sin(TAU); b = d * np.cos(TAU) - u * np.sin(TAU); H = np.stack([a, b, n], 1); cc = C0 + [0, 0, (rho - RHO0) * CNK]; w = P - H @ cc; ct, st = np.cos(tilt), np.sin(tilt); Rz = np.array([[ct, -st, 0], [st, ct, 0], [0, 0, 1]]); return Rz @ H, np.array(wc) + Rz @ w
def tirsak(S0, w, sv):
    v = w - S0; D = np.linalg.norm(v); e = v / D; D2 = min(D, .995 * (L1 + L2)); x = (D2 * D2 + L1 * L1 - L2 * L2) / (2 * D2); h = np.sqrt(max(L1 * L1 - x * x, 0)); dn = np.array([0, -1., 0]); dn = nz(dn - e * (dn @ e)); ou = np.cross(e, dn); ou = ou if ou[2] < 0 else -ou; q = dn * np.cos(sv) + ou * np.sin(sv); return S0 + e * x + q * h, q, e
def yelka(car, w, dx): # yelka: katta burilishda qo'l yetishi uchun oldinga chiqadi
    eye = np.array(G[car][0]); S0 = eye + [-.075 + dx, -.250, -.185]; v = w - S0; D = np.linalg.norm(v); k = max(0, D - .500); k = k if k < .02 else .02 + .065 * np.tanh((k - .02) / .065); return S0 + v / D * k * [1, .8, .8]
def baho(H, S0, E, q, e, w, al, sv):
    f = nz(w - E); a, b, n = H.T; eps = np.degrees(np.arctan2(-(f @ n), f @ a)); dl = np.degrees(np.arcsin(np.clip(-(f @ b), -1, 1))); hg = nz(np.cross(e, q)); hg = hg if hg[2] < 0 else -hg; n2 = nz(n - f * (n @ f)); hg2 = nz(hg - f * (hg @ f)); tw = np.degrees(np.arctan2(np.cross(hg2, n2) @ f, hg2 @ n2))
    c = ((eps - 16) / 32) ** 2 + ((dl + 8) / 17) ** 2 + ((np.degrees(sv) - 30) / 42) ** 2 + (np.degrees(al) / 45) ** 2 + (tw / 75) ** 2 + (max(0, abs(tw) - 80) / 12) ** 2 + (max(0, abs(eps - 5) - 50) / 10) ** 2 + (max(0, abs(dl + 8) - 26) / 8) ** 2; c += (max(0, -(E[2] - S0[2]) - .085) / .03) ** 2; return c, eps, dl, tw
AL = np.radians(np.arange(-70, 51, 5.)); SV = np.radians(np.arange(-60, 85, 6.))
def yech(car):
    ch = chiziq(car); eye = np.array(G[car][0]); H, w = kaft(car, ch, 0, 0); lo, hi = -.10, .15
    for _ in range(30): # yelkaning oldi-orqasi: to'g'ri rulda tirsak ~120 gradus
        m = (lo + hi) / 2; D = np.linalg.norm(w - (eye + [-.075 + m, -.250, -.185]))
        if D > .470: lo = m
        else: hi = m
    dx = float(np.clip(m, -.03, .10)); C = np.zeros((len(FI), len(AL), len(SV)))
    for i, fi in enumerate(FI):
        for j, al in enumerate(AL):
            H, w = kaft(car, ch, fi, al); S0 = yelka(car, w, dx)
            for k, sv in enumerate(SV): E, q, e = tirsak(S0, w, sv); C[i, j, k] = baho(H, S0, E, q, e, w, al, sv)[0]
    na, ns = len(AL), len(SV); ga, gs = np.meshgrid(np.degrees(AL), np.degrees(SV), indexing='ij'); ga, gs = ga.ravel(), gs.ravel(); T = ((ga[:, None] - ga) / 9) ** 2 * .35 + ((gs[:, None] - gs) / 10) ** 2 * .35; V = C[0].ravel().copy(); bp = []
    for i in range(1, len(FI)): t = V[None] + T; b = np.argmin(t, 1); bp.append(b); V = t[np.arange(len(V)), b] + C[i].ravel()
    p = [int(np.argmin(V))]
    for b in bp[::-1]: p.append(int(b[p[-1]]))
    p = p[::-1]; al, sv = np.radians(ga[p]), np.radians(gs[p]); k = np.array([1, 4, 6, 4, 1.]) / 16
    for _ in range(2): al, sv = (np.convolve(np.pad(v, 2, mode='reflect', reflect_type='odd'), k, 'valid') for v in (al, sv))
    R = []
    for fi, a, s in zip(FI, al, sv): H, w = kaft(car, ch, fi, a); S0 = yelka(car, w, dx); E, q, e = tirsak(S0, w, s); c, ep, dl, tw = baho(H, S0, E, q, e, w, a, s); R.append(dict(H=H, w=w, S=S0, E=E, rho=ch(burch(car, fi)[1])[2], q=(c, np.degrees(a), np.degrees(s), ep, dl, tw, np.linalg.norm(w - S0))))
    return dx, R
if __name__ == '__main__':
    import pickle; from multiprocessing import Pool
    cars = sys.argv[1:] or list(B)
    with Pool(4) as p: out = dict(zip(cars, p.map(yech, cars)))
    for c in cars:
        dx, R = out[c]; print(c.ljust(9), 'dx %.3f' % dx, ' '.join('[%.1f: c%.1f al%.0f sv%.0f ep%.0f dl%.0f tw%.0f D%.3f]' % (FI[i], *R[i]['q']) for i in (0, 5, 9, 13, 17, 21, 26)))
    pickle.dump(out, open(S + '/work/qol/jadval.pkl', 'wb'))
