# Qo'shimcha detallar: oyna, qanot, disklar, salon, haydovchi; so'ng hammasini o'yin formatiga eksport qilish
import sys, time, json, numpy as np, fast_simplification as fs, pickle, os
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
from carlib import *
def rb(c, h, r=.01, ry=0., rz=0., rx=0.):
    def f(X, Y, Z):
        x, y, z = X - c[0], Y - c[1], Z - c[2]
        if ry: a, b = np.cos(ry), np.sin(ry); x, z = a * x - b * z, b * x + a * z
        if rz: a, b = np.cos(rz), np.sin(rz); x, y = a * x + b * y, -b * x + a * y
        if rx: a, b = np.cos(rx), np.sin(rx); y, z = a * y + b * z, -b * y + a * z
        qx, qy, qz = np.abs(x) - h[0] + r, np.abs(y) - h[1] + r, np.abs(z) - h[2] + r
        return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - r
    return f
def cap(a, b, r, r2=None):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = d @ d
    def f(X, Y, Z): t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / L, 0, 1); return np.sqrt((X - a[0] - d[0] * t) ** 2 + (Y - a[1] - d[1] * t) ** 2 + (Z - a[2] - d[2] * t) ** 2) - (r if r2 is None else r + (r2 - r) * t)
    return f
def ell(c, r):
    def f(X, Y, Z): k0 = np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2); k1 = np.sqrt(((X - c[0]) / r[0] ** 2) ** 2 + ((Y - c[1]) / r[1] ** 2) ** 2 + ((Z - c[2]) / r[2] ** 2) ** 2); return k0 * (k0 - 1) / (k1 + 1e-6)
    return f
def cyx(c, r, h, rd=.003): # o'qi x bo'ylab
    def f(X, Y, Z): q = np.hypot(Y - c[1], Z - c[2]) - r + rd; p = np.abs(X - c[0]) - h + rd; return np.sqrt(np.maximum(q, 0) ** 2 + np.maximum(p, 0) ** 2) + np.minimum(np.maximum(q, p), 0) - rd
    return f
def cyy(c, r, h, rd=.003): return lambda X, Y, Z: cyx((c[1], c[0], c[2]), r, h, rd)(Y, X, Z)
U_ = lambda *F: (lambda X, Y, Z: np.minimum.reduce(np.broadcast_arrays(*[f(X, Y, Z) for f in F])))
S_ = lambda k, *F: (lambda X, Y, Z: __import__('functools').reduce(lambda a, b: smin(a, b, k), np.broadcast_arrays(*[f(X, Y, Z) for f in F])))
D_ = lambda a, b, k=.004: (lambda X, Y, Z: smax(a(X, Y, Z), -b(X, Y, Z), k))
def tube(c, r, h, t=.009): return D_(cyx(c, r, h, .004), cyx((c[0] - .02, c[1], c[2]), r - t, h, .001), .002)
def star(c, s, t, tilt=0.): # sakkiz qirrali yulduz nishon (x yo'nalishiga qaragan)
    def f(X, Y, Z):
        x, y, z = X - c[0], Y - c[1], Z - c[2]; a, b = np.cos(tilt), np.sin(tilt); x, y = a * x + b * y, -b * x + a * y; q = .70710678; d1 = np.maximum(np.abs(y), np.abs(z)) - s; d2 = np.maximum(np.abs(y + z), np.abs(y - z)) * q - s; d = np.minimum(d1, d2); ring = np.abs(np.hypot(y, z) - s * .52) - s * .13; d = np.maximum(d, -ring); return np.maximum(d, np.abs(x) - t)
    return f
