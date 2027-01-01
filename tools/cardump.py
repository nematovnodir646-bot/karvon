# Ko'rib chiqish: eksport qilingan mashinani detallari va g'ildiraklari bilan chizish
import sys, pickle, numpy as np; from PIL import Image; import carview as cv, cars
def dec(A, k, m):
    p = A[k + '_p'] * np.array(m['s']) + np.array(m['lo']); q = A[k + '_n'].astype(float) / 32767; z = 1 - np.abs(q).sum(1); t = np.maximum(-z, 0); n = np.stack([q[:, 0] - np.sign(q[:, 0]) * t, q[:, 1] - np.sign(q[:, 1]) * t, z], 1); n /= np.linalg.norm(n, axis=1)[:, None]; i = A[k + '_i']; T = (np.cumsum(i.astype(np.int64)) if m['d'] else i).reshape(-1, 3); return p, n, A[k + '_a'] / 255, T, A.get(k + '_m')
def load(d, n, views, W=900, H=520, col=(.55, .02, .02)):
    A, me = pickle.load(open(f'{d}/{n}.pkl', 'rb')); me['mi']['wells'] = me['wells']; C, mc = pickle.load(open(f'{d}/common.pkl', 'rb')); p, nn, a, T, _ = dec(A, 'body0', me['body'][0]); ms = [(p, nn, a, T, 0)]; p, nn, a, T, mt = dec(A, 'parts0', me['parts'][0]); ms.append((p, nn, a, T, 1 + mt)); rn = dict(lochin=0, bori=1, arslon=2, chavandoz=3, safar=4, furgon=4)[n]; p, nn, a, T, mt = dec(C, 'rim%d0' % rn, mc['rim%d' % rn][0])
    for (wx, wy, ra, zi), (tr, zo, tw) in zip(me['wells'], me['tyre']):
        R = tr * (.52 if n == 'arslon' else .60 if n in ('chavandoz', 'safar', 'furgon') else .735); s = np.array([R / .25, R / .25, tw / .28 * .92]); c = np.array([wx, tr, zo - tw / 2])
        for sd in (1, -1):
            k = np.array([sd, 1, sd]); ms.append((p * s * k + c * np.array([1, 1, sd]), nn / s * k / np.linalg.norm(nn / s, axis=1)[:, None], a, T, 4)); th = np.linspace(0, 2 * np.pi, 48, endpoint=False); pr = [(R * 1.0, tw / 2 * .86), (R + .012, tw / 2 * .93), ((R + tr) / 2, tw / 2 * 1.0), (tr - .02, tw / 2 * .95), (tr - .004, tw / 2 * .84), (tr, tw / 2 * .7), (tr, -tw / 2 * .7), (tr - .02, -tw / 2 * .95), (R, -tw / 2 * .86)]; V = np.array([[r * np.cos(t), r * np.sin(t), z] for r, z in pr for t in th]); pn = np.array([(-.3, .95), (-.1, 1), (0, 1), (.5, .8), (.9, .4), (1, 0), (1, 0), (.5, -.8), (-.2, -1)]); N = np.array([[a_ * np.cos(t), a_ * np.sin(t), b_] for a_, b_ in pn for t in th]); F = []
            for i in range(len(pr) - 1):
                for j in range(48): q = (j + 1) % 48; F += [(i * 48 + j, i * 48 + q, i * 48 + 48 + j), (i * 48 + q, i * 48 + 48 + q, i * 48 + 48 + j)]
            ms.append((V * np.array([1, 1, sd]) + c * np.array([1, 1, sd]), N * np.array([1, 1, sd]), np.ones(len(V)), np.array(F), 6))
    I = [cv.shade(cv.view(ms, e, t, f, W, H), A['mask'].transpose(1, 2, 0), me['mi'], col) for e, t, f in views]; return np.concatenate(I, 1)
if __name__ == '__main__':
    d = sys.argv[1]; V = [((4.6, 1.25, 4.4), (.15, .5, 0), 30), ((-4.6, 1.5, 4.2), (-.15, .5, 0), 30)]; Image.fromarray(np.concatenate([load(d, n, V) for n in sys.argv[3:]], 0)).save(sys.argv[2], quality=92)
