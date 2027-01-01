# Daraxt/buta/tosh joylashuvi. usage: scatter.py WORK OUT
import sys, pickle, numpy as np
from PIL import Image
from pack import pack
WK, OUT = sys.argv[1:3]; h = np.load(WK + '/h2.npy').astype(np.float32); d2, d3 = np.load(WK + '/w2.npz'), np.load(WK + '/w3.npz'); best, river, lake, wl = d2['best'], d2['river'], d2['lake'], d2['wl']
lush, frs, fld, sand, salt, can, slope, dw = (d3[k].astype(np.float32) for k in ('lush', 'frs', 'fld', 'sand', 'salt', 'can', 'slope', 'dw')); P = pickle.load(open(WK + '/roads.pkl', 'rb')); R, SITES, MC, MA = P['R'], P['SITES'], P['MC'], P['MA']; r = np.random.default_rng(77)
NM = ['chinorA', 'chinorB', 'terakA', 'terakB', 'gulA', 'gulB', 'tol', 'qaragayA', 'qaragayB', 'archaA', 'archaB', 'saksovul', 'buta', 'yulgun', 'qamish', 'toshA', 'toshB', 'toshC']; T = {n: i for i, n in enumerate(NM)}
def S(a, x, z): return a[np.clip(((z + 4096) / 4).astype(int), 0, 2047), np.clip(((x + 4096) / 4).astype(int), 0, 2047)]
def noise(x, z, f, sd): g = np.random.default_rng(sd).random((64, 64)); u, v = x / f, z / f; i, j = np.floor(u).astype(int), np.floor(v).astype(int); u, v = u - i, v - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); q = lambda a, b: g[(j + b) % 64, (i + a) % 64]; return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v
print({k: v for k, v in SITES.items()} if isinstance(SITES, dict) else SITES)
ca, sa = np.cos(MA), np.sin(MA)
def excl(x, z):
    dx, dz = x - MC[0], z - MC[1]; u, v = dx * ca + dz * sa, -dx * sa + dz * ca; e = (abs(u) < 792) & (abs(v) < 552)
    for cx, cz, q in ((-2620, 330, 345), (-1060, 560, 165), (-1330, -1560, 150), (-40, 480, 175), (-2650, 2700, 95), (1817, -1100, 60)): e |= np.hypot(x - cx, z - cz) < q
    return e | ((abs(x + 552) < 60) & (z > -1130) & (z < -610))
out = []
def add(x, z, names, sc, tint=None, p=None):
    n = len(x); t = r.choice([T[a] for a in names], n, p=p); s = r.uniform(sc[0], sc[1], n); out.append(np.column_stack([x, z, t, s, r.uniform(0, 1, n), r.uniform(0, 1, n) if tint is None else tint]))
