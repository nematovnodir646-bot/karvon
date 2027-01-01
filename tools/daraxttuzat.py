# daraxttuzat.py SCATTER.png INDEKS.json CHIQISH.png : berilgan qatorlarni olib tashlab qayta o'rash
import sys, os, json, struct, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack import pack
def unpack(p):
    b = np.asarray(Image.open(p)).astype(np.uint8).tobytes(); n = struct.unpack('<I', b[:4])[0]; h = json.loads(b[4:4 + n]); o = {}
    for a in h['a']:
        d = np.dtype(a['t']); r = np.frombuffer(b[4 + n + a['o']:4 + n + a['o'] + a['b']], np.uint8); o[a['n']] = (r.reshape(d.itemsize, -1).T.copy().tobytes() if d.itemsize > 1 else r.tobytes()); o[a['n']] = np.frombuffer(o[a['n']], d)
    return o, h['m']
A, m = unpack(sys.argv[1]); L = json.load(open(sys.argv[2])); k = np.ones(len(A['x']), bool); k[L] = False; print('oldin', len(k), m); ky = np.repeat(np.arange(65536), A['n']); assert len(ky) == len(k); B = {n: (np.bincount(ky[k], minlength=65536).astype(np.uint16) if n == 'n' else v[k]) for n, v in A.items()}; m['n'] = int(k.sum()); pack(sys.argv[3], B, m); C, mc = unpack(sys.argv[3]); assert all((C[n] == B[n]).all() for n in B) and mc == m; print('keyin', mc, 'fayl', os.path.getsize(sys.argv[3]), 'eski', os.path.getsize(sys.argv[1]))
