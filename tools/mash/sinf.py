# material sinflari (o'yin shaderi bilan bir xil raqamlar) va har mashina uchun tasnif qoidalari
from km import *
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
K = dict(PA=0, PB=1, CF=2, CM=3, GB=4, MB=5, VO=6, CR=7, AL=8, MI=9, RA=10, RB=11, CA=12, DI=13, HL=14, DR=15, TL=16, BL=17, RG=18, LB=19, HX=20, MG=21, AC=22, B1=23, B2=24, EX=25, EI=26, LE=27, LA=28, AA=29, IP=30, IM=31, S1=32, S2=33, IL=34, BT=35, SB=36, B3=37, TB=38, RV=39,
         TY=40, SP=41, DB=42, SH=43, AR=44, DS=45, RB2=46, UP=47, RO=48, HB=49, EN=50, EV=51, EC=52, EH=53, EP=54, ET=55, RN=56, ST=57, EO=58, KU=59, GL=60, LC=61, LR=62, GD=63)
NOM = {v: k for k, v in K.items()}
# ranglar: faqat tekshiruv rasmi uchun
RANG = {'PA': (.75, .75, .78), 'PB': (.30, .35, .55), 'CF': (.10, .10, .11), 'CM': (.14, .14, .14), 'GB': (.03, .03, .03), 'MB': (.06, .06, .06), 'VO': (.02, .02, .02), 'CR': (.9, .9, .9), 'AL': (.6, .6, .6), 'MI': (.5, .8, 1), 'RA': (.35, .35, .37), 'RB': (.1, .2, .6), 'CA': (.9, .5, .05), 'DI': (.5, .45, .45), 'HL': (1, 1, .8), 'DR': (.7, .9, 1), 'TL': (1, .05, .05), 'BL': (1, .3, .0), 'RG': (.5, .03, .03), 'LB': (.45, .45, .5), 'HX': (.0, .5, .3), 'MG': (.0, .5, .5), 'AC': (.1, .3, 1), 'B1': (.1, .3, .9), 'B2': (.95, .95, .95), 'B3': (.02, .02, .02), 'EX': (.7, .55, .4), 'EI': (.1, .07, .05), 'LE': (.25, .15, .1), 'LA': (.5, .3, .15), 'AA': (.2, .2, .22), 'IP': (.12, .12, .13), 'IM': (.6, .6, .65), 'S1': (.1, .9, .9), 'S2': (.1, .6, .9), 'GL': (.4, .7, .7), 'LC': (.8, .9, .95), 'LR': (.8, .1, .1), 'GD': (.2, .3, .3), 'HB': (.5, .5, .5), 'TB': (.8, .2, .2), 'RV': (.9, .9, 1), 'RN': (.3, .5, 1), 'KU': (.8, .8, .82), 'TY': (.05, .05, .05), 'SP': (.9, .35, .05), 'DB': (.25, .25, .28), 'SH': (.75, .75, .78), 'AR': (.55, .56, .58), 'DS': (.35, .35, .37), 'RB2': (.05, .05, .05), 'UP': (.6, .6, .62), 'RO': (.2, .2, .22)}
def palet(): p = np.tile([1., 0, 1.], (64, 1)); [p.__setitem__(K[k], v) for k, v in RANG.items()]; return p
def comps(P): # bog'langan bo'laklar yorlig'i
    q = np.round(P.reshape(-1, 3) / 1e-5).astype(np.int64)
    with np.errstate(over='ignore'): h = q @ np.array([1000003, 736878700001, 91267309100003], np.int64)
    _, I = np.unique(h, return_inverse=True); I = I.reshape(-1, 3); n = I.max() + 1; G = sp.coo_matrix((np.ones(len(I) * 2), (np.concatenate([I[:, 0], I[:, 1]]), np.concatenate([I[:, 1], I[:, 2]]))), (n, n)); _, l = connected_components(G, directed=False); _, r = np.unique(l[I[:, 0]], return_inverse=True); return r
