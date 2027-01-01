# Modellash asboblari: qirralari faskali plitalar, loft, sweep, quvur, bolt. Hammasi uchburchak ro'yxati (n,3,3) qaytaradi
import numpy as np, mapbox_earcut as ec
from mz import silliq, weld, simp, join, compact, bake, orient, oct16
A = np.array
def bir(v): v = np.asarray(v, 'f8'); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def ss(a, b, x): t = np.clip((np.asarray(x, 'f8') - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def tor(S, yopiq=False): # S: (nu, nv, 3) -> uchburchaklar; yopiq: v bo'yicha aylana
    S = np.asarray(S, 'f8'); 
    if yopiq: S = np.concatenate([S, S[:, :1]], 1)
    a, b, c, d = S[:-1, :-1], S[1:, :-1], S[1:, 1:], S[:-1, 1:]; # qisqa diagonal
    q = np.linalg.norm(a - c, axis=-1) <= np.linalg.norm(b - d, axis=-1); T = np.empty(a.shape[:2] + (2, 3, 3)); T[q] = np.stack([np.stack([a, b, c], -2), np.stack([a, c, d], -2)], -3)[q]; T[~q] = np.stack([np.stack([a, b, d], -2), np.stack([b, c, d], -2)], -3)[~q]; T = T.reshape(-1, 3, 3); ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); return T[ar > 1e-12]
def kopb(P2, holes=()): # 2D ko'pburchak -> uchburchak indekslari
    R = [np.asarray(P2, 'f8')] + [np.asarray(h, 'f8') for h in holes]; V = np.concatenate(R); e = np.cumsum([len(r) for r in R]).astype(np.uint32); I = ec.triangulate_float64(V, e).reshape(-1, 3); return V, I
def hajm(T): return np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6
def tashq(T, ref=None): # normallar tashqariga: hajm ishorasi (markazga nisbatan)
    c = T.reshape(-1, 3).mean(0) if ref is None else ref; return T if hajm(T - c) >= 0 else T[:, ::-1]
def loft(S, qopqoq=(1, 1)): # S: (nu, nv, 3) yopiq kesimlar; uchlari qopqoqli
    S = np.asarray(S, 'f8'); L = [tor(S, True)]; q = []
    for k, i in ((0, 0), (1, -1)):
        if S.shape[1] < 3: continue
        s = S[i]; c = s.mean(0); u, _, vt = np.linalg.svd(s - c); p = (s - c) @ vt[:2].T; _, I = kopb(p); t = s[I]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(0); o = c - S[1 if i == 0 else -2].mean(0); t = t if n @ o >= 0 else t[:, ::-1]; q.append((qopqoq[k], t))
    X = np.concatenate(L + [t for _, t in q]); g = L[0]; n0 = len(g); # yon devor yo'nalishi umumiy hajm bilan
    c = X.reshape(-1, 3).mean(0); g = g if hajm(np.concatenate([g] + [t for _, t in q]) - c) >= hajm(np.concatenate([g[:, ::-1]] + [t for _, t in q]) - c) else g[:, ::-1]; return np.concatenate([g] + [t for k, t in q if k])
def yumaloq(P, r, n=5): # burchaklarni yumaloqlash; r: bitta yoki har burchakka
    P = np.asarray(P, 'f8'); m = len(P); r = np.broadcast_to(np.asarray(r, 'f8'), (m,)); O = []
    for i in range(m):
        a, b, c = P[i - 1], P[i], P[(i + 1) % m]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; co = np.clip(u @ v, -1, 1); th = np.arccos(co)
        if r[i] < 1e-6 or th > 3.12: O.append(b[None]); continue
        d = min(r[i] / np.tan(th / 2), .48 * lu, .48 * lv); R = d * np.tan(th / 2); bi = bir(u + v); ce = b + bi * (R / np.sin(th / 2)); a0 = np.arctan2(*(b + u * d - ce)[::-1]); a1 = np.arctan2(*(b + v * d - ce)[::-1]); da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi; t = a0 + da * np.linspace(0, 1, n + 1); O.append(ce + R * np.stack([np.cos(t), np.sin(t)], 1))
    return np.concatenate(O)
def yuza2(P): x, y = P.T; return .5 * (x * np.roll(y, -1) - np.roll(x, -1) * y).sum()
def ichkari(P, d): # konturni d ga ichkariga surish (kichik faska uchun)
    P = np.asarray(P, 'f8'); s = np.sign(yuza2(P)); e = bir(np.roll(P, -1, 0) - P); n = np.stack([-e[:, 1], e[:, 0]], 1) * s; m = n + np.roll(n, 1, 0); m = m / np.maximum((m * m).sum(1, keepdims=True) / 2, .35); return P + m * d
def plita(P2, o, ex, ey, t, f=.0015, holes=(), egri=None): # yassi plita: P2 kontur (ex,ey) tekislikda, qalinligi t (normal bo'ylab ±t/2), qirrasi faskali. egri(p3)->p3: egish
    o, ex, ey = A(o, 'f8'), bir(ex), bir(ey); ez = np.cross(ex, ey); P2 = np.asarray(P2, 'f8'); P2 = P2 if yuza2(P2) > 0 else P2[::-1]; H = [np.asarray(h, 'f8') for h in holes]; H = [h if yuza2(h) < 0 else h[::-1] for h in H]; M = lambda p, z: o + p[:, :1] * ex + p[:, 1:] * ey + z * ez; T = []; f = min(f, t * .45)
    Pi, Hi = ichkari(P2, f), [ichkari(h, -f) for h in H]; V, I = kopb(Pi, Hi); c = V[I]; cc = (c[:, 1, 0] - c[:, 0, 0]) * (c[:, 2, 1] - c[:, 0, 1]) - (c[:, 1, 1] - c[:, 0, 1]) * (c[:, 2, 0] - c[:, 0, 0]); I = np.where((cc < 0)[:, None], I[:, ::-1], I)
    for z, w in ((t / 2, 1), (-t / 2, -1)): q = M(V, z)[I]; T.append(q if w > 0 else q[:, ::-1])
    for a, b in [(P2, Pi)] + list(zip(H, Hi)): S = np.stack([M(b, -t / 2), M(a, -t / 2 + f), M(a, t / 2 - f), M(b, t / 2)], 1); S = np.concatenate([S, S[:1]]); T.append(tor(S)[:, ::-1])
    T = np.concatenate(T); 
    # yo'nalishni tekshirish: yon devor tashqariga
    k = tor(np.concatenate([(lambda S: np.concatenate([S, S[:1]]))(np.stack([M(P2, -t / 2 + f), M(P2, t / 2 - f)], 1))])); g = np.cross(k[:, 1] - k[:, 0], k[:, 2] - k[:, 0]); c0 = M(P2, 0).mean(0); 
    if ((g * (k.mean(1) - c0)).sum() > 0): # tor() ning o'zi tashqariga: yon devorlar teskari qo'yilgan
        n0 = 2 * len(I); T = np.concatenate([T[:n0], T[n0:, ::-1]])
    return T if egri is None else egri(T.reshape(-1, 3)).reshape(-1, 3, 3)
def ramka(P): # egri chiziq bo'ylab burilishsiz ramkalar
    P = np.asarray(P, 'f8'); t = np.gradient(P, axis=0); t = bir(t); n = np.empty_like(P); v = A([0, 1., 0]) if abs(t[0][1]) < .9 else A([1., 0, 0]); n[0] = bir(v - t[0] * (v @ t[0]))
    for i in range(1, len(P)): v = n[i - 1] - t[i] * (n[i - 1] @ t[i]); n[i] = bir(v)
    return t, n, np.cross(t, n)
def nay(P, r, n=10, q=(1, 1)): # quvur; r: bitta yoki har nuqtaga
    P = np.asarray(P, 'f8'); _, N, B = ramka(P); r = np.broadcast_to(np.asarray(r, 'f8'), (len(P),)); a = np.linspace(0, 2 * np.pi, n, endpoint=False); return loft(P[:, None] + (N[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]) * r[:, None, None], q)
def bolt(p, n, r=.006, h=.0035, k=6): # olti qirrali gumbaz boshli bolt (faqat yaqin ko'rinishda)
    n = bir(n); u = bir(np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0])); v = np.cross(n, u); a = np.linspace(0, 2 * np.pi, k, endpoint=False); c = np.stack([np.cos(a), np.sin(a)], 1); R = lambda r, h: p + n * h + r * (c[:, :1] * u + c[:, 1:] * v); S = np.stack([R(r * 1.35, 0), R(r * 1.35, h * .35), R(r, h * .45), R(r * .92, h), R(r * .5, h * 1.25)]); T = tor(S, True); top = R(r * .5, h * 1.25); T2 = np.stack([np.broadcast_to(p + n * h * 1.28, top.shape), top, np.roll(top, -1, 0)], 1); g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T if (g * (T.mean(1) - (p + n * h * .4))).sum() > 0 else T[:, ::-1]; g = np.cross(T2[:, 1] - T2[:, 0], T2[:, 2] - T2[:, 0]) @ n; T2 = T2 if g.sum() > 0 else T2[:, ::-1]; return np.concatenate([T, T2])
