# Barg to'plamlari atlasi: har katak 512x512, albedo+alfa va normal+ao
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from concurrent.futures import ProcessPoolExecutor
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; C = 512; SS = 3; S = C * SS
def shape(kind):
    p = []
    if kind == 'chinor':
        for i in range(61):
            a = -math.pi * .5 + 2 * math.pi * i / 60; t = a - math.pi / 2; l = 0
            for c, h, w in ((0, 1, .30), (.86, .86, .27), (-.86, .86, .27), (1.75, .60, .30), (-1.75, .60, .30)):
                d = abs((t - c + math.pi) % (2 * math.pi) - math.pi); l = max(l, h * math.exp(-(d / w) ** 2) * 1.0 + .0)
            r = .34 + .5 * l + .03 * math.sin(a * 17); p.append((math.cos(a) * r * .72, .30 + math.sin(a) * r * .72))
        return p
    f = {'terak': lambda y: .46 * (math.sin(math.pi * min(1, y * 1.0) ** .62) ** .9), 'orik': lambda y: .36 * math.sin(math.pi * y ** .8) ** .8, 'tol': lambda y: .085 * math.sin(math.pi * y ** .8) ** .8, 'buta': lambda y: .27 * math.sin(math.pi * y ** .9) ** .8}[kind]
    L = [(f(y), y) for y in np.linspace(0, 1, 13)]; return L + [(-x, y) for x, y in reversed(L)]