def area(P): return np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
def lattice(s, k, dens=6e4, mn=1500, big=.3): # k ichidagi mayda panjara bo'laklari
    i = np.flatnonzero(k); l = comps(s.P[i]); n = np.bincount(l); a = np.bincount(l, area(s.P[i])); g = (n / np.maximum(a, 1e-9) > dens) & (n > mn) & (a < big); o = np.zeros(len(k), bool); o[i[g[l]]] = True; return o
class Cls:
    def __init__(c, s): c.s = s; c.c = np.full(len(s.P), -1, np.int32); c.g = np.zeros(len(s.P), np.int32); c.cen = s.P.mean(1); c.lat = []
    def put(c, k, cls, g=None):
        k = k & (c.c < 0); c.c[k] = K[cls]
        if g is not None: c.g[k] = g
    def box(c, x=(-9, 9), y=(-9, 9), z=(-9, 9), az=(0, 9)): p = c.cen; return (p[:, 0] > x[0]) & (p[:, 0] < x[1]) & (p[:, 1] > y[0]) & (p[:, 1] < y[1]) & (p[:, 2] > z[0]) & (p[:, 2] < z[1]) & (np.abs(p[:, 2]) > az[0]) & (np.abs(p[:, 2]) < az[1])
    def bol(c, k): # k ichidagi bog'langan bo'laklar: (raqamlar, pastki va yuqori burchak, uchburchak soni)
        i = np.flatnonzero(k & (c.c < 0))
        if not len(i): return
        l = comps(c.s.P[i]); o = np.argsort(l, kind='stable'); cut = np.flatnonzero(np.diff(l[o])) + 1
        for q in np.split(i[o], cut): p = c.s.P[q].reshape(-1, 3); yield q, p.min(0), p.max(0), len(q)
    def qoy(c, q, cls, g=0): c.c[q] = K[cls]; c.g[q] = g
    def gil(c, *W, z1=.90): p = c.cen; k = np.zeros(len(p), bool); [k.__ior__((np.hypot(p[:, 0] - x, p[:, 1] - y) < r) & (np.abs(p[:, 2]) < z1)) for x, y, r in W]; return k # g'ildirak uyasining ichi
    def grid(c, k, cls='HX', cell=.022, split=6): # panjara -> silliq yuza (keyin naqsh shaderda)
        k = k & (c.c < 0); 
        if k.any(): c.lat.append((c.s.sel(k), cls, cell, split)); c.c[k] = 99 # split: chetidagi etak kengligi (5 mm qadamlarda)
# g: 0 kuzov, 1 oyna, 2 salon, 3 qanot, 4 rul, 5 tozalagich, 9 tashlansin
def m4(s):
    c = Cls(s); o, m = s.om, s.mm; P = c.put
    P(o('Tyre', 'Rim', 'Rim_cap', 'Under_Grill'), 'VO', 9); P(o('Floor'), 'VO'); P(o('Main_Body.004'), 'B1', 9); P(o('Main_Body') & m('glass'), 'GB', 9)
    c.grid(o('honeycomb*'), 'HX', .0165); P(o('Interior*'), 'IP', 2)
    P(o('Main_Body.008', 'Windscreen') & m('glass'), 'GL', 1); P(o('Main_Body.014') & m('glass'), 'LC', 1); P(o('Main_Body.012') & m('glass'), 'LR', 1); P(o('Main_Body.002') & m('glass'), 'HL')
    P(o('Miror') & m('car_paint*'), 'CF'); P(o('Body_Roof'), 'CF'); P(m('car_paint*'), 'PA'); P(m('Miror'), 'MI'); P(o('Main_Body.002') & m('light'), 'DR'); P(o('Main_Body.002') & m('Material'), 'LB'); P(o('Main_Body.003', 'Main_Body.005'), 'LB'); P(o('Main_Body.002') & m('chrome'), 'CR')
    P(m('rearlight_red'), 'TL'); P(o('Main_Body.012') & m('tailights'), 'RG'); P(m('chrome_red'), 'TB'); P(m('Reflectors'), 'RG'); P(o('Cylinder'), 'EX'); P(o('Wiper', 'Wiper_2'), 'MB', 5); P(m('chrome'), 'CR'); P(o('Rear_Spoiler'), 'CF')
    P(m('BMWBlack'), 'B3'); P(m('BMWBlue'), 'B1'); P(m('BMWWhite'), 'B2'); P(m('BMWSilver'), 'CR'); P(m('Piano_Black'), 'GB'); P(m('Solid_black'), 'VO'); P(m('Black_mat'), 'MB'); P(m('Interior'), 'IP', 2); return c
