# salon (davomi): Huayra R va Maybach kabinasi to'liq, VAZ-2101 ning ruli va o'rindiqlari yasaladi. salon.py yoki salon9.py chaqiradi: ulash(globals())
import numpy as np
def ulash(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and k not in ('vaz', 'huayra', 'maybach', 'rul', 'ulash', 'kreslo', 'yulduzcha', 'halqa')})
def halqa(q, R, r, cls, n=96, m=16, x=0., kes=None, sq=1.): # chambarak (mahalliy: tekislik yz)
    t = np.linspace(0, 2 * np.pi, n + 1)[:-1]; y, z = R * np.sin(t) * sq, R * np.cos(t); y = kes(y) if kes else y; q(sweep(np.stack([0 * t + x, y, z], 1), r, m, closed=True), cls, ang=70)
def yulduzcha(q, c, R, w=.0028, cls='CR'): # uch qirrali yulduz halqada
    halqa_ = np.linspace(0, 2 * np.pi, 41)[:-1]; c = nv(c); q(sweep(np.stack([0 * halqa_, R * np.sin(halqa_), R * np.cos(halqa_)], 1) + c, w * .8, 8, closed=True), cls)
    for a in (np.pi / 2, np.pi / 2 + 2 * np.pi / 3, np.pi / 2 + 4 * np.pi / 3): u = nv([0, np.sin(a), np.cos(a)]); q(rod(c, c + u * R, w * 1.25, w * .45, 8), cls)
# ---------- VAZ-2101 ----------
def vaz_rul():
    q = Qur(); halqa(q, .186, .0108, 'BT'); halqa(q, .104, .0042, 'CR', 72, 10, -.010)
    for s in (1, -1): a = nv([.016, -.006, s * .022]); b = nv([.002, .012 if 0 else -.030, s * .180]); q(hull(box(a, (.006, .046, .010)), box((a + b) / 2, (.005, .034, .010)), box(b, (.005, .024, .010))), 'IM')
    for an in (np.pi / 2, np.pi + .42, -.42): u = nv([0, np.sin(an), np.cos(an)]); q(rod(u * .034 + nv([.004, 0, 0]), u * .104 + nv([-.010, 0, 0]), .0036, .0032, 8), 'CR')
    q(cyl((-.014, 0, 0), (.040, 0, 0), .034, .040, 32), 'BT'); q(lathe([(.0, -.0235), (.014, -.0228), (.024, -.0195), (.029, -.0140), (.030, -.010)][::-1], 32) @ fr([1, 0, 0]).T, 'CR'); q(cyl((-.0245, 0, 0), (-.0230, 0, 0), .0135, n=24), 'S1'); return q.mesh(ang=42, err=2e-4, rays=36, dist=.10)[:5]
