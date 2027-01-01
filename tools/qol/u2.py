import sys; sys.path.insert(0, 'tools/qol')
from ushla import *; from korik import *; from PIL import Image
def silq(c, d, R, L=.09, n=48): # ko'rsatish uchun silindr
    x = nz(np.cross(d, [0, 0, 1.])); y = np.cross(d, x); t = np.linspace(0, 2 * np.pi, n + 1); P = []; N = []
    for i in range(n):
        q = lambda k: x * np.cos(t[k]) + y * np.sin(t[k]); A, B = q(i), q(i + 1); a0, a1, b0, b1 = c + A * R - d * L, c + A * R + d * L, c + B * R - d * L, c + B * R + d * L; P += [[a0, a1, b0], [b0, a1, b1]]; N += [[A, A, B], [B, A, B]]
    return np.array(P), np.array(N)
if __name__ == '__main__':
    tau, ca = float(sys.argv[1]), float(sys.argv[2]); K = Kaft(); d = nz([np.sin(np.radians(tau)), np.cos(np.radians(tau)), 0]); pal = np.where(K.W[:, [K.ix['metacarpal%d' % i] for i in range(1, 5)]].sum(1) > .8)[0]
    lo, hi = -.09, -.02
    for _ in range(40):
        m = (lo + hi) / 2; K.silindr([ca, 0, m], d); q = np.partition(K.masofa(K.V[pal]), 8)[:9].mean()
        if q < -float(sys.argv[3]) * .001: hi = m
        else: lo = m
    print('silindr n', round(m * 1000, 1)); siq(K, abd=(-2, 0, 2, 5)); print(K.bur)
    K.bax = nz(np.cross(K.bn['finger1-2']['t'] - K.bn['finger1-2']['h'], K.bn['finger1-3']['t'] - K.bn['finger1-3']['h'])); print('bosh barmoq o\'qi', K.bax.round(3))
    f = K.d['B']; f = f[(K.wh[f] > .02).all(1)]; V = K.qad(); N = normal(V, f); T = uch(f); c = np.tile([.8, .52, .42], (len(T), 1)); a, b = silq(K.c, K.dr, K.rho); P = np.concatenate([V[T], a]); N = np.concatenate([N[T], b]); C = np.concatenate([c, np.tile([.06, .06, .07], (len(a), 1))]); im = []
    for e in ((.1, .05, .42), (.1, -.05, -.42), (.12, .40, .0), (.42, .1, .1)): im.append(rasm(P, N, C, e, (.10, 0, -.02), 34, 560, 460, up=(0, 1, 0) if abs(e[1]) < .3 else (0, 0, 1)))
    Image.fromarray(np.concatenate([np.concatenate(im[:2], 1), np.concatenate(im[2:], 1)])).save(S + '/shots/qol2.jpg', quality=90)