def svj(s):
    c = Cls(s); o, m = s.om, s.mm; P = c.put; b = o('Ghost-body')
    P(o('Ghost-wheel*', 'GhostBreaks'), 'VO', 9); lt = lattice(s, b & m('zCarbon', 'zMetalDark')); c.grid(lt & c.box(x=(1.8, 3)), 'HX', .021); c.grid(lt & c.box(x=(-3, -1.8)), 'HX', .021); c.grid(lt & c.box(x=(-1.2, -.3), y=(0, .84)), 'HX', .026); P(lt, 'MB'); c.grid(o('RearBody'), 'HX', .021)
    P(m('Glass Without*', 'zGlassWinds'), 'GL', 1); P(b & m('zGlassLights') & c.box(x=(.4, 1.6), y=(.6, 1.1)), 'VO', 9); P(b & m('zGlassLights'), 'VO'); P(b & m('zHdLightsLens'), 'DR'); P(b & m('zBlueTrim*'), 'AC'); P(b & m('zMetalDark'), 'CF')
    wing = c.box(x=(-3, -1.95), y=(.925, 1.3)) & b; P(wing, 'CF', 3)
    P(m('zGray') & o('DoorLeft', 'DoorRight', 'Ghost-body'), 'PA'); l = np.full(len(s.P), -1); i = np.flatnonzero(b & m('zCarbon') & (c.c < 0)); l[i] = comps(s.P[i]); u, n = np.unique(l[i], return_counts=True)
    for j in u: # tom bo'lagi: katta, oynalar orasida
        q = l == j; a, e = info(s.sel(q))
        if e[0] - a[0] > 1.5 and a[1] > .6 and e[1] > 1.05: P(q, 'PB')
    P(o('Trunk', 'Fenders'), 'PB'); P(m('GLASS'), 'GB'); P(m('zChrome'), 'AL'); P(o('Headlights') & m('zCarbon'), 'GB'); P(o('Headlights') & m('zHdLightsLens'), 'DR'); P(o('Headlights') & m('zGlassLights'), 'LC', 1)
    P(o('Taillights') & m('zGlassLights'), 'LR', 1); P(m('GlassRedLights'), 'TL'); P(o('Taillights'), 'GB'); P(m('Exhaust'), 'EX'); P(m('Exhaust1'), 'EI'); P(o('HoodInsignia'), 'B1'); P(o('Undercarriage'), 'VO'); P(m('zCarbon'), 'CF'); P(m('zMetalDark'), 'CF'); P(c.c < 0, 'MB'); return c
