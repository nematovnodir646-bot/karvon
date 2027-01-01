// Tyuning: qismlar ro'yxati, qismlar qo'yilgan mashinaning ko'rsatkichlari va o'lchangan natijalar (chizishsiz: Node'da ham ishlaydi)
// tn: { m motor, u uzatma, o osma, s shina, t tormoz, v vazn, q qanot, b bamper, d disk, p qism pardozi, n neon | h balandlik, k qattiqlik, r uzatma nisbati, a qanot burchagi, c g'ildirak og'ishi, i old balonlar o'rni, j orqa balonlar o'rni (-1..1 yoki 0..1) }
import { CARS, Car } from './phys.js'; import { surish, chiqib, IZ, ARK } from './mspec.js';
const cl = (v, a, b) => v < a ? a : v > b ? b : v, G = 9.81, PI = Math.PI;
const TURBO = new Set(['t4', 'd6']); // o'z mashinalarimizdan turbinalilari
export const turbo = c => c.x ? !!c.x.tb : TURBO.has(c.snd);
const gt3 = c => c.cls === 'GT3' || c.cls === 'R', /* R: faqat trek uchun yasalgan mashina */ oddiy = c => c.cls === 'D', f2 = c => c.cls === 'F2', poyga = c => gt3(c) || f2(c), ev = c => !!c.x?.ev; const NM = new Map(Object.entries(CARS).map(([k, c]) => [c, k])); // jadvaldagi yozuv -> mashina kaliti
// ---- bo'limlar: [kalit, nomi, qisqa izoh]. Mexanika va ko'rinish
export const BOLIM = [['z', 'To‘plam'], ['m', 'Motor'], ['u', 'Uzatma'], ['o', 'Osma'], ['s', 'Shina'], ['t', 'Tormoz'], ['v', 'Vazn'], ['q', 'Qanot'], ['b', 'Bamper'], ['d', 'Disk'], ['i', 'Balon o‘rni'], ['n', 'Neon']];
// Formula 2 ning qanoti va bamperi o'zgarmaydi: ochiq g'ildirakli mashina
export const bolimlar = c => BOLIM.filter(q => !(f2(c) && (q[0] === 'q' || q[0] === 'b')));
// balon o'rni: tayyor holatlar [old, orqa] (1 — eng tashqarida, -1 — eng ichkarida)
export const SURI = [[0, 0], [-1, -1], [.5, .5], [1, 1], [0, .7]], balon = tn => SURI.findIndex(q => q[0] === (tn?.i || 0) && q[1] === (tn?.j || 0)), balonMm = x => x ? (x > 0 ? '+' : '−') + Math.round(Math.abs(x) * IZ[x > 0 ? 1 : 0] * 1000) + ' mm' : 'zavod';
// disk nomlari va izohi: tartibi qismlar faylidagidek
export const DISK = [['Beshlik', 'besh keng spitsa'], ['Oltilik', 'olti ayri spitsa'], ['O‘nlik', 'o‘n ingichka spitsa'], ['To‘r', 'sim to‘r, sayqallangan lab'], ['Turbo', 'parrak kabi egilgan'], ['Chuqur lab', 'keng xrom labli'], ['Girih', 'girih naqshi'], ['Suzani', 'suzani guli']];
// neon ranglari: [nom, rang (chiziqli)]
export const NEON = [['O‘chiq', [0, 0, 0]], ['Firuza', [.02, .85, .80]], ['Ko‘k', [.03, .16, 1]], ['Binafsha', [.38, .06, 1]], ['Pushti', [1, .05, .42]], ['Qizil', [1, .03, .02]], ['Za’faron', [1, .42, .02]], ['Yashil', [.10, 1, .08]], ['Oq', [.85, .90, 1]]];
// qanot va bamper pardozi
export const PARDOZ = ['Karbon', 'Kuzov rangi', 'Urg‘u rangi', 'Qora'];
// har bo'limdagi tanlovlar: [qiymat, nom, izoh]
export function tanlov(b, c) {
  const tb = turbo(c), g3 = poyga(c), d = oddiy(c), F = f2(c); switch (b) {
    case 'z': return TOPLAM.map((t, i) => [i, t.n, t.d]).filter(q => !(F && q[0] === 4));
    case 'm': return ev(c) ? [[0, 'Zavod', 'zavoddan chiqqan holati'], [1, 'Ko‘cha', 'yangi dastur, invertor kuchliroq'], [2, 'Sport', 'katta sovitkich, batareya ko‘proq tok beradi'], [3, 'Poyga', 'poyga motorlari va kuchli batareya']] : [[0, 'Zavod', 'zavoddan chiqqan holati'],
      [1, 'Ko‘cha', tb ? 'yangi dastur, turbina bosimi biroz yuqori' : 'yangi dastur, ochiq havo filtri'],
      [2, 'Sport', d ? 'kichik turbina va sovitkich' : tb ? 'katta sovitkich, sport chiqarish quvuri' : g3 ? 'havo cheklagichi olingan' : 'sport raspredval va chiqarish quvuri'],
      [3, 'Poyga', d ? 'katta turbina, mustahkam porshenlar' : tb ? 'katta turbina, poyga chiqarish quvuri' : 'yengil porshenlar, har silindrga alohida drossel']];
    case 'u': return ev(c) ? [[0, 'Zavod', 'bir pog‘onali reduktor'], [1, 'Sport', 'nisbati sozlanadigan reduktor']] : [[0, 'Zavod', 'zavod qutisi'], [1, 'Ko‘cha', 'tezroq almashadi'], [2, 'Sport', 'yaqin nisbatli tishli g‘ildiraklar'], [3, 'Poyga', 'bir zumda almashadigan poyga qutisi']];
    case 'o': { const q = hsMax(c), mm = v => Math.round(v * q); return [[0, 'Zavod', 'zavod osmasi'], [1, 'Sport', `kuzov ${mm(20)} mm past, tarangroq`], [2, 'Poyga', `kuzov ${mm(35)} mm past, juda qattiq`], [3, 'Drift', 'rul ko‘proq buriladi, orqasi yumshoq'], [4, 'Ralli', 'kuzov 40 mm baland, yo‘li uzun']].filter(q => !(F && q[0] === 4)); }
    case 's': return [[0, 'Zavod', g3 ? 'poyga sliki' : 'zavod shinasi'], ...g3 ? [] : [[1, 'Sport', 'quruq va ho‘l yo‘lda yaxshi'], [2, 'Yarim slik', 'quruqda kuchli, ho‘lda sirpanadi']], [3, g3 ? 'Yumshoq slik' : 'Slik', 'quruqda eng kuchli, ho‘lda xavfli'], [4, 'Yomg‘ir', 'ho‘l yo‘l uchun chuqur ariqchali'], [5, 'Ralli', 'tuproq, shag‘al va qum uchun'], [6, 'Drift', 'orqa g‘ildirak osonroq sirpanadi']].filter(q => !(F && q[0] === 5));
    case 't': return [[0, 'Zavod', 'zavod tormozi'], [1, 'Ko‘cha', 'yaxshiroq kolodka va suyuqlik'], [2, 'Sport', 'katta disk, to‘rt porshenli support'], [3, 'Poyga', 'karbon-keramika, qizib ketmaydi']];
    case 'v': return g3 ? [[0, 'Zavod', 'zavod vazni'], [1, 'Ko‘cha', 'ortiqcha yuk olingan'], [2, 'Sport', 'titan boltlar, yengil quvurlar'], [3, 'Poyga', 'yupqa karbon qismlar']] : [[0, 'Zavod', 'zavod vazni'], [1, 'Ko‘cha', 'ortiqcha jihozlar olingan'], [2, 'Sport', 'karbon kapot, yengil o‘rindiq'], [3, 'Poyga', 'salon bo‘shatilgan, karbon kuzov qismlari']];
    case 'q': return [[0, 'Zavod', 'zavoddagi holati'], [1, 'Lab', 'chetidagi past lab'], [2, 'Sport', 'ikki ustunli karbon qanot'], [3, 'GT', 'baland poyga qanoti, bosish kuchi katta']];
    case 'b': return [[0, 'Zavod', 'zavod bamperlari'], [1, 'Sport', 'old lab, yon etak, kichik diffuzor'], [2, 'Poyga', 'splitter, qanotchalar, katta diffuzor'], [3, 'Keng kuzov', 'poyga to‘plami, keng arka, g‘ildirak izi 72 mm keng']];
    case 'd': return [[0, 'Zavod', 'zavod disklari'], ...DISK.map((q, i) => [i + 1, ...q])];
    case 'i': return [[0, 'Zavod', 'zavoddagi o‘rni'], [1, 'Ichkarida', 'hammasi 40 mm ichkariga kirgan'], [2, 'Tashqarida', 'hammasi 30 mm tashqariga chiqqan'], [3, 'Eng keng', 'hammasi 60 mm tashqariga chiqqan'], [4, 'Orqasi keng', 'orqadagilar 42 mm tashqariga chiqqan']];
    case 'n': return NEON.map((q, i) => [i, q[0], '']);
  } return []; }
