# gavda.py: MakeHuman (CC0) odam to'ridan chap qo'l: o'yin o'qlarida (x oldinga, y tepaga, z o'ngga), metrda; suyaklar va vaznlar
import numpy as np, json, os
S = 'ish'; MH = S + '/work/qol/mh/'
def obj(fn):
    V, G, T, FT, g = [], {}, [], {}, None
    for l in open(fn, encoding='utf8', errors='replace'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): g = l.split()[1]; G.setdefault(g, []); FT.setdefault(g, [])
        elif l.startswith('f '):
            q = [a.split('/') for a in l.split()[1:]]; G[g].append([int(a[0]) - 1 for a in q]); FT[g].append([int(a[1]) - 1 if len(a) > 1 and a[1] else -1 for a in q])
    return np.array(V), G, np.array(T), FT
def nishon(V, fn, w): # morf nishoni
    for l in open(fn, encoding='utf8', errors='replace'):
        if l[0] == '#' or not l.strip(): continue
        a = l.split(); V[int(a[0])] += w * np.array([float(a[1]), float(a[2]), float(a[3])])
def yukla(boy=1.79):
    V, G, T, FT = obj(MH + 'makehumancommunity_makehuman_master_makehuman_data_3dobjs_base.obj')
    for f, w in (('caucasian-male-young', .55), ('asian-male-young', .45), ('universal-male-young-averagemuscle-averageweight', .6), ('universal-male-young-maxmuscle-averageweight', .4)): nishon(V, MH + 't/' + f + '.target', w)
    B = np.array([f if len(f) == 4 else f + [f[-1]] for f in G['body']]); BT = np.array([f if len(f) == 4 else f + [f[-1]] for f in FT['body']])
    u = np.unique(B); h = np.ptp(V[u, 1]); k = boy / h; V = V * k; V[:, 1] -= V[u, 1].min(); V = np.stack([V[:, 2], V[:, 1], -V[:, 0]], 1) # o'yin o'qlari: chap qo'l manfiy z da
    sk = json.load(open(MH + 't/default.mhskel')); W = json.load(open(MH + 't/default_weights.mhw'))['weights']; J = {n: V[np.array(i)].mean(0) for n, i in sk['joints'].items()}
    bones = {n: dict(h=J[b['head']], t=J[b['tail']], p=b['parent']) for n, b in sk['bones'].items()}
    return dict(V=V, B=B, BT=BT, T=T, bones=bones, W=W, G=G)
if __name__ == '__main__':
    d = yukla(); b = d['bones']; f = lambda n: b[n + '.L']; L = lambda n: np.linalg.norm(f(n)['t'] - f(n)['h'])
    print('yelka-tirsak', np.linalg.norm(f('lowerarm01')['h'] - f('upperarm01')['h']), 'tirsak-bilak', np.linalg.norm(f('wrist')['h'] - f('lowerarm01')['h']), 'bilak-o\'rta barmoq bo\'g\'imi', np.linalg.norm(f('finger3-1')['h'] - f('wrist')['h']))
    for i in range(1, 6): print(i, [round(L('finger%d-%d' % (i, k)) * 1000, 1) for k in (1, 2, 3)])
    for n in ('clavicle', 'shoulder01', 'upperarm01', 'upperarm02', 'lowerarm01', 'lowerarm02', 'wrist', 'metacarpal1'): print(n, f(n)['h'].round(3), f(n)['t'].round(3), f(n)['p'])
    e = b['eye.L']['h'] if 'eye.L' in b else None; print('ko\'z', e, 'bosh', b['head']['h'], b['head']['t'], [k for k in b if 'neck' in k or 'spine' in k])
