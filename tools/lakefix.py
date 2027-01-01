# Ko'l chekkasi 62 m dan past bo'lgan joylarga tabiiy to'g'on-tepalik. usage: lakefix.py WORK
import sys, numpy as np
from scipy import ndimage as nd
from noise import fbm
W = sys.argv[1]; h = np.load(W + '/h2.npy').astype(np.float32); d = np.load(W + '/w2.npz'); lake, best = d['lake'], d['best']
edge = nd.binary_dilation(lake) & ~lake & (h <= 62.6) & ~d['river']; dl = nd.distance_transform_edt(~edge) * 4; do = nd.distance_transform_edt(~lake) * 4; di = nd.distance_transform_edt(lake) * 4
rng = np.random.default_rng(4); n = nd.gaussian_filter(rng.standard_normal(h.shape), 7); n = n / n.std()
w = np.clip((60 - dl) / 24, 0, 1); w = w * w * (3 - 2 * w); up = np.clip(do / 13, 0, 1); up = up * up * (3 - 2 * up); t = 61.6 + 2.9 * up + .45 * n * up; dn = np.clip(do - 20, 0, None); t = t - dn * .20 - np.clip(dn - 20, 0, None) * .12
nh = np.where(~lake, np.maximum(h, t * w + h * (1 - w)), np.maximum(h, (61.7 - .30 * di) * w + h * (1 - w))); nh = np.where(best < 6, h, nh); g = nd.gaussian_filter(nh, 1.1); m = np.clip((66 - dl) / 20, 0, 1) * (best > 9); nh = nh * (1 - m) + g * m
L, _ = nd.label(nh <= 62.0); k = L[(-1706 + 4096) // 4, (362 + 4096) // 4]; f = L == k; print('ko‘l', f.sum(), 'tashqarida', (f & ~lake).sum()); np.save(W + '/h2.npy', nh.astype(np.float32))
