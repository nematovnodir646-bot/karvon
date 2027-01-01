# tasnif tekshiruvi: sinf ranglari bilan rasm va ro'yxat. python tkor.py <mashina> <chiqish.jpg> [ko'rinish...] [--g 0,1,2,4] [--sinf GB,MB]
import sys; sys.path.insert(0, 'tools/mash9'); import time; from sinf9 import *; from mkor import V9; from PIL import Image, ImageDraw
a = sys.argv[1:]; car, out = a[:2]; G = [int(x) for x in a[a.index('--g') + 1].split(',')] if '--g' in a else [0, 2, 3, 4, 5]; sf = a[a.index('--sinf') + 1].split(',') if '--sinf' in a else None; t0 = time.time(); s = norm9(car); c = TASNIF9[car](s); pal = palet(); pal[K['LE']] = (.20, .17, .16); pal[K['S1']] = (.8, .05, .05); pal[K['EO']] = (.95, .6, .05); pal[K['LA']] = (.55, .32, .16); k = np.isin(c.g, G) & (c.c >= 0) & (c.c != 99)
if sf: k &= np.isin(c.c, [K[x] for x in sf])
n = np.bincount(c.c[c.c >= 0], minlength=100); print(car, len(s.P), {NOM.get(i, i): int(n[i]) for i in np.flatnonzero(n)}, 'guruh', np.bincount(c.g, minlength=10).tolist(), round(time.time() - t0, 1), 's')
q = s.sel(k); C = c.c[k]; T = c.t[k]; cc = pal[C].copy()
if T.any(): cc[T] = np.clip(urang(car, q, T)[T] ** 2.0, 0, 1)
R = Ray(np.ascontiguousarray(q.P, 'f4')); vs = [V9[x] for x in a[2:] if x in V9]
for x in a[2:]:
    if x.startswith('@'): w = [float(y) for y in x[1:].split(',')]; vs.append((w[:3], w[3:6], w[6]))
ims = []; W, H = 900, 560
for e, t, f in vs:
    i, _, _, _ = R.hit(*cams(e, t, f, W // 3, H // 3)); m = np.bincount(C[i[i >= 0]], minlength=64); im = Image.fromarray(shade(q, cc, e, t, f, W, H, R=R, ssaa=2)); d = ImageDraw.Draw(im); y = 4
    for j in np.argsort(-m):
        if m[j] < 1: break
        d.rectangle((4, y, 16, y + 10), fill=tuple(int(np.clip(x, 0, 1) ** (1 / 1.6) * 255) for x in pal[j]), outline=(255, 255, 255)); d.text((20, y - 1), f'{NOM[j]} {m[j]}', fill=(0, 0, 0)); y += 13
    ims.append(np.asarray(im))
k_ = 2 if len(ims) > 1 else 1; ims += [np.zeros_like(ims[0])] * (-len(ims) % k_); Image.fromarray(np.concatenate([np.concatenate(ims[i:i + k_], 1) for i in range(0, len(ims), k_)], 0)).save(out, quality=88)