def poly(fn, box, h, tris, mat, sym=False, ao=None, flip=False):
    A = [np.arange(b[0], b[1] + h, h, dtype=np.float32) for b in box]; X, Y, Z = A[0][:, None, None], A[1][None, :, None], A[2][None, None, :]; F = np.broadcast_to(fn(X, Y, Z), [len(a) for a in A]).astype(np.float32)
    F = np.pad(F, 1, constant_values=h); V, T, _, _ = marching_cubes(F, 0., spacing=(h,) * 3); V = V.astype(np.float32) - h + np.array([a[0] for a in A], np.float32)
    if tris < len(T): V, T = fs.simplify(V, T.astype(np.int64), target_count=int(tris))
    s = lambda P: map_coordinates(F, [(P[:, i] - A[i][0]) / h + 1 for i in range(3)], order=1, mode='nearest'); e = h * .9; g = np.stack([s(V + d) - s(V - d) for d in np.eye(3, dtype=np.float32) * e], 1); n = g / (np.linalg.norm(g, axis=1)[:, None] + 1e-9)
    try: # aniq sirt va normal (formuladan)
        ev = lambda P: np.broadcast_to(fn(P[:, 0], P[:, 1], P[:, 2]), len(P)).astype(np.float64); W = V.astype(np.float64); e2 = .0012
        for k in range(3):
            G = np.stack([ev(W + d) - ev(W - d) for d in np.eye(3) * e2], 1) / (2 * e2); L = np.linalg.norm(G, axis=1); ok = L > .2; N2 = G / (L[:, None] + 1e-9)
            if k < 2: W = W - np.where(ok, np.clip(ev(W) / np.maximum(L, .4), -.003, .003), 0)[:, None] * N2
        V = W.astype(np.float32); n = np.where(ok[:, None], N2, n).astype(np.float32)
    except Exception as ex: print('  taxminiy normal:', type(ex).__name__, ex)
    a = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if np.median(np.einsum('ij,ij->i', a, n[T].mean(1))) < 0: T = T[:, ::-1]
    o = np.ones(len(V), np.float32)
    for d, k in ((.012, .22), (.03, .26), (.07, .28)): o -= k * np.clip(1 - s(V + n * d) / d, 0, 1)
    o = np.clip(o, .08, 1) if ao is None else np.clip(o * ao(V, n), .04, 1); m = np.full(len(V), mat, np.uint8); R = [(V, n, o, m, T.astype(np.int32))]
    if sym: k = np.array([1, 1, -1], np.float32); R.append((V * k, n * k, o, m, T[:, ::-1].astype(np.int32)))
    return join(R)
def join(L):
    V, N, O, M, T = [], [], [], [], []; k = 0
    for v, n, o, m, t in L: V.append(v); N.append(n); O.append(o); M.append(m); T.append(t + k); k += len(v)
    return np.concatenate(V), np.concatenate(N), np.concatenate(O), np.concatenate(M), np.concatenate(T)
# ---- detallar (sdf, quti, qadam, uchburchak, material, simmetriya, uzoqda ham) ----
def mirror(x, y, z, bx, bz, s=1., col=0, sq=False):
    c = (x, y, z); hs = rb(c, (.075 * s, .062 * s, .105 * s), .045 * s) if not sq else rb(c, (.045, .095, .085), .03); house = lambda X, Y, Z: smax(hs(X, Y, Z), (x - .040 * s) - X, .012); b = .16 * s; bo = ((x - b, x + b), (y - b * .95, y + b * .95), (z - b, z + b)); zz = z - .08 * s
    return [(house, bo, .006, 900, col, True, 1), (rb((x - .0425 * s, y, z), (.004, (.046 if not sq else .08) * s, (.086 if not sq else .068) * s), .003), ((x - .07, x), (y - .11, y + .11), (z - .13, z + .13)), .005, 200, 7, True, 0), (cap((x + .02, y - .03 * s, zz), (bx, y - .085 * s, bz), .017, .024), ((min(x, bx) - .05, max(x, bx) + .07), (y - .16, y + .05), (min(bz, zz) - .04, max(bz, zz) + .04)), .006, 260, 1, True, 0)]
