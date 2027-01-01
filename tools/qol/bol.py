# bol.py: Catmull-Clark bo'lish (yuz bo'yicha uv bilan) va yordamchilar
import numpy as np
def cc(V, F, UV, X=None): # V (n,3), F (m,4), UV (m,4,2), X (n,k) - qo'shimcha nuqta qiymatlari (chiziqli)
    n, m = len(V), len(F); E = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); Es = np.sort(E, 1); u, inv = np.unique(Es, axis=0, return_inverse=True); inv = inv.ravel().reshape(4, m).T; ne = len(u); fp = V[F].mean(1); cnt = np.bincount(inv.ravel(), minlength=ne); efs = np.zeros((ne, 3))
    for i in range(4): np.add.at(efs, inv[:, i], fp)
    mid = V[u].mean(1); inn = cnt == 2; ep = np.where(inn[:, None], (mid * 2 + efs / np.maximum(cnt, 1)[:, None] * 2) / 4, mid)
    val = np.zeros(n); Q = np.zeros((n, 3)); 
    for i in range(4): np.add.at(Q, F[:, i], fp); np.add.at(val, F[:, i], 1)
    Rm = np.zeros((n, 3)); ve = np.zeros(n)
    for i in range(2): np.add.at(Rm, u[:, i], mid); np.add.at(ve, u[:, i], 1)
    bd = np.zeros(n, bool); bd[u[~inn].ravel()] = True; k = np.maximum(ve, 1)[:, None]; vp = (Q / np.maximum(val, 1)[:, None] + 2 * Rm / k + (k - 3) * V) / k; Bs = np.zeros((n, 3)); nb = np.zeros(n)
    for i in range(2): np.add.at(Bs, u[~inn][:, i], V[u[~inn][:, 1 - i]]); np.add.at(nb, u[~inn][:, i], 1)
    vb = V * .75 + Bs / np.maximum(nb, 1)[:, None] * .25; vb = np.where((nb == 2)[:, None], vb, V); vp = np.where(bd[:, None], vb, vp); vp = np.where((val == 0)[:, None], V, vp)
    N = np.concatenate([vp, ep, fp]); e = inv + n; c = np.arange(m) + n + ne; NF = np.concatenate([np.stack([F[:, i], e[:, i], c, e[:, (i + 3) % 4]], 1) for i in range(4)]); um = UV.mean(1); mU = [(UV[:, i] + UV[:, (i + 1) % 4]) / 2 for i in range(4)]; NU = np.concatenate([np.stack([UV[:, i], mU[i], um, mU[(i + 3) % 4]], 1) for i in range(4)])
    if X is None: return N, NF, NU
    return N, NF, NU, np.concatenate([X, X[u].mean(1), X[F].mean(1)])
