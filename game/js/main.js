// KARVON — ishga tushirish: yuklash, dunyoni yig'ish, kadr tartibi, sifatni qurilmaga moslash
import { T, U, R, init, imgTex, imgPixels, GLArray, Q, TIER, setTier, caps, Pass, warm, sahna } from './gfx.js'; import { siq, siqTayyor } from './siqish.js';
import * as D from './data.js';
import { Sky } from './sky.js'; import { Shadows, cast } from './shadows.js'; import { Terrain } from './terrain.js'; import { Post } from './post.js'; import { Roads, LMN } from './roads.js'; import { Veg, Grass } from './veg.js'; import { Water } from './water.js'; import { CarLib, CarEnv, PAINTS } from './car.js'; import { MODEL } from './mspec.js';
import { Ent, DT, surfaces, Statics, carCar } from './core.js'; import { Nav, Driver } from './nav.js'; import { Fx } from './fx.js'; import { CamRig } from './cam.js'; import { Input } from './input.js'; import { Build } from './build.js'; import { Lights } from './lights.js'; import { Salon } from './salon.js'; import { Game, places, EV, ZONES } from './game.js'; import { Parked } from './life.js';
import { UI } from './ui.js'; import { Atlas } from './map.js'; import { Marks } from './marks.js'; import { Cine } from './cine.js'; import { patCanvas } from './pattern.js'; import { Pace, Soat, guess, mobil } from './pace.js'; import { Taxta } from './taxta.js'; import { isit } from './isit.js'; import { Ustunlar } from './ustun.js'; import { Sound } from './audio.js';

const qs = new URLSearchParams(location.search), dbg = qs.has('dbg'), full = !dbg || qs.has('ui');
const cv = document.getElementById('c'), ui = new UI(), G = window.G = { canvas: cv };
// sahifaning yangi versiyasi chiqqanda o'yin holati shu orqali o'tadi
let issiq = null; try { window.claude?.hot?.ready?.(d => { issiq = d; }); } catch { }
const nap = () => new Promise(r => setTimeout(r, 0));
const step = async (p, t, f) => { ui.progress(p, t, f); await nap(); };

// tekislangan, o'tsiz joylar: [x, z, yarim eni, yarim bo'yi, burchak]
const FLATS = [[2170, 480, 640, 410, 6 * Math.PI / 180], [-2612, 325, 55, 59, 0], [-2518, 312, 17, 35, 0], [-150, 480, 68, 72, 0]];
const paint = (img, f) => { const c = Object.assign(document.createElement('canvas'), { width: img.width, height: img.height }), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0); f(x, img.width); return c; };
const flatRect = (c, k, f, d) => { c.save(); c.translate((f.x / 8192 + .5) * k, (f.z / 8192 + .5) * k); c.rotate(-f.a); const u = (f.hx + d) / 8192 * k, v = (f.hz + d) / 8192 * k; c.fillRect(-u, -v, u * 2, v * 2); c.restore(); };
const flatM1 = W => (c, k) => { c.globalCompositeOperation = 'multiply'; c.fillStyle = 'rgb(70,255,255)'; c.beginPath(); c.arc((-2620 / 8192 + .5) * k, (330 / 8192 + .5) * k, 318 / 8192 * k, 0, 7); c.fill(); c.fillStyle = 'rgb(0,255,255)'; for (const f of W.flat) flatRect(c, k, f, 0); };
const flatM3 = W => (c, k) => { c.globalCompositeOperation = 'darken'; for (const f of W.flat) for (let d = 13; d >= 0; d--) { c.fillStyle = `rgb(255,255,${Math.round((d + 1) / 32 * 255)})`; flatRect(c, k, f, d); } kopM3(W, c, k); };
// ko'prik uchlarida taxta yerga yaqin: o't taxtani teshib chiqmasin (yo'lgacha masofa niqobi ko'priklarni bilmaydi). Yer pastlagan sari niqob so'nadi
const kopM3 = (W, c, k) => { const u = v => (v / 8192 + .5) * k; for (const r of W.R) for (let i = 0; i < r.l - 1; i++) { const a = r.o + i, b = a + 1; if (!(W.rf[a] & 1 || W.rf[b] & 1)) continue; const x = (W.rx[a] + W.rx[b]) / 2, z = (W.rz[a] + W.rz[b]) / 2, o = Math.max(0, (W.ry[a] + W.ry[b]) / 2 - W.hBase(x, z) - 1) * 3; if (o > 9) continue; for (let d = 12; d >= 0; d--) { c.strokeStyle = `rgb(255,255,${Math.min(255, Math.round((d + o + .5) / 32 * 255))})`; c.lineWidth = (r.w + d) * 2 / 8192 * k; c.beginPath(); c.moveTo(u(x + (W.rx[a] - x) * 1.3), u(z + (W.rz[a] - z) * 1.3)); c.lineTo(u(x + (W.rx[b] - x) * 1.3), u(z + (W.rz[b] - z) * 1.3)); c.stroke(); } } };

