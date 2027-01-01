# osma: har burchak uchun nuqtalar va qattiq jismlar. Mahalliy koordinata: markaz - g'ildirak o'qi, x oldinga, y tepaga, z tashqariga
# suyaklar: 0 kuzov, 1 mushtak(g'ildirak bilan), 2 pastki richag, 3 ustki richag, 4 amortizator tanasi, 5 shtok, 6 prujina, 7 rul tortqisi, 8 turtgich, 9 koromislo, 10 stabilizator, 11 stabilizator tortqisi, 12 yarim o'q, 13 qo'shimcha richag
from yasa import *; import sys, json
P_ = dict( # LB/UB sharli tayanch, LP/UP ichki o'q (old,orqa), T/B amortizator tepasi/pasti, S prujina oralig'i, TI/TO rul tortqisi
    m4=[dict(kind='strut', LB=(.004, -.112, -.052), LP=((-.012, -.082, -.40), (-.012, -.082, -.40)), T2=(.32, -.066, -.33), T=(-.040, .505, -.165), B=(-.004, .040, -.092), S=(.115, .335), R=.066, w=.0062, n=5.6, TO=(.128, -.050, -.050), TI=(.138, -.036, -.37), AB=(.20, -.025, -.47), AL=(.075, -.03, -.17), hub=.052),
        dict(kind='five', LB=(-.012, -.128, -.055), LP=((-.02, -.105, -.45), (-.02, -.105, -.45)), UB=(.012, .118, -.085), UP=((.03, .150, -.36), (.03, .150, -.36)), T=(-.105, .455, -.170), B=(-.098, -.070, -.085), S=(.0, .0), TO=(-.135, -.030, -.060), TI=(-.140, -.018, -.44), TR=(.34, -.02, -.10), SP=((-.02, -.085, -.245), (-.02, .165, -.262)), R=.058, w=.0075, n=5.2, AB=(-.21, .02, -.47), DS=-.50, hub=.055)],
    svj=[dict(kind='push', LB=(.004, -.118, -.060), LP=((.14, -.108, -.44), (-.15, -.108, -.44)), UB=(-.012, .128, -.090), UP=((.10, .140, -.40), (-.14, .140, -.40)), PR=(.002, -.092, -.110), K0=(.0, .265, -.405), KP=(.0, .205, -.445), KD=(.0, .300, -.470), T=(.0, .315, -.790), R=.047, w=.0062, n=6.5, TO=(.125, -.03, -.055), TI=(.130, -.022, -.42), AB=(-.16, .25, -.56), DS=-.47, hub=.055),
         dict(kind='push', LB=(.004, -.128, -.075), LP=((.17, -.112, -.47), (-.17, -.112, -.47)), UB=(-.004, .135, -.100), UP=((.12, .150, -.42), (-.16, .150, -.42)), PR=(.004, -.100, -.125), K0=(-.004, .285, -.390), KP=(-.004, .225, -.430), KD=(-.004, .325, -.450), T=(-.004, .345, -.770), R=.050, w=.0070, n=6.2, TO=(-.135, -.03, -.070), TI=(-.140, -.02, -.44), AB=(-.18, .27, -.54), DS=-.52, hub=.060)],
    t4=[dict(kind='push', LB=(.004, -.118, -.060), LP=((.15, -.108, -.45), (-.15, -.108, -.45)), UB=(-.012, .128, -.090), UP=((.11, .140, -.40), (-.14, .140, -.40)), PR=(.002, -.092, -.110), K0=(.0, .245, -.420), KP=(.0, .185, -.455), KD=(.0, .275, -.485), T=(.0, .285, -.800), R=.047, w=.0062, n=6.5, TO=(.125, -.03, -.055), TI=(.130, -.022, -.42), AB=(-.16, .23, -.56), DS=-.47, hub=.055),
        dict(kind='coil', LB=(.004, -.132, -.075), LP=((.17, -.115, -.47), (-.17, -.115, -.47)), UB=(-.004, .140, -.100), UP=((.12, .155, -.42), (-.16, .155, -.42)), T=(.030, .430, -.340), B=(.012, -.085, -.200), S=(.05, .300), R=.052, w=.0070, n=6.0, TO=(-.135, -.03, -.070), TI=(-.140, -.02, -.44), AB=(-.20, -.02, -.50), DS=-.50, hub=.060)],
    chiron=[dict(kind='coil', LB=(.004, -.122, -.060), LP=((.17, -.108, -.45), (-.16, -.108, -.45)), UB=(-.012, .140, -.090), UP=((.12, .155, -.40), (-.15, .155, -.40)), T=(-.020, .455, -.330), B=(-.010, -.080, -.185), S=(.05, .310), R=.052, w=.0070, n=6.0, TO=(.128, -.03, -.055), TI=(.132, -.022, -.43), AB=(-.20, -.02, -.52), DS=-.48, hub=.060),
            dict(kind='coil', LB=(.004, -.132, -.075), LP=((.19, -.115, -.47), (-.18, -.115, -.47)), UB=(-.004, .150, -.100), UP=((.13, .165, -.42), (-.17, .165, -.42)), T=(.035, .470, -.345), B=(.014, -.085, -.200), S=(.05, .320), R=.056, w=.0078, n=5.8, TO=(-.140, -.03, -.070), TI=(-.145, -.02, -.44), AB=(-.21, -.02, -.52), DS=-.52, hub=.066)],
    r8=[dict(kind='coil', LB=(.004, -.118, -.070), LP=((.17, -.105, -.42), (-.15, -.105, -.42)), UB=(-.012, .130, -.095), UP=((.11, .145, -.37), (-.14, .145, -.37)), T=(-.015, .395, -.290), B=(-.008, -.078, -.180), S=(.05, .285), R=.042, w=.0068, n=6.5, TO=(.128, -.03, -.06), TI=(.132, -.022, -.41), AB=(-.19, -.02, -.50), hub=.060),
        dict(kind='coil', LB=(.004, -.130, -.080), LP=((.17, -.112, -.44), (-.17, -.112, -.44)), UB=(-.004, .145, -.105), UP=((.12, .160, -.39), (-.16, .160, -.39)), T=(.030, .420, -.315), B=(.012, -.083, -.195), S=(.05, .300), R=.044, w=.0074, n=6.2, TO=(-.138, -.03, -.075), TI=(-.142, -.02, -.42), AB=(-.21, -.02, -.50), DS=-.50, hub=.064)],
    m3=[dict(kind='strut', LB=(.004, -.110, -.060), LP=((-.012, -.082, -.40), (-.012, -.082, -.40)), T2=(.32, -.066, -.34), T=(-.045, .455, -.170), B=(-.004, .040, -.098), S=(.105, .320), R=.046, w=.0070, n=6.4, TO=(.128, -.050, -.055), TI=(.138, -.036, -.38), AB=(.20, -.025, -.48), hub=.056),
        dict(kind='coil', LB=(.0, -.126, -.070), LP=((.10, -.105, -.43), (-.14, -.105, -.43)), UB=(.008, .128, -.095), UP=((.08, .150, -.37), (-.10, .150, -.37)), T=(-.060, .425, -.215), B=(-.050, -.070, -.150), S=(.05, .285), R=.042, w=.0072, n=6.0, TO=(-.135, -.030, -.065), TI=(-.140, -.018, -.43), TR=(.34, -.02, -.12), AB=(-.21, .02, -.48), DS=-.50, hub=.060)],
    agera=[dict(kind='push', LB=(.004, -.118, -.060), LP=((.15, -.108, -.45), (-.15, -.108, -.45)), UB=(-.012, .128, -.090), UP=((.11, .140, -.40), (-.14, .140, -.40)), PR=(.002, -.092, -.110), K0=(.0, .240, -.415), KP=(.0, .180, -.450), KD=(.0, .270, -.480), T=(.0, .278, -.795), R=.044, w=.0066, n=6.6, TO=(.125, -.03, -.055), TI=(.130, -.022, -.42), AB=(-.16, .23, -.56), hub=.057),
           dict(kind='push', LB=(.004, -.128, -.075), LP=((.17, -.112, -.47), (-.17, -.112, -.47)), UB=(-.004, .135, -.100), UP=((.12, .150, -.42), (-.16, .150, -.42)), PR=(.004, -.100, -.125), K0=(-.004, .285, -.390), KP=(-.004, .225, -.430), KD=(-.004, .325, -.450), T=(-.004, .345, -.770), R=.048, w=.0074, n=6.2, TO=(-.135, -.03, -.070), TI=(-.140, -.02, -.44), AB=(-.18, .27, -.54), DS=-.52, hub=.062)])
