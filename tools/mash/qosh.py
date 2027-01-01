# Yangi uch mashina (r8, m3, agera): asl modelda ochiq qolgan yoki yetishmagan joylar to'ldiriladi, chiroq va uya chegaralari aniq kesiladi
from km import *; from yasa import *; from sinf import comps
def yangi(P, cls, ang=34): P = np.asarray(P, 'f4'); return Soup(P, silliq(P, ang).astype('f4'), np.zeros((len(P), 3, 2), 'f4'), np.zeros(len(P), 'i4'), np.zeros(len(P), 'i4'), ['K:' + cls], ['K:' + cls])
def bol(s, k, g): # k ichidagi uchburchaklarni g(nuqta)=0 chizig'ida aniq bo'lish
    i = np.flatnonzero(k); f = np.asarray(g(s.P[i].reshape(-1, 3).astype('f8')), 'f8').reshape(-1, 3); q = f > 0; n = q.sum(1); x = (n == 1) | (n == 2); i, f, q, n = i[x], f[x], q[x], n[x]
    if not len(i): return s
    l = np.where((n == 1)[:, None], q, ~q).argmax(1); J = (l[:, None] + np.arange(3)) % 3; r = np.arange(len(i))[:, None]; f = f[r, J]; w = [np.clip(f[:, 0] / (f[:, 0] - f[:, m]), 1e-3, 1 - 1e-3)[:, None] for m in (1, 2)]; out = []
    for A in (s.P, s.N, s.UV): a = A[i][r, J].astype('f8'); b, c = (a[:, 0] + (a[:, m] - a[:, 0]) * w[m - 1] for m in (1, 2)); out.append(np.concatenate([np.stack([a[:, 0], b, c], 1), np.stack([b, a[:, 1], a[:, 2]], 1), np.stack([b, a[:, 2], c], 1)]).astype('f4'))
    out[1] /= np.maximum(np.linalg.norm(out[1], axis=-1, keepdims=True), 1e-9); m = np.ones(len(s.P), bool); m[i] = False
    return Soup(*(np.concatenate([A[m], o]) for A, o in zip((s.P, s.N, s.UV), out)), np.concatenate([s.M[m], np.tile(s.M[i], 3)]), np.concatenate([s.O[m], np.tile(s.O[i], 3)]), s.mats, s.objs)
def sinfla(s, k, cls): # k uchburchaklariga to'g'ridan-to'g'ri sinf berish
    n = 'K:' + cls; s.mats = list(s.mats) if n in s.mats else [*s.mats, n]; s.M = s.M.copy(); s.M[k] = s.mats.index(n); return s
def uya(s, k, W, z1): # g'ildirak uyasining ichi: labdan ichkarisi qora
    c = s.P.mean(1)
    for x, y, r in W: s = bol(s, _al(k, s) & (np.hypot(s.P.mean(1)[:, 0] - x, s.P.mean(1)[:, 1] - y) < r + .06), lambda p: np.abs(p[:, 2]) - z1)
    c = s.P.mean(1); d = np.zeros(len(c), bool); g = np.cross(s.P[:, 1] - s.P[:, 0], s.P[:, 2] - s.P[:, 0]); g = s.N.mean(1) if g.any() else g
    for x, y, r in W: q = np.stack([c[:, 0] - x, c[:, 1] - y], 1); l = np.hypot(*q.T); d |= (l < r) & ((g[:, :2] * q).sum(1) < .35 * l) # qanotning tashqi (yuqoriga qaragan) yuzasi bo'yoqligicha qoladi
    return sinfla(s, _al(k, s) & d & (np.abs(c[:, 2]) < z1), 'VO')
