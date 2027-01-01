# Chiron orqa qismi: asl modeldagi noto'g'ri joylar o'rniga yangi qismlar (chiroq chizig'i, EB, raqam ushlagichi, mo'ri quvurlari, diffuzor)
from km import *; from yasa import *; from sinf import comps
from scipy.ndimage import gaussian_filter
YB = .634 # chiroq chizig'i balandligi
def egri(z): z = np.asarray(z, 'f8'); return -2.2475 + .232 * z ** 2 + .045 * z ** 4 # chiroqning orqaga bukilishi (asl modeldan)
def yangi(P, cls): P = np.asarray(P, 'f4'); return Soup(P, silliq(P, 34).astype('f4'), np.zeros((len(P), 3, 2), 'f4'), np.zeros(len(P), 'i4'), np.zeros(len(P), 'i4'), ['K:' + cls], ['K:' + cls])
def tuzat(s):
    cen = s.P.mean(1); N = Qur(); bak = cen[:, 0] < -1.5
    s = s.sel(~(s.om('Cube.028_Cube.030', 'Plane.014_Plane.020', 'Cube.029_Cube.031', 'Icosphere', 'Icosphere.001'))) # ortiqcha EB va qo'pol chiroq olib tashlanadi
    # 1) chiroq chizig'i: qora uyacha, ikki metall lab, LED tasma
    z = np.linspace(-.795, .795, 61); pt = np.stack([egri(z), np.full(len(z), YB), z], 1); c = lambda p: np.array(p, 'f8')
    N(sweep(pt, 1., prof=c([(-.034, -.015), (.004, -.0215), (.0125, -.0195), (.0135, -.012), (.0135, .012), (.0125, .0195), (.004, .0215), (-.034, .015)])), 'GB')
    i = slice(1, -1); N(sweep(pt[i], 1., prof=c([(.008, -.0090), (.0165, -.0082), (.0185, -.004), (.0190, 0), (.0185, .004), (.0165, .0082), (.008, .0090)])), 'TL')
    for q in (1, -1): N(sweep(pt[i], 1., prof=c([(.010, .0102), (.0176, .0108), (.0176, .0136), (.010, .0150)][::q]) * c([1, q])), 'AL')
    for zz in (-.62, -.36, .36, .62): x = float(egri(zz)); N(rod((x + .02, YB, zz), (x + .13, YB - .004, zz * .985), .0085), 'MB')
    # 2) EB belgisi: chiroq bilan raqam orasida
    k = s.om('Cube.027_Cube.025'); p = s.P[k]; m = np.array([(p[..., a].min() + p[..., a].max()) / 2 for a in range(3)], 'f4'); f = .90; p = (p - m) * f; s.P[k] = p + np.array([m[0] - .0165, .5555, 0], 'f4')
    # 3) raqam ushlagichi (raqam x=-2.186, y=.443)
    N(box((-2.1625, .4425, 0), (.040, .1215, .530), rot('z', .08), .004), 'VO')
    # 4) mo'ri: ichi qorong'i, har uyachada ikkitadan quvur
    k = s.mm('exhaust'); e = s.P[k]; c0 = e.mean(1); sd = np.sign(c0[:, 2]); ax = np.stack([c0[:, 0], np.interp(c0[:, 0], [-2.27, -2.05], [.262, .245]), sd * np.interp(c0[:, 0], [-2.27, -2.05], [.146, .137])], 1); nn = s.N[k].mean(1); ich = (nn * (ax - c0)).sum(1) > 0; dp = c0[:, 0] - (-2.24 - .42 * (c0[:, 1] - .187)); ik = np.flatnonzero(k)[ich & (dp > .024)]
    s.mats = [*s.mats, 'K:VO']; s.M = s.M.copy(); s.M[ik] = len(s.mats) - 1
    for q in (1, -1):
        for zz in (.1035, .1805):
            a, b = np.array([-2.246, .2545, q * zz]), np.array([-2.10, .2500, q * zz * .985]); u = (b - a) / np.linalg.norm(b - a); N(cyl(a, b, .0355, n=30) - cyl(a - u * .01, b + u * .01, .0318, n=30), 'EX'); N(cyl(a + u * .030, b, .0322, n=24), 'VO')
    # 5) diffuzor: tirnoqlar tekislanadi, o'rniga tik qirralar
    k = np.flatnonzero(s.mm('black_fuel_tank.004') & (s.P.mean(1)[:, 0] < -1.5)); d = s.P[k]; R = Ray(np.ascontiguousarray(d)); xs = np.arange(-2.26, -1.735, .01); zs = np.arange(-.83, .831, .01); X, Z = np.meshgrid(xs, zs, indexing='ij'); i, t, _, _ = R.hit(np.stack([X, 0 * X, Z], -1).reshape(-1, 3), np.tile([0, 1., 0], (X.size, 1))); H = np.where(i >= 0, t, np.nan).reshape(X.shape); az = np.abs(zs)
    tir = np.zeros(len(zs), bool)
    for q, w in ((.30, .062), (.425, .052), (.57, .052), (.695, .048)): tir |= np.abs(az - q) < w
    for r in range(len(xs)):
        g = ~tir & np.isfinite(H[r])
        if g.sum() > 3: H[r] = np.interp(zs, zs[g], H[r][g])
        elif r: H[r] = H[r - 1]
    for r in range(len(xs) - 2, -1, -1): H[r] = np.where(np.isfinite(H[r]), H[r], H[r + 1])
    for r in range(1, len(xs)): H[r] = np.where(np.isfinite(H[r]), H[r], H[r - 1])
    H = gaussian_filter(H, (1.5, 2.)); from scipy.interpolate import RegularGridInterpolator as RG; hf = RG((xs, zs), H, bounds_error=False, fill_value=None); h = hf(d[..., [0, 2]].reshape(-1, 2)).reshape(-1, 3); out = np.abs(d[..., 2]) > .235; low = out & (d[..., 1] < h - .003); print('tirnoq nuqtalari', int(low.sum())); d[..., 1] = np.where(low, h, d[..., 1]).astype('f4'); s.P[k] = d; s.N = s.N.copy(); s.N[k] = silliq(d, 50)
    ok = np.ones(len(s.P), bool); a = np.linalg.norm(np.cross(d[:, 1] - d[:, 0], d[:, 2] - d[:, 0]), axis=1); ok[k[a < 1e-9]] = False
    for q in (1, -1):
        for zz, xe in ((.318, -2.212), (.445, -2.205), (.572, -2.168), (.700, -2.098)):
            x = np.linspace(xe, -1.80, 26); hh = hf(np.stack([x, np.full(26, q * zz)], 1)); top = np.stack([x, hh + .008], 1); xb = np.linspace(-1.86, xe + .050, 14); bot = np.stack([xb, .1155 + (xb + 1.86) / (xe + .05 + 1.86) * .012], 1); y1 = bot[-1, 1]; r = .030; arc = np.array([[xe + .05 - r * np.sin(t) * .9, y1 + r * (1 - np.cos(t))] for t in np.linspace(.2, 1.35, 6)]); N(at(prism(np.concatenate([top, bot, arc]), .0085), np.eye(3), (0, 0, q * zz)), 'GB')
    s = s.sel(ok)
    # 6) dvigatel qopqog'idagi yozuv teshikka sig'adigan qilib kichraytiriladi
    k = s.om('Text.002_Text.001'); p = s.P[k]; w = np.sign(p.mean(1)[:, 2]); f = .64
    for q in (1, -1): j = w == q; v = p[j].reshape(-1, 3); a0 = v[v[:, 0].argmin()].copy(); a0[2] = (v[:, 2].min() + v[:, 2].max()) / 2; p[j] = (p[j] - a0) * f + a0 + np.array([-.012, .001, 0], 'f4')
    # o'ng tomondagi yozuv asl modelda ko'zgu bo'lib qolgan: o'z tekisligida, yozuv yo'nalishi bo'yicha qayta aks ettiriladi
    j = w > 0; v = p[j].reshape(-1, 3).astype('f8'); m = v.mean(0); d = np.linalg.svd(v - m, full_matrices=False)[2][0]; e = (v - m) @ d; o = (e.min() + e.max()) / 2; aks = lambda x, o=0: x - 2 * ((x @ d) - o)[..., None] * d
    p[j] = (aks(p[j] - m, o) + m).astype('f4')[:, [0, 2, 1]]; s.N = s.N.copy(); n = s.N[k]; n[j] = aks(n[j]).astype('f4')[:, [0, 2, 1]]; s.N[k] = n; print('yozuv yonalishi', d.round(3), 'uch', int(j.sum()), int((~j).sum()))
    s.P[k] = p; P, C, _ = N.soup(); from sinf import NOM; return cat(s, *[yangi(P[C == c], NOM[c]) for c in np.unique(C)])
