"""Export the test-cup mould meshes for the 3D viewer page: model position and print position."""
import json, base64, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_cup_mould as T
from build123d import *

def mesh(s, tol=0.08):
    v, f = s.tessellate(tol, 0.2)
    pos = np.array([[p.X, p.Y, p.Z] for p in v], dtype=np.float32)
    idx = np.array(f, dtype=np.uint32)
    return {'p': base64.b64encode(pos.tobytes()).decode(), 'i': base64.b64encode(idx.tobytes()).decode(), 'n': len(f)}

parts = {'base': T.base(), 'ring': T.ring(), 'collar': T.collar(), 'piston': T.piston()}
out = {'model': {k: mesh(v) for k, v in parts.items()}, 'plate': {k: mesh(T.on_plate(k, v)) for k, v in parts.items()},
       'cup': mesh(T.cup()), 'plateSize': T.PLATE}
out['model']['cup'] = out.pop('cup')
s = json.dumps(out)
open(sys.argv[1], 'w').write(s)
print(len(s) // 1024, 'KB', {k: v['n'] for k, v in out['model'].items()})
