# Tez ko'rish: numba rasterizator, studiya aksi bilan (shakl sifatini baholash uchun)
import numpy as np, numba as nb
from PIL import Image
@nb.njit(cache=True)
def rast(S, Z, F, A, W, H, zb, out):
    for k in range(len(F)):
        a, b, c = F[k]; x0, y0, x1, y1, x2, y2 = S[a, 0], S[a, 1], S[b, 0], S[b, 1], S[c, 0], S[c, 1]; d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-9: continue
        for py in range(max(0, int(min(y0, y1, y2))), min(H - 1, int(max(y0, y1, y2)) + 1) + 1):
            for px in range(max(0, int(min(x0, x1, x2))), min(W - 1, int(max(x0, x1, x2)) + 1) + 1):
                u = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / d; v = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / d; w = 1 - u - v
                if u < -1e-5 or v < -1e-5 or w < -1e-5: continue
                z = u * Z[a] + v * Z[b] + w * Z[c]
                if z >= zb[py, px]: continue
                zb[py, px] = z
                for i in range(A.shape[1]): out[py, px, i] = u * A[a, i] + v * A[b, i] + w * A[c, i]
def view(meshes, eye, tgt, fov=26, W=800, H=420, ss=2):
    W0, H0 = W, H; W *= ss; H *= ss; eye, tgt = np.array(eye, float), np.array(tgt, float); f = tgt - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); sc = H / 2 / np.tan(np.radians(fov) / 2); zb = np.full((H, W), 1e9); out = np.zeros((H, W, 9), np.float32)
    for V, N, AO, F, mid in meshes: q = V - eye; z = q @ f; S = np.stack([W / 2 + q @ r / z * sc, H / 2 - q @ u / z * sc], 1); A = np.column_stack([V, N, AO, np.full(len(V), mid), z]).astype(np.float32); rast(S.astype(np.float64), z.astype(np.float64), F.astype(np.int64), A, W, H, zb, out)
    hit = zb < 1e8; P = out[..., :3]; N = out[..., 3:6]; N = N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9); return dict(P=P, N=N, ao=out[..., 6], mid=out[..., 7], hit=hit, eye=eye, W0=W0, H0=H0, ss=ss)
def studio(D): # aks yo'nalishi bo'yicha studiya chiroqlari
    y = D[..., 1]; az = np.arctan2(D[..., 2], D[..., 0]); s = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); c = .10 + .25 * s(-.1, .7, y); box = s(.62, .66, y) * (1 - s(.93, .96, y)) * 2.0; hz = s(.03, .07, y) * (1 - s(.23, .30, y)) * .95; return np.where(y < 0, .07 + .10 * s(-.5, 0, y), c + box + hz * (.6 + .4 * np.cos(az * 2)))
