# gardish.py: har rulning gardish markaz chizig'i: burchak bo'yicha r (o'qdan), x (o'q bo'ylab), rho (yarim qalinlik) -> gardish.json. Burchak 0 - 3 soat, musbat tepaga
import sys; sys.path.insert(0, 'tools/qol'); from rul2 import *
TH = np.arange(-60, 101, 5)
def kes(P, T, th): # o'qdan o'tuvchi yarim tekislik: [x, r]
    c, s = np.cos(th), np.sin(th); r = P[:, 2] * c + P[:, 1] * s; q = -P[:, 2] * s + P[:, 1] * c; Q = np.stack([P[:, 0], q, r], 1); k = kesim(Q, T, 0.); return k[(k[:, :, 1] > .03).all(1)] if len(k) else k
if __name__ == '__main__':
    O = {}
    for c in CARS:
        A, M = unpack(f'game/data/{c}.png'); P, w, T = och(A, M, 'sw'); o = []
        for t in TH:
            k = kes(P, T, np.radians(t))
            if not len(k): o.append([0, 0, 0]); continue
            k = k.copy(); k[:, :, 1] *= -1; L = halqa(k); z0 = L[:, 1].min(); e = np.ptp(L, axis=0); N = L if e.max() < .052 else L[L[:, 1] < z0 + .017]; x, z, h = doira(N); o.append([-z, x, h] if len(N) > 5 and .010 < h < .03 else [0, 0, 0])
        o = np.array(o); O[c] = o; print(c.ljust(8), ' '.join('%d' % t for t in TH[::2])); print('   r  ', ' '.join('%4.0f' % (v * 1000) for v in o[::2, 0])); print('   x  ', ' '.join('%4.0f' % (v * 1000) for v in o[::2, 1])); print('   rho', ' '.join('%4.1f' % (v * 1000) for v in o[::2, 2]))
    json.dump({k: v.tolist() for k, v in O.items()}, open(S + '/work/qol/gardish.json', 'w'))
