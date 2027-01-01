# yasa.py: qo'l to'plamining o'yin to'ri: qo'lqop (kaft), manjet, yeng. Natija: qism.pkl (nuqtalar, uv, og'irliklar, burma balandligi)
import sys; sys.path.insert(0, 'tools/qol')
from kiyim import *
AW = AH = 1024; UV0 = (.570273, .011054); UK = 4050 # kaft oroli: piksel = (uv-UV0)*UK + 6
YX = (806, 1020); YY = (6, 1018); MX = (6, 790); MY = (790, 1016) # yeng (x - aylana, y - bo'ylab), manjet (x - aylana, y - bo'ylab)
def sil(V, F, w, it, lam=.5): # og'irlikli Laplas
    A = qoshni(F, len(V))
    for _ in range(it): V = V + (w * lam)[:, None] * (A @ V - V)
    return V
def kaft(r, rho=None): # qo'lqop: tirnoqlar silliqlangan, qalinlik qo'shilgan. Natija: V (bog'lash fazosi), P0 (tinch holat, kaft o'qlari)
    F, FT = r['F'], r['FT']; W = r['Wk']; nm = r['nm']; PH = r['PH'] if rho is None else rho; P0 = r['P0']; wh = r['wH']; ok = np.isfinite(PH[:, 0]); use = ok & (wh > .02) & (P0[:, 0] > -.016); q = use[F].all(1); f, ft = F[q], FT[q]; u, i = np.unique(f, return_inverse=True); f = i.reshape(f.shape); tip = W[:, [nm.index('finger%d-3' % k) for k in range(1, 6)]].sum(1)[u]; mid = W[:, [nm.index('finger%d-2' % k) for k in range(1, 6)]].sum(1)[u]
    V = PH[u].copy(); R = P0[u].copy(); wt = np.clip(tip * 1.25 - .1, 0, 1)
    V, R = (sil(X, f, wt, 14) for X in (V, R)); V, R = (sil(X, f, np.full(len(u), .35), 2) for X in (V, R)); g = .0011 + .0016 * wt + .0004 * mid; V = V + normal(V, f) * g[:, None] * SGN; R = R + normal(R, f) * g[:, None] * SGN; return V, R, f, ft, u
SGN = -1 # kaft o'qlari chap qo'lda teskari (det -1)
def manjet(r, y, yq, hv): # bilak tasmasi: q - bilakdan masofa (manfiy - tirsak tomon)
    W, H = r['W'], r['H']; q = np.array([-.0755, -.0765, -.0740, -.066, -.056, -.046, -.0365, -.0345, -.026, -.017, -.0085, -.0065, .001, .008, .0140, .0150, .0138]); hh = np.array([-.0040, -.0012, .0010, .0011, .0010, .0010, .0010, .0026, .0028, .0028, .0026, .0010, .0010, .0009, .0009, -.0006, -.0032]); f = y.f; a = H[:, 0]
    x = q / .016; w = 1 / (1 + np.exp(-x)); t = f * (1 - w)[:, None] + a * w[:, None]; t /= np.linalg.norm(t, axis=1, keepdims=True); g = .016 * np.logaddexp(0, x); c = W + f * (q - g)[:, None] + a * g[:, None]; e1 = y.k - t * (t @ y.k)[:, None]; e1 /= np.linalg.norm(e1, axis=1, keepdims=True); e2 = np.cross(t, e1); n = 40; fi = np.arange(n) / n * 2 * np.pi; D = e1[:, None] * np.cos(fi)[None, :, None] + e2[:, None] * np.sin(fi)[None, :, None]; O = np.repeat(c, n, 0); D = D.reshape(-1, 3); far = np.zeros((len(q), n))
    for N in (yq, hv): # eng tashqi yuza: tashqaridan ichkariga otamiz
        i, tf, _, _ = N.otib(O + D * .075, -D); d = np.where((i >= 0) & (tf < .075), .075 - tf, 0).reshape(len(q), n); far = np.maximum(far, d)
    qd = np.abs(q[:, None] - q[None]); ad = np.abs(np.angle(np.exp(1j * (fi[:, None] - fi[None])))); m = (far[None] - (.42 * qd)[:, :, None]).max(1); m = (m[:, None] - .030 * (1 - np.cos(ad))[None]).max(2); m = np.maximum(nd.gaussian_filter(m, (1.0, 1.6), mode=('nearest', 'wrap')), m - .0002); R = m + hh[:, None] + .0009; P = O + D * R.reshape(-1, 1); return q, fi, P.reshape(len(q), n, 3)
def og(r, y, V): # tana nuqtalarining suyak og'irliklari: [yelka, bilak, kaft], buralish ulushi t
    d = V @ y.u; s = np.where((V - y.E) @ (y.u + y.f) < 0, d, y.Lu + (V - y.E) @ y.f); a = np.clip((s - y.Lu + .050) / .100, 0, 1); wf = a * a * (3 - 2 * a); return s, 1 - wf, wf