// tayyor to'plamlar: bir bosishda butun mashina
export const TOPLAM = [
  { n: 'Zavod', d: 'hamma qism zavodniki', tn: {} },
  { n: 'Ko‘cha', d: 'har kuni uchun: chiroyli va tezroq', tn: { m: 1, u: 1, o: 1, s: 1, t: 1, v: 1, q: 1, b: 1 } },
  { n: 'Trek', d: 'eng tez davra vaqti uchun', tn: { m: 3, u: 3, o: 2, s: 3, t: 3, v: 3, q: 3, b: 2 } },
  { n: 'Drift', d: 'yonlama sirpanish uchun', tn: { m: 2, u: 2, o: 3, s: 6, t: 2, v: 2, q: 2, b: 3, c: .7 } },
  { n: 'Ralli', d: 'tuproq, shag‘al va qum uchun', tn: { m: 2, u: 2, o: 4, s: 5, t: 2, v: 2, q: 1, b: 1 } }];
// i-to'plam shu mashinaga: poyga mashinasida ko'cha shinasi yo'q; disk, neon, pardoz va balon o'rni saqlanadi
export const yigma = (i, c, tn) => { if (!i) return {}; const o = { ...TOPLAM[i].tn }; if (poyga(c) && o.s < 3) o.s = 0; if (f2(c)) { delete o.q; delete o.b; } if (ev(c) && o.u) o.u = 1; for (const k of ['d', 'n', 'p', 'i', 'j']) if (tn?.[k]) o[k] = tn[k]; return tozala(o); };
// hozirgi holat qaysi to'plamga teng (-1: o'zi yig'gan)
export const qaysi = (c, tn) => { const f = o => JSON.stringify(Object.keys(o).filter(k => o[k] && !'dnpij'.includes(k)).sort().map(k => [k, o[k]])), a = f(tn ?? {}); return TOPLAM.findIndex((t, i) => f(yigma(i, c)) === a && (i || bosh(tn))); };
// saqlangan yozuvni tekshirish: noma'lum yoki noto'g'ri qiymat tushib qolmasin; ishlatilmaydigan sozlagichlar olib tashlanadi
const CH = { m: 3, u: 3, o: 4, s: 6, t: 3, v: 3, q: 3, b: 3, d: 8, p: 3, n: 8 };
export function tozala(tn) { const o = {}; if (!tn || typeof tn !== 'object') return o; for (const k in CH) { const x = Math.round(+tn[k]); if (x > 0 && x <= CH[k]) o[k] = x; } for (const [k, a, b] of [['h', -1, 1], ['k', -1, 1], ['r', -1, 1], ['a', 0, 1], ['c', 0, 1], ['i', -1, 1], ['j', -1, 1]]) { const x = Math.round(+tn[k] * 100) / 100; if (x) o[k] = cl(x, a, b); } if (!o.o) { delete o.h; delete o.k; delete o.c; } if (!o.u) delete o.r; if (!(o.q > 1)) delete o.a; if (!o.q && !o.b) delete o.p; return o; }
// ---- hisob
const M_NA = [0, .07, .14, .24], M_TB = [0, .10, .19, .32], M_D = [0, .15, .42, .88], M_G3 = [0, .06, .14, .20], RD = [0, 100, 250, 400];
const SH = [1, .72, .52, .36], VZ = [0, .04, .08, .13], TZ = [1, 1.10, 1.22, 1.35];
// g: quruq asfaltda, w: ho'l yo'lda yo'qotish ulushi, tp: tuproq, shag'al va qumda, off: yumshoq yo'lga moslik, r: orqa o'q ulushi
const SHINA = { 1: { g: .06, w: .20, tp: .97 }, 2: { g: .12, w: .33, tp: .86 }, 3: { g: .18, w: .43, off: -.5, tp: .74 }, 4: { g: -.05, w: .07, tp: 1.03 }, 5: { g: -.07, w: .15, off: .65, tp: 1.25 }, 6: { g: -.02, w: .26, r: .87, tp: .95 } };
export const bosh = tn => { if (!tn) return true; for (const k in tn) if (tn[k] && k !== 'p') return false; return true; };
// sozlagichlar qaysi qism bilan ishlaydi
export const SOZ = { u: [['r', 'Uzatma nisbati', 'tezlanish', 'eng katta tezlik', -1, 1]], o: [['h', 'Kuzov balandligi', 'pastroq', 'balandroq', -1, 1], ['k', 'Qattiqlik', 'yumshoq', 'qattiq', -1, 1], ['c', 'G‘ildirak og‘ishi', 'tik', 'og‘ma', 0, 1]], q: [['a', 'Qanot burchagi', 'tezlik', 'bosish kuchi', 0, 1]], i: [['i', 'Old balonlar', 'ichkariroq', 'tashqariroq', -1, 1, balonMm], ['j', 'Orqa balonlar', 'ichkariroq', 'tashqariroq', -1, 1, balonMm]] };
export const sozBor = (b, tn) => b === 'u' ? tn?.u > 0 : b === 'o' ? tn?.o > 0 : b === 'q' ? tn?.q > 1 : b === 'i';
export function tuned(c0, tn, geo) { // zavod ko'rsatkichlaridan yangi nusxa
  if (bosh(tn)) return c0; const X0 = c0.x, c = { ...c0 }, X = X0 ? c.x = { ...X0, md: X0.md.map(m => ({ ...m, z: m.z.slice() })), ml: X0.ml.slice(), ae: X0.ae.slice(), bk: X0.bk.slice(), ala: X0.ala && X0.ala.slice(), qan: X0.qan && { ...X0.qan, w: X0.qan.w.slice(), b: X0.qan.b.slice(), t: X0.qan.t.slice() }, tb: X0.tb && X0.tb.slice(), dif: X0.dif.slice() } : null, tb = turbo(c0), g3 = poyga(c0), D = oddiy(c0), nm = NM.get(c0), iz = surish(tn), ch = chiqib(tn), i = k => tn[k] | 0, f = k => tn[k] || 0;
  // motor: atmosfera motorida kuch yuqori aylanishda, turbinalida o'rtada ko'proq ortadi
  let pr = 1; const m = i('m'); if (m) { const g = (D ? M_D : g3 ? M_G3 : tb ? M_TB : M_NA)[m] * (c0.tq.some(q => q[1] > 1200) ? .8 : 1), dr = D || c0.snd === 'd6' ? RD[m] * .5 : g3 ? RD[m] * .5 : RD[m], tt = tb || D && m > 1; c.red = c0.red + dr; c.tq = c0.tq.map(([n, t]) => { const x = n / c0.red, k = tt ? 1 + g * (.55 + .50 * Math.exp(-(((x - .62) / .34) ** 2))) : 1 + g * (.45 + .60 * Math.pow(Math.min(x, 1), 1.6)); return [n + dr * cl((x - .75) / .25, 0, 1.1), t * k]; }); const P = c => Math.max(...c.tq.map(q => q[0] * q[1])); pr = P(c) / P(c0); if (X) { if (X.tb) { const k = [1, .92, .86, .95][m]; X.tb[0] *= k; X.tb[1] *= k; } else if (D && m > 1) X.tb = [.36, .12, Math.max(...c0.tq.map(q => q[1])) / X.vl, 2200 + 300 * m]; /* oddiy mashinaga turbina qo'yildi: bosim kechikib yig'iladi */ X.j *= [1, 1, .85, .7][m]; for (const d of X.md) { d.th *= [1, 1.1, 1.25, 1.4][m]; if (d.lim) { if (m > 1 && c0.vt * 1.002 >= d.lim) d.lim = 0; else d.lim *= 1 + .02 * m; } } if (X.em) { X.em = X.em.slice(); X.em[0] *= 1 + .06 * m; X.em[1] *= 1 + .08 * m; } } else { const q = Math.cbrt(pr) * c.red / c0.red; c.vt = c0.vt * Math.cbrt(pr) ** .96; c.v1 = c0.v1 * Math.pow(pr, .18); void q; } }
  // uzatmalar qutisi: almashish vaqti va umumiy nisbat
  const u = i('u'); if (u) { c.sh = c0.sh * SH[u]; const k = Math.pow(1.17, -f('r')); if (X) { X.fd = X0.fd * k; for (const d of X.md) { d.sh *= SH[u]; if (d.dct) d.dct += (1 - d.dct) * [0, .25, .5, .75][u]; } } else { c.vt /= k; c.v1 /= k; } }
  // vazn: poyga mashinasi allaqachon yengil
  const v = i('v'); if (v) { c.m = c0.m * (1 - VZ[v] * (g3 ? .35 : c0.cls === 'S' ? .75 : 1)); c.h = c0.h - .006 * v; }
  // osma: balandlik, prujina, stabilizator, yo'l
  const o = i('o'); if (o) { const q = hsMax(c0), e = Math.pow(1.16, f('k')); const S = [null, [.020, 1.14, 1.30, .88], [.035, 1.30, 1.55, .74], [.025, 1.10, 1.15, .85], [-.040, .94, .90, 1.38]][o]; c.hs = cl(S[0] * (o === 4 ? 1 : q) - f('h') * .025 * (f('h') > 0 ? 1 : q), -.075, Math.min(.060 * q, ...ch.map((p, a) => p > .008 ? Math.max(.006, (ARK[nm]?.[a] ?? 1) - .004) : 1))); /* balon chiqib tursa, kuzov faqat arka labi shinaga tekkuncha pasayadi */ c.fr = c0.fr * S[1] * e; if (c0.fr2) c.fr2 = c0.fr2 * S[1] * e * (o === 3 ? .92 : 1); c.arb = [c0.arb[0] * S[2] * e, c0.arb[1] * S[2] * e * (o === 3 ? 1.25 : 1)]; c.tr = Math.max(.055, c0.tr * S[3] - Math.max(0, c.hs - S[0]) * .5); c.z = [Math.min(.8, c0.z[0] + .05), Math.min(.9, c0.z[1] + .06)]; if (o === 3) c.st = Math.min(48, c0.st + 9); if (o === 4) { c.off = Math.min(1, c0.off + .15); c.rc = c0.rc; } if (X) for (const d of X.md) { if (d.rh) d.rh *= c.hs > 0 ? .4 : 1; } const k = f('c'); if (k) { c.og = .075 * k; c.ky = 1 + .05 * k * (1 - k); c.mb = 1 - .025 * k; if (X) { X.ml[0] *= 1 - .025 * k; X.ml[1] *= 1 - .025 * k; } } }
  // shina: kuchli mashinada qo'shimcha kamroq seziladi
  const s = SHINA[i('s')]; if (s) { const hr = cl((1.62 - c0.mu) / .62, .22, 1); c.mu = c0.mu * (1 + s.g * (s.g > 0 ? hr : 1)); c.wet = s.w; c.tp = s.tp; if (s.off) c.off = s.off > 0 ? Math.max(c0.off, Math.min(1, c0.off + s.off)) : c0.off * (1 + s.off); if (s.r) c.mr = s.r; }
  // tormoz
  const t = i('t'); if (t) { c.br = c0.br * TZ[t]; c.mb = (c.mb ?? 1) * (1 + .035 * t); if (X) { X.ml[1] *= 1 + .03 * t; X.bk[0] *= 1 + .2 * t; X.bk[1] *= 1 + .2 * t; } }
  // qanot va bamper: bosish kuchi va havo qarshiligi (old, orqa, qarshilik)
  const a = f('a'), q = i('q'), b = i('b'); let F = 0, R = 0, d = 0; if (q === 1) { R += .06; d += .006; } else if (q === 2) { R += .14 + .10 * a; d += .018 + .022 * a; } else if (q === 3) { R += .34 + .30 * a; d += .045 + .065 * a; }
  if (b === 1) { F += .05; R += .03; d += .004; } else if (b >= 2) { F += .16; R += .12; d += .014; } if (b === 3) { c.m += 14; d += .022; }
  // balon o'rni: keng izda kuzov kamroq og'adi va yo'lni yaxshiroq ushlaydi, ichkarida aksincha; chiqib turgan shina havoga qarshilik qiladi
  if (iz[0] || iz[1]) { c.iz = iz; const a = 1 + .42 * iz[0], b = 1 + .42 * iz[1]; c.mu *= a; if (a !== b) c.mr = (c.mr ?? 1) * b / a; d += (ch[0] + ch[1]) * .13; if (iz[0] < 0) { c.st += iz[0] * 60; d += iz[0] * .04; } if (iz[1] < 0) d += iz[1] * .04; }
  if (q > 1 && X) { const w = QN[nm] ?? [0, 0]; X.ae[1] -= w[0]; c.cda -= w[1]; if (X.ala) { X.ala = null; } X.qy = null; if (X.qan) { X.qan = null; } for (const e of X.md) { delete e.w; delete e.cd; delete e.op; } } /* o'z qanoti olinadi */
  if (F || R || d) { c.cda += d; if (X) { X.ae[0] += F; X.ae[1] += R; if (X.ala) { X.ala[0] += d; X.ala[1] += d; X.ala[2] += F; X.ala[3] += R; } for (const e of X.md) if (e.cd) e.cd += d; if (X.qan) for (const k of ['w', 'b', 't']) { X.qan[k][0] += d; X.qan[k][1] += F; X.qan[k][2] += R; } } else c.cl += F + R; }
  if (X && geo) c.vt = c0.vt * cl(tepa(c, geo) / (TEP[nm] ??= tepa(c0, geo)), .8, 1.3); /* uzatmalari berilgan mashinada eng katta tezlik kuch, nisbat va qarshilikdan chiqadi */ c.tn = tn; c.pr = pr; return c; }
