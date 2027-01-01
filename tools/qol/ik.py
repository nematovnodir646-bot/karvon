# ik.py: yelka-tirsak-bilak hisobi (o'yindagi JS bilan bir xil matematika), hamma mashina uchun sinov
import sys, json; sys.path.insert(0, 'tools/qol'); import numpy as np
S = 'ish'; nz = lambda v: v / (np.linalg.norm(v) + 1e-12)
RUL = json.load(open(S + '/work/qol/rul.json'))
G = dict(r8=([.02, .95, -.36], [.525, .685, -.36], -.38), m3=([-.25, .985, -.38], [.255, .72, -.38], -.38), m4=([-.235, 1.095, -.42], [.27, .83, -.42], -.38), agera=([-.075, .935, -.374], [.418, .727, -.386], -.255), svj=([-.06, .925, -.36], [.445, .66 + .034, -.36], -.38), t4=([.12, .925, -.336], [.7, .7, -.336], -.353), chiron=([-.06, .955, -.36], [.445, .69 + .048, -.36], -.38),
  mistral=([-.03, 1.058, -.39], [.5502, .7803, -.3901], -.3073), amg=([-.62, 1., -.405], [-.2109, .7199, -.4025], -.2747), ghost=([-.22, 1.17, -.41], [.3851, .9548, -.4032], -.2454), brabus=([-.28, 1.52, -.42], [.3041, 1.234 + .030, -.4193], -.3339), genesis=([-.48, 1., -.385], [.0776, .7979, -.3776], -.2661), mie=([-.02, 1.03, -.4], [.5626, .7296 + .036, -.3993], -.229), laf=([-.04, .94, -.36], [.465, .675 - .022, -.36], -.38), f2=([.165, .8, 0], [.5, .612, 0], -.3), chavandoz=([-.20, 1.165, -.36], [.305, .9, -.36], -.38))
RUL['chavandoz'] = [.172, 0, .0145]
C0 = np.array([.083, 0, -.0370]); TAU = np.radians(10); L1, L2 = .285, .262 # kaftdagi gardish o'qi; yelka-tirsak, tirsak-bilak
def tutqich(rul, wc, tilt, fi, al, sd): # sd -1 chap, +1 o'ng: kaftning mashina o'qlaridagi holati (ustunlar a, b, n) va bilak nuqtasi
    R, x, rho = rul; c, s = np.cos(fi), np.sin(fi); ct, st = np.cos(tilt), np.sin(tilt); Rx = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); Rz = np.array([[ct, -st, 0], [st, ct, 0], [0, 0, 1]]); W = Rz @ Rx
    d = np.array([0, 1., 0]); o = np.array([0, 0, sd]); f = np.array([1., 0, 0]); u = f * np.cos(al) - o * np.sin(al); n = o * np.cos(al) + f * np.sin(al) # al>0: barmoqlar markazga, kaft orqasi oldinga qaraydi
    a = u * np.cos(TAU) + d * np.sin(TAU); b = d * np.cos(TAU) - u * np.sin(TAU); H = np.stack([a, b, n], 1); cc = C0 - [0, 0, rho - .0178]; p = np.array([x, 0, sd * R]) - H @ cc; return W @ H, np.array(wc) + W @ p
def tirsak(S0, w, sv, sd): # ikki suyak: sv - tirsakning yelka-bilak o'qi atrofidagi burchagi (0 pastga, musbat tashqariga)
    v = w - S0; D = np.linalg.norm(v); D2 = min(D, .985 * (L1 + L2)); e = v / D; x = (D2 * D2 + L1 * L1 - L2 * L2) / (2 * D2); h = np.sqrt(max(L1 * L1 - x * x, 0)); dn = np.array([0, -1., 0]); dn = nz(dn - e * (dn @ e)); ou = np.cross(e, dn) * 1.; ou = ou if ou[2] * sd > 0 else -ou; q = dn * np.cos(sv) + ou * np.sin(sv); return S0 + e * x + q * h, D
def bilak(H, E, w): # bilak burchaklari: eps - orqaga bukilish, dl - bosh barmoq tomonga og'ish
    f = nz(w - E); a, b, n = H.T; return np.degrees(np.arctan2(-(f @ n), f @ a)), np.degrees(np.arcsin(np.clip(-(f @ b), -1, 1)))
def narx(eps, dl, sv, E, S0, sd, al):
    c = ((eps - 18) / 30) ** 2 + ((dl + 6) / 16) ** 2 + ((np.degrees(sv) - 28) / 45) ** 2 + (np.degrees(al) / 40) ** 2; c += (max(0, (E[2] - S0[2]) * sd - .09) / .03) ** 2; return c
def yech(car, fi, sd, dx=0.):
    eye, wc, tilt = G[car]; S0 = np.array(eye) + [-.075 + dx, -.250, sd * .185]; best = None
    for al in np.radians(np.arange(-60, 61, 5)):
        H, w = tutqich(RUL[car], wc, tilt, fi, al, sd)
        for sv in np.radians(np.arange(-60, 91, 6)):
            E, D = tirsak(S0, w, sv, sd); eps, dl = bilak(H, E, w); c = narx(eps, dl, sv, E, S0, sd, al)
            if best is None or c < best[0]: best = (c, np.degrees(al), np.degrees(sv), eps, dl, D, E - np.array(eye), w - np.array(eye))
    return best
if __name__ == '__main__':
    for car in G:
        o = []
        for fi in (0, 1.0, 1.87):
            for sd in (-1, 1): b = yech(car, fi, sd); o.append('%s%.1f c%.1f al%4.0f sv%4.0f eps%4.0f dl%4.0f D%.3f' % ('ch' if sd < 0 else 'o\'', fi, *b[:6]))
        print(car.ljust(9), ' | '.join(o))