if __name__ == '__main__':
    from PIL import Image; s = tuzat(norm('chiron')); s = s.sel(s.P.mean(1)[:, 0] < -.45); pal = {'NAVY': (.10, .13, .45), 'BLUE.002': (.1, .35, .9), 'ENGINE': (.5, .5, .52), 'WHITE.002': (1, 1, 1), 'exhaust': (.6, .6, .62), 'black': (.07, .07, .075), 'black_fuel_tank.004': (.10, .10, .11), 'GRILL.004': (.2, .2, .2), 'silver_door_strip.004': (.9, .9, .9), 'K:CF': (.12, .12, .13), 'K:GB': (.03, .03, .03), 'K:TL': (1, .05, .04), 'K:AL': (.7, .7, .7), 'K:MB': (.07, .07, .07), 'K:EX': (.75, .72, .68), 'K:EI': (.03, .025, .02)}
    col = np.array([pal.get(str(m), (.25, .25, .25)) for m in s.mats]); R = Ray(s.P); S = 'ish/shots/'
    v = [((-7.2, 1.55, 0), (-1.9, .55, 0), 17), ((-4.6, .75, 1.9), (-2.05, .45, .25), 26), ((-3.7, .60, -.35), (-2.2, .40, -.18), 34), ((-3.4, .10, 1.0), (-2.05, .24, .36), 34)]; ims = [shade(s, col, e, t, f, 1100, 640, R=R, ssaa=2, ao=6) for e, t, f in v]; Image.fromarray(np.vstack([np.hstack(ims[:2]), np.hstack(ims[2:])])).save(S + 'orqa_yangi.png'); print(len(s.P))
