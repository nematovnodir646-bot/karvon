# yertuzat.mjs natijasini (float32) height.png ga yozish. usage: yertuzat.py ESKI.png YANGI.f32 CHIQISH.png
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack import png
HMIN, HR = 18.0, 748.0
old = np.asarray(Image.open(sys.argv[1])).astype(np.uint16); h = np.fromfile(sys.argv[2], np.float32).reshape(old.shape).astype(np.float64)
q = np.round(np.sqrt(np.clip((h - HMIN) / HR, 0, 1)) * 65535).astype(np.uint16); d = q != old
assert (q <= old).all(), 'yer faqat pastga tushishi kerak'
png(sys.argv[3], q); back = np.asarray(Image.open(sys.argv[3])).astype(np.uint16); assert (back == q).all()
f = lambda a: HMIN + (a.astype(np.float64) / 65535) ** 2 * HR
print('o‘zgargan kataklar', int(d.sum()), 'eng ko‘p', round(float((f(old) - f(q)).max()), 3), 'm; fayl', round(os.path.getsize(sys.argv[3]) / 1e6, 3), 'MB (eski', round(os.path.getsize(sys.argv[1]) / 1e6, 3), ')')
