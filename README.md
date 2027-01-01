# Karvon: Ochiq yo‘l

Brauzerda ishlaydigan ochiq dunyo avto o‘yini. O‘zbekistondan ilhomlangan 8 kilometrlik xayoliy vodiyda yurasiz: Lojuvard eski shahri, zamonaviy Nurkent, Zumrad ko‘li, tog‘ dovoni, qum va qizil kanyon.

![Karvon: Lojuvard darvozasi oldidagi mashinalar](rasmlar/darvoza.jpg)

## Nimalar bor

- **4K tasvir.** Tuval doim 8,3 million nuqtada (16:9 oynada 3840×2160) chiqadi. Ichki o‘lcham videokarta tezligiga qarab moslashadi, orasini vaqt bo‘yicha yig‘ish va chekka bo‘yicha kattalashtirish to‘ldiradi. Sozlamalarda o‘chiriladi.
- **12 ta mashina.** Hammasi mashhur mashinalarning modellari. Har birining o‘z motori, ovozi, osmasi va saloni bor.
- **Tyuning.** Motor, uzatma, osma, shina, tormoz, vazn, qanot, bamper va disklar. Balonlarni ichkariga yoki tashqariga surish ham mumkin.
- **Salon ko‘rinishi.** Haydovchining qo‘llari rul bilan birga buriladi, asboblar paneli ishlaydi.
- **12 ta poyga**, drift, tezlik va sakrash zonalari, vodiyda yashiringan Humo qushlari.
- **Kun va tun, yomg‘ir, chang bo‘roni.** Foto rejim ham bor.
- **Beshta original trek** va fizik model asosida yaratilgan dvigatel ovozlari.

| | |
| --- | --- |
| ![Salon ko‘rinishi](rasmlar/salon.jpg) | ![Garajdagi tyuning](rasmlar/garaj.jpg) |
| ![Eski shahar](rasmlar/shahar.jpg) | ![Yomg‘irli tun](rasmlar/tun.jpg) |

![Zumrad ko‘li yo‘lida](rasmlar/kol.jpg)

## Ishga tushirish

Yig‘ish yoki o‘rnatish kerak emas, faqat oddiy veb-server yetarli.

```bash
git clone https://github.com/nematovnodir646-bot/karvon.git
```

```bash
cd karvon && python3 -m http.server 8000
```

Keyin brauzerda <http://localhost:8000> manzilini oching. Chrome, Edge yoki Safari’ning yangi versiyasi kerak (WebGL2).

`index.html` faylini ikki marta bosib ochish ishlamaydi, chunki brauzer o‘yin modullarini faqat server orqali yuklaydi. Internetsiz ochiladigan bitta fayl kerak bo‘lsa, uni [tools/README.md](tools/README.md) bo‘yicha yig‘sa bo‘ladi.

Natijalar brauzerning o‘zida saqlanadi.

## Boshqaruv

| Harakat | Klaviatura | Geympad |
| --- | --- | --- |
| Gaz | W, ↑ | RT |
| Tormoz, orqaga | S, ↓ | LT |
| Burilish | A, D | chap stik |
| Qo‘l tormozi | Bo‘shliq | A |
| Orqaga qaytarish | R | Y |
| Kamera | C | RB |
| Atrofga qarash | Sichqoncha | o‘ng stik |
| Poygaga kirish | E | X |
| Xarita | M | Back |
| Garaj | G | D-pad o‘ngga |
| Foto rejim | P | o‘ng stikni bosish |
| Chiroqlar | L | LB |
| Signal | H | chap stikni bosish |
| Yo‘lga qaytarish | T | D-pad tepaga |
| Keyingi musiqa | N | D-pad chapga |
| Ko‘rsatkichlarni yashirish | U | |
| Yurish rejimi | B | D-pad pastga |
| Pauza | Esc | Start |

Telefonda chap tomondagi doirani suring, pedallar o‘ngda.

## Papkalar

| Papka | Ichida |
| --- | --- |
| `game/` | O‘yinning o‘zi: kod (`js/`), ma’lumotlar (`data/`), teksturalar (`tex/`), musiqa (`music/`), three.js (`vendor/`) |
| `tools/` | O‘sha fayllarni yasagan skriptlar |
| `rasmlar/` | Shu sahifadagi rasmlar |

## Mualliflar va litsenziyalar

Mashina modellari, teksturalar va shriftlarning mualliflari hamda shartlari: [LITSENZIYALAR.md](LITSENZIYALAR.md). Ayrim modellar faqat notijoriy foydalanishga ruxsat bergan, shuning uchun o‘yinni shu holida sotib bo‘lmaydi.
