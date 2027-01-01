# tayyor lod_<mashina>.npz dagi LOD1/LOD2 normallarini qayta hisoblash (soyani ham yangi nuqtalarga ko'chiradi): python uzoq_hamma.py mashina ...
import sys; from sinf import D; from mz import *; from uzoqn import qayta; from scipy.spatial import cKDTree
for car in sys.argv[1:]:
    d = dict(np.load(D + f'lod_{car}.npz')); o = []
    for l in (1, 2):
        for g, k in ((0, 'l'), (1, 'o'), (3, 'q')):
            if f'{k}{l}_V' not in d or f'g{g}_V' not in d: continue
            L = tuple(d[f'{k}{l}_{a}'] for a in 'VNCI'); S = tuple(d[f'g{g}_{a}'] for a in 'VNCI'); q, u = qayta(L, S); t = cKDTree(np.concatenate([S[0], S[1] * .02], 1)); A = d[f'g{g}_A'][t.query(np.concatenate([q[0], q[1] * .02], 1))[1]]
            for a, x in zip('VNCIA', (*q, A)): d[f'{k}{l}_{a}'] = x
            o.append(f'{k}{l} {len(L[0])}->{len(q[0])} ({u:.2f})')
    np.savez(D + f'lod_{car}.npz', **d); print(car, ' '.join(o), flush=True)