def profil(c=1., t=.11, m=.055, n=22, qulf=.004): # teskari qanot kesimi (pastga bosadi): (x orqaga 0..c, y); m egilish; qulf: orqa qirra qalinligi
    b = (1 - np.cos(np.linspace(0, np.pi, n))) / 2; yt = 5 * t * (.2969 * np.sqrt(b) - .1260 * b - .3516 * b ** 2 + .2843 * b ** 3 - .1036 * b ** 4); p = .42; yc = np.where(b < p, m / p ** 2 * (2 * p * b - b * b), m / (1 - p) ** 2 * (1 - 2 * p + 2 * p * b - b * b)); yt = np.maximum(yt, qulf / 2 / c * ss(.6, 1, b)); up = np.stack([b, -yc + yt], 1); lo = np.stack([b, -yc - yt], 1); return np.concatenate([up[::-1], lo[1:]]) * c # orqa yuqoridan -> old -> orqa pastga
def egrilik(z, y): return np.interp
class Toplam: # material va silliqlash burchagi bilan bo'laklar yig'indisi
    def __init__(s): s.L = []
    def q(s, T, mat, ang=35, suyak=0, lod=1): # lod: 0 faqat yaqinda, 1 hamma joyda
        T = np.asarray(T, 'f8').reshape(-1, 3, 3)
        if len(T): s.L.append((T, mat, ang, suyak, lod))
        return s
    def yig(s, lod=0): # -> V, N, C(material + suyak*64), I
        O = []
        for T, m, a, b, l in s.L:
            if lod and l == 0: continue
            T = T.astype('f4'); g = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); T = T[g > 1e-10]; N = silliq(T, a); O.append(weld(T, N, np.full(len(T), m + b * 64, 'i4')))
        return join(O) if O else None
