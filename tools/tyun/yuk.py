# Tyuning asboblari: o'yindagi tayyor mashina to'rlarini o'qish (13 ta mashina), nur otish, tez ko'rish
import sys, json, os, numpy as np
H = ''; sys.path[:0] = [H + 'tools', H + 'tools/mash']
from pack import unpack
from km import Ray
from carview import view, studio, cyl
from PIL import Image
G = H + 'game/data/'; W = 'ish/work/tyun/'
OZ = ['lochin', 'bori', 'arslon', 'chavandoz', 'safar', 'furgon']; MOD = ['m4', 'svj', 't4', 'chiron', 'r8', 'm3', 'agera', 'mistral', 'laf', 'genesis', 'amg', 'mie', 'brabus', 'ghost', 'vaz', 'cobalt', 'han', 'cla', 'cls', 'u9', 'rennsport', 'huayra', 'maybach']; HAMMA = OZ + MOD
UP = dict(lochin=(.145, .50, .15), bori=(.14, .70, .375), chavandoz=(.09, .58, .33), safar=(.13, .57, .28), furgon=(.10, .58, .32)) # miqdor, yuqori chegara, pastki chegara (car.js UP)
CHIQ = dict(m4=(.022, .020), svj=(.040, .046), t4=(.015, .015), chiron=(.017, .029), lochin=(.021, .027), bori=(.033, .041), arslon=(.017, .017), chavandoz=(.016, .029), safar=(.011, .017), furgon=(.011, .019), r8=(0, 0), m3=(0, 0), agera=(0, 0), mistral=(0, 0), laf=(0, 0), genesis=(0, 0), amg=(0, 0), mie=(0, 0), brabus=(0, 0), ghost=(0, 0), **{n: (0, 0) for n in ('vaz', 'cobalt', 'han', 'cla', 'cls', 'u9', 'rennsport', 'huayra', 'maybach')})
MD = dict( # mspec.js: g'ildirak markazi x, shina [radius, tashqi z, eni]
    m4=dict(x=(1.406, -1.406), ty=((.3305, .8925, .255), (.3375, .9125, .275)), mi=(-2.448, 2.219, 1.383)), svj=dict(x=(1.35, -1.35), ty=((.3305, .9875, .255), (.3555, 1.0175, .355)), mi=(-2.411, 2.559, 1.124)),
    t4=dict(x=(1.356, -1.356), ty=((.3432, 1.005, .255), (.3809, 1.005, .355)), mi=(-2.0985, 2.339, 1.126)), chiron=dict(x=(1.3555, -1.3555), ty=((.3395, 1.017, .285), (.3555, 1.0105, .355)), mi=(-2.407, 2.364, 1.18)),
    r8=dict(x=(1.325, -1.325), ty=((.326, .935, .315), (.350, .948, .330)), mi=(-2.223, 2.363, 1.189)), m3=dict(x=(1.3825, -1.3825), ty=((.3254, .958, .285), (.3356, .956, .300)), mi=(-2.483, 2.404, 1.280)), agera=dict(x=(1.331, -1.331), ty=((.332, .975, .265), (.352, .990, .345)), mi=(-2.215, 2.271, 1.178)),
    mistral=dict(x=(1.355, -1.355), ty=((.3395, 1.010, .285), (.3555, 1.008, .355)), mi=(-2.219, 2.387, 1.136)), laf=dict(x=(1.3155, -1.3155), ty=((.3280, 1.000, .270), (.3420, .985, .345)), mi=(-2.095, 2.651, 1.135)), genesis=dict(x=(1.3924, -1.3924), ty=((.3445, .985, .300), (.3445, .985, .300)), mi=(-2.488, 2.338, 1.316)),
    amg=dict(x=(1.315, -1.315), ty=((.3400, 1.020, .325), (.3535, 1.020, .335)), mi=(-2.351, 2.313, 1.24)), mie=dict(x=(1.4528, -1.4528), ty=((.3586, .988, .275), (.3679, .994, .315)), mi=(-2.389, 2.453, 1.280)), brabus=dict(x=(1.4352, -1.4352), ty=((.4120, 1.004, .300), (.4120, 1.008, .355)), mi=(-2.265, 2.340, 1.928)),
    ghost=dict(x=(1.634, -1.634), ty=((.3800, .940, .265), (.3800, .940, .290)), mi=(-2.890, 2.543, 1.546)),
    vaz=dict(x=(1.2075, -1.2075), ty=((.2930, .766, .160), (.2930, .770, .160)), mi=(-2.254, 1.818, 1.375)), cobalt=dict(x=(1.366, -1.366), ty=((.3175, .843, .205), (.3175, .843, .205)), mi=(-2.263, 2.221, 1.501)), han=dict(x=(1.450, -1.450), ty=((.3530, .925, .263), (.3530, .920, .258)), mi=(-2.562, 2.430, 1.475)),
    cla=dict(x=(1.3485, -1.3485), ty=((.3265, .879, .235), (.3265, .875, .235)), mi=(-2.380, 2.311, 1.429)), cls=dict(x=(1.4385, -1.4385), ty=((.3320, .918, .260), (.3320, .925, .285)), mi=(-2.622, 2.342, 1.417)), u9=dict(x=(1.453, -1.453), ty=((.3580, 1.002, .280), (.3720, 1.005, .325)), mi=(-2.373, 2.598, 1.334)),
    rennsport=dict(x=(1.251, -1.251), ty=((.3470, 1.012, .307), (.3540, 1.018, .335)), mi=(-2.354, 2.349, 1.238)), huayra=dict(x=(1.3975, -1.3975), ty=((.3480, .992, .280), (.3550, 1.018, .350)), mi=(-2.456, 2.446, 1.24)), maybach=dict(x=(1.666, -1.666), ty=((.3663, .950, .260), (.3663, .957, .290)), mi=(-2.893, 2.561, 1.523)))
