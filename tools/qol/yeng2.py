# yeng2.py [egiluvchanlik] [kadr] [nom]: yeng simulyatsiyasi (bpy). Halqalar x burchaklar to'ri saqlanadi -> $S/work/qol/yeng_<nom>.npz
import sys, time; sys.path.insert(0, 'tools/qol')
from yeng import *; import bpy, scipy.ndimage as nd
BE = float(sys.argv[1]) if len(sys.argv) > 1 else 3; NF = int(sys.argv[2]) if len(sys.argv) > 2 else 70; NOM = sys.argv[3] if len(sys.argv) > 3 else 'a'; NA, NS = 64, 100; SELF = int(sys.argv[4]) if len(sys.argv) > 4 else 0; SHR = float(sys.argv[5]) if len(sys.argv) > 5 else 0; ML = float(sys.argv[6]) if len(sys.argv) > 6 else 1; KENG = float(sys.argv[7]) if len(sys.argv) > 7 else 1; SUR = float(sys.argv[8]) if len(sys.argv) > 8 else .024; t0 = time.time()
S0, E, W, H = holat(); q = Qol(); o = S0.copy(); S0, E, W = S0 - o, E - o, W - o; u = nz(E - S0); f = nz(W - E); ang = np.arccos(u @ f); k = nz(np.cross(u, f)); L2 = np.linalg.norm(W - E)
bil = lambda a: E + (aylan(k, a) @ u) * L2 # tirsak bukilishi a bo'lganda bilak
arm = (q.wU + q.wF + q.wH) > .02; F = q.F[arm[q.F].all(1)]; F = F[((q.wH[F]) < .98).all(1) | (q.V[F].mean(1) @ [0, 0, 1] > -9)]; us, r = np.unique(F, return_inverse=True); F = r.reshape(F.shape)
P0 = q.qoy(S0, E, bil(np.radians(8)))[us]
# yeng to'ri: to'g'ri qo'l bo'ylab halqalar
W0 = bil(np.radians(8)); Lu = np.linalg.norm(E - S0); s0, s1 = -.030, Lu + L2 + .030; s = np.linspace(s0, s1, NS); c = np.where(s[:, None] < Lu, S0 + (E - S0) * (s / Lu)[:, None], E + (W0 - E) * ((s - Lu) / L2)[:, None]); f0 = nz(W0 - E); w = 1 / (1 + np.exp(-(s - Lu) / .025)); t = u * (1 - w)[:, None] + f0 * w[:, None]; t /= np.linalg.norm(t, axis=1, keepdims=True); e1 = np.tile(k, (NS, 1)); e2 = np.cross(t, e1); th = np.arange(NA) / NA * 2 * np.pi; D = e1[:, None] * np.cos(th)[None, :, None] + e2[:, None] * np.sin(th)[None, :, None]
R = Nur(P0[uch(F)]); O = np.repeat(c, NA, 0); i, tf, _, _ = R.otib(O, D.reshape(-1, 3)); rad = np.where(i >= 0, tf, np.nan).reshape(NS, NA); rad[rad > .075] = np.nan; med = np.nanmedian(rad, 1); med = np.where(np.isnan(med), np.nanmedian(med), med); rad = np.where(np.isnan(rad), med[:, None], rad); rad = nd.gaussian_filter(rad, (3, 5), mode=('nearest', 'wrap')); ease = np.interp(s, [s0, .05, Lu - .05, Lu, Lu + .06, Lu + L2 - .06, s1], [.010, .012 * KENG, .014 * KENG, .015 * KENG, .014 * KENG, .009 * (KENG + 1) / 2, .0055]); rad = np.maximum(rad, med[:, None] * .9) + ease[:, None]; Y0 = c[:, None] + D * rad[:, :, None]
b = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); ib = lambda P: np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1) # o'yin <-> blender o'qlari
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = NF; BF = int(NF * .55)
def mesh(nm, V, fs): m = bpy.data.meshes.new(nm); m.from_pydata(V.tolist(), [], fs.tolist()); ob = bpy.data.objects.new(nm, m); sc.collection.objects.link(ob); return ob
KN = 9; an = np.linspace(np.radians(8), ang, KN); fr = np.linspace(4, BF, KN).astype(int)
def kalit(ob, L): # shakl kalitlari: har biri o'z kadrida to'liq
    ob.shape_key_add(name='B'); 
    for j, P in enumerate(L):
        q_ = ob.shape_key_add(name='k%d' % j); q_.data.foreach_set('co', b(P).ravel().astype('f4')); q_.slider_max = 1
        for jj in range(len(L)): q_.value = float(jj == j); q_.keyframe_insert('value', frame=int(fr[jj]))
    for fc in _egri(ob.data.shape_keys): 
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
def _egri(sk):
    a = sk.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
qol = mesh('qol', b(P0), F); L = [q.qoy(S0, E, bil(a))[us] for a in an]; kalit(qol, L); mc = qol.modifiers.new('c', 'COLLISION'); qol.collision.thickness_outer = .0025; qol.collision.thickness_inner = .02; qol.collision.cloth_friction = 6
I = np.arange(NS * NA).reshape(NS, NA); J = np.roll(I, -1, 1); fs = np.stack([I[:-1], J[:-1], J[1:], I[1:]], -1).reshape(-1, 4); yg = mesh('yeng', b(Y0.reshape(-1, 3)), fs)
def qisq(a, j): # mahkam halqalar: yelkadagi joyida, bilakdagi bilak bilan aylanadi va 24 mm orqaga suriladi (mato yig'iladi)
    P = Y0.copy(); M = aylan(k, a - np.radians(8)); z = s > Lu; P[z] = (P[z] - E) @ M.T + E; P[-4:] -= (aylan(k, a) @ u) * SUR * min(1, j / (KN - 1) * 1.0); return P.reshape(-1, 3)
kalit(yg, [qisq(a, j) for j, a in enumerate(an)]); vg = yg.vertex_groups.new(name='pin'); vg.add(I[:4].ravel().tolist() + I[-4:].ravel().tolist(), 1, 'REPLACE'); cl = yg.modifiers.new('cl', 'CLOTH'); st = cl.settings; st.quality = 7; st.shrink_min = -SHR; st.mass = .35 * ML; st.tension_stiffness = 30; st.compression_stiffness = 12; st.shear_stiffness = 6; st.bending_stiffness = BE; st.tension_damping = 5; st.compression_damping = 5; st.shear_damping = 5; st.bending_damping = .5; st.air_damping = 1; st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; co = cl.collision_settings; co.collision_quality = 2; co.distance_min = .003; co.use_self_collision = bool(SELF); co.self_distance_min = .004; co.self_friction = 5; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = NF
dg = bpy.context.evaluated_depsgraph_get(); out = {}
for fr_ in range(1, NF + 1):
    sc.frame_set(fr_)
    if fr_ in (1, BF, NF) or fr_ % 20 == 0:
        ev = yg.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); V = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', V); V = ib(V.reshape(-1, 3)); ev.to_mesh_clear(); out[fr_] = V; print(fr_, round(time.time() - t0, 1), 's', V.min(0).round(3), V.max(0).round(3), flush=True)
np.savez(S + f'/work/qol/yeng_{NOM}.npz', Y=out[NF].reshape(NS, NA, 3), Y0=Y0, qol=L[-1], F=F, s=s, S=S0, E=E, W=W, H=H, Lu=Lu, L2=L2, rad=rad)
