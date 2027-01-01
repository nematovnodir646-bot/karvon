# to'qqiz yangi mashinani asl teksturasi bilan chizib ko'rish (embree). python korik9.py <mashina> <chiqish.jpg> [ko'rinishlar]
import sys, os, json, glob, numpy as np; sys.path.insert(0, 'tools/mash'); sys.path.insert(0, 'tools/mash')
from km import *; from PIL import Image; Image.MAX_IMAGE_PIXELS = None
Y9 = 'ish/work/yangi9/'
TXN = {'Image_0': 'gltf_embedded_0', 'Image_1': 'gltf_embedded_1'} # CLS: ichki nomlar
class Tx: # material -> rang manbai
    def __init__(s, car, mats):
        J = json.load(open(D + f'mt_{car}.json')); F = {}
        for p in glob.glob(Y9 + car + '/**/*', recursive=True):
            b, e = os.path.splitext(os.path.basename(p))
            if e.lower() in ('.png', '.jpg', '.jpeg', '.tga'): F.setdefault(b, p); b_ = b.split('.png')[0]; [F.setdefault(x, p) for x in (b_, b_.rsplit('_', 1)[0] if b_.rsplit('_', 1)[-1].isdigit() else b_) if not any(y in b.lower() for y in ('norm', 'rough', 'metallic', 'opacity'))]
        s.im, s.col = {}, np.zeros((len(mats), 3)); s.nom = {}
        for i, m in enumerate(mats):
            j = J.get(str(m), {}); s.col[i] = j.get('rang') or (.6, .6, .6); t = [q for q in j.get('tx', []) if not any(x in q[0].lower() for x in ('norm', 'rough', 'metallic', 'speculartint_', 'opacity'))]
            for n, _ in t[:1]:
                b = TXN.get(n, os.path.splitext(n)[0]); p = F.get(b) or F.get(n) or F.get(n.split('.png')[0]) or next((v for k, v in F.items() if k.startswith(b[:24]) and not any(x in k.lower() for x in ('norm', 'rough', 'metal', 'specular', 'material'))), None)
                if p: a = np.asarray(Image.open(p).convert('RGB'), 'f4') / 255; s.im[i] = np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype('f4'); s.nom[i] = os.path.basename(p)
    def rang(s, M, uv):
        c = s.col[M].copy()
        for i, a in s.im.items():
            k = np.flatnonzero(M == i)
            if len(k): H, W = a.shape[:2]; u = uv[k] % 1; c[k] = a[np.minimum(((1 - u[:, 1]) % 1 * H).astype(int), H - 1), np.minimum((u[:, 0] * W).astype(int), W - 1)]
        return c
def chiz(s, tx, eye, to, fov=32, W=960, H=540, R=None, ssaa=2, oyna=()): # oyna: tashlab o'tiladigan material raqamlari (R shunga mos tuzilgan bo'lsin)
    W, H = W * ssaa, H * ssaa; R = R or Ray(np.ascontiguousarray(s.P, 'f4')); o, d = cams(eye, to, fov, W, H); i, t, u, v = R.hit(o, d); h = i >= 0; im = np.zeros((W * H, 3)); im[:] = (.55, .62, .70); q = i[h]; w = np.stack([1 - u[h] - v[h], u[h], v[h]], 1)[:, :, None]; n = (s.N[q] * w).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n = np.where((n * d[h]).sum(1)[:, None] > 0, -n, n); uv = (s.UV[q] * w).sum(1); c = tx.rang(s.M[q], uv)
    L = np.array([.45, .8, .35]); L /= np.linalg.norm(L); rf = 2 * (n * -d[h]).sum(1)[:, None] * n + d[h]; sp = np.clip((rf * L).sum(1), 0, 1) ** 40; sky = np.clip(rf[:, 1] * .5 + .5, 0, 1); k = (.42 + .30 * n[:, 1]) + .65 * np.clip((n * L).sum(1), 0, 1); im[h] = c * k[:, None] + sp[:, None] * .18 + sky[:, None] * .035; im = im.reshape(H // ssaa, ssaa, W // ssaa, ssaa, 3).mean((1, 3)); return (np.clip(im, 0, 1) ** (1 / 2.0) * 255).astype(np.uint8)
def sel_idx(s, k): return s.sel(k)