def _al(k, s): return k(s) if callable(k) else k
def koz(s, N, bx, d=.0085, R=None): # orqa ko'rinish oynasi: qobiqning orqa yuzasi chizig'idan d ichkarida yupqa ko'zgu
    from skimage.measure import find_contours; import scipy.ndimage as nd; R = R or Ray(np.ascontiguousarray(s.P)); h = .0015
    for sg in (1, -1):
        y = np.arange(bx[2], bx[3], h); z = np.arange(bx[4], bx[5], h); Y, Z = np.meshgrid(y, z, indexing='ij'); n = Y.size; i, t, _, _ = R.hit(np.stack([np.full(n, bx[0] - .06), Y.ravel(), Z.ravel() * sg], 1), np.tile([1., 0, 0], (n, 1))); x = bx[0] - .06 + np.where(i >= 0, t, 9); g = np.cross(s.P[i][:, 1] - s.P[i][:, 0], s.P[i][:, 2] - s.P[i][:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); m = ((i >= 0) & (x < bx[1])).reshape(Y.shape); m = nd.binary_fill_holes(m); l, q = nd.label(m); m = l == np.argmax(np.bincount(l.ravel())[1:]) + 1; f = (np.abs(g[:, 0]) > .80).reshape(Y.shape) & m; f = nd.binary_opening(f, iterations=3); l, q = nd.label(f); f = l == np.argmax(np.bincount(l.ravel())[1:]) + 1; f = nd.binary_fill_holes(nd.binary_closing(np.pad(f, 12), iterations=8)[12:-12, 12:-12]); X = x.reshape(Y.shape); A = np.stack([Y[f], Z[f], np.ones(f.sum())], 1); c = np.linalg.lstsq(A, X[f], rcond=None)[0]; e = X[f] - A @ c; print('ko‘zgu', sg, 'yuza', round(f.sum() * h * h * 1e4), 'sm2, notekislik mm', np.round(np.percentile(e, [1, 50, 99]) * 1e3, 1), 'tekislik', c.round(3))
        dd = nd.distance_transform_edt(f) * h; dd = nd.gaussian_filter(dd, 2.5); P = max(find_contours(dd, d), key=len)[:-1]; P = P[::max(1, len(P) // 72)]; p = np.stack([y[0] + P[:, 0] * h, z[0] + P[:, 1] * h], 1); o = np.percentile(e, 4) - .0016; xx = p[:, 0] * c[0] + p[:, 1] * c[1] + c[2] + o; a = np.stack([xx, p[:, 0], p[:, 1] * sg], 1); m0 = a.mean(0); b = np.roll(a, -1, 0); T = np.stack([np.broadcast_to(m0, a.shape), a, b], 1); e2 = nv([.004, 0, 0]); S = np.concatenate([np.stack([a, a + e2, b + e2], 1), np.stack([a, b + e2, b], 1)])
        gg = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 0].mean(); T = T if gg < 0 else T[:, ::-1]; N(T.astype('f4'), 'MI'); N(S.astype('f4'), 'GB')
def tepa_y(R, x, z, y0=2.2): i, t, _, _ = R.hit(nv([[x, y0, z]]), nv([[0, -1., 0]])); return y0 - float(t[0]), int(i[0])
def ilgak(N, p, d, n, cls='S1'): # shatak tasmasi: qizil halqa
    d, n = nv(d), nv(n); p = nv(p); w = np.cross(d, n); q = spl([p, p + d * .045 + n * .010, p + d * .085 + n * .004, p + d * .092 - n * .006, p + d * .080 - n * .014, p + d * .040 - n * .012, p - n * .004], 6); N(sweep(q, 1., prof=nv([(-.0125, -.0012), (.0125, -.0012), (.0125, .0012), (-.0125, .0012)]) if abs(w[2]) > .5 else nv([(-.0012, -.0125), (.0012, -.0125), (.0012, .0125), (-.0012, .0125)])), cls)
def mix_(N, R, s, x, z): # kapot qulfi: yumaloq likobcha va o'qi
    y, i = tepa_y(R, x, z); g = np.cross(s.P[i, 1] - s.P[i, 0], s.P[i, 2] - s.P[i, 0]).astype('f8'); g /= np.linalg.norm(g); g *= np.sign(g[1]); p = nv([x, y, z]); N(cyl(p - g * .002, p + g * .0022, .0185, .0165, 24), 'AL'); N(cyl(p + g * .002, p + g * .009, .0052, .0045, 12), 'IM')
def tozala(N, R, a, b, L=.55): # bitta uzun tozalagich: a - o'q joyi, b - uchi (x,z), oynaga yotqizilgan
    t = np.linspace(0, 1, 15); q = np.array([[a[0] + (b[0] - a[0]) * u, 0, a[1] + (b[1] - a[1]) * u] for u in t]); q[:, 1] = [tepa_y(R, *r)[0] for r in q[:, [0, 2]]]; q[:, 1] = np.maximum(q[:, 1], np.convolve(np.pad(q[:, 1], 1, mode='edge'), [.25, .5, .25], 'valid')); up = nv([0, 1., 0]); arm = q + up * np.interp(t, [0, .15, 1], [.030, .024, .012])[:, None]; N(sweep(arm[:11], np.linspace(.0085, .0045, 11), 8), 'MB:5'); N(cyl(q[0] - up * .02, arm[0] + up * .012, .016, .013, 18), 'MB:5'); k = t > 1 - L; bl = q[k] + up * .0065; N(sweep(bl, 1., prof=nv([(-.003, -.007), (.003, -.007), (.0065, .004), (-.0065, .004)])), 'MB:5')
def quyma(s, N): # yig'ilgan qismlarni qo'shish
    L = {}
    for P, c in zip(N.P, N.C): L.setdefault(c, []).append(np.asarray(P, 'f4'))
    return cat(s, *[yangi(np.concatenate(v), c) for c, v in L.items()])
class Yig: # Qur kabi, lekin sinf nomi 'MB:5' (guruhi bilan) bo'lishi mumkin
    def __init__(s): s.P, s.C = [], []
    def __call__(s, m, cls): P = tri(m) if isinstance(m, MF) else np.asarray(m, 'f4'); assert len(P), cls; s.P.append(P); s.C.append(cls); return s
def m3(s):
    s = uya(s, lambda q: q.om('Car_Body'), ((1.3825, .3254, .375), (-1.3825, .3356, .395)), .925); N = Yig(); R = Ray(np.ascontiguousarray(s.P))
    # 1) orqa chiroqlar: asl rasmdagi tartib bo'yicha (svetodiod qatorlari, tormoz, orqaga yurish chizig'i)
    lamp = lambda q: q.om('rueckleuchten'); p = s.P[lamp(s)].reshape(-1, 3); a = np.abs(p[:, 2]); T = a > .5505; o = p[T]; i = p[~T]; uo = lambda P: np.abs(P[:, 2]) - .493 + (P[:, 0] + 2.296) * .9; ui = lambda P: .5505 - np.abs(P[:, 2])
    def chek(P, u, n=26): # lampaning pastki va yuqori chizig'i u bo'ylab
        b = np.linspace(0, u.max(), n + 1); j = np.clip(np.digitize(u, b) - 1, 0, n - 1); lo = np.array([P[j == q, 1].min() if (j == q).any() else np.nan for q in range(n)]); hi = np.array([P[j == q, 1].max() if (j == q).any() else np.nan for q in range(n)]); c = (b[1:] + b[:-1]) / 2; k = np.isfinite(lo); from scipy.ndimage import gaussian_filter1d as gf; return c[k], gf(lo[k], 1.2), gf(hi[k], 1.2)
    co, lo, hoo = chek(o, uo(o)); ci, li, hi = chek(i, ui(i)); print('fonar tashqi u', co.max().round(3), lo.round(3)[::5], hoo.round(3)[::5], 'ichki', ci.max().round(3), li.round(3)[::5], hi.round(3)[::5]); um = co.max(); vm = ci.max()
    def maydon(P, d, u0, u1, t0, t1): u = uo(P) if d else ui(P); c, l, h = (co, lo, hoo) if d else (ci, li, hi); L, H = np.interp(u, c, l), np.interp(u, c, h); t = (P[:, 1] - L) / (H - L); return np.minimum.reduce([u - u0, u1 - u, (t - t0) * .15, (t1 - t) * .15])
    Z = [('RV', 1, .022, um * .84, .10, .25), ('TL', 1, .020, um * .56, .33, .50), ('TL', 1, um * .62, um * .86, .33, .50), ('BL', 1, .026, um * .27, .555, .72), ('BL', 1, um * .30, um * .56, .555, .72), ('TL', 1, .030, um * .56, .775, .92), ('TL', 0, .016, vm * .90, .12, .37), ('BL', 0, vm * .22, vm * .72, .47, .66), ('TB', 0, .018, vm * .72, .75, .90)]
    for cls, d, *q in Z:
        tomon = lambda s: lamp(s) & ((np.abs(s.P[:, :, 2]).mean(1) > .5505) == bool(d)); f = lambda P, d=d, q=q: maydon(P, d, *q)
        for j in range(4): # har chet alohida kesiladi: burchaklar aniq chiqadi
            u0, u1, t0, t1 = q; g = [lambda P: (uo(P) if d else ui(P)) - u0, lambda P: u1 - (uo(P) if d else ui(P)), lambda P: maydon(P, d, -9, 9, t0, 9), lambda P: maydon(P, d, -9, 9, -9, t1)][j]; k = tomon(s); fk = f(s.P.mean(1).astype('f8')) > -.05; s = bol(s, k & fk, g)
        k = tomon(s); k[k] = f(s.P[k].mean(1).astype('f8')) > 0; s = sinfla(s, k, cls)
    s = sinfla(s, lamp(s) & ~np.isin(s.M, [q for q, n in enumerate(s.mats) if str(n).startswith('K:')]), 'RG')
    # 2) ochiq teshiklar ortidagi qora qutilar
    old = [(1.90, 0), (1.86, .40), (1.76, .62), (1.30, .62), (1.30, -.62), (1.76, -.62), (1.86, -.40)]; M = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], 'f8'); M[:, 2] *= np.sign(np.linalg.det(M)); N(at(prism(old, .52), M, (0, .33, 0)), 'VO'); [N(box((1.205, .735, .402 * q), (.32, .012, .28)), 'VO') for q in (1, -1)]; [N(box((1.825, .125, .625 * q), (.07, .15, .45)), 'VO') for q in (1, -1)]
    zz = np.linspace(-.70, .70, 29); L = [] # kapot bilan oyna orasidagi tirqish osti
    for z in zz: xx = np.linspace(.60, 1.02, 85); i, t, _, _ = R.hit(np.stack([xx, 0 * xx + 2.2, 0 * xx + z], 1), np.tile([0, -1., 0], (85, 1))); y = np.where(i >= 0, 2.2 - t, np.nan); b = np.flatnonzero(~np.isfinite(y) | (y < np.nanmedian(y) - .10)); c = xx[b].mean() if len(b) else .93 - .42 * z * z; k = (np.abs(xx - c) < .10) & np.isfinite(y) & (y > np.nanmedian(y) - .10); L.append((c, np.nanmin(y[k]) - .016))
    L = np.array(L); from scipy.ndimage import gaussian_filter1d as gf; cx, cy = gf(L[:, 0], 1.5, mode='nearest'), np.minimum(gf(L[:, 1], 1., mode='nearest'), L[:, 1]); a = np.stack([cx - .085, cy, zz], 1); b = np.stack([cx + .085, cy, zz], 1); N(np.concatenate([np.stack([a[:-1], b[:-1], b[1:]], 1), np.stack([a[:-1], b[1:], a[1:]], 1)])[:, ::-1], 'VO'); print('tirqish osti', L[[0, 7, 14]].round(3).tolist())
    for q in (1, -1): N(box((-.445, .22, q * .845), (.20, .16, .012)), 'VO'); N(box((.955, .555, q * .815), (.14, .13, .010)), 'VO')
    N(box((-2.10, .285, 0), (.36, .30, 1.10)) - uni(*[cyl((-2.6, .186, z * q), (-2.2, .186, z * q), .034, n=24) for z in (.47, .55) for q in (1, -1)]), 'VO')
    for q in (1, -1):
        for z in (.470, .550): a, b = nv([-2.374, .186, q * z]), nv([-2.16, .186, q * z]); N(cyl(a, b, .0275, n=30) - cyl(a - nv([.01, 0, 0]), b + nv([.01, 0, 0]), .0245, n=30), 'EX'); N(cyl(a + nv([.045, 0, 0]), b, .0250, n=24), 'EI')
    for x, y, r in ((1.3825, .3254, .398), (-1.3825, .3356, .412)): # uya qobig'i: asl qobiq bo'laklari orasidagi tirqishlar yopiladi
        a = np.linspace(-.62, np.pi + .62, 53); z = np.linspace(.60, .915, 13); A, Z_ = np.meshgrid(a, z, indexing='ij'); d = np.stack([np.cos(A), np.sin(A), 0 * A], -1)
        for q in (1, -1): # radius tashqi teridan 14 mm ichkarida qoladi: qanot ustiga chiqmasin
            o = np.stack([np.full(A.shape, x), np.full(A.shape, y), Z_ * q], -1); i, t, _, _ = R.hit((o + d * 1.1).reshape(-1, 3), -d.reshape(-1, 3)); h = np.where(i >= 0, 1.1 - t, r).reshape(A.shape); h = np.where(np.sin(A) > .15, h, r + .02); from scipy.ndimage import minimum_filter as mf; h = np.clip(mf(h, 3, mode='nearest') - .014, .30, r); G = o + d * h[..., None]; a_, b_, c_, d_ = G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]; N(np.concatenate([np.stack([a_, d_, c_], 2).reshape(-1, 3, 3), np.stack([a_, c_, b_], 2).reshape(-1, 3, 3)])[:, ::q], 'VO'); e = np.concatenate([G[:, 0], G[:1, 0]]); m = np.tile([x, y, .60 * q], (len(e) - 1, 1)); N(np.stack([m, e[:-1], e[1:]], 1)[:, ::q], 'VO')
    # 3) belgilar, tozalagich, kapot qulflari, shatak tasmasi
    for x in (2.045,): y, i = tepa_y(R, x, 0); e = .01; g = nv([-(tepa_y(R, x + e, 0)[0] - tepa_y(R, x - e, 0)[0]) / (2 * e), 1, 0]); g /= np.linalg.norm(g); p = nv([x, y, 0]); print('old belgi', p.round(4), 'normal', g.round(3)); N(cyl(p - g * .003, p + g * .0030, .0410, .0400, 48), 'RN')
    f = lambda y: -3 + float(R.hit(nv([[-3., y, 0]]), nv([[1., 0, 0]]))[1][0]); y = .752; g = nv([-1, (f(y + .01) - f(y - .01)) / .02, 0]); g /= np.linalg.norm(g); p = nv([f(y), y, 0]); print('orqa belgi', p.round(4), 'normal', g.round(3)); N(cyl(p - g * .003, p + g * .0030, .0410, .0400, 48), 'RN')
    tozala(N, R, (.845, .02), (.235, .30)); [mix_(N, R, s, x, z * q) for x, z in ((1.87, .33), (1.02, .60)) for q in (1, -1)]; ilgak(N, (2.148, .252, -.375), (.9, -.25, 0), (.25, .95, 0)); ilgak(N, (-2.364, .335, .50), (-.9, -.3, 0), (-.3, .95, 0)); return quyma(s, N)
def r8(s):
    s = uya(s, lambda q: q.mm('White'), ((1.325, .326, .365), (-1.325, .350, .380)), .865); N = Yig(); R = Ray(np.ascontiguousarray(s.P)); koz(s, N, (.52, .70, .66, .90, .78, 1.02), .0125, R)
    tozala(N, R, (1.085, 0), (.42, .02)); [mix_(N, R, s, x, z * q) for x, z in ((1.80, .56), (1.16, .52)) for q in (1, -1)]; ilgak(N, (2.277, .245, -.335), (.9, -.2, 0), (.2, .95, 0)); ilgak(N, (-2.075, .365, .30), (-.9, -.25, 0), (-.25, .95, 0)); return quyma(s, N)
def agera(s):
    s = uya(s, lambda q: q.mm('Car Texture'), ((1.331, .335, .405), (-1.331, .355, .425)), .945); N = Yig(); koz(s, N, (.36, .62, .66, .98, .84, 1.14), .0085); return quyma(s, N)
def tuzat(car, s): return dict(m3=m3, r8=r8, agera=agera)[car](s)
