# Yig‘ish asboblari

O‘yinni o‘ynash uchun bu papka kerak emas: hamma tayyor fayllar `game/` ichida. Bu yerda o‘sha fayllarni yasagan skriptlar turadi. Ular repo ildizidan ishga tushiriladi, oraliq natijalar `ish/` papkasiga yoziladi (git uni kuzatmaydi).

Kerak bo‘ladigan narsalar: Python 3.11 yoki yangiroq, `numpy`, `scipy`, `numba`, `pillow`, `embreex`, `scikit-image`, `manifold3d`, `meshoptimizer`, `fast-simplification`, `mapbox_earcut` va Blender’ning `bpy` moduli. `.mjs` fayllar uchun Node.js.

| Papka yoki fayl | Nima qiladi |
| --- | --- |
| `world1.py`, `world2.py`, `world3.py`, `roadlib.py` | Vodiy relyefi, daryo, shaharlar, yo‘llar tarmog‘i va yo‘l grafi |
| `daraxt.py`, `barg.py`, `ormon.py` | Daraxt modellari, barg atlasi, o‘rmonlarning joylashuvi |
| `textures.py` | Poly Haven skanlarini o‘yin teksturasiga aylantirish |
| `cars.py`, `carlib.py`, `carparts.py`, `kuzov2.py` | O‘yindan olib tashlangan oltita mashinani yasagan skriptlar. `carlib.py` va `carparts.py` qismlaridan boshqa skriptlar ham foydalanadi |
| `mash/`, `mash8/`, `mash9/` | Tayyor 3D modelni o‘yin formatiga o‘tkazish: tasnif, yengillashtirish, salon, motor, osma, qadoqlash |
| `tyun/` | Tyuning qismlari: qanotlar, bamperlar, disklar |
| `qol/` | Haydovchi qo‘llari: qo‘lqop, yeng, rul burilganda qo‘l harakati |
| `ovoz/` | Dvigatel ovozlari (fizik model) |
| `synth.py`, `music.py` | Beshta trek: cholg‘ular ham, kuylar ham noldan sintez qilinadi |
| `pack.py` | Sonli ma’lumotni PNG ichiga qadoqlash va qayta ochish |
| `yagona/` | O‘yinning hammasini bitta HTML faylga yig‘ish |

Mashina modellarining asl fayllari bu yerda yo‘q, ular mualliflarining sahifalaridan olinadi: [LITSENZIYALAR.md](../LITSENZIYALAR.md).

## Bitta fayl qilib yig‘ish

Natija internetsiz ochiladigan bitta HTML fayl bo‘ladi. [esbuild](https://esbuild.github.io) kerak.

```bash
npm install esbuild
ESB=node_modules/.bin/esbuild node tools/yagona/yig.mjs game Karvon.html
```
