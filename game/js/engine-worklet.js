// Motor sintezi: silindr zarbasi (tez portlash + sekin siljish) -> chiqaruv quvuri (to'lqin yo'li) -> glushitel rezonansi -> to'yinish
const cl = (v, a, b) => v < a ? a : v > b ? b : v;
// o: silindrlar navbati (0..1 davr), b: quvur (chap/o'ng), L, M: quvur va glushitel uzunligi (m), F: rezonanslar [Hz, Q, kuch], g: to'yinish,
// n: shovqin, tb: turbina, wh: uzatma ovozi, pp: otilish, dz: dizel taqillashi, w: zarba eni (ms), v: umumiy balandlik
const TYPES = {
  v10: { o: [0, .1, .2, .3, .4, .5, .6, .7, .8, .9], b: [0, 1, 0, 1, 0, 1, 0, 1, 0, 1], L: .92, M: 1.35, F: [[330, 2.2, .9], [820, 3, 1.0], [1750, 3.4, .8], [3300, 3, .4]], g: 2.0, n: .30, tb: 0, wh: .10, pp: .9, dz: 0, w: .95, v: 1 },
  v8: { o: [0, .125, .25, .375, .5, .625, .75, .875], b: [0, 1, 0, 0, 1, 0, 1, 1], L: 1.45, M: 2.2, F: [[105, 1.6, 1.1], [250, 2.2, 1.0], [600, 2.6, .75], [1500, 2.4, .42]], g: 2.4, n: .24, tb: 0, wh: .05, pp: 1, dz: 0, w: 1.5, v: 1 },
  d6: { o: [0, 1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6], b: [0, 0, 0, 0, 0, 0], L: 1.9, M: 2.6, F: [[95, 1.5, .8], [210, 2, .8], [520, 2.4, .8], [1250, 2, .55]], g: 1.7, n: .30, tb: .55, wh: .04, pp: .1, dz: 1, w: 1.7, v: 1 },
  t4: { o: [0, .25, .5, .75], b: [0, 0, 0, 0], L: 1.15, M: 1.5, F: [[165, 1.8, .7], [430, 2.6, 1.0], [980, 3, .95], [2300, 2.6, .55]], g: 2.6, n: .36, tb: 1, wh: .26, pp: 1.5, dz: 0, w: 1.15, v: 1 },
  s55: { o: [0, 1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6], b: [0, 1, 0, 1, 0, 1], L: 1.35, M: 1.9, F: [[150, 1.7, .8], [430, 2.4, 1.0], [1150, 2.6, .9], [2700, 2.4, .5]], g: 2.3, n: .30, tb: .8, wh: .10, pp: 1, dz: 0, w: 1.2, v: 1 },
  v12: { o: [0, 1 / 12, 2 / 12, 3 / 12, 4 / 12, 5 / 12, 6 / 12, 7 / 12, 8 / 12, 9 / 12, 10 / 12, 11 / 12], b: [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1], L: .9, M: 1.3, F: [[360, 2.2, .9], [900, 3, 1.0], [2200, 3.2, .9], [3600, 3, .5]], g: 2.1, n: .26, tb: 0, wh: .16, pp: 1.2, dz: 0, w: .85, v: 1 },
  w16: { o: [0, 1 / 16, 2 / 16, 3 / 16, 4 / 16, 5 / 16, 6 / 16, 7 / 16, 8 / 16, 9 / 16, 10 / 16, 11 / 16, 12 / 16, 13 / 16, 14 / 16, 15 / 16], b: [0, 1, 1, 0, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1], L: 1.5, M: 2.1, F: [[95, 1.6, 1.1], [300, 2.2, .9], [900, 2.4, .7], [1900, 2.2, .4]], g: 2.2, n: .40, tb: 1, wh: .08, pp: .3, dz: 0, w: 1.3, v: 1 },
  t48: { o: [0, .125, .25, .375, .5, .625, .75, .875], b: [0, 1, 0, 1, 0, 1, 0, 1], L: 1.05, M: 1.5, F: [[210, 2, .8], [700, 2.8, 1.0], [1700, 3, .9], [3300, 2.6, .5]], g: 2.3, n: .28, tb: .9, wh: .12, pp: 1.1, dz: 0, w: 1.0, v: 1 },
  v10r: { o: [0, .125, .2, .325, .4, .525, .6, .725, .8, .925], b: [0, 1, 0, 1, 0, 1, 0, 1, 0, 1], L: .85, M: .9, F: [[260, 2.0, .9], [780, 2.8, 1.0], [1900, 3.2, .9], [3500, 3, .5]], g: 2.3, n: .28, tb: 0, wh: .34, pp: 1.4, dz: 0, w: .95, v: 1 },
  p65: { o: [0, .125, .25, .375, .5, .625, .75, .875], b: [0, 1, 0, 1, 1, 0, 1, 0], L: 1.3, M: 1.7, F: [[150, 1.7, 1.0], [420, 2.4, 1.0], [1100, 2.8, .9], [2800, 2.8, .5]], g: 2.4, n: .28, tb: 0, wh: .34, pp: 1.4, dz: 0, w: 1.1, v: 1 },
  kv8: { o: [0, .125, .25, .375, .5, .625, .75, .875], b: [0, 0, 1, 0, 1, 1, 0, 1], L: 1.0, M: 1.3, F: [[130, 1.7, 1.1], [380, 2.3, 1.0], [1000, 2.6, .8], [2300, 2.4, .45]], g: 2.4, n: .30, tb: 1, wh: .08, pp: 1.1, dz: 0, w: 1.2, v: 1 },
  i4: { o: [0, .25, .5, .75], b: [0, 0, 0, 0], L: 1.5, M: 2.0, F: [[140, 1.6, .7], [330, 2, .8], [760, 2.2, .7], [1700, 2, .34]], g: 1.3, n: .22, tb: 0, wh: .03, pp: 0, dz: 0, w: 1.6, v: 1 }
};
TYPES.v12h = { ...TYPES.v12, L: .95, M: 1.2, pp: 1.1 }; TYPES.v6t = { ...TYPES.s55, L: 1.1, M: 1.3, g: 2.4, tb: .9, wh: .30, pp: 1.4 }; TYPES.m159 = { ...TYPES.v8, L: 1.1, M: 1.2, g: 2.6, wh: .34, pp: 1.5 }; TYPES.v8b = { ...TYPES.v8, L: 1.3, M: 1.9, tb: .8, pp: 1.1 };
TYPES.v12r = { ...TYPES.v12, L: 1.8, M: 2.8, F: [[80, 1.5, 1.0], [190, 2, .7], [460, 2.2, .35], [1100, 2, .12]], g: 1.1, n: .16, tb: .2, wh: .01, pp: 0, w: 1.7, v: .55 }; TYPES.f2 = { ...TYPES.s55, o: [0, .132, .333, .465, .667, .799], b: [0, 0, 0, 0, 0, 0], L: .85, M: 1.0, g: 2.5, tb: 1, wh: .34, pp: 1.7, w: 1.0 };
TYPES.i4v = { ...TYPES.i4, L: 1.7, M: 2.2, g: 1.35, n: .26, pp: .2 }; TYPES.i4c = { ...TYPES.i4, L: 1.6, M: 2.3, g: 1.15, n: .20 }; TYPES.m133 = { ...TYPES.t4, L: 1.2, M: 1.7, pp: 1.4, tb: .9, wh: .08 }; TYPES.m157 = { ...TYPES.v8, L: 1.25, M: 1.8, tb: .7, pp: 1.2, wh: .06 };
TYPES.mez = { ...TYPES.s55, L: .9, M: .95, F: [[240, 2, .8], [820, 2.8, 1.0], [2050, 3.2, .95], [3700, 3, .5]], n: .28, tb: 0, wh: .36, pp: 1.5, w: .95 }; TYPES.v12p = { ...TYPES.v12, L: .7, M: .8, pp: 1.5, wh: .40, g: 2.3 }; TYPES.m279 = { ...TYPES.v12r, tb: .4, v: .6 };
// ---- fizik modeldan olingan yozuvlar (tools/ovoz): har davr tirsakli val burchagi bo'yicha terib chalinadi ----
// tb: [hushtak kuchi, eng past Hz, qo'shimcha Hz, shovillash, otilish ovozi, otilish davomiyligi s]; pp: gaz qo'yilgandagi portlashlar; sh: uzatma almashganda; wh: uzatma ovozi; em: elektromotor; ch/sa: tashqi va salon ulushlari [chiqindi, havo so'rish]
const JV = {
  s55: { tb: [.007, 1700, 5000, .060, .16, .22], pp: .8, sh: .42, wh: .05, em: 0, ch: [1, .16], sa: [.62, .55], lp: 950 },
  v12: { tb: null, pp: 1.35, sh: .62, wh: .13, em: 0, ch: [1, .40], sa: [.60, .95], lp: 1500 },
  w16: { tb: [.013, 900, 3900, .15, .50, .55], pp: .22, sh: .16, wh: .05, em: 0, ch: [1, .14], sa: [.66, .50], lp: 850 },
  t48: { tb: [.009, 2100, 5200, .075, .38, .34], pp: 1.1, sh: .50, wh: .06, em: 1, ch: [1, .20], sa: [.60, .62], lp: 1150 },
  v10r: { tb: null, pp: 1.5, sh: .85, wh: .42, em: 0, ch: [1, .36], sa: [.74, .85], lp: 3800 },
  p65: { tb: null, pp: 1.6, sh: .85, wh: .45, em: 0, ch: [1, .36], sa: [.76, .90], lp: 3800 },
  kv8: { tb: [.011, 1400, 4600, .11, .46, .42], pp: 1.2, sh: .50, wh: .07, em: 0, ch: [1, .20], sa: [.62, .60], lp: 1200 },
  v12h: { tb: null, pp: 1.2, sh: .55, wh: .12, em: 1, ch: [1, .42], sa: [.62, .95], lp: 1700 },
  v6t: { tb: [.012, 1700, 5000, .10, .44, .36], pp: 1.4, sh: .75, wh: .38, em: 0, ch: [1, .22], sa: [.72, .72], lp: 3400 },
  m159: { tb: null, pp: 1.7, sh: .85, wh: .42, em: 0, ch: [1, .30], sa: [.78, .80], lp: 3600 },
  v8b: { tb: [.010, 1300, 4300, .12, .44, .46], pp: 1.25, sh: .55, wh: .05, em: 0, ch: [1, .16], sa: [.60, .50], lp: 900 },
  v12r: { tb: [.003, 1200, 3600, .05, .10, .30], pp: 0, sh: 0, wh: .012, em: 0, ch: [1, .30], sa: [.42, .36], lp: 520 },
  f2: { tb: [.014, 1900, 5600, .13, .55, .34], pp: 1.8, sh: .9, wh: .40, em: 0, ch: [1, .24], sa: [.85, .72], lp: 5200 },
  i4v: { tb: null, t2: 1, pp: .35, sh: 0, wh: .11, em: 0, ch: [1, .46], sa: [.52, .86], lp: 2200 },
  i4c: { tb: null, t2: 1, pp: .04, sh: 0, wh: .03, em: 0, ch: [1, .34], sa: [.46, .60], lp: 900 },
  m133: { tb: [.010, 1700, 5200, .10, .46, .34], pp: 1.5, sh: .85, wh: .04, em: 0, ch: [1, .16], sa: [.62, .56], lp: 1000 },
  m157: { tb: [.006, 1300, 4200, .07, .26, .34], pp: 1.25, sh: .62, wh: .04, em: 0, ch: [1, .16], sa: [.60, .52], lp: 900 },
  mez: { tb: null, pp: 1.6, sh: .90, wh: .44, em: 0, ch: [1, .40], sa: [.80, .95], lp: 4000 },
  v12p: { tb: null, pp: 1.5, sh: .90, wh: .40, em: 0, ch: [1, .40], sa: [.82, .95], lp: 4200 },
  m279: { tb: [.004, 1150, 3500, .05, .12, .32], pp: .05, sh: .05, wh: .012, em: 0, ch: [1, .30], sa: [.42, .38], lp: 540 }
};
// motor pog'onasi (tyuning, 1..3): ochiqroq chiqaruv quvuri, ko'proq otilish, kuchliroq turbina; oddiy to'rt silindrliga 2-pog'onadan turbina qo'yiladi
const kuchT = (T, s, n) => s ? { ...T, M: T.M * (1 - .13 * s), F: T.F.map(([f, q, g], i) => [f, q, g * (1 + (i > 1 ? .13 : .04) * s)]), g: T.g * (1 + .07 * s), pp: T.dz ? T.pp : T.pp + .22 * s, tb: T.tb ? T.tb * (1 + .14 * s) : n.startsWith('i4') && s > 1 ? .55 + .2 * s : 0, wh: T.wh * (1 + .08 * s), v: T.v * (1 + .04 * s) } : T;
const kuchJ = (K, s) => s ? { ...K, pp: K.pp * (1 + .22 * s), sh: K.sh * (1 + .2 * s), wh: K.wh * (1 + .1 * s), lp: K.lp * (1 + .12 * s), ch: [K.ch[0], K.ch[1] * (1 + .12 * s)], sa: [K.sa[0] * (1 + .04 * s), K.sa[1] * (1 + .06 * s)], tb: K.tb ? [K.tb[0] * (1 + .25 * s), K.tb[1] * (1 - .04 * s), K.tb[2], K.tb[3] * (1 + .18 * s), K.tb[4] * (1 + .22 * s), K.tb[5] * (1 + .08 * s)] : K.t2 && s > 1 ? [.006 * s, 1900, 5200, .05 * s, .20 * s, .32] : null, br: .13 * s, v: 1 + .045 * s } : K;
const LIB = {}; // barcha motor tugunlari uchun umumiy
const addLib = (n, d) => { const c = new Float32Array(256), g = d.m.g; for (let i = 0; i < 256; i++) { const v = (i - 128) / 127; c[i] = Math.sign(v) * Math.pow(Math.abs(v), g); } const st = new Uint32Array(d.no.length + 1); for (let i = 0; i < d.no.length; i++) st[i + 1] = st[i] + d.no[i]; LIB[n] = { ...d, st, c, n: d.no.length, lr: Math.log(d.rv[d.rv.length - 1] / d.rv[0]) }; };
class Jadval { // davrlarni terib chaluvchi
  constructor(n, red, sr, st) { this.B = LIB[n]; this.K = kuchJ(JV[n], st); this.lb = 0; this.sr = sr; this.ph = 0; this.g = 0; this.h = -1; this.x = 1; this.run = 0; this.bo = 0; this.bv = 0; this.tp = this.wp = this.w2 = this.ep = this.fl = 0; this.nl = this.nh = this.n3 = this.n4 = 0; this.le = this.l2 = 0; this.q = new Float32Array(64); this.qi = 0; this.P = []; this.pt = 0; this.ot = 9; this.sd = 4711; this.up = 0; this.ins = 0; }
  rnd() { this.sd = (Math.imul(this.sd, 1664525) + 1013904223) | 0; return this.sd / 2147483648; }
  at(r) { const v = this.B.rv, n = v.length; let a = 0, b = n - 1; if (r <= v[0]) return 0; if (r >= v[b]) return b; while (b - a > 1) { const m = (a + b) >> 1; if (v[m] <= r) a = m; else b = m; } return a + (r - v[a]) / (v[b] - v[a]); }
  pop(a, r = 1) { if (this.P.length < 5) this.P.push([(Math.abs(this.rnd()) * 6 | 0) % 6 * this.B.m.pl, 0, r * (1 + this.rnd() * .16) * 32000 / this.sr, a]); }
  run1(l, r, n, rpm, th, sp, ins, bst, lite, cut) {
    const { B, K, sr } = this, { e1, e0, i1, i0, pp, st, no, c, m } = B, rq = cl(rpm / m.red, .05, 1.08), inc = Math.max(rpm, 300) / 120 / sr, N = B.n, kE = m.k[0], kI = m.k[1], pl = m.pl; let ld = cl(th * (K.tb ? .62 + .38 * bst : 1) * 1.06, 0, 1); if (cut) ld *= .12;
    const H = m.h[0] + m.h[1] * Math.pow(rq, 1.25), g1 = Math.pow(ld, .75) * H * kE, g0 = Math.pow(1 - ld, .8) * H * m.l0 * (1 + .5 * (1 - cl((rq - .1) * 6, 0, 1))) * kE, u1 = Math.pow(ld, .75) * H * kI, u0 = Math.pow(1 - ld, .8) * H * .40 * kI; this.ins += (ins - this.ins) * .06; const ci = this.ins, wE = K.ch[0] + (K.sa[0] - K.ch[0]) * ci, wI = (K.ch[1] + (K.sa[1] - K.ch[1]) * ci), kl = 1 - Math.exp(-6.2832 * (15000 + (K.lp - 15000) * Math.sqrt(ci)) / sr);
    if (th > .4) this.ot = 0; else this.ot += n / sr; if (this.a1 === undefined) { this.a1 = g1; this.a0 = g0; this.b1 = u1; this.b0 = u0; } const d1 = (g1 - this.a1) / n, d0 = (g0 - this.a0) / n, q1 = (u1 - this.b1) / n, q0 = (u0 - this.b0) / n; const T = K.tb, bo = bst, br = K.br ?? 0, vv = .155 * (K.v ?? 1), fw = T ? T[1] + T[2] * Math.pow(bo, .8) : 0, em = K.em ? sp * 41 : 0;
    for (let i = 0; i < n; i++) {
      this.ph += inc; if (this.ph >= 1) { this.ph -= 1; const t = this.at(rpm); this.g++; this.h = -1; const df = this.g - t; if (--this.run <= 0 || this.g > N - 3 || df > 3.2 || df < -3.2) { let j = Math.round(t - 1.6 + Math.abs(this.rnd()) * 2.6); j = j < 0 ? 0 : j > N - 4 ? N - 4 : j; this.run = 2 + (Math.abs(this.rnd()) * 4 | 0); if (j !== this.g) { this.h = this.g; this.g = j; this.x = 0; } }
        if (!lite && th < .12 && rq > .36 && this.ot < 2.6 && this.rnd() > 1 - .30 * K.pp * rq * Math.exp(-this.ot * 1.1)) this.pop((.18 + .42 * Math.abs(this.rnd())) * Math.min(1, K.pp) * (.5 + .6 * rq)); }
      const f = this.ph, z = st[this.g] + f * no[this.g], a = z | 0, w = z - a, a_ = a > 0 ? a - 1 : 0, b = a + 1, b2 = a + 2, w2 = w * w, w3 = w2 * w, k0 = -.5 * w3 + w2 - .5 * w, k1 = 1.5 * w3 - 2.5 * w2 + 1, k2 = -1.5 * w3 + 2 * w2 + .5 * w, k3 = .5 * w3 - .5 * w2; this.a1 += d1; this.a0 += d0; this.b1 += q1; this.b0 += q0;
      const R = (A) => c[A[a_] + 128] * k0 + c[A[a] + 128] * k1 + c[A[b] + 128] * k2 + c[A[b2] + 128] * k3; let E = R(e1) * this.a1 + R(e0) * this.a0, I = lite ? 0 : R(i1) * this.b1 + R(i0) * this.b0;
      if (this.h >= 0) { this.x += inc / .34; if (this.x >= 1) { this.h = -1; } else { const x = this.x * this.x * (3 - 2 * this.x), y = st[this.h] + f * no[this.h], p = y | 0, v = y - p, Q = A => c[A[p] + 128] * (1 - v) + c[A[p + 1] + 128] * v; E = E * x + (Q(e1) * this.a1 + Q(e0) * this.a0) * (1 - x); if (!lite) I = I * x + (Q(i1) * this.b1 + Q(i0) * this.b0) * (1 - x); } }
      if (br) { this.lb += (E - this.lb) * .28; E += (E - this.lb) * br; } const nz = this.rnd(); this.nl += (nz - this.nl) * .075; this.nh += (nz - this.nh) * .34; let M = 0;
      for (let k = this.P.length - 1; k >= 0; k--) { const o = this.P[k], j = o[1] | 0; if (j >= pl - 2) { this.P.splice(k, 1); continue; } const v = o[1] - j; E += (c[pp[o[0] + j] + 128] * (1 - v) + c[pp[o[0] + j + 1] + 128] * v) * o[3] * 3.2; o[1] += o[2]; }
      if (T && !lite) { this.tp += fw / sr; if (this.tp > 1) this.tp -= 1; const s = Math.sin(6.2832 * this.tp), b3 = bo * bo; this.n3 += (this.nh - this.nl - this.n3) * .30; const hs = this.n3 * 1.5; M += (s + .35 * Math.sin(12.5664 * this.tp + .6)) * b3 * T[0] * 5.5 * (.35 + .65 * th) + hs * b3 * T[3] * 4 * (.25 + .75 * th); if (this.bv > .004) { this.fl += (17 + 9 * this.bv) / sr; const y = .62 + .38 * Math.sin(6.2832 * this.fl); M += hs * this.bv * T[4] * 6 * y; this.bv *= 1 - 1 / (T[5] * sr); } }
      if (!lite && sp > 1) { if (K.wh) { this.wp += sp * 4.6 / sr; if (this.wp > 1) this.wp -= 1; this.w2 += rpm / 60 * 7.3 / sr; if (this.w2 > 1) this.w2 -= 1; M += (Math.sin(6.2832 * this.wp) * .5 + Math.sin(6.2832 * this.w2) * .35 + Math.sin(12.566 * this.wp + 1) * .2) * K.wh * (.25 + .75 * th) * cl(sp / 30, 0, 1) * .55 * (.5 + ci); }
        if (em) { this.ep += em / sr; if (this.ep > 1) this.ep -= 1; M += (Math.sin(6.2832 * this.ep) + .5 * Math.sin(18.85 * this.ep + .4)) * .055 * cl(sp / 12, 0, 1) * cl(1.5 - sp / 90, .15, 1) * (.3 + .7 * th) * (.5 + .8 * ci); } }
      this.le += (E - this.le) * kl; this.l2 += (this.le - this.l2) * (kl + (1 - kl) * (1 - ci)); const e = this.l2 * wE, x0 = I * wI; this.q[this.qi] = e; const e2 = this.q[(this.qi - 13) & 63], e3 = this.q[(this.qi - 29) & 63]; this.qi = (this.qi + 1) & 63; const sd = (e2 - e3) * .12 + x0 * .10, o = (e + x0 + M) * vv; const aL = o + sd * .155, aR = o - sd * .155; l[i] = aL / (1 + Math.abs(aL) * .42); if (r !== l) r[i] = aR / (1 + Math.abs(aR) * .42);
    }
  }
}
class Elektr { // elektromobil: rotor magnitlari (8-, 24-, 48-tartib), uzatma tishlari (29-tartib), invertor va salondagi past ohang; hammasi rotor aylanishiga bog'liq
  constructor(red, sr, st) { this.red = red; this.sr = sr; this.k = 1 + .12 * st; this.w = this.th = this.ins = this.a = this.b = this.c = this.d = this.e = this.n1 = this.n2 = 0; this.sd = 991; }
  run(l, r, P, lite) {
    const n = l.length, sr = this.sr, W = 6.283185, w1 = Math.max(0, P.rpm[0]) / 60, t1 = P.thr[0], q = 1 - Math.exp(-n / sr * 30), w0 = this.w, th0 = this.th; this.w += (w1 - w0) * q; this.th += (t1 - th0) * (1 - Math.exp(-n / sr * 14)); this.ins += (P.ins[0] - this.ins) * .06; const w = this.w, th = this.th, rq = cl(w * 60 / this.red, 0, 1.1), ci = this.ins, dw = (w - w0) / n;
    const z = f => 1 / (1 + Math.pow((f - 1500) / 1250, 2)) + .10, ld = .26 + .74 * th, y = cl(w / 14, 0, 1) * this.k * (1 - .30 * ci), A8 = .34 * z(8 * w) * ld * y, A16 = .10 * z(16 * w) * ld * y, A24 = .26 * z(24 * w) * ld * y, A48 = .07 * z(48 * w) * th * y, A29 = .17 * z(29 * w) * (.45 + .55 * th) * y, A11 = .12 * z(11 * w) * (.5 + .5 * th) * y;
    const f0 = 56 + 250 * Math.pow(rq, .72) + 30 * th, As = (.10 + .90 * th) * (.22 + .78 * cl(w / 26, 0, 1)) * (.55 + .75 * ci) * this.k, Ai = .010 * th * cl(1 - rq * 5, 0, 1), An = (.05 * rq + .10 * th * rq) * (1 - .4 * ci), kl = 1 - Math.exp(-W * (900 + 3800 * th + 2400 * rq) / sr); let v = w0;
    for (let i = 0; i < n; i++) {
      v += dw; this.a += v / sr; if (this.a >= 1) this.a -= 1; this.b += v * 29 / sr; this.b -= this.b | 0; this.c += v * 11.3 / sr; this.c -= this.c | 0; this.d += f0 / sr; if (this.d >= 2) this.d -= 2; const a = this.a * W * 8, am = 1 + .16 * Math.sin(this.a * W) + .08 * Math.sin(this.a * W * 2 + 1); let x = (Math.sin(a) * A8 + Math.sin(a * 2 + .7) * A16 + Math.sin(a * 3 + .2) * A24 + Math.sin(this.b * W) * A29 + Math.sin(this.c * W) * A11) * am; if (!lite) x += Math.sin(a * 6 + 1.1) * A48;
      this.sd = (Math.imul(this.sd, 1664525) + 1013904223) | 0; const nz = this.sd / 2147483648; this.n1 += (nz - this.n1) * .30; this.n2 += (this.n1 - this.n2) * .06; x += (this.n1 - this.n2) * An; if (Ai > .0002) { this.e += (8100 + v * 8) / sr; this.e -= this.e | 0; x += Math.sin(this.e * W) * Ai; }
      const d = this.d * W, s = Math.sin(d * .5) * .50 + Math.sin(d) * .62 + Math.sin(d * 1.5 + .5) * .34 + Math.sin(d * 2 + .3) * .26 + Math.sin(d * 3 + 1) * .16 + Math.sin(d * 4) * .09, u = Math.tanh(s * 1.5) * As * .30; this.f = (this.f ?? 0) + (u - (this.f ?? 0)) * kl; const m = x * .62 + this.f, h = Math.sin(d * 1.004 + 2) * As * .035; l[i] = (m + h) / (1 + Math.abs(m) * .4); if (r !== l) r[i] = (m - h) / (1 + Math.abs(m) * .4);
    } return true;
  }
}
class Bank { // bitta chiqaruv quvuri: oldinga va orqaga yuruvchi to'lqin
  constructor(L, M, sr) { const c = 500; this.a = new Float32Array(Math.max(8, Math.round(L / c * sr))); this.b = new Float32Array(this.a.length); this.m = new Float32Array(Math.max(8, Math.round(M / c * sr))); this.n = new Float32Array(this.m.length); this.i = 0; this.j = 0; this.lp = 0; this.l2 = 0; }
  run(x) {
    const { a, b, m, n } = this, i = this.i, j = this.j, fw = a[i], bk = b[i], f2 = m[j], b2 = n[j], js = .34; this.lp += (bk - this.lp) * .55; this.l2 += (f2 - this.l2) * .62;
    a[i] = x + this.lp * .62; b[i] = -fw * js + b2 * (1 - js) * .8; m[j] = fw * (1 - js) + b2 * js * .5; n[j] = -this.l2 * .58;
    if (++this.i >= a.length) this.i = 0; if (++this.j >= m.length) this.j = 0; return f2 - this.l2 * .45;
  }
}
class BP { // tor polosali filtr
  constructor(f, q, g, sr) { const w = 2 * Math.PI * f / sr, al = Math.sin(w) / (2 * q), a0 = 1 + al; this.b0 = al / a0 * g; this.a1 = -2 * Math.cos(w) / a0; this.a2 = (1 - al) / a0; this.x1 = this.x2 = this.y1 = this.y2 = 0; }
  run(x) { const y = this.b0 * (x - this.x2) - this.a1 * this.y1 - this.a2 * this.y2; this.x2 = this.x1; this.x1 = x; this.y2 = this.y1; this.y1 = y + 1e-20; return y; }
}
class Engine extends AudioWorkletProcessor {
  static get parameterDescriptors() { return [{ name: 'rpm', defaultValue: 900, minValue: 0, maxValue: 24000, automationRate: 'k-rate' }, { name: 'thr', defaultValue: 0, minValue: 0, maxValue: 1, automationRate: 'k-rate' }, { name: 'spd', defaultValue: 0, minValue: 0, maxValue: 200, automationRate: 'k-rate' }, { name: 'ins', defaultValue: 0, minValue: 0, maxValue: 1, automationRate: 'k-rate' }, { name: 'bst', defaultValue: 0, minValue: 0, maxValue: 1, automationRate: 'k-rate' }]; }
  constructor(o) { super(); const p = o.processorOptions ?? {}; this.set(p.type ?? 'i4', p.red ?? 7000, p.lite, p.st); this.port.onmessage = e => { const d = e.data; if (d.lib) { addLib(d.lib, d); return; } if (d.type) this.set(d.type, d.red, d.lite, d.st); if (d.shift) { this.cut = (d.shift > 1 ? .035 : .05) * sampleRate; if (this.J && !this.lite && this.th > .45) this.J.pop(this.J.K.sh * (.6 + .5 * this.rpm / this.red), .92); } if (d.pop && this.J) this.J.pop(d.pop); if (d.off) this.dead = true; }; }
  set(t, red, lite, st = 0) {
    this.ty = t; this.st = st; this.J = null; this.E = t === 'ev' ? new Elektr(red, sampleRate, st) : null; const T = this.T = kuchT(TYPES[t] ?? TYPES.i4, st, t), sr = sampleRate, N = this.N = T.o.length; this.red = red; this.lite = !!lite; this.ph = 0; this.B = [new Bank(T.L, T.M, sr), new Bank(T.L * 1.035, T.M * 1.02, sr)]; this.two = T.b.some(v => v); this.F = [0, 1].map(k => T.F.map(([f, q, g]) => new BP(f * (1 + k * .012), q, g, sr)));
    this.va = T.o.map((_, i) => 1 + Math.sin(i * 7.3) * .08); this.last = new Float32Array(N); this.e1 = new Float32Array(N); this.e2 = new Float32Array(N); this.amp = new Float32Array(N).fill(1);
    this.rpm = 900; this.th = 0; this.dc = [0, 0]; this.dx = [0, 0]; this.t0 = this.t1 = 0; this.pw = .0012; this.gn = 1; this.sd = 12345; this.pop = this.pe = this.bo = this.bv = this.tp = this.wp = this.w2 = this.cut = this.nl = this.nh = this.n3 = this.kn = this.kf = this.kf2 = 0;
  }
  rnd() { this.sd = (Math.imul(this.sd, 1664525) + 1013904223) | 0; return this.sd / 2147483648; }
  process(_, outs, P) {
    if (this.dead) return false; const O = outs[0], l = O[0], r = O[1] ?? O[0]; if (this.E) return this.E.run(l, r, P, this.lite); if (!this.J && JV[this.ty] && LIB[this.ty]) { this.J = new Jadval(this.ty, this.red, sampleRate, this.st); this.J.g = Math.max(0, Math.min(this.J.B.n - 4, Math.round(this.J.at(this.rpm)) - 1)); } if (this.J) return this.jad(l, r, P); const T = this.T, sr = sampleRate, n = l.length, N = this.N, rT = P.rpm[0], tT = P.thr[0], sp = P.spd[0], lift = this.th > .45 && tT < .15;
    this.rpm += (rT - this.rpm) * (1 - Math.exp(-n / sr * 38)); this.th += (tT - this.th) * (1 - Math.exp(-n / sr * 26)); const rq = this.rpm / this.red; if (lift && this.bo > .35 && T.tb > .8) this.bv = Math.max(this.bv, this.bo); this.bo += (this.th * cl((rq - .28) * 2.2, 0, 1) - this.bo) * (n / sr) * (this.th > this.bo ? 2.6 : 5);
    const inc = Math.max(this.rpm, 60) / 120 / sr, idle = cl(1 - (rq - .12) * 5, 0, 1), W = .30; const td = Math.min(T.w * .001, .055 / (inc * sr)), ta = td * (.20 + .22 * (1 - this.th)), kd = Math.exp(-1 / (td * sr)), ka = Math.exp(-1 / (ta * sr));
    const gT = cl(Math.pow(.20 / Math.sqrt(this.pw + 1e-7), .60), .35, 7); this.gn += (gT - this.gn) * (gT < this.gn ? .10 : .035); let sq = 0;
    for (let i = 0; i < n; i++) {
      this.ph += inc; if (this.ph >= 1) this.ph -= 1; let th = this.th; if (this.cut > 0) { this.cut--; th *= .1; } const load = .32 + .68 * th; let xL = 0, xR = 0, env = 0; const nz = this.rnd(); this.nl += (nz - this.nl) * .10; this.nh += (nz - this.nh) * .30; this.n3 += (this.nh - this.n3) * .30; const ns = this.n3 * 2.6;
      for (let k = 0; k < N; k++) {
        let q = this.ph + T.o[k]; if (q >= 1) q -= 1;
        if (q < this.last[k]) { const A = (1 + this.rnd() * (.07 + .13 * idle)) * this.va[k], f = q / inc; this.amp[k] = A; this.e1[k] = A * Math.pow(kd, f) * 1.55; this.e2[k] = A * Math.pow(ka, f) * 1.55; if (T.dz) this.kn = 1; if (th < .12 && rq > .42 && T.pp && this.rnd() > 1 - .10 * T.pp * rq) this.pop = (.5 + .5 * Math.abs(this.rnd())) * Math.min(1, rq * 1.3); }
        this.last[k] = q; this.e1[k] *= kd; this.e2[k] *= ka; let e = this.e1[k] - this.e2[k]; if (q < W) { const u = q / W; e += u * (1 - u) * .62 * this.amp[k]; } env += e; const s = e * load * (1 + ns * T.n * (.4 + th)); if (T.b[k]) xR += s; else xL += s;
      }
      if (this.pop > .003) { this.pe += (this.pop - this.pe) * .3; const b = ns * this.pe * 2.4; if (nz > 0) xL += b; else xR += b; this.pop *= .9976; } else this.pe *= .99;
      if (!this.two) { xL += xR; xR = xL; } let a = this.B[0].run(xL), b = this.two ? this.B[1].run(xR) : a, s0 = a * .5, s1 = b * .5; const f0 = this.F[0], f1 = this.F[1];
      for (let k = 0; k < f0.length; k++) { const hk = k > 1 ? .4 + .8 * load : 1; s0 += f0[k].run(a) * hk; if (this.two) s1 += f1[k].run(b) * hk; } if (!this.two) s1 = s0; const g = T.g * (.85 + .85 * load); s0 = Math.tanh(s0 * g + .12) - .1194; s1 = Math.tanh(s1 * g + .12) - .1194;
      if (!this.lite) { // havo so'rishi, turbina, uzatmalar, dizel taqillashi
        let m = (this.nh - this.nl) * env * th * .16 * (.3 + rq);
        if (T.tb) { this.tp += (1500 + 7600 * this.bo) / sr; if (this.tp > 1) this.tp -= 1; const bb = this.bo * this.bo * T.tb; m += Math.sin(6.2832 * this.tp) * bb * .026 + (this.nh - this.nl) * bb * .05; if (this.bv > .01) { m += (this.nh * 1.4 - this.nl) * this.bv * .40 * (.7 + .3 * Math.sin(this.tp * 40)); this.bv *= 1 - 7.5 / sr; } }
        if (T.wh) { this.wp += sp * 4.6 / sr; if (this.wp > 1) this.wp -= 1; this.w2 += this.rpm / 60 * 7.3 / sr; if (this.w2 > 1) this.w2 -= 1; const w = T.wh * (.25 + .75 * th); m += (Math.sin(6.2832 * this.wp) * .5 + Math.sin(6.2832 * this.w2) * .35 + Math.sin(12.566 * this.wp + 1) * .2) * w * cl(sp / 30, 0, 1) * .11; }
        if (T.dz && this.kn > .002) { this.kf += (nz * this.kn - this.kf) * .35; this.kf2 += (this.kf - this.kf2) * .12; m += (this.kf - this.kf2) * .40 * (.4 + .6 * load); this.kn *= .9935; } s0 += m; s1 += m;
      }
      const y0 = s0 - this.dx[0] + .9975 * this.dc[0], y1 = s1 - this.dx[1] + .9975 * this.dc[1]; this.dx[0] = s0; this.dx[1] = s1; this.dc[0] = y0; this.dc[1] = y1;
      const v = T.v * (.50 + .32 * load + .18 * rq) * .62, lk = .46 + .24 * load; this.t0 += (y0 - this.t0) * lk; this.t1 += (y1 - this.t1) * lk; const mid = (this.t0 * .62 + this.t1 * .38) * v, sd = (this.t0 - this.t1) * .09 * v; sq += mid * mid; const a0 = (mid + sd) * this.gn, a1 = (mid - sd) * this.gn; l[i] = a0 / (1 + Math.abs(a0) * .35); if (r !== l) r[i] = a1 / (1 + Math.abs(a1) * .35);
    }
    this.pw += (sq / n - this.pw) * .022; return true;
  }
  jad(l, r, P) { // yozuvdan chalish
    const n = l.length, sr = sampleRate, J = this.J, t0 = P.thr[0], lift = this.th > .45 && t0 < .15, bs = P.bst[0]; this.rpm += (P.rpm[0] - this.rpm) * (1 - Math.exp(-n / sr * 42)); this.th += (t0 - this.th) * (1 - Math.exp(-n / sr * 30)); if (lift && this.bo > .30 && J.K.tb) J.bv = Math.max(J.bv, this.bo); this.bo += (bs - this.bo) * (1 - Math.exp(-n / sr * (bs > this.bo ? 14 : 7)));
    if (this.cut > 0) this.cut -= n; J.run1(l, r, n, this.rpm, this.th, P.spd[0], P.ins[0], this.bo, this.lite, this.cut > 0); return true;
  }
}
registerProcessor('karvon-motor', Engine);
