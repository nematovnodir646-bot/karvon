# 1-bosqich (to'qqiz yangi mashina): .fbx / .obj / .glb dan uchburchaklar -> ex_<mashina>.npz (P, N, UV, M, O, mats, objs) va materiallar ro'yxati (rang, tekstura) mt_<mashina>.json
# python ol9.py <mashina> <fayl> <chiqish papkasi>
import bpy, sys, json, os, numpy as np
car, f, out = sys.argv[1:4]; bpy.ops.wm.read_factory_settings(use_empty=True); e = f.lower().rsplit('.', 1)[1]
if e == 'fbx': bpy.ops.wm.fbx_import(filepath=f)
elif e == 'obj': bpy.ops.wm.obj_import(filepath=f, forward_axis='NEGATIVE_Z', up_axis='Y', use_split_objects=True)
else: bpy.ops.import_scene.gltf(filepath=f)
S = bpy.context.scene; objs = [o for o in S.objects if o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE')]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
P, N, UV, M, O, mats, names = [], [], [], [], [], [], []
for o in objs:
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    if me is None: continue
    me.calc_loop_triangles(); T = len(me.loop_triangles)
    if not T: ev.to_mesh_clear(); continue
    nv = len(me.vertices); co = np.empty(nv * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype('f8'); W = np.array(o.matrix_world); co = co @ W[:3, :3].T + W[:3, 3]
    tv = np.empty(T * 3, 'i4'); me.loop_triangles.foreach_get('vertices', tv); tl = np.empty(T * 3, 'i4'); me.loop_triangles.foreach_get('loops', tl); mi = np.empty(T, 'i4'); me.loop_triangles.foreach_get('material_index', mi)
    nl = len(me.loops); no = np.empty(nl * 3, 'f4'); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3).astype('f8') @ np.linalg.inv(W[:3, :3]); no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-12)
    if np.linalg.det(W[:3, :3]) < 0: tv = tv.reshape(-1, 3)[:, ::-1].ravel(); tl = tl.reshape(-1, 3)[:, ::-1].ravel()
    uv = np.zeros((nl, 2), 'f4')
    if me.uv_layers.active: q = np.empty(nl * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', q); uv = q.reshape(-1, 2)
    P.append(co[tv].reshape(T, 3, 3).astype('f4')); N.append(no[tl].reshape(T, 3, 3).astype('f4')); UV.append(uv[tl].reshape(T, 3, 2)); sl = [s.material.name if s.material else '-' for s in o.material_slots] or ['-']; g = []
    for s in sl:
        if s not in mats: mats.append(s)
        g.append(mats.index(s))
    M.append(np.array(g, 'i4')[np.minimum(mi, len(g) - 1)]); names.append(o.name); O.append(np.full(T, len(names) - 1, 'i4')); ev.to_mesh_clear()
P, N, UV, M, O = (np.concatenate(x) for x in (P, N, UV, M, O)); np.savez(os.path.join(out, f'ex_{car}.npz'), P=P, N=N, UV=UV, M=M, O=O, mats=np.array(mats), objs=np.array(names))
J = {}
for m in mats:
    b = bpy.data.materials.get(m); d = {}
    if b and b.node_tree:
        for n in b.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': d.update(rang=[round(x, 3) for x in n.inputs['Base Color'].default_value[:3]], metal=round(n.inputs['Metallic'].default_value, 2), gadir=round(n.inputs['Roughness'].default_value, 2), alfa=round(n.inputs['Alpha'].default_value, 2))
            if n.type == 'TEX_IMAGE' and n.image: d.setdefault('tx', []).append([os.path.basename(n.image.filepath.replace('\\', '/')) or n.image.name, sorted({l.to_socket.name for x in n.outputs for l in x.links})])
    J[m] = d
json.dump(J, open(os.path.join(out, f'mt_{car}.json'), 'w'), ensure_ascii=False, indent=0); q = P.reshape(-1, 3); print(car, len(P), 'uchburchak', len(mats), 'material', len(names), 'obyekt', q.min(0).round(3), q.max(0).round(3), flush=True)