// hamma fayllar birdan yuklanadi, jarayon haqiqiy baytlar bo'yicha ko'rsatiladi
function files(car) {
  const img = u => D.image(u), lz = u => D.lazy(u), q = n => Array.from({ length: n }, (_, i) => i), f = {};
  f.world = new D.World().load('data/'); f.masks = Promise.all(['m1.webp', 'm2.webp', 'm3.webp', 'vm.webp'].map(u => img('data/' + u))); f.info = D.bytes('tex/tex.json').then(b => JSON.parse(new TextDecoder().decode(b)));
  f.ground = Promise.all(q(18).map(i => i < 12 ? 't' + i : 'r' + (i - 12)).map(n => Promise.all([lz(`tex/${n}_a.webp`), lz(`tex/${n}_n.jpg`)]))); f.build = Promise.all(q(17).map(i => Promise.all([lz(`tex/a${i}_a.webp`), lz(`tex/a${i}_n.jpg`)]))); f.leaf = Promise.all([img('tex/leaf_a.webp'), img('tex/leaf_n.jpg')]);
  f.veg = new Veg(); f.vegL = f.world.then(W => f.veg.load('data/', W)); const L = new CarLib(), l0 = L.load('data/'); f.cars = Promise.all([l0, L.need(MODEL[car] ? car : 'm4').catch(() => L.need('m4')), /* bosh ekranda yonida yuradigan mashina */ L.need('r8').catch(() => { })]).then(() => L); f.all = Promise.all([f.world, f.masks, f.info, f.ground, f.build, f.leaf, f.vegL, f.cars]); f.all.catch(() => { }); return f;
}

// qatlamlarni navbat bilan ochib, videoxotiraga o'tkazib, darrov bo'shatish
async function ochish(L, A, N) { const k = Q.i ? 4 : 2; for (let i = 0; i < L.length; i += k) { await Promise.all(L.slice(i, i + k).map(async (o, j) => { const [a, n] = await Promise.all(o.map(z => z.open())); A.put(i + j, a); N.put(i + j, n); a.close?.(); n.close?.(); })); for (let j = i; j < Math.min(i + k, L.length); j++) L[j] = null; await nap(); } }
// Videokartani haqiqiy kadr bilan o'lchash: eng og'ir manzarada (kechki shahar) ikki xil ichki o'lchamda ketma-ket kadrlar chiziladi,
// shundan daraja va o'lcham tanlanadi. Yuklash pardasi ortida bajariladi, taxmin faqat boshlanish nuqtasi.
async function sozlash() {
  const av = G.game.sv.d.set.tier < 0, kut = () => new Promise(requestAnimationFrame), sc = q => { G.scale = q; resize(); }; if (/swiftshader|llvmpipe|software|basic render/i.test(caps.gpu || '')) { if (av) sc(lim().min); for (let i = 0; i < 3; i++) { frame(1 / 60); await kut(); } return [[Q.i, -1]]; }
  const gl = R.getContext(), px = new Uint8Array(4), paket = n => { const a = performance.now(); for (let i = 0; i < n; i++) frame(1 / 60); R.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return (performance.now() - a) / n; };
  // avval qizdirish: birinchi kadrlarda shader yig'iladi, videokarta esa to'liq tezligiga sekin chiqadi
  const olch = async () => { const t = performance.now(); let m = 0; for (let k = 0; k < 3 || performance.now() - t < 280; k++) { m = paket(1); await kut(); if (k && m > 260) return m; } const n = Math.min(8, Math.max(2, Math.round(80 / m))); let b = 1e9; for (let i = 0; i < 3; i++) { b = Math.min(b, paket(n)); await kut(); } return b; };
  const cine = G.cine, tk = cine.tick, A = G.game.at('cN2', .7), L = [], Z = caps.timer ? 1 : .78 /* ketma-ket o'lchovda karta eng yuqori chastotada ishlaydi, haydashda pastroq: soati yopiq brauzerda (Safari) zaxira ko'proq */; cine.tick = () => { G.view(A.x, A.y + 2.6, A.z, A.x + A.nz * 60, A.y + 6, A.z - A.nx * 60); return true; }; const t0 = G.sky.t; G.sky.t = 19.4; G.sky.render(true); let s = 0;
  try {
    for (let t = 0, up = 0; t < 4; t++) {
      const l = lim(); sc(l.df); const a = await olch(); sc(l.lo); const b = await olch(), p = Math.max(1e-3, (a - b) / (l.df ** 2 - l.lo ** 2)), f = b - p * l.lo ** 2; L.push([Q.i, +a.toFixed(1), +b.toFixed(1)]); s = Math.sqrt(Math.min(l.hi ** 2, Math.max(l.lo ** 2, (13 * Z - f) / p))); if (!av) { if (b > 13 * Z && Q.y < 3) { yuk(Q.y + 1); continue; } break; }
      if (Q.i > 0 && b > [0, 23, 15.5, 14.5][Q.i] * Z) { applyTier(Q.i - 1, true); await warm(G.scene, G.cam, cast, G.fx.rs); if (up) { sc(lim().df); s = G.scale; break; } continue; }
      if (!t && Q.i < 3 && a < 7.5 * Z && b < 5.5 * Z && !mobil()) { up = 1; applyTier(Q.i + 1, true); await warm(G.scene, G.cam, cast, G.fx.rs); continue; } break;
    }
  } finally { cine.tick = tk; G.sky.t = t0; G.sky.update(0, G.cam.position); G.sky.render(true); G.post.first = true; G.post.fx.snap = 3; } if (s) sc(s); return L;
}