def splitter(sp, y, x0, zm, ext=.045, t=.011): fr = sp['front']; return (lambda X, Y, Z: np.maximum(np.maximum(np.abs(Y - y) - t, X - (fr(y + .03, np.abs(Z)) + ext)), np.maximum(x0 - X, np.abs(Z) - zm)), ((x0 - .02, 2.45), (y - .03, y + .03), (-zm - .02, zm + .02)), .0085, 900, 4, False, 0)
def skirt(sp, y, xa, xb, ext=.035, t=.012): sd = sp['side']; return (lambda X, Y, Z: np.maximum(np.maximum(np.abs(Y - y) - t, Z - (sd(X, y + .03) + ext)), np.maximum(np.maximum(xa - X, X - xb), .78 - Z)), ((xa - .02, xb + .02), (y - .03, y + .03), (.76, 1.06)), .0085, 500, 4, True, 0)
def fins(x, y, zs, hx=.15, hy=.065): return (U_(*[rb((x, y, z), (hx, hy, .006), .004) for z in zs]), ((x - hx - .02, x + hx + .02), (y - hy - .02, y + hy + .02), (0.0, max(zs) + .03)), .007, 900, 4, True, 0)
def strakes(P, zs, t=.0055): b = np.array(P); return (lambda X, Y, Z: np.maximum(sdpoly(P, X, Y, .008), np.minimum.reduce([np.abs(Z - z) for z in zs]) - t), ((b[:, 0].min() - .02, b[:, 0].max() + .02), (b[:, 1].min() - .02, b[:, 1].max() + .02), (0.0, max(zs) + .03)), .0068, 1100, 2, True, 0)
def P_lochin(sp): return mirror(.60, .945, 1.0, .64, .86) + [splitter(sp, .108, 1.78, .93), skirt(sp, .108, -.92, .93), strakes([(-1.50, .105), (-2.10, .172), (-2.135, .295), (-1.55, .235)], (.10, .235, .37, .505)), (tube((-2.165, .655, .125), .054, .055), ((-2.26, -2.10), (.58, .73), (.05, .20)), .0045, 800, 3, True, 0),
    (star((2.262, .535, 0), .026, .005, .62), ((2.22, 2.30), (.49, .58), (-.05, .05)), .0024, 500, 3, False, 0), (star((-2.222, .845, 0), .026, .005), ((-2.25, -2.19), (.80, .89), (-.05, .05)), .0024, 500, 3, False, 0),
    (lambda X, Y, Z: np.maximum(np.abs(Y - (.955 + .10 * np.clip((-1.98 - X) / .3, 0, 1) ** 1.4 - .05 * Z * Z)) - .0075, np.maximum(np.maximum(-2.33 + .12 * Z * Z - X, X - (-2.02)), np.abs(Z) - .80)), ((-2.36, -2.0), (.88, 1.08), (-.82, .82)), .009, 900, 4, False, 1)]
def P_bori(sp): return mirror(.40, 1.02, 1.0, .46, .84) + [splitter(sp, .118, 1.70, .90, .04), skirt(sp, .118, -.95, .98), strakes([(-1.66, .115), (-2.25, .182), (-2.285, .285), (-1.72, .225)], (.09, .225, .36, .485)), (U_(tube((-2.255, .315, .60), .044, .055), tube((-2.225, .315, .715), .044, .055)), ((-2.34, -2.14), (.24, .39), (.53, .78)), .0045, 1200, 3, True, 0), (star((2.272, .655, 0), .030, .005, .25), ((2.23, 2.31), (.60, .71), (-.05, .05)), .0024, 500, 3, False, 0), (star((-2.366, .82, 0), .030, .006), ((-2.40, -2.33), (.77, .87), (-.05, .05)), .0024, 500, 3, False, 0),
    (U_(*[rb((2.232, y, 0), (.006, .004, .345), .003) for y in (.33, .385, .44, .495, .55)]), ((2.21, 2.25), (.30, .58), (-.36, .36)), .0045, 900, 3, False, 0)]
