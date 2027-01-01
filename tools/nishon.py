# Uch nurli yulduz va bo'rtma yozuvlar yasash: kuzovga nur tashlab yotqiziladi. Modelning o'zidagi belgi chala bo'lsa ishlatiladi
import sys, json, numpy as np, pack
from kuzovtuzat import och, yop, tuzat
from embreex.mesh_construction import TriangleMesh
from embreex import rtcore_scene as rs
CR = 7
class Nishon:
    # s: -1 orqa, 1 old. Yozuv o'qi u (tomoshabin uchun o'ngga) va v (tepaga), h — yuzadan balandlik
    def __init__(o, P, I, M, s): o.s = s; o.T = P[I[M[I[:, 0]] == 0]].astype('f4'); o.sc = rs.EmbreeScene(); TriangleMesh(o.sc, o.T); o.V = []; o.N = []; o.F = []
    def yuza(o, u, v, e=.004):
        z = np.asarray(u, float) * -o.s; y = np.asarray(v, float); f = lambda z, y: 4. - o.sc.run(np.c_[np.full(len(z), o.s * 4.), y, z].astype('f4'), np.tile(np.array([-o.s, 0, 0], 'f4'), (len(z), 1)), query='DISTANCE')
        x = f(z, y) * o.s; dz = (f(z + e, y) - f(z - e, y)) * o.s / (2 * e); dy = (f(z, y + e) - f(z, y - e)) * o.s / (2 * e); n = np.c_[np.ones(len(z)), -dy, -dz] * o.s; return np.c_[x, y, z], n / np.linalg.norm(n, axis=1)[:, None]
    def yuz(o, uv, h, F, nn=None): # uv: N,2; h: N; F: uchburchaklar; nn: mahalliy (u,v,tashqari) normal
        B, n = o.yuza(uv[:, 0], uv[:, 1]); k = sum(len(x) for x in o.V); V = B + n * np.asarray(h)[:, None]
        ex = np.tile([0, 0, -float(o.s)], (len(n), 1)); ex -= n * (ex * n).sum(1)[:, None]; ex /= np.linalg.norm(ex, axis=1)[:, None]; ey = np.cross(n, ex); L = np.tile([0, 0, 1.], (len(n), 1)) if nn is None else nn / np.linalg.norm(nn, axis=1)[:, None]; W = ex * L[:, :1] + ey * L[:, 1:2] + n * L[:, 2:]
        F = np.asarray(F); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); q = (g * W[F].mean(1)).sum(1) < 0; F[q] = F[q][:, ::-1]; o.V.append(V); o.N.append(W); o.F.append(F + k)
    def halqa(o, c, R, w, h, n=56, m=7): # yarim aylana kesimli halqa
        a = np.linspace(0, 2 * np.pi, n, False); t = np.linspace(0, np.pi, m); A, Q = np.meshgrid(a, t, indexing='ij'); r = R - w / 2 + np.cos(Q) * w / 2; k = np.sin(Q); uv = np.c_[(c[0] + r * np.cos(A)).ravel(), (c[1] + r * np.sin(A)).ravel()]; nn = np.c_[(np.cos(Q) * np.cos(A)).ravel(), (np.cos(Q) * np.sin(A)).ravel(), (k + .15).ravel()]
        F = [f for i in range(n) for j in range(m - 1) for x in [(i * m + j, i * m + j + 1, (i + 1) % n * m + j), (i * m + j + 1, (i + 1) % n * m + j + 1, (i + 1) % n * m + j)] for f in [x]]; o.yuz(uv, -.0006 + k.ravel() * h, np.array(F), nn)
    def yulduz(o, c, R, w, h, b=.15):
        o.halqa(c, R, w, h)
        for j in range(3): # har nur: o'rtada qirra, ikki tomonga qiya
            a = np.pi / 2 + j * 2 * np.pi / 3; d = np.array([np.cos(a), np.sin(a)]); p = np.array([-d[1], d[0]]); c0 = np.array(c); uch = c0 + d * (R - w * .6)
            for s in (-1, 1):
                e = np.pi / 3 * s; y = c0 + (d * np.cos(e) + (p if s > 0 else -p) * abs(np.sin(e))) * R * b; u2 = uch + p * s * .0006; q = np.array([c0, uch, u2, y]); nn = np.tile([p[0] * s * .75, p[1] * s * .75, .66], (4, 1)); o.yuz(q, [h * 1.25, h * .8, .0002, .0002], [(0, 1, 2), (0, 2, 3)], nn)
    def shakl(o, pg, h): # shapely ko'pburchak: ust yuzi va yon devorlari
        import mapbox_earcut as ec
        R = [np.array(r.coords)[:-1] for r in [pg.exterior, *pg.interiors]]; A = np.vstack(R); o.yuz(A, np.full(len(A), h), ec.triangulate_float64(A, np.cumsum([len(r) for r in R])).reshape(-1, 3).astype(int))
        for r in R:
            e = np.roll(r, -1, 0) - r; l = np.linalg.norm(e, axis=1); r, r2, e = r[l > 1e-7], np.roll(r, -1, 0)[l > 1e-7], e[l > 1e-7]; n = len(r); sg = 1 if ((r[:, 0] * r2[:, 1] - r2[:, 0] * r[:, 1]).sum() > 0) == (r is not R[0] and False or True) else -1; nn = np.c_[e[:, 1], -e[:, 0]] / np.linalg.norm(e, axis=1)[:, None]
            m = (r + r2) / 2 + nn * 1e-5; import shapely; ich = shapely.contains_xy(pg, m[:, 0], m[:, 1]); nn[ich] *= -1; uv = np.vstack([r, r2, r2, r]); k = np.arange(n); o.yuz(uv, np.r_[np.full(2 * n, h), np.full(2 * n, -.0008)], np.vstack([np.c_[k, k + n, k + 2 * n], np.c_[k, k + 2 * n, k + 3 * n]]), np.tile(np.c_[nn, np.full(n, .25)], (4, 1)))
    def yozuv(o, s, u0, u1, v0, v1, h=.0022, qiya=0, zich=None): # matn berilgan to'rtburchakka sig'diriladi
        for g in yozuv(s, u0, u1, v0, v1, qiya): o.shakl(g, h)
