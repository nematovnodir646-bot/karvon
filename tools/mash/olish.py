# 1-bosqich: .blend / .obj dan uchburchaklar (nuqta, normal, UV, material, obyekt) -> npz; asl fayl o'zgarmaydi
# python olish.py <mashina> <fayl> <chiqish.npz> ["obyekt=daraja,..."]
import bpy, sys, numpy as np
car, f, out = sys.argv[1:4]; lv = dict((k, int(q)) for k, q in (x.split('=') for x in sys.argv[4].split(','))) if len(sys.argv) > 4 else {}
CAP = {'m4': 2, 'svj': 1, 't4': 3, 'chiron': 0, 'r8': 2, 'm3': 3, 'agera': 2}[car]
SKIP = {'m4': {'Ground', 'Windscreen_for_lattice', 'Duplication_Plane_Tyre', 'Duplication_Plane_Tyre_2', 'Duplication_Plane_Tyre_3'}, 'svj': {'Background_Plane'}, 't4': {'Plane.003'}, 'chiron': set(), 'r8': {'Audi.001', 'Turn table', 'ground', 'Plane.001', 'Brake', 'Circle.000', 'Plane.003', 'Plane', 'NurbsCircle', 'NurbsPath'}, 'm3': {'Earth', 'Light_Plane'}, 'agera': {'Background_Plane'}}[car]
if f.endswith('.obj'): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.obj_import(filepath=f, forward_axis='NEGATIVE_Z', up_axis='Y')
else: bpy.ops.wm.open_mainfile(filepath=f, load_ui=False, use_scripts=False)
S = bpy.context.scene; objs = [o for o in S.objects if o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE') and o.name not in SKIP and not o.name.startswith('WGT') and not o.hide_render]
for o in objs:
    for m in o.modifiers:
        if m.type == 'SUBSURF': l = lv[o.name] if o.name in lv else min(max(m.levels, m.render_levels), CAP); m.levels = m.render_levels = l; m.show_viewport = True
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
P, N, UV, M, O, mats, names = [], [], [], [], [], [], []
for o in objs:
    e = o.evaluated_get(dg); me = e.to_mesh(); 
    if me is None: continue
    me.calc_loop_triangles(); T = len(me.loop_triangles)
    if not T: e.to_mesh_clear(); continue
    nv = len(me.vertices); co = np.empty(nv * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); W = np.array(o.matrix_world); co = co @ W[:3, :3].T.astype('f4') + W[:3, 3].astype('f4')
    tv = np.empty(T * 3, 'i4'); me.loop_triangles.foreach_get('vertices', tv); tl = np.empty(T * 3, 'i4'); me.loop_triangles.foreach_get('loops', tl); mi = np.empty(T, 'i4'); me.loop_triangles.foreach_get('material_index', mi)
    nl = len(me.loops); no = np.empty(nl * 3, 'f4'); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3) @ np.linalg.inv(W[:3, :3]).astype('f4'); no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)
    if np.linalg.det(W[:3, :3]) < 0: tv = tv.reshape(-1, 3)[:, ::-1].ravel(); tl = tl.reshape(-1, 3)[:, ::-1].ravel()
    uv = np.zeros((nl, 2), 'f4')
    if me.uv_layers.active: q = np.empty(nl * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', q); uv = q.reshape(-1, 2)
    P.append(co[tv].reshape(T, 3, 3)); N.append(no[tl].reshape(T, 3, 3)); UV.append(uv[tl].reshape(T, 3, 2)); sl = [s.material.name if s.material else '-' for s in o.material_slots] or ['-']; g = []
    for s in sl:
        if s not in mats: mats.append(s)
        g.append(mats.index(s))
    M.append(np.array(g, 'i2')[np.minimum(mi, len(g) - 1)]); names.append(o.name); O.append(np.full(T, len(names) - 1, 'i2')); e.to_mesh_clear()
P, N, UV, M, O = (np.concatenate(x) for x in (P, N, UV, M, O)); np.savez(out, P=P, N=N, UV=UV, M=M, O=O, mats=np.array(mats), objs=np.array(names)); print(car, len(P), 'uchburchak', len(mats), 'material', len(names), 'obyekt', P.reshape(-1, 3).min(0).round(3), P.reshape(-1, 3).max(0).round(3))
