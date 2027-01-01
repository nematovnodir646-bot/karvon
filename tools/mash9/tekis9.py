# ekran tekisligi: uchburchaklar to'plami uchun [x, y, z, eni, bo'yi, qiyalik] va yon burchagi
import sys; sys.path.insert(0, 'tools/mash9'); from sinf9 import *
def tekis(P, nom=''):
    p = P.reshape(-1, 3); g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]).sum(0); g = g if g[0] < 0 else -g; n = g / np.linalg.norm(g); yon = np.degrees(np.arctan2(n[2], -n[0])); h = np.array([-n[2], 0, n[0]]); h = -h / np.linalg.norm(h); h = h if h[2] > 0 else -h; v = np.cross(n, h); v = v if v[1] > 0 else -v; c0 = p.mean(0); q = p - c0; a, b = (q @ h).min(), (q @ h).max(); c, d = (q @ v).min(), (q @ v).max(); m = c0 + h * (a + b) / 2 + v * (c + d) / 2 + n * ((q @ n).max()); print(nom, [*m.round(4).tolist(), round(float(b - a), 4), round(float(d - c), 4), round(float(np.arctan2(-v[0], v[1])), 4)], 'yon %.1f' % yon, 'uch', len(P), 'tekislik xatosi %.4f' % np.abs(q @ n - (q @ n).max()).max())
if __name__ == '__main__':
    s = xom9('cla'); tekis(s.P[s.mm('lcd_dash_satnav')], 'cla markaz'); k = s.mm('lcd_dash_animated'); i = np.flatnonzero(k); l = comps(s.P[i]); [tekis(s.P[i[l == j]], f'cla panel {j}') for j in range(l.max() + 1)]
    s = xom9('vaz'); tekis(s.P[s.M == 11] + np.array([0, .03, 0]), 'vaz panel')
    for car, M_, R in (('han', 23, dict(panel=(.19, .378, .497, .569), markaz=(.18, .356, .3875, .492))), ('u9', 16, dict(panel=(.005, .645, .43, .6875), markaz=(.02, .135, .15, .425)))):
        s = xom9(car); u = s.UV.mean(1)
        for n, (u0, u1, v0, v1) in R.items():
            k = (s.M == M_) & (u[:, 0] > u0) & (u[:, 0] < u1) & (u[:, 1] > v0) & (u[:, 1] < v1)
            if k.any(): tekis(s.P[k], f'{car} {n}'); q = s.UV[k].reshape(-1, 2); print('   uv', q.min(0).round(3), q.max(0).round(3))
    s = xom9('cobalt'); d = np.array([0, .065, 0])
    for o in (11, 67, 98): i = np.flatnonzero(s.O == o); l = comps(s.P[i]); n = np.bincount(l); [tekis(s.P[i[l == j]] + d, f'cobalt O{o} {j}') for j in np.argsort(-n)[:6]]
