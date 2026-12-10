"""Slim pod mould, v2.1 (fit fixes: 0.4 mm gap on the back piece and press block, lead-in chamfers on the
spigot, the press block and the front piece's rim; v2 is kept as slim_pod_mould_v2.py).

v2: a plant pod that is its own water tank, pressed in three printed pieces plus the socket pins.

v2: hollow 3 mm wider; rounded bottom to the hollow; a moulded standpipe that overflows into the pod below
(cascade watering); a 60 mm hexagonal recess in the front; air grooves on the back; a finger notch under the front.
v1 is kept as slim_pod_mould_v1.py.

The pod (same outside as before, so it fits the brackets):
  - solid cork-latex all round, with a hollow inside that opens only through the pod's top flat edge
  - the hollow is formed by a T-shaped plunger slid in through that edge; it holds water up to the plant sockets
  - the three plant sockets break into the front of the hollow, so plugs and roots reach the water

The mould (mould frame: front face down at Zm = 0, pod back at Zm = 100, top flat edge of the pod towards +Y):
  front     one deep piece: makes the faceted front and all six sides, holds the three screw-in socket pins,
            has the plunger port in its top side and a bolt flange round the rim. Stands on six corner feet.
  back      the lid: its face makes the pod's back. Twelve M8 bolts through the two flanges pull it down
            the last 15 mm, so the bolts do the pressing.
  plunger   T-shaped core for the hollow, slid in sideways through the port, held by two M6 bolts.
  press block  (stage 1 only) presses the front layer down to the pin tips, under the back piece.
  strike bar   levels the fill before the back goes on, a little lower over the plunger.
  pins x3   as the previous mould: smooth socket former, coarse thread, knurled head.
Printed in tough resin; every part fits the Photon M7 Max (298 x 164 x 300).
"""
import math, os, json
from build123d import *
from shapely.geometry import Polygon as SPoly, LineString
import bracket as B
import moulded_pod as MP
import pod_mould as PM

AF, CORNER = B.AF, B.CORNER
hexr = lambda af: af / math.sqrt(3)
rhex, hprism = PM.rhex, PM.hprism

# ---- the hollow (pod coordinates: back z = 0, front z = 100, top flat at y = +96)
HW0 = 40.5          # half-width of the hollow at the top edge
ZB0, ZF = 20.0, 60.0  # hollow from z 20 (20 mm back wall) to z 60 (40 mm front wall at the edges, more in the middle)
Y_TOP, Y_BOT = AF / 2, -AF / 2 + 20.0   # through the top edge, down to a 20 mm bottom wall
DRAFT = 1.0         # degrees on the sides and back so the plunger pulls out; none on the front face (the pin tips sit on it)
CAV_R = 6.0
def hw(y): return HW0 - (Y_TOP - y) * math.tan(math.radians(DRAFT))
def zb(y): return ZB0 + (Y_TOP - y) * math.tan(math.radians(DRAFT))

def section(y, inset=0.0, y_for=None):
    yf = y if y_for is None else y_for
    w, z0, z1 = 2 * (hw(yf) - inset), zb(yf) + inset, ZF - inset
    pl = Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))   # local v runs along +z
    return pl * Pos(0, (z0 + z1) / 2) * RectangleRounded(w, z1 - z0, max(1.0, CAV_R - inset))

BOTTOM_R = 10.0     # rounded bottom edges of the hollow
Y_OVF = 16.0        # standpipe top: the overflow level, 5 mm under the lowest side-socket mouth
COL_Z, COL_R, OVF_R = 27.0, 8.0, 3.0   # standpipe: on the hollow's back wall, 16 mm round, 6 mm hole down its middle
HEX_AF, HEX_D, HEX_DRAFT = 60.0, 20.0, 3.0
GROOVES_X, GROOVE_W, GROOVE_D = (-86.0, -52.0, -18.0, 18.0, 52.0, 86.0), 10.0, 3.0
NOTCH_R, NOTCH_C = 14.0, (0.0, -AF / 2, 84.0)

def _shell():
    return loft([section(Y_BOT), section(Y_TOP)])

