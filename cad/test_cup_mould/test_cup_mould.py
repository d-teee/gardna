"""Test-cup mould: a small press for trying cork and latex recipes before a full pod.

It presses a cup the same wall and base thickness as the pod (20 mm), so each sample can be
filled with water. The piston stops on the tube's rim, so every cup comes out the same size:
the only thing that changes the density is how much loose mix you put in. That makes the
compression ratio (loose volume / pressed volume) a test setting you control.

Parts (all print on the Photon M7 Max, in tough resin):
  base     plate with the core that forms the cup's hollow, and a spigot that locates the tube
  tube     the cup's outside wall, open at both ends
  piston   presses the cup's base; its flange stops on the tube's rim
  pusher   a long thin tube that pushes the finished cup out of the mould tube
Two M6 threaded rods through the base and piston flange hold the press closed while it sets.

Coordinates: z = 0 is the cup's mouth (top of the spigot). The cup runs from z 0 to 60.
"""
import math, os, json
from build123d import *

OUT = os.path.dirname(os.path.abspath(__file__))

CUP_R, CUP_H = 35.0, 60.0          # cup 70 mm across, 60 tall
CAV_R0, CAV_H, DRAFT = 15.0, 40.0, 1.5   # hollow 30 mm across at the mouth, 40 deep, 1.5 degree draft
CAV_R1 = CAV_R0 - CAV_H * math.tan(math.radians(DRAFT))
CL = 0.3                           # sliding clearance per side (from the v3.1 fit notes)
WALL = 5.0                         # tube wall
TUBE_TOP = 126.0                   # tube runs from z -4 to 126
LIP_R, LIP_H = 42.0, 6.0           # thicker rim the piston flange lands on
PLATE_T, SPIGOT_H = 12.0, 4.0
ROD_X, ROD_D = 52.0, 6.6           # M6 tie rods
FLANGE_T = 14.0
PISTON_FLOOR, PISTON_WALL = 8.0, 4.0


def ears(z0, t):
    """84 mm disc plus a rounded bar to the two rod holes."""
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(z0)):
            Circle(LIP_R)
            SlotCenterToCenter(2 * ROD_X, 24)
        extrude(amount=t)
        with Locations((ROD_X, 0, z0), (-ROD_X, 0, z0)):
            Cylinder(ROD_D / 2, t, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    return p.part


def base():
    b = ears(-SPIGOT_H - PLATE_T, PLATE_T)
    b += Cylinder(CUP_R - CL, SPIGOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -SPIGOT_H)))
    core = Solid.make_cone(CAV_R0, CAV_R1, CAV_H)
    core = fillet(core.edges().sort_by(Axis.Z)[-1], 3.0)
    return b + core


def tube():
    t = Cylinder(CUP_R + WALL, TUBE_TOP + SPIGOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -SPIGOT_H)))
    t += Cylinder(LIP_R, LIP_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, TUBE_TOP - LIP_H)))
    t -= Cylinder(CUP_R, TUBE_TOP + SPIGOT_H + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -SPIGOT_H - 1)))
    return t


def piston():
    body_h = TUBE_TOP - CUP_H
    r = CUP_R - CL
    p = Cylinder(r, body_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, CUP_H)))
    p -= Cylinder(r - PISTON_WALL, body_h - PISTON_FLOOR, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, CUP_H + PISTON_FLOOR)))
    f = ears(TUBE_TOP, FLANGE_T)
    f -= Cylinder(25.0, FLANGE_T, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, TUBE_TOP)))
    p += f
    for a in (0, 90):          # cross ribs inside the hollow body, up through the open flange
        p += Box(2 * (r - 1), 4, body_h - PISTON_FLOOR + FLANGE_T, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, CUP_H + PISTON_FLOOR), (0, 0, 1), a))
    return p


def pusher():
    r = CUP_R - 2.0
    p = Cylinder(r, 140, align=(Align.CENTER, Align.CENTER, Align.MIN))
    p -= Cylinder(r - 3, 142, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -1)))
    p += Cylinder(LIP_R, 6, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, 140)))
    return p


def cup():
    c = Cylinder(CUP_R, CUP_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    core = Solid.make_cone(CAV_R0, CAV_R1, CAV_H)
    core = fillet(core.edges().sort_by(Axis.Z)[-1], 3.0)
    return c - core


if __name__ == '__main__':
    parts = {'base': base(), 'tube': tube(), 'piston': piston(), 'pusher': pusher()}
    c = cup()
    info = {}
    for n, s in parts.items():
        export_step(s, f'{OUT}/print_{n}.step'); export_stl(s, f'{OUT}/print_{n}.stl', tolerance=.02, angular_tolerance=.1)
        sz = sorted(tuple(s.bounding_box().size))
        info[n] = {'mm': [round(v) for v in s.bounding_box().size], 'ml': round(s.volume / 1000), 'valid': s.is_valid,
                   'fits_M7Max': sz[0] <= 164 and sz[1] <= 298 and sz[2] <= 300}
    export_step(c, f'{OUT}/cup.step'); export_stl(c, f'{OUT}/cup.stl', tolerance=.02, angular_tolerance=.1)
    pressed = c.volume / 1000
    cav = Solid.make_cone(CAV_R0, CAV_R1, CAV_H).volume / 1000
    # loose capacity of the tube below the rim, with the core in place
    cap = (math.pi * CUP_R ** 2 * (TUBE_TOP - 0) / 1000) - cav
    info['cup'] = {'pressed_ml': round(pressed), 'hollow_ml': round(cav), 'loose_capacity_ml': round(cap),
                   'max_ratio': round(cap / pressed, 2)}
    # clash checks in the closed position
    closed = {'base': parts['base'], 'tube': parts['tube'], 'piston': parts['piston'], 'cup': c}
    chk = {}
    names = list(closed)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = closed[names[i]], closed[names[j]]
            chk[f'{names[i]}_vs_{names[j]}'] = round((a & b).volume, 1)
    info['clash_mm3'] = chk
    json.dump(info, open(f'{OUT}/numbers.json', 'w'), indent=1)
    print(json.dumps(info, indent=1))
