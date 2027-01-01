// Quyosh soyalari: 4 kaskad (chuqurlik massivi, har kaskad alohida qatlam, apparat PCF) + relyef soyasi xaritasi
import { T, U, R, rt, Pass, Q } from './gfx.js';
export const cast = new T.Scene(); cast.matrixWorldAutoUpdate = true;
// kaskad doirasi: kamera oldidagi markazgacha masofa va radius
export function doira(cam, c) { const sp = U.uSplit.value.toArray(), tY = Math.tan(cam.fov * Math.PI / 360), tX = tY * cam.aspect, k2 = tX * tX + tY * tY, a = c ? sp[c - 1] * .86 : .3, b = sp[c], z = Math.min(b, (a + b) / 2 * (1 + k2)); return [z, Math.ceil(Math.max(Math.hypot(b - z, b * Math.sqrt(k2)), Math.hypot(z - a, a * Math.sqrt(k2))) * 8) / 8 * 1.01]; }
export class Shadows {
  constructor() {
    this.size = 0; this.cams = [0, 1, 2, 3].map(() => new T.OrthographicCamera(-1, 1, 1, -1, 0, 1)); this.fr = 0; this.resize();
    this.hm = rt(1024, 1024, { type: T.HalfFloatType, format: T.RedFormat, mips: true, min: T.LinearMipmapLinearFilter });
    this.pH = new Pass(`uniform highp sampler2D uHt; void main(){ ivec2 i=ivec2(gl_FragCoord.xy)*2; float a=texelFetch(uHt,i,0).r,b=texelFetch(uHt,i+ivec2(1,0),0).r,c=texelFetch(uHt,i+ivec2(0,1),0).r,d=texelFetch(uHt,i+ivec2(1,1),0).r; o=vec4((a+b+c+d)*.25); }`, { uHt: U.uHt }); this.pH.run(this.hm);
    this.ts = rt(1024, 1024, { type: T.HalfFloatType, format: T.RedFormat }); U.uTerrSh.value = this.ts.texture;
    this.pT = new Pass(`uniform sampler2D uH; uniform vec3 uL; void main(){ vec2 h=normalize(uL.xz); float tn=max(uL.y,.015)/max(length(uL.xz),1e-4); float m=-100.; vec2 p=vUv; float mxT=min(740./tn,6500.); float t=10.; for(int i=0;i<84;i++){ if(t>mxT) break; vec2 q=p+h*t/8192.; if(any(greaterThan(abs(q-.5),vec2(.5)))) break; float lod=clamp(log2(t/170.),0.,4.); m=max(m,textureLod(uH,q,lod).r-t*tn); t+=9.+t*.055; } o=vec4(m); }`, { uH: { value: this.hm.texture }, uL: U.uLDir }); this.tl = 0; this.all();
  }
  all() { this.pT.run(this.ts); this.last = U.uLDir.value.clone(); }
  // faqat chuqurlik: rang nishoni yo'q, kaskadlar bir-birini xotiradan qayta o'qitmaydi
  resize() {
    const S = Q.sh; if (S === this.size) return; this.size = S; const gl = R.getContext(), A = gl.TEXTURE_2D_ARRAY; if (this.tx) { gl.deleteTexture(this.tx); for (const f of this.fb) gl.deleteFramebuffer(f); }
    const t = this.tx = gl.createTexture(); R.state.activeTexture(gl.TEXTURE0); gl.bindTexture(A, t); gl.texStorage3D(A, 1, gl.DEPTH_COMPONENT16, S, S, 4); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(A, k, v);
    this.fb = [0, 1, 2, 3].map(i => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, t, 0, i); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); return f; }); this.ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    this.rt ??= [0, 1, 2, 3].map(() => new T.WebGLRenderTarget(S, S, { depthBuffer: true })); this.rt.forEach((q, i) => { q.width = q.height = S; q.viewport.set(0, 0, S, S); q.scissor.set(0, 0, S, S); R.setRenderTargetFramebuffer(q, this.fb[i]); });
    const x = new T.DataArrayTexture(null, 1, 1, 1); x.isExternal = true; const p = R.properties.get(x); p.__webglTexture = t; p.__webglInit = true; x.version = 0; U.uShTex.value = x; R.state.reset(); U.uShP.value.x = 1 / S; this.force = true;
  }
  terr() { // relyef soyasi 16 bo'lakda yangilanadi
    if (this.last.distanceTo(U.uLDir.value) > .25) return this.all(); const k = this.tl++ % 16, s = 256, t = this.ts; t.scissorTest = true; t.scissor.set((k % 4) * s, (k >> 2) * s, s, s); this.pT.run(t); t.scissorTest = false; if (k === 15) this.last.copy(U.uLDir.value); }
  render(cam, focus) {
    this.terr(); const L = U.uLDir.value, q0 = U.uLCol.value, f = this.fr++; /* yorug'lik deyarli yo'q (g'ira-shira): soya ham ko'rinmaydi, chizilmaydi */ if (Math.max(q0.x, q0.y, q0.z) < .004) { this.force = true; return; } const fw = new T.Vector3(0, 0, -1).applyQuaternion(cam.quaternion); const S = this.size; const all = this.force; this.force = false;
    const up = Math.abs(L.y) > .99 ? new T.Vector3(1, 0, 0) : new T.Vector3(0, 1, 0);
    for (let c = 0; c < 4; c++) {
      if (!all && ((c === 2 && (Q.y > 2 ? f & 3 ^ 1 : !(f & 1))) || (c === 3 && f % (Q.y > 2 ? 10 : 6)))) continue; if (c >= Q.casc) { U.uSM.value[c].makeScale(0, 0, 0); U.uSM.value[c].elements[14] = -1; continue; }
      const [z, r] = doira(cam, c), ce = cam.position.clone().addScaledVector(fw, z);
      const C = this.cams[c]; C.left = -r; C.right = r; C.top = r; C.bottom = -r; const back = Math.max(140, r * 1.1, Math.min(420, 26 / Math.max(.03, L.y))); /* quyosh past: uzun soyalar uzoqdan keladi */ C.near = 0; C.far = back + r + 60; C.position.set(0, 0, 0); C.up.copy(up); C.lookAt(-L.x, -L.y, -L.z); C.updateMatrixWorld(true); const px = 2 * r / S; const q = ce.clone().applyMatrix4(C.matrixWorldInverse); q.x = Math.floor(q.x / px) * px; q.y = Math.floor(q.y / px) * px; q.applyMatrix4(C.matrixWorld); C.position.copy(q).addScaledVector(L, back); C.updateMatrixWorld(true); C.updateProjectionMatrix();
      const M = U.uSM.value[c]; M.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(C.projectionMatrix).multiply(C.matrixWorldInverse); M.elements[14] -= (c === 0 ? .06 : c === 1 ? .12 : c === 2 ? .4 : 1.2) / C.far; if (c === 0) U.uShP.value.w = px;
      cast.userData.c = c; cast.userData.r = r; cast.userData.ce = ce; if (cast.userData.pre) cast.userData.pre(c, ce, r); R.setRenderTarget(this.rt[c]); R.clear(false, true, false); R.render(cast, C);
    }
  }
}