from osma8 import P8; P_.update(P8)
def lerp(a, b, t): return nv(a) + (nv(b) - nv(a)) * t
def qanotcha(a, b, w0, w1, h): # yupqa, havoni kesadigan poyga richagi: ellips kesim (eni x bo'ylab)
    a, b = nv(a), nv(b); pr = [(np.cos(u), np.sin(u)) for u in np.linspace(0, 2 * np.pi, 13)[:-1]]; d = (b - a) / np.linalg.norm(b - a); x = nv([1, 0, 0]) - d * d[0]; x /= np.linalg.norm(x); y = np.cross(d, x); L = []
    for p, w in ((a, w0), (b, w1)): L.append([p + x * c * w + y * s * h for c, s in pr])
    return MF.hull_points(np.array(L[0] + L[1], 'f8'))
def arm(q, pts, pv, b, r=.013, cls='AR', web=True): # richag: ichki ikki vtulka va tashqi sharli tayanch
    o = nv(pts); p0, p1 = map(nv, pv); same = np.allclose(p0, p1); L = [p0] if same else [p0, p1]; body = [rod(p, o, r * 1.0, r * 1.15) for p in L]
    if not same and web: m0, m1 = lerp(p0, o, .62), lerp(p1, o, .62); body.append(hull(ball(m0, r * .8, 10), ball(m1, r * .8, 10), ball(o, r, 10))); n0, n1 = lerp(p0, o, .22), lerp(p1, o, .22); body.append(rod(n0, n1, r * .75))
    q(uni(*body), cls, b); q(uni(ball(o, r * 1.55, 14), cyl(o - [0, r * 1.7, 0], o + [0, r * 1.5, 0], r * 1.1, r * .85, 14)), 'SH', b)
    for p in L: ax = nv([1, 0, 0]); q(cyl(p - ax * r * 1.75, p + ax * r * 1.75, r * 1.65, n=16), cls, b); q(cyl(p - ax * r * 2.1, p + ax * r * 2.1, r * 1.15, n=14), 'RB2', b); q(cyl(p - ax * r * 2.5, p + ax * r * 2.5, r * .5, n=8), 'SH', b)
