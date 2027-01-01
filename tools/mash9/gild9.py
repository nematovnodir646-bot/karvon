# to'qqiz yangi mashina g'ildiraklari: bo'laklarning nomi (rim, rb, cr, nut, gb, tyre, disk, cal) va o'yindagi o'lchamlar
from sinf9 import *
WX9 = {c: q[0][0] for c, q in W9S.items()}
def nom9(car, s, x): # x tomondagi o'ng g'ildirak: har uchburchakka nom ('' - kerak emas)
    c = s.P.mean(1); k = (c[:, 2] > 0) & (np.abs(c[:, 0] - x) < .5); M, O = s.M, s.O; n = np.full(len(s.P), '', 'U6'); m = lambda *i: np.isin(M, i) & k; o = lambda *i: np.isin(O, i) & k
    if car == 'vaz': n[o(32)] = 'cr'; n[o(33) & m(8)] = 'nut'; n[o(33) & m(3)] = 'gb'; n[o(34) & m(17)] = 'rim'; n[o(34) & m(18)] = 'tyre'
    if car == 'han': n[m(2)] = 'rb'; n[m(20)] = 'rim'; n[m(27)] = 'gb'; n[m(26)] = 'tyre'; n[o(18)] = 'disk'; n[o(10)] = 'cal'
    if car == 'cla': w = o(64, 37); n[w & m(48)] = 'rb'; n[w & m(47)] = 'rim'; n[w & m(46)] = 'nut'; n[w & m(49)] = 'tyre'; n[w & m(31)] = 'yulduz'; n[o(67, 27)] = 'disk'; n[o(48) & m(45, 16)] = 'cal'
    if car == 'cls': n[m(15)] = 'rim'; n[m(17)] = 'rb'; n[m(16)] = 'cr'; n[m(18)] = 'gb'; n[m(19)] = 'tyre'; b = m(20); n[b] = 'disk'; n[b & np.array(['_958_' in str(q) or '_628_' in str(q) for q in s.objs])[O]] = 'cal'
    if car == 'u9': n[m(0)] = 'tyre'; v = urang('u9', s, m(11)).mean(1); n[m(11)] = 'rb'; n[m(11) & (v > .33)] = 'rim'; n[m(10)] = 'disk'; n[m(12)] = 'cal'
    if car == 'rennsport':
        R_ = W9S[car][0 if x > 0 else 1][1]; r = np.hypot(s.P[..., 0] - x, s.P[..., 1] - R_ - .003).min(1); n[m(1)] = 'rb'; n[m(1) & (r > .252)] = 'tyre'; n[m(15)] = 'cal'; n[m(16)] = 'cal'
    if car == 'huayra': n[o(6, 14)] = 'tyre'; n[o(10, 29) & m(4)] = 'rim'; n[o(10, 29) & m(5)] = 'nut'
    if car == 'maybach': n[o(26, 5) & m(6)] = 'rim'; n[o(26, 5) & m(7)] = 'gb'; n[o(28, 29)] = 'tyre'; n[o(30, 31) & m(21)] = 'disk'; n[o(30, 31) & m(22)] = 'cal'
    if car == 'cobalt': n[o(26, 28)] = 'rim'; n[o(21, 73)] = 'tyre'; n[o(101, 36)] = 'nut'; n[o(59, 56)] = 'gb'
    return n
W89 = dict( # R - shina radiusi, w - eni, rr - disk qirrasi, d - tormoz diski (tashqi, ichki), hz - hub z
    vaz=[dict(R=.2930, w=.160, rr=.1920, d=(.127, .075), hz=.6860), dict(R=.2930, w=.160, rr=.1920, d=(.118, .070), hz=.6900)],
    han=[dict(R=.3530, w=.250, rr=.2600, d=(.188, .115), hz=.8000), dict(R=.3530, w=.250, rr=.2600, d=(.178, .112), hz=.7950)],
    cla=[dict(R=.3265, w=.235, rr=.2620, d=(.175, .108), hz=.7615), dict(R=.3265, w=.235, rr=.2620, d=(.165, .105), hz=.7575)],
    cls=[dict(R=.3320, w=.255, rr=.2620, d=(.195, .120), hz=.7905), dict(R=.3320, w=.285, rr=.2620, d=(.180, .115), hz=.7825)],
    u9=[dict(R=.3580, w=.275, rr=.2920, d=(.205, .125), hz=.8645), dict(R=.3720, w=.325, rr=.2960, d=(.200, .125), hz=.8425)],
    rennsport=[dict(R=.3470, w=.300, rr=.2500, d=(.195, .120), hz=.8620), dict(R=.3540, w=.330, rr=.2500, d=(.186, .116), hz=.8530)],
    huayra=[dict(R=.3480, w=.275, rr=.2620, d=(.205, .125), hz=.8545), dict(R=.3550, w=.345, rr=.2680, d=(.195, .122), hz=.8455)],
    cobalt=[dict(R=.3175, w=.205, rr=.2440, d=(.128, .078), hz=.7405), dict(R=.3175, w=.205, rr=.2440, d=(.115, .070), hz=.7405)],
    maybach=[dict(R=.3663, w=.255, rr=.2840, d=(.200, .122), hz=.8225), dict(R=.3663, w=.285, rr=.2840, d=(.188, .118), hz=.8145)])
RC9 = dict(vaz=dict(rim='RA', cr='CR', nut='SH', gb='MB'), han=dict(rim='RA', rb='RB', gb='GB'), cla=dict(rim='RA', rb='RB', nut='SH'), cls=dict(rim='RA', rb='RA', cr='CR', gb='GB'), u9=dict(rim='RA', rb='RB'), rennsport=dict(rb='RA'), huayra=dict(rim='RA', nut='AL'), cobalt=dict(rim='RA', nut='SH'), maybach=dict(rim='RA', gb='GB'))
YUZ9 = ('huayra', 'maybach') # manbada faqat diskning yuzi bor: ichki halqasi (barabani) yasaladi
OWN9 = ('vaz', 'huayra', 'cobalt') # support o'zimizniki
DISK9 = dict(han=(.196, .173), cla=(.177, .171), cls=(.186, .186), u9=(.214, .190), rennsport=(.186, .180), maybach=(.212, .212)) # manbadagi disk radiusi
def qisib(w, n, rm): # ichki halqaning shina ichiga kirib ketgan labi disk qirrasigacha qisiladi
    k = n == 'rb'; P = w.P[k]; r = np.hypot(P[..., 0], P[..., 1]); f = np.where(r > rm, rm / np.maximum(r, 1e-6), 1.); P[..., 0] *= f; P[..., 1] *= f; w.P[k] = P; return w
def src9(car, ax, s): x = WX9[car] * (1 if ax == 0 else -1); n = nom9(car, s, x); w = s.sel(n != ''); n = n[n != '']; L = sorted(set(n)); q = w.P[n == 'tyre'].reshape(-1, 3); c = (q.min(0) + q.max(0)) / 2; w.P = w.P - c.astype('f4'); w = qisib(w, n, .2620) if car == 'han' else w; w.M = np.array([L.index(i) for i in n]); w.mats = L; w.c = c; return w
