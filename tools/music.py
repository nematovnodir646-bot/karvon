# Karvon: beshta original trek. python music.py nom chiqish_papkasi
import sys, time, wave
from synth import *
def P(s): # "D..e|T.e." -> [(qadam, tovush)]
    s = s.replace('|', '').replace(' ', ''); return [(i, c) for i, c in enumerate(s) if c != '.']
class Song:
    def __init__(s, bpm, bars, spb, root, scale, prog, thirds=2):
        s.bpm = bpm; s.bars = bars; s.spb = spb; s.bar = spb * 4; s.st = 60 / bpm / spb; s.root = root; s.sc = scale; s.prog = prog; s.m = Mix(bars * s.bar * s.st); s.h = np.random.default_rng(int(bpm) + bars); s.kit = {}; s.chf = None
    def t(s, b, k=0.): return (b * s.bar + k) * s.st
    def d(s, g, o=0, alt=0): n = len(s.sc); return s.root + 12 * (o + g // n) + s.sc[g % n] + alt
    def ch(s, b): return s.chf(b) if s.chf else s.prog[b % len(s.prog)]
    def voic(s, b, lo=55, ext=(0, 2, 4)): # yaqin joylashgan akkord
        r = s.ch(b); al = {}
        if isinstance(r, tuple): r, al = r
        o = []
        for e in ext:
            m = s.d(r + e, 0, al.get(e, 0))
            while m < lo: m += 12
            while m >= lo + 12: m -= 12
            o.append(m)
        return sorted(o)
    def r0(s, b): r = s.ch(b); return r[0] if isinstance(r, tuple) else r
    def bass(s, b, lo=31): m = s.d(s.r0(b)); return lo + (m - lo) % 12
    def j(s, sd=.0030): return float(s.h.normal(0, sd))
    def v(s, sp=.10): return float(1 + s.h.uniform(-sp, sp))
    def smp(s, k, f): # bir necha variantli zarba namunasi
        if k not in s.kit: s.kit[k] = [f() for _ in range(4)]
        return s.kit[k][int(s.h.integers(4))]
    def doira(s, b, pat, g=1., tr='doira', f=88):
        K = {'D': (D_dum, 1.0, -.08), 'T': (D_tak, .80, .14), 'e': (D_tek, .42, .20), 'K': (D_kaft, .75, 0)}
        for k, c in P(pat): fn, gg, pan = K[c]; s.m.put(tr, s.t(b, k) + s.j(), s.smp(c + str(f), lambda: fn(f)), gg * g * s.v(), pan)
    def drum(s, b, pat, k, fn, g=1., pan=0., tr=None, gh=.4): # X kuchli, x yumshoq
        for q, c in P(pat):
            s.m.put(tr or k, s.t(b, q) + (0 if k == 'kick' else s.j(.0016)), s.smp(k, fn), g * (1 if c == 'X' else gh) * (1 if k == 'kick' else s.v(.07)), pan)
            if k == 'kick' and c == 'X': s.m.kt.append(s.t(b, q))
    def riff(s, b, seq, inst=dutar, tr='dutar', o=1, g=1., dr=True, pan=0., L=.7, sh=None): # [(qadam, daraja, kuch?)]
        r = s.r0(b) if sh is None else sh; base = s.bass(b, 45)
        for i, x in enumerate(seq):
            k, dg = x[0], x[1]; ve = x[2] if len(x) > 2 else (.95 if k % 2 == 0 else .72); m = s.d(dg + r, o); kw = dict(drone=m2f(base)) if (dr and inst is dutar and (k % 4 == 0 or ve > .9)) else {}
            s.m.put(tr, s.t(b, k) + s.j(.0035), inst(m2f(m), L * (1.2 if k % 4 == 0 else .8), ve * s.v(.08), **kw), g, pan + (.06 if i % 2 else -.06))
    def mel(s, b, notes, inst, tr, o=1, g=1., pan=0.): # bir ovozli kuy
        ns = []
        for x in notes: dg = x[0]; ns.append((None if dg is None else s.d(dg, o, x[3] if len(x) > 3 else 0), x[1], x[2] if len(x) > 2 else ''))
        s.m.put(tr, s.t(b), inst(ns, s.st), g, pan)
    def pad(s, b, n, cut=1400, g=1., ext=(0, 2, 4), lo=55, sw=0., att=.5, tr='pad'): s.m.put(tr, s.t(b), padc(s.voic(b, lo, ext), s.t(n) - .05, cut, sw, att), g)
    def arp(s, b, pat, o=0, g=1., cut=3200, tr='arp', lo=67, ext=(0, 2, 4), L=.28):
        vs = s.voic(b, lo, ext); vs = vs + [v + 12 for v in vs]
        for i, k in enumerate(pat):
            if k is not None: s.m.put(tr, s.t(b, i) + s.j(.0015), synpl(m2f(vs[k % len(vs)] + 12 * o), L, .9 if i % 4 == 0 else .68, cut), g, .45 * (-1) ** i)
    def bs(s, b, seq, fn=bassn, g=1., tr='bas', lo=31, **k): # [(qadam, uzunlik, yarim ton)]
        for x in seq: s.m.put(tr, s.t(b, x[0]), fn(m2f(s.bass(b, lo) + (x[2] if len(x) > 2 else 0)), x[1] * s.st * .94, vel=x[3] if len(x) > 3 else 1., **k), g)
    def rise(s, b, n, g=1.): s.m.put('fx', s.t(b), riser(s.t(n)), g * .8); c = crash(.7)[::-1].copy(); s.m.put('fx', s.t(b + n) - len(c) / SR, c * np.linspace(0, 1, len(c)) ** 2, g * .5)
    def hit(s, b, g=1.): s.m.put('fx', s.t(b), crash(.9), g * .55, .2); s.m.put('bum', s.t(b), boom(), g)
    def roll(s, b, n, g=1., k='tr', fn=snare, dv=1): # kuchayib boruvchi baraban
        N = int(n * s.bar / dv)
        for i in range(N): u = i / N; s.m.put(k, s.t(b, i * dv), s.smp(k, fn), g * (.12 + .88 * u * u) * s.v(.06), 0)
def ipak(): # 1. Ipak yo'li: 100 BPM, D minor
    S = Song(100, 64, 4, 50, [0, 2, 3, 5, 7, 8, 10], [0, 0, -1, -1, -2, -2, -4, 0]); m = S.m
    R1 = [(0, 7), (3, 7), (4, 9), (6, 10), (8, 11), (11, 10), (12, 9), (14, 8)]; R2 = [(0, 7), (3, 7), (4, 8), (6, 9), (8, 8), (11, 6), (12, 7), (14, 4, .5)]
    X1 = [(0, 7), (1, 7), (2, 8), (3, 9), (4, 10), (5, 9), (6, 8), (7, 7), (8, 9), (9, 9), (10, 10), (11, 11), (12, 12), (13, 11), (14, 10), (15, 9)]; X2 = [(0, 11), (2, 11), (3, 12), (4, 11), (5, 10), (6, 9), (7, 8), (8, 9), (9, 8), (10, 7), (11, 6), (12, 7), (14, 7, .5)]
    A = [(4, 6, 'g'), (3, 2), (4, 2), (5, 2), (4, 4), (3, 2), (2, 2), (3, 4), (4, 8, 't'), (3, 6, 'g'), (2, 2), (3, 2), (4, 2), (3, 4), (2, 4), (1, 2), (0, 2), (1, 8), (2, 4), (3, 4), (4, 4), (5, 4), (4, 6, 'g'), (3, 2), (2, 8), (3, 4, 't'), (2, 4), (1, 4), (2, 2), (1, 2), (0, 12), (None, 4)]
    B = [(7, 8, 'g'), (6, 4), (7, 4), (8, 4), (7, 2), (6, 2), (4, 8, 't'), (6, 8, 'g'), (5, 4), (6, 4), (7, 4), (6, 2), (5, 2), (4, 8), (5, 8, 'g'), (4, 4), (5, 4), (6, 4), (5, 2), (4, 2), (3, 8, 't'), (3, 4), (4, 4), (5, 4), (4, 4), (2, 4), (1, 4), (0, 8)]
    G1 = 'D..eT.e.D.D.T.ee'; G2 = 'D..eT.e.D.TeTeTT'; full = lambda b: 24 <= b < 32 or 48 <= b < 56; beat = lambda b: 16 <= b < 32 or 40 <= b < 56
    for b in range(0, 64, 2):
        if b < 62: S.pad(b, 2 if b % 8 < 6 else 1, 700 + 90 * b if b < 8 else 2600 if full(b) else 1300, 1.15 if full(b) else 1, att=.7 if b < 16 else .25)
        if b % 8 == 6: S.pad(b + 1, 1, 1300)
    for b in range(64):
        if b >= 63: S.riff(b, [(0, 7, 1.)], L=2.2); S.pad(b, 1, 900); break
        if 32 <= b < 40: S.riff(b, X1 if b % 2 == 0 else X2, g=1.1)
        else: S.riff(b, R1 if b % 2 == 0 else R2, g=.9 if beat(b) else 1.05)
        if 24 <= b < 32 or 48 <= b < 56 or 32 <= b < 36: S.riff(b, [(0, 4, .7), (6, 7, .6), (10, 9, .6), (14, 8, .5)], tanbur, 'tanbur', 1, 1., False, .35, 1.3)
        if b >= 4 and b < 62: S.doira(b, 'D.....e.D...T...' if b < 8 or b >= 58 else G2 if b % 4 == 3 else G1, .8 if beat(b) else 1.)
        if 36 <= b < 40: S.doira(b, 'DeTeDeTeDeTeTTTT' if b < 39 else 'D.D.D.DeTeTeTTTT', 1.1)
        if beat(b): S.drum(b, 'X.....x.X.X.....' if b % 2 == 0 else 'X.....x.X.....X.', 'kick', kick, gh=.6); S.drum(b, '....X.......X...' if b % 8 != 7 else '....X.......X.xX', 'snr', clap); S.drum(b, 'x.X.x.X.x.X.xxX.', 'hat', hat, pan=.25); S.drum(b, '..x...x...x...x.', 'shk', shak, pan=-.3, gh=1)
        if 8 <= b < 32 or 40 <= b < 60: S.bs(b, [(0, 5), (6, 3), (10, 3), (14, 2, 0 if b % 2 else 7, .7)], cut=520 if not full(b) else 1000)
        if full(b) or 44 <= b < 48: S.arp(b, [0, 2, 4, 2, 5, 2, 4, 2, 0, 2, 4, 2, 5, 4, 2, 4])
    S.mel(8, A, nay, 'nay', 2, 1., -.12); S.mel(16, A, nay, 'nay', 2, .9, -.12); S.mel(16, [(2, 16), (0, 16), (1, 16), (-1, 16), (0, 16), (-2, 16), (-1, 16), (0, 16)], gijjak, 'gij2', 1, .8, .3); S.mel(24, B, gijjak, 'gij', 1, 1., .1); S.mel(24, B, nay, 'nay', 1, .8, -.2); S.mel(40, A, gijjak, 'gij', 1, .95, .1); S.mel(48, B, nay, 'nay', 2, .75, -.15); S.mel(48, B, gijjak, 'gij', 1, 1., .12); S.mel(24, B, lead, 'lead', 0); S.mel(48, B, lead, 'lead', 0); S.mel(56, A[:9] + [(None, 32)], nay, 'nay', 2, .8)
    S.rise(6, 2, .6); S.rise(22, 2); S.rise(37, 3, 1.1); S.hit(16, .7); S.hit(24); S.hit(40, .9); S.hit(48); m.put('fx', 0, sos(white(int(S.t(8) * SR)), [200, 1500], 'band', 1) * np.hanning(int(S.t(8) * SR)).astype(np.float32), .35)
    return m.done(dict(pad=(-25, 130, .35, 0, .35), dutar=(-19.5, 110, .16, .06, 0), tanbur=(-26, 200, .3, .4, 0), nay=(-20, 260, .34, .16, 0), gij=(-20.5, 190, .30, .12, 0), gij2=(-29, 190, .5, .1, 0), lead=(-26, 200, .25, .2, .3), bas=(-19, 34, 0, 0, .45), doira=(-20, 48, .14, 0, 0), kick=(-19.5, 0, .02, 0, 0), snr=(-24, 180, .2, 0, 0), hat=(-34, 3000, .08, 0, 0), shk=(-36, 3000, .08, 0, 0), arp=(-28, 260, .25, .4, .35), fx=(-29, 150, .3, 0, 0), bum=(-26, 28, .2, 0, 0)), S.t(0, 3), 2.3)
def bahor(): # 2. Bahor shamoli: 12/8, 116 BPM, G major, yalla usuli
    S = Song(116, 72, 3, 55, [0, 2, 4, 5, 7, 9, 11], [0, 4, 5, 3, 0, 4, 3, 0]); m = S.m; PA = [0, 4, 5, 3, 0, 4, 3, 0]; PB = [3, 4, 2, 5, 3, 4, 0, 0]; S.chf = lambda b: PB[b % 8] if 24 <= b < 32 or 48 <= b < 56 else PB[b - 60] if 60 <= b < 64 else PA[b - 60] if 64 <= b < 68 else [3, 4, 0, 0][b - 68] if b >= 68 else PA[b % 8]
    A = [(4, 2, 'g'), (4, 1), (5, 2), (4, 1), (2, 3), (4, 3), (4, 2), (3, 1), (4, 2), (3, 1), (1, 6, 't'), (2, 2, 'g'), (2, 1), (3, 2), (2, 1), (1, 2), (0, 1), (2, 3), (3, 3, 'g'), (2, 2), (1, 1), (0, 6), (4, 2, 'g'), (4, 1), (5, 2), (6, 1), (7, 3), (5, 3), (4, 2), (5, 1), (4, 2), (3, 1), (1, 6, 't'), (2, 2), (3, 1), (5, 2), (3, 1), (2, 2), (1, 1), (0, 3), (1, 3, 'g'), (-1, 3), (0, 6)]
    B = [(7, 3, 'g'), (7, 2), (6, 1), (5, 3), (7, 3), (8, 3, 'g'), (7, 2), (6, 1), (4, 6, 't'), (6, 3, 'g'), (6, 2), (5, 1), (4, 3), (6, 3), (7, 3), (6, 2), (5, 1), (4, 6, 't'), (5, 3, 'g'), (5, 2), (4, 1), (2, 3), (5, 3), (4, 2), (5, 1), (4, 2), (3, 1), (1, 6), (2, 2), (3, 1), (4, 2), (5, 1), (4, 2), (3, 1), (2, 3), (1, 2), (2, 1), (1, 2), (-1, 1), (0, 6)]
    beat = lambda b: 8 <= b < 32 or 40 <= b < 68; big = lambda b: 24 <= b < 32 or 48 <= b < 64
    ST = [(0, 7, 1.), (2, 9, .6), (3, 11, .85), (5, 9, .6), (6, 7, .9), (8, 9, .6), (9, 11, .85), (11, 12, .65)]; SU = [(0, 7, 1.), (2, 7, .6), (3, 9, .85), (4, 10, .5), (5, 11, .7), (6, 11, .9), (8, 9, .6), (9, 8, .85), (10, 9, .5), (11, 8, .65)]
    for b in range(72):
        last = b == 71
        if last: S.riff(b, [(0, 7, 1.)], L=2.4); S.pad(b, 1, 1500, ext=(0, 2, 4)); break
        S.pad(b, 1, 900 + 60 * min(b, 8) if b < 8 else 3000 if big(b) else 1700, 1., (0, 2, 4, 8) if b % 8 in (0, 4) else (0, 2, 4), 57, att=.12)
        if not 32 <= b < 36: S.riff(b, SU if b % 2 else ST, g=1.)
        if 32 <= b < 40: S.riff(b, [(i, d) for i, d in enumerate([7, 8, 9, 11, 9, 8, 7, 9, 11, 12, 11, 9] if b % 2 == 0 else [11, 9, 8, 9, 8, 7, 8, 7, 5, 7, 8, 9])], tanbur, 'tanbur', 0, 1., False, .3, .7)
        if b >= 2: S.doira(b, 'D.eT.eDDeT.e' if b % 4 != 3 else 'D.eT.eD.eTTT', .85 if beat(b) else 1.)
        if beat(b): S.drum(b, 'X..X..X..X..', 'kick', kick); S.drum(b, '...X.....X..' if b % 8 != 7 else '...X.....XxX', 'snr', clap); S.drum(b, 'x.Xx.Xx.Xx.X', 'hat', hat, pan=.22); S.drum(b, '..X..X..X..X', 'shk', shak, pan=-.3)
        if beat(b) or b >= 68: S.bs(b, [(0, 2), (2, 1, 12, .7), (3, 1.6, 0, .8), (5, 1, 7, .7), (6, 2), (8, 1, 12, .7), (9, 1.6, 0, .8), (11, 1, 7, .7)], cut=900, sub=.8, d=.12)
        if big(b) or 4 <= b < 8: S.arp(b, [0, 1, 2, 3, 2, 1, 3, 2, 1, 4, 3, 2], cut=4200, lo=71)
    S.mel(8, A, nay, 'nay', 1, 1., -.1); S.mel(16, A, gijjak, 'gij', 1, .9, .15); S.mel(16, A, nay, 'nay', 2, .5, -.2); S.mel(24, B, nay, 'nay', 1, 1., -.1); S.mel(24, B, lead, 'lead', 1); S.mel(40, A, gijjak, 'gij', 1, 1., .15); S.mel(48, B, nay, 'nay', 1, 1., -.1); S.mel(48, B, lead, 'lead', 1); S.mel(56, A[:23], gijjak, 'gij', 1, 1., .1); S.mel(56, A[:23], nay, 'nay', 1, .8, -.1); S.mel(60, B[:19], lead, 'lead', 1); S.mel(60, B[:19], nay, 'nay', 1, .9); S.mel(64, A[23:], nay, 'nay', 1, .8)
    S.rise(6, 2, .8); S.rise(22, 2); S.rise(38, 2, 1.1); S.rise(46, 2); S.roll(39, 1, .8); [S.hit(b, .7) for b in (8, 24, 40, 48, 56)]
    return m.done(dict(pad=(-25, 150, .28, 0, .45), dutar=(-19.5, 130, .12, .05, .12), tanbur=(-22, 220, .3, .35, 0), nay=(-19.5, 260, .28, .14, 0), gij=(-20.5, 200, .26, .1, 0), lead=(-24.5, 240, .22, .2, .3), bas=(-19, 36, 0, 0, .5), doira=(-20, 55, .12, 0, 0), kick=(-18.5, 0, .01, 0, 0), snr=(-23, 200, .16, 0, 0), tr=(-26, 200, .2, 0, 0), hat=(-33, 4000, .06, 0, 0), shk=(-34, 4000, .06, 0, 0), arp=(-27, 300, .22, .35, .4), fx=(-29, 200, .3, 0, 0), bum=(-27, 28, .2, 0, 0)), S.t(0, 2), 1.8)
def nurkent(): # 3. Tungi Nurkent: 118 BPM, C minor, sintez-to'lqin
    S = Song(118, 76, 4, 48, [0, 2, 3, 5, 7, 8, 10], [0, 0, -2, -2, 3, 3, 4, 4]); m = S.m
    A = [(4, 12, 'g'), (3, 2), (2, 2), (3, 4), (2, 4), (0, 8, 't'), (2, 12, 'g'), (1, 2), (2, 2), (3, 4), (2, 4), (0, 8), (5, 8, 'g'), (4, 4), (3, 4), (4, 4), (3, 4), (2, 8, 't'), (1, 8), (2, 4), (3, 4), (4, 6, 'g'), (3, 2), (1, 8)]
    B = [(7, 8, 'g'), (8, 4), (9, 4), (8, 6), (7, 2), (4, 8, 't'), (7, 8, 'g'), (6, 4), (5, 4), (6, 6), (5, 2), (4, 8), (5, 8, 'g'), (6, 4), (7, 4), (8, 6), (7, 2), (5, 8, 't'), (6, 8), (5, 4), (4, 4), (3, 4), (4, 4), (1, 8)]
    kik = lambda b: 8 <= b < 32 or 40 <= b < 72; big = lambda b: 40 <= b < 56; E = (0, 2, 4, 6)
    for b in range(0, 75, 2): S.pad(b, 2 if b < 74 else 1, 500 + 110 * b if b < 8 else 900 if 32 <= b < 36 else 2400 if big(b) else 1400, 1., E, 55, .8 if 36 <= b < 40 else 0, .3)
    for b in range(76):
        if b >= 75: S.pad(b, 1, 700, 1., E); S.riff(b, [(0, 7, 1.)], tanbur, 'tanbur', 1, L=2.5); break
        if b < 72 and not 32 <= b < 36: S.arp(b, [0, 3, 4, 6, 5, 3, 4, 3, 1, 3, 4, 6, 5, 4, 3, 4], 0, 1., 700 + 260 * min(b, 8) if b < 8 else 3600 if big(b) else 2600, lo=60, ext=E, L=.22)
        if kik(b): S.drum(b, 'X...X...X...X...', 'kick', lambda: kick(49, 140, .19)); S.drum(b, '..X...X...X...X.', 'ohat', lambda: hat(.075, 6500), pan=.18); S.drum(b, 'x.xxx.xxx.xxx.xx', 'hat', hat, pan=-.25, gh=.8)
        if kik(b) and b >= 12: S.drum(b, '....X.......X...' if b % 8 != 7 else '....X.......X..X', 'snr', lambda: clap()[:int(.36 * SR)])
        if 8 <= b < 72 and not 32 <= b < 40: S.bs(b, [(i, 1.7, 12 if i in (6, 14) else 0, 1. if i % 4 == 2 else .8) for i in range(0, 16, 2)], cut=1100 if big(b) else 760, q=1.8, sub=.75, d=.13)
        if 16 <= b < 24 or 56 <= b < 64 or b < 8 and b % 2 == 1: S.riff(b, [(0, 7), (3, 9, .6), (6, 11, .8), (10, 9, .6), (12, 8, .7)] if b % 2 == 0 else [(2, 11, .8), (5, 9, .6), (8, 8, .7), (11, 7, .7)], tanbur, 'tanbur', 1, 1., False, .3, 1.2)
        if 16 <= b < 32 or 40 <= b < 72: S.doira(b, '..e.T..e..e.T.ee' if b % 4 != 3 else '..e.T..eD.eTTeTT', .9)
        if 36 <= b < 40: S.doira(b, 'D..eT.e.D.D.T.ee', 1.)
    S.mel(16, A, gijjak, 'gij', 1, .85, .1); S.mel(24, A, gijjak, 'gij', 1, 1., .1); S.mel(24, A, nay, 'nay', 2, .5, -.2); S.mel(32, A, nay, 'nay', 2, 1., 0); S.mel(40, B, lead, 'lead', 1); S.mel(40, B, gijjak, 'gij', 1, .8, .15); S.mel(48, B, lead, 'lead', 1); S.mel(48, B, nay, 'nay', 1, .9, -.15); S.mel(56, A, gijjak, 'gij', 1, 1., .1); S.mel(64, A, nay, 'nay', 2, .8, -.1)
    S.rise(6, 2, .7); S.rise(22, 2, .7); S.rise(36, 4, 1.2); S.roll(38, 2, .9, dv=2); S.rise(54, 2, .7); [S.hit(b, g) for b, g in ((8, .7), (16, .6), (24, .7), (40, 1.), (48, .8), (56, .7))]
    return m.done(dict(pad=(-23.5, 140, .35, 0, .5), arp=(-25, 220, .25, .38, .4), tanbur=(-22, 200, .35, .5, .1), gij=(-20, 200, .38, .22, .1), nay=(-21, 280, .42, .25, 0), lead=(-21.5, 220, .3, .28, .25), bas=(-18.5, 36, 0, 0, .6), doira=(-24, 70, .16, 0, 0), kick=(-17.5, 0, .01, 0, 0), snr=(-22.5, 220, .22, 0, 0), tr=(-26, 200, .25, 0, 0), ohat=(-30, 4500, .06, 0, .2), hat=(-36, 5000, .05, 0, 0), fx=(-28, 200, .35, 0, 0), bum=(-26, 28, .25, 0, 0)), S.t(0, 3), 2.6)
def chopqir(): # 4. Chopqir: 128 BPM, E hijoz, karnay-surnay va nog'ora
    S = Song(128, 80, 4, 52, [0, 1, 4, 5, 7, 8, 10], [0, 0, 1, 1, 0, 0, -1, 0]); m = S.m; PW = (0, 4, 7); S.chf = lambda b: S.prog[(b - 4 if 28 <= b < 52 else b) % 8]
    A = [(4, 6, 'g'), (5, 2), (4, 4), (3, 2), (2, 2), (3, 6, 'g'), (2, 2), (4, 8, 't'), (3, 6, 'g'), (4, 2), (3, 4), (5, 4), (5, 4), (3, 4), (1, 8, 't'), (4, 6, 'g'), (5, 2), (7, 8, 't'), (6, 4), (5, 4), (4, 8), (3, 4, 'g'), (5, 2), (4, 2), (3, 4), (6, 4), (2, 4, 't'), (1, 4), (0, 8)]
    B = [(7, 4, 'g'), (7, 2), (8, 2), (9, 4), (8, 4), (7, 4), (5, 2), (6, 2), (7, 8, 't'), (8, 4, 'g'), (8, 2), (9, 2), (10, 4), (9, 4), (8, 4), (7, 2), (8, 2), (5, 8, 't'), (7, 4, 'g'), (7, 2), (8, 2), (9, 4), (10, 4), (11, 6, 'g'), (10, 2), (9, 4), (8, 4), (10, 4, 'g'), (8, 2), (6, 2), (8, 4), (10, 4), (9, 4, 't'), (8, 4), (7, 8)]
    Q1 = [(0, 7), (2, 7), (3, 8), (4, 9), (6, 9), (7, 8), (8, 7), (10, 7), (11, 8), (12, 9), (13, 10), (14, 9), (15, 8)]; Q2 = [(0, 7), (2, 7), (3, 8), (4, 9), (6, 9), (7, 10), (8, 11), (10, 10), (11, 9), (12, 8), (13, 9), (14, 8), (15, 7)]
    drop = lambda b: 28 <= b < 44 or 56 <= b < 72; kik = lambda b: 8 <= b < 26 or drop(b) or 72 <= b < 79
    def call(b, g=1., o=-1):
        for k, L, dg in [(0, 3, 0), (3, 3, 0), (6, 8, 4), (16, 3, 0), (19, 3, 4), (22, 9, 7)]: S.m.put('karnay', S.t(b, k), karnay(m2f(S.d(dg, o)), L * S.st * .92, .95), g, -.2); S.m.put('karnay', S.t(b, k) + .012, karnay(m2f(S.d(dg, o) - .06), L * S.st * .92, .9), g * .8, .25)
    for b in (0, 4, 28, 36, 56, 64, 72): call(b, 1. if b < 8 or b == 72 else .8)
    call(6); call(76)
    for b in range(80):
        if b == 79: S.riff(b, [(0, 7, 1.)], L=1.5, sh=0); S.m.put('nog', S.t(b), nogora(62), 1.2); S.m.put('nog', S.t(b, 2), nogora(62), 1.2); S.m.put('nog', S.t(b, 4), nogora(56), 1.4); break
        if 44 <= b < 56 and b % 2 == 0: S.pad(b, 2, 900, 1., PW, 52, .9 if b >= 52 else 0, .3)
        if drop(b) and b % 2 == 0: S.pad(b, 2, 2600, 1., PW, 52, 0, .05)
        if 8 <= b < 79 and b not in (27, 55): S.riff(b, Q1 if b % 2 == 0 else Q2, g=1., sh=0 if S.r0(b) == 0 else S.r0(b), L=.45)
        if drop(b) or 16 <= b < 26: S.riff(b, Q1 if b % 2 == 0 else Q2, tanbur, 'tanbur', 1, 1., False, .3, .4)
        N1 = 'X..x..X.X..xX.x.' if b % 2 == 0 else 'X..x..X.X.xxX.XX'
        if b < 26 or drop(b) or 44 <= b < 52 or b >= 72:
            for k, c in P(N1): S.m.put('nog', S.t(b, k) + S.j(.002), S.smp('n' + str(k % 3), lambda: nogora(66 + 9 * (k % 3))), (1 if c == 'X' else .5) * S.v(.08), -.15 + .15 * (k % 3))
        if b >= 4: S.doira(b, ('DeTeDTeTDeTeDTTe' if b % 4 != 3 else 'DeTeDTeTTTTeTTTT') if not 44 <= b < 52 else 'D.eTe.TeD.TeTeTT', 1.)
        if kik(b): S.drum(b, 'X...X...X...X...' if b % 8 != 7 else 'X...X...X...X.X.', 'kick', lambda: kick(50, 170, .17, .5)); S.drum(b, '..X...X...X...X.', 'ohat', lambda: hat(.06, 7000), pan=.2)
        if kik(b) and b >= 16: S.drum(b, '....X.......X...' if b % 4 != 3 else '....X..x....X.xX', 'snr', lambda: snare(200, .11, 1.2)); S.drum(b, 'xxXxxxXxxxXxxxXx', 'hat', hat, pan=-.25)
        if kik(b): S.bs(b, [(k, 1.7 if k % 4 == 0 else .9, 0, .55 if k % 4 == 0 else 1.) for q in range(4) for k in (q * 4, q * 4 + 2, q * 4 + 3)], cut=1500 if drop(b) else 800 + 40 * (b - 8 if b < 26 else 0), q=1.7, sub=.7, d=.09, drv=2.2)
        if drop(b): S.arp(b, [0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 4, 3, 2, 1], 0, 1., 4600, lo=64, ext=PW, L=.16)
    S.mel(16, A, surnay, 'sur', 1, 1., .05); S.mel(28, B, surnay, 'sur', 1, .9, .1); S.mel(28, B, lead, 'lead', 1); S.mel(36, B, surnay, 'sur', 1, .9, .1); S.mel(36, B, lead, 'lead', 1); S.mel(44, A, gijjak, 'gij', 1, 1., 0); S.mel(56, A, surnay, 'sur', 1, 1., .05); S.mel(56, A, lead, 'lead', 1); S.mel(64, B, surnay, 'sur', 1, .9, .1); S.mel(64, B, lead, 'lead', 1)
    S.rise(6, 2, .7); S.rise(24, 4, 1.2); S.roll(26, 2, 1., dv=1); S.rise(52, 4, 1.2); S.roll(54, 2, 1., dv=1); [S.hit(b, g) for b, g in ((0, .7), (8, .7), (16, .6), (28, 1.1), (36, .8), (56, 1.1), (64, .8), (72, .8))]
    return m.done(dict(pad=(-25, 160, .25, 0, .55), dutar=(-20.5, 150, .10, .03, .2), tanbur=(-24, 260, .18, .15, .2), karnay=(-19, 90, .30, .06, .1), sur=(-20.5, 320, .24, .12, 0), lead=(-21.5, 260, .22, .16, .3), gij=(-19.5, 200, .3, .1, 0), nog=(-20, 40, .16, 0, .15), doira=(-21, 80, .10, 0, .1), kick=(-16.5, 0, 0, 0, 0), snr=(-22, 160, .14, 0, 0), tr=(-23, 180, .2, 0, 0), ohat=(-29, 5000, .05, 0, .2), hat=(-35, 5500, .04, 0, 0), bas=(-18.5, 38, 0, 0, .55), arp=(-27.5, 320, .2, .25, .45), fx=(-27, 200, .3, 0, 0), bum=(-25, 28, .2, 0, 0)), S.t(0, 3), 1.7, -13.5)
def boron(): # 5. Cho'l bo'roni: 140 BPM (yarim sur'at), A minor
    S = Song(140, 88, 4, 45, [0, 2, 3, 5, 7, 8, 10], [0, 0, -2, -1, 0, 0, 3, (4, {2: 1})]); m = S.m
    A = [(0, 4), (2, 4), (4, 8, 't'), (5, 4, 'g'), (4, 2), (3, 2), (4, 8), (5, 6, 'g'), (4, 2), (3, 4), (2, 4), (3, 4), (2, 2), (1, 2), (1, 8, 't'), (0, 4), (2, 4), (4, 8, 't'), (7, 6, 'g'), (6, 2), (4, 8), (5, 4, 'g'), (4, 4), (3, 4), (5, 4), (4, 6, 't'), (5, 2), (4, 8)]
    B = [(7, 6, 'g'), (8, 2), (9, 8, 't'), (8, 4), (7, 2), (6, 2), (7, 8), (9, 6, 'g'), (8, 2), (7, 8), (8, 6, 'g'), (6, 2), (6, 8, 't'), (7, 6, 'g'), (8, 2), (9, 4), (11, 4), (11, 6, 'g'), (9, 2), (7, 8), (10, 6, 'g'), (9, 2), (8, 4), (7, 4), (8, 8, 't'), (6, 8, '', 1)]
    O1 = [(0, 0), (1, 0, .5), (2, 4), (3, 0), (4, 0, .5), (5, 3), (6, 0), (7, 0, .5), (8, 2), (9, 0), (10, 0, .5), (11, 3), (12, 4), (13, 0, .5), (14, 2), (15, 1, .6)]; drop = lambda b: 32 <= b < 48 or 64 <= b < 80; half = lambda b: 16 <= b < 30 or drop(b)
    for b in range(0, 88, 1):
        if b == 87: S.riff(b, [(0, 7, 1.)], L=1.6, sh=0); S.m.put('nog', S.t(b), nogora(52), 1.4); break
        if (b < 8 or 16 <= b) : S.pad(b, 1, 600 + 40 * b if b < 16 else 2200 if drop(b) else 1100, 1., (0, 2, 4), 52, 0, .08 if b > 8 else .4)
        if 4 <= b < 32 or 48 <= b < 64 or b >= 80: S.riff(b, O1 if b not in (31, 63) else O1[:12], g=1., o=1, L=.4)
        if drop(b): S.riff(b, O1, g=.85, o=1, L=.35); S.riff(b, [(0, 7), (3, 7, .6), (6, 9), (8, 11), (11, 9, .6), (14, 8)], tanbur, 'tanbur', 1, 1., False, .35, .6)
        T1 = 'X...x.x...X.x.xx' if b % 2 == 0 else 'X..x..X...X.XxXx'
        if b < 31 or 48 <= b < 63 or drop(b):
            for k, c in P(T1 if b >= 8 else 'X.....x.X.......'): S.m.put('nog', S.t(b, k) + S.j(.002), S.smp('n' + str(k % 4), lambda: nogora(52 + 10 * (k % 4))), (1 if c == 'X' else .45) * S.v(.08), -.3 + .2 * (k % 4))
        if 8 <= b < 32 or 52 <= b < 64 or drop(b): S.doira(b, 'DeTeDeTeDeTeTT..' if b in (31, 63) else 'D.eeTee.D.eeTeTe' if b % 4 != 3 else 'D.eeTee.TTeTTeTT', .9 if b not in (30, 31, 62, 63) else 1.2)
        if half(b): S.drum(b, 'X.....X...X.....' if b % 2 == 0 else 'X..X......X...X.', 'kick', lambda: kick(44, 170, .24, .5)); S.drum(b, '........X.......' if b % 4 != 3 else '........X.....xX', 'snr', lambda: snare(175, .18, 1.1) + np.pad(clap(), (0, 10000))[:int(.42 * SR)] * .6)
        if half(b): S.drum(b, 'x.x.X.x.x.x.X.xx' if b % 2 == 0 else 'x.x.X.xxx.xxXxxx', 'hat', hat, pan=.25)
        if 16 <= b < 30: S.bs(b, [(0, 5), (6, 3), (10, 5)], cut=500, lo=33, sub=1.)
        if drop(b):
            f = m2f(S.bass(b, 33)); q = 1 / (S.st * 4); lf = [2 * q, 3 * q, q, 4 * q, 2 * q, 3 * q, 1.5 * q, 6 * q][b % 8]
            for k, L, u in ((0, 6, 1), (6, 4, 1), (10, 6, 1)): S.m.put('reese', S.t(b, k), reese(f * u, L * S.st * .96, lf, 1.))
    W = int(S.t(88) * SR); tq = tt(W); sw = (.35 + .65 * np.sin(2 * np.pi * tq / 13.7) ** 2) * (.6 + .4 * np.sin(2 * np.pi * tq / 5.1)); env = np.interp(tq, [0, S.t(8), S.t(16), S.t(30), S.t(32), S.t(47), S.t(50), S.t(63), S.t(65), S.t(80), S.t(88)], [1, .8, .35, .9, .2, .2, 1, 1, .2, .3, 1]); w = white(W); m.put('shamol', 0, np.stack([svf(w, (420 + 900 * sw).astype(np.float32), 2.2, 1) * env, svf(np.roll(w, 9000), (380 + 1000 * sw[::-1]).astype(np.float32), 2.2, 1) * env], 1).astype(np.float32))
    S.mel(0, [(0, 32, 's'), (0, 16), (2, 8, 's'), (1, 8), (0, 32, 't'), (None, 32)], gijjak, 'gij', 1, .8, 0); S.mel(8, A, gijjak, 'gij', 1, 1., .1); S.mel(16, A, gijjak, 'gij', 1, 1., .1); S.mel(16, A, nay, 'nay', 2, .7, -.2); S.mel(32, B, lead, 'lead', 1); S.mel(32, B, surnay, 'sur', 1, .8, .1); S.mel(40, B, lead, 'lead', 1); S.mel(40, B, gijjak, 'gij', 1, .9, .1); S.mel(48, A, nay, 'nay', 2, 1., 0); S.mel(56, A[:14] + [(0, 32, 't')], gijjak, 'gij', 1, .9, .1); S.mel(64, B, lead, 'lead', 1); S.mel(64, B, surnay, 'sur', 1, .9, .1); S.mel(72, B, lead, 'lead', 1); S.mel(72, B, gijjak, 'gij', 1, 1., .1); S.mel(80, A[:7] + [(0, 16, 't'), (None, 48)], gijjak, 'gij', 1, .8, 0)
    for b in (32, 40, 64, 72):
        for k, L, dg in ((0, 6, 0), (6, 10, 4)): S.m.put('karnay', S.t(b, k), karnay(m2f(S.d(dg, 0)), L * S.st * .95, 1.), 1., -.1)
    S.rise(12, 4, .6); S.rise(28, 4, 1.2); S.roll(30, 2, 1., dv=1); S.rise(60, 4, 1.2); S.roll(62, 2, 1., dv=1); [S.hit(b, g) for b, g in ((8, .6), (16, .8), (32, 1.2), (40, .8), (48, .7), (64, 1.2), (72, .8))]
    return m.done(dict(pad=(-25, 150, .3, 0, .4), dutar=(-20, 120, .12, .04, .15), tanbur=(-25, 220, .25, .25, .2), gij=(-19.5, 190, .34, .14, 0), nay=(-21, 280, .4, .2, 0), sur=(-22.5, 330, .25, .12, 0), lead=(-21, 240, .25, .18, .25), karnay=(-22, 80, .3, 0, 0), nog=(-19.5, 34, .2, 0, .1), doira=(-22, 80, .12, 0, 0), kick=(-17, 0, 0, 0, 0), snr=(-19.5, 130, .2, 0, 0), tr=(-23, 180, .2, 0, 0), hat=(-33, 5200, .05, 0, 0), bas=(-19, 34, 0, 0, .5), reese=(-17.5, 34, .03, 0, .5), shamol=(-31, 150, .1, 0, 0), fx=(-27, 200, .3, 0, 0), bum=(-24, 26, .2, 0, 0)), S.t(0, 3), 2.2, -13.5)
if __name__ == '__main__':
    nm, out = sys.argv[1], sys.argv[2]; t0 = time.time(); y, info = globals()[nm](); y = np.trim_zeros(np.abs(y).max(1) > 2e-4).shape and y; e = np.nonzero(np.abs(y).max(1) > 6e-4)[0][-1] + 1; y = y[:min(len(y), e)]; k = int(.02 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]
    with wave.open(f'{out}/{nm}.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    print(f'{nm}: {len(y) / SR:.1f} s, {loud(y):.1f} LUFS, cho`qqi {np.abs(y).max():.2f}, {time.time() - t0:.0f} s hisoblandi'); print('  ', info)
