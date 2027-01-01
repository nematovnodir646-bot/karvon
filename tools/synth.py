# Karvon musiqasi uchun cholg'ular va miks (hammasi noldan sintez qilinadi)
import numpy as np, numba as nb
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
SR = 44100
J = dict(cache=True, fastmath=True)
rng = np.random.default_rng(7)
def m2f(m): return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)
# ---- asosiy to'lqinlar ----
@nb.njit(**J)
def blep(t, dt):
    if t < dt: t /= dt; return t + t - t * t - 1.0
    if t > 1 - dt: t = (t - 1) / dt; return t * t + t + t + 1.0
    return 0.0
@nb.njit(**J)
def saw(f, ph=0.0):
    n = len(f); o = np.empty(n, np.float32); p = ph
    for i in range(n):
        dt = f[i] / 44100.0; o[i] = 2 * p - 1 - blep(p, dt); p += dt
        if p >= 1: p -= 1
    return o
@nb.njit(**J)
def pulse(f, w=0.5, ph=0.0):
    n = len(f); o = np.empty(n, np.float32); p = ph
    for i in range(n):
        dt = f[i] / 44100.0; v = 1.0 if p < w else -1.0; v += blep(p, dt); q = p + 1 - w
        if q >= 1: q -= 1
        v -= blep(q, dt); o[i] = v; p += dt
        if p >= 1: p -= 1
    return o
@nb.njit(**J)
def svf(x, fc, q, mode=0): # 0 lp, 1 bp, 2 hp; fc har namunada
    n = len(x); o = np.empty(n, np.float32); a = 0.0; b = 0.0; k = 1.0 / q
    for i in range(n):
        g = np.tan(np.pi * min(max(fc[i], 15.0), 19000.0) / 44100.0); a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2; v3 = x[i] - b; v1 = a1 * a + a2 * v3; v2 = b + a2 * a + a3 * v3; a = 2 * v1 - a; b = 2 * v2 - b
        o[i] = v2 if mode == 0 else (v1 * k if mode == 1 else x[i] - k * v1 - v2)
    return o
@nb.njit(**J)
def ks(f, n, exc, loss, br, seed_y=0.0): # tortilgan tor: kasr kechikishli halqa
    L = 44100.0 / f - (1.0 - br) / br; N = int(L); fr = L - N; b = np.zeros(N + 2, np.float32); o = np.empty(n, np.float32); M = len(b); k = 0; lp = seed_y; e = len(exc)
    for i in range(n):
        j = k - N
        if j < 0: j += M
        j2 = j - 1
        if j2 < 0: j2 += M
        v = b[j] * (1 - fr) + b[j2] * fr; lp += (v - lp) * br; y = lp * loss + (exc[i] if i < e else 0.0); b[k] = y; o[i] = y; k += 1
        if k >= M: k = 0
    return o
def sos(x, f, kind='low', o=2): return sosfilt(butter(o, np.clip(np.asarray(f, float) / (SR / 2), 1e-4, .98), kind, output='sos'), x, axis=0).astype(np.float32)
def peak(x, f, g, q=1.0): # qo'ng'iroqsimon ekvalayzer
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; a = np.sin(w) / (2 * q); c = np.cos(w); b = np.array([1 + a * A, -2 * c, 1 - a * A]); d = np.array([1 + a / A, -2 * c, 1 - a / A]); return lfilter(b / d[0], d / d[0], x, axis=0).astype(np.float32)
def shelf(x, f, g): # yuqori tokcha
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; c = np.cos(w); a = np.sin(w) / 2 * np.sqrt(2); s = 2 * np.sqrt(A) * a; b = np.array([A * ((A + 1) + (A - 1) * c + s), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - s)]); d = np.array([(A + 1) - (A - 1) * c + s, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - s]); return lfilter(b / d[0], d / d[0], x, axis=0).astype(np.float32)
def tt(n): return np.arange(n, dtype=np.float32) / SR
def ex(n, t): return np.exp(-tt(n) / t).astype(np.float32)
def ad(n, a, r): # hujum va qo'yib yuborish
    e = np.ones(n, np.float32); A = min(max(int(a * SR), 1), n); R = min(max(int(r * SR), 1), n); e[:A] = np.linspace(0, 1, A) ** .7; e[n - R:] *= np.linspace(1, 0, R) ** 1.4; return e