def hollow_body():
    """The hollow's shape (also the plunger's): drafted, rounded at the bottom."""
    h = _shell()
    for r in (BOTTOM_R, 8.0, 6.0, 0.0):
        if r == 0: break
        try:
            h2 = fillet(h.edges().filter_by_position(Axis.Y, Y_BOT - 0.2, Y_BOT + 0.2), r)
            if h2.is_valid: h = h2; break
        except Exception:
            pass
    return h

def ycyl(r, y0, y1, z, x=0.0):
    return Location((x, y0, z)) * Rotation(-90, 0, 0) * Cylinder(r, y1 - y0, align=(Align.CENTER, Align.CENTER, Align.MIN))

def column():        return ycyl(COL_R, Y_BOT - 12, Y_OVF, COL_Z)
def overflow_bore(): return ycyl(OVF_R, -AF / 2 - 3, Y_OVF + 1, COL_Z)

def hollow(y_top_ext=Y_TOP + 3):
    """The hollow in the pod, running out through the top edge, less the standpipe."""
    return hollow_body() + extrude(section(Y_TOP), amount=y_top_ext - Y_TOP, dir=(0, 1, 0)) - column()

def hex_recess():
    a = HEX_AF - 2 * HEX_D * math.tan(math.radians(HEX_DRAFT))
    return loft([rhex(a, B.MOD_D - HEX_D, 4), rhex(HEX_AF + 0.2, B.MOD_D + 1, 4)])

def notch():
    return Location(NOTCH_C) * Sphere(NOTCH_R)