def P_arslon(sp):
    rack = [cap((.42, 1.985, z), (-1.92, 1.985, z), .017) for z in (.64,)] + [cap((x, 1.985, 0), (x, 1.985, .64), .013) for x in (.40, .0, -.45, -.9, -1.35, -1.9)] + [cap((x, 1.87, .64), (x, 1.985, .64), .013) for x in (.30, -.75, -1.8)]
    return mirror(.74, 1.30, 1.01, .80, .84, 1., 2, True) + [(U_(*rack), ((-1.97, .47), (1.84, 2.02), (-.02, .68)), .0085, 2600, 2, True, 1), (rb((.52, 1.955, 0), (.028, .032, .56), .012), ((.47, .57), (1.90, 2.01), (-.6, .6)), .0075, 500, 6, False, 0), (rb((.50, 1.955, 0), (.030, .040, .58), .012), ((.45, .54), (1.90, 2.01), (-.62, .62)), .0075, 400, 2, False, 1),
        (S_(.02, cap((.98, 1.02, .885), (.88, 1.26, .845), .036), cap((.88, 1.26, .845), (.64, 1.80, .83), .034), cap((.64, 1.80, .83), (.60, 1.98, .83), .036), rb((.62, 2.0, .83), (.065, .045, .045), .02)), ((.50, 1.06), (.96, 2.06), (.76, .95)), .0075, 1500, 2, False, 1), (lambda X, Y, Z: np.minimum(np.hypot(np.hypot(X - 2.262, Z - .46) - .040, Y - .47) - .0125, np.maximum(np.maximum(np.abs(X - 2.20) - .03, np.abs(Y - .47) - .02), np.abs(Z - .46) - .028)), ((2.15, 2.33), (.44, .50), (.40, .52)), .0042, 900, 9, True, 0),
        (S_(.01, cap((2.17, .60, .52), (2.17, .74, .50), .024), cap((2.17, .74, .50), (2.17, .74, -.01), .024)), ((2.12, 2.21), (.56, .78), (-.0, .56)), .0075, 500, 2, True, 0), (U_(rb((-1.98, .40, .80), (.010, .16, .14), .004), rb((.84, .42, .80), (.010, .14, .14), .004)), ((-2.02, .88), (.22, .58), (.64, .96)), .0095, 500, 5, True, 0), (star((2.092, .872, 0), .038, .006), ((2.05, 2.12), (.80, .94), (-.06, .06)), .003, 500, 3, False, 0), (U_(*[rb((x, 1.125, .872), (.055, .010, .014), .006) for x in (-.18, -1.02)]), ((-1.1, -.1), (1.10, 1.15), (.85, .90)), .0055, 500, 2, True, 0)]
def P_chavandoz(sp):
    wing = lambda X, Y, Z: np.maximum(np.maximum(np.abs(Y - (1.472 + .055 * ((-1.70 - X) / .28) ** 2 * np.sign(-1.70 - X) * (X < -1.70) - .02 * Z * Z)) - (.018 - .010 * np.clip((-1.70 - X) / .28, 0, 1)), np.abs(X + 1.835) - .145), np.abs(Z) - .66)
    return mirror(.56, 1.035, .92, .62, .79, .92) + [(wing, ((-2.02, -1.66), (1.40, 1.56), (-.70, .70)), .0075, 1600, 1, False, 1), (rb((-1.83, 1.44, .665), (.155, .075, .009), .006), ((-2.01, -1.65), (1.34, 1.54), (.64, .69)), .007, 300, 1, True, 1), (rb((-1.72, 1.40, .33), (.10, .07, .010), .006, 0, .12), ((-1.86, -1.60), (1.30, 1.50), (.30, .36)), .007, 240, 1, True, 0),
        (S_(.02, rb((-.47, 1.405, 0), (.20, .034, .16), .03)), ((-.70, -.24), (1.34, 1.46), (-.19, .19)), .0085, 500, 0, False, 1), (U_(*[cyx((2.075, .60, z), .088, .035, .014) for z in (.135, .335)]), ((2.02, 2.14), (.49, .71), (.03, .45)), .0065, 900, 1, True, 1), (U_(*[ell((2.105, .60, z), (.016, .078, .078)) for z in (.135, .335)]), ((2.07, 2.14), (.50, .70), (.03, .45)), .0065, 700, 6, True, 0),
        (cap((2.02, .505, 0), (2.02, .505, .46), .014), ((1.98, 2.06), (.47, .54), (-.0, .50)), .0065, 240, 2, True, 0), (U_(rb((-1.70, .26, .80), (.007, .14, .115), .004), rb((.84, .26, .80), (.007, .14, .10), .004)), ((-1.74, .88), (.10, .42), (.66, .93)), .0095, 400, 5, True, 1), (tube((-1.90, .27, .40), .045, .06), ((-1.99, -1.82), (.20, .34), (.33, .47)), .0045, 600, 3, False, 0), (star((2.035, .725, 0), .022, .005, .6), ((2.0, 2.07), (.69, .76), (-.04, .04)), .0024, 400, 3, False, 0), splitter(sp, .135, 1.60, .82, .03), (cap((-.95, 1.37, .0), (-1.10, 1.62, .0), .006, .003), ((-1.13, -.92), (1.35, 1.64), (-.02, .02)), .004, 120, 2, False, 0)]