def white(n): return rng.standard_normal(n).astype(np.float32)
# ---- cholg'ular (mono) ----
def dutar(f, dur=.9, vel=1., drone=None, knock=.35): # ipak torli dutar: ikki tor va qopqoqqa urilgan barmoq
    n = int((dur + .25) * SR); o = np.zeros(n, np.float32)
    for k, (ff, g) in enumerate([(f, 1.), (f * 1.0028, .55)] + ([(drone, .62), (drone * 1.002, .3)] if drone else [])):
        L = int(SR / ff); e = white(L + 40); e = sos(e, 1500 + 3600 * vel, 'low', 1); p = max(1, int(L * .17)); e = e - .85 * np.concatenate([np.zeros(p, np.float32), e[:-p]]); e *= .5; d = int((.0 if k < 2 else .009) * SR); y = ks(ff, n - d, e.astype(np.float32), .9975 - .0007 * (ff / 220), .52 + .22 * vel); o[d:] += y * g
    kn = sos(white(int(.05 * SR)), [260, 1900], 'band', 1) * ex(int(.05 * SR), .009); o[:len(kn)] += kn * knock * vel * 1.6
    o = peak(peak(peak(o, 210, 4.5, 1.6), 460, 4, 2), 1150, 2.5, 2); return o * ad(n, .0006, .22) * vel
def tanbur(f, dur=1.6, vel=1.): # metall torli, yorqin
    n = int((dur + .3) * SR); o = np.zeros(n, np.float32)
    for ff, g in [(f, 1.), (f * 1.0016, .7), (f * 2.001, .22)]:
        L = int(SR / ff); e = white(L + 60) * .5; p = max(1, int(L * .09)); e = e - .9 * np.concatenate([np.zeros(p, np.float32), e[:-p]]); o += ks(ff, n, sos(e, 7000, 'low', 1), .9988, .80) * g
    return peak(peak(o, 2600, 4, 1.4), 330, 3, 1.5) * ad(n, .0004, .3) * vel
def line(notes, step, leg=.86, port=.035, vib=(5.1, .24, .30), grace=.055, jit=.004): # (midi|None, uzunlik, belgi) -> chastota, kuch egri chiziqlari
    tot = sum(x[1] for x in notes); n = int((tot * step + .5) * SR); f = np.zeros(n, np.float32); a = np.zeros(n, np.float32); on = np.zeros(n, np.float32); t = 0.; pv = None
    for x in notes:
        m, L = x[0], x[1]; fl = x[2] if len(x) > 2 else ''; i0 = int(t * SR); i1 = int((t + L * step) * SR); t += L * step
        if m is None: pv = None; continue
        cu = np.full(n - i0, m, np.float32)
        if pv is not None: P = int(port * (2.2 if 's' in fl else 1) * SR); cu[:P] = pv + (m - pv) * (np.linspace(0, 1, P) ** .8)
        g = int(grace * SR)
        if 'g' in fl: cu[:g] = m + 2 * (np.linspace(1, 0, g) > .35)
        if 't' in fl: k = min(int(L * step * SR * .6), n - i0); cu[:k] += 1.0 * (np.sin(2 * np.pi * 9.5 * tt(k)) > 0) # nola (tebranma bezak)
        dv = np.maximum(tt(n - i0) - vib[2], 0); cu += np.sin(2 * np.pi * vib[0] * tt(n - i0)) * vib[1] * np.minimum(dv / .35, 1); f[i0:] = cu; e = int((i1 - i0) * (1 if 'l' in fl else leg)); v = .62 if '-' in fl else 1.0; a[i0:i0 + e] = v; on[i0:min(n, i0 + int(.03 * SR))] = v; pv = m
    a = sos(a, 11, 'low', 1); return f, np.clip(a, 0, 1), on
def nay(notes, step): # nay: garmonikalar va nafas
    f, a, on = line(notes, step, .90, .040, (4.9, .22, .28)); F = m2f(np.where(f > 0, f, 60)); ph = 2 * np.pi * np.cumsum(F) / SR; b = a * (1 + .12 * np.sin(2 * np.pi * 4.9 * tt(len(a)))); o = np.zeros(len(a), np.float32)
    for k, g, p in [(1, 1., 1), (2, .46, 1.6), (3, .26, 2.2), (4, .10, 3), (5, .07, 3), (6, .03, 3)]: o += (np.sin(ph * k + k * .7) * g * b ** p).astype(np.float32)
    nz = white(len(a)); br = svf(nz, np.minimum(F * 2, 9000).astype(np.float32), 2.2, 1) * .55 + sos(nz, 3200, 'high', 1) * .035; ch = sos(on, 60, 'low', 1); o += br * (a * .16 + ch * .55); return peak(o, 1400, 2, 1)
