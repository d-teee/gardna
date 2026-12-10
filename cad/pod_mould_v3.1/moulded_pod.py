"""Plant pod, moulded version: compression-moulded cork granules with a prevulcanised latex binder.

Same outside as the routed pod (192 mm across flats, 100 deep, faceted front, three angled plant sockets), so it fits
the same brackets. The back is now a hexagonal cavity that follows the outside, with 20 mm walls, for a separate tank
insert. The plant socket bores break through into the cavity, so the plugs (or wicks) reach the tank.

Moulding notes that shape the geometry:
  - It is moulded front-down. The front former makes the facets and front face; the plunger's core makes the cavity.
  - The cavity tapers 2 degrees, narrowing towards the front, so the core pulls out of the pressed cork.
  - The sockets are formed by screw-out pins whose tips land on the core's face, so each bore ends exactly at the
    cavity floor.
Coordinates as bracket.py: back face on the wall at z = 0, front at z = 100, top +Y.
"""
import math, os, json
from build123d import *
import bracket as B

WALL = 20.0                 # side walls round the cavity
CAV_AF = B.AF - 2 * WALL    # 152 across flats at the back
CAV_D = 60.0                # cavity depth from the back; leaves 20 mm under the front facets (which start at 80)
CAV_DRAFT = 2.0             # degrees, narrowing towards the front, for the core to pull out
CAV_R = 6.0                 # inside corner radius
CB_D, CB_DEPTH, BORE_D = 24.0, 15.0, 16.0   # socket counterbore and bore, as the routed pod

hexr = lambda af: af / math.sqrt(3)
def rhex(af, z, r):
    return Plane.XY.offset(z) * fillet(RegularPolygon(radius=hexr(af), side_count=6).vertices(), r)

def outside():
    prism = extrude(rhex(B.AF, 0, B.CORNER), B.MOD_D)
    dome = loft([Plane.XY.offset(B.EDGE_D) * RegularPolygon(radius=B.RC, side_count=6),
                 Plane.XY.offset(B.MOD_D) * RegularPolygon(radius=hexr(B.FRONT_AF), side_count=6)])
    return (extrude(rhex(B.AF, 0, B.CORNER), B.EDGE_D) + dome) & prism

def cavity():
    af_front = CAV_AF - 2 * CAV_D * math.tan(math.radians(CAV_DRAFT))
    return loft([rhex(CAV_AF, -0.01, CAV_R), rhex(af_front, CAV_D, CAV_R)])

def socket_axes():
    """(entry point on the facet, unit vector pointing out of the pod) for the three sockets."""
    out = []
    for phi, side in ((30, 1), (90, 0), (150, -1)):
        f = math.radians(phi); rm = (B.AF / 2 + B.FRONT_AF / 2) / 2
        c = Vector(rm * math.cos(f), rm * math.sin(f), B.EDGE_D + (B.MOD_D - B.EDGE_D) / 2)
        o = Vector(side * math.tan(math.radians(B.SOCKET_SPLAY)), math.tan(math.radians(B.SOCKET_UP)), 1).normalized()
        out.append((c, o))
    return out

def socket(c, o, bore_len=80.0):
    """Counterbore plus bore, running in until it is well past the cavity floor (the cavity cut trims it)."""
    into = -o
    cb = Plane(origin=c + o * 8, z_dir=into) * Cylinder(CB_D / 2, 8 + CB_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bore = Plane(origin=c, z_dir=into) * Cylinder(BORE_D / 2, bore_len, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return cb + bore

def bore_to_floor(c, o):
    """Length along the bore from the facet entry point to the cavity floor plane (z = CAV_D)."""
    into = -o
    return (c.Z - CAV_D) / -into.Z

def overrun(o):
    """The bore runs in at an angle, so it has to go this much past the point where its centre line meets the
    floor before the whole circle has broken through."""
    return BORE_D / 2 * math.tan(math.acos(min(1.0, abs(o.Z)))) + 1.0

def pod():
    part = outside() - cavity()
    for c, o in socket_axes():
        part -= socket(c, o, bore_len=bore_to_floor(c, o) + overrun(o))
    return part

if __name__ == '__main__':
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'moulded_pod'); os.makedirs(OUT, exist_ok=True)
    p = pod(); cav = cavity()
    export_step(p, os.path.join(OUT, 'plant_pod_moulded.step')); export_stl(p, os.path.join(OUT, 'plant_pod_moulded.stl'), tolerance=0.05, angular_tolerance=0.1)
    export_step(cav, os.path.join(OUT, 'tank_space_reference.step'))
    old = B.module()
    # checks: each bore opens into the cavity floor inside the cavity, the walls are 20 mm, nothing breaks through outside
    opens = []
    for c, o in socket_axes():
        L = bore_to_floor(c, o); tip = c + (-o) * L
        af_floor = CAV_AF - 2 * CAV_D * math.tan(math.radians(CAV_DRAFT))
        inside = max(abs(tip.Y), abs(tip.X) * math.cos(math.radians(30)) + abs(tip.Y) * 0.5) + BORE_D / 2 / math.cos(math.radians(40)) < af_floor / 2 - CAV_R / 2
        opens.append({'tip_xy': [round(tip.X, 1), round(tip.Y, 1)], 'bore_mm': round(L, 1), 'opening_clear_of_cavity_walls': inside})
    rho = 0.25  # g/cm3, a typical cork-rubber composite; check against your mix
    nums = {'outside_af_mm': B.AF, 'depth_mm': B.MOD_D, 'walls_mm': WALL, 'cavity_af_back_front_mm': [CAV_AF, round(CAV_AF - 2 * CAV_D * math.tan(math.radians(CAV_DRAFT)), 1)],
            'cavity_depth_mm': CAV_D, 'cavity_litres': round(cav.volume / 1e6, 2), 'solid_cork_litres': round(p.volume / 1e6, 2),
            'routed_pod_solid_litres': round(old.volume / 1e6, 2), 'mass_g_at_0.25': round(p.volume / 1000 * rho), 'sockets': opens,
            'outside_unchanged_mm3': round((outside() - (p + cav + Compound(children=[socket(c, o, bore_to_floor(c, o) + overrun(o)) for c, o in socket_axes()]))).volume, 2),
            'cork_left_in_each_bore_mm3': [round((p & socket(c, o, bore_to_floor(c, o) + overrun(o))).volume, 2) for c, o in socket_axes()],
            'valid': p.is_valid}
    json.dump(nums, open(os.path.join(OUT, 'numbers.json'), 'w'), indent=1); print(json.dumps(nums, indent=1))