def vaz(): # ikki old o'rindiq va orqa divan: silliq yostiqlar, bo'ylama choklar
    def joy(Z, zc, w, k): u = (Z - zc) / k; return np.exp(-((u - np.round(u)) / .13) ** 2) * ss(w, w - .03, np.abs(Z - zc))
    def old(X, Y, Z):
        X, Y, Z = np.broadcast_arrays(X, Y, Z); c = rb((.105, .468, -.37), (.285, .082, .285), .060, 0, .07)(X, Y, Z); c = c + .0065 * joy(Z, -.37, .235, .0670) * ss(.50, .53, Y) * ss(-.12, -.06, X) * ss(.37, .31, X); a = .30; ca, sa = np.cos(a), np.sin(a); u = (Y - .50) * ca - (X + .165) * sa; v = (X + .165) * ca + (Y - .50) * sa; q1, q2, q3 = np.abs(v) - .062 + .050, np.abs(Z + .37) - .285 + .035 * ss(.20, .46, u) + .050, np.abs(u - .205) - .260 + .050; b = np.sqrt(np.maximum(q1, 0) ** 2 + np.maximum(q2, 0) ** 2 + np.maximum(q3, 0) ** 2) + np.minimum(np.maximum(np.maximum(q1, q2), q3), 0) - .050; b = b + .0065 * joy(Z, -.37, .225, .0670) * ss(.01, .04, v) * ss(.03, .08, u) * ss(.44, .40, u); return smin(c, b, .018)
    addf(old, ((-.42, .42), (.36, 1.02), (-.68, -.06)), 'LA', (), .0075, 5e-4, sym=True)
    def orqa(X, Y, Z):
        X, Y, Z = np.broadcast_arrays(X, Y, Z); c = rb((-.69, .485, 0), (.245, .085, .665), .060, 0, .08)(X, Y, Z); c = c + .0065 * joy(Z, 0, .62, .0700) * ss(.52, .55, Y) * ss(-.90, -.84, X) * ss(-.46, -.52, X); a = .34; ca, sa = np.cos(a), np.sin(a); u = (Y - .53) * ca - (X + .935) * sa; v = (X + .935) * ca + (Y - .53) * sa; q1, q2, q3 = np.abs(v) - .062 + .050, np.abs(Z) - .665 + .050, np.abs(u - .180) - .225 + .050; b = np.sqrt(np.maximum(q1, 0) ** 2 + np.maximum(q2, 0) ** 2 + np.maximum(q3, 0) ** 2) + np.minimum(np.maximum(np.maximum(q1, q2), q3), 0) - .050; b = b + .0065 * joy(Z, 0, .62, .0700) * ss(.01, .04, v) * ss(.03, .08, u) * ss(.37, .33, u); return smin(c, b, .018)
    addf(orqa, ((-1.18, -.40), (.36, .99), (-.69, .69)), 'LA', (), .0085, 6e-4)
    for s in (1, -1): add(uni(*[box((.10, .378, s * (.37 + k)), (.46, .016, .022), None, .003) for k in (-.20, .20)]), 'IM')