def back_grooves():
    out = None
    for x in GROOVES_X:
        g = Location((x, 0, -1)) * Box(GROOVE_W, 300, GROOVE_D + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
        out = g if out is None else out + g
    return out

def outside_pod():
    """What the front piece forms: the outside, with the hex recess and the finger notch."""
    return MP.outside() - hex_recess() - notch()

def pod():
    p = outside_pod() - hollow() - overflow_bore() - back_grooves()
    for c, o in MP.socket_axes():
        p -= MP.socket(c, o, bore_len=MP.bore_to_floor(c, o) + MP.overrun(o))
    return p

def to_mould(s):            # pod coordinates -> mould frame (front face down)
    return mirror(s, Plane.XY.offset(B.MOD_D / 2))

# ---- mould parameters (mould frame)
S = 15.0            # collar: the back piece's travel when the bolts pull it home
TOPZ = B.MOD_D + S  # 115: rim of the front piece
W = 7.0             # mould wall
CL = 0.4            # sliding clearance per side (back piece spigot, press block): 0.25 was too tight in print
LEAD = 1.0          # lead-in chamfer on the spigot and press block edges that enter first
RIM_LEAD = 3.0      # lead-in chamfer round the inside of the front piece's rim
FL_T = 10.0         # flange thickness
AF_FL = 256.0       # flange across flats; corners clipped to a circle
FL_CLIP = 138.0
BOLT_R = AF / 2 + W + 13.0      # bolt line, 13 mm out from the wall
BOLT_ALONG = 52.0               # two bolts per side, this far either side of the middle
M8 = 8.6
FOOT_Z = -40.0
PORT_CL = 0.3
HEAD_ZM = (32.0, 88.0)          # plunger head plate, Zm range
HEAD_X = 58.0
BOSS_Y = AF / 2 + W + 10.0      # 113: boss face the plunger head bolts to
INS_X, INS_ZM = 48.0, 60.0      # the two M6 heat-set inserts
THREAD_LEN, HEAD_R, HEAD_T, SEAT_R = 20.0, 16.0, 12.0, 20.0

def bolt_points():
    pts = []
    for k in range(6):
        a = math.radians(90 + 60 * k)            # middle of each side, the top side first
        n = Vector(math.cos(a), math.sin(a)); t = Vector(-n.Y, n.X)
        for s in (-BOLT_ALONG, BOLT_ALONG):
            pts.append((BOLT_R * n.X + s * t.X, BOLT_R * n.Y + s * t.Y))
    return pts

def bolt_holes(z0, h):
    out = None
    for x, y in bolt_points():
        c = Location((x, y, z0 - 1)) * Cylinder(M8 / 2, h + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        out = c if out is None else out + c
    return out

def flange(z0, inner_af):
    f = hprism(AF_FL, z0, FL_T, 12) & Location((0, 0, z0)) * Cylinder(FL_CLIP, FL_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return f - hprism(inner_af, z0 - 1, FL_T + 2, 4)

def outside_scaled(off):
    """The pod's outside grown by about 'off' all round (pod coordinates, front pushed out by 'off')."""
    af = AF + 2 * off
    prism = extrude(rhex(af, 0, CORNER + off), B.MOD_D + off)
    dome = loft([Plane.XY.offset(B.EDGE_D + off) * RegularPolygon(radius=hexr(af) * B.RC / hexr(AF), side_count=6),
                 Plane.XY.offset(B.MOD_D + off) * RegularPolygon(radius=hexr(B.FRONT_AF + 2 * off), side_count=6)])
    return (extrude(rhex(af, 0, CORNER + off), B.EDGE_D + off) + dome) & prism

def pocket():
    return to_mould(outside_pod()) + hprism(AF, B.MOD_D - 0.1, S + 5, CORNER)

# ---- socket pins (frame: tip on the hollow's front face, Zm = 40, axis o pointing out of the pod)
def stations(tip, o, L):
    """Where the thread starts: the first point along the axis where a 30 mm thread clears the pod's outside."""
    pk = to_mould(MP.outside())
    s = L + 4.0
    while s < L + 60:
        test = Plane(origin=tip, z_dir=o) * Location((0, 0, s)) * Cylinder(PM.THREAD_D / 2 + 1, THREAD_LEN, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if (test & pk).volume < 1.0: break
        s += 1.0
    return s, s + THREAD_LEN

def pin(tip, o, c, L):
    s_cb = L - MP.CB_DEPTH
    s_thread, s_seat = stations(tip, o, L)
    ext = MP.overrun(o) + 1
    parts = Location((0, 0, -ext)) * Cylinder(MP.BORE_D / 2 - .05, s_cb + 1 + ext, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts += Location((0, 0, s_cb)) * Cylinder(MP.CB_D / 2 - .05, s_thread - s_cb + .5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts += Location((0, 0, s_thread)) * (Cylinder(PM.THREAD_D / 2 - PM.DEPTH, THREAD_LEN, align=(Align.CENTER, Align.CENTER, Align.MIN)) + PM.helix_thread(PM.THREAD_D, THREAD_LEN))
    parts += Location((0, 0, s_seat)) * extrude(RegularPolygon(radius=HEAD_R, side_count=12), HEAD_T)
    return Plane(origin=tip, z_dir=o) * parts

def pin_cutter(tip, o, L):
    s_thread, s_seat = stations(tip, o, L)
    cut = Location((0, 0, s_thread - PM.PITCH)) * (Cylinder(PM.THREAD_D / 2 - PM.DEPTH + PM.T_CL, THREAD_LEN + 2 * PM.PITCH, align=(Align.CENTER, Align.CENTER, Align.MIN)) + PM.helix_thread(PM.THREAD_D, THREAD_LEN + 2 * PM.PITCH, male=False))
    return Plane(origin=tip, z_dir=o) * cut

def seat_tube(tip, o, L):
    s_thread, s_seat = stations(tip, o, L)
    s_in = L - 4.0
    return Plane(origin=tip + o * s_in, z_dir=o) * Cylinder(SEAT_R, s_seat - s_in, align=(Align.CENTER, Align.CENTER, Align.MIN))

def pin_hole(tip, o, L):
    s_thread, _ = stations(tip, o, L)
    return Plane(origin=tip + o * (L - 25), z_dir=o) * Cylinder(MP.CB_D / 2 + .2, s_thread - L + 25 + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))

def socks():
    return [(tip, o, c, L) for tip, o, c, L in PM.sockets_m()]

# ---- parts
def front():
    outer = to_mould(outside_scaled(W)) + hprism(AF + 2 * W, B.MOD_D - 1, S + 1, CORNER + W)
    body = outer + flange(TOPZ - FL_T, AF + 2)
    for zr in (30.0, 70.0):     # two stiffening hoops round the sides
        body += hprism(AF + 2 * W + 16, zr, 7, CORNER + W + 8) - hprism(AF + 2 * W - 2, zr - 1, 9, CORNER + W)
    rv = hexr(AF + 2 * W)
    for k in range(6):          # corner columns: feet at the bottom, stiffeners up to the upper hoop (clear of the bolt nuts)
        a = math.radians(60 * k)
        body += Location((rv * math.cos(a), rv * math.sin(a), FOOT_Z)) * Cylinder(10, 77.0 - FOOT_Z, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body += Location((0, (AF / 2 + BOSS_Y) / 2, sum(HEAD_ZM) / 2)) * Box(2 * HEAD_X, BOSS_Y - AF / 2, HEAD_ZM[1] - HEAD_ZM[0] + 4)   # plunger boss
    body += Location((0, 0, -24)) * Cylinder(18, 26, align=(Align.CENTER, Align.CENTER, Align.MIN))   # ejector boss
    for tip, o, c, L in socks():
        body += seat_tube(tip, o, L)
    body -= pocket()
    for tip, o, c, L in socks():
        body -= pin_hole(tip, o, L)
        body -= pin_cutter(tip, o, L)
    body -= bolt_holes(TOPZ - FL_T, FL_T)
    body -= loft([rhex(AF, TOPZ - RIM_LEAD, CORNER), rhex(AF + 2 * RIM_LEAD, TOPZ + 0.01, CORNER + RIM_LEAD)])   # lead-in round the rim
    # plunger port, through the top side and the boss
    body -= Location((0, AF / 2 + 20, (40 + 80) / 2)) * Box(2 * (HW0 + PORT_CL), 60, 40 + 2 * PORT_CL)
    for sx in (-1, 1):          # M6 heat-set inserts (8 mm hole, 12 deep) for the plunger bolts
        body -= Location((sx * INS_X, BOSS_Y + 1, INS_ZM)) * Rotation(90, 0, 0) * Cylinder(4.0, 13, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # ejector: 30 mm push disc flush with the bottom of the hex recess, M10 nut trapped underneath
    body -= Location((0, 0, HEX_D - 4)) * Cylinder(15.3, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Location((0, 0, -30)) * Cylinder(5.5, 30 + HEX_D, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # 6.3 mm hole through the bottom side for the steel rod that forms the overflow hole
    body -= Location((0, -AF / 2 - 40, B.MOD_D - COL_Z)) * Rotation(-90, 0, 0) * Cylinder(OVF_R + 0.15, 50, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= Location((0, 0, -25)) * extrude(RegularPolygon(radius=17.4 / math.sqrt(3), side_count=6), 9)
    return body

def vents_front(body):
    """2 mm air vents through the front, wherever they miss the pins and seats."""
    out = body
    for r, a0 in ((70, 0), (70, 60), (70, 120), (70, 180), (70, 240), (70, 300), (40, 270), (40, 210), (40, 330)):
        a = math.radians(a0)
        v = Location((r * math.cos(a), r * math.sin(a), -30)) * Cylinder(PM.VENT / 2, 60, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if all((v & seat_tube(tip, o, L)).volume < 0.01 for tip, o, c, L in socks()):
            out -= v
    return out

def lead_in_cut(af, z_face, r):
    """A ring that chamfers the outer edge of a hexagonal face at z_face by LEAD, for parts that enter upwards-facing pockets face first."""
    keep = hprism(af - 2 * LEAD, z_face - 15, 15, max(1.0, r - LEAD)) + loft([rhex(af - 2 * LEAD, z_face, max(1.0, r - LEAD)), rhex(af + 0.01, z_face + LEAD, r)])
    return hprism(af + 40, z_face - 15, 15 + LEAD, r) - keep

def back():
    af = AF - 2 * CL
    face = hprism(af, B.MOD_D, 7, CORNER - CL)
    wall = hprism(af, B.MOD_D, 40, CORNER - CL) - hprism(af - 12, B.MOD_D - 1, 50, 3)
    lid = face + wall + flange(TOPZ, af - 12)
    lid += to_mould(back_grooves()) & hprism(af, B.MOD_D - GROOVE_D, GROOVE_D + 0.5, CORNER - CL)
    lid += hprism(116, B.MOD_D + 7, 33, 4) - hprism(104, B.MOD_D + 6, 40, 4)
    for k in range(6):
        lid += Location((0, 0, B.MOD_D + 7), (0, 0, 30 + 60 * k)) * Box(af / 2 - 2, 6, 33, align=(Align.MIN, Align.CENTER, Align.MIN))
    lid -= bolt_holes(TOPZ, FL_T)
    ribs = lambda x, y: all(abs(x * math.cos(math.radians(a)) + y * math.sin(math.radians(a))) > 7 for a in (120, 180, 240)) \
        and abs(max(abs(y), abs(x) * math.cos(math.radians(30)) + abs(y) * .5) - 55) > 9
    lid -= PM.vents_grid(B.MOD_D, 7, lambda x, y: PM.in_hex(x, y, af - 16) and ribs(x, y))
    lid -= lead_in_cut(af, B.MOD_D, CORNER - CL)
    return lid

def press_block():
    af = AF - 2 * CL
    blk = hprism(af, 40, 6, CORNER - CL) + (hprism(af, 40, 60, CORNER - CL) - hprism(af - 8, 39, 70, 3))
    for a in (30, 90, 150):
        rib = Location((0, 0, 46), (0, 0, a)) * Box(af - 6, 4, 54, align=(Align.CENTER, Align.CENTER, Align.MIN))
        for s in (-48, 48):
            rib -= Location((0, 0, 0), (0, 0, a)) * Location((s, 0, 82)) * Rotation(90, 0, 0) * Cylinder(13, 20)
        blk += rib
    blk &= hprism(af, 40, 60, CORNER - CL)
    blk -= PM.vents_grid(40, 6, lambda x, y: PM.in_hex(x, y, af - 14) and all(abs(x * math.cos(math.radians(a + 90)) + y * math.sin(math.radians(a + 90))) > 6 for a in (30, 90, 150)))
    blk -= lead_in_cut(af, 40, CORNER - CL)
    return blk

def plunger_pod():
    """The plunger in pod coordinates: core of the hollow, out through the port, then the head plate and handle."""
    core = hollow_body() + extrude(section(Y_TOP), amount=BOSS_Y - Y_TOP, dir=(0, 1, 0))
    inner = loft([section(Y_BOT + 12, 6, Y_BOT), section(Y_TOP, 6)]) + extrude(section(Y_TOP, 6), amount=BOSS_Y - Y_TOP + 20, dir=(0, 1, 0))
    inner -= Location((0, 0, (10 + COL_Z + COL_R + 6) / 2)) * Box(2 * (COL_R + 7), 400, COL_Z + COL_R + 6 - 10)   # solid round the groove
    web = Location((0, (Y_BOT + BOSS_Y) / 2, 40)) * Box(5, BOSS_Y - Y_BOT, 40)
    core = core - inner + (web & core)
    core -= ycyl(COL_R, Y_BOT - 20, Y_OVF, COL_Z)        # groove that forms the standpipe; it slides off as the plunger comes out
    zc = B.MOD_D - sum(HEAD_ZM) / 2
    head = Location((0, BOSS_Y + 5, zc)) * Box(2 * HEAD_X, 10, HEAD_ZM[1] - HEAD_ZM[0])
    head -= Location((0, BOSS_Y + 5, (ZB0 + ZF) / 2)) * Box(2 * HW0 - 16, 12, ZF - ZB0 - 16)       # open end, drains
    for sx in (-1, 1):
        head -= Location((sx * INS_X, BOSS_Y - 1, B.MOD_D - INS_ZM)) * Rotation(-90, 0, 0) * Cylinder(3.3, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
    handle = Location((0, BOSS_Y + 10 + 12, zc)) * Box(70, 24, 14) - Location((0, BOSS_Y + 10 + 9, zc)) * Box(50, 14, 20)
    p = core + head + handle
    # lead-in on the tip's front edge, so it rides over a pin tip that sits a hair proud
    try:
        e = p.edges().filter_by(Axis.X).sort_by(Axis.Y)[0:4].filter_by(lambda e: abs(e.center().Z - ZF) < 0.5)
        p = chamfer(e, 1.5)
    except Exception:
        pass
    return p

def strike_bar():
    """Rides on the front piece's rim; the tooth strikes the fill 10 mm lower over the plunger."""
    bar = Box(290, 16, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
    tooth = Location((0, 0, -10)) * Box(2 * hw(0) - 2, 16, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
    grip = Location((0, 0, 14)) * Box(110, 8, 28, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Location((0, 0, 22)) * Box(84, 12, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return bar + tooth + grip

def ejector_disc():
    return Cylinder(15, 4, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Location((0, 0, -1)) * Cylinder(3, 2.5, align=(Align.CENTER, Align.CENTER, Align.MIN))

def print_pose(s, rot=(0, 0, 0)):
    s = Rotation(*rot) * s
    bb = s.bounding_box()
    return Location((-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z)) * s

def fits(s):
    x, y, z = (round(v) for v in tuple(s.bounding_box().size))
    return (x <= 298 and y <= 164 and z <= 300) or (y <= 298 and x <= 164 and z <= 300)

if __name__ == '__main__':
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slim_pod_mould'); os.makedirs(OUT, exist_ok=True)
    pd = pod(); pd_m = to_mould(pd)
    F = vents_front(front()); BK = back(); PB = press_block(); PL = to_mould(plunger_pod())
    below = Location((0, 0, 40)) * Box(1000, 1000, 1000, align=(Align.CENTER, Align.CENTER, Align.MAX))
    pins = [pin(tip, o, c, L) & below for tip, o, c, L in socks()]
    rod = to_mould(ycyl(OVF_R, -AF / 2 - 60, Y_OVF, COL_Z))     # 6 mm steel rod, 160 mm, pushed in through the bottom side
    print('parts built', flush=True)

    export_step(pd, os.path.join(OUT, 'pod_self_watering.step')); export_stl(pd, os.path.join(OUT, 'pod_self_watering.stl'), tolerance=0.05, angular_tolerance=0.1)
    parts = {'front': (F, (90, 0, 0)), 'back': (BK, (90, 0, 0)), 'plunger': (PL, (-90, 0, 0)), 'press_block': (PB, (90, 0, 0)),
             'strike_bar': (strike_bar(), (0, 0, 0)), 'ejector_disc': (ejector_disc(), (0, 0, 0))}
    info = {}
    for n, (s, rot) in parts.items():
        p = print_pose(s, rot)
        export_stl(p, os.path.join(OUT, 'print_' + n + '.stl'), tolerance=0.05, angular_tolerance=0.1); export_step(p, os.path.join(OUT, 'print_' + n + '.step'))
        info[n] = {'mm': [round(v) for v in tuple(p.bounding_box().size)], 'ml': round(s.volume / 1000), 'valid': s.is_valid, 'fits_M7Max': fits(p)}
    pn = print_pose(pins[1])
    export_stl(pn, os.path.join(OUT, 'print_pin_x3.stl'), tolerance=0.03, angular_tolerance=0.05); export_step(pn, os.path.join(OUT, 'print_pin_x3.step'))
    info['pin_x3'] = {'mm': [round(v) for v in tuple(pn.bounding_box().size)], 'ml': round(pins[1].volume / 1000), 'valid': pins[1].is_valid}
    export_step(Compound(children=[F, BK, PL, pd_m, rod] + pins, label='Stage 2 closed with the pod'), os.path.join(OUT, 'stage2_closed_with_pod.step'))
    export_step(Compound(children=[F, BK, PB] + pins, label='Stage 1 closed'), os.path.join(OUT, 'stage1_closed.step'))

    def ov(a, b): return round((a & b).volume, 1)
    hol_m = to_mould(hollow())
    nut_zone = None
    for x, y in bolt_points():   # M8 washer and nut hanging under the front flange
        n = Location((x, y, TOPZ - FL_T - 13)) * Cylinder(9, 13, align=(Align.CENTER, Align.CENTER, Align.MIN))
        nut_zone = n if nut_zone is None else nut_zone + n
    checks = {
        'pod_vs_front': ov(pd_m, F), 'pod_vs_back': ov(pd_m, BK), 'pod_vs_plunger': ov(pd_m, PL), 'pod_vs_pins': round(sum(ov(pd_m, p) for p in pins), 1),
        'pins_vs_front': round(sum(ov(p, F) for p in pins), 1), 'pins_vs_plunger': round(sum(ov(p, PL) for p in pins), 1),
        'pin_tip_gap_to_plunger_mm': round(min(p.distance_to(PL) for p in pins), 2),
        'plunger_vs_front': ov(PL, F), 'plunger_vs_back': ov(PL, BK), 'back_vs_front': ov(BK, F),
        'press_block_vs_front': ov(PB, F), 'press_block_vs_pins': round(sum(ov(PB, p) for p in pins), 1),
        'press_block_gap_to_pins_mm': round(min(p.distance_to(PB) for p in pins), 2),
        'rod_vs_pod': ov(rod, pd_m), 'rod_vs_plunger': ov(rod, PL), 'rod_gap_to_plunger_mm': round(rod.distance_to(PL), 2), 'rod_vs_front': ov(rod, F),
        'hex_recess_vs_sockets': round(sum((hex_recess() & MP.socket(c, o, 80)).volume for c, o in MP.socket_axes()), 1),
        'notch_vs_hollow_gap_mm': round(notch().distance_to(hollow()), 1), 'recess_wall_to_hollow_mm': round(B.MOD_D - HEX_D - ZF, 1),
        'nuts_vs_plunger': ov(nut_zone, PL), 'nuts_vs_front_body': ov(nut_zone, F),
        'lowest_pin_head_Zm': round(min(p.bounding_box().min.Z for p in pins), 1), 'feet_Zm': FOOT_Z,
    }
    # how each socket meets the hollow: share of the 16 mm bore that opens into it
    opens = []
    for c, o in MP.socket_axes():
        Lb = MP.bore_to_floor(c, o) + MP.overrun(o)
        bore = Plane(origin=c, z_dir=-o) * Cylinder(MP.BORE_D / 2, Lb + 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
        face = Location((0, 0, ZF - 0.3)) * Box(400, 400, 0.4)      # thin slab just inside the hollow's front face
        a_bore = (bore & face).volume; a_open = (bore & face & hollow()).volume
        opens.append(round(100 * a_open / a_bore))
    # water: it can rise until it reaches the lowest outer mouth of a socket
    level = Y_OVF
    hol = hollow(); water = hol & Location((0, level, 50)) * Box(400, 400, 400, align=(Align.CENTER, Align.MAX, Align.CENTER))
    # thinnest wall round the hollow, across the pod (a slice at mid-depth)
    vx = [(hexr(AF) * math.cos(math.radians(60 * k)), hexr(AF) * math.sin(math.radians(60 * k))) for k in range(7)]
    sides = LineString(vx[0:2])   # the upper right slanted side (the top flat is where the hollow opens)
    side = LineString([(hw(Y_BOT), Y_BOT), (HW0, Y_TOP)])
    thin = round(side.distance(sides) - CORNER * (1 / math.sin(math.radians(60)) - 1), 1)
    # fill volumes: stage 1 front layer, stage 2 the rest
    front_layer = pd & Location((0, 0, (ZF + B.MOD_D) / 2)) * Box(400, 400, B.MOD_D - ZF)
    info['pod'] = {'solid_litres': round(pd.volume / 1e6, 2), 'mass_g_at_0.25': round(pd.volume / 1000 * 0.25), 'hollow_litres': round(hol.volume / 1e6, 2),
                   'water_litres_to_overflow': round(water.volume / 1e6, 2), 'overflow_level_y': round(level, 1), 'lowest_side_socket_mouth_y': round(min(c.Y for c, o in MP.socket_axes()) - MP.BORE_D / 2, 1),
                   'overflow_exit_xz': [0, COL_Z], 'pod_below_opening_x_z': [[-HW0, HW0], [ZB0, ZF]],
                   'socket_bore_open_into_hollow_pct': opens, 'thinnest_side_wall_at_top_corners_mm': thin,
                   'top_opening_mm': [round(2 * HW0), round(ZF - ZB0)], 'valid': pd.is_valid,
                   'stage1_front_layer_litres': round(front_layer.volume / 1e6, 2), 'stage2_litres': round((pd.volume - front_layer.volume) / 1e6, 2),
                   'previous_moulded_pod_solid_litres': round(MP.pod().volume / 1e6, 2)}
    info['checks_mm3'] = checks
    info['resin_ml_total'] = sum(v['ml'] for k, v in info.items() if isinstance(v, dict) and 'ml' in v) + 2 * info['pin_x3']['ml']
    json.dump(info, open(os.path.join(OUT, 'numbers.json'), 'w'), indent=1); print(json.dumps(info, indent=1))
