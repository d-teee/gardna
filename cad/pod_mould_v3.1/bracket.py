"""trella wall system, draft 2: module constants and the routed module (restored subset: what the pod and
mould scripts use). Coordinates: X across the wall, Y up the wall, Z out of the wall (the wall face is Z = 0)."""
import math
from build123d import *

AF = 192.0          # module across flats
RC = AF / math.sqrt(3)  # hexagon circumradius
MOD_D = 100.0       # module depth
EDGE_D = 80.0       # the front facets start here and rise to the flat front face
FRONT_AF = 40.0     # flat front face across flats
CORNER = 8.0        # rounded vertical corners
G = 2.5             # seam between modules
SOCKET_UP = 40.0    # plant sockets point up and out at this angle above horizontal
SOCKET_SPLAY = 30.0 # the two side sockets also turn outwards by this much
P = AF + G
PITCH = P * math.cos(math.radians(30))


def module():
    """One solid block of cork: hexagon, faceted front, routed water cavity, three angled plant sockets."""
    hexr = lambda af: af / math.sqrt(3)
    prism = extrude(fillet(RegularPolygon(radius=RC, side_count=6).vertices(), CORNER), MOD_D)
    dome = loft([Plane.XY.offset(EDGE_D) * RegularPolygon(radius=RC, side_count=6),
                 Plane.XY.offset(MOD_D) * RegularPolygon(radius=hexr(FRONT_AF), side_count=6)])
    part = (extrude(fillet(RegularPolygon(radius=RC, side_count=6).vertices(), CORNER), EDGE_D) + dome) & prism
    cav_c = Vector(0, AF / 2 - 70, MOD_D / 2)
    part -= Location(cav_c) * Box(72, 140, 58)
    rise = MOD_D - EDGE_D
    for phi, side in ((30, 1), (90, 0), (150, -1)):
        f = math.radians(phi); rm = (AF / 2 + FRONT_AF / 2) / 2
        c = Vector(rm * math.cos(f), rm * math.sin(f), EDGE_D + rise / 2)
        out = Vector(side * math.tan(math.radians(SOCKET_SPLAY)), math.tan(math.radians(SOCKET_UP)), 1).normalized()
        into = -out
        part -= Plane(origin=c + out * 8, z_dir=into) * Cylinder(12, 8 + 15, align=(Align.CENTER, Align.CENTER, Align.MIN))
        part -= Plane(origin=c, z_dir=into) * Cylinder(8, 60, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return part
