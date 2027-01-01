# turish.py: rulni ushlagan chap kaftning tayyor holati: silliqlangan nuqtalar (kaft o'qlarida), to'r, teginish
import sys; sys.path.insert(0, 'tools/qol')
from ushla import *; from korik import *
import scipy.sparse as sp
TAU, CA = np.radians(30), .078
def bosh_yech(K, ez=.0009):
    K.bax = nz(np.cross(K.bn['finger1-2']['t'] - K.bn['finger1-2']['h'], K.bn['finger1-3']['t'] - K.bn['finger1-3']['h'])); ids = [np.where(K.W[:, K.ix['finger1-%d' % k]] > .6)[0] for k in (1, 2, 3)]
    def nar(x):
        bosh(K, x); m = np.array([np.partition(K.masofa(K.qad(q)), 4)[:5].mean() for q in ids]) * 1000 - ez * 1000; c = (np.where(m < 0, 3, [0, .15, 1.]) * m * m).sum(); r = np.array(x) / np.radians([16, 16, 14, 18, 22]); return c + 2.0 * (r ** 2).sum()
    b = min((minimize(nar, x0, method='Nelder-Mead', options=dict(xatol=.002, fatol=.005, maxiter=900)) for x0 in ([0, 0, 0, 0, 0], [.1, .1, 0, .2, .2], [-.1, -.1, 0, .1, .3])), key=lambda r: r.fun); bosh(K, b.x); m = [round(float(K.masofa(K.qad(q)).min() * 1000), 1) for q in ids]; return np.degrees(b.x).round(0).tolist(), m, round(b.fun, 2)
def qoshni(F, n): # qo'shnilik (o'rtacha) matritsasi
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); e = e[e[:, 0] != e[:, 1]]; A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel(); return sp.diags(1 / np.maximum(d, 1)) @ A
def moy(K, P0, P1, F, it=8, lam=.5): # "delta mush": terilash burmalarini yo'qotib, tafsilotni saqlaydi
    n = len(P0); A = qoshni(F, n)
    def sil(P):
        for _ in range(it): P = P + lam * (A @ P - P)
        return P
    def ramka(P): # nuqtaning mahalliy o'qlari
        N = normal(P, F); i = np.full(n, -1); i[F.ravel()] = np.roll(F, -1, 1).ravel(); t = P[i] - P; t -= N * (t * N).sum(1, keepdims=True); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12; return np.stack([t, np.cross(N, t), N], 1)
    a, b = sil(P0), sil(P1); d = np.einsum('nij,nj->ni', ramka(a), P0 - a); return b + np.einsum('nij,ni->nj', ramka(b), d)
def tayyor(rho=.0178, log=True, sq=2.2):
    K = Kaft(rho); d = nz([np.sin(TAU), np.cos(TAU), 0]); pal = np.where(K.W[:, [K.ix['metacarpal%d' % i] for i in range(1, 5)]].sum(1) > .8)[0]; lo, hi = -.09, -.02
    for _ in range(40):
        m = (lo + hi) / 2; K.silindr([CA, 0, m], d); q = np.partition(K.masofa(K.V[pal]), 8)[:9].mean()
        if q < -sq * .001: hi = m
        else: lo = m
    siq(K, abd=(-2, 0, 2, 5)); t = bosh_yech(K)
    if log: print('rho', rho, 'n', round(m, 4), K.bur, 'bosh', t)
    f = K.d['B']; q = (K.W[:, :20].sum(1) + K.W[:, K.ix['lowerarm02']] + K.W[:, K.ix['lowerarm01']])[f] > .02; i = np.where(q.all(1))[0]; F = f[i]; u, r = np.unique(F, return_inverse=True); F = r.reshape(F.shape); P0 = K.V[u]; P1 = K.qad()[u]; P1 = moy(K, P0, P1, F); return dict(K=K, u=u, F=F, FT=K.d['BT'][i], P0=P0, P=P1, W=K.W[u], cn=m)
if __name__ == '__main__':
    from u2 import silq; from PIL import Image
    r = tayyor(); K = r['K']; V, f = r['P'], r['F']; k = r['W'][:, :20].sum(1) > .001; f = f[k[f].all(1)]; print('kirish (mm)', (K.masofa(V[np.unique(f)]).min() * 1000).round(2), 'nuqtalar', len(np.unique(f)))
    N = normal(V, f); T = uch(f); c = np.tile([.8, .52, .42], (len(T), 1)); a, b = silq(K.c, K.dr, K.rho, .11); P = np.concatenate([V[T], a]); N = np.concatenate([N[T], b]); C = np.concatenate([c, np.tile([.06, .06, .07], (len(a), 1))]); im = []
    for e in ((.1, .05, .40), (.1, -.05, -.40), (.10, .38, -.04), (.42, .1, .1), (-.12, .22, -.22), (.0, .30, .20)): im.append(rasm(P, N, C, e, (.09, 0, -.02), 34, 560, 460, up=(0, 1, 0) if abs(e[1]) < .2 else (0, 0, 1)))
    Image.fromarray(np.concatenate([np.concatenate(im[i:i + 3], 1) for i in (0, 3)])).save(S + '/shots/qol5.jpg', quality=90)