def gijjak(notes, step): # g'ijjak: kamon bilan chalinadi
    f, a, on = line(notes, step, .97, .070, (5.6, .32, .22)); F = m2f(np.where(f > 0, f, 60)).astype(np.float32); o = saw(F) * .7 + saw(F * 1.0022, .3) * .4 + pulse(F, .22) * .22; o += sos(white(len(a)), [1500, 5200], 'band', 1) * (.10 + .25 * sos(on, 30, 'low', 1)); o = svf(o.astype(np.float32), (900 + 3800 * a).astype(np.float32), .8); o = peak(peak(peak(peak(o, 310, 6, 2.2), 760, 5, 2.4), 1650, 4, 2.5), 3000, 3, 2); return sos(o, 150, 'high') * a
def surnay(notes, step): # surnay: qo'sh tilchali, jarangdor
    f, a, on = line(notes, step, .93, .030, (6.0, .30, .20), .045); F = m2f(np.where(f > 0, f, 60)).astype(np.float32); o = pulse(F, .16) * .8 + pulse(F * 1.002, .24, .4) * .4; o = peak(peak(peak(o, 950, 9, 2.4), 2100, 8, 2.8), 3400, 5, 2.5); o = sos(sos(o, 6800, 'low'), 330, 'high'); return o * a * (1 + .06 * np.sin(2 * np.pi * 6 * tt(len(a)))).astype(np.float32)
def karnay(f, dur, vel=1.): # karnay: uzun mis nay
    n = int((dur + .12) * SR); g = f * (1 - .10 * np.exp(-tt(n) / .035)); e = ad(n, .045, .12); o = sum(saw((g * d).astype(np.float32), p) * k for d, p, k in [(1, 0, .8), (1.004, .4, .6), (.5, .2, .55), (1.5, .1, .28)]); o = svf(o.astype(np.float32), (260 + f * 7.5 * e * vel * (.7 + .5 * np.exp(-tt(n) / .15))).astype(np.float32), 1.1); return peak(np.tanh(o * 1.5), 620, 5, 1.6) * e * vel
def bassn(f, dur, vel=1., cut=900., q=1.3, sub=.7, drv=1.6, d=.18, f0=None): # sintez bas
    n = int((dur + .04) * SR); F = np.full(n, f, np.float32)
    if f0: P = min(n, int(.06 * SR)); F[:P] = np.linspace(f0, f, P)
    o = saw(F) * .6 + saw(F * 1.006, .35) * .45 + pulse(F, .5, .2) * .25; o = svf(o, (f * 1.3 + cut * vel * np.exp(-tt(n) / d)).astype(np.float32), q); o = np.tanh(o * drv) * .8 + np.sin(2 * np.pi * np.cumsum(F) / SR).astype(np.float32) * sub; return o * ad(n, .003, .035) * vel
def reese(f, dur, lfo, vel=1.): # og'ir to'lqinsimon bas
    n = int((dur + .05) * SR); t = tt(n); F = np.full(n, f, np.float32); o = saw(F) + saw(F * 1.011, .3) + saw(F * .990, .6) + .6 * saw(F * 2.004, .1); c = 160 + 1900 * (.5 - .5 * np.cos(2 * np.pi * t * lfo)) ** 1.6; o = svf(o.astype(np.float32), c.astype(np.float32), 2.4); o = np.tanh(o * 1.7); return (o * .8 + np.sin(2 * np.pi * f * t) * .9).astype(np.float32) * ad(n, .004, .05) * vel
def synpl(f, dur=.35, vel=1., cut=3800.): # qisqa sintez torlama
    n = int((dur + .1) * SR); F = np.full(n, f, np.float32); o = saw(F) * .5 + saw(F * 1.004, .4) * .5 + pulse(F * 2, .5) * .16; return svf(o.astype(np.float32), (f + cut * vel * np.exp(-tt(n) / .085)).astype(np.float32), 1.6) * ex(n, dur * .55) * ad(n, .002, .05) * vel