def yozuv(s, u0, u1, v0, v1, qiya=0):
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; import shapely.geometry as G, shapely.ops as O
    x = 0; L = []
    for ch in s:
        if ch == ' ': x += .45; continue
        R = [G.Polygon(p) for p in TextPath((0, 0), ch, size=1, prop=FontProperties(family='DejaVu Sans', weight='bold')).to_polygons(closed_only=True) if len(p) > 3]; R.sort(key=lambda p: -p.area); g = R[0]
        for p in R[1:]: g = g.difference(p) if g.contains(p.representative_point()) else g.union(p)
        b = g.bounds; L.append(O.transform(lambda a, c: (a - b[0] + x, c), g)); x += b[2] - b[0] + .1
    y0 = min(g.bounds[1] for g in L); y1 = max(g.bounds[3] for g in L); x1 = max(g.bounds[2] for g in L); H = v1 - v0; W = u1 - u0 - qiya * H; R = []
    for g in L:
        g = O.transform(lambda a, c: (u0 + np.asarray(a) / x1 * W + (np.asarray(c) - y0) / (y1 - y0) * H * qiya, v0 + (np.asarray(c) - y0) / (y1 - y0) * H), g).simplify(.00012); R += list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
    return R
def cla(A, m):
    import shapely.geometry as G
    for k in ('b0', 'b1', 'b2'):
        P, I, N, w = och(A, m, k); M = w & 63; c = P[I].mean(1); eski = (M[I[:, 0]] == CR) & (c[:, 0] < -2) & (c[:, 1] > .885) & (c[:, 1] < 1.01) & (abs(c[:, 2]) < .56) & ~((abs(c[:, 2]) > .1) & (abs(c[:, 2]) < .16)) # raqam chiroqlari qoladi
        n = Nishon(P, I, M, -1); n.yulduz((0, .957), .0415, .0058, .0042)
        if k != 'b2': n.yozuv('CLA 45', -.522, -.314, .9, .9345); n.yozuv('AMG', .395, .522, .903, .93, qiya=.3); [n.shakl(G.Polygon([(.326 + i * .0125, .903), (.3345 + i * .0125, .903), (.3425 + i * .0125, .93), (.334 + i * .0125, .93)]), .0022) for i in range(5)]
        V = np.vstack(n.V); F = np.vstack(n.F); I = I[~eski]; u, r = np.unique(I, return_inverse=True); print(k, 'eski', eski.sum(), 'yangi', len(F), 'x', V[:, 0].min().round(3), V[:, 0].max().round(3))
        yop(A, m, k, np.vstack([P[u], V]), np.vstack([r.reshape(-1, 3), F + len(u)]), np.vstack([N[u], np.vstack(n.N)]), np.r_[w[u], np.full(len(V), CR | 58 << 6)])
if __name__ == '__main__':
    A, m = pack.unpack(sys.argv[2]); tuzat(A, m, lambda *a: None); globals()[sys.argv[1]](A, m); pack.pack(sys.argv[3], A, m)