def P_safar(sp): return mirror(.58, 1.02, .93, .66, .77, .95) + [(U_(*[rb((x, .845, .858), (.075, .011, .014), .007) for x in (-.18, -1.10)]), ((-1.22, -.06), (.82, .87), (.83, .89)), .0055, 500, 3, True, 0), (star((2.142, .655, 0), .028, .005, .2), ((2.10, 2.18), (.60, .71), (-.05, .05)), .0024, 400, 3, False, 0), (star((-2.268, .84, 0), .026, .005), ((-2.3, -2.24), (.80, .88), (-.04, .04)), .0024, 400, 3, False, 0), (rb((2.125, .56, 0), (.008, .006, .34), .004), ((2.10, 2.15), (.54, .58), (-.36, .36)), .0045, 300, 3, False, 0)]
def P_furgon(sp): return mirror(1.36, 1.25, .95, 1.42, .78, 1., 2, True) + [(U_(rb((.50, 1.0, .838), (.075, .011, .014), .007), rb((.14, 1.0, .838), (.075, .011, .014), .007)), ((.04, .60), (.97, 1.03), (.81, .87)), .0055, 300, 2, True, 0), (star((1.955, .66, 0), .036, .005, .1), ((1.92, 1.99), (.60, .72), (-.06, .06)), .003, 400, 3, False, 0), (rb((-2.06, .30, 0), (.05, .055, .72), .02), ((-2.14, -1.98), (.22, .38), (-.75, .75)), .009, 400, 2, False, 1)]
PARTS = dict(lochin=P_lochin, bori=P_bori, arslon=P_arslon, chavandoz=P_chavandoz, safar=P_safar, furgon=P_furgon)
# ---- disklar: R=.25, o'q z, tashqi yuz +z ----
def rim(st):
    def f(X, Y, Z):
        r = np.hypot(X, Y); th = np.arctan2(Y, X); fold = lambda n, o=0.: (np.mod(th + o + np.pi / n, 2 * np.pi / n) - np.pi / n); rbz = .247 - .020 * ss(.075, .035, Z) * ss(-.105, -.075, Z); sh = np.maximum(np.abs(r - rbz) - .0045, np.abs(Z) - .139); lip = np.hypot(r - .2485, np.abs(Z) - .137) - .0065; B = np.minimum(sh, lip); step = np.maximum(np.abs(r - .238) - .012, np.abs(Z - .117) - .004); B = smin(B, step, .006)
        if st == 0: # Y-spitsa
            zs = .070 + .046 * np.clip((r - .05) / .18, 0, 1) ** 1.2; a = fold(5); lat = np.abs(r * np.sin(a)); o = np.maximum(r - .098, 0) * .40; hw = .0150 - .024 * np.clip(r - .06, 0, .2) + .008 * ss(.13, .09, r); S = np.maximum(np.maximum(np.abs(lat - o) - hw, np.abs(Z - zs) - .013 + .20 * np.abs(lat - o)), np.maximum(r - .245, -np.cos(a)))
        elif st == 1: # 5 juft ingichka
            zs = .078 + .040 * np.clip((r - .05) / .18, 0, 1) ** 1.6; a = fold(5); lat = np.abs(r * np.sin(a)); o = .0165 + .075 * r; S = np.maximum(np.maximum(np.abs(lat - o) - .0085 - .010 * ss(.21, .245, r), np.abs(Z - zs) - .014 + .35 * np.abs(lat - o)), np.maximum(r - .245, -np.cos(a)))
        elif st == 2: # yo'ltanlamas: teshikli
            zs = .060 + .012 * np.cos(r * 40.) + .030 * ss(.17, .225, r); S = np.maximum(np.abs(Z - zs) - .009, r - .246); a = fold(8); h = np.hypot(r * np.cos(a) - .152, r * np.sin(a)) - .030; S = smax(S, -h, .010); a = fold(16, .19); bl = np.maximum(np.hypot(r * np.cos(a) - .237, r * np.sin(a)) - .0055, np.abs(Z - .125) - .008); B = np.minimum(np.minimum(B, bl), np.maximum(np.abs(r - .237) - .016, np.abs(Z - .117) - .006))
        elif st == 3: # ralli: 7 yo'g'on spitsa
            zs = .096 + .012 * np.clip((r - .05) / .18, 0, 1); a = fold(7); lat = np.abs(r * np.sin(a)); hw = .0185 + .012 * ss(.19, .24, r); S = np.maximum(np.maximum(lat - hw, np.abs(Z - zs) - .013 + .25 * np.maximum(lat - .008, 0)), np.maximum(r - .245, -np.cos(a)))
        else: # oddiy
            zs = .088 + .020 * np.clip((r - .05) / .18, 0, 1); a = fold(9); lat = np.abs(r * np.sin(a)); hw = .010 + .11 * np.clip(r - .06, 0, .2); S = np.maximum(np.maximum(lat - hw, np.abs(Z - zs) - .010), np.maximum(r - .245, -np.cos(a)))
        zh = {0: .070, 1: .078, 2: .070, 3: .096, 4: .088}[st]; hub = np.maximum(r - .058, np.maximum(Z - zh - .013, .030 - Z)); a = fold(5); lug = np.maximum(np.hypot(r * np.cos(a) - .038, r * np.sin(a)) - .0095, zh - .006 - Z); hub = smax(hub, -lug, .003); nut = np.maximum(np.hypot(r * np.cos(a) - .038, r * np.sin(a)) - .0062, np.abs(Z - zh + .004) - .010); cp = np.maximum(r - .021, np.abs(Z - zh - .010) - .009); W = smin(S, hub, .014); W = smin(W, B, .010); return np.minimum(np.minimum(W, nut), cp)
    return f
