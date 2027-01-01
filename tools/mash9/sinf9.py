# to'qqiz yangi mashina: o'lchamga keltirish (norm9). O'yin koordinatasi: x oldinga, y tepaga, z o'ngga; x=0 o'qlar orasi, y=0 yer
import sys; sys.path[:0] = ['tools', 'tools/mash', 'tools/mash9']
from km import *
BW = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], 'f8'); BX = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], 'f8') # old tomoni +Y / -X bo'lgan fayllar
JOY9 = dict(vaz=(FY * .9636, (.1021, 0, 0)), han=(FY, (-.0655, .0053, 0)), huayra=(FY * 100, (-.0001, .0012, 0)), rennsport=(FY * 100, (-.046, .0023, 0)), u9=(FY * 110.6, (.0051, .125, 0)),
    cobalt=(BW * .857, (-.0212, .7550, 0)), cla=(FY * 100, (.0043, .0017, 0)), cls=(BW * 25.6875, (-.1025, -1.6136, 0)), maybach=(BX, (-.1465, -.0005, 0)))
def xom9(car): s = load(car); m, t = JOY9[car]; return s.lin(m, t)
import os; from sinf import Cls, K, NOM, comps, area, palet
from tkes import yorliq, tozala, almashtir
class Cl9(Cls): # raqamli tanlash: M(34) material, O(5) obyekt, K('DR') yangi kesilgan bo'lak; t - teksturali uchburchaklar (faqat salon)
    def __init__(c, s):
        super().__init__(s); c.t = np.zeros(len(s.P), bool)
        for i, n in enumerate(s.mats): # 'K:<sinf>[:guruh]'
            if str(n).startswith('K:'): q = str(n)[2:].split(':'); c.put(s.M == i, q[0], int(q[1]) if len(q) > 1 else 0)
    def M(c, *i): return np.isin(c.s.M, i)
    def O(c, *i): return np.isin(c.s.O, i)
    def rest(c, cls, g=0): c.put(c.c < 0, cls, g)
    def tx(c, k): c.t |= k & np.isin(c.g, (2, 4))
    def qism(c, k, f): # k ichidagi har bog'langan bo'lakka f(quyi burchak, yuqori burchak, soni) -> (sinf, guruh) | None
        for q, a, b, n in c.bol(k):
            r = f(a, b, n)
            if r: c.qoy(q, *((r,) if isinstance(r, str) else r))
_TX = {}
def rasm9(car, mats, i): # material teksturasi (sRGB 0..1)
    if car not in _TX: from korik9 import Tx; _TX[car] = Tx(car, mats)
    a = _TX[car].im.get(i); return None if a is None else np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-8) ** (1 / 2.4) - .055).astype('f4')
def urang(car, s, k): # k uchburchaklarining o'rtacha tekstura rangi (sRGB)
    o = np.zeros((len(s.P), 3), 'f4')
    for i in np.unique(s.M[k]):
        a = rasm9(car, s.mats, i); q = np.flatnonzero(k & (s.M == i))
        if a is None: o[q] = np.asarray(_TX[car].col[i]) ** (1 / 2.2); continue
        H, W = a.shape[:2]
        for w in ([1 / 3] * 3, [.7, .15, .15], [.15, .7, .15], [.15, .15, .7]): u = (s.UV[q] * np.array(w)[None, :, None]).sum(1) % 1; o[q] += a[np.minimum(((1 - u[:, 1]) % 1 * H).astype(int), H - 1), np.minimum((u[:, 0] * W).astype(int), W - 1)] / 4
    return o