KESB = dict(lochin=[(-2.15, -1.49, .10, .392, .088, .52, (2,))], bori=[(-2.295, -1.655, .112, .426, .08, .495, (2,))]) # bamper to'plami o'rnatilganda olinadigan zavod diffuzor qanotchalari
EX = dict(m4=[(-2.41, .304, .27), (-2.41, .304, .36)], svj=[(-2.29, .612, .29)], t4=[(-2.007, .304, .383), (-1.99, .305, .503)], chiron=[(-2.292, .253, .137)], r8=[(-1.893, .276, .541)], m3=[(-2.374, .182, .47), (-2.374, .182, .55)], agera=[(-2.086, .33, .081)], mistral=[(-2.10, .31, .11)], laf=[(-1.886, .305, .659)], genesis=[(-2.21, .30, .08)], ghost=[(-2.82, .331, .491)], vaz=[(-2.17, .232, .29)], cobalt=[(-2.206, .379, .522)], cla=[(-2.276, .312, .53), (-2.276, .312, .66)], cls=[(-2.562, .340, .50), (-2.562, .340, .62)], rennsport=[(-2.346, .332, .055)], huayra=[(-2.456, .544, .084)]) # tutun quvurlari (x, y, |z|)
KESC = dict(chavandoz=[(.80, .88, .05, .56, .45, 1.0, (5,)), (-1.75, -1.65, .05, .56, .45, 1.0, (5,))], arslon=[(.80, .88, .05, .56, .45, 1.0, (5,))]) # poyga to'plami bilan olinadigan loy to'sqichlari
KES = dict( # zavod qanotining kuzov/detal to'riga qo'shilib ketgan tayanchlari: (x0,x1, y0,y1, |z|0,|z|1, materiallar) - shu quti ichidagi uchburchaklar olib tashlanadi
    r8=[(-2.05, -1.57, .808, 1.11, .415, .437, (5,))], m3=[(-2.39, -2.06, .845, 1.205, .464, .495, (5,))], agera=[(-2.20, -.76, .78, 1.02, .318, .361, (2, 6, 58))], svj=[(-2.17, -1.81, .862, 1.09, .518, .90, (2,)), (-2.17, -1.81, .96, 1.12, .50, .92, tuple(range(64)))],
    lochin=[(-2.34, -2.01, .918, 1.07, 0, .81, (4,))], chavandoz=[(-1.99, -1.61, 1.31, 1.54, 0, .68, (1,))], genesis=[(-2.39, -2.23, 1.165, 1.19, 0, .43, (7,))], amg=[(-2.205, -2.06, .885, 1.012, .39, .44, (5,))], u9=[(-2.10, -1.94, 1.24, 1.37, .42, .51, tuple(range(64)))])