def t4(s):
    c = Cls(s); o, m = s.om, s.mm; P = c.put; W = ('Plane.010', 'Plane.014', 'Circle.008', 'Circle.003', 'uploads*')
    P(o(*W, 'SUB_D.030', 'SUB_D.032', 'Plane.009'), 'VO', 9); c.grid(o('Cube.039'), 'HX', .026); c.grid(o('Cube.001'), 'HX', .024)
    P(o('SUB_D.005'), 'GL', 1); P(o('SUB_D.017'), 'LC', 1); P(o('SUB_D.004', 'Cube.028'), 'PA'); P(o('SUB_D.031', 'SUB_D.006', 'SUB_D.008'), 'GB'); P(m('Material.002'), 'DR'); P(o('Cube.005', 'Cube.004', 'Cube.002'), 'GB'); P(o('SUB_D.015', 'SUB_D.016'), 'LB')
    P(m('Material.003'), 'TL'); P(m('Material') & o('SUB_D.029'), 'BL'); P(o('SUB_D.029'), 'GB'); P(o('Cube') & m('Material.021'), 'RG'); P(o('Cube'), 'GB'); P(m('Carbon*'), 'CF'); P(o('Cube.009'), 'MI'); P(o('SUB_D.007'), 'GB'); P(o('Plane.007') & m('True_Black*'), 'EI'); P(o('Plane.007'), 'EX')
    P(m('Green*') & o('Cube.006', 'Cube.007', 'Cube.011', 'Cube.013'), 'B3'); P(o('Cube.006', 'Cube.007', 'Cube.011', 'Cube.013'), 'CR'); P(o('SUB_D.013', 'SUB_D.014', 'SUB_D.018', 'SUB_D.022', 'Plane.001'), 'VO'); P(o('SUB_D.024', 'SUB_D.026'), 'VO'); P(o('Передние стеклоочистители'), 'MB', 5)
    P(o('Circle', 'Circle.001', 'Circle.002', 'Cube.016', 'Cube.017') & m('Material.015', 'Material.06*'), 'IM', 4); P(o('Circle', 'Circle.001', 'Circle.002', 'Cube.016', 'Cube.017'), 'LE', 4); P(o('Cylinder.004', 'Cylinder.003', 'Cylinder') & m('Material.026', 'Material.013', 'Material.028'), 'IL', 2); P(o('Cylinder.004', 'Cylinder.003', 'Cylinder', 'Cylinder.002'), 'IM', 2)
    P(o('Plane.013'), 'CF', 2); P(o('Plane.002'), 'AA', 2); P(o('Cube.056', 'Cube.057', 'Cube.058', 'Cube.059', 'Cube.060'), 'LE', 2); P(o('Cube.010', 'Cube.012'), 'IM', 2); P(o('SUB_D.027'), 'IP', 2); P(o('SUB_D.028'), 'IP', 2); P(o('SUB_D.023'), 'IP', 2); P(o('SUB_D.025'), 'GB', 2); P(c.c < 0, 'MB'); return c
def chiron(s):
    c = Cls(s); o, m = s.om, s.mm; P = c.put; b = o('Plane.028')
    for q in ('CF', 'GB', 'TL', 'AL', 'MB', 'VO', 'EX', 'EI'): P(m('K:' + q), q) # orqa_chiron.py dagi yangi qismlar
    P(o('Cube.027_Cube.025'), 'KU'); P(m('black') & c.box(x=(-3, -1.98)), 'GB')
    P(o('Cube.039', 'Cube.046_Cube.063', 'Cube.048_Cube.080', 'Icosphere', 'Icosphere.001'), 'VO', 9); c.grid(o('Cube.036'), 'MG', .013); c.grid(o('Cube.043_Cube.081'), 'HX', .020); c.grid(o('Cube.044'), 'HX', .020)
    P(m('front_window*'), 'GL', 1); P(o('Cylinder.034_Cylinder.131'), 'PB', 3); P(o('Cylinder.033_Cylinder.126') & m('glossy'), 'SH', 3); P(o('Cylinder.033_Cylinder.126'), 'AL', 3); P(o('BezierCurve'), 'MB', 3)
    P(m('NAVY'), 'PB'); P(m('BLUE*') & c.box(x=(-1.3, -.75), y=(0, .6), z=(-9, 9)), 'PB'); P(m('BLUE*'), 'PA'); P(m('headlight_glass*'), 'HL'); P(m('headlight_square*'), 'LB'); P(m('glass_front*'), 'LC', 1); P(m('reflective_coat*'), 'GB'); P(m('Trim*'), 'LB'); P(m('red_glass') & o('Plane.014_Plane.020'), 'LR', 1); P(m('red_glass'), 'TL'); P(m('breaks_'), 'TL'); P(m('silver_trim'), 'GB')
    P(m('red.002'), 'B1'); P(m('WHITE*'), 'B2'); P(m('ENGINE'), 'EV'); P(m('Mirrors'), 'MI'); P(m('exhaust'), 'EX'); P(m('black_side_vent', 'black_vent*', 'black'), 'VO'); P(m('black_strip*'), 'GB'); P(m('black_fuel*'), 'CF'); P(m('WHEEL_CURB*'), 'VO'); P(m('silver_door*'), 'CR'); P(c.c < 0, 'MB'); return c
