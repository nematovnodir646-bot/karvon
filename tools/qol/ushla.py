# ushla.py: chap kaftni rul gardishiga (silindr) siqib ushlatish. Natija kaft o'qlarida: a - bilakdan bo'g'imlarga, b - ko'rsatkich barmoq tomonga, n - kaftning orqasi
import sys; sys.path.insert(0, 'tools/qol')
from gavda import *
from scipy.optimize import minimize
nz = lambda v: v / np.linalg.norm(v)
def aylan(k, t): # Rodrigues
    k = nz(np.asarray(k, float)); c, s = np.cos(t), np.sin(t); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
class Kaft:
    def __init__(s, rho=.0178, olcham=.95, d=None):
        d = d or yukla(); s.d = d; bo = d['bones']; J = lambda n: bo[n + '.L']['h']; s.w0 = w = J('wrist'); m2, m3, m4, m5 = (J('finger%d-1' % i) for i in (2, 3, 4, 5)); a = nz((m2 + m3 + m4 + m5) / 4 - w); b = m2 - m5; b = nz(b - a * (a @ b)); n = np.cross(a, b); tip = bo['finger3-3.L']['t']
        if n @ (tip - m3) > 0: n = -n
        s.F = np.stack([a, b, n]); s.k = olcham; s.rho = rho; s.to = lambda P: (P - w) @ s.F.T * olcham # kaft o'qlariga (qo'l o'lchami bilan)
        s.V = s.to(d['V']); s.bn = {k[:-2]: dict(h=s.to(q['h']), t=s.to(q['t']), p=q['p'][:-2] if q['p'] else None) for k, q in bo.items() if k.endswith('.L')}
        s.nm = ['wrist'] + ['metacarpal%d' % i for i in range(1, 5)] + ['finger%d-%d' % (f, k) for f in range(1, 6) for k in (1, 2, 3)] + ['lowerarm02', 'lowerarm01', 'upperarm02', 'upperarm01', 'shoulder01']; s.ix = {n: i for i, n in enumerate(s.nm)}
        W = np.zeros((len(s.V), len(s.nm)), 'f4')
        for n in s.nm: q = np.array(d['W'][n + '.L']); W[q[:, 0].astype(int), s.ix[n]] = q[:, 1]
        s.W = W; s.wh = W[:, :20].sum(1)
        s.R = {n: np.eye(3) for n in s.nm[:20]}
        s.ax = {} # bukilish o'qlari (musbat - siqish)
        for f in range(2, 6):
            h = [s.bn['finger%d-%d' % (f, k)]['h'] for k in (1, 2, 3)] + [s.bn['finger%d-3' % f]['t']]
            for k in (1, 2, 3): v = nz(h[k] - h[k - 1]); x = np.array([0, 1., 0]); x = nz(x - v * (v @ x)); s.ax['finger%d-%d' % (f, k)] = x # b atrofida: a -> -n
        q = s.ax['finger3-1']; t = aylan(q, .3) @ np.array([1., 0, 0]); s.sg = -1 if t[2] > 0 else 1
        for k in s.ax: s.ax[k] = s.ax[k] * s.sg
    def mat(s, R=None): # suyaklarning kaft o'qlaridagi harakati (R, ko'chish)
        R = R or s.R; M = {}
        def g(n):
            if n in M: return M[n]
            b = s.bn[n]; p = b['p']; P = g(p) if p in s.R and n != 'wrist' else (np.eye(3), np.zeros(3)); r = P[0] @ R[n]; h = b['h']; M[n] = (r, P[0] @ h + P[1] - r @ h); return M[n]
        for n in s.R: g(n)
        return M
    def qad(s, idx=None, R=None): # terilash
        M = s.mat(R); V = s.V if idx is None else s.V[idx]; W = s.W if idx is None else s.W[idx]; o = np.zeros_like(V); t = np.zeros(len(V))
        for n, (r, q) in M.items():
            w = W[:, s.ix[n]]; k = w > 0
            if k.any(): o[k] += w[k, None] * (V[k] @ r.T + q); t += w
        k = 1 - t; return o + V * np.clip(k, 0, 1)[:, None]
    def silindr(s, c, dr): s.c = np.asarray(c, float); s.dr = nz(np.asarray(dr, float))
    def masofa(s, P): v = P - s.c; v = v - (v @ s.dr)[:, None] * s.dr; return np.linalg.norm(v, axis=1) - s.rho
def siq(K, abd=(0, 0, 0, 0), mc=(0, 0, 4, 8), tab=((44, 60, 34), (52, 66, 36), (54, 66, 36), (52, 58, 34)), lam=6, ez=-.0008, tw=np.array([.04, .35, 1.])): # uchala bo'g'in ham gardishga tegadigan, lekin tabiiy bukilish
    K.bur = {}
    for i, f in enumerate((2, 3, 4, 5)):
        K.R['metacarpal%d' % (i + 1)] = aylan(K.ax['finger%d-1' % f], np.radians(mc[i])); ab = aylan([0, 0, 1], np.radians(abd[i])); n = ['finger%d-%d' % (f, k) for k in (1, 2, 3)]; ids = [np.where(K.W[:, K.ix[q]] > .6)[0] for q in n]; tb = np.array(tab[i], float)
        def qoy(T):
            for k in range(3): K.R[n[k]] = aylan(K.ax[n[k]], np.radians(T[k])) @ (ab if k == 0 else np.eye(3))
        def nar(T):
            qoy(T); m = np.array([np.partition(K.masofa(K.qad(q)), 4)[:5].mean() for q in ids]) * 1000; e = m + ez * 1000; c = (np.where(e < 0, 3, tw) * e * e).sum() + lam * (((T - tb) / 25) ** 2).sum(); lo = np.minimum(T - [0, 0, 0], 0); hi = np.maximum(T - [95, 110, 72], 0); return c + (lo ** 2).sum() + (hi ** 2).sum()
        best = min((minimize(nar, x0, method='Nelder-Mead', options=dict(xatol=.3, fatol=.01, maxiter=300)) for x0 in (tb, tb + [10, -15, 10], tb + [-10, 15, 0])), key=lambda r: r.fun); qoy(best.x); m = [K.masofa(K.qad(q)).min() * 1000 for q in ids]; K.bur[f] = (best.x.round(0).tolist(), np.round(m, 1).tolist(), round(best.fun, 2))
def bosh(K, x): # bosh barmoq: [bukish, ochish, buralish, MCP, IP]
    h = [K.bn['finger1-%d' % k]['h'] for k in (1, 2, 3)] + [K.bn['finger1-3']['t']]; v = nz(h[1] - h[0]); q = nz(np.cross(v, [0, 0, 1.])); e = np.cross(q, v)
    K.R['finger1-1'] = aylan(v, x[2]) @ aylan(e, x[1]) @ aylan(q, x[0]); ax = K.bax; K.R['finger1-2'] = aylan(ax, x[3]); K.R['finger1-3'] = aylan(ax, x[4])