# ---------- Pagani Huayra R ----------
def huayra():
    wall = cur([(0, .66), (.28, .690), (.42, .700), (.50, .650), (.58, .645), (.66, .672), (.74, .690), (.82, .700), (.92, .70)], 'p'); R = lambda Y: -.34 - .32 * np.maximum(Y - .32, 0) + .10 * ss(.35, .10, Y)
    dash = [(1.9, .665), (1.50, .700), (1.24, .722), (1.06, .728), (1.002, .712), (.985, .680), (1.005, .632), (1.085, .585), (1.24, .552), (1.45, .54), (1.9, .54)]
    kop = [(1.15, .690), (1.005, .692), (.965, .672), (.850, .575), (.735, .485), (.620, .425), (.500, .402), (.480, .365), (.620, .375), (.750, .425), (.870, .510), (1.00, .60), (1.15, .62)]
    def f(X, Y, Z):
        X, Y, Z = np.broadcast_arrays(X, Y, Z); az = np.abs(Z); c = smax(smax(.135 - Y, az - (wall(Y) - .215 * ss(.95, 1.20, X)).astype('f4'), .07), smax(X - 1.46, R(Y) - X, .05), .07); d = sdpoly(dash, X, Y, .018); t = smax(sdpoly([(1.6, .42), (1.05, .40), (.72, .320), (.30, .295), (-.55, .33), (-.55, .05), (1.6, .05)], X, Y, .03), az - .112, .04); k = smax(sdpoly(kop, X, Y, .010), az - (.062 + .028 * ss(.76, .98, X)), .012); arm = smax(sdpoly([(.10, .385), (.02, .405), (-.26, .425), (-.42, .46), (-.42, .18), (.10, .18)], X, Y, .02), az - .082, .03); d = smin(smin(smin(d, t, .04), k, .016), arm, .03); return smax(c, -d, .020)
    belt = cur([(-.7, .93), (-.25, .870), (.10, .800), (.45, .765), (.80, .742), (1.1, .735), (1.45, .725)]); dr = lambda c: mn((c.an - .55) * .05, c.a - .56)
    addf(lambda X, Y, Z: -f(X, Y, Z), ((-.80, 1.66), (.09, .96), (-.78, .78)), 'CF', [('IP', lambda c: .165 - c.y), ('AA', lambda c: mn((c.ny - .45) * .03, c.x - .93, c.y - .62)), ('AA', lambda c: mn(dr(c), c.y - .50, .635 - c.y, c.x + .18, .68 - c.x)), ('AL', lambda c: mn(.060 - c.a, c.x - .50, c.y - (.28 + .62 * np.maximum(c.x - .55, 0)), .985 - c.x, .0035 - np.abs(c.a - .056))), ('AA', lambda c: mn(-.20 - c.x, c.y - .48))], .0110, 9e-4, crop=lambda c: mx(mn(belt(c.x) + .004 - c.y, .77 - c.a, c.x + .55), mn(-.34 - c.x, .945 - c.y)))
    ustun(); kozgu(.78, .955, 0, .095); q = t4orindiq(-.03, err=7e-4); q[2][q[2] == K['AA']] = K['AA']; OUT.append(q); abzal(q, .336, (.47, .93)); abzal(q, -.336, (.47, .93))
    # haydovchi displeyi: karbon g'ilofda
    R_ = rot('z', -.16); add(box((.958, .742, -.33), (.030, .128, .262), R_, .006), 'CF'); add(box((.944, .744, -.33), (.008, .112, .246), R_, .002), 'GB'); add(rod((.97, .70, -.33), (1.04, .64, -.33), .016), 'AL')
    # markaziy ko'prikdagi tumblerlar va qizil o'chirgich
    a, b = nv([.958, .668, 0]), nv([.735, .482, 0]); u = (b - a) / np.linalg.norm(b - a); nn = nv([u[1], -u[0], 0]); nn = nn if nn[1] > 0 else -nn; Rk = np.stack([u, nn, np.cross(u, nn)], 1)
    for i in range(5):
        for j in range(3): c = a + (b - a) * (.12 + i * .17) + nn * .004 + nv([0, 0, (j - 1) * .034]); add(cyl(c - nn * .003, c + nn * .003, .0080, n=18), 'AL'); add(rod(c + nn * .002, c + nn * .020 + u * (.007 if (i + j) % 2 else -.007), .0022, .0032, 8), 'IM')
    c = a + (b - a) * 1.02 + nn * .004; add(cyl(c, c + nn * .010, .0200, .0185, 28), 'AL'); add(cyl(c + nn * .010, c + nn * .020, .0150, .0130, 24), 'S1'); tugma(a + (b - a) * .02 + nn * .003, Rk, 1, 4, .02, .026, (.013, .007, .019), 'S1')
    c = nv([.585, .418, 0]); addf(lambda X, Y, Z: smin(cap(c, c + nv([-.012, .100, 0]), .010, .012)(X, Y, Z), ell(c + nv([-.016, .118, 0]), (.021, .026, .021))(X, Y, Z), .015), ((.53, .63), (.40, .58), (-.03, .03)), 'AL', (), .0035, 2.5e-4); add(cyl(c - nv([0, .004, 0]), c + nv([0, .008, 0]), .034, .030, 30), 'AL') # ketma-ket quti dastagi
    for dz, w, h in ((.090, .050, .120), (-.005, .050, .090), (-.095, .050, .090)): add(box((1.16, .265, -.33 + dz), (.006, h, w), rot('z', -.38), .002), 'AL'); add(uni(*[cyl(nv([1.16, .265, -.33 + dz]) + rot('z', -.38) @ nv([-.0035, k * h / 5, m_ * .012]), nv([1.16, .265, -.33 + dz]) + rot('z', -.38) @ nv([-.0055, k * h / 5, m_ * .012]), .004, n=10) for k in (-1.6, -.5, .6, 1.7) for m_ in (-1, 1)]), 'IM'); add(rod((1.168, .285, -.33 + dz), (1.25, .46, -.33 + dz), .007), 'AL')
    for s in (1, -1): # po'lat karkas, eshik ipi, yong'in o'chirgich
        krk = [[(-.38, .20, .600), (-.42, .62, .610), (-.40, .90, .540), (-.34, 1.010, .400), (-.32, 1.045, .0)], [(-.34, 1.010, .400), (.10, 1.060, .470), (.45, 1.000, .540), (.95, .820, .610), (1.20, .700, .625)], [(-.40, .60, .612), (.25, .38, .655), (.85, .30, .655)]]
        for P in krk: add(sweep(spl([(x, y, z * s) for x, y, z in P], 8), .0180, 14), 'RO')
        add(sweep(spl([(-.10, .615, s * .640), (.05, .590, s * .622), (.20, .615, s * .640)], 6), .0065, 8), 'S1'); add(sweep(spl([(-.28, .650, s * .660), (.25, .645, s * .660), (.85, .655, s * .648)], 8), .0042, 8), 'AL')
    add(cyl((.55, .215, .20), (.55, .215, .50), .050, n=28), 'S1'); add(cyl((.55, .215, .50), (.55, .215, .535), .022, .016, 18), 'IM'); add(uni(*[box((.55, .215, z), (.108, .108, .014), None, .003) - cyl((.55, .215, z - .02), (.55, .215, z + .02), .0505, n=28) for z in (.25, .45)]), 'AL')
    for z in (-.58, .58, .24): c = nv([.992, .672, z]); add(cyl(c + nv([.020, 0, 0]), c - nv([.010, 0, 0]), .034, .031, 30) - cyl(c + nv([.004, 0, 0]), c - nv([.03, 0, 0]), .0270, n=30), 'AL'); add(cyl(c + nv([.0045, 0, 0]), c + nv([.010, 0, 0]), .028, n=24), 'VO'); add(uni(*[box(c + nv([.001, k * .0105, 0]), (.010, .0015, .051 - abs(k) * .009), rot('z', .25)) for k in (-2, -1, 0, 1, 2)]), 'AL')
    return dict(ek=[[.9390, .7445, -.33, .236, .102, -.16, 0]])