def padc(ms, dur, cut=1500., sw=.0, att=.5, rel=.9): # stereo yostiqsimon akkord
    n = int((dur + rel) * SR); L = np.zeros(n, np.float32); R = np.zeros(n, np.float32); t = tt(n); wob = 1 + .0016 * np.sin(2 * np.pi * .23 * t)
    for j, m in enumerate(ms):
        f = m2f(m)
        for k, (d, pan) in enumerate([(-.09, -1), (-.045, .6), (0, 0), (.05, -.6), (.095, 1)]): s = saw((f * 2 ** (d / 12) * (wob if k % 2 else 2 - wob)).astype(np.float32), (j * .37 + k * .21) % 1); L += s * (.5 - .4 * pan); R += s * (.5 + .4 * pan)
    c = (cut * (1 + sw * t / max(dur, .1)) * (1 + .18 * np.sin(2 * np.pi * .11 * t + ms[0]))).astype(np.float32); e = ad(n, att, rel); return np.stack([svf(L, c, .75) * e, svf(R, c, .75) * e], 1) / len(ms)
def lead(notes, step, w=7): # katta sintez kuy (super arra)
    f, a, _ = line(notes, step, .95, .022, (5.4, .14, .30), .04); F = m2f(np.where(f > 0, f, 60)).astype(np.float32); L = np.zeros(len(a), np.float32); R = L.copy()
    for k in range(w): d = (k - (w - 1) / 2) / ((w - 1) / 2); s = saw((F * 2 ** (d * .16 / 12)).astype(np.float32), (k * .29) % 1); L += s * (.5 - .42 * d * (-1) ** k); R += s * (.5 + .42 * d * (-1) ** k)
    c = (1200 + 5200 * a).astype(np.float32); return np.stack([svf(L, c, .9) * a, svf(R, c, .9) * a], 1) / w
# ---- zarbli cholg'ular ----
def modes(n, f, M): t = tt(n); return sum(np.sin(2 * np.pi * f * r * t * (1 + (.02 * np.exp(-t * 40)))) * g * np.exp(-t / d) for r, g, d in M).astype(np.float32)
def halqa(n, dn=60, k=1.): # doira halqachalari
    o = np.zeros(n, np.float32); t = tt(n)
    for _ in range(dn): f = rng.uniform(4200, 11500); d = rng.uniform(.012, .05); s = int(rng.exponential(.016) * SR); m = min(n - s, int(.16 * SR)); o[s:s + m] += np.sin(2 * np.pi * f * t[:m]) * np.exp(-t[:m] / d) * rng.uniform(.2, 1) if m > 0 else 0
    return o * k / 7
def D_dum(f=88): n = int(.75 * SR); return modes(n, f, [(1, 1, .17), (1.59, .42, .10), (2.14, .24, .07), (2.92, .12, .04)]) * 1.0 + sos(white(n), 1300, 'low') * ex(n, .007) * .5 + halqa(n, 40, .16)
def D_tak(f=88): n = int(.42 * SR); return modes(n, f * 1.05, [(1.59, .22, .05), (2.3, .5, .055), (3.6, .55, .045), (5.1, .42, .03), (7.3, .3, .02)]) + sos(white(n), [900, 6500], 'band', 1) * ex(n, .010) * 1.3 + halqa(n, 90, .55)
def D_tek(f=88): n = int(.22 * SR); return modes(n, f, [(3.2, .4, .025), (5.6, .34, .018)]) + sos(white(n), [2000, 8000], 'band', 1) * ex(n, .006) * .9 + halqa(n, 46, .40)
def D_kaft(f=92): n = int(.35 * SR); return modes(n, f, [(1, .5, .05), (1.8, .4, .035)]) + sos(white(n), [500, 3500], 'band', 1) * ex(n, .013) * 1.2 + halqa(n, 60, .3)
def nogora(f=70): n = int(.95 * SR); t = tt(n); return (np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.exp(-t * 28))) / SR) * np.exp(-t / .24)).astype(np.float32) + modes(n, f, [(1.6, .3, .12), (2.4, .16, .07)]) + sos(white(n), 2200, 'low') * ex(n, .012) * .55
def kick(f=47, p=150, d=.20, cl=.35): n = int(.48 * SR); t = tt(n); return np.tanh((np.sin(2 * np.pi * np.cumsum(f + p * np.exp(-t * 42) + 420 * np.exp(-t * 260)) / SR) * np.exp(-t / d)) * 1.7).astype(np.float32) + sos(white(n), 2500, 'high', 1) * ex(n, .003) * cl
def snare(f=185, d=.13, br=1.): n = int(.42 * SR); t = tt(n); return (np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.exp(-t * 60))) / SR) * np.exp(-t / .07)).astype(np.float32) * .8 + sos(white(n), [900, 9500], 'band', 1) * ex(n, d) * .95 * br
def clap():
    n = int(.40 * SR); w = sos(white(n), [850, 6000], 'band', 1); e = np.zeros(n, np.float32)
    for s, g in [(0, .8), (.011, .7), (.021, .9), (.031, 1)]: i = int(s * SR); e[i:] = np.maximum(e[i:], g * np.exp(-tt(n - i) / (.008 if s < .03 else .085)))
    return w * e * 1.5
