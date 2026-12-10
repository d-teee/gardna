"""Corner node v4: made to be bought in.
Body: a Y-section oak moulding (three 6 mm arms at 120 degrees, so the gaps between arms ARE the 120-degree V grooves,
apex 3.46 mm from the centre, exactly as before), cut to 84.8 mm (1.5 mm proud of the pod faces), one centre hole.
Cap: one turned oak piece, 30 mm across, with a shallow recess that drops over the proud end of the body (locates it)
and a 10 x 3 mm magnet that grabs the countersunk screw head. No pins, no glue-up, no front half."""
import math, json
from build123d import *
OUT = '.'
ARM_T, ARM_R, POD_D, PROUD = 6.0, 11.0, 83.3, 1.5
BODY_L = POD_D + PROUD
HOLE_D, CSK_D = 5.5, 10.0
CAP_D, CAP_T, CAP_R = 30.0, 9.0, 2.5
REC_D, REC_T = 23.0, PROUD + 0.1
MAG_D, MAG_T = 10.2, 3.1
def ypts():
    pts = []
    for th in (30, 150, 270):
        d = (math.cos(math.radians(th)), math.sin(math.radians(th))); n = (-d[1], d[0])
        pts += [(ARM_R * d[0] - ARM_T / 2 * n[0], ARM_R * d[1] - ARM_T / 2 * n[1]), (ARM_R * d[0] + ARM_T / 2 * n[0], ARM_R * d[1] + ARM_T / 2 * n[1])]
        a = math.radians(th + 60); apex = ARM_T / 2 / math.sin(math.radians(60))
        pts.append((apex * math.cos(a), apex * math.sin(a)))
    return pts
with BuildSketch() as sk:
    Polygon(*ypts(), align=None)
    fillet([v for v in sk.vertices() if math.hypot(v.X, v.Y) > 10], 1.0)
prof = sk.sketch
body = extrude(prof, BODY_L)
body -= Pos(0, 0, -1) * Cylinder(HOLE_D / 2, BODY_L + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
csk_h = (CSK_D - HOLE_D) / 2
body -= Pos(0, 0, BODY_L - csk_h) * Cone(HOLE_D / 2, CSK_D / 2, csk_h + .01, align=(Align.CENTER, Align.CENTER, Align.MIN))
cap = Cylinder(CAP_D / 2, CAP_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
cap = fillet(cap.edges().group_by(Axis.Z)[-1], CAP_R)
cap -= Pos(0, 0, -.01) * Cylinder(REC_D / 2, REC_T + .01, align=(Align.CENTER, Align.CENTER, Align.MIN))
cap -= Pos(0, 0, REC_T - .01) * Cylinder(MAG_D / 2, MAG_T + .01, align=(Align.CENTER, Align.CENTER, Align.MIN))
for name, part in (('node_body', body), ('node_cap', cap)):
    export_step(part, f'{OUT}/{name}.step'); export_stl(part, f'{OUT}/{name}.stl', tolerance=.01, angular_tolerance=.1)
# profile outline for the drawing (densely sampled)
edges = prof.edges()
outline = []
for w in prof.faces()[0].outer_wire().edges():
    outline += [(p.X, p.Y) for p in [w.position_at(i / 12) for i in range(12)]]
bb = prof.bounding_box()
rmax = max(math.hypot(*p) for p in outline)
J = {'arm_t': ARM_T, 'arm_r': ARM_R, 'apex': ARM_T / 2 / math.sin(math.radians(60)), 'body_l': BODY_L, 'pod_d': POD_D, 'proud': PROUD,
     'hole_d': HOLE_D, 'csk_d': CSK_D, 'cap_d': CAP_D, 'cap_t': CAP_T, 'cap_r': CAP_R, 'rec_d': REC_D, 'rec_t': REC_T, 'mag_d': MAG_D, 'mag_t': MAG_T,
     'prof_w': bb.size.X, 'prof_h': bb.size.Y, 'prof_ymin': bb.min.Y, 'prof_ymax': bb.max.Y, 'rmax': rmax, 'body_vol_cm3': body.volume / 1000, 'cap_vol_cm3': cap.volume / 1000,
     'outline': [[round(x, 3), round(y, 3)] for x, y in outline]}
json.dump(J, open(f'{OUT}/node4_numbers.json', 'w'), indent=1)
print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in J.items() if k != 'outline'})
