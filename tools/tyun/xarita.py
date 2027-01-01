# Kuzovning pastki tashqi yuzasi xaritasi: old va orqa bamper - qutb koordinatasida (burchak x balandlik), yonlar - (x x balandlik)
from qanot import *
from scipy.ndimage import maximum_filter1d as mx, minimum_filter1d as mn
class Past:
    def __init__(s, m, dy=.008):
        s.m = m; s.ks = ('kuzov', 'detal'); P = m.tri('kuzov', 'detal').reshape(-1, 3); s.ymin = float(P[:, 1].min()); s.dy = dy; s.Y = np.arange(s.ymin - .01, s.ymin + .52, dy); s.xf, s.xo = m.wx; s.rf, s.ro = (m.arka[a][1] for a in (0, 1))
        s.cf = s.xf - .10; s.cr = s.xo + .10 # qutb markazlari
        s.old = s.qutb(s.cf, 1); s.orqa = s.qutb(s.cr, -1)
    def nur(s, c, yon, th, y): # burchak th (0 = to'g'ri oldinga/orqaga, 90 = yonga), y -> masofa (markazdan)
        th, y = np.broadcast_arrays(np.asarray(th, 'f8'), np.asarray(y, 'f8')); d = np.stack([np.cos(th) * yon, np.zeros(th.shape), np.sin(th)], -1); R0 = 2.4; o = d * R0 + np.stack([np.full(th.shape, c), y, np.zeros(th.shape)], -1); t = s.m.ot(o.reshape(-1, 3), -d.reshape(-1, 3), s.ks).reshape(th.shape); return np.where(np.isfinite(t) & (t < R0), R0 - t, np.nan)
    def qutb(s, c, yon, n=121):
        th = np.radians(np.linspace(0, 88, n)); R = s.nur(c, yon, th[:, None], s.Y[None]); return dict(c=c, yon=yon, th=th, R=R)
    def oxir(s, q): # g'ildirak arkasi boshlanadigan burchak
        a = 0 if q['yon'] > 0 else 1; r = s.rf if a == 0 else s.ro; xa = s.m.wx[a] + q['yon'] * r; X = q['c'] + q['yon'] * np.nanmax(q['R'], 1) * np.cos(q['th']); return xa, X
    def past(s, q, ich=.10, tepa=.30): # har burchakda: pastki chet y, shu yerdagi eng tashqi masofa
        R = q['R']; k = s.Y < s.ymin + tepa + .02; E = np.nanmax(np.where(k, R, np.nan), 1); ok = R > (E - ich)[:, None]; j = np.argmax(ok, 1); return s.Y[j], E, j
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    IM = []
    for n in sys.argv[2:]:
        m = Mash(n, yalang=True); p = Past(m); im = Image.new('RGB', (1500, 330), 'white'); d = ImageDraw.Draw(im); d.text((5, 5), f'{n} ymin {p.ymin:.3f}', fill=(0, 0, 0))
        for i, q in enumerate((p.old, p.orqa)):
            yb, E, j = p.past(q); xa, X = p.oxir(q); x0 = 20 + i * 740; g = np.degrees(q['th']); R = q['R']; a = np.clip((R - (np.nanmax(R, 1, keepdims=True) - .30)) / .30, 0, 1); a = np.where(np.isnan(a), 0, a); pic = Image.fromarray((np.stack([a * 255, a * 200, 255 - a * 200], -1)).astype(np.uint8).transpose(1, 0, 2)[::-1]).resize((700, 300)); im.paste(pic, (x0, 25)); h = lambda y: 325 - (y - p.Y[0]) / (p.Y[-1] - p.Y[0]) * 300; e = int(np.argmax(X * q['yon'] < xa * q['yon'])); 
            for t in range(120): d.line([x0 + t / 120 * 700, h(yb[t]), x0 + (t + 1) / 120 * 700, h(yb[t + 1])], fill=(0, 0, 0), width=2)
            d.line([x0 + e / 120 * 700, 25, x0 + e / 120 * 700, 325], fill=(255, 0, 0), width=2)
            for y in (.1, .2, .3, .4, .5): d.line([x0 - 6, h(y), x0 + 700, h(y)], fill=(120, 120, 120)); d.text((x0 - 18, h(y) - 6), f'{y}', fill=(0, 0, 0))
            if i: [d.ellipse([x0 + np.degrees(np.arctan2(z, -(x - p.cr))) / 88 * 700 - 5, h(y) - 5, x0 + np.degrees(np.arctan2(z, -(x - p.cr))) / 88 * 700 + 5, h(y) + 5], outline=(0, 160, 0), width=3) for x, y, z in EX.get(n, ())]
            print(n, ('old', 'orqa')[i], 'oxir burchak', round(float(g[e]), 1), 'yb', yb[:e:10].round(3), 'R', E[:e:10].round(2))
        IM.append(np.asarray(im))
    Image.fromarray(np.concatenate(IM)).save(W + sys.argv[1])
