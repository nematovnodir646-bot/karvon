# kiyim.py: bog'lash holatidagi kiyim shakli: yeng (burmalari bilan), manjet, qo'lqop. Birlik - metr, yelka boshidan, mashina o'qlarida
import sys, os, pickle; sys.path.insert(0, 'tools/qol')
import numpy as np, scipy.ndimage as nd
from bogla import *; from korik import Nur, normal, uch, rasm
KESH = S + '/work/qol/bogla.pkl'
def bog():
    if not os.path.exists(KESH): r = bogla(); q = r.pop('q'); K = r.pop('K'); r['nm'] = K.nm; r['Wk'] = K.W; r['bn'] = K.bn; r['bax'] = K.bax; r['R'] = K.R; r['c'] = K.c; r['dr'] = K.dr; r['rho'] = K.rho; pickle.dump(r, open(KESH, 'wb'))
    return pickle.load(open(KESH, 'rb'))
class Yeng: # yeng o'qi: s - yelkadan masofa, f - aylana burchagi (0: +hinge, 90: tirsak uchi tomoni, -90: ichki tomon)
    def __init__(y, r):
        y.r = r; y.E, y.W = r['E'], r['W']; y.Lu = np.linalg.norm(y.E); y.L2 = np.linalg.norm(y.W - y.E); y.u = nz(y.E); y.f = nz(y.W - y.E); y.k = nz(np.cross(y.u, y.f)); V, F = r['V'], r['F']; w = r['wH'] + r['wF'] + r['wU']; ok = np.isfinite(r['PH'][:, 0]) | (r['wU'] > .3); T = uch(F[((w[F] > .4) & ok[F]).all(1)]); y.N = Nur(V[T])
        s = np.linspace(-.05, y.Lu + y.L2 + .02, 160); f = np.arange(96) / 96 * 2 * np.pi; c, t, e1, e2 = y.oq(s); D = e1[:, None] * np.cos(f)[None, :, None] + e2[:, None] * np.sin(f)[None, :, None]; i, tf, _, _ = y.N.otib(np.repeat(c, 96, 0), D.reshape(-1, 3)); q = np.where(i >= 0, tf, np.nan).reshape(160, 96); q[q > .08] = np.nan; m = np.nanmedian(q, 1); g = ~np.isnan(m); m = np.interp(s, s[g], m[g]); q = np.where(np.isnan(q), m[:, None], q); m = nd.gaussian_filter1d(m, 4); q = nd.gaussian_filter(q, (4, 6), mode=('nearest', 'wrap')); q = np.maximum(q, m[:, None] * .86); ez = np.interp(s, [-.05, .04, y.Lu - .07, y.Lu, y.Lu + .07, y.Lu + y.L2 - .10, y.Lu + y.L2 - .03, y.Lu + y.L2 + .02], [.010, .013, .015, .016, .0145, .0105, .0050, .0036]); y.s, y.fi, y.q = s, f, m[:, None] + (q - m[:, None]) * np.interp(s, [y.Lu + y.L2 - .11, y.Lu + y.L2 - .04], [.55, .92])[:, None] + ez[:, None]
    def oq(y, s): # markaz chizig'i va o'qlari
        s = np.atleast_1d(s); x = (s - y.Lu) / .030; w = 1 / (1 + np.exp(-x)); t = y.u * (1 - w)[:, None] + y.f * w[:, None]; t /= np.linalg.norm(t, axis=1, keepdims=True); g = .030 * np.logaddexp(0, x); c = y.u * (s - g)[:, None] + y.f * g[:, None]; e1 = np.tile(y.k, (len(s), 1)); return c, t, e1, np.cross(t, e1)
    def rad(y, s, f): return nd.map_coordinates(np.concatenate([y.q, y.q[:, :1]], 1), [(s - y.s[0]) / (y.s[1] - y.s[0]), (f % (2 * np.pi)) / (2 * np.pi) * 96], order=1, mode='nearest')
    def nuq(y, s, f, h=0): c, t, e1, e2 = y.oq(s); return c + (e1 * np.cos(f)[:, None] + e2 * np.sin(f)[:, None]) * (y.rad(s, f) + h)[:, None]
