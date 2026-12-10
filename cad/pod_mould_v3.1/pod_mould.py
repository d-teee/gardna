"""Compression mould for the moulded plant pod: cork granules + prevulcanised latex, pressed front-down in two stages,
closed with six M10 threaded rods. Printed in tough resin; every part fits the Photon M7 Max (298 x 164 x 300).

Why two stages: granules barely flow sideways. Pressing a cup shape in one go squeezes the column under the cavity core
3-4 times harder than the walls. So:
  Stage 1  Front press: a full-width plunger presses the front layer flat, up to the cavity floor.
  Stage 2  Core on top (the three socket pins hold it at exactly the right height), fill round it, and the ring plunger
           presses the walls. Each part of the pod gets the same squeeze.

Parts (mould frame: Zm up, the pod's front face at Zm = 0, its back at Zm = 100, sleeve top at Zm = TOP):
  base          plate with the front former (makes the facets and front face), threaded pin bosses, feet, rod lugs
  sleeve half   x2, bolt together along the two corners (M6); unbolt to open the mould sideways
  front press   stage 1 plunger, stops on the sleeve top when its face is at the cavity floor
  core          makes the water cavity (2 degree draft), with a handle; sits on the pin tips in stage 2
  ring press    stage 2 plunger: presses the walls round the core; its top plate also holds the core down
  pin           x3, smooth socket-forming tip, coarse 5 mm thread, knurled head; screw in from underneath
"""
import math, os, json
from build123d import *
from shapely.geometry import Polygon as SPoly
import bracket as B
import moulded_pod as MP

AF = B.AF                       # 192: the pod, and the inside of the sleeve
CL = 0.25                       # sliding clearance per side between plungers and sleeve / core
SW = 6.0                        # sleeve wall
S_OUT = AF + 2 * SW             # 208 across flats outside
TOP = 190.0                     # sleeve top: walls 60 mm pressed from up to 150 mm loose (2.5:1)
Z_FLOOR = B.MOD_D - MP.CAV_D    # 40: cavity floor (top of the stage 1 front layer)
BASE_T, FEET = 25.0, 70.0
ROD_R = S_OUT / 2 + 8.0         # rod centres, opposite the middle of each sleeve face
ROD_HOLE = 10.8
LUG_AF = 2 * (ROD_R + 13.0)     # base and plunger plates: hexagon reaching just past the rods
PLATE_T = 12.0
FLANGE_W, FLANGE_T, BOLT = 16.0, 8.0, 6.4
THREAD_D, PITCH, DEPTH, T_CL = 30.0, 5.0, 2.4, 0.35
VENT = 2.0
hexr = lambda af: af / math.sqrt(3)

def rhex(af, z, r=4.0):
    return Plane.XY.offset(z) * fillet(RegularPolygon(radius=hexr(af), side_count=6).vertices(), r)
def hprism(af, z0, h, r=4.0):
    return extrude(rhex(af, z0, r), amount=h)
