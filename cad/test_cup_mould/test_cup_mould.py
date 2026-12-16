"""Test-cup mould v2: a small press for trying cork and latex recipes before a full pod.

It presses a cup the same wall and base thickness as the pod (20 mm), so each sample can be
filled with water. The piston's flange stops on the collar's rim, so every cup comes out the same
size: only the amount of loose mix you put in changes the density. That makes the compression
ratio (loose volume / pressed volume) a setting you control.

v2: laid out to print as fast as possible on the Photon Mono M7 Max (298 x 164 mm plate). Resin
print time depends on the height of the job, not on how many parts are on the plate, so:
  - the 130 mm tube is split into a cup ring (64 mm) and a loading collar (66 mm). The cup is
    pressed inside the ring, so the piston itself pushes it out: no pusher needed.
  - every part prints flat on the plate with no supports, and all four fit on one plate.
    The tallest is the piston, 80 mm.
  - the piston prints flange-down, so its hollow has a 45 degree roof and four vent holes
    (no flat ceiling to sag, no suction cup).
  - the tie rods sit closer in (48 mm), to shrink the footprint.

Parts:
  base    plate with the core that forms the cup's hollow, and a spigot that locates the ring
  ring    the cup's outside wall, z -4 to 60
  collar  holds the loose mix above the ring while it is pressed, z 60 to 126
  piston  presses the cup's base; its flange stops on the collar rim (face at z 60)
Two M6 threaded rods through the base and piston flange clamp the stack while it sets.

Coordinates: z = 0 is the cup's mouth (top of the spigot). The cup runs from z 0 to 60.
"""
import math, os, json
from build123d import *

OUT = os.path.dirname(os.path.abspath(__file__))

CUP_R, CUP_H = 35.0, 60.0
CAV_R0, CAV_H, DRAFT = 15.0, 40.0, 1.5
CAV_R1 = CAV_R0 - CAV_H * math.tan(math.radians(DRAFT))
CL = 0.3                           # sliding clearance per side (from the v3.1 fit notes)
WALL = 5.0
OR = CUP_R + WALL                  # ring and collar outside radius, 40
TOP = 126.0                        # collar rim
JOINT_H, JOINT_R, JOINT_CL = 4.0, 37.5, 0.15   # spigot on top of the ring, counterbore under the collar
CH = 0.8                           # bore chamfers, to take up first-layer bulge
PLATE_T, SPIGOT_H = 12.0, 4.0
ROD_X, ROD_D, BAR_W = 48.0, 6.6, 24.0
FLANGE_T = 14.0
PISTON_FLOOR, PISTON_WALL = 8.0, 4.0
VENT_D = 6.0


def cyl(r, h, z=0.0):
    return Cylinder(r, h, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, z)))


def bore_chamfer(z, up):
    """A 45 degree cone that opens the bore by CH at height z (up=True widens upwards)."""
    c = Solid.make_cone(CUP_R, CUP_R + CH, CH) if up else Solid.make_cone(CUP_R + CH, CUP_R, CH)
    return c.moved(Location((0, 0, z - (CH if up else 0))))


def ears(z0, t):
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(z0)):
            Circle(OR + 2)
            SlotCenterToCenter(2 * ROD_X, BAR_W)
        extrude(amount=t)
        with Locations((ROD_X, 0, z0), (-ROD_X, 0, z0)):
            Cylinder(ROD_D / 2, t, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    return p.part


def core():
    c = Solid.make_cone(CAV_R0, CAV_R1, CAV_H)
    return fillet(c.edges().sort_by(Axis.Z)[-1], 3.0)


def base():
    return ears(-SPIGOT_H - PLATE_T, PLATE_T) + cyl(CUP_R - CL, SPIGOT_H, -SPIGOT_H) + core()


def ring():
    z0, z1 = -SPIGOT_H, CUP_H
    r = cyl(OR, z1 - JOINT_H - z0, z0) + cyl(JOINT_R - JOINT_CL, JOINT_H, z1 - JOINT_H)
    r -= cyl(CUP_R, z1 - z0 + 2, z0 - 1)
    return r - bore_chamfer(z0, False) - bore_chamfer(z1, True)


def collar():
    c = cyl(OR, TOP - CUP_H, CUP_H) - cyl(JOINT_R, JOINT_H, CUP_H)
    c -= cyl(CUP_R, TOP - CUP_H + 2, CUP_H - 1)
    return c - bore_chamfer(CUP_H + JOINT_H, False) - bore_chamfer(TOP, True)


def piston():
    body_h = TOP - CUP_H
    r = CUP_R - CL
    ri = r - PISTON_WALL
    z_floor = CUP_H + PISTON_FLOOR
    p = cyl(r, body_h, CUP_H)
    # hollow with a 45 degree roof (it prints flange-down, so this is the roof), open through the flange
    hollow = Solid.make_cone(0.01, ri, ri).moved(Location((0, 0, z_floor))) + cyl(ri, TOP - z_floor - ri + 0.01, z_floor + ri)
    p -= hollow
    f = ears(TOP, FLANGE_T) - cyl(25.0, FLANGE_T, TOP)
    p += f
    for a in (0, 90):
        p += Box(2 * (r - 1), 4, body_h - PISTON_FLOOR + FLANGE_T, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, 0, z_floor), (0, 0, 1), a))
    for a in (45, 135, 225, 315):   # vents, one into each quarter of the hollow, just under the flange
        v = Cylinder(VENT_D / 2, 2 * r, rotation=(0, 90, 0)).moved(Location((0, 0, TOP - 7), (0, 0, 1), a))
        p -= v
    return p


