// Fayl ichidagi ma'lumotlarni ochib beruvchi: o'yin serverdan emas, shu yerdan oladi
(() => {
  'use strict';
  const T = { webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', mp3: 'audio/mpeg', js: 'text/javascript', json: 'application/json' };
  const ochiq = new Map(), manzillar = new Map(); let navbat = Promise.resolve(), t0 = 0;
  const xom = s => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const t = atob(s), n = t.length, u = new Uint8Array(n); for (let i = 0; i < n; i++) u[i] = t.charCodeAt(i); return u; };
  const el = n => document.getElementById('kv/' + n), tur = n => T[n.split('.').pop()];
  // matn bir marta ochiladi va sahifadan olib tashlanadi; qayta so'ralsa saqlab qo'yilgan nusxadan beriladi
  const bayt = n => { const e = el(n); if (!e) return null; const s = e.textContent, u = xom(s); if (s.length > 2e5) e.remove(); ochiq.set(n, new Blob([u], { type: tur(n) })); return u; };
  const nusxa = n => { if (!ochiq.has(n) && !bayt(n)) throw new Error('fayl ichida yo‘q: ' + n); return ochiq.get(n); };
  window.KARVON = {
    olish(n) { const p = navbat.then(async () => { if (performance.now() - t0 > 12) { await new Promise(r => setTimeout(r)); t0 = performance.now(); } return bayt(n) ?? new Uint8Array(await nusxa(n).arrayBuffer()); }); navbat = p.catch(() => { }); return p; },
    manzil(n) { let u = manzillar.get(n); if (!u) manzillar.set(n, u = URL.createObjectURL(nusxa(n))); return u; },
    matn(n) { const e = el(n); return `data:${tur(n)};base64,${e ? e.textContent : ''}`; }
  };
  // birinchi ochilishda onlayn o'yindagi yutuqlar qo'yiladi, keyin har kim o'z brauzerida davom etadi
  try { const s = document.getElementById('kv-saqlov'); if (s && !localStorage.getItem('karvon.v1')) localStorage.setItem('karvon.v1', s.textContent); } catch { }
})();
