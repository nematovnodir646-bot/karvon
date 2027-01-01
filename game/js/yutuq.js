// Yutuqlar: hammasi saqlangan natijalardan hisoblanadi. [belgi kaliti, rasm, nomi, sharti, hozirgi qiymat (g, d) => son, kerakli son]
import { EV, ZONES } from './game.js'; import { MODEL } from './mspec.js';
const g1 = d => Object.values(d.ev).filter(v => v.p === 1).length, zn = (d, k) => ZONES.filter(z => z.k === k && d.zn[z.id]?.s >= 3).length, zs = k => ZONES.filter(z => z.k === k).length;
export const YUTUQ = [
  ['poyga1', 'bayroq', 'Birinchi qadam', 'Bitta poygani yakunlang', (g, d) => Object.values(d.ev).filter(v => v.s).length, 1],
  ['galaba1', 'yulduz', 'Birinchi g‘alaba', 'Bitta poygada birinchi bo‘ling', (g, d) => g1(d), 1],
  ['galaba6', 'yulduz', 'Chavandoz', 'Oltita turli poygada birinchi bo‘ling', (g, d) => g1(d), 6],
  ['galaba12', 'yulduz', 'Vodiy sultoni', 'Hamma poygada birinchi bo‘ling', (g, d) => g1(d), () => EV.length],
  ['usta', 'bayroq', 'Ustalar ustasi', 'Raqiblar «Usta» darajasida turganda g‘olib bo‘ling', (g, d) => d.st?.usta ?? 0, 1],
  ['ipak', 'sprint', 'Ipak yo‘li yo‘lchisi', '28 kilometrlik marafonni yakunlang', (g, d) => d.ev.ipak?.s ? 1 : 0, 1],
  ['tezlik', 'tezlik', 'Shamoldan tez', 'Hamma tezlik nuqtasida uch yulduz oling', (g, d) => zn(d, 'tezlik'), () => zs('tezlik')],
  ['drift', 'drift', 'Yonlab yuruvchi', 'Hamma drift hududida uch yulduz oling', (g, d) => zn(d, 'drift'), () => zs('drift')],
  ['sakrash', 'sakrash', 'Uchar gilam', 'Hamma tramplinda uch yulduz oling', (g, d) => zn(d, 'sakrash'), () => zs('sakrash')],
  ['zanjir', 'drift', 'Uzilmas zanjir', 'Bitta ko‘nikma zanjirida 10 000 ball yig‘ing', (g, d) => d.st?.zan ?? 0, 10000],
  ['uch300', 'tezlik', 'Uch yuz', 'Soatiga 300 kilometrga chiqing', (g, d) => d.st?.vt ?? 0, 300],
  ['qush10', 'humo', 'Humo izidan', '10 ta Humo qushini toping', (g, d) => d.hq.length, 10],
  ['qush', 'humo', 'Humo soyasida', 'Hamma Humo qushini toping', (g, d) => d.hq.length, g => g.hq.length],
  ['km100', 'sprint', 'Yuz chaqirim', '100 kilometr yo‘l bosing', (g, d) => d.km, 100],
  ['km1000', 'sprint', 'Karvonboshi', '1000 kilometr yo‘l bosing', (g, d) => d.km, 1000],
  ['tyuning', 'sozla', 'Usta qo‘li', 'Uchta mashinani tyuning qiling', (g, d) => Object.values(d.tn ?? {}).filter(t => t && Object.keys(t).length).length, 3]
];
export const holat = g => YUTUQ.map(([id, i, n, t, f, m]) => { const k = typeof m === 'function' ? m(g) : m, v = Math.min(k, +f(g, g.sv.d) || 0); return { id, i, n, t, v, k, ok: v >= k || !!g.sv.d.yt?.includes(id) }; });
// yangi ochilganlari. Eski saqlovda ro'yxat yo'q: oldin bajarilganlari xabarsiz belgilanadi
export function tekshir(g) { const d = g.sv.d, L = holat(g).filter(y => y.v >= y.k); if (!d.yt) { d.yt = L.map(y => y.id); return []; } const N = L.filter(y => !d.yt.includes(y.id)); for (const y of N) d.yt.push(y.id); return N; }