def hat(d=.030, hp=7200): n = int(max(d * 7, .08) * SR); t = tt(n); s = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in [2170, 3140, 4210, 5380, 5930, 8120]) / 6; return sos((s * .5 + white(n) * .6).astype(np.float32), hp, 'high', 2) * ex(n, d) * ad(n, .0004, .01)
def shak(d=.045): n = int(.16 * SR); return sos(white(n), [5200, 12500], 'band', 1) * (np.minimum(tt(n) / .016, 1) * np.exp(-tt(n) / d)).astype(np.float32)
def crash(d=.9): n = int(d * 4.2 * SR); w = sos(white(n), 3600, 'high', 1); t = tt(n); s = sum(np.sin(2 * np.pi * f * t + f) for f in rng.uniform(3000, 12000, 40)) / 14; return ((w * .7 + s * .5) * np.exp(-t / d)).astype(np.float32)
def riser(dur, up=True): n = int(dur * SR); t = tt(n) / dur; w = white(n); c = 300 + 9000 * (t ** 2 if up else (1 - t) ** 2); return svf(w, c.astype(np.float32), 2.2, 1) * ((t ** 2.2) if up else (1 - t) ** 1.8).astype(np.float32)
def boom(f=38): n = int(2.2 * SR); t = tt(n); return np.tanh(np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-t * 9)) / SR) * np.exp(-t / .6) * 1.5).astype(np.float32) + sos(white(n), 500, 'low') * ex(n, .10) * .8
# ---- miks ----
def reverb(x, dec=1.9, pre=.018, hi=5200, lo=220): # stereo, sintetik zal
    n = int(dec * 1.35 * SR); t = tt(n); o = []
    for c in range(2):
        r = np.random.default_rng(100 + c); w = r.standard_normal(n).astype(np.float32); b1 = sos(w, 900, 'low', 1) * np.exp(-t * 6.9 / dec); b2 = sos(w, [900, 4000], 'band', 1) * np.exp(-t * 6.9 / (dec * .78)); b3 = sos(w, 4000, 'high', 1) * np.exp(-t * 6.9 / (dec * .42)); ir = (b1 + b2 + b3 * .7).astype(np.float32); ir[:int(.004 * SR)] = 0
        for d, g in [(.011, 6), (.019, -5), (.027, 4.4), (.041, -3.6), (.058, 3)]: ir[int((d + c * .0021) * SR)] += g
        ir = np.concatenate([np.zeros(int(pre * SR), np.float32), ir]); ir /= np.sqrt((ir ** 2).sum()); y = fftconvolve(x[:, c], ir)[:len(x)]; o.append(y)
    y = np.stack(o, 1).astype(np.float32); return sos(sos(y, hi, 'low', 1), lo, 'high', 1)
@nb.njit(**J)
def _dly(x, dl, fb, k):
    n = len(x); o = np.zeros((n, 2), np.float32); la = 0.0; lb = 0.0
    for i in range(n):
        a = o[i - dl, 1] if i >= dl else 0.0; b = o[i - dl, 0] if i >= dl else 0.0; la += (a - la) * k; lb += (b - lb) * k; o[i, 0] = (x[i, 0] + x[i, 1]) * .5 + la * fb; o[i, 1] = lb * fb
    return o
def delay(x, t, fb=.46): # ping-pong
    d = int(t * SR); y = _dly(np.concatenate([np.zeros((d, 2), np.float32), x])[:len(x)], d, fb, .42); return sos(y, 320, 'high', 1)
def kw(x): return shelf(sos(x, 48, 'high', 2), 1700, 4.0) # K vaznlash (taxminiy)
def loud(x, gate=True): # LUFS (BS.1770 uslubida)
    if x.ndim == 1: x = np.stack([x, x], 1)
    y = kw(x) ** 2; h = int(.1 * SR); m = len(y) // h; e = y[:m * h].reshape(m, h, 2).mean(1).sum(1); b = np.convolve(e, np.ones(4) / 4, 'valid'); L = -.691 + 10 * np.log10(b + 1e-12); g = L > -70
    if not g.any(): return -99.
    r = -.691 + 10 * np.log10(b[g].mean()) - 10; g &= L > r; return float(-.691 + 10 * np.log10(b[g].mean()))