def burmalar(y, seed=4): # [s0, f0, qiyalik, egilish, burchak yoyi, kenglik, balandlik]
    g = np.random.default_rng(seed); L = []; Lu, L2 = y.Lu, y.L2; r_ = np.radians
    for j in range(-3, 4): L.append((Lu + .004 + j * .0165 + g.normal() * .002, r_(-90 + g.normal() * 14), j * .0035, j * .0075, r_(118 - abs(j) * 9), .0066 + g.uniform(0, .0015), .0074 * (1 - abs(j) * .15))) # tirsak ichi: yelpig'ich
    for s0, f0, k, b, d, w, a in ((.070, 10, .017, .002, 105, .0085, .0056), (.098, -95, -.020, .003, 100, .0090, .0054), (.112, 95, .022, -.002, 95, .0088, .0050), (.140, -20, -.024, .002, 100, .0082, .0053), (.158, 170, .020, .002, 100, .0082, .0050), (.176, 60, -.016, .003, 105, .0072, .0046)): L.append((Lu + s0, r_(f0), k, b, r_(d), w, a)) # bilak: qiya burmalar
    for j in range(5): L.append((Lu + L2 - .045 - j * .0140 + g.normal() * .0015, r_(g.uniform(0, 360)), g.normal() * .006, g.normal() * .003, r_(g.uniform(105, 165)), .0055 + g.uniform(0, .0015), .0052 * (1 - j * .10))) # manjet oldida yig'ilgan
    for s0, f0, k, b, d, w, a in ((.030, 60, .016, .002, 110, .0095, .0040), (.062, -60, -.020, .003, 100, .0095, .0042), (.095, 120, .020, .002, 105, .0090, .0040), (.130, -30, -.016, .003, 100, .0090, .0038), (.165, 100, .015, .002, 95, .0085, .0038), (.010, 200, .014, .002, 120, .0100, .0045)): L.append((s0, r_(f0), k, b, r_(d), w, a)) # yelka qismi
    return L
def shovqin(shape, sc, g, wrap=1): n = g.normal(size=shape); n = nd.gaussian_filter(n, sc, mode=('nearest', 'wrap') if wrap else 'nearest'); return n / n.std()
def burma_h(y, s, f, L, seed=2): # to'r (s, f) ustida burma balandligi
    ss, ff = np.meshgrid(s, f, indexing='ij'); g = np.random.default_rng(seed); ds = s[1] - s[0]; df = (f[1] - f[0]) * .045; w1 = shovqin(ss.shape, (.016 / ds, .022 / df), g) * .0032; w2 = shovqin(ss.shape, (.02 / ds, .02 / df), g); K = 1500.; acc = np.ones_like(ss)
    for s0, f0, k, b, d, w, a in L: x = (ff - f0 + np.pi) % (2 * np.pi) - np.pi; e = np.clip(1 - np.abs(x) / d, 0, 1); e = e * e * (3 - 2 * e); c = s0 + k * x + b * x * x; z = np.abs(ss + w1 - c) / (w * (.75 + .45 * e)); acc += np.expm1(K * a * e * (1 + .16 * w2) * np.exp(-z ** 1.75))
    h = np.log(acc) / K; return h + shovqin(ss.shape, (.030 / ds, .030 / df), g) * .0007 + shovqin(ss.shape, (.006 / ds, .006 / df), g) * .00016
def tor(y, s, f, H): ss, ff = np.meshgrid(s, f, indexing='ij'); return y.nuq(ss.ravel(), ff.ravel(), H.ravel()).reshape(len(s), len(f), 3)
def yuzlar(n, m, wrap=1): I = np.arange(n * m).reshape(n, m); J = np.roll(I, -1, 1); q = np.stack([I[:-1], J[:-1], J[1:], I[1:]], -1); return (q if wrap else q[:, :-1]).reshape(-1, 4)
if __name__ == '__main__':
    from PIL import Image
    r = bog(); y = Yeng(r); s = np.linspace(-.045, y.Lu + y.L2 - .022, 420); f = np.arange(260) / 260 * 2 * np.pi; H = burma_h(y, s, f, burmalar(y)); P = tor(y, s, f, H); F = yuzlar(420, 260); V = P.reshape(-1, 3); N = normal(V, F); c = (V[F].mean(1) - y.oq(np.repeat(s, 260))[0].reshape(420, 260, 3).reshape(-1, 3)[F].mean(1)); print('normal tashqarida', (np.einsum('ij,ij->i', N[F].mean(1), c) > 0).mean()); T = uch(F); C = np.tile([.10, .13, .22], (len(T), 1)); m = y.E * .45 + y.W * .55; im = []
    ey = np.array([-.075 + .072 - .0, 0, 0]); eye = -np.array([-.075 + .072, -.250, -.185]); print('ko\'z', eye)
    for e, t, fo in ((eye + [.06, .015, 0], y.W + [.02, 0, .02], 40), (m + [-.15, .25, -.5], m, 40), (m + [-.40, .25, .20], m + [.05, 0, 0], 34), (m + [-.5, .15, .6], m * .7, 45), (m + [.0, .6, .0], m * .8, 45), (m + [-.1, -.1, -.8], m * .7, 42)): im.append(rasm(V[T], N[T], C, e, t, fo, 560, 440, gl=.05))
    Image.fromarray(np.concatenate([np.concatenate(im[i:i + 3], 1) for i in (0, 3)])).save(S + '/shots/qol8.jpg', quality=90)