def rimao(V, n): r = np.hypot(V[:, 0], V[:, 1]); d = np.clip((.118 - V[:, 2]) / .22, 0, 1); return np.where(r > .22, 1 - .72 * d, 1 - .8 * d) * np.where(n[:, 2] < -.3, .35, 1)
def common(q=1):
    h = .0042 if q else .008; C = {}
    for i in range(5): C['rim%d' % i] = [poly(rim(i), ((-.264, .264), (-.264, .264), (-.15, .15)), h, t, 3, ao=rimao) for t in (5200, 800)]
    cal = lambda X, Y, Z: (lambda r, a: np.maximum(np.maximum(np.abs(r - .148) - .036, np.abs(Z) - .052), np.maximum(np.abs(a) - .52, -(np.abs(Z) - .013 + np.where(r > .172, .05, 0)))))(np.hypot(X, Y), np.arctan2(Y, X)); C['caliper'] = [poly(lambda X, Y, Z: cal(X, Y, Z) - .003, ((.08, .20), (-.12, .12), (-.065, .065)), .0045, 700, 9)]
    # o'rindiq: boshlanish nuqtasi — tos (0,0,0), oldinga +x
    seat = S_(.03, rb((.10, -.10, 0), (.25, .055, .235), .045, 0, .14), rb((-.205, .20, 0), (.055, .33, .215), .045, 0, .34)); bol = S_(.03, rb((.10, -.055, .215), (.24, .06, .035), .03, 0, .14), rb((-.175, .17, .215), (.075, .26, .032), .028, 0, .34)); hd = rb((-.325, .575, 0), (.045, .10, .14), .04, 0, .30); se = lambda X, Y, Z: smin(smin(seat(X, Y, Z), bol(X, Y, np.abs(Z)), .03), hd(X, Y, Z), .02)
    C['seat'] = [poly(se, ((-.48, .40), (-.24, .74), (-.29, .29)), .012, 1500, 8), ]
    # haydovchi: bosh markazi (0,0,0)
    dr = [(S_(.05, ell((.005, -.33, 0), (.13, .22, .19)), cap((.02, -.20, .17), (.02, -.20, -.17), .072)), ((-.22, .24), (-.62, -.06), (-.30, .30)), .012, 900, 11), (S_(.02, cap((.02, -.21, .19), (.20, -.40, .245), .052, .046), cap((.20, -.40, .245), (.46, -.27, .165), .044, .034), ell((.485, -.262, .160), (.045, .042, .035))), ((-.06, .56), (-.48, -.12), (.08, .33)), .0095, 900, 11, True), (S_(.05, cap((.06, -.56, .10), (.52, -.50, .13), .085, .06), cap((.52, -.50, .13), (.80, -.78, .11), .058, .045)), ((-.06, .88), (-.86, -.42), (-.0, .24)), .012, 700, 11, True)]
    hel = lambda X, Y, Z: smin(ell((.0, .0, 0), (.150, .142, .125))(X, Y, Z), ell((.07, -.075, 0), (.10, .055, .085))(X, Y, Z), .04); vis = lambda X, Y, Z: np.maximum(hel(X, Y, Z) - .003, np.maximum(np.abs(Y - .012 + .12 * X) - .046, .035 - X)); D = [poly(f[0], f[1], f[2], f[3], f[4], len(f) > 5) for f in dr] + [poly(hel, ((-.18, .20), (-.16, .16), (-.15, .15)), .008, 1000, 10), poly(vis, ((.02, .18), (-.07, .09), (-.15, .15)), .006, 500, 1)]; C['driver'] = [join(D)]
    torus = lambda X, Y, Z: np.hypot(np.hypot(Y, Z) - .172, X) - .0145; sp = U_(rb((-.012, 0, .085), (.010, .014, .085), .008), rb((-.012, -.085, 0), (.010, .085, .013), .008), rb((-.012, 0, -.085), (.010, .014, .085), .008), rb((-.016, 0, 0), (.020, .055, .06), .02)); C['swheel'] = [join([poly(torus, ((-.03, .03), (-.20, .20), (-.20, .20)), .006, 900, 8), poly(sp, ((-.05, .02), (-.18, .07), (-.18, .18)), .006, 500, 2), poly(star((-.040, 0, 0), .018, .004), ((-.06, -.02), (-.03, .03), (-.03, .03)), .0024, 260, 3)])]
    # panel: markazi (0,0,0), z -.68...68
    ds = lambda X, Y, Z: smin(smax(rb((.16, -.10, 0), (.23, .13, .70), .06)(X, Y, Z), -(X + .06 + (Y + .10) * .8), .03), np.minimum(rb((-.03, .035, -.36), (.10, .045, .17), .035)(X, Y, Z), rb((-.02, -.33, 0), (.36, .13, .115), .04, 0, -.25)(X, Y, Z)), .03); C['dash'] = [join([poly(ds, ((-.45, .42), (-.54, .10), (-.72, .72)), .014, 1900, 2), poly(rb((-.075, -.045, 0), (.008, .070, .125), .006, 0, -.25), ((-.13, -.02), (-.15, .06), (-.15, .15)), .007, 200, 12), poly(rb((-.146, .025, -.36), (.006, .040, .130), .005, 0, -.12), ((-.19, -.10), (-.04, .09), (-.52, -.20)), .0055, 260, 13)])]
    return C