def grid(d, j=.95): n = int(8100 / d); i, k = np.meshgrid(np.arange(n), np.arange(n)); x = -4050 + (i + .5) * d + r.uniform(-.5, .5, i.shape) * d * j; z = -4050 + (k + .5) * d + r.uniform(-.5, .5, i.shape) * d * j; x, z = x.ravel(), z.ravel(); return x, z
def ok(x, z, md, wat=1.2): H = S(h, x, z); return (S(best, x, z) > md) & ~excl(x, z) & ~S(lake, x, z) & ~S(river, x, z) & (S(dw, x, z) > wat)
# o'rmon: qarag'ay
x, z = grid(6.4); H = S(h, x, z); f = S(frs, x, z); n = noise(x, z, 170, 1) * .6 + noise(x, z, 47, 2) * .4; band = np.clip((H - 105) / 45, 0, 1) * np.clip((345 - H) / 60, 0, 1); p = np.clip(f * 1.25, 0, 1) * band * np.clip((n - .36) / .2, 0, 1) * np.clip((1.15 - S(slope, x, z)) / .4, 0, 1); k = (r.random(len(x)) < p * .86) & ok(x, z, 4.5); add(x[k], z[k], ['qaragayA', 'qaragayB'], (.72, 1.18), p=[.6, .4]); print('qaragay', k.sum())
# archa
x, z = grid(13); H = S(h, x, z); n = noise(x, z, 120, 3); p = np.clip((H - 82) / 40, 0, 1) * np.clip((390 - H) / 60, 0, 1) * np.clip((n - .38) / .3, 0, 1) * (1 - S(sand, x, z)) * (1 - S(can, x, z)) * np.clip((1.0 - S(slope, x, z)) / .3, 0, 1) * np.clip(S(slope, x, z) / .10, .15, 1); k = (r.random(len(x)) < p * .34) & ok(x, z, 4); add(x[k], z[k], ['archaA', 'archaB'], (.7, 1.25)); print('archa', k.sum())
# yo'l bo'yi qatorlari
def road(name, off, step, names, sc, prob, cond, sides=(1, -1), jit=.5, p=None, nz=None):
    m = 0
    for q in R:
        if not q['name'].startswith(name) or (name in ('cE', 'cN') and len(q['name']) != 3): continue
        X = np.asarray(q['q']); Y = np.asarray(q['y']); D = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; t = np.arange(step * .5, D[-1], step)
        for sd in sides:
            tt = t + (step * .5 if sd < 0 else 0) + r.uniform(-jit, jit, len(t)); x = np.interp(tt, D, X[:, 0]); z = np.interp(tt, D, X[:, 1]); y = np.interp(tt, D, Y); x1 = np.interp(tt + 1, D, X[:, 0]); z1 = np.interp(tt + 1, D, X[:, 1]); L = np.hypot(x1 - x, z1 - z) + 1e-6; nx, nn = -(z1 - z) / L, (x1 - x) / L; o = (np.interp(tt, D, np.broadcast_to(np.asarray(q['hw'], float), len(X))) + off) * sd + r.uniform(-.25, .25, len(t)); xx, zz = x + nx * o, z + nn * o
            k = (S(best, xx, zz) > off - 1.9) & (abs(S(h, xx, zz) - y) < 1.8) & ~S(lake, xx, zz) & ~S(river, xx, zz) & cond(xx, zz) & (L > .5) & (r.random(len(xx)) < prob); 
            if nz: k &= noise(xx, zz, nz[0], nz[1]) > nz[2]
            add(xx[k], zz[k], names, sc, p=p); m += k.sum()
    print(name, m)