def yasa(log=1):
    r = bog(); y = Yeng(r); H = r['H']; W = r['W']; V, R, f, ft, u = kaft(r); hv = W + V @ H.T
    # yo'nalishni tekshirish: normallar tashqariga
    n = normal(hv, f); c = hv - W - H[:, 0] * .05; print('kaft normal', (np.einsum('ij,ij->i', n, c) > 0).mean().round(2)) if log else 0
    s1 = y.Lu + y.L2 - .020; sh = np.linspace(-.045, s1, 1012 * 2 // 2); fh = np.arange(428) / 428 * 2 * np.pi; Hs = burma_h(y, sh, fh, burmalar(y)); Hs *= (1 - np.clip((sh - (s1 - .052)) / .018, 0, 1))[:, None] * .97 + .03
    # yeng: koz tomoni aniqlanadi, chok pastda
    m = (y.E + y.W) / 2; eye = -np.array([-.003, -.250, -.185]); d = nz(eye - m); _, t, e1, e2 = y.oq([y.Lu + y.L2 * .5]); fk = np.arctan2(d @ e2[0], d @ e1[0]); f0 = fk + np.pi; NR, NF = 46, 30; sl = np.concatenate([np.linspace(-.045, y.Lu - .055, 13)[:-1], np.linspace(y.Lu - .055, s1, NR - 12)]); fl = f0 + np.arange(NF + 1) / NF * 2 * np.pi
    def hq(s, f, sm=2.2): h = nd.gaussian_filter(Hs, sm, mode=('nearest', 'wrap')); h = np.concatenate([h, h[:, :1]], 1); return nd.map_coordinates(h, [(s - sh[0]) / (sh[1] - sh[0]), (f % (2 * np.pi)) / (2 * np.pi) * 428], order=1, mode='nearest')
    ss, ff = np.meshgrid(sl, fl, indexing='ij'); Ps = y.nuq(ss.ravel(), ff.ravel(), hq(ss.ravel(), ff.ravel())); Fs = yuzlar(NR, NF + 1, 0); us = np.stack([YX[0] + (ff - f0) / (2 * np.pi) * (YX[1] - YX[0]), YY[0] + (ss + .045) / (s1 + .045) * (YY[1] - YY[0])], -1).reshape(-1, 2)
    ny = Nur(Ps[uch(Fs)]); nh = Nur(hv[uch(f)]); q, fi, Pm = manjet(r, y, ny, nh); nq, nf = Pm.shape[:2]; f1 = np.argmin(np.abs(np.angle(np.exp(1j * (fi - (fk + np.pi)))))); idx = (f1 + np.arange(nf + 1)) % nf; Pm = Pm[:, idx].reshape(-1, 3); Fm = yuzlar(nq, nf + 1, 0); L = np.concatenate([[0], np.cumsum(np.maximum(np.abs(np.diff(q)), .0012))]); um = np.stack(np.meshgrid(MX[0] + np.arange(nf + 1) / nf * (MX[1] - MX[0]), MY[0] + L / L[-1] * (MY[1] - MY[0])), -1).reshape(-1, 2)
    uh = (r['uv'] - UV0) * UK + 6 # kaft uv pikselda (yuz bo'yicha)
    wh = np.clip(r['wH'][u] + 0, 0, 1); wf = 1 - wh
    out = dict(r=r, y=y, kaft=dict(V=hv, L=V, R=R, F=f, U=uh[ft], u=u, w=wh), yeng=dict(V=Ps, F=Fs, U=us, g=hq(ss.ravel(), ff.ravel()), s=ss.ravel(), f=ff.ravel(), sh=sh, fh=fh, Hs=Hs, f0=f0, fk=fk, s1=s1), manjet=dict(V=Pm, F=Fm, U=um, q=np.repeat(q, nf + 1), nf=nf, L=L, qq=q)); return out
if __name__ == '__main__':
    import time; t0 = time.time(); o = yasa(); print(round(time.time() - t0, 1), 's', {k: (len(o[k]['V']), len(o[k]['F']) * 2) for k in ('kaft', 'yeng', 'manjet')}); pickle.dump({k: v for k, v in o.items() if k != 'y'}, open(S + '/work/qol/qism.pkl', 'wb'))
    from PIL import Image
    P, N, C = [], [], []
    for k, c in (('kaft', (.05, .05, .055)), ('manjet', (.02, .16, .17)), ('yeng', (.05, .07, .13))): V, F = o[k]['V'], o[k]['F']; n = normal(V, F); T = uch(F); P.append(V[T]); N.append(n[T]); C.append(np.tile(c, (len(T), 1)))
    from u2 import silq
    r = o['r']; a, b = silq(r['c'], r['dr'], r['rho'], .10); P.append(a @ r['H'].T + r['W']); N.append(b @ r['H'].T); C.append(np.tile([.02, .02, .02], (len(a), 1))); P, N, C = np.concatenate(P), np.concatenate(N), np.concatenate(C); W = r['W']; eye = np.array([.063, .265, .185]); im = []; m = W + [.02, .0, .0]
    for e, t, fo in ((eye, m, 38), (eye + [.05, 0, 0], m + [.05, .01, 0], 24), (m + [-.15, .15, -.35], m, 40), (m + [-.45, .12, .20], m, 40), (m + [.05, .40, .05], m, 40), (m + [.35, .1, -.1], m, 40)): im.append(rasm(P, N, C, e, t, fo, 560, 460, gl=.12, amb=.7))
    Image.fromarray(np.concatenate([np.concatenate(im[i:i + 3], 1) for i in (0, 3)])).save(S + '/shots/qol9.jpg', quality=92)