@nb.njit(**J)
def _lim(x, thr, look, rel): # oldindan ko'ruvchi cheklagich
    n = len(x); g = np.ones(n, np.float32); o = np.zeros_like(x)
    for i in range(n): p = max(abs(x[i, 0]), abs(x[i, 1])); g[i] = thr / p if p > thr else 1.0
    m = np.ones(n, np.float32); dq = np.empty(n, np.int64); h = 0; t = 0
    for i in range(n):
        while t > h and g[dq[t - 1]] >= g[i]: t -= 1
        dq[t] = i; t += 1
        if dq[h] <= i - look: h += 1
        m[i] = g[dq[h]]
    c = 1.0; s = 0.0; w = 1.0 / look; q = np.ones(look, np.float32); s = float(look)
    for i in range(n):
        c = m[i] if m[i] < c else c + (m[i] - c) * rel; s += c - q[i % look]; q[i % look] = c; j = i - look + 1
        if j >= 0: o[j, 0] = x[j, 0] * s * w; o[j, 1] = x[j, 1] * s * w
    return o
@nb.njit(**J)
def _comp(x, thr, ratio, at, re):
    n = len(x); o = np.empty_like(x); e = 0.0; g = 1.0
    for i in range(n):
        p = max(abs(x[i, 0]), abs(x[i, 1])); e += (p - e) * (at if p > e else re); d = 20 * np.log10(e + 1e-6) - thr; t = 10 ** (-d * (1 - 1 / ratio) / 20) if d > 0 else 1.0; g = t; o[i, 0] = x[i, 0] * g; o[i, 1] = x[i, 1] * g
    return o
class Mix:
    def __init__(s, sec): s.n = int((sec + 3.5) * SR); s.st = {}; s.rev = np.zeros((s.n, 2), np.float32); s.dl = np.zeros((s.n, 2), np.float32); s.kt = []
    def tr(s, k): return s.st.setdefault(k, np.zeros((s.n, 2), np.float32))
    def put(s, k, t, x, g=1., pan=0.): # joylash
        b = s.tr(k); i = int(t * SR)
        if i < 0: x = x[-i:]; i = 0
        m = min(len(x), s.n - i)
        if m <= 0: return
        if x.ndim == 1: th = (pan + 1) * np.pi / 4; b[i:i + m, 0] += x[:m] * g * np.cos(th) * 1.414; b[i:i + m, 1] += x[:m] * g * np.sin(th) * 1.414
        else: b[i:i + m] += x[:m] * g
    def duck(s, dep, rel=.16): # kikka qarab bosish
        g = np.ones(s.n, np.float32); m = int(rel * 2.4 * SR); c = (1 - dep * np.exp(-tt(m) / rel) ** 1.0).astype(np.float32); c[:int(.004 * SR)] = np.linspace(1, 1 - dep, int(.004 * SR))
        for t in s.kt: i = int(t * SR); k = min(m, s.n - i); g[i:i + k] = np.minimum(g[i:i + k], c[:k])
        return g[:, None]
    def done(s, conf, dtime, rdec=2.0, tgt=-14., rg=1., out=None): # conf: nom -> (LUFS, past kesim, aks-sado, kechikish, duck)
        o = np.zeros((s.n, 2), np.float32); info = {}
        for k, x in s.st.items():
            L, hp, rv, dl, dk = conf[k]; x = sos(x, hp, 'high', 2) if hp else x; l = loud(x)
            if l < -80: continue
            x = x * 10 ** ((L - l) / 20); p = np.abs(x).max(); info[k] = (round(L, 1), round(float(p), 2)); x = x * s.duck(dk) if dk and s.kt else x; o += x; s.rev += x * rv; s.dl += x * dl
        d = delay(s.dl, dtime); s.rev += d * .22; r = reverb(s.rev, rdec) * rg
        if s.kt: r = r * s.duck(.28, .2)
        o += d * .9 + r; o = sos(o, 28, 'high', 2); o *= 10 ** ((-17 - loud(o)) / 20); o = _comp(o, -14., 1.7, .0006, .00006); o = shelf(o, 6500, 2.4); g = 10 ** ((tgt - loud(o)) / 20)
        for _ in range(3): y = _lim(np.tanh(o * g * .9) / .9, .89, 220, .00016); l = loud(y); g *= 10 ** ((tgt - l) / 20)
        return y, info