const TEP = {};
// kuzovni qancha pasaytirsa bo'ladi: yer bilan oralig'i kam mashinalarda kamroq
const HSM = { m3: .2, amg: .25, f2: .25, ghost: .7, mie: .8, brabus: .8, cla: .7, huayra: .3, rennsport: .35 }; export const hsMax = c => HSM[NM.get(c)] ?? (gt3(c) ? .45 : c.cls === 'S' ? .72 : 1);
// zavod qanotining hissasi: [orqa bosish kuchi, qarshilik]
const QN = { r8: [.62, .12], m3: [.66, .13], agera: [.52, .10], svj: [.26, .05], chiron: [.02, .0], mistral: [.02, .0], laf: [.30, .06], genesis: [.64, .12], amg: [.64, .12], brabus: [.03, .02], u9: [.26, .09], rennsport: [.66, .13], huayra: [.45, .10] };
// ---- o'lchash: tekis asfaltda haqiqiy fizika bilan
const TEKIS = { wet: 0, R: [], rf: [], rj: [], ground: (x, z, y, g) => { g.h = 0; g.slab = 1; g.r = -1; g.e = 99; g.nx = 0; g.ny = 1; g.nz = 0; return g; }, road: (x, z, y, g) => { g.r = -1; g.e = 99; return g; }, surfAt: () => 'asfalt' }, DT = 1 / 120;
export function kuch(c) { let hp = 0, nm = 0; const t = c.tq; for (let i = 0; i < t.length; i++) nm = Math.max(nm, t[i][1]); for (let n = t[0][0]; n <= Math.min(c.red, t[t.length - 1][0]); n += 25) { let i = 0; while (i < t.length - 2 && t[i + 1][0] < n) i++; const a = t[i], b = t[i + 1], q = a[1] + (b[1] - a[1]) * (n - a[0]) / (b[0] - a[0]); hp = Math.max(hp, q * n * PI / 30 / 735.5); } return [Math.round(hp + (c.x?.em ? c.x.em[1] / 735.5 : 0)), Math.round(nm)]; }
export function tezlan(c, name, geo, md = 1, vmax = 27.78) { const e = new Car(TEKIS, name, geo, c); if (c.x) { e.md = Math.min(md, c.x.md.length - 1); e.nol(); } e.place(0, 0, 0); e.lock = 1; for (let i = 0; i < 40; i++) e.step(DT); e.lock = 0; if (c.x) { e.in.thr = 1; e.in.brk = 1; for (let i = 0; i < 130; i++) e.step(DT); e.in.brk = 0; } e.in.thr = 1; let t = 0, k = 0, s = 0; while (t < 30 && k < 5) { e.step(DT); t += DT; while (k < 5 && e.speed >= vmax * (.96 + k * .02)) s += t / (.96 + k++ * .02); } return k < 5 ? t : s / 5; }
// tezlik v da g'ildirakdagi eng katta tortish kuchi, N (uzatmalar bo'yicha)
function tortish(c, geo, md) { const X = c.x, r = geo.tyre[1][0], w1 = c.red * PI / 30, GR = [], D = X?.md[Math.min(md, X.md.length - 1)]; if (X) { const kr = r / X.rr; for (const g of X.gr) GR.push(g * X.fd * kr); } else { const a = w1 / (c.v1 / r), b = w1 / (c.vt / r); for (let i = 0; i < c.n; i++) GR.push(a * Math.pow(b / a, Math.pow(i / (c.n - 1), .92))); } const eta = X ? X.eta : .92, t = c.tq, T = n => { if (n <= t[0][0]) return t[0][1]; for (let i = 1; i < t.length; i++) if (n < t[i][0]) { const a = t[i - 1], b = t[i]; return a[1] + (b[1] - a[1]) * (n - a[0]) / (b[0] - a[0]); } return 0; };
  return v => { let F = 0; if (!(D?.lim && v > D.lim + .3)) for (const g of GR) { const n = v / r * g * 30 / PI; if (n > c.red) continue; F = Math.max(F, T(Math.max(n, c.idle * 1.6)) * g * eta / r); } if (X?.em) F += Math.min(X.em[0], X.em[1] / Math.max(v / geo.tyre[0][0], 1)) * (D?.em ?? 1) / geo.tyre[0][0] * cl((X.em[2] - v) / (X.em[2] * .1), 0, 1); return F; }; }