def okt(n): # int16 oktaedr -> normal
    e = np.asarray(n, 'f8') / 32767; v = np.column_stack([e, 1 - np.abs(e).sum(1)]); t = np.maximum(-v[:, 2], 0); v[:, 0] += np.where(v[:, 0] >= 0, -t, t); v[:, 1] += np.where(v[:, 1] >= 0, -t, t); return (v / np.linalg.norm(v, axis=1, keepdims=True)).astype('f4')
_oz = None
def ozlar():
    global _oz
    if _oz is None: _oz = unpack(G + 'cars.png')
    return _oz
def mesh_oz(k, m): A, _ = ozlar(); P = A[k + '_p'].reshape(-1, 3) * np.array(m['s']) + np.array(m['lo']); I = A[k + '_i'].astype('i8'); I = (np.cumsum(I) if m.get('d') else I).reshape(-1, 3); q = A.get(k + '_m'); return P.astype('f4'), okt(A[k + '_n'].reshape(-1, 2)), A[k + '_a'] / 255., (q if q is not None else np.zeros(len(P), 'u1')).astype('i4'), I.astype('u4')
def mesh_mod(D, k, m, gr=(8e-5, -2.6)): n = m['v']; P = D[k + '_p'].reshape(3, n).T * gr[0] + gr[1]; w = D[k + '_w']; z = D[k + '_i'].astype('i8'); d = np.where(z & 1, -((z + 1) >> 1), z >> 1); return P.astype('f4'), okt(D[k + '_n'].reshape(2, n).T), ((w >> 6) & 63) / 63., (w & 63).astype('i4'), np.cumsum(d).reshape(-1, 3).astype('u4')
def kotar(n, P): # KUZ: orqa bamper ko'tarilishi (shaderdagi bilan bir xil)
    if n not in UP: return P
    a, hi, lo = UP[n]; M = ozlar()[1][n]; xc, yc, r = M['wells'][1][:3]; ux, uy = xc - r * .80, 1 / (r * .32); P = P.copy(); k = np.clip((ux - P[:, 0]) * uy, 0, 1); t = np.clip((P[:, 1] - lo) / (hi - lo), 0, 1); P[:, 1] += a * k * k * (3 - 2 * k) * (1 - t * t * (3 - 2 * t)); return P
