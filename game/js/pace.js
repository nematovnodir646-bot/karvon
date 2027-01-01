// Kadr tezligini ushlab turish: ichki o'lcham (dinamik rezolyutsiya) va sifat darajasini qurilmaga moslash.
// Tasvir tiniqligi ustun: har bir pasaytirish foyda bergan-bermagani o'lchanadi, foydasi bo'lmasa darrov qaytariladi.
import { Q, R } from './gfx.js';
// birinchi taxmin: videokarta nomi va ekran turi bo'yicha
export function guess(caps) {
  const g = (caps.gpu || '').toLowerCase(), mob = mobil();
  if (/swiftshader|llvmpipe|software|basic render/.test(g)) return 0; if (mob) return /adreno \(tm\) (7[3-9]|8)\d|apple a1[6-9]|apple a2|apple m/.test(g) ? 1 : 0;
  if (/rtx [2-9]0[6-9]0|rtx (a?[4-9]000)|rx [67][89]00|rx 90[67]0|m[1-9] (max|ultra)|m[3-9] pro/.test(g)) return 3; if (/rtx|gtx 1[06][6-8]0|rx (5[67]00|6[67]00|7[67]00)|arc|apple m|radeon pro [5w]/.test(g)) return 2; if (/intel|uhd|iris|mali|adreno|vega|gtx [679]|gt 1/.test(g)) return /iris xe|arc|vega/.test(g) ? 1 : 0; return 1;
}
export const mobil = () => /android|iphone|ipad|mobile/i.test(navigator.userAgent) || navigator.maxTouchPoints > 1 && /mac/i.test(navigator.platform || '');
const cl = (x, a, b) => Math.min(b, Math.max(a, x)), HZ = [1000 / 240, 1000 / 165, 1000 / 144, 1000 / 120, 1000 / 90, 1000 / 75, 1000 / 60], G60 = 1000 / 60;
// Kadr qadami. Ekran bir tekis yangilanadi, lekin ba'zi brauzerlar (Safari) kadr vaqtini unga to'g'rilamay, 7 dan 26 ms gacha sochib beradi:
// shu vaqt to'g'ridan-to'g'ri ishlatilsa, 60 kadrda ham harakat titraydi. Shuning uchun ekran davri va fazasi topiladi, qadam butun davrlarga keltiriladi
// (yo'qolgan kadr ham sanaladi), qolgan farq asta qaytariladi: o'yin vaqti haqiqiy vaqtdan uzoqlashmaydi.
// Vaqtlari o'zi aniq brauzerda (Chrome) hech narsa o'zgarmaydi
const DV = [240, 165, 144, 120, 100, 90, 75, 72, 60, 55, 50, 48].map(v => 1 / v), qol = (x, T) => x - Math.round(x / T) * T;
export class Soat {
  constructor() { this.L = new Float64Array(64); this.n = 0; this.e = 0; this.f = 0; this.T = 0; this.D = 1 / 60; this.aniq = false; } // e — haqiqiy vaqtdan qarz, f — chaqirilish kechikishi
  qadam(raw) {
    raw = Math.max(0, raw); const T0 = this.T; if (raw > .1) { this.e = T0 ? this.f + qol(this.e + raw - this.f, T0) : 0; if (T0) this.L[this.n++ & 63] = T0 + raw % T0; return .1; }
    this.L[this.n++ & 63] = raw; this.e += raw; if (this.n < 24) { this.e = 0; return Math.max(.0005, raw); } if (!(this.n & 7)) this.davr();
    if (this.aniq) { this.e = this.f = 0; return Math.max(.0005, raw); } const T = this.T; let q;
    if (T) { const e = this.e - this.f; q = Math.max(1, Math.round(e / T - .05)) * T; q += cl((e - q) * .04, -T * .06, T * .06); } else q = this.D + cl((this.e - this.D) * .12, -this.D * .25, this.D * .25);
    this.e -= q; return Math.max(.002, q);
  }
  // davrni topish: kadr vaqtlari qaysi davrning bir xil fazasiga to'planadi
  davr() {
    const L = this.L, m = Math.min(64, this.n), at = i => L[this.n - m + i & 63], s = Array.from({ length: m }, (_, i) => at(i)).sort((a, b) => a - b); let D = 0; for (const v of s) D += Math.min(.05, v); this.D = D /= m;
    this.aniq = [...DV, s[m >> 2]].some(p => { if (p < .0035) return false; let k = 0; for (const v of s) { const q = Math.round(v / p); if (q && Math.abs(v - q * p) < Math.min(.00035, p * .06)) k++; } return k >= m * .9; }); if (this.aniq) { this.T = 0; return; }
    // o'rtachasi aniq bir davrga teng bo'lsa — o'sha; aks holda (kadr yo'qolyapti) fazasi eng yaxshi to'plangani. Safari 60 atrofida ushlab turadi, shuning uchun mayda davrlar bu yerda qaralmaydi
    const bir = DV.find(p => p < .017 && Math.abs(D / p - 1) < .012); let bT = 0, bR = .28, bf = 0; for (const p of DV) { if (bir ? p !== bir : p < .0099 && p !== this.T || p > D * 1.035) continue; let c = 0, x = 0, y = 0; for (let i = 0; i < m; i++) { c += at(i); const a = c / p * 6.283185307; x += Math.cos(a); y += Math.sin(a); } const r = Math.hypot(x, y) / m + (p === this.T ? .1 : 0) + (bir ? 1 : 0); if (r > bR) { bR = r; bT = p; bf = qol(c - Math.atan2(y, x) / 6.283185307 * p, p); } }
    if (!bT && this.T && D > this.T * .965) return; if (bT !== this.T) { this.T = bT; this.f = bT ? qol(this.e - bf, bT) : 0; }
  }
}
export class Pace {
  constructor(G, auto) {
    this.G = G; this.auto = auto; this.b = []; this.t = 0; this.cpu = 0; this.gpu = 0; this.good = 0; this.bad = 0; this.wait = 14; this.hold = 2.5; this.T = G60; this.cap = 0; this.nf = this.nt = this.ny = 0; this.kf = this.kt = this.ky = 1; this.wy = 40; this.chk = null; this.q = []; this.act = null; this.ms = this.ort = G60; this.p90 = G60; this.log = [];
    this.ox = this.yb = 0; this.jt = this.tush = 0; this.jx = 0; this.gi = new Array(8).fill(0); this.cm = 0; this.cb = [];
    const gl = this.gl = R.getContext(); this.ext = gl.getExtension('EXT_disjoint_timer_query_webgl2');
  }
  begin() { const { gl, ext } = this; if (!ext || this.q.length > 3 || (this.G.frame & 3)) return; const q = gl.createQuery(); gl.beginQuery(ext.TIME_ELAPSED_EXT, q); this.act = q; }
  soat() { const { gl, ext } = this; if (this.act) { gl.endQuery(ext.TIME_ELAPSED_EXT); this.q.push(this.act); this.act = null; } while (this.q.length && gl.getQueryParameter(this.q[0], gl.QUERY_RESULT_AVAILABLE)) { const q = this.q.shift(); if (!gl.getParameter(ext.GPU_DISJOINT_EXT)) { const m = gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6; if (m > .3 && m < 400) this.gpu = this.gpu ? this.gpu + (m - this.gpu) * .25 : m; } gl.deleteQuery(q); } }
  // videokarta soati yopiq brauzerda (Safari) vaqti-vaqti bilan kadr oxiriga belgi qo'yiladi va videokarta unga qachon yetgani kuzatiladi:
  // ox — kadr boshidan videokarta tugatguncha, yb — buyruqlar qabul qilinguncha
  belgi(t0) {
    if (this.ext || this.fs || this.fx || t0 === undefined || this.G.frame & (this.good > 12 ? 31 : 15) || typeof MessageChannel !== 'function') return; const gl = this.gl; let s = null; try { s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); } catch { } if (!s) { this.fx = 1; return; } this.fs = s;
    const ch = this.ch ??= new MessageChannel(), kn = this.kn ?? 0; let u = -1e9, f = 0; ch.port1.onmessage = () => { const t = performance.now(); if (t - u >= .8) { u = t; const ok = gl.getSyncParameter(s, gl.SYNC_STATUS) === gl.SIGNALED, e = performance.now() - t0; f ||= e; if (ok || e > 90 || this.G.lost) { gl.deleteSync(s); this.fs = null; if (ok && kn === (this.kn ?? 0)) { this.ox = this.ox ? this.ox + (e - this.ox) * .2 : e; this.yb = this.yb ? this.yb + (f - this.yb) * .2 : f; } return; } } ch.port2.postMessage(0); }; ch.port2.postMessage(0);
  }
  yangi() { this.nf = this.nt = this.ny = this.cap = this.good = this.bad = this.jx = 0; this.kf = this.kt = this.ky = 1; this.wy = 40; this.wait = 14; this.chk = null; this.tin(2); }
  // yuklash, ko'chish yoki menyu paytidagi to'xtalishlar tezlik sifatida hisoblanmaydi
  tin(s = 1.2) { this.b.length = this.cb.length = 0; this.t = this.cpu = 0; this.hold = Math.max(this.hold, s); }
  end(dt, cpu, t0) {
    this.soat(); this.belgi(t0); const G = this.G; if (G.photoHold || G.ui?.busy) return this.tin(.5); if (dt > .25) { this.og = 0; return this.tin(.8); }
    if (dt > .1) { this.og = (this.og ?? 0) + 1; if (this.og < 6) return this.tin(.3); this.og = 0; this.ms = this.ort = dt * 1000; this.pas(this.ms, true); return; } this.og = 0;
    if (this.hold > 0) { this.hold -= dt; return; } this.b.push(dt * 1000); this.cb.push(cpu); this.t += dt; this.cpu += cpu; if (this.t < (this.chk ? .75 : 1) || this.b.length < 14) return;
    const s = this.b.slice().sort((a, b) => a - b), n = s.length, md = s[n >> 1]; let sum = 0, k = 0, u = 0; for (const v of s) { u += Math.min(v, 60); if (v < md * 2.6 && k < n * .94) { sum += v; k++; } } const ort = this.ort = u / n, p10 = s[(n * .1) | 0], p90 = this.p90 = s[(n * .9) | 0], c = this.c = this.cpu / n; this.ms = sum / k; this.jt = p90 - p10; this.tush = Math.max(0, 1 - (this.cap || G60) / ort);
    if (G.game?.live?.()) { for (const v of this.b) this.gi[v < 9 ? 0 : v < 13 ? 1 : v < 15.5 ? 2 : v < 18 ? 3 : v < 21 ? 4 : v < 27 ? 5 : v < 40 ? 6 : 7]++; if (this.gi.reduce((a, b) => a + b) > 9000) this.gi = this.gi.map(v => v >> 1); const j = this.cb.sort((a, b) => a - b); this.c90 = j[(n * .9) | 0]; this.cm = Math.max(this.cm * .97, j[n - 1]); } this.b.length = this.cb.length = 0; this.t = this.cpu = 0;
    if ((md < this.T * .93 || !this.t0) && this.jt < 3) { const b = HZ.find(v => Math.abs(v - md) < v * .07); if (b) this.T = b; this.t0 = 1; }
    if (this.cap && ort < this.cap * .88) { this.cap = this.bad = 0; return this.tin(.4); } this.nf = Math.max(0, this.nf - 1); this.nt = Math.max(0, this.nt - 1); this.ny = Math.max(0, this.ny - 1); this.oyna(ort, p10, p90, c);
  }
  // bitta o'lchov oynasi (taxminan bir soniya). ms — kechikkan kadrlar ham qo'shilgan o'rtacha: bir soniyada ikki yangilanish yo'qolsa ham silliq emas
  oyna(ms, p10, p90, c) {
    const G = this.G, L = G.lim(), goal = this.cap || G60, sek = ms > goal * 1.031, jt = p90 - p10;
    // kadrlar yo'qolmasa ham videokarta muddatga sig'may, kadrlar notekis boshlanayotgan bo'lsa (faqat belgi bilan o'lchanganda)
    const tor = !sek && !this.ext && !this.jx && !this.cap && this.ox > goal * 1.02 && jt > 7;
    if (this.chk) { // oxirgi o'zgarish foyda berdimi?
      const q = this.chk; this.chk = null; const gv = this.gpu || this.ox, yut = 1 - Math.min(ms / q.ms, sek && q.gv && gv ? gv / q.gv : 9) /* kadr vaqti ekran davriga yaxlitlanadi: videokarta yengillashgani 33 ms ichida ko'rinmaydi, shuning uchun uning o'z vaqti ham solishtiriladi */, band = !this.ext && this.ox > G60 * 1.1; /* videokartaning o'zi bir yangilanishga sig'mayapti: 33 ms ekran chegarasi emas, ulgurmaslik */
      if (q.jt) { if (!sek && jt > q.jt * .8) { this.jx = 1; this.yoz('tekislik foydasiz', ms); if (q.y !== Q.y) this.yuk(q.y, q.s); else this.go(q.s); return; } }
      else if (q.up && q.y !== Q.y) { if (sek || tor || ms > Math.max(goal, q.ms) * 1.05) { this.wy = Math.min(900, this.wy * 2.5); this.yoz('yuk orqaga', ms); this.yuk(q.y, q.s); return; } this.wy = Math.max(30, this.wy * .8); }
      else if (q.up) { if (sek || tor || ms > Math.max(goal, q.ms) * 1.035) { this.wait = Math.min(150, this.wait * 2.2); this.yoz('orqaga', ms); this.go(q.s); return; } this.wait = Math.max(14, this.wait * .8); }
      else if (yut < (q.y !== Q.y ? .03 : .05) && sek) { // piksellar aybdor emas: tiniqlik joyiga qaytadi
        const tekis = jt < 5.5 && Math.abs(ms / G60 - Math.round(ms / G60)) < .09 && c < ms * .5 && !band && !(this.gpu > ms * .5); if (q.y !== Q.y && q.i === Q.i) { this.ny = 40 * this.ky; this.ky = Math.min(8, this.ky * 2); if (tekis) this.cap = ms; this.yoz(tekis ? 'ekran chegarasi' : 'yuk foydasiz', ms); this.yuk(q.y, q.s); if (!tekis) this.pas(ms); return; } if (q.i !== Q.i) { this.nt = 90 * this.kt; this.kt = Math.min(8, this.kt * 2); this.yoz('daraja foydasiz', ms); if (tekis) this.cap = ms; this.tier(q.i, q.s); if (q.y !== Q.y) this.yuk(q.y, q.s); return; }
        this.nf = 25 * this.kf; this.kf = Math.min(12, this.kf * 2); if (tekis) { this.cap = ms; this.yoz('ekran chegarasi', ms); this.go(q.s); return; } this.yoz('foydasiz', ms); G.scale = q.s; if (!this.pas(ms)) this.go(q.s); return; } else if (yut >= .05) { if (q.i !== Q.i) this.kt = 1; else if (q.y !== Q.y) this.ky = 1; else this.kf = 1; }
    }
    if (sek) { this.good = 0; this.bad++; if (this.bad >= (ms > goal * 1.5 ? 1 : 2)) { this.bad = 0; this.pas(ms); } return; }
    if (tor) { this.good = 0; this.bad++; if (this.bad >= 3) { this.bad = 0; if (this.pas(Math.max(ms, this.ox)) && this.chk) this.chk.jt = jt; } return; }
    this.bad = 0; if (ms > goal * 1.02) { this.good = Math.max(0, this.good - 1); return; } this.good++;
    // bo'sh joy bormi: videokarta o'lchovi (soat yoki belgi), tez ekran yoki ehtiyotkor sinov bo'yicha
    const h = this.gpu ? 1 : .86, g = this.gpu || (this.ox ? Math.max(1, this.ox - c * .6) : 0), tez = this.T < G60 * .8 && ms < G60 * .72, room = g ? g < goal * .66 * h : tez || this.good > this.wait; if (!room || this.good < (g || tez ? 4 : this.wait) || c > goal * .6) return; const S = G.scale;
    if (S < L.df - .004) this.up(Math.min(L.df, S * 1.13)); else if (Q.y > 0) { if (g ? g < goal * .6 * h : tez || this.good > this.wy) { this.chk = { ms, s: S, i: Q.i, y: Q.y, up: 1 }; this.good = 0; this.yoz('to‘liqroq', ms); this.yuk(Q.y - 1); } } else if (S < L.hi - .004 && !this.cap && (g ? g < goal * .58 * h : tez || this.good > this.wait * 3)) this.up(Math.min(L.hi, S * 1.1)); else if (this.auto() && Q.i < 3 && !this.nt && !this.cap && (g ? g < goal * .36 * h : tez && ms < G60 * .55) && !G.game?.live()) { this.good = 0; this.yoz('daraja yuqori', ms); this.tier(Q.i + 1, 0); }
  }
  // sekin: avval ekranga chiqadigan nuqta va uzoq narsalar bir pog'ona, keyin ichki o'lcham (chegarasigacha), yana pog'ona, oxirida daraja
  pas(ms, og) {
    const G = this.G, L = G.lim(), goal = this.cap || G60, au = this.auto(), s = G.scale, old = { ms, s, i: Q.i, y: Q.y, gv: this.gpu || this.ox }, ym = au ? 2 : 3, yq = () => { this.yoz('yengil', ms); this.yuk(Q.y + 1); this.chk = old; return true; }, f = Math.sqrt(cl(goal * .9 / Math.max(this.gpu > goal ? this.gpu : ms, 1), .3, 1));
    if (!this.ny && (Q.y < 1 || Q.y < 2 && G.k * .86 > s * G.k * 1.1)) return yq();
    if (!this.nf && s > L.lo + .004) { const n = Math.max(L.lo, s * cl(f, og ? .6 : .72, .93)); this.yoz('pastroq', ms); this.go(n); this.chk = old; return true; }
    if (!this.ny && Q.y < ym) return yq();
    if (au && Q.i > 0 && !this.nt && (Q.i > 1 || ms > goal * 1.4)) { this.yoz('daraja past', ms); this.tier(Q.i - 1, s); this.chk = old; return true; }
    if (!this.nf && s > L.min + .004 && ms > goal * 1.2) { this.yoz('eng past', ms); this.go(Math.max(L.min, s * .88)); this.chk = old; return true; }
    if (!au && Q.i > 0 && ms > goal * 1.3 && !this.ayt) { this.ayt = 1; G.ui?.toast?.('Bu sifat qurilmaga og‘ir kelyapti. Sozlamalarda «Avto» tanlansa, o‘yin silliqroq ishlaydi.'); } return false;
  }
  up(s) { this.chk = { ms: this.ort, s: this.G.scale, i: Q.i, y: Q.y, up: 1 }; this.good = 0; this.yoz('tiniqroq', this.ort); this.go(s); }
  yoz(t, ms) { this.log.push([Math.round(performance.now() / 1000), t, +ms.toFixed(1), Q.i, +this.G.scale.toFixed(2), Math.round(this.ox), Math.round(this.jt)]); if (this.log.length > 24) this.log.splice(4, 1); }
  toza(h) { this.b.length = this.cb.length = 0; this.t = this.cpu = 0; this.gpu = this.ox = this.yb = 0; this.kn = (this.kn ?? 0) + 1; this.hold = h; }
  go(s) { this.G.scale = s; this.G.resize(); this.toza(.45); }
  yuk(y, s) { this.G.yuk(y); if (s) { this.G.scale = cl(s, this.G.lim().min, 1); this.G.resize(); } this.toza(.7); }
  tier(i, s) { const y = i < Q.i ? Q.y : 0; this.G.applyTier(i, true); if (y) this.G.yuk(y); if (s) { const L = this.G.lim(); this.G.scale = cl(s, L.lo, L.hi); this.G.resize(); } this.toza(2.5); }
  // qurilma haqida qisqa hisobot: sozlamalardagi qator va keyingi ishga tushirish uchun (faqat o'yinchining shaxsiy hujjatida)
  holat() { const P = this.G.post, q = (v, n = 1) => +(v ?? 0).toFixed(n); return { ok: this.t0 ? 1 : 0, tier: Q.i, y: Q.y, ich: [P.w, P.h], tar: [P.W, P.H], chiq: [P.OW, P.OH], ms: q(this.ms), ort: q(this.ort), p90: q(this.p90), jt: q(this.jt), tush: q(this.tush, 3), gv: q(this.gpu), ox: q(this.ox), yb: q(this.yb), js: q(this.c), js90: q(this.c90), jsm: q(this.cm), hz: Math.round(1000 / this.T), cap: Math.round(this.cap), jx: this.jx, gi: this.gi }; }
}