gr = lambda x, z: (S(lush, x, z) > .22) & (S(sand, x, z) < .2) & (S(salt, x, z) < .1) & (S(can, x, z) < .2); inold = lambda x, z: gr(x, z) & (np.hypot(x + 2620, z - 330) > 335)
road('halqa', 6.2, 7.0, ['terakA', 'terakB'], (.8, 1.1), .95, lambda x, z: gr(x, z) & ~excl(x, z), nz=(330, 5, .52)); road('halqa', 7.5, 19, ['chinorA', 'chinorB', 'gulA'], (.7, 1.), .8, lambda x, z: gr(x, z) & ~excl(x, z), nz=(210, 6, .5), p=[.4, .3, .3])
road('kol', 5.0, 9.5, ['terakB', 'tol', 'gulA', 'archaA'], (.8, 1.1), .8, lambda x, z: gr(x, z) & ~excl(x, z), nz=(150, 7, .42), p=[.4, .15, .3, .15]); road('eskiWE', 5.2, 11.5, ['chinorA', 'chinorB'], (.72, .98), .93, inold, nz=(260, 8, .3)); road('eskiNS', 5.0, 8, ['terakA', 'gulB', 'terakB'], (.8, 1.), .92, inold, nz=(180, 9, .35), p=[.5, .25, .25])
road('dala', 4.5, 6.5, ['terakB', 'terakA'], (.8, 1.05), .95, lambda x, z: gr(x, z) & ~excl(x, z), nz=(200, 10, .4)); road('bogbon', 4.2, 6.5, ['gulA', 'gulB'], (.85, 1.2), .95, lambda x, z: gr(x, z) & ~excl(x, z), nz=(300, 11, .2)); road('dovon', 6, 12, ['gulA', 'archaA', 'gulB'], (.8, 1.1), .8, lambda x, z: gr(x, z) & (S(h, x, z) < 150), nz=(140, 12, .45)); road('yaylov', 5, 14, ['archaA', 'buta'], (.8, 1.1), .6, gr); road('ormon', 5, 9, ['qaragayB', 'qaragayA'], (.7, 1.), .6, lambda x, z: gr(x, z) & (S(h, x, z) > 80))
road('cE', 2.45, 13.5, ['chinorB'], (.62, .78), .97, lambda x, z: True); road('cN', 2.45, 13.5, ['terakB', 'chinorB'], (.55, .72), .97, lambda x, z: True, p=[.35, .65]); road('cW', 2.45, 12, ['chinorB'], (.66, .82), .95, lambda x, z: True)
# dalalar chegarasidagi teraklar va bog'lar (shader'dagi 210x128 uchastkalar)
c, s = np.cos(.21), np.sin(.21); hs = lambda a, b, q: (np.sin(a * 127.1 + b * 311.7 + q * 74.7) * 43758.5453) % 1; m = 0; orch = np.zeros_like(best, bool)
for a in range(-24, 25):
    for b in range(-38, 39):
        def w(gx, gy): return gx * c + gy * s, -gx * s + gy * c
        cx, cz = w((a + .5) * 210, (b + .5) * 128)
        if abs(cx) > 4000 or abs(cz) > 4000: continue
        F = S(fld, np.array([cx]), np.array([cz]))[0]; near = min(np.hypot(cx + 1060, cz - 560), np.hypot(cx + 1330, cz + 1560) * .9, np.hypot(cx + 2620, cz - 330) * .75)
        if F > .5 and near < 620 and hs(a, b, 1) < .62: # bog'
            gx, gy = np.meshgrid(np.arange(8, 204, 6.6), np.arange(8, 122, 6.6)); gx, gy = gx.ravel() + r.normal(0, .3, gx.size) + a * 210, gy.ravel() + r.normal(0, .3, gy.size) + b * 128; x, z = w(gx, gy); k = ok(x, z, 4.5) & (S(slope, x, z) < .3) & (S(fld, x, z) > .25) & (r.random(len(x)) < .95); add(x[k], z[k], ['gulA', 'gulB'], (.78, 1.12)); m += k.sum(); gx, gy = np.meshgrid(np.arange(0, 210, 3.), np.arange(0, 128, 3.)); x, z = w(gx.ravel() + a * 210, gy.ravel() + b * 128); orch[np.clip(((z + 4096) / 4).astype(int), 0, 2047), np.clip(((x + 4096) / 4).astype(int), 0, 2047)] = True; continue
        for e in (0, 1):
            if hs(a, b, 3 + e) > .40: continue
            if e == 0: gy = np.arange(3, 126, 4.6); gx = np.full_like(gy, 2.)
            else: gx = np.arange(3, 208, 4.6); gy = np.full_like(gx, 2.)
            x, z = w(gx + a * 210 + r.normal(0, .2, len(gx)), gy + b * 128 + r.normal(0, .2, len(gx))); k = ok(x, z, 6) & (S(fld, x, z) > .4) & (r.random(len(x)) < .94); add(x[k], z[k], ['terakA', 'terakB'], (.72, 1.08)); m += k.sum()
