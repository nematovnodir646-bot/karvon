# rul2.py: rul ushlanadigan joy: R (o'qdan masofa), x (o'q bo'ylab), rho (gardish yarim qalinligi) -> rul.json
import sys; sys.path.insert(0, 'tools/qol'); from rul import *
def halqa(S_): # eng chetki (z eng kichik) bog'langan halqa nuqtalari
    P = S_.reshape(-1, 2); k = np.round(P * 20000).astype(int); _, i = np.unique(k, axis=0, return_inverse=True); i = i.ravel().reshape(-1, 2); n = i.max() + 1; p = np.arange(n)
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for a, b in i: p[f(a)] = f(b)
    r = np.array([f(a) for a in i[:, 0]]); m = r[np.argmin(S_[:, :, 1].min(1))]; return S_[r == m].reshape(-1, 2)
def doira(P): A = np.c_[2 * P, np.ones(len(P))]; s = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]; return s[0], s[1], np.sqrt(s[2] + s[0] ** 2 + s[1] ** 2)
if __name__ == '__main__':
    O = {}
    for c in CARS:
        A, M = unpack(f'game/data/{c}.png'); P, w, T = och(A, M, 'sw'); r = []
        for y0 in (-.035, -.025, .025, .035):
            q = kesim(P, T, y0); q = q[(q[:, :, 1] < 0).all(1)]; L = halqa(q); z0 = L[:, 1].min(); e = np.ptp(L, axis=0); N = L if e.max() < .05 else L[L[:, 1] < z0 + .016]; x, z, h = doira(N); er = np.abs(np.hypot(N[:, 0] - x, N[:, 1] - z) - h).max(); r.append((y0, x, z, h, e[0], e[1], er))
        r = np.array(r) * 1000; print(c); print(r.round(1)); m = np.median(r, 0); O[c] = [round(float(np.median(np.hypot(r[:, 2], r[:, 0]))) / 1000, 4), round(float(m[1]) / 1000, 4), round(float(m[3]) / 1000, 4)]
    print(O); json.dump(O, open(S + '/work/qol/rul.json', 'w'))
