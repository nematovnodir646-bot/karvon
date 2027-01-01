# og'ir modellarni bir marta o'lchamga keltirib, sezilmas darajada (0,05 mm) yengillashtirib saqlash: nm_<mashina>.npz
import sys, time; from sinf8 import *; from mz import *
def yengil8(s, e=5e-5, mn=1500):
    key = s.M.astype(np.int64) * 100000 + s.O; o = np.argsort(key, kind='stable'); cut = np.flatnonzero(np.diff(key[o])) + 1; P, N, M, O = [], [], [], []
    for q in np.split(o, cut):
        p, n = s.P[q], s.N[q]
        if len(q) > mn: V, NN, _, I = simp(*weld(p, n, np.zeros(len(q), int)), e, wn=.03, opt=LOCK); p, n = V[I], NN[I]
        P.append(p); N.append(n); M.append(np.full(len(p), s.M[q[0]])); O.append(np.full(len(p), s.O[q[0]]))
    return Soup(np.concatenate(P), np.concatenate(N), None, np.concatenate(M), np.concatenate(O), s.mats, s.objs)
if __name__ == '__main__':
    for car in sys.argv[1:]:
        t = time.time(); s = norm8(car, kesh=False); s.UV = np.zeros((len(s.P), 0)) if car in ('maybach', 'cobalt') else s.UV; n0 = len(s.P); s = yengil8(s); np.savez(D + f'nm_{car}.npz', P=s.P, N=s.N, M=s.M, O=s.O, mats=np.array(s.mats), objs=np.array(s.objs)); print(car, n0, '->', len(s.P), round(time.time() - t, 1), 's')
