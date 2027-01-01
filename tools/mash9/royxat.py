# ex_<mashina>.npz tarkibi: materiallar (raqam, nom, uchburchak, rang, tekstura) va obyektlar. python royxat.py <papka> <mashina ...>
import sys, json, numpy as np
D = sys.argv[1]
for car in sys.argv[2:]:
    d = np.load(f'{D}/ex_{car}.npz'); J = json.load(open(f'{D}/mt_{car}.json')); P, M, O, mats, objs = d['P'], d['M'], d['O'], d['mats'], d['objs']; c = P.mean(1); print(f'==== {car} {len(P)}')
    for i, m in enumerate(mats):
        k = M == i; j = J.get(str(m), {})
        if k.any(): a, b = P[k].reshape(-1, 3).min(0), P[k].reshape(-1, 3).max(0); print(f'M{i:<3d}{str(m)[:44]:44s} {k.sum():7d} {len(set(O[k])):3d}ob', j.get('rang'), 'm', j.get('metal'), 'g', j.get('gadir'), 'a', j.get('alfa'), [t[0][:46] for t in j.get('tx', [])][:3])
    if '-o' in sys.argv or len(objs) < 75:
        for i, n in enumerate(objs): k = O == i; a, b = P[k].reshape(-1, 3).min(0), P[k].reshape(-1, 3).max(0); print(f'  O{i:<3d}{str(n)[:44]:44s} {k.sum():7d}', a.round(3), b.round(3), 'M', sorted(set(M[k].tolist()))[:9])
