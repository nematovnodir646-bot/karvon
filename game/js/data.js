// Ma'lumotlarni yuklash: PNG (16-bit) dekoder, paket, relyef, yo'llar
export const prog = { need: 1, got: 0, cb: null };
// O'yin ketayotganda katta ish bo'laklanadi: har kadrda ko'pi bilan bolik.ms ishlanadi, keyin navbat kadrga beriladi (0 — bo'laklanmaydi)
export const bolik = { ms: 0, t: 0, shosh: 0 }; // shosh — o'yinchi shu mashinani kutib turibdi: bo'laklar kattaroq
export const nafas = () => bolik.ms && performance.now() - bolik.t > (bolik.shosh ? 14 : bolik.ms) ? new Promise(r => { let k = 0; const q = () => { if (k++) return; bolik.t = performance.now(); r(); }; requestAnimationFrame(() => setTimeout(q)); setTimeout(q, 250); }) : null;
export async function bytes(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
  if (!r.body) { const b = new Uint8Array(await r.arrayBuffer()); prog.got += b.length; prog.cb && prog.cb(); return b; }
  const rd = r.body.getReader(); const parts = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; prog.got += value.length; prog.cb && prog.cb(); }
  const o = new Uint8Array(n); let k = 0; for (const p of parts) { o.set(p, k); k += p.length; } return o;
}
// fayl darrov yuklanadi, rasm esa kerak bo'lganda ochiladi (telefon xotirasi uchun)
export async function lazy(url) { const b = await bytes(url); return { open: () => image(url, b) }; }
export async function image(url, b0) {
  const b = b0 ?? await bytes(url); const t = url.endsWith('.webp') ? 'image/webp' : url.endsWith('.png') ? 'image/png' : 'image/jpeg';
  const blob = new Blob([b], { type: t });
  if (typeof createImageBitmap === 'function') { try { return await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); } catch (e) { try { return await createImageBitmap(blob); } catch (e2) { /* pastga */ } } }
  return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(blob); });
}
export async function decodePNG(url) {
  const b = await bytes(url), dv = new DataView(b.buffer, b.byteOffset, b.length); let p = 8, W = 0, H = 0, bd = 8, ct = 0; const id = [];
  while (p < b.length) { const n = dv.getUint32(p), t = String.fromCharCode(b[p + 4], b[p + 5], b[p + 6], b[p + 7]), q = p + 8;
    if (t === 'IHDR') { W = dv.getUint32(q); H = dv.getUint32(q + 4); bd = b[q + 8]; ct = b[q + 9]; } else if (t === 'IDAT') id.push(b.subarray(q, q + n)); p = q + n + 4; }
  // ochish ham bo'lak-bo'lak beriladi: brauzer uni asosiy oqimda bajaradi
  const ds = new DecompressionStream('deflate'), wr = ds.writable.getWriter(), chiq = new Response(ds.readable).arrayBuffer(), qd = bolik.ms ? 49152 : 1 << 20; const ber = (async () => { for (const c of id) for (let i = 0; i < c.length; i += qd) { const p = nafas(); if (p) await p; await wr.write(c.subarray(i, i + qd)); } await wr.close(); })(); ber.catch(() => { }); const raw = new Uint8Array(await chiq); await ber;
  const ch = ct === 0 ? 1 : ct === 2 ? 3 : 4, bpp = ch * bd / 8, st = W * bpp, o = new Uint8Array(st * H);
  for (let y = 0; y < H; y++) { if (!(y & 15)) { const p = nafas(); if (p) await p; } const f = raw[y * (st + 1)], s = y * (st + 1) + 1, d = y * st, u = d - st;
    if (f === 0) o.set(raw.subarray(s, s + st), d);
    else if (f === 1) { for (let i = 0; i < st; i++) o[d + i] = raw[s + i] + (i >= bpp ? o[d + i - bpp] : 0); }
    else if (f === 2) { for (let i = 0; i < st; i++) o[d + i] = raw[s + i] + (y ? o[u + i] : 0); }
    else if (f === 3) { for (let i = 0; i < st; i++) o[d + i] = raw[s + i] + (((i >= bpp ? o[d + i - bpp] : 0) + (y ? o[u + i] : 0)) >> 1); }
    else for (let i = 0; i < st; i++) { const a = i >= bpp ? o[d + i - bpp] : 0, bb = y ? o[u + i] : 0, c = i >= bpp && y ? o[u + i - bpp] : 0, pp = a + bb - c, pa = Math.abs(pp - a), pb = Math.abs(pp - bb), pc = Math.abs(pp - c); o[d + i] = raw[s + i] + (pa <= pb && pa <= pc ? a : pb <= pc ? bb : c); }
  }
  return { W, H, bd, ch, data: o };
}
const TA = { float32: Float32Array, int32: Int32Array, uint32: Uint32Array, int16: Int16Array, uint16: Uint16Array, int8: Int8Array, uint8: Uint8Array };
export async function unpack(url) {
  const { data } = await decodePNG(url); const n = new DataView(data.buffer).getUint32(0, true); const h = JSON.parse(new TextDecoder().decode(data.subarray(4, 4 + n))); const base = 4 + n, out = { meta: h.m };
  for (const a of h.a) { { const p = nafas(); if (p) await p; } const T = TA[a.t], k = T.BYTES_PER_ELEMENT, src = data.subarray(base + a.o, base + a.o + a.b); if (k === 1) { out[a.n] = new T(src.slice().buffer); continue; }
    const m = a.b / k, d = new Uint8Array(a.b); for (let j = 0; j < k; j++) { if (m > 60000) { const p = nafas(); if (p) await p; } const o = j * m; for (let i = 0; i < m; i++) d[i * k + j] = src[o + i]; } out[a.n] = new T(d.buffer); }
  return out;
}
export const N = 2048, C = 4, HALF = 4096;
// daraxt tojining 16 balandlik qatlamidagi radiusi (veg.png modeli bo'yicha)
export const tojlar = m => m.meta.models.map(md => { const [vo, vc] = md.l[0], B = Array.from({ length: 16 }, () => []); for (let i = vo; i < vo + vc; i++) B[Math.max(0, Math.min(15, (m.p[i * 4 + 1] / 32767 * md.s / md.h * 16) | 0))].push(Math.hypot(m.p[i * 4], m.p[i * 4 + 2]) / 32767 * md.s); return { h: md.h, r: B.map(b => { b.sort((p, q) => p - q); return b.length ? b[(b.length * .95) | 0] : 0; }) }; });
// toj yo'l ustidagi bo'shliqqa (3,4 m gacha) necha metr kirib turibdi. Ko'prik tagida o'sgan daraxt taxtani teshib chiqsa ham shu yerda bilinadi
export function tojYolda(W, T, x, z, y, s) { let pen = -9, kop = 0, sh = 0; for (const yh of [undefined, y + 1]) { const o = W.road(x, z, yh, {}); if (o.r < 0 || o.e > 9 * s) continue; const br = W.rf[o.a] & 1, d = o.y + o.s * o.bk, c = W.R[o.r].c; for (let q = 0; q < 16; q++) { const a = y + T.h * s * q / 16, b = a + T.h * s / 16; if (b < d + (br ? -.9 : .4) || a > d + 3.4 || !T.r[q]) continue; const k = T.r[q] * s - o.e; if (k > pen) { pen = k; kop = br; sh = c === 3 || c === 4; } } } return pen > (kop ? .1 : sh ? 1.4 : .8); } // shahar ko'chasida qator daraxtlar piyodalar yo'lagida turadi: chegara kengroq
const cl = (v, a, b) => v < a ? a : v > b ? b : v;
export const ss = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export class World {
  async load(base) {
    const [hp, rd, vp] = await Promise.all([decodePNG(base + 'height.png'), unpack(base + 'roads.png'), decodePNG(base + 'vista.png')]);
    const m = this.meta = rd.meta; this.H = new Float32Array(N * N); const d = hp.data, H = this.H;
    for (let i = 0; i < N * N; i++) { const q = ((d[i * 2] << 8) | d[i * 2 + 1]) / 65535; H[i] = m.HMIN + q * q * m.HR; }
    this.VN = vp.W; this.V = new Float32Array(vp.W * vp.H); for (let i = 0; i < this.V.length; i++) { const q = ((vp.data[i * 2] << 8) | vp.data[i * 2 + 1]) / 65535; this.V[i] = q * q * m.VR; }
    this.roads(rd); this.detail(); this.pyramid(); return this;
  }
  h4(i, j) { return this.H[cl(j, 0, N - 1) * N + cl(i, 0, N - 1)]; }
  hBase(x, z) { // Catmull-Rom, GPU bilan bir xil
    let fx = (x + HALF) / C - .5, fz = (z + HALF) / C - .5; const i = Math.floor(fx), j = Math.floor(fz); fx -= i; fz -= j;
    const w = t => { const t2 = t * t, t3 = t2 * t; return [-.5 * t3 + t2 - .5 * t, 1.5 * t3 - 2.5 * t2 + 1, -1.5 * t3 + 2 * t2 + .5 * t, .5 * t3 - .5 * t2]; }; const a = w(fx), b = w(fz); let s = 0;
    for (let y = 0; y < 4; y++) { let r = 0; for (let k = 0; k < 4; k++) r += this.h4(i + k - 1, j + y - 1) * a[k]; s += r * b[y]; } return s;
  }
  hFast(x, z) { let fx = (x + HALF) / C - .5, fz = (z + HALF) / C - .5; const i = Math.floor(fx), j = Math.floor(fz); fx -= i; fz -= j; return (this.h4(i, j) * (1 - fx) + this.h4(i + 1, j) * fx) * (1 - fz) + (this.h4(i, j + 1) * (1 - fx) + this.h4(i + 1, j + 1) * fx) * fz; }
  detail() { // 256x256 plitkali shovqin: r balandlik, g makro ohang
    const S = 256, a = new Float32Array(S * S), b = new Float32Array(S * S); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    const lay = (o, f, amp) => { const g = new Float32Array(f * f); for (let i = 0; i < f * f; i++) g[i] = rnd(); for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { let u = x / S * f, v = y / S * f; const i = u | 0, j = v | 0; u -= i; v -= j; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); const p = g[j % f * f + i % f], q = g[j % f * f + (i + 1) % f], r = g[(j + 1) % f * f + i % f], s = g[(j + 1) % f * f + (i + 1) % f]; o[y * S + x] += amp * ((p + (q - p) * u) * (1 - v) + (r + (s - r) * u) * v); } };
    lay(a, 8, .34); lay(a, 19, .30); lay(a, 41, .20); lay(a, 83, .10); lay(a, 128, .06); lay(b, 5, .4); lay(b, 11, .28); lay(b, 23, .18); lay(b, 53, .14);
    const nm = o => { let lo = 1e9, hi = -1e9; for (const v of o) { if (v < lo) lo = v; if (v > hi) hi = v; } for (let i = 0; i < o.length; i++) o[i] = (o[i] - lo) / (hi - lo); }; nm(a); nm(b);
    this.detTex = new Uint8Array(S * S * 4); for (let i = 0; i < S * S; i++) { this.detTex[i * 4] = a[i] * 255; this.detTex[i * 4 + 1] = b[i] * 255; const x = i % S, y = (i / S) | 0, gx = (a[y * S + (x + 1) % S] - a[y * S + (x + S - 1) % S]) / .75, gy = (a[((y + 1) % S) * S + x] - a[((y + S - 1) % S) * S + x]) / .75; this.detTex[i * 4 + 2] = cl(127.5 + gx / .9 * 255, 0, 255); this.detTex[i * 4 + 3] = cl(127.5 + gy / .9 * 255, 0, 255); }
  }
  det(x, z) { const S = 256; let u = x / 96 * S - .5, v = z / 96 * S - .5; const i = Math.floor(u), j = Math.floor(v); u -= i; v -= j; const g = (a, b) => this.detTex[(((b % S) + S) % S * S + ((a % S) + S) % S) * 4] / 255; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v - .5; }
  terr(x, z, e) { if (e === undefined) e = this.edge(x, z); const F = this.flat; if (F && e > 1) for (let i = 0; i < F.length; i++) { const f = F[i], dx = x - f.x, dz = z - f.z, u = Math.abs(dx * f.c - dz * f.s) - f.hx, v = Math.abs(dx * f.s + dz * f.c) - f.hz; if (u > 14 || v > 14) continue; e = Math.min(e, 1 + (u > 0 && v > 0 ? Math.hypot(u, v) : Math.max(0, u, v))); } return this.hBase(x, z) + this.det(x, z) * .62 * ss(3.2, 13.4, e); }
  pyramid() { // tugunlar uchun min/max
    this.mm = []; let n = N / 8, lo = new Float32Array(n * n).fill(1e9), hi = new Float32Array(n * n).fill(-1e9);
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = (j >> 3) * n + (i >> 3), h = this.H[j * N + i]; if (h < lo[k]) lo[k] = h; if (h > hi[k]) hi[k] = h; } this.mm.push([n, lo, hi]);
    while (n > 1) { const m = n / 2, a = new Float32Array(m * m).fill(1e9), b = new Float32Array(m * m).fill(-1e9); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = (j >> 1) * m + (i >> 1), q = j * n + i; if (lo[q] < a[k]) a[k] = lo[q]; if (hi[q] > b[k]) b[k] = hi[q]; } n = m; lo = a; hi = b; this.mm.push([n, lo, hi]); }
  }
  roads(rd) {
    const n = rd.x.length; const cum = (a, s) => { const o = new Float32Array(n); let v = 0; for (let i = 0; i < n; i++) { v += a[i]; o[i] = v / s; } return o; };
    this.rx = cum(rd.x, 100); this.ry = cum(rd.y, 200); this.rz = cum(rd.z, 100); this.rb = Float32Array.from(rd.b, v => v / 2000); this.rf = rd.f; this.rj = rd.j; this.R = rd.meta.roads;
    this.rn = new Float32Array(n * 2); this.rid = new Uint8Array(n); this.rd = new Float32Array(n); this.rk = new Float32Array(n);
    this.R.forEach((r, k) => { let d = 0; r.id = k; for (let i = 0; i < r.l; i++) { const q = r.o + i, a = r.o + (r.loop ? (i - 1 + r.l) % r.l : Math.max(0, i - 1)), b = r.o + (r.loop ? (i + 1) % r.l : Math.min(r.l - 1, i + 1)); let tx = this.rx[b] - this.rx[a], tz = this.rz[b] - this.rz[a]; const L = Math.hypot(tx, tz) || 1; tx /= L; tz /= L; this.rn[q * 2] = -tz; this.rn[q * 2 + 1] = tx; this.rid[q] = k; if (i) d += Math.hypot(this.rx[q] - this.rx[q - 1], this.rz[q] - this.rz[q - 1]); this.rd[q] = d; } r.len = d + (r.loop ? Math.hypot(this.rx[r.o] - this.rx[r.o + r.l - 1], this.rz[r.o] - this.rz[r.o + r.l - 1]) : 0);
      for (let i = 0; i < r.l; i++) { const g = k => r.o + (r.loop ? (k + r.l * 4) % r.l : cl(k, 0, r.l - 1)); const a = g(i - 2), b = g(i + 2); const c = this.rn[a * 2] * this.rn[b * 2 + 1] - this.rn[a * 2 + 1] * this.rn[b * 2]; this.rk[r.o + i] = c / 16; } });
    const G = 256, cs = 32, cells = Array.from({ length: G * G }, () => null); this.G = G; this.cells = cells;
    for (const r of this.R) { const m = r.loop ? r.l : r.l - 1; for (let i = 0; i < m; i++) { const a = r.o + i, b = r.o + (i + 1) % r.l, R = r.w + 9; const x0 = Math.min(this.rx[a], this.rx[b]) - R, x1 = Math.max(this.rx[a], this.rx[b]) + R, z0 = Math.min(this.rz[a], this.rz[b]) - R, z1 = Math.max(this.rz[a], this.rz[b]) + R; for (let j = Math.floor((z0 + HALF) / cs); j <= Math.floor((z1 + HALF) / cs); j++) for (let k = Math.floor((x0 + HALF) / cs); k <= Math.floor((x1 + HALF) / cs); k++) if (j >= 0 && k >= 0 && j < G && k < G) (cells[j * G + k] ||= []).push(a, b); } }
    this.join(); this.tut();
    this.rvx = Float32Array.from(rd.rx, v => v / 10); this.rvz = Float32Array.from(rd.rz, v => v / 10); this.rvy = Float32Array.from(rd.ry, v => v / 200); this.rvw = Float32Array.from(rd.rw, v => v / 20);
  }
  // xaritada belgilanmagan chorrahalar: yo'l o'zini kesib o'tgan yoki uchi boshqa yo'l chetiga taqalgan joy. Chiziqlar, ustunchalar va yo'l yelkasi rj ga qarab kesiladi
  tut() {
    const J = this.rj; for (const r of this.R) { const L = []; for (let i = 0; i < r.l; i++) { const k = r.o + i, u = !r.loop && (i === 0 || i === r.l - 1); if (J[k] && this.other(this.rx[k], this.rz[k], r.id, this.ry[k], k) < (u ? 1.5 : 0)) L.push(i); }
      for (const i of L) for (let d = -62; d <= 62; d++) { const j = r.loop ? (i + d + r.l) % r.l : i + d; if (j >= 0 && j < r.l) J[r.o + j] = Math.min(J[r.o + j], Math.abs(d) * 4); } }
  }
  // chorrahalar: past toifali yo'l yuzasi asosiy yo'l tekisligiga silliq ulanadi (zinapoya bo'lmasligi uchun)
  join() {
    const PR = [0, 3, 5, 1, 4, 6, 8, -1], R = this.R, X = this.rx, Y = this.ry, Z = this.rz, B = this.rb, Nn = this.rn, rank = R.map((r, i) => PR[r.c] * 100 + i), ord = R.map((r, i) => i).sort((a, b) => rank[a] - rank[b]); const o = {};
    const q = (x, z, y, rk, self) => { const i = Math.floor((x + HALF) / 32), j = Math.floor((z + HALF) / 32); o.e = 99; if (i < 0 || j < 0 || i >= this.G || j >= this.G) return o; const c = this.cells[j * this.G + i]; if (!c) return o; for (let k = 0; k < c.length; k += 2) { const a = c[k], b = c[k + 1], id = this.rid[a]; if (rank[id] >= rk && !(rank[id] === rk && a < self - 25 && !(R[id].loop && self - a > R[id].l - 25))) continue; const ax = X[a], az = Z[a], bx = X[b] - ax, bz = Z[b] - az, L = Math.hypot(bx, bz) + 1e-9, t = cl(((x - ax) * bx + (z - az) * bz) / (L * L), 0, 1), e = Math.hypot(x - ax - bx * t, z - az - bz * t) - R[id].w; if (e >= o.e || Math.abs(Y[a] - y) > 2.4) continue; const nx = -bz / L, nz = bx / L, s = (x - ax - bx * t) * nx + (z - az - bz * t) * nz; o.e = e; o.bk = B[a] + (B[b] - B[a]) * t; o.gr = (Y[b] - Y[a]) / L; o.y = Y[a] + (Y[b] - Y[a]) * t + s * o.bk; o.nx = nx; o.nz = nz; o.tx = bx / L; o.tz = bz / L; } return o; };
    for (const id of ord) { const r = R[id], n = r.l, dy = new Float32Array(n), db = new Float32Array(n), on = new Uint8Array(n); let any = false; for (let i = 0; i < n; i++) { const k = r.o + i; q(X[k], Z[k], Y[k], rank[id], k); if (o.e < .6) { on[i] = 1; any = true; dy[i] = o.y - Y[k]; const mx = Nn[k * 2], mz = Nn[k * 2 + 1]; db[i] = o.bk * (o.nx * mx + o.nz * mz) + o.gr * (o.tx * mx + o.tz * mz) - B[k]; } } if (!any) continue;
      const SY = new Float32Array(n), SB = new Float32Array(n), SW = new Float32Array(n); for (const dir of [1, -1]) { let la = -1, ld = 0; const m = r.loop ? n * 2 : n; for (let u = 0; u < m; u++) { const i = dir > 0 ? u % n : (m - 1 - u) % n; if (on[i]) { la = i; ld = 0; continue; } if (la < 0) continue; ld += 4; const L = Math.max(28, Math.min(80, Math.abs(dy[la]) / .018)); if (ld >= L || (r.loop && u < n)) { if (ld >= L) la = -1; continue; } const w = 1 - ss(0, L, ld); SY[i] += dy[la] * w; SB[i] += db[la] * w; SW[i] += w; } }
      for (let i = 0; i < n; i++) { const k = r.o + i; if (on[i]) { Y[k] += dy[i]; B[k] += db[i]; } else if (SW[i] > 0) { const d = Math.max(1, SW[i]); Y[k] += SY[i] / d; B[k] += SB[i] / d; } } }
  }
  // eng yaqin yo'l (yh: balandlik bo'yicha maslahat — ko'priklar uchun)
  road(x, z, yh, out = {}) {
    const i = Math.floor((x + HALF) / 32), j = Math.floor((z + HALF) / 32); out.e = 99; out.r = -1; if (i < 0 || j < 0 || i >= this.G || j >= this.G) return out; const c = this.cells[j * this.G + i]; if (!c) return out;
    const X = this.rx, Z = this.rz; let be = 99;
    for (let k = 0; k < c.length; k += 2) { const a = c[k], b = c[k + 1], ax = X[a], az = Z[a], bx = X[b] - ax, bz = Z[b] - az; const l2 = bx * bx + bz * bz + 1e-9, t0 = ((x - ax) * bx + (z - az) * bz) / l2, t = cl(t0, 0, 1), px = ax + bx * t, pz = az + bz * t, d = Math.sqrt((x - px) * (x - px) + (z - pz) * (z - pz)), R = this.R[this.rid[a]]; let e = d - R.w; if (t0 !== t && !R.loop) { const q = t0 < 0 ? a - R.o : R.o + R.l - 1 - b; if (q < 5) { const u = t0 < 0 ? R.o : R.o + R.l - 2, tx = X[u + 1] - X[u], tz = Z[u + 1] - Z[u], w = t0 < 0 ? u : u + 1, o = ((x - X[w]) * tx + (z - Z[w]) * tz) / Math.hypot(tx, tz) * (t0 < 0 ? -1 : 1); if (o > 0) e = Math.max(e, o - .3); } }
      if (e < be) { const y = this.ry[a] + (this.ry[b] - this.ry[a]) * t; if (yh !== undefined && e < 8 && y > yh + 2.2) continue; be = e; out.e = e; out.r = this.rid[a]; out.a = a; out.b = b; out.t = t; out.y = y; const nx = this.rn[a * 2] * (1 - t) + this.rn[b * 2] * t, nz = this.rn[a * 2 + 1] * (1 - t) + this.rn[b * 2 + 1] * t; out.s = (x - px) * nx + (z - pz) * nz; out.nx = nx; out.nz = nz; out.bk = this.rb[a] * (1 - t) + this.rb[b] * t; } }
    return out;
  }
  // boshqa yo'l chetigacha masofa (chorrahalarda kesish uchun). self berilsa, shu yo'lning o'zini kesib o'tgan uzoq qismi ham hisobga olinadi
  other(x, z, ex, yh, self = -1) { const i = Math.floor((x + HALF) / 32), j = Math.floor((z + HALF) / 32); if (i < 0 || j < 0 || i >= this.G || j >= this.G) return 20; const c = this.cells[j * this.G + i]; if (!c) return 20; let be = 20; const X = this.rx, Z = this.rz; for (let k = 0; k < c.length; k += 2) { const a = c[k]; if (this.rid[a] === ex) { if (self < 0) continue; const r = this.R[ex], d = Math.abs(a - self); if (d < 30 || (r.loop && r.l - d < 30)) continue; } const b = c[k + 1]; if (Math.abs(this.ry[a] - yh) > 2.5) continue; const ax = X[a], az = Z[a], bx = X[b] - ax, bz = Z[b] - az, t = cl(((x - ax) * bx + (z - az) * bz) / (bx * bx + bz * bz + 1e-9), 0, 1), e = Math.hypot(x - ax - bx * t, z - az - bz * t) - this.R[this.rid[a]].w; if (e < be) be = e; } return be; }
  edge(x, z) { return this.road(x, z, undefined, this._e ||= {}).e; }
  // tramplinlar (yog'och): yer balandligi ustiga qo'shiladi
  // tekis maydonlar (plitka yotqizilgan joylar): katakchalar bo'yicha izlash
  slab(x, z, hx, hz, a, y) { const c = Math.cos(a), s = Math.sin(a), q = { x, z, hx, hz, c, s, y }, e = Math.hypot(hx, hz); this.sq ||= new Map(); for (let i = Math.floor((x - e + HALF) / 64); i <= (x + e + HALF) / 64; i++) for (let j = Math.floor((z - e + HALF) / 64); j <= (z + e + HALF) / 64; j++) { const cx = (i + .5) * 64 - HALF - x, cz = (j + .5) * 64 - HALF - z; if (Math.abs(cx * c - cz * s) > hx + 46 || Math.abs(cx * s + cz * c) > hz + 46) continue; const k = i * 256 + j; let l = this.sq.get(k); if (!l) this.sq.set(k, l = []); l.push(q); } return q; }
  ground(x, z, yh, out = {}) { this.ground0(x, z, yh, out); out.slab = 0; const Sq = this.sq; if (Sq) { const l = Sq.get(Math.floor((x + HALF) / 64) * 256 + Math.floor((z + HALF) / 64)); if (l) for (let i = 0; i < l.length; i++) { const q = l[i], dx = x - q.x, dz = z - q.z; if (q.y > out.h && Math.abs(dx * q.c - dz * q.s) <= q.hx && Math.abs(dx * q.s + dz * q.c) <= q.hz && (yh === undefined || q.y < yh + 1.6)) { out.h = q.y; out.on = true; out.slab = 1; } } } const L = this.ramps; if (L) for (let i = 0; i < L.length; i++) { const r = L[i], dx = x - r.x, dz = z - r.z; if (dx * dx + dz * dz > 380) continue; const a = dx * r.c + dz * r.s, b = -dx * r.s + dz * r.c; if (a < 0 || a > r.l || Math.abs(b) > r.w) continue; const h = r.y + r.h * a / r.l * (.25 + .75 * a / r.l); if (h > out.h && (yh === undefined || h < yh + 1.6)) { out.h = h; out.on = true; out.ramp = 1; } } return out; }
  // fizika va mesh uchun yagona yer balandligi
  ground0(x, z, yh, out = {}) {
    const r = this.road(x, z, yh, out); if (r.r < 0 || r.e > 5.5) { out.h = this.terr(x, z, r.e); out.on = false; return out; }
    const R = this.R[r.r], sg = Math.abs(r.s); let y = r.y + r.s * r.bk; const br = this.rf[r.a] & 1; const walk = (R.c === 3 || R.c === 4) && this.rj[r.a] > 6;
    if (walk && r.e > 0 && r.e < 3.6) y += .14 * ss(0, .12, r.e); if (br && r.e < 1.2) { out.h = y; out.on = r.e <= 0; return out; }
    if (r.e <= (walk ? 3.6 : .9)) { out.h = y; out.on = r.e <= 0.05; return out; }
    const t = this.terr(x, z, r.e), k = ss(walk ? 3.6 : .9, walk ? 5.5 : 5.2, r.e); if (br) { out.h = t; out.on = false; return out; } out.h = y + (t - y) * k; out.on = false; return out;
  }
}