def cup():
    return cyl(CUP_R, CUP_H) - core()


# print orientation and plate position for each part: (flip upside down?, x, y, rotate about z)
PLATE = (298.0, 164.0)
LAYOUT = {
    'base':   (False, 44.0, 82.0, 90),
    'piston': (True, 132.0, 82.0, 90),
    'ring':   (False, 219.0, 43.0, 0),
    'collar': (True, 255.0, 121.0, 0),
}


def on_plate(name, s):
    flip, x, y, rz = LAYOUT[name]
    if flip:
        s = s.rotate(Axis.X, 180)
    bb = s.bounding_box()
    s = s.moved(Location((0, 0, -bb.min.Z)))
    s = s.rotate(Axis.Z, rz)
    bb = s.bounding_box()
    return s.moved(Location((x - (bb.min.X + bb.max.X) / 2, y - (bb.min.Y + bb.max.Y) / 2, 0)))


if __name__ == '__main__':
    parts = {'base': base(), 'ring': ring(), 'collar': collar(), 'piston': piston()}
    c = cup()
    info = {}
    for n, s in list(parts.items()):
        export_step(s, f'{OUT}/print_{n}.step')
        sp = on_plate(n, s)   # STL already in print orientation, sitting on z = 0
        export_stl(sp.moved(Location((-PLATE[0] / 2, -PLATE[1] / 2, 0))), f'{OUT}/print_{n}.stl', tolerance=.02, angular_tolerance=.1)
        bb = sp.bounding_box()
        info[n] = {'print_mm': [round(v) for v in bb.size], 'ml': round(s.volume / 1000), 'valid': s.is_valid,
                   'on_plate': bb.min.X >= 0 and bb.min.Y >= 0 and bb.max.X <= PLATE[0] and bb.max.Y <= PLATE[1],
                   'plate_xy': [round(bb.min.X, 1), round(bb.min.Y, 1), round(bb.max.X, 1), round(bb.max.Y, 1)]}
        parts[n + '_plate'] = sp
    plate = [parts[n + '_plate'] for n in LAYOUT]
    gaps = {}
    for i in range(4):
        for j in range(i + 1, 4):
            gaps[f'{list(LAYOUT)[i]}_vs_{list(LAYOUT)[j]}'] = round(plate[i].distance_to(plate[j]), 1)
    info['plate_gaps_mm'] = gaps
    info['job_height_mm'] = round(max(p.bounding_box().max.Z for p in plate), 1)
    export_stl(Compound(plate).moved(Location((-PLATE[0] / 2, -PLATE[1] / 2, 0))), f'{OUT}/plate_all_parts.stl', tolerance=.02, angular_tolerance=.1)
    export_step(c, f'{OUT}/cup.step'); export_stl(c, f'{OUT}/cup.stl', tolerance=.02, angular_tolerance=.1)
    pressed = c.volume / 1000
    cav = core().volume / 1000
    cap = math.pi * CUP_R ** 2 * TOP / 1000 - cav
    info['cup'] = {'pressed_ml': round(pressed), 'hollow_ml': round(cav), 'loose_capacity_ml': round(cap), 'max_ratio': round(cap / pressed, 2)}
    closed = {'base': parts['base'], 'ring': parts['ring'], 'collar': parts['collar'], 'piston': parts['piston'], 'cup': c}
    chk = {}
    ks = list(closed)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            chk[f'{ks[i]}_vs_{ks[j]}'] = round((closed[ks[i]] & closed[ks[j]]).volume, 1)
    info['clash_mm3'] = chk
    # demould: piston pushed through the ring until the flange lands on the ring top
    info['demould_push_mm'] = {'piston_travel': TOP - CUP_H, 'needed': CUP_H + SPIGOT_H}
    json.dump(info, open(f'{OUT}/numbers.json', 'w'), indent=1)
    print(json.dumps(info, indent=1))
