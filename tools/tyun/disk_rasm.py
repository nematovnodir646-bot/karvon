# Garajdagi tanlov uchun disklarning kichik rasmlari: game/img/disk.webp (8 ta katak, shaffof fon)
import pickle, sys
from disk import *; from yuk import view2, boya, W
from PIL import Image
KAT, KK = 144, 4; sl = A([3, 8, 4, 7, 1], 'f4'); tay = []
def yuza(ta): n = np.repeat(bir(np.cross(ta[:, 1] - ta[:, 0], ta[:, 2] - ta[:, 0]))[:, None], 3, 1).reshape(-1, 3); return ta.reshape(-1, 3), n, np.arange(len(ta) * 3).reshape(-1, 3)
for st in range(8):
    (L0, _), _ = pickle.load(open(W + f'disk{st}.pkl', 'rb')); V, N, C, I, Ao = L0; tv, tn, ti = yuza(aylan(SHINA, 96, (3, 0, 1))); dv, dn, di = yuza(aylan([(.03, .010), (.236, .010)], 64)); n = KAT * KK
    g = view2([(V, N, Ao, I, sl[C]), (tv, tn, np.full(len(tn), .8), ti, 9.), (dv, dn, np.full(len(dn), .30), di, 9.)], np.array((.36, .13, 1.62)), (0, 0, .02), 24.2, n, n, 1); X = boya(g).astype('f8') / 255; X = np.clip(X ** .86 * 1.10, 0, 1); h = g['hit'].astype('f8').reshape(KAT, KK, KAT, KK); X = (X.reshape(KAT, KK, KAT, KK, 3) * h[..., None]).sum((1, 3)); a = h.sum((1, 3)); X = X / np.maximum(a, 1e-9)[..., None]; tay.append(np.dstack([X, a / KK / KK]))
im = Image.fromarray((np.concatenate(tay, 1) * 255 + .5).astype(np.uint8), 'RGBA'); im.save('game/img/disk.webp', quality=84, method=6, exact=False)
bg = Image.new('RGBA', im.size, (234, 223, 200, 255)); bg.alpha_composite(im); bd = Image.new('RGBA', im.size, (22, 38, 44, 255)); bd.alpha_composite(im); j = Image.new('RGB', (im.width, im.height * 2)); j.paste(bg.convert('RGB'), (0, 0)); j.paste(bd.convert('RGB'), (0, im.height)); j.save(W + 'disk_rasm.jpg', quality=92)
import os; print(im.size, os.path.getsize('game/img/disk.webp'))
