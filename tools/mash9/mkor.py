# materiallar (yoki obyektlar) xaritasi: har biri o'z rangida, yonida ro'yxati. python mkor.py <mashina> <M|O> <chiqish.jpg> [tashqi|orqa|ichki|...] [--yo'q 1,2,3] [--faqat 4,5]
import sys; sys.path.insert(0, 'tools/mash9'); from sinf9 import *; from PIL import Image, ImageDraw, ImageFont
V9 = dict(old=((4.3, 1.25, 2.2), (.9, .55, 0), 36), orqa=((-4.4, 1.35, 2.3), (-.9, .55, 0), 36), yon=((0, .9, 6.2), (0, .65, 0), 40), tepa=((.01, 6.4, 0), (0, 0, 0), 44), oldi=((6.2, .8, 0), (0, .6, 0), 26), orqasi=((-6.2, .9, 0), (0, .65, 0), 26), tag=((.01, -4, 0), (0, 0, 0), 60), fara=((2.9, .85, 1.5), (1.75, .6, .6), 34), fonar=((-3.0, .95, 1.5), (-1.95, .7, .55), 36))
def rasm(s, kind, views, out, W=900, H=560):
    X = s.M if kind == 'M' else s.O; nm = s.mats if kind == 'M' else s.objs; pal = palette(max(len(nm), 8)); R = Ray(np.ascontiguousarray(s.P, 'f4')); ims = []
    for e, t, f in views:
        i, _, _, _ = R.hit(*cams(e, t, f, W // 3, H // 3)); q = X[i[i >= 0]]; n = np.bincount(q, minlength=len(nm)); im = Image.fromarray(shade(s, pal[X], e, t, f, W, H, R=R, ssaa=2)); L = Image.new('RGB', (230, H), (20, 20, 24)); d = ImageDraw.Draw(L); y = 4
        for j in np.argsort(-n):
            if n[j] < 1 or y > H - 12: break
            d.rectangle((4, y, 16, y + 10), fill=tuple(int(c ** (1 / 1.6) * 255) for c in pal[j])); d.text((20, y - 1), f'{j} {str(nm[j])[-26:]} {n[j]}', fill=(235, 235, 235)); y += 13
        ims.append(np.concatenate([np.asarray(im), np.asarray(L)], 1))
    k = 2 if len(ims) > 1 else 1; ims += [np.zeros_like(ims[0])] * (-len(ims) % k); Image.fromarray(np.concatenate([np.concatenate(ims[i:i + k], 1) for i in range(0, len(ims), k)], 0)).save(out, quality=88)
if __name__ == '__main__':
    a = sys.argv[1:]; car, kind, out = a[:3]; yo = [int(x) for x in a[a.index('--yoq') + 1].split(',')] if '--yoq' in a else []; fq = [int(x) for x in a[a.index('--faqat') + 1].split(',')] if '--faqat' in a else None; fo = [int(x) for x in a[a.index('--obj') + 1].split(',')] if '--obj' in a else None
    s = xom9(car); k = ~np.isin(s.M, yo); k &= np.isin(s.M, fq) if fq else True; k &= np.isin(s.O, fo) if fo else True; s = s.sel(k); vs = [V9[x] for x in a[3:] if x in V9]
    for x in a[3:]:
        if x.startswith('@'): q = [float(y) for y in x[1:].split(',')]; vs.append((q[:3], q[3:6], q[6]))
    rasm(s, kind, vs or [V9['old'], V9['orqa']], out)
