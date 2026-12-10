"""Slim pod mould v3.1: v3 with the fixes from the viewer review (see V31 below). v3 notes follow.

Slim pod mould v3: changes after the first pressing (v2.1 is kept as slim_pod_mould.py, which this builds on).

  1. Easy demoulding: the front piece is split into a SLEEVE (the six sides, the plunger port, the rim) and a
     FRONT PLATE (the facets, sockets, hex recess and finger notch) that slides inside the sleeve. To demould,
     unbolt the plate, turn the mould over onto two blocks and push the plate through: it pushes on the pod's
     whole front face, so the damp pod can't warp. The little ejector disc is gone.
  2. Smooth cone sockets, 30 mm at the mouth to 14 mm where they open into the hollow, to suit tapered plugs.
     The pins are cones too, so they release easily. Their thread is shorter (3 turns) and looser.
  3. A 25 mm collar (was 15) so more mix goes in and gets pressed harder.
  4. Captive M8 nut pockets under the sleeve's top flange: only the bolt heads are turned, from the top.
     The bottom flange bolts have their nuts on top, in the open.
  5. Captive M6 nut slots in the plunger boss instead of the inserts that didn't fit.
"""
import math, os, json
from build123d import *
import bracket as B
import moulded_pod as MP
import pod_mould as PM
import slim_pod_mould as SM

AF, CORNER = B.AF, B.CORNER
rhex, hprism, to_mould = PM.rhex, PM.hprism, SM.to_mould

# ---- changed settings, applied to the v2.1 module so its back piece, press block and plunger follow them
SM.S = 25.0
SM.TOPZ = B.MOD_D + SM.S           # 125
TOPZ, W, FL_T = SM.TOPZ, SM.W, SM.FL_T
PM.T_CL = 0.6                      # looser pin thread (was 0.35)

# V31: 1. no bolts on the port side: the v3 pair there sat off-pattern, 4.5 mm from the flange edge and 15 mm
#         from their neighbours. The neighbouring bolts already clear the plunger, so 10 bolts, all on the pattern.
#      2. no corner columns on the sleeve (they only joined the two hoops), so there is room for tools.
#      3. the bottom join gets captive nut housings too, on top of the sleeve's bottom flange; the bolts go in
#         from the plate side, so you turn bolt heads under the plate, which faces up when you demould.
#      4. seven feet placed clear of the pin-head paths (three of v3's six were cut through by them).
def bolt_points():
    """Two bolts per side on five sides; none on the top side, where the plunger port is."""
    pts = []
    for k in range(1, 6):
        a = math.radians(90 + 60 * k)
        n = Vector(math.cos(a), math.sin(a)); t = Vector(-n.Y, n.X)
        along = SM.BOLT_ALONG
        for s_ in (-along, along):
            pts.append((SM.BOLT_R * n.X + s_ * t.X, SM.BOLT_R * n.Y + s_ * t.Y))
    return pts
SM.bolt_points = bolt_points

# ---- cone sockets
R_MOUTH, R_TIP = 15.0, 7.0         # 30 mm at the facet, 14 mm at the hollow's front face
THREAD_D, THREAD_LEN, HEAD_R, HEAD_T, SEAT_R = 36.0, 15.0, 21.0, 12.0, 23.0
TAB_L, TAB_W, TAB_H, TAB_HOLE_D, TAB_HOLE_Z = 36.0, 14.0, 18.0, 6.5, 10.0   # V31 grip tab on each pin head

def cone_r(u, L0):
    """Radius of the socket at distance u from its tip (on the hollow's front face) towards the mouth."""
    return R_TIP + (R_MOUTH - R_TIP) * u / L0

def cone_socket(c, o):
    """Pod coordinates. From 15 mm outside the facet to just past the hollow's front face."""
    L0 = MP.bore_to_floor(c, o); ov = MP.overrun(o)
    start = c + o * 15.0
    h = 15.0 + L0 + ov
    return Plane(origin=start, z_dir=-o) * Cone(cone_r(L0 + 15.0, L0), max(1.0, cone_r(-ov, L0)), h, align=(Align.CENTER, Align.CENTER, Align.MIN))

