# T096 V2.1 Brick: keyed clamp-rail interface meshes (rail, lid underside, assembled) for the page renderer.
import math, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import Mesh, PAL, GLOW, BLK, DARK, SCR, VOID, STEEL, GRY

PAL2 = PAL + ['#2f6b3a', '#c9ccc4', '#3b5f8a', '#6d4f2a', '#4a4d4a', '#8a6d3b']
PCB, CELLC, CLAMP, CELLEND, PARTS, LIDC = range(len(PAL), len(PAL2))

# Brick V2.1 numbers (mm)
END_W, SIDE_W = 3.0, 5.0
XI0, XI1 = -6.0, 70.5           # interior X (USB end bay 6 mm, cells -1 .. 64.5, far bay)
YI = 19.6                       # interior half width (two 18650 pockets side by side)
X0, X1, HW = XI0 - END_W, XI1 + END_W, YI + SIDE_W
CEIL, TOP = 10.3, 12.3          # lid ceiling (top of T096 cover) and lid top
RAIL_Y0, RAIL_Y1, RAIL_Z0, RAIL_Z1 = 10.6, 19.2, 0.6, 3.0
TONGUE_Y1 = 17.0
SCREWS = [(55.6, 11.2), (55.6, 16.8)]

def box(m, x0, x1, y0, y1, z0, z1, col):
    m.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'z', z0, z1, col)

def circ(cx, cy, r, n=14): return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def rail(m, sd=1, dz=0.0, dx=0.0, xmax=99.0):
    """one clamp rail (sd = +1 / -1 side). Plate + tongue + ear, 2 leaf springs, 2 screw holes."""
    Y = lambda y: sd * y
    def B(x0, x1, y0, y1, z0, z1, col=CLAMP):
        a, b = sorted((Y(y0), Y(y1))); box(m, x0 + dx, x1 + dx, a, b, z0 + dz, z1 + dz, col)
    B(0.0, min(58.5, xmax), RAIL_Y0, RAIL_Y1, RAIL_Z0, RAIL_Z1)          # plate
    B(-4.0, 0.0, RAIL_Y0, TONGUE_Y1, RAIL_Z0, RAIL_Z1)        # key tongue
    for xa in [v for v in (8.0, 36.0) if v + 10 < xmax]:                                     # leaf springs: U-slot outline + raised tongue
        for poly in ([(xa - 0.6, 10.7), (xa + 10, 10.7), (xa + 10, 11.0), (xa - 0.6, 11.0)], [(xa - 0.6, 12.6), (xa + 10, 12.6), (xa + 10, 12.9), (xa - 0.6, 12.9)],
                     [(xa - 0.6, 11.0), (xa - 0.3, 11.0), (xa - 0.3, 12.6), (xa - 0.6, 12.6)]):
            a = [(p + dx, Y(q)) for p, q in poly]; a = a if sd > 0 else a[::-1]
            m.prism(a, 'z', RAIL_Z1 + dz - 0.01, RAIL_Z1 + dz + 0.04, VOID)
        y0, y1 = sorted((Y(11.0), Y(12.6)))
        m.loft([(None, [[xa + dx, y0, RAIL_Z1 + dz], [xa + dx, y1, RAIL_Z1 + dz], [xa + dx, y1, RAIL_Z1 + dz + 0.05], [xa + dx, y0, RAIL_Z1 + dz + 0.05]]),
                (None, [[xa + 9.6 + dx, y0, RAIL_Z1 + dz + 0.8], [xa + 9.6 + dx, y1, RAIL_Z1 + dz + 0.8], [xa + 9.6 + dx, y1, RAIL_Z1 + dz + 1.3], [xa + 9.6 + dx, y0, RAIL_Z1 + dz + 1.3]])], CLAMP)
    for cx, cy in [p for p in SCREWS if p[0] < xmax]:
        m.prism(circ(cx + dx, Y(cy), 1.0), 'z', RAIL_Z1 + dz - 0.01, RAIL_Z1 + dz + 0.05, VOID)
        m.prism(circ(cx + dx, Y(cy), 1.0), 'z', RAIL_Z0 + dz - 0.05, RAIL_Z0 + dz + 0.01, VOID)

