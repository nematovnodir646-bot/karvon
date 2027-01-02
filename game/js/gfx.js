// Render qatlami: uniformlar, nishonlar, to'liq ekran pass'lari, sifat darajalari
import * as T from '../vendor/three.min.js';
import { HEAD } from './glsl.js';
export { T };
const v = x => ({ value: x });
export const U = {
  uCam: v(new T.Vector3()), uTime: v(0), uRes: v(new T.Vector4(1, 1, 1, 1)), uFrame: v(0), uFoc: v(new T.Vector4(0, 0, 0, .35)), uMb: v(new T.Vector2(1, 0)), uSunDir: v(new T.Vector3(0, 1, 0)), uLDir: v(new T.Vector3(0, 1, 0)), uLCol: v(new T.Vector3(20, 19, 17)),
  uNight: v(0), uWet: v(0), uRain: v(0), uSkyLUT: v(null), uSkyCube: v(null), uFog: v(new T.Vector4(.00002, .004, 40, 1)), uFogTint: v(new T.Vector3(1, 1, 1)), uAirSun: v(new T.Vector3()), uSkyMul: v(20),
  uShTex: v(null), uSM: v([0, 1, 2, 3].map(() => new T.Matrix4())), uSplit: v(new T.Vector4(14, 48, 170, 620)), uShP: v(new T.Vector4(1 / 4096, 1, 1, .02)), uTerrSh: v(null), uWeather: v(null), uCloudP: v(new T.Vector4(.4, 0, 0, .7)),
  uLamp: v(null), uHeadP: v([0, 1, 2, 3].map(() => new T.Vector4())), uHeadD: v([0, 1, 2, 3].map(() => new T.Vector4(0, 0, 1, 0))), uHeadC: v(new T.Vector3(26, 25, 22)), uAOon: v(0), uPrevAO: v(null), uPrevVP: v(new T.Matrix4()),
  uHt: v(null), uDet: v(null), uM3: v(null), uNrm: v(null), uM12: v(null), uSkid: v(null), uSkR: v(new T.Vector4(0, 0, 1, 0)), uTA: v(null), uTN: v(null), uTM: v(Array.from({ length: 18 }, () => new T.Vector3(.2, .2, .2))), uSnow: v(0),
  uPCol: v(null), uPDep: v(null), uPVPj: v(new T.Matrix4()), uWind: v(new T.Vector4(1, .3, .5, 0)), uCarEnv: v(null), uZnf: v(new T.Vector4(.3, 26000, 0, 0)), uEnvPos: v(new T.Vector4()),
  uLP: v(Array.from({ length: 16 }, () => new T.Vector4())), uLC: v(Array.from({ length: 16 }, () => new T.Vector3()))
};
export const UW = {}; // pass uchun yo'q uniformlar
export let R = null, caps = {};
export function init(canvas, opt = {}) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!opt.keep });
  if (!gl) throw new Error('WebGL2 yo‘q'); if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) throw new Error('HDR render yo‘q');
  gl.getExtension('OES_texture_float_linear'); caps.fl = !!gl.getExtension('OES_texture_float_linear'); caps.r11 = !!gl.getExtension('EXT_color_buffer_float') && !!T.UnsignedInt101111Type; caps.maxTex = gl.getParameter(gl.MAX_TEXTURE_SIZE); caps.timer = gl.getExtension('EXT_disjoint_timer_query_webgl2');
  /* Mac va iPhone (Metal), Windows (D3D11): yassi (flat) qiymatli shakl "oxirgi burchak" qoidasida har chizishda qayta tuzib chiqiladi (qo'shimcha hisob va xotira). Bizda uch burchakda qiymat doim bir xil — birinchi burchak qoidasi bilan shu ish umuman bajarilmaydi */
  const pv = gl.getExtension('WEBGL_provoking_vertex'); if (pv) pv.provokingVertexWEBGL(pv.FIRST_VERTEX_CONVENTION_WEBGL); caps.pv = !!pv;
  const di = gl.getExtension('WEBGL_debug_renderer_info'); caps.gpu = di ? String(gl.getParameter(di.UNMASKED_RENDERER_WEBGL)) : '';
  T.ColorManagement.enabled = false; R = new T.WebGLRenderer({ canvas, context: gl, antialias: false, depth: false }); R.outputColorSpace = T.LinearSRGBColorSpace; R.toneMapping = T.NoToneMapping; R.autoClear = false; R.sortObjects = true; R.shadowMap.enabled = false; R.info.autoReset = false; R.debug.checkShaderErrors = !!opt.debug; R.setPixelRatio(1);
  caps.aniso = Math.min(8, R.capabilities.getMaxAnisotropy()); return R;
}
// Joylashuv hisobi: three.js har chizishda ko'rinmaydigan obyektlarni ham aylanib chiqadi (sahnaning beshdan to'rt qismi yashirin: olisdagi mashinalar, binolar).
// Bu yerda yashirinlari o'tkazib yuboriladi va belgilab qo'yiladi: qayta ko'ringanda o'zi ham, ichidagilari ham yangidan hisoblanadi
function joyla(o, kuch) { if (!o.visible) { o.matrixWorldNeedsUpdate = true; return; } if (o.matrixAutoUpdate) o.updateMatrix(); if (o.matrixWorldNeedsUpdate || kuch) { if (o.parent) o.matrixWorld.multiplyMatrices(o.parent.matrixWorld, o.matrix); else o.matrixWorld.copy(o.matrix); o.matrixWorldNeedsUpdate = false; kuch = true; } const C = o.children; for (let i = 0; i < C.length; i++) joyla(C[i], kuch); }
export function sahna() { const s = new T.Scene(); s.updateMatrixWorld = k => joyla(s, !!k); return s; }
// Ko'p bo'lakli shakl: hamma bo'lak bitta xotirada, ko'ringanlari (ketma-ket bo'lsa qo'shilib) bitta buyruq bilan chiziladi.
// bosh() — ro'yxatni tozalash, qosh(boshi, soni) — indekslar oralig'ini qo'shish (kamera bo'yicha har chizishda qayta tuziladi)
export function kopMesh(geo, mat, cap) {
  const me = new T.Mesh(geo, mat), B = new Int32Array(cap), C = new Int32Array(cap), bpe = geo.index.array.BYTES_PER_ELEMENT; let n = 0, z = -1; me.frustumCulled = false; me.matrixAutoUpdate = false; me.bosh = () => { n = 0; z = -1; }; me.soni = () => n; me.kop = { B, C };
  me.qosh = (s, c) => { if (s === z) C[n - 1] += c; else { B[n] = s * bpe; C[n++] = c; } z = s + c; };
  me.onBeforeRender = () => { geo.drawRange.start = n ? B[0] / bpe : 0; geo.drawRange.count = n ? C[0] : 0; };
  me.onAfterRender = () => { geo.drawRange.start = 0; geo.drawRange.count = Infinity; if (n < 2) return; const gl = R.getContext(), ty = bpe === 4 ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT; if (caps.md === undefined) caps.md = gl.getExtension('WEBGL_multi_draw'); if (caps.md) caps.md.multiDrawElementsWEBGL(gl.TRIANGLES, C, 1, ty, B, 1, n - 1); else for (let i = 1; i < n; i++) gl.drawElements(gl.TRIANGLES, C[i], ty, B[i]); };
  return me;
}
export function rt(w, h, o = {}) {
  const t = new T.WebGLRenderTarget(w, h, { type: o.type ?? T.HalfFloatType, format: o.format ?? T.RGBAFormat, minFilter: o.min ?? o.filter ?? T.LinearFilter, magFilter: o.filter ?? T.LinearFilter, wrapS: o.wrap ?? T.ClampToEdgeWrapping, wrapT: o.wrap ?? T.ClampToEdgeWrapping, depthBuffer: !!o.depth, stencilBuffer: false, generateMipmaps: !!o.mips, samples: 0 });
  t.texture.colorSpace = T.NoColorSpace; if (o.depthTex) { const d = t.depthTexture = new T.DepthTexture(w, h, T.UnsignedIntType); d.format = T.DepthFormat; d.minFilter = d.magFilter = T.NearestFilter; if (o.cmp) { d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; } } return t;
}
export function dataTex(data, w, h, fmt, type, o = {}) { const t = new T.DataTexture(data, w, h, fmt, type); t.minFilter = o.min ?? T.LinearFilter; t.magFilter = o.mag ?? T.LinearFilter; t.wrapS = t.wrapT = o.wrap ?? T.ClampToEdgeWrapping; t.generateMipmaps = !!o.mips; t.colorSpace = T.NoColorSpace; t.flipY = false; t.unpackAlignment = 1; t.needsUpdate = true; if (o.aniso) t.anisotropy = o.aniso; return t; }
export function imgTex(img, o = {}) { const t = new T.Texture(img); t.minFilter = o.min ?? (o.mips ? T.LinearMipmapLinearFilter : T.LinearFilter); t.magFilter = T.LinearFilter; t.wrapS = t.wrapT = o.wrap ?? T.ClampToEdgeWrapping; t.generateMipmaps = !!o.mips; t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = T.NoColorSpace; t.needsUpdate = true; if (o.aniso) t.anisotropy = o.aniso; return t; }
export function imgPixels(img) { const c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(img.width, img.height) : Object.assign(document.createElement('canvas'), { width: img.width, height: img.height }); const x = c.getContext('2d', { willReadFrequently: true, colorSpace: 'srgb' }); x.drawImage(img, 0, 0); return x.getImageData(0, 0, img.width, img.height).data; }
// bir xil o'lchamli rasmlardan matn massivi
export function arrTex(n, w, h, aniso) { const t = new T.DataArrayTexture(null, w, h, n); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = false; t.anisotropy = aniso || 1; t.colorSpace = T.NoColorSpace; return t; }
export class GLArray { // DataArrayTexture o'rniga to'g'ridan-to'g'ri GL (rasmni qatlamga yuklash)
  constructor(n, s, aniso) { const gl = R.getContext(); this.s = s; this.n = n; this.an = aniso; this.t = gl.createTexture(); this.gl = gl; R.state.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, this.t); this.lv = Math.log2(s) + 1; gl.texStorage3D(gl.TEXTURE_2D_ARRAY, this.lv, gl.RGBA8, s, s, n); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_WRAP_T, gl.REPEAT);
    const e = gl.getExtension('EXT_texture_filter_anisotropic'); if (e && aniso > 1) gl.texParameterf(gl.TEXTURE_2D_ARRAY, e.TEXTURE_MAX_ANISOTROPY_EXT, aniso); this.tex = new T.DataArrayTexture(null, 1, 1, 1); this.tex.isExternal = true; const p = R.properties.get(this.tex); p.__webglTexture = this.t; p.__webglInit = true; this.tex.version = 0; R.state.reset(); }
  put(i, img) { const gl = this.gl; R.state.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, this.t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_ROW_LENGTH, 0); gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, 0); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0); gl.pixelStorei(gl.UNPACK_SKIP_IMAGES, 0);
    if (img.width !== this.s) { const c = Object.assign(document.createElement('canvas'), { width: this.s, height: this.s }); const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(img, 0, 0, this.s, this.s); img = c; } gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, this.s, this.s, 1, gl.RGBA, gl.UNSIGNED_BYTE, img); R.state.reset(); }
  data(i, px) { const gl = this.gl; R.state.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, this.t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_ROW_LENGTH, 0); gl.pixelStorei(gl.UNPACK_SKIP_PIXELS, 0); gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, this.s, this.s, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(px.data.buffer)); R.state.reset(); }
  done() { const gl = this.gl; R.state.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, this.t); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); R.state.reset(); }
}
const tri = new T.BufferGeometry(); tri.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); tri.boundingSphere = new T.Sphere(new T.Vector3(), 1e9);
const fsScene = new T.Scene(), fsMesh = new T.Mesh(tri); fsMesh.frustumCulled = false; fsScene.add(fsMesh); fsScene.matrixWorldAutoUpdate = false; const fsCam = new T.Camera();
export const FSV = `in vec3 position; out vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`;
const PASS = [];
export class Pass { // cl: nishonni avval tozalash — mobil va Apple videokartalarda eski mazmunni xotiradan o'qitmaydi
  constructor(frag, uniforms = {}, o = {}) { PASS.push(this); this.u = uniforms; this.cl = !o.blending && !o.keep; this.mat = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: FSV, fragmentShader: HEAD + 'in vec2 vUv; ' + (o.outs ?? 'layout(location=0) out vec4 o;') + '\n' + frag, uniforms, depthTest: false, depthWrite: false, blending: o.blending ?? T.NoBlending, transparent: !!o.blending, defines: o.defines ?? {}, name: o.name ?? '' }); if (o.set) Object.assign(this.mat, o.set); }
  run(target, face, mip) { fsMesh.material = this.mat; R.setRenderTarget(target ?? null, face ?? 0, mip ?? 0); if (this.cl && !target?.scissorTest) R.clear(true, false, false); R.render(fsScene, fsCam); }
}
// hamma shaderlarni o'yin boshlanishidan oldin parallel yig'ish
export async function warm(scene, cam, cast, ...more) { const s = new T.Scene(); for (const p of PASS) { const m = new T.Mesh(tri, p.mat); m.frustumCulled = false; s.add(m); } const L = [R.compileAsync(s, fsCam), R.compileAsync(scene, cam)]; if (cast) L.push(R.compileAsync(cast, cam)); for (const q of more) L.push(R.compileAsync(q, cam)); await Promise.race([Promise.all(L), new Promise(r => setTimeout(r, 45000))]); }
export function mat(vs, fs, uniforms, o = {}) { const m = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms, defines: { ...(caps.siq ? { SIQ: 1 } : null), ...(caps.siqB ? { SIQB: 1 } : null), ...o.defines }, side: o.side ?? T.FrontSide, name: o.name ?? '' }); if (o.set) Object.assign(m, o.set); return m; }
// shaffof materiallar alfa kanalni (obyekt id) buzmasligi uchun
export const BLEND = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor };
export const pick = (...names) => { const o = {}; for (const n of names) for (const k of n.split(' ')) if (k) { if (!U[k]) throw new Error('uniform? ' + k); o[k] = U[k]; } return o; };
export const G_FRAME = 'uCam uTime uRes uFrame uFoc uMb uSunDir uLDir uLCol uNight uWet uRain', G_ATM = 'uSkyLUT uSkyCube uFog uFogTint uAirSun uSkyMul', G_SH = 'uShTex uSM uSplit uShP uTerrSh uWeather uCloudP', G_LI = 'uLamp uHeadP uHeadD uHeadC uAOon uPrevAO uPrevVP', G_HT = 'uHt uDet uM3', G_TE = 'uNrm uM12 uSkid uSkR uTA uTN uTM uSnow';
export const TIER = [
  { n: 'Past', scale: .62, sh: 1024, taps: 3, K: 1.25, grass: .22, gR: 46, tree0: 26, tree1: 80, far: .55, cloud: 512, csteps: 26, ao: 0, ssr: 0, mb: 0, env: 0, detail: 0, aniso: 2, casc: 3 },
  { n: 'O‘rta', scale: .75, sh: 1536, taps: 5, K: 1.5, grass: .5, gR: 70, tree0: 42, tree1: 130, far: .8, cloud: 1024, csteps: 34, ao: 1, ssr: 0, mb: 7, env: 1, detail: 1, aniso: 4, casc: 4 },
  { n: 'Yuqori', scale: .87, sh: 2048, taps: 7, K: 1.7, grass: 1, gR: 95, tree0: 62, tree1: 190, far: 1, cloud: 1536, csteps: 44, ao: 1, ssr: 1, mb: 9, env: 1, detail: 1, aniso: 8, casc: 4 },
  { n: 'Ultra', scale: 1, sh: 2048, taps: 11, K: 2.1, grass: 1.7, gR: 125, tree0: 72, tree1: 215, far: 1.15, cloud: 2048, csteps: 60, ao: 1, ssr: 1, mb: 12, env: 1, detail: 1, aniso: 8, casc: 4 }];
export const Q = { ...TIER[2], i: 2, y: 0 };
// yuk pog'onasi (y): 0 — to'liq. Har pog'onada uzoq daraxt, o't va ekranga chiqadigan nuqta biroz kamayadi; rang, yorug'lik, soya va yaqin narsalarga tegilmaydi
const YK = [1, .86, .74, .62, .5];
export function setTier(i, y = 0) { Object.assign(Q, TIER[i], { i, y }); const k = YK[y], h = (1 + k) / 2; Q.tree0 *= k; Q.tree1 *= k; Q.gR *= k; Q.far *= h; Q.K *= h; }