# ---------- Mercedes-Maybach ----------
def kreslo(x0, y0, z0, rec=.30, w=.255, cl='LA', orqa=False): # romb chokli katta kreslo; H nuqta x0,y0
    ca, sa = np.cos(rec), np.sin(rec); L = .30 if not orqa else .285
    def romb(a, b, k=.078): p, q = (a + b) / k, (a - b) / k; return np.exp(-((p - np.round(p)) / .11) ** 2) + np.exp(-((q - np.round(q)) / .11) ** 2)
    def f(X, Y, Z):
        X, Y, Z = np.broadcast_arrays(X, Y, Z); X, Y, Z = X - x0, Y - y0, Z - z0; az = np.abs(Z); y1 = Y - .10 * X; c = rb((.13, -.085, 0), (L, .080, w - .035), .060)(X, y1, Z); bo = rb((.12, -.030, w - .022), (L - .01, .058, .036), .034)(X, y1, az); d = smin(c, bo, .035); d = d + .0060 * romb(X, Z) * ss(-.02, .005, y1) * ss(w - .055, w - .085, az) * ss(-.13, -.07, X) * ss(L + .09, L + .03, X)
        u = (Y + .05) * ca - (X + .145) * sa; v = (X + .145) * ca + (Y + .05) * sa; wd = w - .010 - .040 * ss(.40, .62, u); q1, q2, q3 = np.abs(v) - .078 + .055, az - wd + .055, np.abs(u - .305) - .345 + .055; b = np.sqrt(np.maximum(q1, 0) ** 2 + np.maximum(q2, 0) ** 2 + np.maximum(q3, 0) ** 2) + np.minimum(np.maximum(np.maximum(q1, q2), q3), 0) - .055; bb = np.sqrt(np.maximum(np.abs(u - .30) - .24, 0) ** 2 + ((v - .055) / 1.15) ** 2 + (az - wd + .030) ** 2) - .038; b = smin(b, bb, .035); b = b + .0060 * romb(u, Z) * ss(.050, .070, v) * ss(w - .065, w - .095, az) * ss(.07, .12, u) * ss(.60, .55, u); return smin(d, b, .030)
    def bk(c): X, Y = c.x - x0, c.y - y0; v = (X + .145) * ca + (Y + .05) * sa; u = (Y + .05) * ca - (X + .145) * sa; return mn(-.045 - v, u + .02)
    addf(f, ((x0 - .52, x0 + .48), (y0 - .20, y0 + .68), (z0 - w - .03, z0 + w + .03)), cl, [('LE', bk)], .0072, 6e-4)
    g = lambda u, v, z: nv([x0 - .145 + v * ca - u * sa, y0 - .05 + u * ca + v * sa, z0 + z]); c = g(.775, .005, 0); addf(lambda X, Y, Z: rb(tuple(c), (.050, .082, .135), .045, 0, rec)(X, Y, Z), ((c[0] - .10, c[0] + .10), (c[1] - .12, c[1] + .12), (z0 - .16, z0 + .16)), cl, (), .0065, 4e-4); p = g(.745, .062, 0); addf(lambda X, Y, Z: rb(tuple(p), (.032, .060, .118), .030, 0, rec)(X, Y, Z), ((p[0] - .08, p[0] + .08), (p[1] - .09, p[1] + .09), (z0 - .14, z0 + .14)), cl, (), .0060, 4e-4) # bosh suyanchig'i va yostiqchasi
    for s in (1, -1): add(rod(g(.62, -.005, s * .055), g(.74, -.005, s * .055), .0065), 'CR')