def cluster(job):
    kind, seed = job; r = np.random.default_rng(seed); base = {'chinor': (112, 140, 52), 'terak': (108, 142, 58), 'gul': (246, 214, 220), 'orik': (104, 138, 54), 'tol': (134, 158, 72), 'qaragay': (44, 70, 40), 'archa': (62, 86, 50), 'saksovul': (132, 140, 88), 'yulgun': (206, 128, 150), 'buta': (102, 122, 58), 'qamish': (150, 144, 84)}[kind]
    A = Image.new('RGB', (S, S), base); M = Image.new('L', (S, S), 0); N = Image.new('RGB', (S, S), (128, 128, 150)); dA, dM, dN = ImageDraw.Draw(A), ImageDraw.Draw(M), ImageDraw.Draw(N)
    def nc(n, ao): return (int(127.5 + 127 * n[0]), int(127.5 + 127 * n[1]), int(255 * ao))
    def poly(pts, col, n, ao): dA.polygon(pts, fill=col); dM.polygon(pts, fill=255); dN.polygon(pts, fill=nc(n, ao))
    def line(a, b, w, col, n=(0, 0), ao=.8): w = max(1, int(w * S)); q = [(a[0] * S, (1 - a[1]) * S), (b[0] * S, (1 - b[1]) * S)]; dA.line(q, fill=col, width=w); dM.line(q, fill=255, width=w); dN.line(q, fill=nc(n, ao), width=w)
    def leaf(kind2, x, y, ang, size, tilt, depth, col):
        sh = shape(kind2); ca, sa = math.cos(ang), math.sin(ang); tx = r.uniform(-.5, .5); fx = math.sqrt(max(.12, 1 - tilt * tilt)); br = (.62 + .38 * depth) * r.uniform(.86, 1.14); c = tuple(int(min(255, max(0, v * br * r.uniform(.94, 1.06)))) for v in col); n = (tilt * ca * .7 + tx * .3, -tilt * sa * .5 + tx * .3)
        tr = lambda px, py: ((x + (px * fx * ca - py * sa) * size) * S, (1 - (y + (px * fx * sa + py * ca) * size)) * S)
        pts = [tr(*q) for q in sh]; poly(pts, c, n, .45 + .55 * depth); h = [tr(px * .96 if px > 0 else 0, py) for px, py in sh if px >= -1e-6]
        if len(h) > 2: c2 = tuple(int(min(255, v * 1.09)) for v in c); dA.polygon(h + [tr(0, 1 if kind2 != 'chinor' else .8), tr(0, 0)], fill=c2); dN.polygon(h, fill=nc((n[0] + .22 * ca, n[1] - .22 * sa), .45 + .55 * depth))
        dA.line([tr(0, 0), tr(0, .9)], fill=tuple(int(min(255, v * 1.22 + 8)) for v in c), width=max(1, int(size * S * .016)))
    wood = (92, 74, 54)
    def twigs(n, spread, L0):
        out = []; line((.5, 0), (.5 + r.uniform(-.03, .03), .72), .010, wood)
        for i in range(n): t = .12 + .62 * i / n + r.uniform(-.02, .02); sd = 1 if i % 2 else -1; a = math.pi / 2 - sd * r.uniform(.5, 1.15) * spread; L = L0 * (1.1 - .55 * t) * r.uniform(.8, 1.15); x, y = .5, t; q = (x + math.cos(a) * L, y + math.sin(a) * L); line((x, y), q, .006, wood); out.append((x, y, q[0], q[1], a))
        out.append((.5, .4, .5, .8, math.pi / 2)); return out
    if kind in ('chinor', 'terak', 'orik', 'buta', 'tol'):
        par = {'chinor': (9, .165, 86, .34), 'terak': (11, .118, 150, .34), 'orik': (12, .10, 190, .33), 'buta': (13, .082, 260, .36), 'tol': (12, .20, 170, .30)}[kind]; tw = twigs(par[0], 1, par[3]); items = []
        for i in range(par[2]): x0, y0, x1, y1, a = tw[r.integers(len(tw))]; t = r.uniform(.15, 1.05); x = x0 + (x1 - x0) * t + r.normal(0, .035); y = y0 + (y1 - y0) * t + r.normal(0, .035); items.append((r.uniform(), x, y, a - math.pi / 2 + r.normal(0, .75) + (0 if kind != 'tol' else math.pi * .0)))
        for d, x, y, an in sorted(items):
            sz = par[1] * r.uniform(.72, 1.18); ly = y + math.cos(an) * sz; lx = x - math.sin(an) * sz
            if min(x, lx) < .02 or max(x, lx) > .98 or y < .02 or max(y, ly) > .975: continue
            leaf(kind, x, y, an, sz, r.uniform(-.8, .8), d, base)
    elif kind in ('gul', 'yulgun'):
        tw = twigs(11, 1.05, .34); items = []; k = 430 if kind == 'gul' else 0
        for i in range(k): x0, y0, x1, y1, a = tw[r.integers(len(tw))]; t = r.uniform(.0, 1.05); items.append((r.uniform(), x0 + (x1 - x0) * t + r.normal(0, .030), y0 + (y1 - y0) * t + r.normal(0, .030)))
        for d, x, y in sorted(items):
            if not (.05 < x < .95 and .04 < y < .95): continue
            sz = r.uniform(.017, .027); a0 = r.uniform(0, 6.28); br = (.74 + .26 * d); f = r.uniform(.55, 1); pk = r.uniform(0, 1); c = tuple(int(v * br) for v in (252, 226 - 30 * pk, 232 - 22 * pk))
            for j in range(5):
                a = a0 + j * 2 * math.pi / 5; cx, cy = x + math.cos(a) * sz * .62, y + math.sin(a) * sz * .62 * f; pts = [((cx + math.cos(b) * sz * .60) * S, (1 - (cy + math.sin(b) * sz * .60 * f)) * S) for b in np.linspace(0, 2 * math.pi, 11)[:-1]]; poly(pts, tuple(int(v * r.uniform(.95, 1.02)) if v * 1.02 < 255 else v for v in c), (math.cos(a) * .4, -math.sin(a) * .4), .5 + .5 * d)
            q = sz * .24; dA.ellipse([(x - q) * S, (1 - y - q) * S, (x + q) * S, (1 - y + q) * S], fill=(196, 92, 104))
        if kind == 'yulgun':
            for x0, y0, x1, y1, a in tw:
                for t in np.linspace(.0, 1, 9):
                    x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                    for sd in (-1, 1):
                        a2 = a + sd * r.uniform(.4, .9); L = r.uniform(.06, .12); m = 16
                        for u in range(m): px, py = x + math.cos(a2) * L * u / m, y + math.sin(a2) * L * u / m; q = r.uniform(.006, .011); d = r.uniform(.6, 1); c = tuple(int(v * d) for v in ((214, 132, 156) if r.uniform() < .72 else (122, 140, 92))); poly([((px + math.cos(b) * q) * S, (1 - py - math.sin(b) * q) * S) for b in np.linspace(0, 6.28, 7)[:-1]], c, (r.uniform(-.5, .5), r.uniform(-.5, .5)), .5 + .5 * d)
    elif kind == 'qaragay':
        line((.5, 0), (.5, .96), .012, (78, 58, 42)); br = []
        for i in range(34): t = .02 + .94 * i / 34; sd = 1 if i % 2 else -1; L = .44 * (1 - t) ** .75 + .03; a = math.pi / 2 - sd * r.uniform(.85, 1.1); br.append((.5, t, a, L, r.uniform()))
        br.append((.5, 0, math.pi / 2, .97, .5))
        for x, y, a, L, dd in sorted(br, key=lambda q: q[4]):
            m = int(L * 210)
            for u in range(m): t = u / m; px, py = x + math.cos(a) * L * t, y + math.sin(a) * L * t - .10 * t * t * L * (a < 1.5 or a > 1.6)
            for u in range(m):
                t = u / m; px, py = x + math.cos(a) * L * t, y + math.sin(a) * L * t
                for sd in (-1, 1): an = a + sd * r.uniform(.45, .95); nl = r.uniform(.026, .042) * (1 - .35 * t); d = (.55 + .45 * dd) * r.uniform(.78, 1.2) * (1 + .35 * t); line((px, py), (px + math.cos(an) * nl, py + math.sin(an) * nl), .0034, tuple(int(min(255, v * d)) for v in base), (math.cos(an) * .5, -math.sin(an) * .5), .4 + .6 * dd)
    elif kind in ('archa', 'saksovul'):
        def sub(x, y, a, L, lv, dd):
            m = max(3, int(L * 60)); px, py = x, y
            for u in range(m):
                a += r.normal(0, .10 if kind == 'archa' else .16); nx, ny = px + math.cos(a) * L / m, py + math.sin(a) * L / m; d = (.6 + .4 * dd) * r.uniform(.8, 1.2); w = (.0062 if kind == 'archa' else .0036) * (1.4 if lv else 1); line((px, py), (nx, ny), w if lv < 2 else .008, tuple(int(min(255, v * d)) for v in (base if lv < 2 else wood)), (r.uniform(-.5, .5), r.uniform(-.5, .5)), .4 + .6 * dd)
                if lv and u: 
                    for sd in ((-1, 1) if kind == 'archa' else ((1,) if u % 2 else (-1,))): sub(nx, ny, a + sd * r.uniform(.4, .85), L * r.uniform(.28, .46), lv - 1, r.uniform())
                px, py = nx, ny
        for i in range(8 if kind == 'archa' else 7): sub(.5 + r.uniform(-.05, .05), r.uniform(.04, .3), math.pi / 2 + (i / 3.5 - 1) * (.85 if kind == 'archa' else 1.0), r.uniform(.33, .42) * (1 if kind == 'archa' else 1.05), 2, r.uniform())
    elif kind == 'qamish':
        for i in range(64): x = r.uniform(.06, .94); h = r.uniform(.45, .97); b = r.uniform(-.12, .12); d = r.uniform(.6, 1.1); c = tuple(int(min(255, v * d)) for v in ((150, 144, 84) if r.uniform() < .55 else (118, 138, 66))); w = r.uniform(.006, .012); P = [(x + b * t * t, h * t, w * (1 - t) + .001) for t in np.linspace(0, 1, 9)]; poly([((a - q) * S, (1 - y) * S) for a, y, q in P] + [((a + q) * S, (1 - y) * S) for a, y, q in reversed(P)], c, (r.uniform(-.4, .4), 0), .5 + .5 * d / 1.1)
        for i in range(12): x = r.uniform(.12, .88); h = r.uniform(.8, .97); line((x, 0), (x, h - .1), .004, (150, 128, 84)); poly([((x + math.cos(b) * .012) * S, (1 - (h - .05 + math.sin(b) * .055)) * S) for b in np.linspace(0, 6.28, 13)[:-1]], (128, 92, 62), (0, 0), .8)
    a, m, n = (np.asarray(q.resize((C, C), Image.LANCZOS)).astype(np.float32) for q in (A, M, N)); return np.dstack([a, m[..., None] if m.ndim == 2 else m]), n
