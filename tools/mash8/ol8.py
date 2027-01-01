# 1-bosqich (yangi 8 mashina): .glb / .obj dan uchburchaklar -> ex_<mashina>.npz (P, N, UV, M, O, mats, objs); .blend fayllar mash/olish.py orqali
# python -I ol8.py <mashina> <fayl> <chiqish.npz>
import sys, json, struct, numpy as np
car, f, out = sys.argv[1:4]
def glb(f):
    b = open(f, 'rb').read(); n, = struct.unpack('<I', b[12:16]); j = json.loads(b[20:20 + n]); o = 20 + n; n2, = struct.unpack('<I', b[o:o + 4]); B = b[o + 8:o + 8 + n2]; T = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; W = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); w = W[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or t.itemsize * w; c = a['count']; r = np.frombuffer(B, 'u1', st * (c - 1) + t.itemsize * w, o); r = np.lib.stride_tricks.as_strided(r, (c, t.itemsize * w), (st, 1)).copy().view(t).reshape(c, w); return r.astype('f4') / np.iinfo(t).max if a.get('normalized') else r
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix'], 'f8').reshape(4, 4).T
        M = np.eye(4); x, y, z, w = n.get('rotation', [0, 0, 0, 1]); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get('scale', [1, 1, 1])); M[:3, 3] = n.get('translation', [0, 0, 0]); return M
    L = [[] for _ in range(5)]; mats = [m.get('name', str(i)) for i, m in enumerate(j['materials'])]; dup = {}; 
    for i, m in enumerate(mats): dup[m] = dup.get(m, 0) + 1; mats[i] = m if dup[m] == 1 else f'{m}#{dup[m]}'
    mats.append('-'); objs = []
    def yur(i, A):
        n = j['nodes'][i]; A = A @ mat(n)
        if 'mesh' in n:
            nm = n.get('name') or j['meshes'][n['mesh']].get('name') or str(i); objs.append(nm)
            for p in j['meshes'][n['mesh']]['primitives']:
                if p.get('mode', 4) != 4: continue
                V = acc(p['attributes']['POSITION']); I = acc(p['indices']).ravel().astype('i8') if 'indices' in p else np.arange(len(V)); I = I[:len(I) // 3 * 3].reshape(-1, 3); Q = (V.astype('f8') @ A[:3, :3].T + A[:3, 3]).astype('f4')
                if 'NORMAL' in p['attributes']: N = acc(p['attributes']['NORMAL']).astype('f8') @ np.linalg.inv(A[:3, :3]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
                else: N = np.zeros_like(Q)
                U = acc(p['attributes']['TEXCOORD_0']).astype('f4') if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(V), 2), 'f4')
                if np.linalg.det(A[:3, :3]) < 0: I = I[:, ::-1]
                L[0].append(Q[I]); L[1].append(N[I].astype('f4')); L[2].append(U[I]); L[3].append(np.full(len(I), p.get('material', len(mats) - 1), 'i4')); L[4].append(np.full(len(I), len(objs) - 1, 'i4'))
        for c in n.get('children', []): yur(c, A)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: yur(r, np.eye(4))
    return (*[np.concatenate(x) for x in L], mats, objs)
def obj(f): # v/vt/vn, ko'pburchaklar yelpig'ich bilan bo'linadi
    V, T, N, F, mats, objs = [], [], [], [], [], []; m = o = 0
    for l in open(f, errors='replace'):
        k = l[:2]
        if k == 'v ': V.append(l[2:])
        elif k == 'vt': T.append(l[3:])
        elif k == 'vn': N.append(l[3:])
        elif k == 'f ':
            q = l.split()[1:]
            for i in range(1, len(q) - 1): F.append((q[0], q[i], q[i + 1], m, o))
        elif k == 'o ': objs.append(l[2:].strip()); o = len(objs) - 1
        elif l.startswith('usemtl'):
            n = l[7:].strip(); m = mats.index(n) if n in mats else (mats.append(n) or len(mats) - 1)
    P = lambda L, w: np.array(' '.join(L).split(), 'f4').reshape(len(L), -1)[:, :w]; V, T, N = P(V, 3), P(T, 2), P(N, 3); C = [q for t in F for q in t[:3]]; S = np.array([[int(x) if x else 0 for x in (c.split('/') + ['', ''])[:3]] for c in C], 'i4').reshape(-1, 3, 3) - 1
    return V[S[..., 0]], N[S[..., 2]], T[S[..., 1]], np.array([t[3] for t in F], 'i4'), np.array([t[4] for t in F], 'i4'), mats, objs
P, N, UV, M, O, mats, objs = glb(f) if f.lower().endswith('.glb') else obj(f); np.savez(out, P=P, N=N, UV=UV, M=M, O=O, mats=np.array(mats), objs=np.array(objs)); print(car, len(P), 'uchburchak', len(mats), 'material', len(objs), 'obyekt', P.reshape(-1, 3).min(0).round(3), P.reshape(-1, 3).max(0).round(3))