def yangi_qism(c): # qosh.py dagi qo'shimcha qismlar: material nomi 'K:<sinf>[:guruh]'
    for i, n in enumerate(c.s.mats):
        if str(n).startswith('K:'): q = str(n)[2:].split(':'); c.put(c.s.M == i, q[0], int(q[1]) if len(q) > 1 else 0)
def r8(s):
    c = Cls(s); o, m = s.om, s.mm; P = c.put; yangi_qism(c); P(o('Wheel*', 'Brake*'), 'VO', 9); c.grid(o('Grids'), 'MG', .0118, 0); P(o('Windows'), 'GL', 1); P(o('Text'), 'CR'); P(m('Black 2'), 'VO'); P(m('orange'), 'EO'); P(m('White'), 'PA')
    for q, a, b, n in c.bol(m('Transparent')): c.qoy(q, *(('LC', 1) if a[0] > 1.6 and b[0] - a[0] > .2 else ('LR', 1) if b[2] - a[2] > .2 else ('HL',) if a[0] > 1.6 else ('RV',)))
    for q, a, b, n in c.bol(m('Transparent red*')): c.qoy(q, 'BL' if a[1] > .76 else 'TL')
    for q, a, b, n in c.bol(m('Chrome')): c.qoy(q, 'EX' if b[0] < 0 else 'HL')
    for q, a, b, n in c.bol(m('Aluminium')): c.qoy(q, 'LB' if n > 9000 else 'CR')
    P(m('Grey'), 'CR')
    for q, a, b, n in c.bol(m('Black')):
        x0, y0, z0 = a; x1, y1, z1 = b; az = min(abs(z0), abs(z1)) if z0 * z1 > 0 else 0
        t = ('CF', 3) if y0 > .9 and x1 < -1.75 else ('MB',) if x1 - x0 > .8 and y0 > .8 else ('CF',) if y1 < .32 and (x0 > 1.5 or z1 - z0 < .3 and x1 - x0 > .3 or x1 < -1.55 and y1 < .25) else ('PB',) if n > 9000 and x0 < -.8 and x1 < 0 and y0 < .4 and x0 > -1.2 else ('VO',) if (n == 320 or n == 2160) else ('CF',) if az > .7 and x0 > 1.7 else ('CF',) if az > .75 and .5 < x0 < .7 else ('GB',) if x0 > 2.1 or x1 < -1.6 else ('MB',); c.qoy(q, *t)
    P(c.c < 0, 'MB'); return c
def m3(s):
    c = Cls(s); o, m = s.om, s.mm; P = c.put; yangi_qism(c); P(o('Felge*'), 'VO', 9); P(m('glass') & c.box(x=(1.6, 3)), 'LC', 1); P(m('glass'), 'GL', 1)
    for q, a, b, n in c.bol(o('Car_Body')): c.qoy(q, 'PB' if a[1] > 1.1 and b[0] - a[0] > .8 else 'PA')
    P(o('Spiegel') & m('Material'), 'CF'); P(o('Spiegel'), 'MB'); P(o('rueckleuchten'), 'TL'); P(m('chrome_matt'), 'LB'); P(m('LIght'), 'HL')
    for q, a, b, n in c.bol(o('Lampenfassung')): c.qoy(q, 'CR')
    for q, a, b, n in c.bol(m('chrome')): c.qoy(q, 'MI' if a[1] > .8 else 'CR' if a[0] < 1.5 or b[2] - a[2] > .2 else 'GB')
    for q, a, b, n in c.bol(m('plastic')):
        w = b - a; t = ('CF', 3) if b[0] < -2.1 and (w[2] > 1.5 or max(abs(a[2]), abs(b[2])) > .85) else ('HX',) if a[0] > 1.9 and w[0] < .25 else ('GB',) if w[2] > 1 and a[1] > .85 else ('CF',) if a[1] > .78 and a[0] > .3 else ('MB',) if b[0] < -2 else ('VO',); c.qoy(q, *t)
    P(c.c < 0, 'MB'); return c
