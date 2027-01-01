// Ilk chizish. Videokarta har materialni birinchi chizganda uning dasturini tayyorlaydi (Metal'da bu 5–100 ms), geometriya va teksturani esa
// birinchi ko'ringanda ko'chiradi — ikkalasi ham haydash paytida kadrni to'xtatadi. Shuning uchun har (geometriya, material) jufti oldindan
// haqiqiy nishonga bir marta, bitta uchburchak bilan, 2x2 nuqtaga chizib qo'yiladi: dastur ham, xotira ham tayyor turadi.
import { T, R, U, Q } from './gfx.js';

const juftlar = (ildiz, L = [], S = new Set()) => { ildiz.traverse(o => { const g = o.geometry; if (!g || !o.material) return; for (const m of [].concat(o.material)) { const k = g.id + ':' + m.id; if (!S.has(k)) { S.add(k); L.push([g, m]); } } }); return L; };
const sah = new T.Scene(), ko = new T.PerspectiveCamera(60, 1, .1, 10);
function chiz(L, nishon, yuz = 0) {
  const old = []; for (const [g, m] of L) { const e = new T.Mesh(g, m); e.frustumCulled = false; e.matrixAutoUpdate = false; sah.add(e); old.push([g, g.drawRange.start, g.drawRange.count, g.instanceCount]); }
  for (const [g] of old) { g.setDrawRange(0, 3); if (g.instanceCount !== undefined) g.instanceCount = 1; }
  const v = nishon ? nishon.viewport.clone() : R.getViewport(new T.Vector4()); if (nishon) nishon.viewport.set(0, 0, 2, 2); else R.setViewport(0, 0, 2, 2); R.setRenderTarget(nishon, yuz); try { R.render(sah, ko); } finally { if (nishon) nishon.viewport.copy(v); else R.setViewport(v); for (let i = old.length; i--;) { const [g, a, b, n] = old[i]; g.drawRange.start = a; g.drawRange.count = b; if (n !== undefined) g.instanceCount = n; } sah.clear(); }
}
// kubga (mashina ustidagi aks) tushadigan materiallar: mashinalar, o't va yaqin daraxtlar u yerda chizilmaydi
const KUB = new Set(['terrain', 'road', 'bino', 'imp', 'vista', 'water', 'fasad', 'tasma', 'nur']);
// Yuklash pardasi ortida: butun dunyo. kut — sahifa jonli qolishi uchun nafas; hammasi=false bo'lsa har materialdan bittasi (telefon xotirasi)
export async function isit(G, kut, hammasi) {
  const bir = L => { if (hammasi) return L; const S = new Set(); return L.filter(([g, m]) => { const k = m.id + ':' + Object.keys(g.attributes).join(); return S.has(k) ? false : S.add(k); }); }, ish = [];
  const A = bir(juftlar(G.scene)); ish.push([A, G.post.target]); ish.push([bir(juftlar(G.cast)), G.sh.rt[0]]);
  { const S = new Set(), L = []; for (const [g, m] of [...A, ...(G.veg.im ?? []).map(m => [G.veg.ic[0]?.me.geometry, m])]) { if (g && KUB.has(m.name) && !S.has(m)) { S.add(m); L.push([g, m]); } } ish.push([L, G.env.rt]); }
  const uk = U.uCarEnv.value; for (const [L, n] of ish) { const c = n === G.env.rt; if (c) U.uCarEnv.value = null; try { for (let i = 0; i < L.length; i += 48) { chiz(L.slice(i, i + 48), n); R.getContext().flush(); if (!c) await kut(); } } finally { U.uCarEnv.value = uk; } }
  { const f = G.fx, p = G.post; if (f?.rm && p.ex) { const w = f.rm.visible; f.rm.visible = true; f.rain(G.cam, p.ex[0].texture, p.target.depthTexture, p.W, p.H, p.OW !== p.W ? p.ldr() : null); f.rm.visible = w; } } // yomg'ir to'g'ridan-to'g'ri ekranga chiziladi
  if (G.asbob) { G.salon?.ps?.run(G.lib.gauR); for (const n of [G.lib.gauR, null]) chiz(juftlar(G.asbob.sc), n); } // asboblar: ekranga va mashina ichidagi ekranga
  R.setRenderTarget(null); G.post.first = true;
}
// O'yin paytida: bitta mashina, har kadrda bittadan narsa (faqat hali tayyor bo'lmaganlari)
const tayyor = new WeakSet(), dastur = new Set();
export async function isitMashina(G, v, kut) {
  for (const [r, n] of [[v.root, G.post.target], [v.sroot, G.sh.rt[0]]]) for (const p of juftlar(r)) { const k = p[1].name + '|' + JSON.stringify(p[1].defines ?? 0) + (n === G.post.target); if (tayyor.has(p[0]) && dastur.has(k)) continue; tayyor.add(p[0]); dastur.add(k); await kut(); chiz([p], n); }
  R.setRenderTarget(null);
}