def yostiq(q, T, d, a, b, R): # havo yostig'i: buramali rezina qop (prujina suyagi bilan cho'ziladi)
    z = np.linspace(0, 1, 34); r = R * np.interp(z, [0, .05, .60, .70, .84, .93, 1], [.86, .92, .95, 1.06, 1.08, .90, .62]); q(sweep(np.stack([T + d * (a + (b - a) * u) for u in z]), r, 26), 'RB2', 6); [q(cyl(T + d * (a + (b - a) * u - .004), T + d * (a + (b - a) * u + .004), R * 1.0, n=30), 'AL', 6) for u in (.03, .58)]
def shock(q, T, B, R, w, n, s0, s1, up, spring='SP', col='DB', rr=.024, sr=.0095, res=False, havo=0): # T kuzovda (yoki koromislo), B pastda; up: tana tepada
    T, B = nv(T), nv(B); L = np.linalg.norm(B - T); d = (B - T) / L; body, shaft = (4, 5); O, E = (T, B) if up else (B, T); u = d if up else -d; bl = L * .56; q(uni(cyl(O + u * .02, O + u * bl, rr, n=24), cyl(O + u * (bl - .012), O + u * (bl + .006), rr * 1.12, n=24), cyl(O + u * .015, O + u * .035, rr * 1.1, n=24)), col, body); q(cyl(O + u * (bl * .5), E - u * .015, sr, n=14), 'SH', shaft); q(uni(cyl(E - u * .034, E - u * .010, sr * 1.7, n=14)), 'DB', shaft); q(cyl(E - u * .075, E - u * .034, sr * 2.1, sr * 1.6, 14), 'RB2', shaft)
    for p, b in ((O, body), (E, shaft)): a = np.cross(u, [1, 0, 0]); a = nv([1, 0, 0]); q(cyl(p - a * .015, p + a * .015, .019, n=18), 'AL', b); q(cyl(p - a * .019, p + a * .019, .0075, n=12), 'SH', b)
    if s1 > s0:
        a, b = (s0, s1); yostiq(q, T, d, a, b, R) if havo else q(coil(T + d * a, T + d * b, R, w, n), spring, 6); lo = (4 if not up else 5); hi = (4 if up else 5)
        q(cyl(T + d * (a - .010), T + d * a, R * 1.12, n=30), 'AL', hi); q(cyl(T + d * b, T + d * (b + .009), R * 1.12, R * .8, 30), 'AL', lo)
        if up: q(uni(cyl(T + d * (b + .004), T + d * (b + .03), sr * 2.6, n=18)), 'AL', 5)
        else: q(uni(cyl(T + d * (b - .004), T + d * (b + .05), rr * 1.35, n=26)), 'AL', 4)
    if res: e = np.cross(d, [1, 0, 0]); e /= np.linalg.norm(e); c = T + d * .06 + e * (R + w + .022); q(cyl(c, c + d * .13, .019, n=20), 'AC', body); q(cyl(c + d * .13, c + d * .136, .016, .012, 20), 'SH', body); q(rod(T + d * .035 + e * .02, c + d * .008, .010), 'AL', body)