class Mash: # bitta mashina: kuzov + detal to'rlari, g'ildirak joylari, nur otish
    def __init__(s, n, lod=0, yalang=False): # yalang: zavod qanotisiz
        s.n = n; s.oz = n in OZ; s.M = {}
        if s.oz:
            m = ozlar()[1][n]; b = mesh_oz(f'{n}.body{lod}', m['body'][lod]); p = mesh_oz(f'{n}.parts{min(lod, 1)}', m['parts'][min(lod, 1)]); s.M['kuzov'] = (kotar(n, b[0]),) + b[1:]; s.M['detal'] = (kotar(n, p[0]),) + p[1:]; s.meta = m
            s.wx = [m['wells'][0][0], m['wells'][1][0]]; s.arka = [m['wells'][i][1:3] for i in (0, 1)]; s.ty = [tuple(t) for t in m['tyre']]; s.mi = (m['mi']['x0'], m['mi']['x1'], m['mi']['y1'])
        else:
            D, m = unpack(G + n + '.png'); s.D = D; s.meta = m; gr = m.get('gr', (8e-5, -2.6)); s.gr = gr; s.M['kuzov'] = mesh_mod(D, f'b{lod}', m[f'b{lod}'], gr); s.M['oyna'] = mesh_mod(D, f'g{lod}', m[f'g{lod}'], gr)
            if f'w{lod}' in m: s.M['qanot'] = mesh_mod(D, f'w{lod}', m[f'w{lod}'], gr)
            q = MD[n]; s.wx = list(q['x']); s.ty = [tuple(t) for t in q['ty']]; s.mi = q['mi']; s.arka = [(t[0], t[0] + .035) for t in s.ty]
        s.zt = [s.ty[a][1] + CHIQ[n][a] for a in (0, 1)] # shinaning tashqi yuzasi z
        s._r = {}
        if yalang:
            s.M.pop('qanot', None)
            for x0, x1, y0, y1, z0, z1, mt in list(KES.get(n, ())) + list(KESB.get(n, ()) if yalang == 2 else ()):
                for k in ('detal',) if s.oz else ('kuzov', 'oyna'): P, N, A, C, I = s.M[k]; z = np.abs(P[:, 2]); v = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1) & (z >= z0) & (z < z1) & np.isin(C, mt); t = v[I].all(1); s.M[k] = P, N, A, C, I[~t]
    def tri(s, *ks): return np.concatenate([s.M[k][0][s.M[k][4]] for k in ks if k in s.M])
    def ray(s, *ks):
        ks = tuple(k for k in ks if k in s.M)
        if ks not in s._r: s._r[ks] = Ray(s.tri(*ks))
        return s._r[ks]
    def ot(s, o, d, ks=('kuzov', 'detal', 'oyna')): # nurlar: (n,3) -> masofa (urilmasa inf)
        o = np.asarray(o, 'f4').reshape(-1, 3); d = np.broadcast_to(np.asarray(d, 'f4'), o.shape); i, t, _, _ = s.ray(*ks).hit(o, d); return np.where(np.asarray(i) >= 0, np.asarray(t), np.inf)
    def shina(s): # ko'rish uchun oddiy silindrlar
        L = []
        for a in (0, 1):
            r, _, w = s.ty[a]; z = s.zt[a] + getattr(s, 'iz', 0); L += [cyl(s.wx[a], r, z - w, z, r, 56), cyl(s.wx[a], r, -z, -z + w, r, 56)]
        return L
# ---- ko'rish: material raqami -> rang (r,g,b, yaltirash)
RANG = {0: (.50, .06, .05, 1), 1: (.02, .02, .022, 1), 2: (.03, .03, .032, .15), 3: (.55, .55, .56, .6), 4: (.035, .035, .04, .9), 5: (.80, .50, .10, 1), 6: (.05, .06, .07, 1.2), 7: (.5, .5, .5, .4), 8: (.62, .62, .63, .4), 9: (.012, .012, .012, .1)}
MM = {0: 0, 1: 2, 2: 4, 3: 4, 4: 1, 5: 2, 6: 9, 7: 3, 8: 3, 14: 8, 15: 8, 16: 5, 17: 5, 20: 2, 21: 3, 23: 1, 24: 8, 25: 3, 60: 6, 61: 6, 62: 5, 63: 1} # model material -> ko'rish rangi
def korin(m, kit=(), qanot=True, shina=True, xira=None): # view() uchun ro'yxat; kit: [(V,N,AO,F,mid)]
    L = []
    for k, (P, N, A, C, I) in m.M.items():
        if k == 'qanot' and not qanot: continue
        c = np.full(len(P), 6.) if k == 'oyna' else np.array([MM.get(int(x), 2) for x in range(64)], 'f4')[C] if not m.oz else np.zeros(len(P)) if k == 'kuzov' else np.array([0, 1, 2, 3, 4, 5, 8, 3, 2, 5] + [2] * 60, 'f4')[np.minimum(C, 60)]
        L.append((P, N, A, I, c))
    if shina: L += [(V, N, A * .8, F, 9) for V, N, A, F, _ in m.shina()]
    return L + list(kit)
