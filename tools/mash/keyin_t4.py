# TYPE 4: g'ildirak markazidagi belgi asl faylda faqat chap tomonda va alohida qism edi, shu sababli kuzov to'riga tushib qolgan.
# qadoq.py dan keyin ishga tushiriladi: belgi b0/b1 dan olinib, g'ildirak to'riga (r00, r10) qo'shiladi, 4 ta g'ildirakda ham bo'ladi va birga aylanadi.
import sys, os, numpy as np; sys.path.insert(0, 'tools'); sys.path.insert(0, 'tools/mash'); from pack import pack, unpack; from mz import oct16
SH, OF = 8e-5, -2.6; p = 'game/data/t4.png'; A, M = unpack(p); E = {}
def och(k): z = A[k + '_i'].astype('i8'); d = np.cumsum(np.where(z & 1, -((z + 1) >> 1), z >> 1)); return A[k + '_p'].reshape(3, -1).T, A[k + '_n'].reshape(2, -1).T, A[k + '_w'], d.reshape(-1, 3)
def yop(k, P, N, W, I):
    dl = np.diff(I.ravel(), prepend=0); z = np.where(dl >= 0, dl * 2, -dl * 2 - 1); A[k + '_p'] = P.astype(np.uint16).T.ravel(); A[k + '_n'] = N.astype(np.int16).T.ravel(); A[k + '_w'] = W.astype(np.uint16); A[k + '_i'] = z.astype(np.uint16 if z.max() < 65536 else np.uint32); M[k]['v'] = len(P); M[k]['t'] = len(I)
def dek(o): x, y = o[:, 0] / 32767, o[:, 1] / 32767; z = 1 - np.abs(x) - np.abs(y); b = z < 0; x, y = np.where(b, (1 - np.abs(y)) * np.where(x >= 0, 1, -1), x), np.where(b, (1 - np.abs(x)) * np.where(y >= 0, 1, -1), y); n = np.stack([x, y, z], 1); return n / np.linalg.norm(n, axis=1, keepdims=True)
def ajrat(P, N, W, I, k): J = I[k]; u, inv = np.unique(J, return_inverse=True); return P[u], N[u], W[u], inv.reshape(-1, 3)
for g in ('b0', 'b1', 'b2'):
    P, N, W, I = och(g); T = (P[I] * SH + OF).mean(1); c = W[I[:, 0]] & 63; bel = np.isin(c, (7, 37)) & (np.abs(np.abs(T[:, 0]) - 1.355) < .06) & (np.abs(T[:, 1] - .365) < .06) & (np.abs(T[:, 2]) > .8)
    if not bel.any(): print(g, 'belgi yo‘q'); continue
    if g == 'b0': k = bel & (T[:, 0] > 0); E = ajrat(P, N, W, I, k)
    ko = np.sort(np.unique(I[~bel])); inv = np.full(len(P), -1); inv[ko] = np.arange(len(ko)); yop(g, P[ko], N[ko], W[ko], inv[I[~bel]]); print(g, 'dan', int(bel.sum()), 'uchburchak,', len(P) - len(ko), 'nuqta olindi')
if E:
    V = E[0] * SH + OF; n = dek(E[1].astype('f8')); c = (V.min(0) + V.max(0)) / 2; q = (V - c) * [-1, 1, -1] * .88; n = n * [-1, 1, -1] # o'ng tomonga: y atrofida 180 gradus
    for k in ('r00', 'r10'):
        P, N, W, I = och(k); R = P * SH + OF; z = R[(np.hypot(R[:, 0], R[:, 1]) < .031) & ((W & 63) == 8)][:, 2].max(); w = q.copy(); w[:, 2] += z - q[:, 2].min() - .0006; m = len(P)
        yop(k, np.concatenate([P, np.round((w - OF) / SH)]), np.concatenate([N, oct16(n)]), np.concatenate([W, E[2]]), np.concatenate([I, E[3] + m])); print(k, 'ga', len(E[3]), 'uchburchak qo‘shildi, z %.4f..%.4f, r %.4f' % (w[:, 2].min(), w[:, 2].max(), np.hypot(w[:, 0], w[:, 1]).max()))
    pack(p + '.t', A, M); B, M2 = unpack(p + '.t'); assert M2 == M and all((B[k] == A[k]).all() and B[k].dtype == A[k].dtype for k in A); O, _ = unpack(p); print('o‘zgargan massivlar', [k for k in O if O[k].shape != B[k].shape or not (O[k] == B[k]).all()], os.path.getsize(p), '->', os.path.getsize(p + '.t')); '--sinov' in sys.argv or os.replace(p + '.t', p)
