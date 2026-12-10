import json, math
J = json.load(open('node4_numbers.json'))
o = []
def ln(x1, y1, x2, y2, cls='o'): o.append(f'<line class="{cls}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}"/>')
def tx(x, y, s, anchor='middle', size=3.0, cls='t', rot=None):
    r = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot is not None else ''
    o.append(f'<text class="{cls}" x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-size="{size}"{r}>{s}</text>')
def hdim(x1, x2, y, yref1, yref2, label, above=True):
    ln(x1, yref1, x1, y + (1.5 if y > yref1 else -1.5), 'd'); ln(x2, yref2, x2, y + (1.5 if y > yref2 else -1.5), 'd')
    o.append(f'<line class="d" x1="{x1:.2f}" y1="{y:.2f}" x2="{x2:.2f}" y2="{y:.2f}" marker-start="url(#a)" marker-end="url(#a)"/>')
    tx((x1 + x2) / 2, y - 1.2 if above else y + 4, label)
def vdim(y1, y2, x, xref1, xref2, label):
    ln(xref1, y1, x + 1.5, y1, 'd'); ln(xref2, y2, x + 1.5, y2, 'd')
    o.append(f'<line class="d" x1="{x:.2f}" y1="{y1:.2f}" x2="{x:.2f}" y2="{y2:.2f}" marker-start="url(#a)" marker-end="url(#a)"/>')
    tx(x - 1.2, (y1 + y2) / 2, label, rot=-90)
def leader(x1, y1, x2, y2, label, anchor='start'):
    o.append(f'<line class="d" x1="{x2:.2f}" y1="{y2:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" marker-end="url(#a)"/>')
    ln(x2, y2, x2 + (8 if anchor == 'start' else -8), y2, 'd'); tx(x2 + (9 if anchor == 'start' else -9), y2 + 1, label, anchor)
def poly(pts, cls='o', close=True):
    o.append(f'<{"polygon" if close else "polyline"} class="{cls}" points="' + ' '.join(f'{x:.2f},{y:.2f}' for x, y in pts) + '"/>')

# frame
o.append('<rect class="frame" x="5" y="5" width="287" height="200"/>')
# VIEW 1: section A-A, 4:1
S1, cx, cy = 4, 60, 60
pts = [(cx + S1 * x, cy - S1 * y) for x, y in J['outline']]
poly(pts, 'o sec')
o.append(f'<circle class="o" cx="{cx}" cy="{cy}" r="{S1 * J["hole_d"] / 2:.2f}" fill="#fff"/>')
ln(cx - 50, cy, cx + 50, cy, 'c'); ln(cx, cy - 36, cx, cy + 50, 'c')
xL, xR = cx + S1 * -J['prof_w'] / 2, cx + S1 * J['prof_w'] / 2
yT, yB = cy - S1 * J['prof_ymax'], cy - S1 * J['prof_ymin']
hdim(xL, xR, yB + 14, cy + S1 * 3, cy + S1 * 3, f'{J["prof_w"]:.1f}', above=False)
hdim(cx - S1 * 3, cx + S1 * 3, yB + 5, yB, yB, '6.0 arm', above=False)
vdim(yT, yB, xR + 10, xR - 4, cx + 3 * S1, f'{J["prof_h"]:.1f}')
tx(cx, cy - S1 * 6.3, '120°', size=3.2)
leader(cx + .5, cy - S1 * J['apex'] - .5, cx + 26, cy - 40, 'groove root 3.46 from centre')
leader(cx + S1 * 1.9, cy + S1 * 1.9, cx + 22, cy + 22, 'Ø5.5 through')
leader(cx - S1 * 10.4, cy - S1 * 3.5, cx - 24, cy - 40, 'arm ends R1', 'end')
tx(cx, 131, 'SECTION A–A · BODY PROFILE · SCALE 4:1', size=3.2, cls='h')
tx(cx, 136, 'Three 6 mm arms at 120°. The gaps between them are the grooves.', size=2.6)
tx(cx, 140, 'Same profile along the full length of the moulding.', size=2.6)

# VIEW 2: body side view, 1.5:1
S2, x0, yc = 1.5, 128, 52
L, h = J['body_l'] * S2, J['prof_h'] * S2
ytop, ybot = yc - J['prof_ymax'] * S2, yc - J['prof_ymin'] * S2
poly([(x0, ytop), (x0 + L, ytop), (x0 + L, ybot), (x0, ybot)])
for yy in (J['apex'] * S2, -J['apex'] * S2 / 2):
    ln(x0, yc - yy, x0 + L, yc - yy, 'o thin')