// videokarta sahifani uzib qo'ysa (videoxotira to'lishi, uyqudan qaytish): o'yin saqlanadi, xabar chiqadi, karta qaytishi bilan sahifa o'zi qayta ochiladi
function uzildi() {
  const g = G.game; if (!g?.me || document.getElementById('yuk') && !ui.yuk.classList.contains('off')) { ui.fail('GPU'); return; }
  let n = 1; try { const k = 'karvon.gl', L = JSON.parse(sessionStorage.getItem(k) || '[]').filter(t => Date.now() - t < 18e5); L.push(Date.now()); sessionStorage.setItem(k, JSON.stringify(L)); n = L.length; } catch { }
  const past = n > 1 && Q.i > 0; try { g.keep(); const s = g.sv.d; if (past) { if (s.set.tier >= 0) s.set.tier = Q.i - 1; else s.pf = { v: 3, q: Q.i - 1 }; delete s.yk; } g.sv.put(); g.sv.yubor(1); } catch (e) { console.warn(e); }
  G.au?.pauza(true); const f = () => location.reload(); ui.uzildi(past, f); if (n < 4) G.qaytdi = () => setTimeout(f, 700);
}
async function boot() {
  document.documentElement.style.setProperty('--ikat', `url(${patCanvas(8).toDataURL('image/jpeg', .9)})`); document.documentElement.style.setProperty('--sozana', `url(${patCanvas(9).toDataURL('image/jpeg', .9)})`);
  init(cv, { debug: dbg, keep: dbg }); cv.addEventListener('webglcontextlost', e => { e.preventDefault(); if (G.lost) return; G.lost = true; uzildi(); }); cv.addEventListener('webglcontextrestored', () => G.qaytdi?.());
  let sv = {}; try { sv = JSON.parse(localStorage.getItem('karvon.v1') || '{}') ?? {}; } catch { } { const n = qs.has('q') ? +qs.get('q') : sv.set?.tier >= 0 && 'chiq' in sv.set ? sv.set.tier : sv.pf?.v === 3 && TIER[sv.pf.q] ? sv.pf.q : guess(caps); setTier(n, !dbg && sv.pf?.v === 3 && sv.yk?.[0] === n ? Math.min(4, Math.max(0, sv.yk[1] | 0)) : +(qs.get('y') || 0)); }
  // ---- fayllar (0..80%) ----
  const MB = b => (b / 1048576).toFixed(1).replace('.', ','); D.prog.need = 31.9e6; // bitta model mashina doim birga yuklanadi: uning videokarta dasturlari ham parda ortida tayyor bo'ladi
  D.prog.cb = () => { const p = Math.min(1, D.prog.got / D.prog.need); ui.progress(p * .8, 0, `${MB(D.prog.got)} MB`); };
  const F = files(sv.car), W = await F.world, [m1, m2, m3, vm] = await F.masks, info = await F.info; W.flat = FLATS.map(([x, z, hx, hz, a]) => ({ x, z, hx, hz, a, c: Math.cos(a), s: Math.sin(a) }));
  const p1 = paint(m1, flatM1(W)), p3 = paint(m3, flatM3(W)); const M12 = new GLArray(2, m1.width, 4); M12.put(0, p1); M12.put(1, m2); M12.done(); U.uM12.value = M12.tex; U.uM3.value = imgTex(p3, { mips: true });
  const sq = !dbg || qs.get('siq') !== '0'; if (sq) siqTayyor(); const TS = Q.i ? 1024 : 512, GT = await F.ground, TA = new GLArray(18, TS, Q.aniso), TN = new GLArray(18, TS, Q.aniso); await ochish(GT, TA, TN); F.ground = null; for (let i = 0; i < 18; i++) U.uTM.value[i].fromArray((i < 12 ? info.t[i] : info.r[i - 12]).mean); TA.done(); TN.done(); if (sq) caps.siq = await siq(TA, TN, nap); U.uTA.value = TA.tex; U.uTN.value = TN.tex;
  U.uLamp.value = new T.DataTexture(new Uint8Array(4), 1, 1); U.uLamp.value.needsUpdate = true;
  await F.all; D.prog.cb = null; await step(.82, 'Relyef va yo‘llar', '');
  // ---- dunyoni yig'ish ----
  const scene = sahna(), cam = new T.PerspectiveCamera(62, 16 / 9, .3, 26000), fx = new Fx(scene), terr = new Terrain(W, scene); terr.vu.uVm.value = imgTex(vm, {}); const roads = new Roads(W, scene), sky = new Sky(); sky.update(0, cam.position); const sh = new Shadows(), post = new Post();
  const BA = new GLArray(17, 512, Q.aniso), BN = new GLArray(17, 512, Q.aniso), BT = await F.build, [la, ln] = await F.leaf; await ochish(BT, BA, BN); F.build = F.leaf = F.all = null; BA.done(); BN.done(); if (sq) caps.siqB = await siq(BA, BN, nap); const tex = { la: imgTex(la, { mips: true, aniso: Q.aniso }), ln: imgTex(ln, { mips: true }), ba: BA.tex, bn: BN.tex };
  await step(.85, 'Shaharlar qurilmoqda'); const nav = new Nav(W), veg = F.veg, statics = new Statics(); places(W, nav); const bld = await new Build(W, scene, statics, veg).init(tex), lit = new Lights(scene, bld);
  await step(.89, 'Daraxtlar ekilmoqda'); veg.build(scene, tex, statics); const grass = new Grass(scene), water = new Water(W, scene); cast.userData.pre = (c, ce, r) => { veg.cascade(c, ce, r); bld.ch.cascade(c, ce, r); }; const px1 = imgPixels(p1), px2 = imgPixels(m2); grass.xarita(W, px1, px2, imgPixels(p3), m1.width, p3.width); surfaces(W, px1, px2, m1.width, (x, z) => water.at(x, z));
  await step(.91, 'Mashinalar tayyorlanmoqda'); const lib = await F.cars, parked = new Parked(lib, scene, bld.life.spots, PAINTS), env = new CarEnv(Q.i > 2 ? 256 : 160), cars = [], input = new Input(cv), rig = new CamRig(cam, W); rig.water = (x, z) => water.at(x, z); rig.clip = clipper(statics);
  Object.assign(G, { EV, ZONES, bld, lit, parked, places, lib, env, cars, Ent, Driver, nav, statics, fx, input, rig, ents: [], W, scene, cam, sky, sh, post, terr, roads, veg, grass, water, cast, T, U, R, D, Q, TIER, caps, tex, frame: 0, scale: .8, lim, view(x, y, z, tx, ty, tz) { cam.position.set(x, y, z); cam.lookAt(tx, ty, tz); }, step(dt = 1 / 60, n = 1) { for (let i = 0; i < n; i++) frame(dt); }, simulate, resize, applyTier, yuk, photoShot }); G.ust = new Ustunlar(G); veg.soat = () => G.ust.t;
  post.over = (...a) => fx.rain(...a); post.usti = (...a) => G.asbob?.chiz(...a); resize(); G.scale = lim().df; resize(); sky.render(true); G.view(-300, 90, 700, -40, 60, 200); { let rz = 0; const q = () => { clearTimeout(rz); rz = setTimeout(resize, 120); }, kuz = () => matchMedia(`(resolution: ${devicePixelRatio}dppx)`).addEventListener?.('change', () => { q(); kuz(); }, { once: true }); addEventListener('resize', q); kuz(); } /* oyna cho'zilayotganda nishonlar har qadamda qayta ochilmaydi; boshqa ekranga ko'chirilganda ham moslanadi */
  if (full) { await step(.93, 'Xarita chizilmoqda'); const atlas = G.atlas = new Atlas(W); await atlas.build(water, px1, px2, m1.width, statics, nap); await Promise.all(['800 40px Unbounded', '700 20px Onest'].map(f => document.fonts?.load?.(f))).catch(() => { }); const au = G.au = new Sound(G), game = new Game(G, ui, au); if (issiq?.s && (issiq.s.at ?? 0) > (game.sv.d.at ?? 0)) game.sv.merge(issiq.s); try { window.claude?.hot?.snapshot?.(() => { game.keep(); return { s: JSON.parse(JSON.stringify(game.sv.d)) }; }); } catch { } G.salon = new Salon(G); G.marks = new Marks(G); G.marks.setBirds(game.hq); G.cine = game.cine = new Cine(G, game); G.ui = ui; ui.bind(G, game, au, atlas); G.asbob = new Taxta(G, ui); G.tick = dt => { game.tick(dt); G.marks.update(dt, game); try { au.update(dt, game); } catch (e) { xato('ovoz', e); } }; G.uiTick = dt => ui.frame(dt); game.toTitle(); }
  if (G.game) await Promise.all(lib.qism.kerak(G.game.me.name, G.game.me.o.tn)).catch(e => console.warn(e)); await step(.96, 'Yorug‘lik sozlanmoqda'); if (!dbg || qs.has('isit')) { try { await warm(scene, cam, cast, fx.rs, ...(G.asbob ? [G.asbob.sc] : [])); let kk = 0; await isit(G, () => { ui.progress(.96 + .036 * (1 - Math.exp(-++kk / 14))); return nap(); }, !mobil()); } catch (e) { console.warn(e); } } ui.progress(1, 'Tayyor', ''); D.bolik.ms = 3;
  if (dbg) { G.ready = true; return; }
  G.pace = new Pace(G, () => G.game.sv.d.set.tier < 0); try { G.olchov = await sozlash(); } catch (e) { console.warn(e); } ui.show('bosh'); const gm = G.game; gm.sv.bulut(async () => { for (const b of gm.hq) if (gm.sv.d.hq.includes(b.i)) b.got = true; const n = gm.sv.d.car; await gm.kerak(n, 1); if (gm.mode === 'title' && gm.sv.d.car === n) { gm.setCar(n); gm.toTitle(); ui.E.bosh.on(); } }); setTimeout(() => gm.yukla(), 2500); ui.yuk.classList.add('off'); setTimeout(() => ui.yuk.remove(), 900);
  document.addEventListener('visibilitychange', () => { const g = G.game; if (document.hidden) { g.keep(); g.sv.yubor(1); if (g.live()) ui.show('pauza'); G.au.pauza(true); } else G.au.pauza(false); }); addEventListener('pagehide', () => { G.game.keep(); G.game.sv.yubor(1); }); let qt = 0; setInterval(() => { if (G.game.mode === 'free' && !document.hidden) { G.game.keep(); if (++qt === 4) G.game.sv.yubor(1); } }, 15000);
  const vaqt = new Soat(); let l = performance.now(); const loop = n => { requestAnimationFrame(loop); if (G.lost) return; const raw = (n - l) / 1000, dt = vaqt.qadam(raw); l = n; const c0 = performance.now(); G.pace.begin(); frame(dt); G.pace.end(raw, performance.now() - c0, c0); }; requestAnimationFrame(loop);
}