def cover():
    th = np.linspace(0, 2 * np.pi, 720, endpoint=False); R = np.linspace(.01, .25, 25); out = []
    for i in range(5):
        z = np.arange(.03, .15, .003); r, t, q = np.meshgrid(R, th, z, indexing='ij'); F = rim(i)(r * np.cos(t), r * np.sin(t), q); hit = (F < .002); c = hit.any(2).mean(1); zt = np.where(hit.any(2), z[len(z) - 1 - np.argmax(hit[:, :, ::-1], 2)], np.nan); zz = np.nanmean(zt, 1); out.append(dict(c=[round(float(x), 3) for x in c], z=[round(float(x), 4) for x in np.nan_to_num(zz, nan=.08)]))
    return out
def octq(n): a = n / np.abs(n).sum(1, keepdims=True); f = a[:, 2] < 0; x, y = a[:, 0].copy(), a[:, 1].copy(); x2 = np.where(f, (1 - np.abs(y)) * np.where(x >= 0, 1, -1), x); y2 = np.where(f, (1 - np.abs(x)) * np.where(y >= 0, 1, -1), y); return np.stack([x2, y2], 1)
def enc(out, key, V, N, O, M, T):
    c = V[T].mean(1); q = ((c - c.min(0)) / (np.ptp(c, axis=0) + 1e-6) * 31).astype(np.int64); sp = lambda v: (v & 1) | (v & 2) << 2 | (v & 4) << 4 | (v & 8) << 6 | (v & 16) << 8; T = T[np.argsort(sp(q[:, 0]) | sp(q[:, 1]) << 1 | sp(q[:, 2]) << 2, kind='stable')]; u, i = np.unique(T.ravel(), return_index=True); o = u[np.argsort(i)]; r = np.full(len(V), -1, np.int64); r[o] = np.arange(len(o)); T = r[T]; V, N, O = V[o], N[o], O[o]; assert len(V) < 65536
    lo, hi = V.min(0), V.max(0); s = (hi - lo) / 65535 + 1e-9; out[key + '_p'] = np.round((V - lo) / s).astype(np.uint16); out[key + '_n'] = np.round(octq(N) * 32767).astype(np.int16); out[key + '_a'] = np.round(np.clip(O, 0, 1) * 255).astype(np.uint8); out[key + '_i'] = np.diff(T.ravel(), prepend=0).astype(np.int32).astype(np.int16) if np.abs(np.diff(T.ravel(), prepend=0)).max() < 32768 else T.astype(np.uint16).ravel()
    if M is not None: out[key + '_m'] = M[o].astype(np.uint8)
    return dict(lo=[round(float(x), 5) for x in lo], s=[float('%.8g' % x) for x in s], v=len(V), t=len(T), d=int(out[key + '_i'].dtype == np.int16))