ch = (J['csk_d'] - J['hole_d']) / 2 * S2
for sg in (-1, 1):
    ln(x0, yc + sg * J['hole_d'] / 2 * S2, x0 + L - ch, yc + sg * J['hole_d'] / 2 * S2, 'h')
    ln(x0 + L - ch, yc + sg * J['hole_d'] / 2 * S2, x0 + L, yc + sg * J['csk_d'] / 2 * S2, 'h')
ln(x0 - 6, yc, x0 + L + 6, yc, 'c')
hdim(x0, x0 + L, ybot + 9, ybot, ybot, f'{J["body_l"]:.1f} ±0.3', above=False)
ln(x0 - 4, yc - 18, x0 - 4, yc - 12, 'd'); tx(x0 - 4, yc - 19.5, 'A')
ln(x0 - 4, yc + 15, x0 - 4, yc + 21, 'd'); tx(x0 - 4, yc + 25, 'A')
leader(x0 + L - 1, yc + J['csk_d'] / 2 * S2 - 1, x0 + L - 30, ybot + 19, 'countersink Ø10 × 90°, front end only', 'end')
tx(x0 - 2, ytop - 2, 'wall end', anchor='end', size=2.6); tx(x0 + L + 2, ytop - 2, 'front end', anchor='start', size=2.6)
tx(x0 + L / 2, 98, 'BODY · SIDE VIEW · SCALE 1.5:1', size=3.2, cls='h')
tx(x0 + L / 2, 103, 'Cut from the moulding. Ends square to ±0.5°, edges lightly eased.', size=2.6)

# VIEW 3: cap section, 2.5:1
S3, ccx, cbase = 2.5, 58, 176
R, T, rr = J['cap_d'] / 2, J['cap_t'], J['cap_r']
rc, tr, rm, tm = J['rec_d'] / 2, J['rec_t'], J['mag_d'] / 2, J['mag_t']
def P(x, y): return (ccx + S3 * x, cbase - S3 * y)
arcR = [P(R - rr + rr * math.cos(math.radians(a)), T - rr + rr * math.sin(math.radians(a))) for a in range(0, 91, 10)]
arcL = [P(-R + rr + rr * math.cos(math.radians(a)), T - rr + rr * math.sin(math.radians(a))) for a in range(90, 181, 10)]
sec = [P(-R, 0), P(-rc, 0), P(-rc, tr), P(-rm, tr), P(-rm, tr + tm), P(rm, tr + tm), P(rm, tr), P(rc, tr), P(rc, 0), P(R, 0)] + arcR + arcL
poly(sec, 'o sec')
ln(ccx, cbase + 4, ccx, cbase - S3 * T - 4, 'c')
hdim(ccx - S3 * R, ccx + S3 * R, cbase - S3 * T - 6, cbase - S3 * T + 2, cbase - S3 * T + 2, 'Ø30')
hdim(ccx - S3 * rc, ccx + S3 * rc, cbase + 5, cbase, cbase, 'recess Ø23 × 1.6 deep', above=False)
tx(ccx, cbase + 13.5, 'magnet pocket Ø10.2 × 3.1 deep, centred', size=2.8)
vdim(cbase - S3 * T, cbase, ccx + S3 * R + 7, ccx + S3 * R, ccx + S3 * R, '9.0')
leader(ccx + S3 * (R - rr * .3), cbase - S3 * (T - rr * .3), ccx + S3 * R + 4, cbase - S3 * T - 8, 'R2.5')
tx(ccx, 197.5, 'CAP · SECTION · SCALE 2.5:1', size=3.2, cls='h')
tx(ccx, 202, 'Turned in one piece. Recess and pocket on the flat face.', size=2.6)

# VIEW 4: assembly, 1:1
ax, ay, PH = 172, 156, 32
wall = 42
o.append(f'<rect class="wall" x="{ax - wall:.1f}" y="{ay - PH - 2:.1f}" width="{wall}" height="{2 * PH + 4}"/>')
for s in (-1, 1):
    y1 = ay + s * 4; y2 = ay + s * PH
    o.append(f'<rect class="pod" x="{ax:.1f}" y="{min(y1, y2):.1f}" width="{J["pod_d"]:.1f}" height="{abs(y2 - y1):.1f}"/>')