// ---- fizika: 120 Hz qat'iy qadam ----
// bir kadrdagi xato butun o'yinni qotirib qo'ymasin: bir marta yoziladi, rasm chizilaveradi
function xato(k, e) { const m = G.xatolar ??= {}; if (!m[k]) console.error('KARVON', k, e); m[k] = (m[k] ?? 0) + 1; }
function simulate(dt) {
  G.acc = (G.acc || 0) + dt; let n = 0; const E = G.ents, C = E.map(e => e.car);
  while (G.acc >= DT && n < 12) { G.acc -= DT; n++; G.tk = (G.tk || 0) + 1; for (const e of E) { if (e.drv && (G.tk & 1)) e.drv.update(DT * 2, C); e.step(DT); e.butun(); } for (let i = 0; i < C.length; i++) for (let j = i + 1; j < C.length; j++) carCar(C[i], C[j]); }
  if (n === 12) G.acc = 0; const a = G.acc / DT; for (const e of E) { e.butun(); e.sync(a, dt); G.fx.car(e.car, dt, G.cam.position, e.tw); } G.ust?.step(dt);
}
// kamera devor ichiga kirib qolmasligi uchun: nishondan kameragacha to'siq izlash
function clipper(S) {
  let id = 0; return (t, p) => { const dx = p.x - t.x, dy = p.y - t.y, dz = p.z - t.z, L = Math.hypot(dx, dz) || 1; let k = 1; id++; const seen = new Set(); const test = o => { if (seen.has(o)) return; seen.add(o); if (o.k === 2 || o.dead || o.t !== 1 || Math.min(o.hx, o.hz) < .35 && o.y1 - o.y0 < 1.4) return; const q = .28, ax = t.x - o.x, az = t.z - o.z, u0 = ax * o.c + az * o.s, v0 = -ax * o.s + az * o.c, du = dx * o.c + dz * o.s, dv = -dx * o.s + dz * o.c; let a = 0, b = k; for (const [s, d, h] of [[u0, du, o.hx + q], [v0, dv, o.hz + q]]) { if (Math.abs(d) < 1e-6) { if (Math.abs(s) > h) return; continue; } let e = (-h - s) / d, f = (h - s) / d; if (e > f) [e, f] = [f, e]; a = Math.max(a, e); b = Math.min(b, f); if (a > b) return; } if (a <= .02) return; const y = t.y + dy * a; if (y > o.y1 + .15 || y < o.y0 - .1) return; k = Math.min(k, a); }; for (const f of [.35, .7, 1]) S.near(t.x + dx * f, t.z + dz * f, test); G.ck = k < (G.ck ?? 1) ? k : (G.ck ?? 1) + (k - (G.ck ?? 1)) * .08; if (G.ck < .995) { const m = Math.max(G.ck - .15 / L, .22); p.x = t.x + dx * m; p.z = t.z + dz * m; p.y = t.y + dy * m + (1 - m) * .35; } };
}
// ---- chiroqlar va o'tdagi izlar ----
// quvuvchi kamera boshqa mashinaning ichiga yoki kapoti ustiga tushib qolsa (start, tirband), o'sha mashina vaqtincha chizilmaydi
function yashir() { const c = G.cam.position, on = !G.cineOn && !G.noRig; for (const o of G.ents) { if (o === G.me) continue; let h = false; if (on) { const M = o.M, x = c.x - o.p[0], y = c.y - o.p[1], z = c.z - o.p[2]; h = y > -.5 && y < o.car.top + .9 && Math.abs(x * M[0] + y * M[1] + z * M[2]) < o.car.hl + .6 && Math.abs(x * M[6] + y * M[7] + z * M[8]) < 1.25; } if (h !== !!o.yash) { o.yash = h; o.view.root.visible = !h; } } }
// to'rt o'rin: 0 — o'zimizniki, qolgani eng yaqin uch mashina. O'rin almashganda yorug'lik birdan o'chib-yonmaydi: eskisi asta so'nadi, yangisi asta yonadi
const HO = [0, 1, 2, 3].map(() => ({ e: null, w: 0 }));
function heads(dt) {
  const P = U.uHeadP.value, H = U.uHeadD.value, L = G.ents.filter(e => e.head > .01 && e !== G.me).sort((a, b) => a.view.d - b.view.d).slice(0, 3), f = dt * 2.4; HO[0].e = G.me && G.me.head > .01 ? G.me : null; HO[0].w = 1;
  for (let i = 1; i < 4; i++) { const o = HO[i]; if (!o.e) continue; const q = L.includes(o.e); o.w = Math.min(1, Math.max(0, o.w + (q ? f : -f))); if (!q && !o.w) o.e = null; }
  for (const e of L) if (!HO.some(o => o.e === e)) { const o = HO.find((o, i) => i && !o.e); if (o) { o.e = e; o.w = 0; } }
  for (let i = 0; i < 4; i++) { const { e, w } = HO[i]; if (!e) { P[i].w = 0; continue; } const m = e.st.m.elements, x = e.car.hl + e.car.cx + .1; P[i].set(m[12] + m[0] * x + m[4] * .7, m[13] + m[1] * x + m[5] * .7, m[14] + m[2] * x + m[6] * .7, e.head * (i ? .8 * w * w * (3 - 2 * w) : 1)); H[i].set(m[0] - m[4] * .035, m[1] - m[5] * .035, m[2] - m[6] * .035, 0).normalize(); }
}
function trails() { let n = 0; const t = G.grass.tr; for (const e of G.ents) { if (e.view.d > 60) continue; for (const w of e.car.wh) if (n < 8) t[n++].set(w.cx, w.cy, w.cz, e.car.hw * .62); if (n >= 8) break; } for (; n < 8; n++) t[n].w = 0; }
// ---- kadr ----
function frame(dt) {
  const { cam, sky, veg, bld, post, scene, me } = G; G.frame++; G.dt = dt; U.uFrame.value = G.frame % 1024; U.uTime.value += dt; try { if (G.tick) G.tick(dt); else G.simulate(dt); } catch (e) { xato('qadam', e); }
  G.cineOn = !!(G.cine && G.cine.tick(dt, G.input)); G.salon?.tick(dt); post.fx.met = !G.cineOn && !G.noRig && G.rig?.mode === 4 ? 1 : 0;
  if (!G.cineOn && G.me && !G.noRig) { G.rig.update(dt, { p: G.me.p, M: G.me.M, car: G.me.car, spec: G.me.spec }, G.input); G.focus = (G.fv ||= new T.Vector3()).set(G.me.p[0], G.me.p[1] + .9, G.me.p[2]); }
  yashir(); heads(dt); trails(); G.fx.update(dt, cam.position, G.me && G.me.car.v); cam.updateMatrixWorld(); U.uCam.value.copy(cam.position); if (G.me) U.uFoc.value.set(G.me.p[0], G.me.p[1] + .9, G.me.p[2], !G.cineOn && !G.noRig && G.rig.mode < 2 ? 1 : .3); sky.update(dt, cam.position); sky.render(false); veg.step(dt, cam.position.x, cam.position.z); veg.update(cam); bld.update(cam, U.uTime.value); G.ust.update(cam.position); G.parked.update(cam); G.lit.update(G); G.sh.render(cam); if (G.focus) G.env.render(G, G.focus, G.envAll); G.terr.update(cam); G.grass.update(cam);
  post.begin(cam, G.frame); for (const c of G.cars) c.motion(post); const t = post.target; R.setRenderTarget(t); R.setClearColor(0, 0); R.clear(true, true, false); R.render(scene, cam); sky.dome.u.uIVP.value.copy(post.VPj).invert(); sky.dome.run(t); post.end(cam, dt); G.uiTick?.(dt);
}
// ---- o'lcham va sifat ----
// Uch o'lcham: tuval (4K yoki ekranning o'z nuqtalari) o'yin davomida o'zgarmaydi; tarix (TAA) va ichki o'lcham esa darajaga va tezlikka qarab. Orasini TAA va chekka bo'yicha kattalashtirish to'ldiradi
const MOB = mobil(), DP = MOB ? [1.7, 2, 2, 2] : [2, 2, 2, 2.5], PX = MOB ? [1.3e6, 2.4e6, 3e6, 3.6e6] : [1.8e6, 3.4e6, 4.3e6, 5.6e6], K4 = 3840 * 2160; let gt; const kuch = () => gt ??= guess(caps); /* 3 — eng kuchli kartalar: tarix ham to'liq 4K */
// har daraja uchun ichki piksel / CSS piksel: [pastki chegara, odatdagi, yuqori] oddiy ekranda va Retina'da
const LIM = [[.62, .92, .74, 1.12, .9, 1.35], [.72, 1, .82, 1.22, 1, 1.55], [.75, 1.05, .9, 1.38, 1, 1.8], [.8, 1.15, 1, 1.7, 1, 2.5]], cl = (x, a, b) => Math.min(b, Math.max(a, x));
function lim() { const k = G.k || 1, t = cl(k - 1, 0, 1), a = LIM[Q.i], z = (G.game?.sv.d.set.tin === 0 ? .76 : 1) * (MOB ? .82 : 1), m = (n, z) => Math.min(1, (a[n] + (a[n + 1] - a[n]) * t) * z / k), lo = m(0, z); return { min: lo * (MOB ? .74 : .82), lo, df: Math.max(lo, m(2, z)), hi: Math.max(lo, m(4, 1)) }; }
const PY = [1, .85, .73, .63, .6];
// tuval zichligi: 4K tanlansa 8,3 million nuqta (16:9 oynada 3840x2160), aks holda ekranning o'zi; telefon va eng past darajada ekranniki
function tuval(w, h) { const a = w * h, d = dbg ? +(qs.get('dpr') || 1) : devicePixelRatio || 1; if (dbg) return d * +(qs.get('chiq') || 1); if (MOB) return Math.min(d, 2, Math.sqrt(3.6e6 / a)); const t = Math.sqrt(K4 / a); /* ekranning o'z nuqtasidan ko'p chizish faqat kuch ortib qolganda: bo'lmasa ko'zga ko'rinmaydigan ish kadrni qotiradi */ return Q.i && kuch() && Q.y < 2 && G.game?.sv.d.set.chiq !== 0 ? t : Math.min(d, t); }
// tarix (TAA) zichligi; yuk pog'onasi faqat zich tasvirda yoki 2-pog'onadan kamaytiradi
function zich(w, h) { const t = tuval(w, h); if (G.photoHold) return t; const d = dbg ? +(qs.get('dpr') || 1) : Math.min(t, Q.i > 1 ? t : devicePixelRatio || 1, DP[Q.i], Math.sqrt((!MOB && Q.i > 2 && kuch() > 2 ? 8.4e6 : PX[Q.i]) / (w * h))); return d > 1 ? Math.max(1, d * PY[Q.y]) : Q.y > 1 ? d * PY[Q.y] / PY[1] : d; }
function yuk(y) { const p = G.scale * G.k; setTier(Q.i, y); G.scale = Math.min(1, p / zich(innerWidth, innerHeight)); resize(); G.grass.make(); G.veg.last.set(1e9, 0, 0); }
function resize() { const w = dbg ? +(qs.get('w') || 960) : innerWidth, h = dbg ? +(qs.get('h') || 540) : innerHeight, t = tuval(w, h), a = Math.max(2, Math.round(w * t)), b = Math.max(2, Math.round(h * t)); let k = Math.min(t, zich(w, h)); if (k > t * .94) k = t; G.k = k; if (a !== G.pw || b !== G.ph) { G.pw = a; G.ph = b; R.setSize(a, b, false); } G.cam.aspect = w / h; if (!dbg && !G.photoHold) G.scale = cl(G.scale, lim().min, 1); G.post.size(Math.min(a, Math.round(w * k)), Math.min(b, Math.round(h * k)), dbg ? +(qs.get('sc') || 1) : G.scale, a, b); }
function applyTier(i, keep) { const n = i < 0 ? guess(caps) : i; if (n === Q.i && !keep) { if (Q.y) yuk(0); G.scale = lim().df; resize(); return; } setTier(n); resize(); G.scale = lim().df; G.sh.resize(); G.sky.resize(); G.post.daraja(); G.grass.make(); G.veg.last.set(1e9, 0, 0); const ssr = Q.ssr ? 1 : 0, set = (m, k, v) => { if (m.defines && k in m.defines && m.defines[k] !== v) { m.defines[k] = v; m.needsUpdate = true; } }; const seen = new Set(); G.scene.traverse(o => { for (const m of [].concat(o.material ?? [])) { if (seen.has(m)) continue; seen.add(m); const d = m.defines; if (!d) continue; m.userData.t0 ??= { taps: d.SH_TAPS, ssr: d.SSR_N }; if (m.name === 'water') { set(m, 'SSR_N', ssr ? 20 : 0); set(m, 'LMN', LMN()); } else if (m.name === 'road') { set(m, 'SSR_N', ssr ? 22 : 0); set(m, 'Q_D', Q.detail); set(m, 'LMN', LMN()); } if (m.userData.t0.taps > 3) set(m, 'SH_TAPS', Math.max(3, Q.taps - ({ veg: 3, grass: 4 }[m.name] ?? 0))); } }); G.post.first = true; resize(); }
async function photoShot() { const y = Q.y; if (y) yuk(0); const s = G.scale; G.scale = 1; G.photoHold = true; resize(); G.post.first = true; try { for (let i = 0; i < 28; i++) { frame(0); if (i % 4 === 3) await new Promise(requestAnimationFrame); } frame(0); return await new Promise(r => cv.toBlob(r, 'image/jpeg', .94)); } finally { G.scale = s; G.photoHold = false; resize(); if (y) yuk(y); } }

boot().catch(e => { console.error(e); G.err = String(e && e.stack || e); ui.fail(e); });