def agera(s):
    c = Cls(s); o, m = s.om, s.mm; P = c.put; yangi_qism(c); P(~o('Koenisegg-body'), 'VO', 9); 
    for q, a, b, n in c.bol(m('Car Texture')):
        if n == 14888: c.qoy(q, 'PB')
    P(m('Car Texture') & c.box(x=(-2.1, -1.94), y=(.48, .74), z=(-.19, .19)) & (np.abs(s.N.mean(1)[:, 0]) > .8) & np.isin(np.arange(len(s.P)), np.concatenate([q for q, a, b, n in c.bol(m('Car Texture') & c.box(x=(-2.1, -1.94), y=(.5, .72), z=(-.19, .19))) if b[2] - a[2] < .37 and b[1] - a[1] < .2] or [np.zeros(0, int)])), 'GB'); P(m('Car Texture'), 'PA'); P(m('Rear Lights'), 'TL'); P(m('Window Glass') & c.box(x=(1.6, 3)), 'LC', 1); P(m('Window Glass'), 'GL', 1)
    for q, a, b, n in c.bol(m('Carbon4')): c.qoy(q, 'EO', 4 if a[0] > .3 and b[0] < .5 else 2 if -.3 < a[0] < 0 else 0)
    for q, a, b, n in c.bol(m('Carbon1')): c.qoy(q, 'GB' if b[0] < -1.5 else 'HX' if a[0] > 1.9 else 'VO')
    for q, a, b, n in c.bol(m('Carbon3')):
        w = b - a; az = min(abs(a[2]), abs(b[2])) if a[2] * b[2] > 0 else 0; f = a[0] > 1.5 and a[1] > .49 and az > .4; t = a[1] > .68 and b[1] < .80 and -1.96 < a[0] < -1.74 and az > .5
        k = ('VO',) if n == 752 else ('CF', 3) if a[1] > .9 and w[2] > 1.4 else ('HL',) if f and n == 2112 else ('DR',) if f and n == 384 else ('EO',) if f and n == 1152 else ('AL',) if f and n == 2016 else ('LB',) if f and n in (512, 1280) else ('GB',) if f else ('BL',) if t and n == 448 and b[1] > .7295 and a[1] > .7285 and b[1] < .7395 and w.max() < .02 else ('TL',) if t and n == 448 and w.max() < .02 else ('GB',) if t else ('EX',) if n == 2928 else ('RG',) if n in (464, 608) else ('MB',) if n in (128, 32) else ('CF',); c.qoy(q, *k)
    for q, a, b, n in c.bol(m('Carbon2')):
        w = b - a; k = ('MB', 5) if n in (1656, 1072, 960) else ('GB',) if n == 1632 else ('LE', 4) if n in (6400, 5648) else ('LE', 2) if n in (18704, 6464, 4344) else ('LA', 2) if n == 1792 else ('IP', 2) if n in (9392, 5520, 2848) else ('S1', 2) if n in (1240, 1216) else ('GB', 2) if n == 4936 else ('IM', 2); c.qoy(q, *k)
    for q in [np.flatnonzero((c.c == K['LE']) & (c.g == 2) & c.box(x=(-.3, .24), az=(.11, .61)))]: n = s.N[q].mean(1); c.c[q[(n[:, 0] * .94 + n[:, 1] * .34) < -.12]] = K['CF']
    P(c.c < 0, 'MB'); return c
TASNIF = dict(m4=m4, svj=svj, t4=t4, chiron=chiron, r8=r8, m3=m3, agera=agera)