const aero = (c, v, D) => { const X = c.x; let d = c.cda, F = 0, R = c.cl, t = 0; if (X) { F = X.ae[0]; R = X.ae[1]; if (X.ala) { t = X.ala[0]; } if (X.qan) { d = X.qan.w[0]; F = X.qan.w[1]; R = X.qan.w[2]; if (D?.w === -1) { d = X.qan.t[0]; } } } const q = .6 * v * v; return [q * d, q * (F + R), q * (D?.cd ?? (t || d))]; }; // [qarshilik, bosish, to'g'ridagi qarshilik]
export function tepa(c, geo, md = 1) { const X = c.x, D = X?.md[Math.min(md, X.md.length - 1)], F = tortish(c, geo, md); let v = 20; for (; v < 160; v += .1) { const a = aero(c, v, D); if (F(v) < a[2] + .013 * (c.m * G + a[1]) * (X ? 1 + v * v / 9500 : 1)) break; } return v; }
// yonlama tutqichlik, g: doira bo'ylab yurganda (tezlikda bosish kuchi bilan)
export const yonlama = (c, v) => { const a = aero(c, v, null); return c.mu * (c.ky ?? 1) * ((c.mr ?? 1) * .5 + .5) * .97 * (1 + a[1] / (c.m * G)); };
// namunaviy trassa: burilish radiuslari va to'g'ri yo'llar. Davra vaqti, s — raqiblarni tenglash va reyting uchun
const TR = [[500, 0], [70, 45], [160, 0], [90, 80], [260, 0], [120, 160], [120, 0], [60, 32], [420, 0], [150, 260], [200, 0], [80, 60], [800, 0], [110, 110], [140, 0], [90, 380], [330, 0], [55, 26]];
export function davra(c, geo, md = 1) { const X = c.x, D = X?.md[Math.min(md, X.md.length - 1)], F = tortish(c, geo, md), h = 5, mu = c.mu * ((c.mr ?? 1) * .5 + .5), V = []; for (const [L, R] of TR) for (let s = 0; s < L; s += h) { let v = 130; if (R) { v = Math.sqrt(mu * (c.ky ?? 1) * .95 * G * R); for (let k = 0; k < 6; k++) { const a = aero(c, v, null); v = Math.sqrt(Math.min(mu * (c.ky ?? 1) * .95 * (G + a[1] / c.m) * R, 16900)); } } V.push(v); } const n = V.length, U = V.slice(); /* oldinga: tezlanish */
  const x0 = c.drv > 0 && c.drv < 1 || X?.em ? 1 : c.drv === 1 ? c.wf - .06 : 1 - c.wf + .10; for (let r = 0; r < 2; r++) for (let i = 0; i < n; i++) { const p = U[(i - 1 + n) % n], a = aero(c, p, D), R = U[i] < 129, lat = R ? Math.min(1, p * p / Math.max(V[i] * V[i], 1)) : 0, tr = mu * (X?.ml[0] ?? 1) * (c.m * G * x0 + a[1] * .6) * Math.sqrt(Math.max(0, 1 - lat * lat)), ac = (Math.min(F(p), tr) - a[2] - .013 * c.m * G) / c.m; U[i] = Math.min(U[i], Math.sqrt(Math.max(9, p * p + 2 * ac * h))); }
  const bg = mu * (X?.ml[1] ?? c.mb ?? 1); for (let r = 0; r < 2; r++) for (let i = n - 1; i >= 0; i--) { const q = U[(i + 1) % n], a = aero(c, q, null), dc = Math.min(bg * (G + a[1] / c.m), c.br * G * 1.05 + a[0] / c.m) * .92 + a[0] / c.m; U[i] = Math.min(U[i], Math.sqrt(q * q + 2 * dc * h)); }
  let t = 0; for (let i = 0; i < n; i++) t += 2 * h / (U[i] + U[(i + 1) % n]); const sh = X ? D.sh * (1 - D.dct) : c.sh; return t + sh * 14; }