def lid_underside(m, dz=0.0, cut_x=None, x_lo=None, sides=(1, -1), reveal=False):
    """lid: top skin, walls down to the lip, key blocks with slots, double screw bosses (seen from below)."""
    xr = X1 if cut_x is None else cut_x; xl = X0 if x_lo is None else x_lo
    ylo = -HW if -1 in sides else 0.0; yhi = HW if 1 in sides else 0.0
    box(m, xl, xr, ylo, yhi, CEIL + dz, TOP + dz, LIDC)                       # top skin
    for sd in sides:
        a, b = sorted((sd * YI, sd * HW)); box(m, xl, xr, a, b, -1.0 + dz, CEIL + dz, LIDC)   # side walls
    box(m, X0, XI0, max(-YI, ylo), min(YI, yhi), -1.0 + dz, CEIL + dz, LIDC)  # USB end wall
    if cut_x is None: box(m, XI1, X1, -YI, YI, -1.0 + dz, CEIL + dz, LIDC)
    for sd in sides:
        Y = lambda y: sd * y
        def B(x0, x1, y0, y1, z0, z1):
            a, b = sorted((Y(y0), Y(y1))); box(m, x0, x1, a, b, z0 + dz, z1 + dz, LIDC)
        # key block hanging from the ceiling at the USB end, slot open toward +X for the rail tongue
        B(XI0, 0.0, 9.1, YI, 3.15, CEIL)          # above the slot
        if not reveal:
            B(XI0, 0.0, 9.1, YI, -0.4, 0.45)          # below the slot (slot floor)
            B(XI0, 0.0, 9.1, 10.45, 0.45, 3.15)       # inner cheek
        B(XI0, 0.0, 17.15, YI, 0.45, 3.15)        # outer cheek
        B(XI0, -4.15, 10.45, 17.15, 0.45, 3.15)   # slot back wall (4.15 mm deep slot)
        # double screw boss at the far end, from the ceiling down to the rail top (hard stop)
        for cx, cy in ([] if (cut_x or 99) < 50 else SCREWS):
            m.prism(circ(cx, Y(cy), 2.4), 'z', RAIL_Z1 + dz, CEIL + dz, LIDC)
            m.prism(circ(cx, Y(cy), 0.65), 'z', RAIL_Z1 + dz - 0.05, RAIL_Z1 + dz + 0.01, VOID)
        if (cut_x or 99) >= 50: B(53.2, 58.0, 11.2, 16.8, RAIL_Z1 + 2.0, CEIL)   # web joining the two bosses

def board(m, dz=0.0):
    box(m, 0, 52, -12.7, 12.7, 3.4 + dz, 5.0 + dz, PCB)
    box(m, 0.5, 51.5, -12.5, 12.5, 5.0 + dz, 10.26 + dz, GRY)
    box(m, 5, 30, -9.9, 9.9, 1.6 + dz, 3.4 + dz, STEEL)
    box(m, 0.5, 5.5, -8, 8, 0.0 + dz, 3.4 + dz, PARTS)

def pack(m):
    cols, pts, ant = [], [], []
    for col, p, a in m.f:
        cols.append(col); pts.append([round(c * 10) for q in p for c in q]); ant.append(1 if a else 0)
    body = [q for col, p, a in m.f for q in p]
    size = [round(max(q[k] for q in body) - min(q[k] for q in body)) for k in range(3)]
    return {'c': cols, 'p': pts, 'a': ant, 'size': size}

C = []
# 1: the rail alone (+ its mirror twin offset), and the rail sliding into the lid (exploded)
a = Mesh(); rail(a, 1)
b = Mesh(); lid_underside(b, cut_x=62); board(b); rail(b, 1, dz=-7, dx=6); rail(b, -1)
C.append({'key': 'rail', 'name': 'Clamp rail', 'line': 'One rail, shown springs-up. The second rail is its mirror image.',
          'notes': ['Plate 8.6 mm wide, from the PCB edge out to the lid side wall', 'Key tongue 6.4 mm wide, 4 mm long', 'Two leaf springs, cut into the plate, standing 0.8 mm proud', 'Two 1.6 mm screw holes side by side in the ear'],
          'm': pack(a), 'x': pack(b), 'cam1': [-0.55, -0.7, 0.55], 'cam2': [-0.55, 0.65, -0.55]})
# 2: lid underside interface, then everything installed
c = Mesh(); lid_underside(c, cut_x=62)
d = Mesh(); lid_underside(d, cut_x=62); board(d); rail(d, 1); rail(d, -1)
C.append({'key': 'lid', 'name': 'Lid interface', 'line': 'The lid seen from below: key blocks with slots at the USB end and double bosses at the far end.',
          'notes': ['Key slot 6.7 x 2.7 mm, 4.15 mm deep, closed on four sides', 'Boss pairs hang from the lid ceiling; their faces are the hard stop', 'Board drops in first, rails go in after it', 'Lid cut away at the SMA end for clarity'],
          'm': pack(c), 'x': pack(d), 'cam1': [-0.5, 0.6, -0.62], 'cam2': [-0.45, 0.7, -0.55], 'cam3': [0, 0, -1]})
# 3: close-up of the key: tongue part-way into the slot, then home
e = Mesh(); lid_underside(e, cut_x=14, sides=(1,), reveal=True); rail(e, 1, dx=3.5, xmax=12)
f = Mesh(); lid_underside(f, cut_x=14, sides=(1,), reveal=True); rail(f, 1, xmax=12)
for mm in (e, f):
    box(mm, 0, 14, 0.0, 12.7, 3.4, 5.0, PCB); box(mm, 0.5, 14, 0.0, 12.5, 5.0, 10.26, GRY)
C.append({'key': 'key', 'name': 'Key close-up', 'line': 'USB end, lid upside down, seen from below. Left: tongue part-way in. Right: tongue home. The slot floor and inner cheek are hidden so you can see the tongue.',
          'notes': ['Slot is closed above, below and on both sides: the tongue cannot lift, drop or swing', 'Tongue slides in along the case axis, then the far end swings down onto the bosses',
                    '0.15 mm clearance all round, so it is a firm push fit in PETG', 'The key block hangs from the lid ceiling and joins the end and side walls'],
          'm': pack(e), 'x': pack(f), 'cam1': [-0.6, -0.45, -0.66], 'cam2': [-0.6, -0.45, -0.66], 'cam3': [0, 0, -1]})
json.dump({'pal': PAL2, 'glow': sorted(GLOW), 'concepts': C}, open('v21.json', 'w'), separators=(',', ':'))
for o in C: print(o['name'], o['m']['size'], len(o['m']['c']), len(o['x']['c']))