if __name__ == '__main__':
    import cars; n = sys.argv[1]; out = sys.argv[2]; h = float(sys.argv[3]); t0 = time.time(); A = {}; meta = {}
    if n == 'common':
        meta['cov'] = cover()
        for k, L in common(h < .012).items(): meta[k] = [enc(A, '%s%d' % (k, i), *m) for i, m in enumerate(L)]
    else:
        sp = cars.SPECS[n](); B = Body(sp, h); L = B.mesh([int(x) for x in sys.argv[4].split(',')]); meta['body'] = [enc(A, 'body%d' % i, v, nn, ao, None, f) for i, (v, nn, ao, f) in enumerate(L)]; del B; P = PARTS[n](sp); pp = [poly(p[0], p[1], p[2] * (1 if h < .013 else 1.4), p[3], p[4], p[5]) for p in P]; meta['parts'] = [enc(A, 'parts0', *join(pp))]; far = [poly(p[0], p[1], p[2] * 1.5, max(p[3] * .16, 40), p[4], p[5]) for p in P if p[6]]; meta['parts'].append(enc(A, 'parts1', *join(far)))
        M, info = masks(sp, 1024); A['mask'] = M.transpose(2, 0, 1); meta['mi'] = info; meta['wells'] = sp['wells']; meta['tyre'] = sp['tyre']; meta['name'] = sp['name']
    pickle.dump((A, meta), open(out, 'wb')); print(n, round(time.time() - t0, 1), 's', {k: [m['t'] for m in v] for k, v in meta.items() if isinstance(v, list) and v and isinstance(v[0], dict) and 't' in v[0]})