def torlar(q, p): # Formula 2: tashqarida turgan ellips richaglar, turtgich
    for k, o, b in (('LP', 'LB', 2), ('UP', 'UB', 3)):
        O = nv(p[o]); q(uni(*[qanotcha(a, O + [s, 0, 0], .030, .022, .0085) for a, s in zip(map(nv, p[k]), (.014, -.014))], ball(O, .020, 12)), 'CM', b); q(cyl(O - [0, .026, 0], O + [0, .026, 0], .012, n=12), 'SH', b)
        for a in p[k]: a = nv(a); d = O - a; d /= np.linalg.norm(d); q(qanotcha(a - d * .012, a + d * .030, .036, .034, .0115), 'GB', b)
    q(qanotcha(nv(p['K0']), nv(p['PR']), .021, .018, .0088), 'CM', 8); q(ball(nv(p['PR']), .013, 12), 'SH', 8)
def koprik(q, p): # yaxlit orqa o'q: quvur, differensial korpusi, bo'ylama richag ushlagichi
    O, C = nv(p['LB']), nv(p['LP'][0]); d = (C - O) / np.linalg.norm(C - O); q(uni(cyl(O - d * .02, O + d * .10, .058, .046, 24), cyl(O + d * .08, C - d * .10, .044, .050, 24), cyl(C - d * .16, C - d * .08, .050, .105, 24), hull(ball(C, .128, 20), ball(C + [.10, .01, .012], .070, 16)), cyl(C + [.10, .01, .012], C + [.205, .02, .012], .052, .040, 20)), 'AR', 2); q(cyl(C + [-.118, 0, 0], C + [-.140, 0, 0], .092, .078, 24), 'SH', 2)
    for a in np.arange(8) * np.pi / 4: c = C + [-.128, np.sin(a) * .080, np.cos(a) * .080]; q(cyl(c, c - [.014, 0, 0], .0075, n=8), 'SH', 2)
    S = nv(p['SP'][0]); q(uni(hull(cyl([S[0], -.03, S[2]], [S[0], S[1] - .010, S[2]], .040, p['R'] * 1.02, 24), ball([0, 0, S[2]], .045, 12))), 'AR', 2)
