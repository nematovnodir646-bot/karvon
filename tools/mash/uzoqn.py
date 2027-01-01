# LOD1/LOD2 normallari: har burchakda normal asl yuzaning SHU UCHBURCHAK ICHIGA biroz surilgan nuqtasidan olinadi.
# Shunda eshik va kapot tirqishining qiya cheti normali panelga yoyilib, "g'ijim" aks ettirish hosil qilmaydi.
import numpy as np
from mz import *
def _guruh(P, N0, w, ang, eps=2e-5): # bir joydagi burchaklarning yaqin normallarini o'rtalash
    T = len(P); F = N0.reshape(-1, 3).astype('f8'); q = np.round(P.reshape(-1, 3) / eps).astype(np.int64)
    with np.errstate(over='ignore'): h = q @ np.array([1000003, 736878700001, 91267309100003], np.int64)
    o = np.argsort(h, kind='stable'); hs = h[o]; st = np.flatnonzero(np.r_[True, hs[1:] != hs[:-1]]); n = np.diff(np.r_[st, len(hs)]); N = np.empty((3 * T, 3)); ca = np.cos(np.radians(ang))
    for k in np.unique(n):
        s = st[n == k]
        for b in range(0, len(s), max(1, 4000000 // (k * k))):
            i = o[s[b:b + max(1, 4000000 // (k * k)), None] + np.arange(k)]; f = F[i]; d = np.einsum('mix,mjx->mij', f, f); m = (d > ca) * w[i][:, None, :]; N[i] = np.einsum('mij,mjx->mix', m, f)
    l = np.linalg.norm(N, axis=1, keepdims=True); return np.where(l > 1e-9, N / np.maximum(l, 1e-9), F).reshape(T, 3, 3).astype('f4')
def qayta(L, S, ins=.16, mx=.045, h=.030, ang=24): # L: soddalashtirilgan (V,N,C,I), S: asl (V,N,C,I) -> yangi (V,N,C,I), tuzatilgan burchaklar ulushi
    V, N, C, I = L; P = V[I].astype('f8'); c = C[I[:, 0]]; g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(g, axis=1); fn = g / np.maximum(ar, 1e-14)[:, None]; s = np.where((fn * N[I].sum(1)).sum(1) < 0, -1., 1.); fn *= s[:, None]
    d = P.mean(1)[:, None] - P; l = np.linalg.norm(d, axis=2, keepdims=True); Q = (P + d * np.minimum(ins, mx / np.maximum(l, 1e-9))).reshape(-1, 3); F = np.repeat(fn, 3, 0); cc = np.repeat(c, 3); O = N[I].reshape(-1, 3).astype('f8'); ok = np.zeros(len(Q), bool); SV, SN, SC, SI = S; sc = SC[SI[:, 0]]
    for k in np.unique(c):
        t = np.flatnonzero(sc == k); j = np.flatnonzero(cc == k)
        if len(t) < 2: continue
        R = Ray(np.ascontiguousarray(SV[SI[t]], 'f4'))
        for sg in (1, -1): # avval tashqaridan, topilmasa ichkaridan
            r = j[~ok[j]]
            if not len(r): break
            i, tt, u, v = R.hit((Q[r] + F[r] * h * sg).astype('f4'), (-F[r] * sg).astype('f4')); m = (i >= 0) & (np.abs(tt - h) < h * .95); q = SI[t[np.maximum(i, 0)]]; n = SN[q[:, 0]] * (1 - u - v)[:, None] + SN[q[:, 1]] * u[:, None] + SN[q[:, 2]] * v[:, None]; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); m &= (n * F[r]).sum(1) > .5; O[r[m]] = n[m]; ok[r[m]] = True
    e = [P[:, (i + 1) % 3] - P[:, i] for i in range(3)]; E = [x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12) for x in e]; w = np.stack([np.arccos(np.clip(-(E[i] * E[i - 1]).sum(1), -1, 1)) for i in range(3)], 1).ravel() * np.repeat(ar, 3) ** .7
    M = _guruh(P, O, w + 1e-12, ang); return weld(P.astype('f4'), M, c), float(ok.mean())
