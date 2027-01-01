# rul.py: har mashina rulining 9 va 3 soatdagi kesimi (rul o'qlarida: x oldinga, y tepaga, z o'ngga)
import sys, json; sys.path.insert(0, 'tools'); from pack import unpack
import numpy as np
from PIL import Image, ImageDraw
CARS = 'r8 m3 m4 agera svj t4 chiron mistral amg ghost brabus genesis mie laf f2 vaz cobalt han cla cls u9 rennsport huayra maybach'.split(); S = 'ish'
def och(A, M, k):
    z = A[k + '_i'].astype('i8'); d = np.cumsum(np.where(z & 1, -((z + 1) >> 1), z >> 1)); g = M.get('gr', [8e-5, -2.6]); return A[k + '_p'].reshape(3, -1).T * g[0] + g[1], A[k + '_w'] & 63, d.reshape(-1, 3)
def kesim(P, T, y0=0.): # y=y0 tekislik bilan kesishma: (n,2,2) kesmalar [x,z]
    Y = P[T][:, :, 1] - y0; q = (Y.min(1) < 0) & (Y.max(1) > 0); o = []
    for t, y in zip(P[T[q]], Y[q]):
        e = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (y[a] < 0) != (y[b] < 0): k = y[a] / (y[a] - y[b]); e.append(t[a][[0, 2]] + (t[b] - t[a])[[0, 2]] * k)
        if len(e) == 2: o.append(e)
    return np.array(o)
if __name__ == '__main__':
    im = Image.new('RGB', (1500, 900), (24, 24, 28)); dr = ImageDraw.Draw(im); R = {}
    for i, c in enumerate(CARS):
        A, M = unpack(f'game/data/{c}.png'); P, w, T = och(A, M, 'sw'); ox, oy = (i % 5) * 300, (i // 5) * 300; s = 700; f = lambda q: (ox + 60 + (q[1] + .26) * s * 1.0, oy + 250 - (q[0] + .12) * s); R[c] = (P, w, T, M); mn, mx = P.min(0), P.max(0)
        for y0, col in ((0, (255, 200, 60)), (.03, (90, 160, 255)), (-.03, (255, 90, 90))):
            for a, b in kesim(P, T, y0): dr.line([f(a), f(b)], fill=col)
        dr.text((ox + 6, oy + 4), f'{c} z {mn[2]:.3f}..{mx[2]:.3f} y {mn[1]:.3f}..{mx[1]:.3f}', fill=(255, 255, 255)); print(c, 'eye', np.round(M['eye'], 3), 'wc', np.round(M['wc'], 3), 'tilt', round(M['tilt'], 3), 'min', mn.round(3), 'max', mx.round(3))
    im.save(S + '/shots/qol4.png')
