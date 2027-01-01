# korik.py: tekshiruv rasmi (embree nurlari): P,N,C - uchburchaklar (n,3,3), rang (n,3) yoki (n,3,3)
import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
class Nur:
    def __init__(s, P): s.P = np.ascontiguousarray(P, 'f4'); s.sc = rs.EmbreeScene(); s.m = TriangleMesh(s.sc, s.P)
    def otib(s, O, D, far=None): r = s.sc.run(np.ascontiguousarray(O, 'f4'), np.ascontiguousarray(D, 'f4'), output=1); return r['primID'], r['tfar'], r['u'], r['v']
def rasm(P, N, C, eye, to, fov, W=800, H=600, ss=2, R=None, sun=(-.35, .8, -.45), up=(0, 1, 0), bg=(.62, .66, .70), amb=.45, gl=.25):
    R = R or Nur(P); eye = np.array(eye, float); f = np.array(to, float) - eye; f /= np.linalg.norm(f); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); w, h = W * ss, H * ss; t = np.tan(np.radians(fov) / 2)
    x, y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); D = f + r * (x.ravel()[:, None] * t * w / h) + u * (y.ravel()[:, None] * t); D /= np.linalg.norm(D, axis=1, keepdims=True); O = np.tile(eye, (len(D), 1))
    i, tf, a, b = R.otib(O, D); o = np.tile(np.array(bg, float), (len(D), 1)); k = np.where(i >= 0)[0]; j = i[k]; a = a[k][:, None]; b = b[k][:, None]; n = N[j, 0] * (1 - a - b) + N[j, 1] * a + N[j, 2] * b; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; d = D[k]; q = (n * d).sum(1) > 0; n[q] *= -1
    c = C[j] if C.ndim == 2 else C[j, 0] * (1 - a - b) + C[j, 1] * a + C[j, 2] * b; p = O[k] + d * tf[k][:, None] + n * .0004; s = np.array(sun, float); s /= np.linalg.norm(s); sh = R.otib(p, np.tile(s, (len(p), 1)))[0] < 0; nl = np.clip(n @ s, 0, 1) * sh; hh = s - d; hh /= np.linalg.norm(hh, axis=1, keepdims=True); sp = np.clip((n * hh).sum(1), 0, 1) ** 40 * sh * gl
    ao = np.ones(len(p)); rng = np.random.default_rng(1); m = 6; ao[:] = 0
    for _ in range(m): v = rng.normal(size=(len(p), 3)); v /= np.linalg.norm(v, axis=1, keepdims=True); v = v + n; v /= np.linalg.norm(v, axis=1, keepdims=True); ii, tt, _, _ = R.otib(p, v); ao += ((ii < 0) | (tt > .15)) / m
    col = c * (amb * (.7 + .3 * n[:, 1]) * (.15 + .85 * ao) + .95 * nl)[:, None] + sp[:, None]; o[k] = np.clip(col, 0, 1); o = o.reshape(h, w, 3).reshape(H, ss, W, ss, 3).mean((1, 3)); return (np.clip(o, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
def normal(V, F): # yuzaga mutanosib silliq normallar (F: uch yoki to'rtburchak)
    n = np.zeros_like(V); F = np.asarray(F); T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for k in range(3): np.add.at(n, T[:, k], g)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def uch(F): F = np.asarray(F); return F if F.shape[1] == 3 else np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