def notch():
    """Finger notch, now only in the facet zone (z > 80) so it is formed by the front plate and can't snag the sleeve."""
    return (Location(SM.NOTCH_C) * Sphere(SM.NOTCH_R)) & Location((0, 0, B.EDGE_D + 0.01)) * Box(400, 400, 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
SM.notch = notch

def pod():
    p = SM.outside_pod() - SM.hollow() - SM.overflow_bore() - SM.back_grooves()
    for c, o in MP.socket_axes():
        p -= cone_socket(c, o)
    return p

def socks():
    return PM.sockets_m()   # (tip on the hollow's front face, axis out of the pod, entry point, L) in the mould frame

def shank_r(L0):
    return cone_r(L0 + 3.0, L0)

def stations(tip, o, L):
    pk = to_mould(MP.outside())
    s = L + 4.0
    while s < L + 60:
        test = Plane(origin=tip, z_dir=o) * Location((0, 0, s)) * Cylinder(THREAD_D / 2 + 1, THREAD_LEN, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if (test & pk).volume < 1.0: break
        s += 1.0
    return s, s + THREAD_LEN

def pin(tip, o, c, L):
    s_thread, s_seat = stations(tip, o, L)
    ext = MP.overrun(o) + 1
    parts = Location((0, 0, -ext)) * Cone(max(1.0, cone_r(-ext, L)), shank_r(L), L + 3.0 + ext, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts += Location((0, 0, L + 3.0)) * Cylinder(shank_r(L), s_thread - L - 3.0 + 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts += Location((0, 0, s_thread)) * (Cylinder(THREAD_D / 2 - PM.DEPTH, THREAD_LEN, align=(Align.CENTER, Align.CENTER, Align.MIN)) + PM.helix_thread(THREAD_D, THREAD_LEN))
    parts += Location((0, 0, s_seat)) * extrude(RegularPolygon(radius=HEAD_R, side_count=12), HEAD_T)
    # V31: a grip tab across the head's outer face, like a tap handle, with a hole for a screwdriver shaft as a T-bar
    tab = Location((0, 0, s_seat + HEAD_T - 0.5)) * extrude(SlotOverall(TAB_L, TAB_W), TAB_H + 0.5)
    tab -= Location((0, 0, s_seat + HEAD_T + TAB_HOLE_Z)) * Rotation(90, 0, 0) * Cylinder(TAB_HOLE_D / 2, TAB_W + 2)
    parts += tab
    return Plane(origin=tip, z_dir=o) * parts

def pin_cutter(tip, o, L):
    s_thread, s_seat = stations(tip, o, L)
    cut = Location((0, 0, s_thread - PM.PITCH)) * (Cylinder(THREAD_D / 2 - PM.DEPTH + PM.T_CL, THREAD_LEN + 2 * PM.PITCH, align=(Align.CENTER, Align.CENTER, Align.MIN)) + PM.helix_thread(THREAD_D, THREAD_LEN + 2 * PM.PITCH, male=False))
    return Plane(origin=tip, z_dir=o) * cut

def seat_tube(tip, o, L):
    s_thread, s_seat = stations(tip, o, L)
    s_in = L - 4.0
    return Plane(origin=tip + o * s_in, z_dir=o) * Cylinder(SEAT_R, s_seat - s_in, align=(Align.CENTER, Align.CENTER, Align.MIN))

def head_clear(tip, o, L):
    s_thread, s_seat = stations(tip, o, L)
    return Plane(origin=tip + o * (s_seat - 0.5), z_dir=o) * Cylinder(HEAD_R + 1.5, 80, align=(Align.CENTER, Align.CENTER, Align.MIN))

def pin_hole(tip, o, L):
    s_thread, _ = stations(tip, o, L)
    return Plane(origin=tip + o * (L - 25), z_dir=o) * Cylinder(shank_r(L) + 0.3, s_thread - L + 25 + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))

# ---- sleeve and front plate
SB0 = -20.0           # bottom of the sleeve (its bottom flange is SB0 .. SB0 + FL_T)
SPLIT = B.MOD_D - B.EDGE_D   # 20: where the facets meet the sides; the plate forms everything below this
CLP = 0.3             # plate-to-sleeve sliding gap per side
PF0 = SB0 - FL_T      # plate flange, below the sleeve's bottom flange
FOOT_Z = -58.0
NUT_AF, NUT_T = 13.3, 7.0     # M8 nut pocket
BOT_BOSS = 9.5                # height of the bottom nut housings above the bottom flange
FEET = [(a, 120.0) for a in (20, 70, 110, 160, 215, 270, 325)]   # clear of the pin-head paths and the bottom bolt heads
M6_NUT_AF, M6_NUT_T = 10.2, 5.4

def sleeve():
    bore = hprism(AF, SB0 - 1, TOPZ - SB0 + 2, CORNER)
    body = hprism(AF + 2 * W, SB0, TOPZ - SB0, CORNER + W)
    body += SM.flange(TOPZ - FL_T, AF + 2) + SM.flange(SB0, AF + 2)
    for zr in (25.0, 70.0):     # stiffening hoops
        body += hprism(AF + 2 * W + 16, zr, 7, CORNER + W + 8) - hprism(AF + 2 * W - 2, zr - 1, 9, CORNER + W)
    body += Location((0, (AF / 2 + SM.BOSS_Y) / 2, sum(SM.HEAD_ZM) / 2)) * Box(2 * SM.HEAD_X, SM.BOSS_Y - AF / 2, SM.HEAD_ZM[1] - SM.HEAD_ZM[0] + 4)   # plunger boss
    for x, y in SM.bolt_points():   # bosses under the top flange that hold the M8 nuts
        body += Location((x, y, TOPZ - FL_T - 9)) * Cylinder(11, 9.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
        body += Location((x, y, SB0 + FL_T - 0.5)) * Cylinder(11, BOT_BOSS + 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN))   # bottom nut housing
    body -= bore
    body -= SM.bolt_holes(SB0, FL_T)
    for x, y in SM.bolt_points():
        body -= Location((x, y, TOPZ - FL_T - 10)) * Cylinder(SM.M8 / 2, FL_T + 12, align=(Align.CENTER, Align.CENTER, Align.MIN))
        body -= Location((x, y, TOPZ - FL_T - 9.01)) * extrude(RegularPolygon(radius=NUT_AF / math.sqrt(3), side_count=6), NUT_T)
    for x, y in SM.bolt_points():   # bottom housings: the nut drops in from above and sits on the flange
        body -= Location((x, y, SB0 - 1)) * Cylinder(SM.M8 / 2, FL_T + BOT_BOSS + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        body -= Location((x, y, SB0 + FL_T - 0.01)) * extrude(RegularPolygon(radius=NUT_AF / math.sqrt(3), side_count=6), BOT_BOSS + 0.02)
    body -= loft([rhex(AF, TOPZ - SM.RIM_LEAD, CORNER), rhex(AF + 2 * SM.RIM_LEAD, TOPZ + 0.01, CORNER + SM.RIM_LEAD)])   # lead-in round the rim
    body -= Location((0, AF / 2 + 20, 60)) * Box(2 * (SM.HW0 + SM.PORT_CL), 60, 40 + 2 * SM.PORT_CL)   # plunger port
    for sx in (-1, 1):   # M6 bolt hole and a captive nut slot open to the boss's side
        body -= Location((sx * SM.INS_X, SM.BOSS_Y + 1, SM.INS_ZM)) * Rotation(90, 0, 0) * Cylinder(3.3, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
        x_in, x_out = SM.INS_X - M6_NUT_AF / 2 - 0.3, SM.HEAD_X + 2
        body -= Location((sx * (x_in + x_out) / 2, 106.8, SM.INS_ZM)) * Box(x_out - x_in, M6_NUT_T, M6_NUT_AF)
    body -= Location((0, -AF / 2 - 40, B.MOD_D - SM.COL_Z)) * Rotation(-90, 0, 0) * Cylinder(SM.OVF_R + 0.15, 50, align=(Align.CENTER, Align.CENTER, Align.MIN))   # rod hole
    for tip, o, c, L in socks():
        body -= head_clear(tip, o, L)
    return body

def front_plate():
    pocket = SM.pocket()
    body = hprism(AF - 2 * CLP, SB0, SPLIT - SB0, CORNER - CLP)
    body += hprism(SM.AF_FL, PF0, FL_T, 12) & Location((0, 0, PF0)) * Cylinder(SM.FL_CLIP, FL_T, align=(Align.CENTER, Align.CENTER, Align.MIN))   # solid plate flange
    for a0, r in FEET:
        a = math.radians(a0)
        body += Location((r * math.cos(a), r * math.sin(a), FOOT_Z)) * Cylinder(10, PF0 - FOOT_Z, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for tip, o, c, L in socks():
        body += seat_tube(tip, o, L)
    body -= pocket
    body -= Location((0, 0, SPLIT)) * Box(1000, 1000, 1000, align=(Align.CENTER, Align.CENTER, Align.MIN))   # nothing above the split
    # hollow from below: keep an 8 mm skin under the facets, 6 mm sides, ribs, and solid round the pin seats
    hollow = hprism(AF - 2 * CLP - 12, PF0 - 1, SPLIT - PF0, 4) - to_mould(SM.outside_scaled(8))
    keep = None
    for k in range(3):
        r = Location((0, 0, PF0), (0, 0, 30 + 60 * k)) * Box(AF, 6, SPLIT - PF0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        keep = r if keep is None else keep + r
    keep += hprism(100, PF0, SPLIT - PF0, 4) - hprism(88, PF0 - 1, SPLIT - PF0 + 2, 4)
    for tip, o, c, L in socks():
        keep += Plane(origin=tip + o * (L - 10), z_dir=o) * Cylinder(SEAT_R + 4, 80, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= (hollow - keep)
    for tip, o, c, L in socks():
        body -= pin_hole(tip, o, L)
        body -= pin_cutter(tip, o, L)
        body -= head_clear(tip, o, L)
    body -= SM.bolt_holes(PF0, FL_T)
    # 2 mm air vents through the plate, clear of the pin seats
    for r, a0 in ((70, 0), (70, 60), (70, 120), (70, 180), (70, 240), (70, 300), (40, 270), (40, 210), (40, 330)):
        a = math.radians(a0)
        v = Location((r * math.cos(a), r * math.sin(a), FOOT_Z)) * Cylinder(PM.VENT / 2, SPLIT - FOOT_Z + 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if all((v & seat_tube(tip, o, L)).volume < 0.01 for tip, o, c, L in socks()):
            body -= v
    return body

def strike_bar():
    """Rides on the rim. With the 25 mm collar the fill over the plunger is struck 17 mm lower than the rim."""
    dip = round(SM.S - (SM.S + 60) * 20 / 60 + 20, 1)   # loaded at the same ratio as the 60 mm side columns
    bar = Box(290, 16, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
    tooth = Location((0, 0, -dip)) * Box(2 * SM.hw(0) - 2, 16, dip, align=(Align.CENTER, Align.CENTER, Align.MIN))
    grip = Location((0, 0, 14)) * Box(110, 8, 28, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Location((0, 0, 22)) * Box(84, 12, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return bar + tooth + grip, dip

if __name__ == '__main__':
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slim_pod_mould_v3.1'); os.makedirs(OUT, exist_ok=True)
    pd = pod(); pd_m = to_mould(pd)
    SL = sleeve(); FP = front_plate(); BK = SM.back(); PB = SM.press_block(); PL = to_mould(SM.plunger_pod())
    below = Location((0, 0, 40)) * Box(1000, 1000, 1000, align=(Align.CENTER, Align.CENTER, Align.MAX))
    pins = [pin(tip, o, c, L) & below for tip, o, c, L in socks()]
    rod = to_mould(SM.ycyl(SM.OVF_R, -AF / 2 - 60, SM.Y_OVF, SM.COL_Z))
    SB, dip = strike_bar()
    print('parts built', flush=True)
    export_step(pd, os.path.join(OUT, 'pod_v3.step')); export_stl(pd, os.path.join(OUT, 'pod_v3.stl'), tolerance=0.05, angular_tolerance=0.1)
    parts = {'sleeve': (SL, (90, 0, 0)), 'front_plate': (FP, (90, 0, 0)), 'back': (BK, (90, 0, 0)), 'plunger': (PL, (-90, 0, 0)),
             'press_block': (PB, (90, 0, 0)), 'strike_bar': (SB, (0, 0, 0))}
    info = {}
    for n, (s, rot) in parts.items():
        p = SM.print_pose(s, rot)
        export_stl(p, os.path.join(OUT, 'print_' + n + '.stl'), tolerance=0.05, angular_tolerance=0.1); export_step(p, os.path.join(OUT, 'print_' + n + '.step'))
        info[n] = {'mm': [round(v) for v in tuple(p.bounding_box().size)], 'ml': round(s.volume / 1000), 'valid': s.is_valid, 'fits_M7Max': SM.fits(p)}
    pn = SM.print_pose(pins[1])
    export_stl(pn, os.path.join(OUT, 'print_pin_x3.stl'), tolerance=0.03, angular_tolerance=0.05); export_step(pn, os.path.join(OUT, 'print_pin_x3.step'))
    info['pin_x3'] = {'mm': [round(v) for v in tuple(pn.bounding_box().size)], 'ml': round(pins[1].volume / 1000), 'valid': pins[1].is_valid}
    export_step(Compound(children=[SL, FP, BK, PL, pd_m, rod] + pins), os.path.join(OUT, 'stage2_closed_with_pod.step'))
    export_step(Compound(children=[SL, FP, BK, PB] + pins), os.path.join(OUT, 'stage1_closed.step'))

    def ov(a, b): return round((a & b).volume, 1)
    outside_bore = Location((0, 0, (SB0 + TOPZ) / 2)) * Box(600, 600, TOPZ - SB0 - 0.2) - hprism(AF, SB0 - 1, TOPZ - SB0 + 2, CORNER)
    nut_tails = None
    for x, y in SM.bolt_points():   # M8 x 70 bolt shank below the captive nut when the back is seated
        t = Location((x, y, TOPZ + FL_T - 70)) * Cylinder(4, 70 - 2 * FL_T - 9, align=(Align.CENTER, Align.CENTER, Align.MIN))
        nut_tails = t if nut_tails is None else nut_tails + t
    checks = {
        'pod_vs_sleeve': ov(pd_m, SL), 'pod_vs_plate': ov(pd_m, FP), 'pod_vs_back': ov(pd_m, BK), 'pod_vs_plunger': ov(pd_m, PL),
        'pod_vs_pins': round(sum(ov(pd_m, p) for p in pins), 1), 'plate_vs_sleeve': ov(FP, SL),
        'plate_outside_the_bore_within_sleeve_height': ov(FP, outside_bore),
        'pins_vs_plate': round(sum(ov(p, FP) for p in pins), 1), 'pins_vs_sleeve': round(sum(ov(p, SL) for p in pins), 1),
        'pins_vs_plunger': round(sum(ov(p, PL) for p in pins), 1), 'pin_tip_gap_to_plunger_mm': round(min(p.distance_to(PL) for p in pins), 2),
        'plunger_vs_sleeve': ov(PL, SL), 'plunger_vs_plate': ov(PL, FP), 'back_vs_sleeve': ov(BK, SL),
        'press_block_vs_sleeve': ov(PB, SL), 'press_block_vs_pins': round(sum(ov(PB, p) for p in pins), 1),
        'rod_vs_pod': ov(rod, pd_m), 'rod_vs_plunger': ov(rod, PL), 'rod_vs_sleeve': ov(rod, SL),
        'cones_vs_hex_recess': round(sum((SM.hex_recess() & cone_socket(c, o)).volume for c, o in MP.socket_axes()), 1),
        'cones_vs_each_other': round(sum((cone_socket(*a) & cone_socket(*b)).volume for i, a in enumerate(MP.socket_axes()) for b in MP.socket_axes()[i + 1:]), 1),
        'bolt_tails_vs_sleeve': ov(nut_tails, SL), 'bolt_tails_vs_plunger': ov(nut_tails, PL),
        'lowest_pin_head_Zm': round(min(p.bounding_box().min.Z for p in pins), 1), 'feet_Zm': FOOT_Z,
        'strike_dip_mm': dip,
        'bolts': len(SM.bolt_points()),
        'pins_vs_bolt_heads': round(sum(ov(p, Location((x, y, PF0 - 7.5)) * Cylinder(8.75, 7.5, align=(Align.CENTER, Align.CENTER, Align.MIN))) for p in pins for x, y in SM.bolt_points()), 1),
        'pins_vs_each_other': round(sum(ov(pins[i], pins[j]) for i in range(3) for j in range(i + 1, 3)), 1),
        'feet_vs_pin_paths': round(sum(ov(Location((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), FOOT_Z)) * Cylinder(10.5, PF0 - FOOT_Z), head_clear(t, o, L) + pin_hole(t, o, L)) for a, r in FEET for t, o, c, L in socks()), 1),
        'bottom_housings_cut_by_pin_paths': round(sum(ov(Location((x, y, SB0 + FL_T)) * Cylinder(11, BOT_BOSS, align=(Align.CENTER, Align.CENTER, Align.MIN)), head_clear(t, o, L)) for x, y in SM.bolt_points() for t, o, c, L in socks()), 1),
        'bottom_bolt_heads_vs_feet_or_pin_paths': round(sum(ov(Location((x, y, PF0 - 8)) * Cylinder(10, 8, align=(Align.CENTER, Align.CENTER, Align.MIN)), FP + sum([head_clear(t, o, L) for t, o, c, L in socks()], Part())) for x, y in SM.bolt_points()), 1),
        'top_bolt_tails_min_gap_to_plunger_mm': round(min(Location((x, y, TOPZ + FL_T - 70)).position.Z * 0 + (Location((x, y, TOPZ + FL_T - 70)) * Cylinder(4, 70 - 2 * FL_T - 9, align=(Align.CENTER, Align.CENTER, Align.MIN))).distance_to(PL) for x, y in SM.bolt_points()), 1),
    }
    opens = []
    for c, o in MP.socket_axes():
        cs = cone_socket(c, o); face = Location((0, 0, SM.ZF - 0.3)) * Box(400, 400, 0.4)
        opens.append(round(100 * (cs & face & SM.hollow()).volume / max(1e-9, (cs & face).volume)))
    front_layer = pd & Location((0, 0, (SM.ZF + B.MOD_D) / 2)) * Box(400, 400, B.MOD_D - SM.ZF)
    info['pod'] = {'solid_litres': round(pd.volume / 1e6, 2), 'valid': pd.is_valid, 'socket_open_into_hollow_pct': opens,
                   'stage1_front_layer_litres': round(front_layer.volume / 1e6, 2), 'stage2_litres': round((pd.volume - front_layer.volume) / 1e6, 2)}
    info['checks_mm3'] = checks
    info['resin_ml_total'] = sum(v['ml'] for k, v in info.items() if isinstance(v, dict) and 'ml' in v) + 2 * info['pin_x3']['ml']
    json.dump(info, open(os.path.join(OUT, 'numbers.json'), 'w'), indent=1); print(json.dumps(info, indent=1))
