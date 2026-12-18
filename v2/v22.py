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
RAIL_Y0, RAIL_Y1 = 10.5, 18.0        # leaf strip 7.5 wide
STRIP_Z0, STRIP_Z1 = 1.8, 3.1        # 1.3 thick; flat top 0.3 below the PCB underside
EAR_Y1, EAR_Z0, EAR_Z1 = 19.2, 0.7, 3.1
CAMBER, SPAN = 1.5, 53.0
SCREWS = [(55.6, 11.0), (55.6, 16.8)]
RAIL_Z1 = EAR_Z1

def box(m, x0, x1, y0, y1, z0, z1, col):
    m.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'z', z0, z1, col)

def circ(cx, cy, r, n=14): return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def rail(m, sd=1, dz=0.0, dx=0.0, xmax=99.0, camber=0.0):
    """one leaf-spring rail: curved strip (key tongue at the USB end) + rigid screw ear at the far end"""
    Y = lambda y: sd * y
    y0, y1 = sorted((Y(RAIL_Y0), Y(RAIL_Y1)))
    bow = lambda x: camber * max(0.0, 1 - ((x - SPAN / 2) / (SPAN / 2)) ** 2) if 0 <= x <= SPAN else 0.0
    xs = [-4.0] + [SPAN * i / 24 for i in range(25)]
    xs = [x for x in xs if x <= min(SPAN, xmax)]
    secs = [(None, [[x + dx, y0, STRIP_Z0 + bow(x) + dz], [x + dx, y1, STRIP_Z0 + bow(x) + dz], [x + dx, y1, STRIP_Z1 + bow(x) + dz], [x + dx, y0, STRIP_Z1 + bow(x) + dz]]) for x in xs]
    m.loft(secs, CLAMP)
    # contact pad on the strip top at mid-span, over the PCB edge strip (y 10.8..12.4)
    if xmax > 30:
        p0, p1 = sorted((Y(10.8), Y(12.4)))
        pad = [(None, [[x + dx, p0, STRIP_Z1 + bow(x) + dz - 0.05], [x + dx, p1, STRIP_Z1 + bow(x) + dz - 0.05], [x + dx, p1, STRIP_Z1 + bow(x) + dz + h], [x + dx, p0, STRIP_Z1 + bow(x) + dz + h]])
               for x, h in ((23.0, 0.02), (24.5, 0.25), (26.5, 0.3), (28.5, 0.25), (30.0, 0.02))]
        m.loft(pad, CLAMP)
    if xmax > SPAN:
        e0, e1 = sorted((Y(RAIL_Y0), Y(EAR_Y1)))
        box(m, SPAN + dx, 58.5 + dx, e0, e1, EAR_Z0 + dz, EAR_Z1 + dz, CLAMP)
        for cx, cy in SCREWS:
            m.prism(circ(cx + dx, Y(cy), 1.0), 'z', EAR_Z1 + dz - 0.01, EAR_Z1 + dz + 0.05, VOID)
            m.prism(circ(cx + dx, Y(cy), 1.0), 'z', EAR_Z0 + dz - 0.05, EAR_Z0 + dz + 0.01, VOID)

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
        B(XI0, 0.0, 9.1, YI, 3.25, CEIL)          # above the slot
        if not reveal:
            B(XI0, 0.0, 9.1, YI, 0.6, 1.65)           # below the slot (slot floor)
            B(XI0, 0.0, 9.1, 10.35, 1.65, 3.25)       # inner cheek
        B(XI0, 0.0, 18.15, YI, 1.65, 3.25)        # outer cheek
        B(XI0, -4.15, 10.35, 18.15, 1.65, 3.25)   # slot back wall (4.15 mm deep slot)
        # double screw boss at the far end, from the ceiling down to the rail top (hard stop)
        for cx, cy in ([] if (cut_x or 99) < 50 else SCREWS):
            m.prism(circ(cx, Y(cy), 2.4), 'z', RAIL_Z1 + dz, CEIL + dz, LIDC)
            m.prism(circ(cx, Y(cy), 0.65), 'z', RAIL_Z1 + dz - 0.05, RAIL_Z1 + dz + 0.01, VOID)
        if (cut_x or 99) >= 50: B(53.2, 58.0, 11.0, 16.8, RAIL_Z1 + 2.0, CEIL)   # web joining the two bosses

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
a = Mesh(); rail(a, 1, camber=CAMBER)
b = Mesh(); lid_underside(b, cut_x=62); board(b); rail(b, -1); rail(b, 1, dz=-6, dx=5, camber=CAMBER)
C.append({'key': 'rail', 'name': 'Leaf-spring rail', 'line': 'One rail as printed: a single curved strip with a 1.5 mm bow, a key tongue at one end and a rigid screw ear at the other.',
          'notes': ['Strip 7.5 x 1.3 mm PETG, 53 mm working span', 'Bow 1.5 mm, flattened when the ear is screwed home', 'Small domed pad at mid-span is the only point that touches the PCB', 'Ear 2.4 mm thick with two 1.6 mm screw holes'],
          'm': pack(a), 'x': pack(b), 'cam1': [-0.35, -0.85, 0.4], 'cam2': [-0.55, 0.65, -0.55]})
c = Mesh(); lid_underside(c, cut_x=62); board(c); rail(c, 1); rail(c, -1)
d = Mesh(); lid_underside(d, cut_x=62); board(d); rail(d, 1); rail(d, -1, dz=-5, dx=4, camber=CAMBER)
C.append({'key': 'lid', 'name': 'Rails in the lid', 'line': 'Lid upside down, seen from below. Left: both rails fitted and flat. Right: one rail still bowed, before its screws go in.',
          'notes': ['Flat when fitted: the bow becomes the clamping force', 'Key slot 7.8 x 1.6 mm, closed on four sides', 'Boss pairs are the hard stop for each ear', 'Lid cut away at the SMA end for clarity'],
          'm': pack(c), 'x': pack(d), 'cam1': [-0.5, 0.6, -0.62], 'cam2': [-0.45, 0.7, -0.55], 'cam3': [0, 0, -1]})
e = Mesh(); lid_underside(e, cut_x=14, sides=(1,), reveal=True); rail(e, 1, dx=3.5, xmax=12)
f = Mesh(); lid_underside(f, cut_x=14, sides=(1,), reveal=True); rail(f, 1, xmax=12)
for mm in (e, f):
    box(mm, 0, 14, 0.0, 12.7, 3.4, 5.0, PCB); box(mm, 0.5, 14, 0.0, 12.5, 5.0, 10.26, GRY)
C.append({'key': 'key', 'name': 'Key close-up', 'line': 'The strip end is the key tongue. Left: part-way in. Right: home. The slot floor and inner cheek are hidden so you can see the tongue.',
          'notes': ['Slot closed above, below and both sides, 0.15 mm clearance', 'The slot roof takes the tongue end of the spring load', 'Tongue enters along the case axis, then the ear end swings up to the bosses'],
          'm': pack(e), 'x': pack(f), 'cam1': [-0.6, -0.45, -0.66], 'cam2': [-0.6, -0.45, -0.66], 'cam3': [0, 0, -1]})
json.dump({'pal': PAL2, 'glow': sorted(GLOW), 'concepts': C}, open('v22.json', 'w'), separators=(',', ':'))
for o in C: print(o['name'], o['m']['size'], len(o['m']['c']), len(o['x']['c']))
