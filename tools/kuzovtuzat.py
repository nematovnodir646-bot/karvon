# Tayyor mashina faylidagi (data/<m>.png) kuzov kamchiliklarini tuzatish: soddalashtirishda tushib qolgan uchburchaklar o'rnidagi teshiklar yopiladi
# (nishon ostidan salon ko'rinib qolishi). python3 kuzovtuzat.py KIRISH.png CHIQISH.png
import sys, numpy as np, pack
from collections import defaultdict
from embreex.mesh_construction import TriangleMesh
from embreex import rtcore_scene as rs
PA, PB, MAX = 0, 1, 9
def octd(n): a = n.reshape(2, -1).T / 32767.; z = 1 - abs(a).sum(1); t = np.maximum(-z, 0); v = np.c_[a - np.where(a >= 0, 1, -1) * t[:, None], z]; return v / np.linalg.norm(v, axis=1)[:, None]
def octe(v): v = v / abs(v).sum(1)[:, None]; a = v[:, :2].copy(); q = v[:, 2] < 0; a[q] = ((1 - abs(v[:, 1::-1])) * np.where(v[:, :2] >= 0, 1, -1))[q]; return np.round(a * 32767).astype('i2')
def och(A, m, k): g = m.get('gr') or [8e-5, -2.6]; z = A[k + '_i'].astype('i8'); return A[k + '_p'].reshape(3, -1).T * g[0] + g[1], np.cumsum(np.where(z & 1, -((z + 1) >> 1), z >> 1)).reshape(-1, 3), octd(A[k + '_n']), A[k + '_w'].copy()
def yop(A, m, k, P, I, N, w): # qayta yozish
    g = m.get('gr') or [8e-5, -2.6]; A[k + '_p'] = np.round((P - g[1]) / g[0]).astype('u2').T.ravel(); A[k + '_n'] = octe(N).T.ravel(); A[k + '_w'] = w.astype('u2'); d = np.diff(I.ravel(), prepend=0); z = np.where(d < 0, -2 * d - 1, 2 * d); A[k + '_i'] = z.astype('u4' if z.max() > 65535 else 'u2'); m[k]['v'] = len(P); m[k]['t'] = len(I)
def teshik(P, I, N, w, katta=25e-4):
    M = w & 63; u = np.unique(np.round(P / 1e-3).astype(int), axis=0, return_inverse=True)[1].ravel(); J = u[I]; E = defaultdict(int); nx = defaultdict(list); vs = defaultdict(list)
    for i, t in enumerate(u): vs[t].append(i)
    for a, b, c in J[(J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 0] != J[:, 2])]:
        for e in ((a, b), (b, c), (c, a)): E[e] += 1
    for (a, b), n in E.items():
        for _ in range(n - E.get((b, a), 0)): nx[b].append(a)
    sc = rs.EmbreeScene(); TriangleMesh(sc, P[I].astype('f4')); kor = set(); Y = []
    for s in list(nx):
        for q in nx[s]:
            L = [s, q]
            while L[-1] != s and len(L) <= MAX:
                n = [z for z in nx.get(L[-1], []) if z == s or z not in L]
                if not n: break
                L.append(min(n, key=lambda z: np.linalg.norm(P[vs[z][0]] - P[vs[s][0]])))
            if L[-1] != s or not 4 <= len(L) <= MAX or frozenset(L) in kor: continue
            L = L[:-1]; kor.add(frozenset(L)); Q = P[[vs[i][0] for i in L]]; c = Q.mean(0); nn = sum(np.cross(Q[i] - c, Q[(i + 1) % len(Q)] - c) for i in range(len(Q))) / 2; ar = np.linalg.norm(nn)
            if not 3e-5 < ar < katta: continue
            nn /= ar; V = None
            for t in (PA, PB):
                r = [[v for v in vs[i] if M[v] == t] for i in L]
                if all(r): V = [max(x, key=lambda v: N[v] @ nn) for x in r]; break
            if V is None or min(N[v] @ nn for v in V) < .45 or np.mean([N[v] @ nn for v in V]) < .7 or abs((Q - c) @ nn).max() > .012: continue # rostakam tuynukning labida normallar ichkariga qayrilgan bo'ladi
            d = sc.run(np.array([c - nn * 1e-3], 'f4'), np.array([-nn], 'f4'), query='DISTANCE')[0]
            if d < .011 or sc.run(np.array([c - nn * 2e-4], 'f4'), np.array([nn], 'f4'), query='DISTANCE')[0] < .0004: continue
            o = min(range(len(V)), key=lambda j: max(np.linalg.norm(Q[j] - q) for q in Q)); V = V[o:] + V[:o]; Y += [(V[0], V[i], V[i + 1]) for i in range(1, len(V) - 1)]; yield np.array(Y[-(len(V) - 2):]), c, ar
def tuzat(A, m, yoz=print):
    jami = 0
    for k in ('b0', 'b1', 'b2'):
        P, I, N, w = och(A, m, k); R = list(teshik(P, I, N, w))
        if not R: continue
        # yangi uchburchaklar saqlangan tartibga (fazoviy) yaqin turishi uchun oxiriga qo'shiladi
        yop(A, m, k, P, np.vstack([I] + [r[0] for r in R]), N, w); jami += len(R); yoz(k, len(R), 'ta teshik', *(f'({c[0]:.2f},{c[1]:.2f},{c[2]:.2f}) {ar * 1e4:.1f}sm2' for _, c, ar in R[:60]))
    return jami
if __name__ == '__main__':
    A, m = pack.unpack(sys.argv[1])
    if tuzat(A, m): pack.pack(sys.argv[2], A, m)