def maybach():
    sh = np.load(D + 'nm_maybach.npz'); k = (sh['O'] == 15); P, N = sh['P'][k], sh['N'][k]; l = comps(P); lo = np.array([P[l == j].reshape(-1, 3).min(0) for j in range(l.max() + 1)]); hi = np.array([P[l == j].reshape(-1, 3).max(0) for j in range(l.max() + 1)])
    for j in range(len(lo)): # qobiq: ustunlar, shift, polning o'zi; eski qo'pol o'rindiq va panel tashlanadi
        a, b = lo[j], hi[j]; cl = 'AA' if a[1] > 1.02 and b[0] - a[0] > .5 or (a[1] > 1.02 and max(abs(a[2]), abs(b[2])) > .6) or (b[0] - a[0] > 3 and a[1] > .7) else 'LE' if b[0] - a[0] > 2.2 and max(abs(a[2]), abs(b[2])) > .8 and min(abs(a[2]), abs(b[2])) > .6 else 'AA' if b[1] < .45 or (a[0] < -2.2) else None
        if b[1] - a[1] > .5 and b[0] - a[0] < .35 and min(abs(a[2]), abs(b[2])) > .6 and b[1] > 1.25: cl = 'AA'
        if a[1] > 1.2 and b[2] - a[2] < .35 and a[0] > .3: cl = None
        if cl: q = l == j; OUT.append(simp(*weld(P[q], silliq(P[q], 45), np.full(int(q.sum()), K[cl])), 8e-4, wn=.01))
    ZD = EYE[2]; kreslo(-.02, .560, ZD, .26); kreslo(-.02, .560, -ZD, .26); kreslo(-1.02, .560, -.44, .40, orqa=True); kreslo(-1.02, .560, .44, .40, orqa=True)
    dash = [(1.7, .900), (1.30, .928), (1.08, .945), (.90, .965), (.755, .962), (.690, .942), (.668, .905), (.690, .840), (.745, .770), (.83, .700), (.98, .650), (1.2, .62), (1.7, .60)]; kon = [(1.1, .930), (.742, .925), (.690, .880), (.600, .735), (.505, .628), (.380, .585), (.10, .570), (-.25, .572), (-.44, .590), (-.50, .560), (-.50, .20), (1.1, .20)]
    def f(X, Y, Z): X, Y, Z = np.broadcast_arrays(X, Y, Z); az = np.abs(Z); d = smax(sdpoly(dash, X, Y, .022), az - .790 + .09 * ss(.85, 1.15, X), .03); k = smax(sdpoly(kon, X, Y, .022), az - (.128 + .030 * ss(.45, .72, X) - .012 * ss(.2, -.3, X)), .026); return smin(d, k, .045)
    ko = lambda c: mn(.118 - c.a, (c.nx * -.55 + c.ny - .45) * .03, .742 - c.x)
    addf(f, ((-.54, 1.28), (.19, 1.0), (-.82, .82)), 'LE', [('LA', lambda c: mn(.790 - c.y, c.x - .60, c.a - .15)), ('KU', lambda c: mn(c.y - .795, .905 - c.y, .80 - c.x, (-c.nx - .25) * .04, c.a - .165)), ('KU', ko), ('LA', lambda c: mn(.118 - c.a, (c.ny - .4) * .03, .10 - c.x, c.x + .43)), ('LE', lambda c: mn(.45 - c.y, .02 + 0 * c.x))], .0100, 7e-4)
    ustun(); kozgu(.445, 1.305, 0, .125); pedal(.90, .36, ZD); R_ = rot('z', -.13); zx = ZD
    add(box((.612, 1.000, zx), (.014, .128, .330), R_, .005), 'GB'); add(hull(box((.650, .960, zx), (.03, .02, .22)), box((.640, .990, zx), (.02, .02, .26))), 'GB') # haydovchi displeyi
    th = -.600; c0 = nv([.6050, .7560, 0]); Rc = rot('z', th); add(box(c0 + Rc @ nv([.004, 0, 0]), (.012, .292, .192), Rc, .004), 'GB'); add(box(c0 + Rc @ nv([.0065, 0, 0]), (.012, .300, .200), Rc, .004), 'CR') # markaziy ekran
    for z in (-.165, -.055, .055, .165): panjur((.674, .928, z), .098, .030, 3, 'IP', 'CR', .12)
    for s in (1, -1): panjur((.680, .915, s * .700), .098, .046, 4, 'IP', 'CR', .10)
    for y, r in ((.908, .0022), (.792, .0022)): add(sweep(spl([(.672 + (.0 if y > .85 else .050), y, .190), (.670 + (.0 if y > .85 else .050), y, .45), (.676 + (.0 if y > .85 else .050), y, .74)], 8), r, 8), 'CR')
    add(sweep(spl([(.6725, .903, .192), (.6705, .903, .45), (.6765, .903, .74)], 8), .0024, 8), 'IL'); add(sweep(spl([(.6725, .903, -.192), (.6705, .903, -.45), (.6765, .903, -.74)], 8), .0024, 8), 'IL') # ichki yoritish chizig'i
    tugma((.455, .612, 0), rot('z', .34), 1, 5, .02, .034, (.016, .006, .029), 'GB'); add(box((.30, .588, 0), (.17, .006, .17), rot('z', .05), .002), 'GB'); add(uni(box((.225, .592, .0), (.11, .010, .165), rot('z', .05), .003)), 'KU')
    c = nv([.125, .578, 0]); add(cyl(c, c + nv([0, .012, 0]), .020, .018, 28), 'CR'); add(box((-.20, .596, 0), (.38, .030, .205), None, .010), 'LA'); chok([(-.38, .6125, .062), (-.2, .6125, .062), (-.02, .6125, .062)]); chok([(-.38, .6125, -.062), (-.2, .6125, -.062), (-.02, .6125, -.062)])
    for s in (1, -1): # eshiklar: old va orqa
        for xa, xb, xm in ((-.28, .76, .30), (-1.36, -.34, -.80)):
            h, m_ = (xb - xa) / 2, (xa + xb) / 2; addf(lambda X, Y, Z: smin(rb((m_, .735, .800), (h, .265, .030), .022)(X, Y, Z), rb((m_ - .02, .745, .752), (h * .74, .036, .046), .030)(X, Y, Z), .030), ((xa - .02, xb + .02), (.45, 1.02), (.69, .84)), 'LE', [('LA', lambda c: mn(.700 - c.y, c.y - .50)), ('KU', lambda c: mn(c.y - .842, .915 - c.y, (-c.nz - .5) * .05)), ('LA', lambda c: mn((c.ny - .4) * .03, .79 - c.y))], .0090, 6e-4); q = OUT.pop(); OUT.append(((q[0] * [1, 1, s]).astype('f4'), (q[1] * [1, 1, s]).astype('f4'), q[2], q[3] if s > 0 else q[3][:, ::-1]))
            for y in (.840, .917): add(sweep(nv([(xa + .04, y, s * .7715), (m_, y, s * .7705), (xb - .04, y, s * .7715)]), .0020, 8), 'CR')
            add(sweep(nv([(xa + .05, .834, s * .7720), (m_, .834, s * .7710), (xb - .05, .834, s * .7720)]), .0024, 8), 'IL'); add(rod((xm + .06, .880, s * .758), (xm + .19, .884, s * .758), .0085), 'CR'); add(cyl((xm + .30 if xa > -1 else xa + .16, .585, s * .772), (xm + .30 if xa > -1 else xa + .16, .585, s * .764), .072, .070, 32), 'CR'); add(cyl((xm + .30 if xa > -1 else xa + .16, .585, s * .765), (xm + .30 if xa > -1 else xa + .16, .585, s * .7625), .066, n=32), 'IM'); tugma((xm - .02, .786, s * .742), rot('z', 0), 4, 1, .027, .02, (.021, .008, .017), 'GB')
    addf(lambda X, Y, Z: smin(rb((-.98, .530, 0), (.34, .075, .135), .035, 0, .04)(X, Y, Z), rb((-1.26, .78, 0), (.060, .26, .125), .035, 0, .40)(X, Y, Z), .03), ((-1.50, -.60), (.40, 1.10), (-.16, .16)), 'LA', [('KU', lambda c: mn(.100 - c.a, (c.ny - .8) * .03, c.x + 1.16, .62 - c.y))], .0090, 6e-4); add(box((-.66, .700, 0), (.030, .20, .22), rot('z', .12), .008), 'GB') # orqa tirsak va ekran
    for s in (1, -1): add(box((-.415, .930, s * abs(ZD)), (.016, .150, .250), rot('z', .28), .006), 'GB') # old suyanchiq ortidagi ekranlar
    chok([(.668, .952, -.16), (.664, .954, 0), (.668, .952, .16)])
    return dict(ek=[[.6048, 1.0005, zx, .300, .112, -.13, 0], [*(c0 + Rc @ nv([-.0026, 0, 0])).tolist(), .176, .276, th, 1]])
