# asl teksturasi bilan chizish: python ktx.py <mashina> <chiqish.jpg> [ko'rinish...] [--yoq 1,2]
import sys; sys.path.insert(0, 'tools/mash9'); from korik9 import *; from sinf9 import *; from mkor import V9
a = sys.argv[1:]; car, out = a[:2]; yo = [int(x) for x in a[a.index('--yoq') + 1].split(',')] if '--yoq' in a else []; fo = [int(x) for x in a[a.index('--obj') + 1].split(',')] if '--obj' in a else None
s = xom9(car); k = ~np.isin(s.M, yo); k &= np.isin(s.O, fo) if fo else True; s = s.sel(k); tx = Tx(car, s.mats); R = Ray(np.ascontiguousarray(s.P, 'f4')); vs = [V9[x] for x in a[2:] if x in V9]
for x in a[2:]:
    if x.startswith('@'): q = [float(y) for y in x[1:].split(',')]; vs.append((q[:3], q[3:6], q[6]))
im = [chiz(s, tx, e, t, f, 900, 560, R=R) for e, t, f in vs]; k = 2 if len(im) > 1 else 1; im += [np.zeros_like(im[0])] * (-len(im) % k); Image.fromarray(np.concatenate([np.concatenate(im[i:i + k], 1) for i in range(0, len(im), k)], 0)).save(out, quality=88)
