# bogla.py: butun chap qo'l bog'lash holatida (rul to'g'ri, qo'l gardishda): nuqtalar yelka boshidan, mashina o'qlarida, metrda
import sys; sys.path.insert(0, 'tools/qol')
from turish import *; from yeng import Qol, ramka, holat
def burma(q, K, S0, E, W, H): # bilakning buralishi: tinch holatdagi kaft-bilak munosabatidan
    A0, B0 = ramka(q.S, q.E, q.W); A1, B1 = ramka(S0, E, W); n0 = B0.T @ K.F[2]; n1 = B1.T @ H[:, 2]; b0 = B0.T @ K.F[1]; b1 = B1.T @ H[:, 1]; ang = lambda v: np.arctan2(v[2], v[1]); d = lambda x: (x + np.pi) % (2 * np.pi) - np.pi; return d(ang(n1) - ang(n0)), d(ang(b1) - ang(b0))
def bogla(rho=.0178, log=True):
    r = tayyor(rho, log); K = r['K']; q = Qol(); S0, E, W, H = holat(); o = S0.copy(); S0, E, W = S0 - o, E - o, W - o; t1, t2 = burma(q, K, S0, E, W, H); tw = np.arctan2(np.sin(t1) + np.sin(t2), np.cos(t1) + np.cos(t2))
    if log: print('buralish', np.degrees([t1, t2, tw]).round(1))
    V = q.qoy(S0, E, W, tw); n = len(V); wh = np.zeros(n); wh[:] = K.W[:, :20].sum(1); PH = np.full((n, 3), np.nan); PH[r['u']] = r['P']; hw = W + np.nan_to_num(PH) @ H.T; k = wh > 0; V[k] = V[k] * (1 - wh[k])[:, None] + hw[k] * wh[k][:, None]
    # bilak bukilgan joyni silliqlash
    f = K.d['B']; w = wh + q.wF; ok = np.isfinite(PH[:, 0]) & (w > .9); fs = f[ok[f].all(1)]; A = qoshni(fs, n); z = np.clip(1 - np.abs(wh - .5) * 1.8, 0, 1) * ok; 
    for _ in range(6): V = V + (z * .5)[:, None] * (A @ V - V)
    A1, B1 = ramka(S0, E, W); t = np.clip((V - E) @ B1[:, 0] / np.linalg.norm(W - E), 0, 1); return dict(V=V, K=K, q=q, S=S0, E=E, W=W, H=H, tw=tw, wH=wh, wF=q.wF, wU=q.wU, wT=q.wT, t=t, F=f, FT=K.d['BT'], uv=K.d['T'], P0=K.V, PH=PH, cn=r['cn'])
if __name__ == '__main__':
    from PIL import Image; from u2 import silq
    r = bogla(); V, f = r['V'], r['F']; w = r['wH'] + r['wF'] + r['wU']; ok = np.isfinite(r['PH'][:, 0]) | (r['wU'] > .3); f = f[((w[f] > .5) & ok[f]).all(1)]; N = normal(V, f); T = uch(f); c = np.tile([.8, .55, .45], (len(T), 1)); K = r['K']; H, W = r['H'], r['W']; a, b = silq(K.c, K.dr, K.rho, .12); a = a @ H.T + W; b = b @ H.T; P = np.concatenate([V[T], a]); N = np.concatenate([N[T], b]); C = np.concatenate([c, np.tile([.05, .05, .06], (len(a), 1))]); m = W + [0.02, 0, 0]
    im = [rasm(P, N, C, e, t, fo, 560, 460) for e, t, fo in ((m + [-.35, .30, .28], m, 40), (m + [-.2, .25, -.45], m, 40), (m + [-.45, .12, .20], m, 45), (m + [.0, .5, .05], m, 40), (m + [-.6, .5, .5], m * .6, 45), (m + [-.2, .2, -.9], m * .6, 45))]
    Image.fromarray(np.concatenate([np.concatenate(im[i:i + 3], 1) for i in (0, 3)])).save(S + '/shots/qol6.jpg', quality=90)