def rul(st):
    if st == 'vaz': return vaz_rul()
    q = Qur()
    if st == 'maybach': # ikki qavatli kegaylar, charm chambarak, yulduz
        halqa(q, .1865, .0150, 'LE', 110, 16)
        for s in (1, -1):
            for y0, y1, w0, w1 in ((.022, .030, .0150, .0120), (-.018, -.008, .0150, .0120)): q(hull(cyl((-.006, y0, s * .050), (.008, y0, s * .050), w0, w0, 16), cyl((-.005, y1, s * .174), (.005, y1, s * .174), w1, w1, 16)), 'GB'); q(sweep(nv([(-.0072, y0 + w0 * .92, s * .056), (-.0062, (y0 + y1) / 2 + (w0 + w1) * .47, s * .11), (-.0055, y1 + w1 * .92, s * .168)]), .0011, 6), 'CR')
            q(rod((.0, -.045, s * .020), (.0, -.174, s * .034), .0075, .0065, 12), 'CR')
            for k in range(3): q(box((-.0068, .024, s * (.082 + k * .024)), (.0020, .010, .014)), 'IP')
        hub = lambda X, Y, Z: smax(np.hypot((Y + .004) / .92, Z) - .062, np.abs(X + .010) - .026 + 2.1 * (Y * Y + Z * Z), .012); V, N, T = sdf(hub, ((-.05, .03), (-.08, .08), (-.08, .08)), .004, 2.5e-4); q(V[T], 'LE'); yulduzcha(q, (-.0370, .0, 0), .0195); q(cyl((.004, 0, 0), (.050, 0, 0), .046, n=28), 'IP')
        for s in (1, -1): w = [(.0, -.014), (.040, -.020), (.050, -.006), (.046, .026), (.0, .016)]; q(prism([(s * u_, v_) for u_, v_ in w], .0035).transform(np.concatenate([np.stack([nv([0, 0, 1]), nv([0, 1, 0]), nv([1, 0, 0])], 1), nv([[.026], [.006], [s * .100]])], 1)), 'CR')
    if st == 'huayra': # tagi kesik, o'rtasi karbon plastina, rangli tugmalar
        kes_ = lambda y: np.where(y < -.128, -.128 + (y + .128) * .18, np.where(y > .150, .150 + (y - .150) * .25, y)); t = np.linspace(0, 2 * np.pi, 121)[:-1]; y, z = kes_(.172 * np.sin(t)), .174 * np.cos(t); rr = .0145 + .0035 * np.clip((np.abs(z) / .174 - .62) / .3, 0, 1) ** 1.3; ring = sweep(np.stack([0 * t, y, z], 1), rr, 14, closed=True); c = ring.mean(1); up = np.abs(c[:, 2]) < .082; q(ring[~up], 'AA', ang=70); q(ring[up], 'CF', ang=70)
        pl = [(-.100, .050), (-.048, .072), (.048, .072), (.100, .050), (.108, .012), (.088, -.040), (.046, -.066), (-.046, -.066), (-.088, -.040), (-.108, .012)]; M = np.stack([nv([0, 0, 1]), nv([0, 1, 0]), nv([-1, 0, 0])], 1); q(at(prism(pl, .016, .003), M, (0, 0, 0)), 'CF')
        for s in (1, -1):
            q(hull(cyl((-.007, .020, s * .096), (.007, .020, s * .096), .024, n=16), cyl((-.006, .016, s * .165), (.006, .016, s * .165), .016, n=16)), 'CF'); q(hull(cyl((-.006, -.058, s * .030), (.006, -.058, s * .030), .014, n=14), cyl((-.005, -.128, s * .040), (.005, -.128, s * .040), .011, n=14)), 'CF')
            for (y_, z_, r_), cl in zip(((.040, .084, .0095), (.012, .094, .0095), (-.016, .084, .0095), (.052, .052, .0080), (-.044, .050, .0110)), ('S1', 'B1', 'EO', 'KU', 'AL') if s > 0 else ('EO', 'S2', 'KU', 'S1', 'AL')): q(cyl((-.0100, y_, s * z_), (-.0070, y_, s * z_), r_ * 1.28, n=20), 'AL'); q(cyl((-.0150, y_, s * z_), (-.0095, y_, s * z_), r_ * .92, r_, 20), cl)
            w = [(.0, -.016), (.048, -.026), (.062, -.004), (.058, .038), (.042, .048), (.0, .022)]; q(prism([(s * u_, v_) for u_, v_ in w], .0035).transform(np.concatenate([np.stack([nv([0, 0, 1]), nv([0, 1, 0]), nv([1, 0, 0])], 1), nv([[.026], [.014], [s * .078]])], 1)), 'AL')
        q(cyl((-.0115, .014, 0), (-.0080, .014, 0), .030, n=32).scale((1, .62, 1)), 'AL'); q(cyl((-.0128, .014, 0), (-.0105, .014, 0), .0265, n=32).scale((1, .60, 1)), 'GB'); q(uni(cyl((.008, 0, 0), (.030, 0, 0), .032, n=28), cyl((.028, 0, 0), (.050, 0, 0), .040, n=28)), 'AL')
    return q.mesh(ang=42, err=2e-4, rays=36, dist=.10)[:5]