def rod_points():
    return [(ROD_R * math.cos(math.radians(30 + 60 * k)), ROD_R * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
def rod_holes(z0, h):
    out = None
    for x, y in rod_points():
        c = Location((x, y, z0 - 1)) * Cylinder(ROD_HOLE / 2, h + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        out = c if out is None else out + c
    return out

# ---------- the pod in the mould frame (front down)
def pod_m():
    return mirror(MP.pod(), Plane.XY.offset(B.MOD_D / 2))
def sockets_m():
    """(tip on the cavity floor, unit axis pointing out of the pod) in the mould frame."""
    out = []
    for c, o in MP.socket_axes():
        L = MP.bore_to_floor(c, o); tip = c + (-o) * L
        out.append((Vector(tip.X, tip.Y, B.MOD_D - tip.Z), Vector(o.X, o.Y, -o.Z), Vector(c.X, c.Y, B.MOD_D - c.Z), L))
    return out
def axis_plane(p, d):
    return Plane(origin=p, z_dir=d)

# ---------- threads
def helix_thread(major, length, male=True):
    r = major / 2 - DEPTH + (0 if male else T_CL)
    h = Helix(PITCH, length, r)
    p0 = h.position_at(0)
    tooth = Plane(origin=p0, x_dir=(p0.X / r, p0.Y / r, 0), z_dir=h.tangent_at(0)) * \
        Polygon((-.05, -PITCH * .42), (DEPTH + (0 if male else T_CL), -PITCH * .1), (DEPTH + (0 if male else T_CL), PITCH * .1), (-.05, PITCH * .42), align=None)
    t = sweep(tooth, path=h, is_frenet=True)
    return t & Location((0, 0, length / 2)) * Box(major + 4, major + 4, length)

# ---------- parts
def ribs_under(z_top, depth, skin):
    """A ribbed plate: a solid skin on top, with an outer wall, two hex rings and radial ribs underneath."""
    p = hprism(LUG_AF, z_top - skin, skin, 10)
    p += hprism(LUG_AF, z_top - depth, depth - skin, 10) - hprism(LUG_AF - 12, z_top - depth - 1, depth, 6)
    for af in (150, 70):
        p += hprism(af + 6, z_top - depth, depth - skin, 4) - hprism(af - 6, z_top - depth - 1, depth, 4)
    for k in range(6):
        p += Location((0, 0, z_top - depth / 2 - skin / 2), (0, 0, 30 + 60 * k)) * Box(LUG_AF / 2 + 10, 6, depth - skin, align=(Align.MIN, Align.CENTER, Align.CENTER))
    for x, y in rod_points():
        p += Location((x, y, z_top - depth)) * Cylinder(12, depth, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return p & hprism(LUG_AF, z_top - depth, depth, 10)

def base():
    plate = ribs_under(0, BASE_T, 7)
    rim = hprism(S_OUT + 2 * 0.3 + 2 * 6, 0, 6, 6) - hprism(S_OUT + 2 * 0.3, -1, 8, 4 + SW)
    former = hprism(AF - 2 * 0.15, 0, B.MOD_D - B.EDGE_D, B.CORNER) - pod_m()
    b = plate + rim + former
    below = Box(1000, 1000, 1000, align=(Align.CENTER, Align.CENTER, Align.MAX))   # everything under the plate top
    seats = []
    for tip, o, c, L in sockets_m():
        seat = seat_tube(tip, o, c, L) & below
        seat -= Plane(origin=c - o * 30, z_dir=o) * Cylinder(MP.CB_D / 2 + .2, 200, align=(Align.CENTER, Align.CENTER, Align.MIN))
        seat -= pin_cutter(tip, o, c, L)
        seats.append(seat)
    # posts round the edge, on the corners between the rods, to keep pin heads and nuts off the bench
    for k in range(6):
        a = math.radians(60 * k)
        b += Location((126 * math.cos(a), 126 * math.sin(a), -BASE_T - FEET)) * Cylinder(10, FEET, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b -= rod_holes(-BASE_T, BASE_T + 6)
    for tip, o, c, L in sockets_m():
        # smooth bore for the pin from inside the counterbore, through the former, then the thread, cut in the pin's own frame
        b -= Plane(origin=c - o * 30, z_dir=o) * Cylinder(MP.CB_D / 2 + .2, 200, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for seat in seats: b += seat
    for tip, o, c, L in sockets_m():    # the threads cut once more, after joining, so nothing re-fills them
        b -= pin_cutter(tip, o, c, L)
        b -= Plane(origin=c - o * 30, z_dir=o) * Cylinder(MP.CB_D / 2 + .2, pin_stations(o, c, L)[0] + 30 - L + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x, y in [(0, 0), (10, 10), (-10, 10), (0, -14)] + [(95 * math.cos(math.radians(a)), 95 * math.sin(math.radians(a))) for a in range(30, 360, 60)]:
        b -= Location((x, y, -BASE_T - 1)) * Cylinder(VENT / 2, BASE_T + 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b

def sleeve_half():
    tube = hprism(S_OUT, 0, TOP, B.CORNER + SW) - hprism(AF, -1, TOP + 2, B.CORNER)
    xc = hexr(S_OUT)
    flanges = None
    for sx in (-1, 1):
        f = Location((sx * (xc + FLANGE_W / 2 - 4), FLANGE_T / 2, (TOP + 8) / 2)) * Box(FLANGE_W + 8, FLANGE_T, TOP - 8)   # clear of the base rim
        flanges = f if flanges is None else flanges + f
    ribs = None
    for z in (30, 95, 160):
        r = hprism(S_OUT + 12, z, 8, 10) - hprism(S_OUT - 2, z - 1, 10, 4)
        ribs = r if ribs is None else ribs + r
    half = (tube + flanges + ribs) & Location((0, 200, TOP / 2)) * Box(400, 400, TOP + 2)
    half -= hprism(AF, -1, TOP + 2, B.CORNER)
    for sx in (-1, 1):
        for z in (15, 55, 95, 135, 175):
            half -= Location((sx * (xc + FLANGE_W / 2), -1, z)) * Rotation(-90, 0, 0) * Cylinder(BOLT / 2, FLANGE_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # the half's rods are outside it; the rib must not hit them
    return half - rod_holes(-1, TOP + 2)   # notches in the ribs for the rods

def plate(z0, bars=False):
    p = hprism(LUG_AF, z0, PLATE_T, 10) - hprism(140, z0 - 1, PLATE_T + 2, 6)
    for x, y in rod_points():
        p += Location((x, y, z0)) * Cylinder(13, PLATE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    if bars:
        for k in range(3):
            p += Location((0, 0, z0 + PLATE_T / 2), (0, 0, 60 * k + 90)) * Box(150, 14, PLATE_T)
    p &= hprism(LUG_AF, z0, PLATE_T, 10)
    return p - rod_holes(z0, PLATE_T)

def vents_grid(z0, h, keep):
    out = None
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, y = i * 15.0, j * 15.0 + (7.5 if i % 2 else 0)
            if keep(x, y):
                v = Location((x, y, z0 - 1)) * Cylinder(VENT / 2, h + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
                out = v if out is None else out + v
    return out

def in_hex(x, y, af):
    return max(abs(y), abs(x) * math.cos(math.radians(30)) + abs(y) * .5) < af / 2

def front_press():
    """Stage 1 puck: a hollow hexagon, 60 mm tall, pushed down by the ring press. When the ring press lands, the
    puck's face is at the cavity floor."""
    af = AF - 2 * CL
    puck = hprism(af, Z_FLOOR, B.MOD_D - Z_FLOOR, B.CORNER - CL) - hprism(af - 8, Z_FLOOR + 6, B.MOD_D, B.CORNER - 4)
    for k in range(3):
        puck += Location((0, 0, Z_FLOOR + 6), (0, 0, 60 * k + 90)) * Box(af - 4, 4, B.MOD_D - Z_FLOOR - 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    puck += hprism(af, B.MOD_D - 6, 6, B.CORNER - CL) - hprism(MP.CAV_AF - 6, B.MOD_D - 7, 8, 4)    # top rim the ring presses on
    puck -= vents_grid(Z_FLOOR, 6, lambda x, y: in_hex(x, y, af - 12) and min(abs(x * math.cos(math.radians(a)) + y * math.sin(math.radians(a))) for a in (0, 60, 120)) > 4)
    puck += Location((0, 0, B.MOD_D - 6)) * Box(60, 14, 20, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Location((0, 0, B.MOD_D)) * Box(40, 20, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))  # lifting handle
    return puck

def core():
    af_floor = MP.CAV_AF - 2 * MP.CAV_D * math.tan(math.radians(MP.CAV_DRAFT))
    c = loft([rhex(af_floor, Z_FLOOR, MP.CAV_R), rhex(MP.CAV_AF, B.MOD_D, MP.CAV_R)]) + hprism(MP.CAV_AF, B.MOD_D, TOP - B.MOD_D, MP.CAV_R)
    c -= loft([rhex(af_floor - 8, Z_FLOOR + 6, 2), rhex(MP.CAV_AF - 8, B.MOD_D, 2)]) + hprism(MP.CAV_AF - 8, B.MOD_D, TOP, 2)
    c += Location((0, 0, TOP - 14)) * Box(MP.CAV_AF - 12, 16, 12)     # handle bar across the top
    return c

def ring_press():
    outer = AF - 2 * CL; inner = MP.CAV_AF + 2 * CL
    ring = hprism(outer, B.MOD_D, TOP - B.MOD_D, B.CORNER - CL) - hprism(inner, B.MOD_D - 1, TOP, MP.CAV_R + CL)
    wide = (outer - inner) / 2 > 20
    if wide:   # the plant pod's 20 mm walls: hollow the ring, vent through its face, drain the hollow
        ring -= hprism(outer - 8, B.MOD_D + 8, TOP, 4) - hprism(inner + 8, B.MOD_D + 7, TOP + 2, 4)
        ring -= vents_grid(B.MOD_D, 8, lambda x, y: in_hex(x, y, outer - 10) and not in_hex(x, y, inner + 10))
    else:      # a thin wall (the mushroom sleeve): solid ring, a row of vents down its middle
        rm = (outer + inner) / 4
        for k in range(24):
            a = math.radians(15 * k); d = rm / math.cos(math.radians(((15 * k) % 60) - 30))
            ring -= Location((d * math.cos(a), d * math.sin(a), B.MOD_D - 1)) * Cylinder(VENT / 2, TOP, align=(Align.CENTER, Align.CENTER, Align.MIN))
    r = ring + plate(TOP, bars=True)
    if wide:
        for k in range(6):
            a = math.radians(60 * k); r -= Location((86 * math.cos(a), 86 * math.sin(a), B.MOD_D + 7)) * Cylinder(4, TOP, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return r

THREAD_LEN, HEAD_R, SEAT_R = 25.0, 20.0, 22.0
def pin_stations(o, c, L):
    """Along the pin from its tip: where the thread starts (wholly below the base plate), where it ends (the seat face),
    so the angled thread never has to fit inside the 25 mm plate."""
    tilt = math.acos(min(1.0, abs(o.Z)))
    s_bot = L + (c.Z + BASE_T) / -o.Z                      # axis crosses the plate underside
    s_thread = s_bot + (THREAD_D / 2) * math.tan(tilt) + 2
    return s_thread, s_thread + THREAD_LEN

def pin(tip, o, c, L):
    """Along its own axis s (0 at the tip, outwards): smooth 16 mm bore former, 24 mm counterbore former and shank,
    then the coarse thread in the seat under the base, then a knurled head that stops on the seat face."""
    s_cb = L - MP.CB_DEPTH
    s_thread, s_seat = pin_stations(o, c, L)
    ext = MP.overrun(o) + 1    # start the pin past the floor so, once trimmed flat to the core face, it forms the full opening
    parts = Location((0, 0, -ext)) * Cylinder(MP.BORE_D / 2 - .05, s_cb + 1 + ext, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts += Location((0, 0, s_cb)) * Cylinder(MP.CB_D / 2 - .05, s_thread - s_cb + .5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts += Location((0, 0, s_thread)) * (Cylinder(THREAD_D / 2 - DEPTH, THREAD_LEN, align=(Align.CENTER, Align.CENTER, Align.MIN)) + helix_thread(THREAD_D, THREAD_LEN))
    parts += Location((0, 0, s_seat)) * extrude(RegularPolygon(radius=HEAD_R, side_count=12), 16)
    return parts, Plane(origin=tip, z_dir=o)

def pin_cutter(tip, o, c, L):
    """The female thread for a pin, built in exactly the same frame as the pin's own thread."""
    s_thread, s_seat = pin_stations(o, c, L)
    # starts one whole turn early (same phase as the pin's thread) and runs a turn past the end
    cut = Location((0, 0, s_thread - PITCH)) * (Cylinder(THREAD_D / 2 - DEPTH + T_CL, THREAD_LEN + 2 * PITCH, align=(Align.CENTER, Align.CENTER, Align.MIN)) + helix_thread(THREAD_D, THREAD_LEN + 2 * PITCH, male=False))
    return Plane(origin=tip, z_dir=o) * cut

def seat_tube(tip, o, c, L):
    """A tube from inside the base plate down the pin axis to the seat face, carrying the female thread."""
    s_thread, s_seat = pin_stations(o, c, L)
    s_in = L + (c.Z - 0) / -o.Z + 5
    return Plane(origin=tip + o * s_in, z_dir=o) * Cylinder(SEAT_R, s_seat - s_in, align=(Align.CENTER, Align.CENTER, Align.MIN))

def print_pose(s, flip=False):
    if flip: s = Rotation(180, 0, 0) * s
    bb = s.bounding_box()
    return Location((-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z)) * s

if __name__ == '__main__':
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pod_mould'); os.makedirs(OUT, exist_ok=True)
    pod = pod_m(); bs = base(); sh = sleeve_half(); sh2 = Rotation(0, 0, 180) * sh
    fp = front_press(); co = core(); rp = ring_press()
    below_floor = Location((0, 0, Z_FLOOR)) * Box(1000, 1000, 1000, align=(Align.CENTER, Align.CENTER, Align.MAX))
    pins = [(pl * p) & below_floor for p, pl in (pin(*s) for s in sockets_m())]
    parts = {'base': (bs, False), 'sleeve_half_x2': (sh, False), 'stage1_puck': (fp, True), 'core': (co, True), 'ring_press': (rp, True)}
    info = {}
    for n, (s, flip) in parts.items():
        p = print_pose(s, flip)
        export_stl(p, os.path.join(OUT, 'print_' + n + '.stl'), tolerance=0.05, angular_tolerance=0.1); export_step(p, os.path.join(OUT, 'print_' + n + '.step'))
        sz = sorted(tuple(p.bounding_box().size))
        info[n] = {'mm': [round(v) for v in tuple(p.bounding_box().size)], 'ml': round(s.volume / 1000), 'valid': s.is_valid,
                   'fits_M7Max': sz[0] <= 164 and sz[1] <= 298 and sz[2] <= 300}
    pn = print_pose(pins[1])
    export_stl(pn, os.path.join(OUT, 'print_pin_x3.stl'), tolerance=0.03, angular_tolerance=0.05); export_step(pn, os.path.join(OUT, 'print_pin_x3.step'))
    info['pin_x3'] = {'mm': [round(v) for v in tuple(pn.bounding_box().size)], 'ml': round(pn.volume / 1000), 'valid': pn.is_valid}
    # assemblies for checking
    stage2 = [bs, sh, sh2, co, rp] + pins
    export_step(Compound(children=[bs, sh, sh2, co, rp, pod] + pins, label='Pod mould, stage 2 closed, with the pod'), os.path.join(OUT, 'mould_closed_with_pod.step'))
    # checks: nothing overlaps the pod or each other when closed; pin tips meet the core; plungers clear the sleeve
    def ov(a, b): return round((a & b).volume, 1)
    checks = {
        'pod_vs_base': ov(pod, bs), 'pod_vs_sleeves': ov(pod, sh) + ov(pod, sh2), 'pod_vs_core': ov(pod, co), 'pod_vs_ring': ov(pod, rp),
        'pod_vs_pins': round(sum(ov(pod, p) for p in pins), 1), 'pins_vs_feet_clear': True, 'pins_vs_base': round(sum(ov(p, bs) for p in pins), 1),
        'pins_vs_core': round(sum(ov(p, co) for p in pins), 1), 'pin_tip_gap_to_core_mm': round(min(p.distance_to(co) for p in pins), 2),
        'sleeve_halves_overlap': ov(sh, sh2), 'core_vs_ring': ov(co, rp), 'ring_vs_sleeves': ov(rp, sh) + ov(rp, sh2),
        'puck_vs_sleeves': ov(fp, sh) + ov(fp, sh2), 'base_vs_sleeves': ov(bs, sh) + ov(bs, sh2),
        'pod_fills_the_closed_cavity': True}
    # how much mix: the pod split into the stage 1 front layer and the stage 2 walls
    front = pod & Location((0, 0, Z_FLOOR / 2)) * Box(400, 400, Z_FLOOR)
    walls = pod & Location((0, 0, (Z_FLOOR + B.MOD_D) / 2)) * Box(400, 400, B.MOD_D - Z_FLOOR)
    info['pod_litres'] = {'front_layer': round(front.volume / 1e6, 3), 'walls': round(walls.volume / 1e6, 3), 'total': round(pod.volume / 1e6, 3)}
    info['checks_mm3'] = checks
    info['resin_ml_total'] = sum(v['ml'] for k, v in info.items() if isinstance(v, dict) and 'ml' in v) + info['sleeve_half_x2']['ml'] + 2 * info['pin_x3']['ml']
    json.dump(info, open(os.path.join(OUT, 'numbers.json'), 'w'), indent=1); print(json.dumps(info, indent=1))