print('dala qatorlari', m)
# daryo/ko'l bo'yi
x, z = grid(8); w_ = S(dw, x, z); p = np.clip((26 - w_) / 20, 0, 1) * (w_ > 3) * gr(x, z) * np.clip((noise(x, z, 80, 13) - .4) / .3, 0, 1); k = (r.random(len(x)) < p * .5) & ok(x, z, 6, 3) & (S(slope, x, z) < .35); add(x[k], z[k], ['tol', 'terakB', 'buta', 'yulgun'], (.7, 1.1), p=[.42, .18, .25, .15]); print('sohil', k.sum())
x, z = grid(3.4); w_ = S(dw, x, z); k = (w_ < 6.0) & ~S(river, x, z) & (~S(lake, x, z) | (S(h, x, z) > 61.35)) & (S(salt, x, z) < .02) & (S(h, x, z) > 38) & (noise(x, z, 45, 14) > .60) & (r.random(len(x)) < .42) & (S(best, x, z) > 4) & (S(slope, x, z) < .3) & ~excl(x, z) & gr(x, z); add(x[k], z[k], ['qamish'], (.75, 1.25)); print('qamish', k.sum())
# yakka daraxtlar, butalar
x, z = grid(34); k = (r.random(len(x)) < .30 * (S(lush, x, z) > .35) * (1 - S(fld, x, z)) * (S(h, x, z) < 150)) & ok(x, z, 7) & (S(slope, x, z) < .3); add(x[k], z[k], ['chinorA', 'gulA', 'tol', 'terakB'], (.65, 1.05), p=[.25, .4, .1, .25]); print('yakka', k.sum())
x, z = grid(11); H = S(h, x, z); p = np.clip((noise(x, z, 60, 15) - .42) / .3, 0, 1) * (1 - S(sand, x, z)) * (1 - S(salt, x, z)) * (1 - S(fld, x, z)) * (H < 330) * np.clip((.9 - S(slope, x, z)) / .3, 0, 1); k = (r.random(len(x)) < p * .19) & ok(x, z, 2.2); add(x[k], z[k], ['buta', 'yulgun', 'archaB'], (.6, 1.5), p=[.86, .06, .08]); print('buta', k.sum())
x, z = grid(15); sd = S(sand, x, z); p = np.clip(sd * 1.6 + S(can, x, z) * .35, 0, 1) * (1 - S(salt, x, z)) * np.clip((noise(x, z, 95, 16) - .32) / .3, 0, 1) * np.clip((.55 - S(slope, x, z)) / .3, 0, 1); k = (r.random(len(x)) < p * .30) & ok(x, z, 3); add(x[k], z[k], ['saksovul', 'yulgun', 'buta'], (.6, 1.3), p=[.66, .12, .22]); print('saksovul', k.sum())
x, z = grid(20); st = S(salt, x, z); k = (st > .05) & (st < .6) & (r.random(len(x)) < .3) & ok(x, z, 4); add(x[k], z[k], ['yulgun', 'saksovul'], (.6, 1.2)); print('yulgun', k.sum())
# toshlar
x, z = grid(12); sl = S(slope, x, z); p = np.clip((sl - .16) / .4, 0, 1) * np.clip((1.3 - sl) / .4, 0, 1) * np.clip((noise(x, z, 70, 17) - .38) / .3, 0, 1) * (1 - S(sand, x, z) * .8) + (S(dw, x, z) < 14) * .10 * (1 - S(salt, x, z)); k = (r.random(len(x)) < p * .28) & (S(best, x, z) > 2.5) & ~excl(x, z); n = k.sum(); sc = np.clip(r.lognormal(-.55, .55, n), .25, 1.99); add(x[k], z[k], ['toshA', 'toshB', 'toshC'], (1, 1)); out[-1][:, 3] = sc; print('tosh', n)
A = np.concatenate(out); k = (abs(A[:, 0]) < 4085) & (abs(A[:, 1]) < 4085); A = A[k]; cx, cz = ((A[:, 0] + 4096) / 256).astype(int), ((A[:, 1] + 4096) / 256).astype(int); o = np.lexsort((A[:, 2], cx, cz)); A = A[o]; print('jami', len(A), {NM[i]: int((A[:, 2] == i).sum()) for i in range(18)})
q = lambda a, s: np.round(a * s).clip(0, s if s < 300 else 65535)
pack(OUT + '/scatter.png', dict(x=np.round((A[:, 0] + 4096) * 8).clip(0, 65535).astype(np.uint16), z=np.round((A[:, 1] + 4096) * 8).clip(0, 65535).astype(np.uint16), t=A[:, 2].astype(np.uint8), s=q(A[:, 3] / 2, 255).astype(np.uint8), r=q(A[:, 4], 255).astype(np.uint8), c=q(A[:, 5], 255).astype(np.uint8)), dict(n=len(A)))
m1 = np.asarray(Image.open(OUT + '/m1.webp').convert('RGB')).copy(); o2 = orch.reshape(1024, 2, 1024, 2).any((1, 3)); m1[..., 2] = np.where(o2, 0, m1[..., 2]); Image.fromarray(m1).save(OUT + '/m1.webp', quality=88, method=4)
import os; print(os.path.getsize(OUT + '/scatter.png') / 1e3, 'KB'); im = np.zeros((1024, 1024, 3), np.uint8); im[...] = (m1 // 3); col = np.random.default_rng(3).integers(80, 255, (18, 3)); im[((A[:, 1] + 4096) / 8).astype(int), ((A[:, 0] + 4096) / 8).astype(int)] = col[A[:, 2].astype(int)]; Image.fromarray(im).save(WK + '/scatter.png')