const HOT = new Map(); // natijalar xotirasi
export function korsat(name, tn, geo, md = 1) { const c0 = CARS[name], k = name + md + JSON.stringify(tn ?? 0); let q = HOT.get(k); if (q) return q; const c = tuned(c0, tn, geo), [hp, nm] = kuch(c), t = davra(c, geo, md); q = { hp, nm, kg: Math.round(c.m), t100: tezlan(c, name, geo, md), vt: tepa(c, geo, md) * 3.6, g: yonlama(c, 22), gh: yonlama(c, 22) * (1 - (c.wet ?? .24)), gt: yonlama(c, 22) * (.72 + .21 * c.off) * (c.tp ?? 1), t, r: Math.round(1e5 / t * .5) }; if (HOT.size > 400) HOT.clear(); HOT.set(k, q); return q; }
// zavod holatiga nisbatan davra qancha tez (1 — bir xil): raqiblar shunga moslanadi
export const nisbat = (name, tn, geo) => bosh(tn) ? 1 : davra(CARS[name], geo) / davra(tuned(CARS[name], tn, geo), geo);
// ko'rsatkich ustunlari (0..11): zavod bahosi + tyuning hissasi
export function bahosi(name, tn, geo) { const c0 = CARS[name], s = c0.stat; if (bosh(tn)) return s; const c = tuned(c0, tn, geo), a = kuch(c0)[0] / c0.m, b = kuch(c)[0] / c.m; return [cl(s[0] + 2.2 * Math.log(b / a) + (12 - s[0]) * .10 * Math.log(b / a), 0, 11.4), cl(s[1] + 9 * Math.log(yonlama(c, 35) / yonlama(c0, 35)), 0, 11.4), cl(s[2] + 9 * Math.log((c.mu * (c.x ? c.x.ml[1] : c.mb ?? 1)) / (c0.mu * (c0.x ? c0.x.ml[1] : 1))), 0, 11.4), cl(s[3] + (c.off - c0.off) * 6 - (c.hs ?? 0) * 22, 0, 11.4)]; }
