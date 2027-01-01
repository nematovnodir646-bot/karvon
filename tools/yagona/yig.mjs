// KARVON — o'yinning hammasini bitta HTML faylga yig'ish: ikki marta bosilsa brauzerda ochiladi, internet kerak emas.
// ishlatish: ESB=<esbuild dasturi> node yig.mjs <game papkasi> <chiqish.html> [boshlang'ich saqlov.json]
import { readFileSync, writeFileSync, readdirSync, statSync, mkdtempSync, rmSync, cpSync, renameSync } from 'node:fs';
import { join, extname, dirname } from 'node:path'; import { execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { tmpdir } from 'node:os';

const [uy, chiq, saqlov] = process.argv.slice(2), shu = dirname(fileURLToPath(import.meta.url)), ESB = process.env.ESB;
if (!uy || !chiq || !ESB) { console.error('ESB=… node yig.mjs <game> <chiqish.html> [saqlov.json]'); process.exit(1); }
const MIME = { webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', mp3: 'audio/mpeg', js: 'text/javascript', json: 'application/json', woff2: 'font/woff2' };
const tur = n => MIME[extname(n).slice(1)], b64 = n => readFileSync(join(uy, n)).toString('base64');
const bir = (s, a, b, qayer) => { const n = s.split(a).length - 1; if (n !== 1) throw new Error(`${qayer}: «${a.slice(0, 60)}» ${n} marta uchradi, 1 marta bo'lishi kerak`); return s.replace(a, () => b); };

// 1) kod: nusxada fayldan o'qiydigan joylar almashtiriladi, keyin bitta skriptga yig'iladi
const ish = mkdtempSync(join(tmpdir(), 'karvon-')); let kod;
try {
  for (const d of ['js', 'vendor']) cpSync(join(uy, d), join(ish, d), { recursive: true });
  const tuz = (f, L) => { const p = join(ish, f); let s = readFileSync(p, 'utf8'); for (const [a, b] of L) s = bir(s, a, b, f); writeFileSync(p, s); };
  tuz('js/data.js', [['const r = await fetch(url); if (!r.ok)', 'const kb = await window.KARVON.olish(url); prog.got += kb.length; prog.cb && prog.cb(); return kb; const r = await fetch(url); if (!r.ok)']]);
  tuz('js/audio.js', [
    ["for (const u of ['js/engine-worklet.js', 'blob'])", "for (const u of ['blob', 'data'])"],
    ["let s = u; if (u === 'blob') s = URL.createObjectURL(new Blob([await (await fetch('js/engine-worklet.js')).text()], { type: 'text/javascript' }));", "const s = u === 'blob' ? window.KARVON.manzil('js/engine-worklet.js') : window.KARVON.matn('js/engine-worklet.js');"],
    ["e.src = 'music/' + id + '.mp3'", "e.src = window.KARVON.manzil('music/' + id + '.mp3')"]]);
  tuz('js/ui.js', [
    ["document.fullscreenEnabled && this.kind === 'teg' && !document.fullscreenElement", 'document.fullscreenEnabled && !document.fullscreenElement'],
    ["p.textContent = 'Saqlash uchun rasm ustida", "try { const a = document.createElement('a'); a.href = URL.createObjectURL(this.sur); a.download = n; document.body.append(a); a.click(); a.remove(); p.textContent = 'Surat «Yuklamalar» papkasiga saqlandi.'; return; } catch { } p.textContent = 'Saqlash uchun rasm ustida"],
    ['Yana takrorlansa, internet aloqasini tekshiring.', 'Yana takrorlansa, faylni Chrome brauzerida oching.'],
    ['Internetni tekshirib, yana urinib ko‘ring.', 'Yana urinib ko‘ring.']]);
  kod = execFileSync(ESB, [join(ish, 'js/main.js'), '--bundle', '--format=iife', '--target=esnext', '--charset=utf8', '--legal-comments=inline', '--banner:js="use strict";', '--log-level=warning'], { maxBuffer: 1 << 28 }).toString();
} finally { rmSync(ish, { recursive: true, force: true }); }
if (/<\/script|<!--/i.test(kod)) throw new Error('kodda HTML’ni buzadigan ketma-ketlik bor');

// 2) uslub: shrift va fon rasmi ichiga joylanadi
let css = readFileSync(join(uy, 'css/ui.css'), 'utf8').replace(/url\(\.\.\/([^)]+)\)/g, (_, n) => `url(data:${tur(n)};base64,${b64(n)})`); if (/url\((?!data:)/.test(css)) throw new Error('css: tashqi manzil qolgan');

// 3) ma'lumotlar: har fayl alohida, o'yin so'raganda ochiladi
const royxat = []; for (const d of ['data', 'tex', 'music']) for (const f of readdirSync(join(uy, d)).sort()) royxat.push(d + '/' + f); royxat.push('js/engine-worklet.js');
const malumot = royxat.map(n => `<script type="text/plain" id="kv/${n}">${b64(n)}</script>`).join('\n');
const lits = ['vendor/three-LICENSE.txt', 'font/onest-OFL.txt', 'font/unbounded-OFL.txt'].map(n => `<script type="text/plain" id="litsenziya/${n}">\n${readFileSync(join(uy, n), 'utf8').replace(/<\/?script/gi, '')}</script>`).join('\n');
const belgi = `data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#10242b"/><g fill="#0b8286"><path d="M14 14h36v36H14z"/><path d="M32 6.5 57.5 32 32 57.5 6.5 32z"/></g><path d="M22 47 29 19h6l7 28z" fill="#f5eddd"/><path d="M31 24h2v5h-2zM30.6 32h2.8v6h-2.8zM30.2 41h3.6v6h-3.6z" fill="#a61f30"/></svg>')}`;

// 4) sahifa
let s = readFileSync(join(uy, 'index.html'), 'utf8').replace(/<meta name="claude:search"[^>]*>\n/, '');
s = bir(s, '<link rel="stylesheet" href="css/ui.css">', `<link rel="icon" href="${belgi}">\n<style>\n${css}</style>`, 'index.html');
const bosh = saqlov ? `<script type="application/json" id="kv-saqlov">${JSON.stringify(JSON.parse(readFileSync(saqlov, 'utf8'))).replace(/</g, '\\u003c')}</script>\n` : '';
s = bir(s, '<script type="module" src="js/main.js"></script>', `${malumot}\n${lits}\n${bosh}<script>\n${readFileSync(join(shu, 'ochgich.js'), 'utf8')}</script>\n<script>\n${kod}</script>`, 'index.html');
writeFileSync(chiq + '.t', s); renameSync(chiq + '.t', chiq); console.log(`${chiq}: ${(statSync(chiq).size / 1e6).toFixed(1)} MB, ${royxat.length} fayl ichida, kod ${(kod.length / 1e6).toFixed(2)} MB`);
