"""Swap the website viewer's node mesh for the v4 node (Y body + turned cap). Grooves rotated to 60/180/300 so layout.json rotations still apply."""
import json, base64, os, numpy as np, trimesh
from build123d import *
OUT = '../../gardna-site-v2/assets/3d'
def to_tm(shape, tol, ang):
    vs, ts = shape.tessellate(tol, ang)
    m = trimesh.Trimesh(np.array([[p.X, p.Y, p.Z] for p in vs]), np.array(ts), process=True); m.merge_vertices(); return m
body = Rot(0, 0, -30) * import_step('corner_nodes_v4/node_body.step')
cap = Pos(0, 0, 83.3) * import_step('corner_nodes_v4/node_cap.step')
m = to_tm(Compound(children=[body, cap]), 0.06, 0.12)
s = trimesh.graph.smooth_shade(m, angle=np.radians(40))
v, n, f = s.vertices.astype(np.float32), s.vertex_normals.astype(np.float32), s.faces.astype(np.uint32)
an = np.abs(n); sel = np.where((an[:, 2] >= an[:, 0]) & (an[:, 2] >= an[:, 1]), 0, np.where(an[:, 0] >= an[:, 1], 1, 2))
uv_mm = 25.0
u = np.choose(sel, [v[:, 0], v[:, 1], v[:, 0]]) / uv_mm; w = np.choose(sel, [v[:, 1], v[:, 2], v[:, 2]]) / uv_mm
uvs = np.stack([u, w], 1).astype(np.float32)
raw = np.array([len(v), len(f)], np.uint32).tobytes() + (v / 1000).astype(np.float32).tobytes() + n.tobytes() + uvs.tobytes() + f.tobytes()
json.dump({'format': 'gardna-mesh-1', 'data': base64.b64encode(raw).decode()}, open(f'{OUT}/node.json', 'w'))
print(len(v), 'verts', len(f), 'tris', os.path.getsize(f'{OUT}/node.json') // 1024, 'KB')