def norm9(car, kesh=True):
    if kesh and os.path.exists(D + f'nm_{car}.npz'): d = np.load(D + f'nm_{car}.npz'); return Soup(d['P'], d['N'], d['UV'] if 'UV' in d else np.zeros((len(d['P']), 3, 2), 'f4'), d['M'], d['O'], d['mats'], d['objs'])
    s = xom9(car); n0 = np.linalg.norm(s.N, axis=2).min(1) < .5
    if n0.any(): g = np.cross(s.P[n0, 1] - s.P[n0, 0], s.P[n0, 2] - s.P[n0, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); s.N[n0] = np.repeat(g[:, None], 3, 1)
    return TUZ9[car](s) if car in TUZ9 else s
TUZ9 = {}
# ---- VAZ-2101
def vaz(s):
    c = Cl9(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(M(17, 18, 15, 16) | O(14, 15, 16, 17, 30, 32, 33), 'VO', 9); P(M(19), 'GL', 1)
    r = O(20) & B(x=(.35, .62), y=(.55, 1.05), z=(-.62, -.10)) & M(3, 8); R_ = np.zeros(len(s.P), bool)
    for q, a, b, n in c.bol(r):
        if b[0] < .62 and a[2] > -.60 and b[2] < -.12 and a[1] > .60: R_[q] = True
    for q, a, b, n in c.bol(O(20) & M(3, 8)): # eski rul (chambarak, signal halqasi, o'rtasi): o'rniga silliqrog'i yasaladi
        if n == 384 and a[0] < .35: c.qoy(q, 'IP', 4)
        elif n in (384, 246) and a[0] > .35 and a[2] > -.60 and b[2] < -.20 and a[1] > .60: c.qoy(q, 'IP', 9)
    i = O(20, 11, 12, 3, 4, 7, 10, 9, 5, 35, 24) ; ic = B(x=(-1.6, 1.0), az=(0, .74))
    P(M(13) & B(x=(0, 9), y=(.53, 9), az=(0, .66)), 'HL'); P(M(13) & B(x=(0, 9)), 'EO'); P(M(13) & B(x=(-9, 0), y=(0, .535)), 'B2'); P(M(13) & B(x=(-9, 0), az=(.517, 9)), 'EO'); P(M(13), 'TL')
    P(O(36), 'AL', 5); P(O(25) & M(12), 'MI'); P(O(25), 'CR'); P(M(12), 'MI', 2); P(M(9), 'MG'); P(M(14), 'VO', 9)
    P(M(10), 'LA', 2); P(M(6), 'AA', 2); P(M(2), 'PA', 2); P(M(11), 'GB', 2); P(O(20) & M(8), 'IM', 2); P(O(20) & M(3), 'IP', 2)
    P(O(13) & B(x=(-1.45, .95), y=(.24, .9), az=(0, .72)), 'AA', 2) # pol
    P(M(4, 1), 'CR'); P(M(5), 'MB'); P(M(8), 'CR'); P(M(0), 'PA'); P(M(3, 7), 'VO'); c.rest('MB'); return c
# ---- BYD Han EV
def han(s):
    c = Cl9(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(M(26, 2, 20, 12, 27, 8) | O(16, 29), 'VO', 9)
    rul = np.zeros(len(s.P), bool)
    for q, a, b, n in c.bol(M(23)):
        if a[0] > .30 and b[0] < .56 and a[2] > -.56 and b[2] < -.16 and a[1] > .78 and b[1] < 1.12: rul[q] = True
    P(rul, 'LE', 4); c.tx(rul); P(M(23), 'LE', 2); c.tx(M(23)); P(M(13) & O(46), 'MI', 2)
    P(O(33), 'LC', 1); P(M(10) & O(50), 'GB'); P(O(47), 'GB'); P(M(10, 14), 'GL', 1); P(O(49), 'LR', 1); P(M(24), 'RG')
    P(M(11), 'PA'); P(O(24), 'MB', 5); P(O(42), 'VO'); P(M(13), 'MI'); P(M(5) & (O(6) & B(x=(1.8, 9), y=(.55, 9))), 'SH'); P(M(5), 'CR'); P(M(25), 'CR'); P(M(16), 'AL')
    P(O(28), 'LB'); P(O(45, 32), 'TL'); P(O(17, 12, 13), 'GB'); P(M(6), 'LB'); P(O(1, 0), 'DR'); P(O(52), 'DR'); P(O(39), 'HL'); P(M(15), 'AC'); P(M(1), 'LB'); P(M(4), 'GB')
    P(O(26, 51), 'MB'); P(M(21, 22), 'MB'); P(M(7), 'VO'); P(M(18), 'GB'); P(M(3), 'GB'); c.rest('MB'); return c
TASNIF9 = dict(vaz=vaz, han=han)
# ---- Chevrolet Cobalt LTZ
def linza(s, hal, tash, n, qad=.011, chuq=.0035): # faraga shisha yasash: hoshiya (hal) tashqi sirtidan silliq yuza (RBF), chegarasi - hoshiyaning to'ldirilgan soyasi
    from scipy.interpolate import RBFInterpolator; import scipy.ndimage as nd; from skimage.measure import find_contours, approximate_polygon; from manifold3d import CrossSection as CS, triangulate
    n = np.asarray(n, 'f8'); n /= np.linalg.norm(n); a = np.cross([0, 1, 0], n); a /= np.linalg.norm(a); b = np.cross(n, a); F = np.stack([a, b, n], 1); w = lambda q: np.concatenate([(q * np.array(k)[None, :, None]).sum(1) for k in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.34, .33, .33))]) @ F
    q, t = w(hal), w(tash); g = .004; lo = q.min(0)[:2] - .03; W, H = np.ceil((q.max(0)[:2] - lo + .03) / g).astype(int); ij = lambda p: np.round((p[:, :2] - lo) / g).astype(int); m = np.zeros((H, W), bool); i = ij(q); m[i[:, 1], i[:, 0]] = True; m = nd.binary_fill_holes(nd.binary_closing(m, iterations=3)); hs = np.full((H, W), -9.); np.maximum.at(hs, (i[:, 1], i[:, 0]), q[:, 2])
    k = hs > -8; Y, X = np.nonzero(k); o = np.stack([X * g + lo[0], Y * g + lo[1]], 1); z = hs[k]; f = RBFInterpolator(o[::3], z[::3], smoothing=1e-5, kernel='thin_plate_spline', neighbors=90); m = nd.binary_erosion(m, iterations=1); c = max(find_contours(np.pad(m.astype(float), 1), .5), key=len) - 1; c = approximate_polygon(c, .6)[:-1]; P = np.stack([c[:, 1] * g + lo[0], c[:, 0] * g + lo[1]], 1); R = CS([P if ((P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() > 0) else P[::-1]]); T = []
    for x in np.arange(lo[0], lo[0] + W * g, qad):
        for y in np.arange(lo[1], lo[1] + H * g, qad):
            z_ = CS([np.array([[x, y], [x + qad, y], [x + qad, y + qad], [x, y + qad]])]) ^ R
            if z_.is_empty(): continue
            pl = z_.to_polygons(); T.append(np.concatenate(pl)[np.asarray(triangulate(pl))])
    T = np.concatenate(T).reshape(-1, 2); h = lambda p: f(p) - chuq; e = 1e-3; G = np.stack([-(h(T + [e, 0]) - h(T - [e, 0])) / (2 * e), -(h(T + [0, e]) - h(T - [0, e])) / (2 * e), np.ones(len(T))], 1); G /= np.linalg.norm(G, axis=1, keepdims=True); return (np.column_stack([T, h(T)]) @ F.T).reshape(-1, 3, 3).astype('f4'), (G @ F.T).reshape(-1, 3, 3).astype('f4')
def qosh9(s, P, N, mat): mats = list(s.mats); mats = mats if mat in mats else mats + [mat]; n = len(P); return Soup(np.concatenate([s.P, P]), np.concatenate([s.N, N]), np.concatenate([s.UV, np.zeros((n, 3, 2), 'f4')]), np.r_[s.M, np.full(n, mats.index(mat))], np.r_[s.O, np.zeros(n, s.O.dtype)], mats, s.objs)
def t_cobalt(s):
    for sg in (1, -1): h = s.P[(s.O == 140) & (s.P[:, 0, 2] * sg > 0)]; t = s.P[np.isin(s.O, (77, 5, 125)) & (s.P[:, 0, 2] * sg > 0) & (s.P[:, 0, 0] > 1.4)]; s = qosh9(s, *linza(s, h, t, (.80, .30, .55 * sg)), 'K:LC:1')
    return s
TUZ9['cobalt'] = t_cobalt
def cobalt(s):
    c = Cl9(s); M, O, P, B = c.M, c.O, c.put, c.box; nom = lambda t: np.array([str(o).startswith(t) for o in s.objs])[s.O]
    P(nom('roda'), 'VO', 9); P(O(83), 'LR', 1); P(O(84), 'LC', 1); P(O(35), 'LC', 1); P(M(10), 'GL', 1)
    emb = np.zeros(len(s.P), bool)
    for q, a, b, n in c.bol(O(72)):
        if b[2] - a[2] < .27 and abs(a[2] + b[2]) < .02 and a[1] > .58: emb[q] = True
    P(O(41), 'GB', 4); P(O(102), 'LE', 4)
    for q, a, b, n in c.bol(O(119)): c.qoy(q, 'IM' if n < 260 and b[0] < .66 else 'IP', 4 if a[1] > .66 and b[0] < .74 else 2)
    P(O(72) & B(x=(2.10, 9), y=(.60, .745), z=(-.135, .135)) & emb, 'EO'); P(O(6, 117), 'TL'); P(O(24), 'TL'); P(O(134), 'GB'); P(O(29), 'LB'); P(O(132), 'LB'); P(O(118), 'B2'); P(O(116), 'MB'); P(O(20, 75), 'CR'); P(O(43), 'EO'); P(O(97, 1, 13, 121), 'HL'); P(O(10), 'HL'); P(O(34), 'HL'); P(O(90), 'CR'); P(O(86), 'LB'); P(O(65), 'B1'); P(O(140), 'MB'); P(O(142, 144), 'B1'); P(O(143), 'EX'); P(O(14, 39), 'MB')
    for q, a, b, n in c.bol(O(78, 98, 106)): # asboblar oldidagi shartli bo'laklar: o'rniga jonli ekran chiziladi
        if a[0] > .900 and b[0] < .955 and a[2] > -.40 and b[2] < -.17 and a[1] > .73 and b[1] < .83: c.qoy(q, 'VO', 9)
    P(O(149), 'LE', 2); P(O(45) & B(y=(1.05, 9)), 'AA', 2); P(O(45), 'IP', 2); P(O(53) & B(y=(1.0, 9)), 'AA', 2); P(O(53), 'IM', 2); P(O(58), 'MI', 2); P(O(139), 'IL', 2); P(O(106), 'IM', 2); P(O(76), 'IM', 2); P(O(11, 67), 'GB', 2); P(O(78, 129, 98, 104, 136), 'IP', 2); P(O(81), 'AA', 2); P(O(54), 'IP', 2)
    for d in (8, 49, 107, 131): P(O(d) & B(az=(0, .70), y=(.26, 1.36)) & (np.abs(c.cen[:, 2]) < .735 - .16 * np.maximum(c.cen[:, 1] - .95, 0)), 'IP', 2)
    P(M(5), 'PA'); P(O(72), 'GB'); P(O(47) & B(x=(.80, 1.34), y=(.86, 1.05)), 'MB'); P(O(47), 'VO'); P(M(0), 'CR'); c.rest('MB'); return c
# ---- Mercedes-Benz CLA 45 AMG
def yopishtir(s, k, tana, d=.0022, mx=.05): # yassi belgilar kuzov yuzasiga yotqiziladi (qisman botib ketmasin): har nuqta normal bo'ylab tana ustiga
    i = np.flatnonzero(k); l = comps(s.P[i]); R = Ray(np.ascontiguousarray(s.P[tana & ~k], 'f4')); c = s.P.reshape(-1, 3).mean(0); nn = 0
    g = np.cross(s.P[i, 1] - s.P[i, 0], s.P[i, 2] - s.P[i, 0])
    for j in range(l.max() + 1):
        q = i[l == j]; n = np.abs(g[l == j]).sum(0); ax = int(np.argmax(n)); m = s.P[q].reshape(-1, 3).mean(0); n = np.zeros(3); n[ax] = np.sign(m[ax] - c[ax]) or 1. # kuzovning tashqi tomoni
        P = s.P[q].reshape(-1, 3).astype('f8'); h, t, _, _ = R.hit((P + n * mx).astype('f4'), np.tile(-n, (len(P), 1)).astype('f4')); ok = (h >= 0) & (t < 2 * mx); P[ok] = P[ok] + n * (mx - t[ok][:, None] + d); s.P[q] = P.reshape(-1, 3, 3); nn += int(ok.sum())
    print('belgi yotqizildi', len(i), 'uchburchak', nn, 'nuqta'); return s
def t_cla(s): # belgilar: shaffof rasmli plastinalardan harf shaklida kesiladi
    i = s.mats.index('badge_alpha_parallax'); from PIL import Image; import glob; p = glob.glob('ish/work/yangi9/cla/**/badge.png', recursive=True)[0]; a = np.asarray(Image.open(p).convert('RGBA'), 'f4') / 255; s.belgi = a; L = tozala((a[..., 3] > .5).astype(int), 2, 20); s = s.sel(~((s.M == i) & np.isin(s.O, (6, 18, 21, 29, 37, 55, 64)) & (np.abs(s.P[:, 0, 2]) > .5))); s = almashtir(s, s.M == i, L, [None, 'CR'], sigma=1.0, tol=.6); return yopishtir(s, np.array([str(m) == 'K:CR' for m in s.mats])[s.M], s.mm('body_livery_carbon_damage'))
TUZ9['cla'] = t_cla
def cla(s):
    c = Cl9(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(O(18, 37, 55, 64, 5, 27, 53, 67, 16, 48, 59, 61, 38, 19, 47, 31, 11, 23, 25, 50, 52, 63, 49, 54) & ~O(49, 54) | M(53, 39, 29) | O(8) & M(10, 12, 14, 16, 21, 27, 35), 'VO', 9)
    P(O(6, 21), 'LC', 1); P(O(17, 62), 'LR', 1); P(M(4, 56), 'GL', 1)
    r = O(3, 13); P(r & M(13), 'LE', 4); P(r & M(32), 'AA', 4); P(r & M(8), 'IM', 4); P(r & M(33, 41), 'ST', 4); P(r & M(30, 20), 'IP', 4); P(r & M(31), 'IL', 4); P(r & M(26), 'IP', 4); P(r, 'IP', 4)
    i = O(2, 4, 7, 15, 22, 24, 26, 34, 35, 39, 43, 44, 49, 54, 65, 66, 9, 56)
    P(i & M(19, 18), 'GB', 2); P(i & M(33, 41, 58), 'ST', 2); P(i & M(17), 'SB', 2); P(i & M(13, 15), 'LE', 2); P(i & M(25, 24, 22, 23, 32), 'AA', 2); P(i & M(8, 7, 12, 36, 10), 'IM', 2); P(i & M(0), 'CF', 2); P(i & M(2, 6, 1), 'GB', 2); P(i & M(3), 'MI', 2); P(i & M(30, 20), 'IP', 2); P(i & M(40), 'S1', 2); P(i & M(21, 9, 11, 27), 'BT', 2); P(i & M(28), 'VO', 9); P(i, 'IP', 2); c.tx((r | i) & M(30, 20, 33, 41, 17))
    P(M(42), 'PA'); P(M(3), 'MI'); P(O(45), 'MB', 5); P(M(0), 'CF'); P(O(0, 42) & M(1), 'EO')
    P(O(32, 46) & M(1), 'DR'); P(O(32, 46) & M(7), 'CR'); P(O(32, 46) & M(57), 'HL'); P(O(32, 46) & M(36, 26), 'LB'); P(O(32, 46) & M(28), 'HL'); P(O(32, 46), 'GB')
    P(O(12, 51) & M(40), 'TL'); P(O(12, 51) & M(1), 'LB'); P(O(12, 51), 'GB'); P(O(33) & M(1), 'LB'); P(M(59), 'RG')
    P(O(20) & M(7), 'EX'); P(O(20) & M(12), 'EI'); P(M(50, 43, 54, 55), 'HX'); P(M(8), 'CR'); P(M(7), 'CR'); P(M(20, 31), 'CR'); P(M(2), 'GB'); P(M(37, 38, 27), 'VO'); P(M(16, 14, 21, 5, 44), 'MB'); c.rest('MB'); return c
# ---- Mercedes-Benz CLS 63 AMG
def CLS_S(a, b, n, m, v, yuz, g): # salon bo'lagining sinfi: a, b - burchaklari, m - o'rtacha rangi
    if a[1] > 1.13 and a[0] > .05 and abs(a[2] + b[2]) < .12 and b[2] - a[2] < .40: return 'GB' # orqa ko'rinish ko'zgusi
    if a[1] > .85 and b[1] < 1.00 and a[0] > .45 and b[0] < .62 and a[2] > -.15 and b[2] < .15: return 'GB' # markaziy ekran ramkasi
    if b[0] < -1.80 and a[1] > 1.0: return 'S1' # uchinchi tormoz chirog'i
    if a[0] > .74 and b[1] < .72: return 'IP' # pedallar va oyoq osti qoplamasi
    if a[1] < .33 and b[1] < .37 and a[0] > -.2 and b[0] < .3: return 'IM' # o'rindiq relslari
    if g == 4: return 'IM' if yuz < .004 and v > .45 else 'GB' if yuz < .004 else 'LE'
    if m[0] > m[1] * 1.9 and m[0] > .2: return 'KU'
    if v > .50: return 'LA' if yuz > .012 else 'IM'
    return 'LE' if yuz > .05 else 'GB' if yuz < .003 else 'IP'
def cls(s):
    c = Cl9(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(M(15, 16, 17, 18, 19, 20), 'VO', 9); P(O(16, 3), 'LC', 1); P(O(114), 'DR'); P(O(74), 'LR', 1); P(O(115, 121), 'VO', 9); P(O(67), 'GB'); P(M(2), 'GL', 1)
    P(O(52), 'CR'); u = urang('cls', s, M(7)); ar = area(s.P)
    for o_, g_ in ((O(20), 4), (O(21, 69, 71, 106), 2)):
        for q, a, b, n in c.bol(o_):
            m = (u[q] * ar[q, None]).sum(0) / max(ar[q].sum(), 1e-9); v = m.mean(); yuz = ar[q].sum(); c.qoy(q, CLS_S(a, b, n, m, v, yuz, g_), g_)
    P(M(13, 14), 'IM', 2)
    P(O(117) & M(8) & B(y=(0, .5), az=(.35, .60)), 'PA'); P(M(5), 'PA'); P(M(12), 'MI'); P(M(11), 'CF'); P(M(10) & B(x=(1.6, 9), y=(.52, 9)), 'HL'); P(M(10) & B(x=(1.6, 9)), 'DR'); P(M(10) & B(x=(-9, -1)), 'TL'); P(M(10), 'EO')
    P(M(4), 'HX'); P(O(34), 'GB'); P(O(47), 'GB'); P(O(87, 89), 'EX'); P(O(88), 'EI'); P(M(9), 'VO'); P(O(117) & B(y=(.5, 9)), 'CR'); P(M(8), 'CR'); P(O(0, 1, 2, 4, 5, 84), 'MB'); P(M(0), 'GB'); P(O(118), 'GB'); P(O(19, 15), 'MB', 5); P(M(1, 6), 'MB'); P(M(3), 'VO'); c.rest('MB'); return c
# ---- Yangwang U9
def t_u9(s):
    a = rasm9('u9', s.mats, 3); v = a.mean(-1); L = np.zeros(v.shape, int); L[v > .30] = 1; L[v > .62] = 2; L[(a[..., 0] > .35) & (a[..., 1] < .18)] = 3; L = tozala(L, 4, 9); old = s.P[:, 0, 0] > 0; s = almashtir(s, (s.M == 3) & old, L, ['GB', 'LB', 'DR', 'TL'], sigma=.55, tol=.30, ham={2: (.9, .35)}); L = np.where(L == 3, 1, 0); i3 = s.mats.index('MAT_Lights'); s = almashtir(s, s.M == i3, L, ['GB', 'TL'], sigma=.8, tol=.35)
    b = rasm9('u9', s.mats, 13); v = b.mean(-1); L = (v > .45).astype(int); L[(b[..., 0] > .35) & (b[..., 1] < .2)] = 2; L = tozala(L, 3, 9); s = almashtir(s, s.M == 13, L, ['GB', 'CR', 'RG'], sigma=.55, tol=.30)
    b = rasm9('u9', s.mats, 5); L = tozala((b.mean(-1) < .35).astype(int), 2, 9); return almashtir(s, s.M == 5, L, ['CR', 'GB'], sigma=.55, tol=.30)
TUZ9['u9'] = t_u9
def u9(s):
    c = Cl9(s); M, O, P, B = c.M, c.O, c.put, c.box
    w = (c.c == K['GB']) & (c.g == 0) & B(x=(1.60, 2.4), y=(.55, .80)); P(M(0, 10, 11, 12), 'VO', 9)
    P(M(4) & B(x=(1.3, 9), y=(0, .84)), 'LC', 1); P(M(4) & B(x=(-9, -1.95), y=(.62, 9)), 'LR', 1); P(M(4) & B(y=(.55, 9)), 'GL', 1); P(M(4), 'GB')
    rul = np.zeros(len(s.P), bool)
    for q, a, b, n in c.bol(O(68)):
        if a[0] > .32 and b[0] < .53 and a[2] > -.56 and b[2] < -.16 and a[1] > .67 and b[1] < 1.03: rul[q] = True
    P(rul & M(16), 'LE', 4); c.tx(rul & M(16)); P(rul, 'CF', 4)
    i = O(68); P(i & M(16), 'LE', 2); c.tx(i & M(16)); P(i & M(15), 'IP', 2); P(i & M(2), 'CF', 2); P(i & M(1), 'AA', 2)
    for q, a, b, n in c.bol(M(2) & O(54)): # qanot: baland turgan bo'laklar
        if b[1] > 1.10 and b[0] < -1.40 and a[1] > .78: c.qoy(q, 'CF', 3) # tom va motor qopqog'i kuzovda qoladi
    P(O(92) & M(14) & B(x=(.55, 1.2), y=(.84, 1.05)), 'MB', 5)
    P(M(1), 'PA'); P(M(2), 'CF'); P(M(8, 9), 'HX'); P(M(6, 7), 'VO'); P(M(14), 'MB'); c.rest('MB'); return c
# ---- Porsche 911 GT3 R Rennsport
def t_rennsport(s):
    a = rasm9('rennsport', s.mats, 13); L = tozala(yorliq(a, [(1, 1, 1), (.72, .20, .20), (.20, .33, .68), (.20, .20, .20), (.85, .85, .85)]), 5, 14, 1); s = almashtir(s, s.M == 13, L, ['PA', 'PB', 'AC', 'GB', 'B2'], sigma=.8, tol=.45)
    a = rasm9('rennsport', s.mats, 19); L = tozala(yorliq(a, [(1, 1, 1), (.20, .20, .20), (.69, .52, .17), (.66, .06, .04), (.42, .42, .42), (.04, .04, .04)]), 6, 60, 5); k = (s.M == 19); return almashtir(s, k, L, [None, 'MB', 'EO', 'S1', 'AL', 'GB'], sigma=1.3, tol=1.1)
TUZ9['rennsport'] = t_rennsport
def rennsport(s):
    c = Cl9(s); M, O, P, B = c.M, c.O, c.put, c.box; qn = B(x=(-9, -1.55), y=(.93, 9))
    k = (c.g == 0) & (c.c >= 0) & qn & B(x=(-9, -1.90)); c.g[k] = 3 # qanotdagi rangli bo'laklar
    P(M(1, 4, 15, 16, 17) | O(0), 'VO', 9); P(M(6), 'LC', 1); P(M(7), 'LR', 1); P(M(0), 'GL', 1)
    u = urang('rennsport', s, M(2) | M(22) | M(14)); v = u.mean(1); rul = np.zeros(len(s.P), bool)
    for q, a, b, n in c.bol(M(14)):
        if a[0] > .12 and b[0] < .262 and a[2] > -.49 and b[2] < -.11 and a[1] > .62 and b[1] < .88: rul[q] = True
    P(rul, 'AA', 4); c.tx(rul); P(M(14), 'IP', 2); c.tx(M(14)); P(O(2), 'SB', 2); P(M(5) & (u[:, 2] * 0 + 1 > 0) & B(x=(-1.3, 1.02)), 'RO', 2); P(M(9, 21), 'AA', 2); P(M(12) & B(x=(-1, 1)), 'S1', 2); P(M(12), 'S1')
    P(M(3) & B(x=(-9, -1.90), y=(1.0, 9)), 'CF', 3); P(M(2) & B(x=(-9, -1.90), y=(1.0, 9)), 'MB', 3); P(M(20) & B(x=(-9, -1.90), y=(1.0, 9)), 'GB', 3)
    wp = M(2) & B(x=(.45, 1.20), y=(.84, 1.20), z=(-.25, .25)); P(wp, 'MB', 5)
    P(M(22) & B(x=(0, 9)) & (v > .68), 'HL'); P(M(22) & B(x=(0, 9)) & (v > .34), 'LB'); P(M(22) & B(x=(0, 9)), 'GB'); P(M(22) & (v > .30), 'TL'); P(M(22), 'GB')
    P(M(2) & B(x=(-9, -2.0), y=(.22, .42), az=(0, .15)) & (v > .12) & (v < .28), 'EX'); P(M(2) & (v < .10), 'MB'); P(M(2) & (v < .30), 'GB'); P(M(2), 'DS'); P(M(18), 'EH'); P(M(5), 'DS'); P(M(3), 'CF'); P(M(10, 23, 8), 'MG'); P(M(20), 'GB'); P(M(11), 'VO'); c.rest('MB'); return c
# ---- Pagani Huayra R
GRD = np.array([-.523, -.127, .762, -.253]) # qora -> qizil o'tish: t = silliq(x a + y b + |z| c + d)
def huayra(s):
    c = Cl9(s); M, O, P, B = c.M, c.O, c.put, c.box; p = c.cen; t = np.clip(p[:, 0] * GRD[0] + p[:, 1] * GRD[1] + np.abs(p[:, 2]) * GRD[2] + GRD[3], 0, 1); t = t * t * (3 - 2 * t); u = urang('huayra', s, M(1, 3)); q = np.clip((u[:, 0] - .12) / .61, 0, 1); oq = u[:, 1] > .55; qz = (u[:, 0] > .55) & (u[:, 1] < .3)
    P(M(0, 4, 5, 9) | O(1, 12, 15, 17, 8, 16, 20, 26) | O(23, 13, 11, 24), 'VO', 9); P(M(7), 'GL', 1); P(O(22), 'TL')
    P(M(2) & B(x=(-.70, 1.46), y=(.17, 1.10), az=(0, .68)), 'VO', 9) # modelning qo'pol kabinasi
    c.qoy(O(3) & M(1) & B(x=(.62, .88), y=(.97, 1.08), az=(0, .32)) & (area(s.P) > .002), 'VO', 9) # oyna tepasidagi qora tasma: salondan ko'rinishni to'sadi
    sal = B(x=(-.75, 1.30), y=(.12, 1.10), az=(0, .66)); P(O(3, 25) & sal & ~qz & ~oq & (B(y=(.12, .80)) | B(x=(-.6, 1.05), y=(.12, 1.02))), 'IP', 9); P(O(4, 7) & (u.max(1) < .1), 'IP', 2)
    qan = B(x=(-9, -1.90), y=(.84, 9)); P(M(3) & qan & B(x=(-9, -2.05), y=(.93, 9)) & (q > .5), 'PA', 3)
    w = np.zeros(len(s.P), bool)
    for r, a, b, n in c.bol(M(1, 3) & qan):
        if a[1] > .83 and b[0] < -1.95: w[r] = True
    G3 = w.copy()
    P(M(3) & oq, 'B2'); P(M(3) & qz & (t < .45), 'PB'); P(M(3) & (q < .15) & (t > .30), 'CF'); P(M(3), 'PA')
    P(M(1) & oq & B(x=(1.04, 1.48), y=(.74, .97), z=(-.06, .01)), 'CF') # oyna tozalagich richagi: modelda oq, aslida karbon
    P(M(1) & oq, 'B2'); P(M(1) & qz, 'PB'); P(M(1) & (u[:, 1] > u[:, 0] + .06) & (u[:, 2] < .2), 'B1'); P(M(1) & B(x=(1.80, 2.0), y=(.58, .70), az=(.6, .86)), 'HL'); P(M(8), 'EX'); P(M(2), 'VO')
    v = u.mean(1); P(M(1) & (v > .33), 'AL'); P(M(1) & (v > .08), 'GB'); P(M(1), 'CF'); c.g[G3] = 3; c.rest('MB'); return c
# ---- Mercedes-Maybach S-Class
def maybach(s):
    c = Cl9(s); M, O, P, B = c.M, c.O, c.put, c.box
    P(O(0, 1, 2, 5, 26, 28, 29, 30, 31), 'VO', 9); P(O(8), 'LC', 1); P(O(7), 'LR', 1); P(O(14), 'GL', 1); P(O(3, 27), 'RG'); P(O(16), 'TL')
    P(O(9) & M(8), 'VO', 9); P(O(9) & M(10), 'HL'); P(O(9) & M(9, 11), 'DR'); P(O(9), 'GB'); P(O(17) & M(6), 'CR'); P(O(17) & M(17), 'TL'); P(O(17), 'GB')
    P(O(18), 'PB'); P(O(19), 'PA'); P(M(12, 13), 'PB'); P(O(10) & M(14), 'MI'); P(O(10), 'GB'); c.grid(O(25) & M(5), 'HX', .016); P(O(24), 'CR'); P(M(6, 20), 'CR'); P(O(4) & M(5), 'GB'); P(O(13) & M(5), 'GB'); P(O(12), 'MB')
    P(O(15) & B(x=(-2.05, .98), y=(.24, 1.49), az=(0, .80)), 'IP', 9); P(O(15, 21, 22), 'VO'); P(O(23), 'GB'); P(O(11), 'MB'); c.rest('MB'); return c
TASNIF9.update(cobalt=cobalt, cla=cla, cls=cls, u9=u9, rennsport=rennsport, huayra=huayra, maybach=maybach)
DY9 = dict(vaz=.03, cobalt=.065) # kuzov balandligi (m), tasnifdan keyin qo'shiladi
W9S = dict( # g'ildirak: (x, r, z ichki, z tashqi) old/orqa
    vaz=((1.2075, .2930, .606, .766), (-1.2075, .2930, .610, .770)), han=((1.4500, .3530, .662, .925), (-1.4500, .3530, .662, .920)), cla=((1.3485, .3265, .644, .879), (-1.3485, .3265, .640, .875)),
    cls=((1.4385, .3320, .658, .918), (-1.4385, .3320, .640, .925)), u9=((1.4530, .3580, .722, 1.002), (-1.4530, .3720, .680, 1.005)), rennsport=((1.2510, .3470, .705, 1.012), (-1.2510, .3540, .683, 1.018)),
    huayra=((1.3975, .3480, .712, .992), (-1.3975, .3550, .668, 1.018)), cobalt=((1.3660, .3175, .638, .843), (-1.3660, .3175, .638, .843)), maybach=((1.6660, .3663, .690, .950), (-1.6660, .3663, .667, .957)))
EYE9 = dict(vaz=(-.20, 1.10, -.37), han=(-.02, 1.13, -.36), cobalt=(.07, 1.155, -.30), cla=(-.25, 1.09, -.35), cls=(-.30, 1.07, -.37), u9=(-.07, .975, -.38), rennsport=(-.24, .98, -.36), huayra=(.13, .925, -.33), maybach=(-.16, 1.155, -.46))
GR9 = dict(maybach=(8.5e-5, -2.93), cls=(8e-5, -2.66)) # uzun mashinalar: o'z o'lchov to'ri (qadam, siljish)
PRE9 = dict(huayra=6e-5, vaz=6e-5)
