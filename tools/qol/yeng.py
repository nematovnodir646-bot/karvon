# yeng.py: yeng matosini Blender'da simulyatsiya qilish. Qo'l to'g'ri holatdan rul ushlagan holatgacha bukiladi, mato burmalari o'zi hosil bo'ladi -> yeng.npz
import sys; sys.path.insert(0, 'tools/qol')
from gavda import *
from ushla import aylan, nz
import jadval as jd
from korik import normal, uch, Nur
def holat(car='chavandoz'): # bog'lash holati: S, E, W va kaft o'qlari (mashina o'qlarida, yelka boshida)
    dx, R = jd.yech(car); r = R[13]; return r['S'], r['E'], r['w'], r['H']
def ramka(S0, E, W): # suyak o'qlari: [bo'ylab, tirsak sharniri, uchinchi]
    u = nz(E - S0); f = nz(W - E); h = nz(np.cross(u, f)); return np.stack([u, h, np.cross(u, h)], 1), np.stack([f, h, np.cross(f, h)], 1)
class Qol:
    def __init__(s):
        d = yukla(); s.d = d; bo = d['bones']; J = lambda n: bo[n + '.L']['h']; s.S, s.E, s.W = J('upperarm01'), J('lowerarm01'), J('wrist'); W = d['W']; n = len(d['V']); g = lambda ns: sum((np.bincount(np.array(W[k + '.L'])[:, 0].astype(int), np.array(W[k + '.L'])[:, 1], n) for k in ns), np.zeros(n))
        s.wH = g(['wrist'] + ['metacarpal%d' % i for i in range(1, 5)] + ['finger%d-%d' % (f, k) for f in range(1, 6) for k in (1, 2, 3)]); s.wF = g(['lowerarm01', 'lowerarm02']); s.wU = g(['upperarm01', 'upperarm02']); s.wT = np.clip(1 - s.wH - s.wF - s.wU, 0, 1); s.V = d['V']; s.l1, s.l2 = np.linalg.norm(s.E - s.S), np.linalg.norm(s.W - s.E)
        s.F = d['B']
    def qoy(s, S0, E, W, tw=0.): # terilash: yelka S0 ga, tirsak E, bilak W; bilak bo'ylab buralish tw (kaftda to'liq)
        A0, B0 = ramka(s.S, s.E, s.W); A1, B1 = ramka(S0, E, W); k1, k2 = np.linalg.norm(E - S0) / s.l1, np.linalg.norm(W - E) / s.l2; p = s.V - s.S; q = s.V - s.E; a = p @ A0; a[:, 0] *= k1; PU = a @ A1.T + S0; b = q @ B0; t = np.clip(b[:, 0] / s.l2, 0, 1); b[:, 0] *= k2; c, z = np.cos(tw * t), np.sin(tw * t); b[:, 1], b[:, 2] = b[:, 1] * c - b[:, 2] * z, b[:, 1] * z + b[:, 2] * c; PF = b @ B1.T + E
        PT = p + S0; w = s.wU + s.wF + s.wH + s.wT; wf = s.wF + s.wH; return (PU * s.wU[:, None] + PF * wf[:, None] + PT * s.wT[:, None]) / w[:, None]
