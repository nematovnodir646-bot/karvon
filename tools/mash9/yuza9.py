# salondagi tekis yuzalar: quti ichida haydovchiga qaragan (normali -x tomonda) uchburchaklar, tekislik bo'yicha to'planadi
import sys; sys.path.insert(0, 'tools/mash9'); from tekis9 import *
def top(car, quti, nmin=.8, yuz=2e-4, dy=0., M_=None):
    s = xom9(car); c = s.P.mean(1) + np.array([0, dy, 0]); (x0, x1), (y0, y1), (z0, z1) = quti; g = np.cross(s.P[:, 1] - s.P[:, 0], s.P[:, 2] - s.P[:, 0]).astype('f8'); a = np.linalg.norm(g, axis=1); g /= np.maximum(a, 1e-12)[:, None]; m = s.N.mean(1); g *= np.where((g * m).sum(1) < 0, -1, 1)[:, None]
    k = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1) & (c[:, 2] > z0) & (c[:, 2] < z1) & (g[:, 0] < -nmin); k &= np.isin(s.M, M_) if M_ else True; i = np.flatnonzero(k); d = np.round((g[i] * c[i]).sum(1) / .0025).astype(int); key = np.round(g[i] * 12).astype(int); u, inv = np.unique(np.column_stack([key, d]), axis=0, return_inverse=True); inv = inv.ravel(); A = np.bincount(inv, a[i] / 2)
    for j in np.argsort(-A)[:12]:
        if A[j] < yuz: break
        q = i[inv == j]; l = comps(s.P[q])
        for h in range(l.max() + 1):
            z = q[l == h]
            if a[z].sum() / 2 > yuz: tekis(s.P[z] + np.array([0, dy, 0]), f'{car} yuza {a[z].sum() / 2:.4f} M{s.M[z[0]]} O{s.O[z[0]]}')
if __name__ == '__main__':
    print('-- CLS'); top('cls', ((.55, .70), (.82, 1.0), (-.60, -.18))); top('cls', ((.50, .62), (.86, .97), (-.10, .12)), yuz=1e-3)
    print('-- Porsche'); top('rennsport', ((.40, .70), (.68, .90), (-.62, .24)), .7, 1.5e-3, M_=(14,))
    print('-- Han'); top('han', ((.56, .80), (.80, 1.05), (-.60, -.10)), .7, 1e-3); top('han', ((.44, .62), (.84, 1.06), (-.16, .19)), .6, 1e-2)