def boya(g, m=None): # kadr -> rasm
    P, N, hit = g['P'], g['N'], g['hit']; V = P - g['eye']; V /= np.linalg.norm(V, axis=-1, keepdims=True) + 1e-9; f = (V * N).sum(-1) > 0; N = np.where(f[..., None], -N, N); R = V - 2 * (V * N).sum(-1, keepdims=True) * N; nv = np.clip(-(V * N).sum(-1), 0, 1); Fr = .04 + .96 * (1 - nv) ** 5; L = np.array([.4, .8, .45]); L /= np.linalg.norm(L); L2 = np.array([-.5, .6, -.6]); L2 /= np.linalg.norm(L2)
    df = np.clip(N @ L, 0, 1) * .75 + np.clip(N @ L2, 0, 1) * .25 + .40 * (N[..., 1] * .5 + .5) + .05; T = np.array([RANG[i] for i in range(10)]); q = T[np.clip(np.round(g['mid']).astype(int), 0, 9)]
    if m is not None and m.oz: # o'z mashinalarimiz: oyna va qora joylar niqobdan
        from cars import SPECS
        q = q.copy()
    C = q[..., :3] * df[..., None] * 1.3; refl = studio(R) * (Fr * q[..., 3] + np.where(np.round(g['mid']) == 3, .35, 0) + np.where(np.round(g['mid']) == 8, .25, 0)); X = (C + refl[..., None] * 1.2) * g['ao'][..., None] ** .8; X = np.where(hit[..., None], X, np.array([.42, .43, .45])); X = np.clip(X / (1 + X * .15), 0, 1) ** (1 / 2.2); s = g['ss']; X = X.reshape(g['H0'], s, g['W0'], s, 3).mean((1, 3)); return (X * 255).astype(np.uint8)
KAM = dict(old=((5.4, 1.5, 4.8), (.05, .58, 0), 19), yon=((0, .9, 9.4), (0, .62, 0), 17.5), orqa=((-5.4, 2.0, 4.6), (-.05, .62, 0), 19), tepa=((-2.5, 7, .01), (0, 0, 0), 38), oldq=((4.6, .75, 2.4), (1.9, .40, .35), 26), orqaq=((-4.7, 1.25, 2.3), (-1.9, .65, .25), 28), yonq=((1.2, .8, 4.2), (.9, .4, .8), 30), past=((-4.2, .35, 1.8), (-1.9, .35, .2), 28), orq=((-7.5, 1.0, .01), (0, .62, 0), 24), ol=((7.5, .8, .01), (0, .55, 0), 24))
def rasm(m, kams=('old', 'yon', 'orqa'), kit=(), W=640, H=380, ss=2, out=None, **k):
    L = korin(m, kit, **k); L = [(V, N, A, F, 0) if False else (V, N, A, F, c) for V, N, A, F, c in L]; I = []
    for c in kams: e, t, f = KAM[c] if isinstance(c, str) else c; I.append(boya(view2(L, e, t, f, W, H, ss)))
    im = np.concatenate(I, 1)
    if out: Image.fromarray(im).save(out, quality=88)
    return im
def view2(meshes, eye, tgt, fov, W, H, ss): # carview.view, lekin material har nuqtada
    from carview import rast
    W0, H0 = W, H; W *= ss; H *= ss; eye, tgt = np.array(eye, float), np.array(tgt, float); f = tgt - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); sc = H / 2 / np.tan(np.radians(fov) / 2); zb = np.full((H, W), 1e9); out = np.zeros((H, W, 9), np.float32)
    for V, N, AO, F, mid in meshes:
        q = V - eye; z = q @ f; S = np.stack([W / 2 + q @ r / z * sc, H / 2 - q @ u / z * sc], 1); A = np.column_stack([V, N, AO, np.broadcast_to(np.asarray(mid, 'f4'), (len(V),)), z]).astype(np.float32); ok = (z[np.asarray(F, 'i8')] > .05).all(1); rast(S.astype(np.float64), z.astype(np.float64), np.asarray(F, np.int64)[ok], A, W, H, zb, out)
    hit = zb < 1e8; N = out[..., 3:6]; N = N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9); return dict(P=out[..., :3], N=N, ao=out[..., 6], mid=out[..., 7], hit=hit, eye=eye, W0=W0, H0=H0, ss=ss)
if __name__ == '__main__':
    for n in sys.argv[1:] or HAMMA: m = Mash(n); im = rasm(m, out=W + f'k_{n}.jpg'); print(n, {k: len(v[4]) for k, v in m.M.items()}, m.wx, m.zt, m.mi)
