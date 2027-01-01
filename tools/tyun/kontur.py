# past kontur: kuzovning xz tekisligidagi tashqi chizig'i (qavariq qobiq) va har balandlikdagi chuqurlik. Tashxis uchun rasm
import sys; from yuk import *; from scipy.spatial import ConvexHull; from PIL import Image, ImageDraw
def pastlik(m): # kuzovning eng past nuqtasi (g'ildirak va detalsiz)
    P = m.M['kuzov'][0]; return float(np.quantile(P[:, 1], .0005))
if __name__ == '__main__':
    for n in sys.argv[1:] or HAMMA:
        m = Mash(n); P = m.tri('kuzov', 'detal').reshape(-1, 3); y0 = P[:, 1].min(); im = Image.new('RGB', (1500, 700), 'white'); d = ImageDraw.Draw(im); X = lambda x: 750 + x * 290; Z = lambda z: 340 - z * 290
        for y, c in ((y0 + .03, (200, 60, 60)), (y0 + .08, (220, 140, 40)), (.25, (60, 160, 60)), (.35, (60, 90, 220)), (.5, (150, 150, 150))):
            # kesim: shu balandlikdagi eng tashqi nuqtalar (nurlar radial)
            a = np.linspace(-np.pi, np.pi, 721)[:-1]; o = np.stack([np.cos(a) * 4 , np.full(720, y), np.sin(a) * 4], 1); cxy = np.stack([np.clip(np.cos(a) * 3, -1.9, 1.9), np.full(720, y), np.zeros(720)], 1); v = cxy - o; L = np.linalg.norm(v, axis=1, keepdims=True); v /= L; t = m.ot(o, v, ('kuzov', 'detal')); p = o + v * np.where(np.isfinite(t), t, L[:, 0])[:, None]
            for i in range(720): q = p[i], p[(i + 1) % 720]; np.isfinite(t[i]) and np.isfinite(t[(i + 1) % 720]) and np.hypot(*(q[0] - q[1])[[0, 2]]) < .12 and d.line([X(q[0][0]), Z(q[0][2]), X(q[1][0]), Z(q[1][2])], fill=c, width=2)
        for a in (0, 1):
            r, _, w = m.ty[a]; z = m.zt[a]
            for s in (1, -1): d.rectangle([X(m.wx[a] - r), min(Z(s * z), Z(s * (z - w))), X(m.wx[a] + r), max(Z(s * z), Z(s * (z - w)))], outline=(0, 0, 0))
        d.text((10, 10), f'{n} ymin {y0:.3f} qizil +.03, sariq +.08, yashil .25, kok .35, kulrang .5', fill=(0, 0, 0)); im.save(W + f'kn_{n}.png'); print(n, 'ymin', round(float(y0), 3), 'kuzov', round(pastlik(m), 3))