def korner(car, ax):
    p = P_[car][ax]; q = Qur(); k = p['kind']; hb = p['hub']; LB = nv(p['LB']); r1 = .0145 if car == 'm4' else .0150; F = ax == 0
    # mushtak (upright): podshipnik uyasi + shoxlar
    c0, c1 = nv([0, 0, -.095]), nv([0, 0, -.028]); parts = [cyl(c0, c1, hb + .010, hb + .004, 28), hull(cyl([0, -.02, -.085], [0, -.02, -.045], hb * .75, n=16), ball(LB + [0, .022, 0], .021, 12))]
    if 'UB' in p: parts.append(hull(cyl([0, .02, -.088], [0, .02, -.055], hb * .72, n=16), ball(nv(p['UB']) - [0, .020, 0], .019, 12)))
    if k == 'strut': B = nv(p['B']); d = nv(p['T']) - B; d /= np.linalg.norm(d); parts.append(hull(cyl([0, .02, -.088], [0, .02, -.050], hb * .8, n=16), cyl(B - d * .02, B + d * .06, .032, n=16)))
    TO = nv(p['TO']); parts.append(hull(cyl([0, 0, -.085], [0, 0, -.055], hb * .45, n=12), ball(TO, .015, 12))); 
    if k == 'five': parts.append(hull(ball((-.02, -.03, -.07), .03, 12), ball(nv(p['B']), .019, 12)))
    q(uni(*parts) - cyl([0, 0, -.12], [0, 0, 0], hb * .62, n=24), 'UP', 1); q(cyl([0, 0, -.075], [0, 0, -.018], hb * .60, n=24), 'SH', 1); q(cyl([0, 0, -.030], [0, 0, -.018], hb * 1.25, n=30), 'SH', 1)
    if 'tor' in p: torlar(q, p)
    elif 'kop' in p: koprik(q, p)
    else: arm(q, LB, p['LP'], 2, r1)
    if 'T2' in p: arm(q, LB + [.018, .0, -.012], (p['T2'], p['T2']), 13, r1 * .95)
    if 'TR' in p: arm(q, (.030, -.075, -.075), (p['TR'], p['TR']), 13, r1 * .9)
    if 'UB' in p and 'tor' not in p: arm(q, p['UB'], p['UP'], 3, r1 * .85)
    TI = nv(p['TI'])
    if 'tor' in p: q(qanotcha(TI, TO, .017, .013, .0070), 'CM', 7)
    else: q(rod(TI, TO, .0078), 'SH', 7); q(ball(TO, .0145, 14), 'AL', 7); q(ball(TI, .0155, 14), 'RB2', 7)
    if F and 'tor' not in p: # rezina gofra
        u = (TI - TO) / np.linalg.norm(TI - TO); z = np.linspace(-.005, .085, 30); q(sweep(TI - u * 0 + np.outer(z, u), .017 + .0045 * np.sin(z * 520), 12), 'RB2', 0)
    if k == 'strut': shock(q, p['T'], p['B'], p['R'], p['w'], p['n'], *p['S'], False, rr=.0265, sr=.011); T = nv(p['T']); q(uni(cyl(T - [0, .004, 0], T + [0, .012, 0], .062, .050, 28)), 'RB2', 0); q(cyl(T + [0, .010, 0], T + [0, .018, 0], .036, n=22), 'AL', 0)
    if k == 'five': shock(q, p['T'], p['B'], 0, 0, 1, 0, 0, True, rr=.0245, sr=.010); a, b = map(nv, p['SP']); q(coil(a, b, p['R'], p['w'], p['n']), 'SP', 6); q(cyl(a - [0, .012, 0], a, p['R'] * 1.15, n=28), 'AR', 2); q(cyl(b, b + [0, .012, 0], p['R'] * 1.1, n=28), 'RB2', 0)
    if k == 'coil': shock(q, p['T'], p['B'], p['R'], p['w'], p['n'], *p['S'], True, res='havo' not in p, havo=p.get('havo'))
    if k == 'push' and 'tor' not in p:
        K0, KP, KD, T, PR = (nv(p[x]) for x in ('K0', 'KP', 'KD', 'T', 'PR')); q(rod(PR, K0, .0098), 'SH', 8); q(uni(ball(PR, .0155, 14), ball(K0, .0155, 14)), 'AL', 8); X = nv([.016, 0, 0]); 
        for s in (1, -1): e = X * s; q(hull(*[cyl(x + e - X * .16, x + e + X * .16, r, n=14) for x, r in ((K0, .014), (KP, .021), (KD, .014))]), 'AR', 9)
        q(cyl(KP - X * 1.7, KP + X * 1.7, .011, n=16), 'SH', 0); q(uni(*[hull(cyl(KP + X * s * 1.5, KP + X * s * 1.8, .018, n=14), box(KP + X * s * 1.65 + [0, -.075, -.02], (.005, .02, .07))) for s in (1, -1)]), 'AL', 0)
        L = np.linalg.norm(KD - T); shock(q, T, KD, p['R'], p['w'], p['n'], .055, L * .80, True, res=True); q(uni(*[hull(cyl(T + X * s * 1.2, T + X * s * 1.5, .016, n=14), box(T + X * s * 1.35 + [0, -.05, -.01], (.005, .015, .05))) for s in (1, -1)]), 'AL', 0)
    if 'DS' in p and not (car == 'm4' and F): z = p['DS']; zz = np.linspace(-.085, -.165, 26); q(sweep(np.stack([0 * zz, 0 * zz, zz], 1), .024 + .020 * (zz + .165) / .08 + .0035 * np.sin(zz * 480), 18), 'RB2', 12); q(cyl([0, 0, -.13], [0, 0, z + .07], .0145, n=18), 'DS', 12); zz = np.linspace(z + .10, z + .02, 26); q(sweep(np.stack([0 * zz, 0 * zz, zz], 1), .024 + .020 * (z + .10 - zz) / .08 + .0035 * np.sin(zz * 480), 18), 'RB2', 12); q(cyl([0, 0, z + .03], [0, 0, z - .03], .047, n=24), 'SH', 12)
    AB = nv(p['AB'])
    s = 1 if F and car != 'm4' else -1; att = lerp(LB, p['LP'][0] if len(p['LP']) else LB, .35) if k != 'push' else nv(p['KD']) * [1, 1, 1] + nv([0, .0, 0]); att = nv([np.sign(AB[0]) * .02, att[1], att[2]]); lev = nv([att[0] + (AB[0] - att[0]) * .12, att[1] + .055, att[2] - .01])
    if 'tor' not in p: q(sweep(spl([lev, lerp(lev, AB, .8), AB, AB + nv([0, 0, -.12]), nv([AB[0], AB[1], AB[2] - .16])], 6), .0105, 12), 'RO', 10); q(uni(rod(att, lev, .0052), ball(att, .0105, 12), ball(lev, .0105, 12)), 'SH', 11)
    m = q.mesh(rays=32, dist=.22); V, N, C, I, A, Bn = m; d = {a: (np.asarray(b).tolist()) for a, b in p.items() if a in ('LB', 'UB', 'LP', 'UP', 'T', 'B', 'S', 'TO', 'TI', 'T2', 'TR', 'PR', 'K0', 'KP', 'KD', 'SP', 'DS', 'AB')}; d.update(kind=k, att=att.tolist(), lev=lev.tolist()); return m, d
if __name__ == '__main__':
    from km import *; from sinf import palet
    car = sys.argv[1]; im = []; pal = palet(); 
    for a, c in dict(SP=(.9, .35, .05), DB=(.25, .25, .28), SH=(.75, .75, .78), AR=(.55, .56, .58), DS=(.35, .35, .37), RB2=(.05, .05, .05), UP=(.6, .6, .62), RO=(.2, .2, .22), AL=(.7, .7, .7), AC=(.8, .3, .05)).items(): pal[K[a]] = c
    for ax in (0, 1):
        (V, N, C, I, A, B), d = korner(car, ax); print(car, ax, d['kind'], len(V), len(I)); s = Soup(V[I], N[I], None, None, None, [], []); col = pal[C[I[:, 0]]] * A[I].mean(1)[:, None]
        for eye in ((1.0, .55, .9), (.9, .35, -1.3)): im.append(shade(s, col, eye, (0, .08, -.26), 36, 480, 480, ssaa=2))
    png(f'ish/shots/os_{car}.png', np.concatenate(im, 1))