o.append(f'<rect class="plug" x="{ax - 32:.1f}" y="{ay - 3:.1f}" width="30" height="6"/>')
o.append(f'<rect class="oak" x="{ax:.1f}" y="{ay - 4:.1f}" width="{J["body_l"]:.1f}" height="8"/>')
o.append(f'<rect class="steel" x="{ax + J["body_l"] - 120:.1f}" y="{ay - 1.25:.1f}" width="117" height="2.5"/>')
o.append(f'<path class="steel" d="M{ax + J["body_l"] - 3:.1f} {ay - 1.25} L{ax + J["body_l"]:.1f} {ay - 4.5} v9 L{ax + J["body_l"] - 3:.1f} {ay + 1.25} z"/>')
cx0 = ax + J['pod_d']
o.append(f'<path class="oak" d="M{cx0:.1f} {ay - 15} h{J["cap_t"] - 2.5:.1f} q2.5 0 2.5 2.5 v25 q0 2.5 -2.5 2.5 h-{J["cap_t"] - 2.5:.1f} v-3.5 h1.6 v-23 h-1.6 z"/>')
o.append(f'<rect class="steel" x="{cx0 + J["rec_t"]:.1f}" y="{ay - 5.1:.1f}" width="3.1" height="10.2"/>')
tx(ax - wall / 2, ay - PH - 4, 'wall', size=2.6); tx(ax + 40, ay - 18, 'pod', size=2.6); tx(ax + 40, ay + 20, 'pod', size=2.6)
hdim(ax, ax + J['pod_d'], ay - PH - 6, ay - PH, ay - PH, 'pod depth 83.3')
leader(cx0 + 7, ay - 13, ax + 52, ay - PH - 14, 'cap, magnet grabs the screw head')
leader(ax + 30, ay + 1, ax + 48, ay + PH + 7, 'body, 1.5 proud of the pods')
leader(ax - 20, ay + 1, ax - 6, ay + PH + 7, '5 × 120 csk screw, 6 mm plug', 'end')
tx(ax + 40, 201, 'ON THE WALL · SCALE 1:1 · FOR INFORMATION', size=3.2, cls='h')

# title block
o.append('<rect class="tb" x="200" y="5" width="92" height="24"/>')
tx(203, 13, 'GARDNA', anchor='start', size=5, cls='h'); tx(203, 19, 'Corner node v4 · body + cap', anchor='start', size=3.2)
tx(203, 25, 'For quotation · Rev A · 7 Dec 2026 · mm', anchor='start', size=2.6)
tx(289, 13, 'Oak', anchor='end', size=3.2)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 297 210" width="297mm" height="210mm" font-family="Helvetica, Arial, sans-serif">
<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#222"/></marker>
<pattern id="hatch" width="1.6" height="1.6" patternTransform="rotate(45)" patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="1.6" stroke="#8a6a44" stroke-width=".25"/></pattern>
<pattern id="hw" width="2.5" height="2.5" patternTransform="rotate(-45)" patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="2.5" stroke="#999" stroke-width=".3"/></pattern></defs>
<style>
.o{{fill:none;stroke:#1b1b1b;stroke-width:.4;stroke-linejoin:round}} .sec{{fill:url(#hatch)}} .thin{{stroke-width:.25}}
.h{{stroke:#1b1b1b;stroke-width:.22;stroke-dasharray:1.4 .8}} .c{{stroke:#777;stroke-width:.15;stroke-dasharray:4 1 .6 1}}
.d{{stroke:#222;stroke-width:.16;fill:none}} .t{{fill:#222}} text.h{{fill:#12392b;font-weight:700;stroke:none}}
.frame{{fill:none;stroke:#12392b;stroke-width:.5}} .tb{{fill:#f5ebda;stroke:#12392b;stroke-width:.4}}
.wall{{fill:url(#hw);stroke:#555;stroke-width:.3}} .pod{{fill:#e9d2b3;stroke:#a87a48;stroke-width:.3}} .oak{{fill:#d6ad74;stroke:#7a5230;stroke-width:.35}}
.steel{{fill:#b9bec4;stroke:#555;stroke-width:.25}} .plug{{fill:#e0613e;stroke:#a33;stroke-width:.25;opacity:.8}}
</style>
<rect width="297" height="210" fill="#fff"/>
{''.join(o)}
</svg>'''
open('node4_drawing.svg', 'w').write(svg)
print(len(svg))