def shade(g, M, info, col=(.62, .03, .03)):
    P, N, hit = g['P'], g['N'], g['hit']; V = P - g['eye']; V /= np.linalg.norm(V, axis=-1, keepdims=True) + 1e-9; R = V - 2 * (V * N).sum(-1, keepdims=True) * N; nv = np.clip(-(V * N).sum(-1), 0, 1); Fr = .04 + .96 * (1 - nv) ** 5; L = np.array([.4, .8, .45]); df = np.clip(N @ L, 0, 1) * .8 + .35 * (N[..., 1] * .5 + .5); body = g['mid'] < .5; m = M.astype(np.float32) / 255; i = info; W, H = i['W'], i['H']
    def tx(u, v): return m[np.clip(v.astype(int), 0, H - 1), np.clip(u.astype(int), 0, W - 1)]
    az = np.abs(P[..., 2]); S = tx((P[..., 0] - i['x0']) / i['px'], np.clip((i['y1'] - P[..., 1]) / i['px'], 0, i['hs'] - 1)); Tt = tx((P[..., 0] - i['x0']) / i['px'], i['hs'] + np.clip(az / i['px'], 0, i['ht'] - 1)); vf = i['hs'] + i['ht'] + np.clip((i['y1'] - P[..., 1]) / i['pf'], 0, i['hf'] - 1); Fm = tx(np.clip(az / i['pf'], 0, W // 2 - 1), vf); Re = tx(W // 2 + np.clip(az / i['pf'], 0, W // 2 - 1), vf); one = np.array([1, 1, 1, 1.])
    nz, ny, nx = np.abs(N[..., 2]), N[..., 1], N[..., 0]; liner = np.zeros(nx.shape, bool)
    for wx, wy, ra, zi in info.get('wells', []): liner |= (np.hypot(P[..., 0] - wx, P[..., 1] - wy) < ra + .004) & (az > zi - .02)
    a = S; S = np.where((nz > .45)[..., None], S, one); S[..., 2] = np.where(az > .5, a[..., 2], 1); Tt = np.where((ny > .28)[..., None], Tt, one); a = Fm; Fm = np.where(((nx > .18) & (P[..., 0] > 0))[..., None], Fm, one); Fm[..., 2] = np.where(P[..., 0] > 1.2, a[..., 2], 1); a = Re; Re = np.where(((nx < -.18) & (P[..., 0] < 0))[..., None], Re, one); Re[..., 2] = np.where(P[..., 0] < -1.2, a[..., 2], 1); q = np.minimum(np.minimum(S, Tt), np.minimum(Fm, Re)); C = np.array(col)[None, None] * df[..., None]; blk = np.array([.012, .012, .014]); C = np.where((q[..., 2] < .5)[..., None], blk * (1 + df[..., None]), C); C = np.where((q[..., 0] < .5)[..., None], np.array([.01, .014, .018]), C); C = np.where((q[..., 3] < .5)[..., None], np.where((P[..., 0] > 0)[..., None], np.array([.75, .8, .85]), np.array([.7, .02, .02])), C); C = np.where((q[..., 1] * .064 < .0028)[..., None], C * .05, C); C = np.where((liner | ((ny < -.6) & (P[..., 1] < .4)))[..., None], blk, C); q = np.where(liner[..., None], 0, q); C = np.where(body[..., None], C, np.array([.05, .05, .055]) * df[..., None]); refl = studio(R) * Fr * np.where(body & (q[..., 2] >= .5), 1, .3); X = (C * 1.0 + refl[..., None] * 1.25) * g['ao'][..., None] ** .8; gnd = np.array([.42, .43, .45]); X = np.where(hit[..., None], X, gnd); X = np.clip(X / (1 + X * .15), 0, 1) ** (1 / 2.2); s = g['ss']; X = X.reshape(g['H0'], s, g['W0'], s, 3).mean((1, 3)); return (X * 255).astype(np.uint8)
def cyl(cx, cy, z0, z1, r, n=40):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); a = np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1); V = np.concatenate([np.column_stack([a, np.full(n, z0)]), np.column_stack([a, np.full(n, z1)]), [[cx, cy, z0]], [[cx, cy, z1]]]); F = []; 
    for i in range(n): j = (i + 1) % n; F += [(i, j, n + i), (j, n + j, n + i), (2 * n, i, j), (2 * n + 1, n + j, n + i)]
    N = np.concatenate([np.column_stack([np.cos(t), np.sin(t), np.zeros(n)])] * 2 + [[[0, 0, -1.]], [[0, 0, 1.]]]); return V, N, np.ones(len(V)), np.array(F), 1
def sheet(name, B, mesh, M, info, sp, out, col=(.55, .02, .02)):
    v, n, ao, f = mesh; ms = [(v, n, ao, f, 0)]
    for (wx, wy, ra, zi), w in zip(sp['wells'], sp['tyre']): ms += [cyl(wx, w[0], w[1] - w[2], w[1], w[0]), cyl(wx, w[0], -w[1], -w[1] + w[2], w[0])]
    c = [0, .5, 0]; c = [0, .62, 0]; V = [view(ms, (6.2, 1.5, 5.2), c, 36, 560, 330), view(ms, (-6.2, 1.9, 5.0), c, 36, 560, 330), view(ms, (0.0, .75, 9.5), c, 28, 560, 330)]; I = [shade(g, M, info, col) for g in V]; im = np.concatenate(I, 1); Image.fromarray(im).save(out)