KINDS = ['chinor', 'terak', 'gul', 'orik', 'tol', 'qaragay', 'archa', 'saksovul']
if __name__ == '__main__':
    KS = KINDS[:7] + ['saksovul']; jobs = [(k, 11 + i) for i, k in enumerate(['chinor', 'terak', 'gul', 'buta', 'tol', 'qaragay', 'archa', 'saksovul'])]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(cluster, jobs + [('yulgun', 5), ('qamish', 6)]))
    W = np.zeros((C * 2, C * 5, 4), np.uint8); Nn = np.zeros((C * 2, C * 5, 3), np.uint8)
    for i, (a, n) in enumerate(res): y, x = divmod(i, 5); W[y * C:(y + 1) * C, x * C:(x + 1) * C] = np.clip(a, 0, 255); Nn[y * C:(y + 1) * C, x * C:(x + 1) * C] = np.clip(n, 0, 255)
    im = Image.fromarray(W, 'RGBA').resize((2560 * 4 // 5, 1024 * 4 // 5), Image.LANCZOS); Image.fromarray(W, 'RGBA').save(OUT + '/leaf_a.webp', quality=86, method=5, exact=True); Image.fromarray(Nn).save(OUT + '/leaf_n.jpg', quality=84); bg = Image.new('RGBA', (C * 5, C * 2), (90, 110, 140, 255)); bg.alpha_composite(Image.fromarray(W, 'RGBA')); bg.convert('RGB').resize((1600, 640), Image.LANCZOS).save('ish/work/leaf_prev.png')
