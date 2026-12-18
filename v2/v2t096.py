# T096 case V2 shape studies: 2 x 18650, PETG, plain rounded box, in-line Gizont whip, clamp-rail hold-down.
# Frame: X long (0 = T096 PCB edge at the USB-C end), Y across, Z up (0 = T096 underside).
import math, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import Mesh, gizont, PAL, GLOW, BLK, DARK, ORG, TAN, OLV, SCR, VOID, STEEL, GRY, RED

# extra palette entries for the exploded view parts
PAL2 = PAL + ['#2f6b3a', '#c9ccc4', '#3b5f8a', '#6d4f2a', '#4a4d4a']
PCB, CELLC, CLAMP, CELLEND, LID2 = range(len(PAL), len(PAL2))

T_TOP, Z_SPLIT, Z_BOT, R_LONG, R_END = 12.3, -1.0, -21.9, 4.0, 3.0
CELL_D, CELL_L, CELL_ZC = 18.5, 65.5, -9.75

def rrect(hw, z0, z1, rt, rb, n=6):
    """rounded rectangle section (y,z), CCW; rt = top corner radius, rb = bottom corner radius"""
    pts = []
    def arc(cy, cz, r, a0, a1):
        if r <= 0.01: return [(cy, cz)]
        return [(cy + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    pts += arc(hw - rb, z0 + rb, rb, -math.pi / 2, 0) if rb > 0.01 else [(hw, z0)]
    pts += arc(hw - rt, z1 - rt, rt, 0, math.pi / 2) if rt > 0.01 else [(hw, z1)]
    pts += arc(-hw + rt, z1 - rt, rt, math.pi / 2, math.pi) if rt > 0.01 else [(-hw, z1)]
    pts += arc(-hw + rb, z0 + rb, rb, math.pi, 1.5 * math.pi) if rb > 0.01 else [(-hw, z0)]
    return pts

def shell_part(m, x0, x1, hw, z0, z1, rt, rb, col, end0=True, end1=True):
    """box segment with rounded long edges; ends rounded with R_END (all edges of the end face)"""
    st = []
    k = 5
    if end0:
        for i in range(k, 0, -1):
            th = math.pi / 2 * i / k; d = R_END * (1 - math.sin(th)); sh = R_END * (1 - math.cos(th))
            st.append((x0 + d, sh))
    else: st.append((x0, 0.0))
    if end1:
        for i in range(0, k + 1):
            th = math.pi / 2 * i / k; d = R_END * (1 - math.sin(th)); sh = R_END * (1 - math.cos(th))
            st.append((x1 - d, sh))
    else: st.append((x1, 0.0))
    secs = []
    for x, sh in st:
        zz0 = z0 + (sh if rb > 0 else 0); zz1 = z1 - (sh if rt > 0 else 0)
        secs.append((x, rrect(hw - sh, zz0, zz1, max(0.3, rt - sh * 0.5) if rt > 0 else 0, max(0.3, rb - sh * 0.5) if rb > 0 else 0)))
    m.loft(secs, col)

def details(m, x0, x1, hw, sma_z):
    # screen window (bezel + screen), flexure key U-slots with nubs, USB-C, bottom screw holes
    m.prism([(9.5, -8.6), (38.5, -8.6), (38.5, 8.6), (9.5, 8.6)], 'z', T_TOP - 0.01, T_TOP + 0.3, VOID)
    m.prism([(11.0, -6.8), (37.0, -6.8), (37.0, 6.8), (11.0, 6.8)], 'z', T_TOP + 0.3, T_TOP + 0.8, SCR)
    for sd in (1, -1):
        for poly in ([(0.3, 6.9), (0.9, 6.9), (0.9, 12.7), (0.3, 12.7)], [(0.9, 12.1), (5.5, 12.1), (5.5, 12.7), (0.9, 12.7)], [(0.9, 6.9), (5.5, 6.9), (5.5, 7.5), (0.9, 7.5)]):
            m.prism([(a, sd * b) for a, b in poly][:: (1 if sd > 0 else -1)], 'z', T_TOP - 0.01, T_TOP + 0.3, VOID)
        m.prism([(2.7 + 1.3 * math.cos(a), sd * 9.8 + 1.3 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]], 'z', T_TOP - 0.01, T_TOP + 0.6, BLK)
    m.prism([(-4.6, 2.5), (4.6, 2.5), (6.0, 3.6), (6.0, 4.8), (4.6, 5.9), (-4.6, 5.9), (-6.0, 4.8), (-6.0, 3.6)], 'x', x0 - 0.05, x0 + 0.3, VOID)
    m.cyl([x1 - 0.2, 0, sma_z], [1, 0, 0], 1.0, 5.2, 5.2, STEEL, n=6)
    gizont(m, [x1 + 0.8, 0, sma_z], [1, 0, 0])

def closed(m, L):
    x0, x1, hw = L['x0'], L['x1'], L['hw']
    shell_part(m, x0, x1, hw, Z_BOT, Z_SPLIT, 0, R_LONG, BLK)                     # base
    shell_part(m, x0 + 0.35, x1 - 0.35, hw - 0.35, Z_SPLIT - 0.01, Z_SPLIT + 0.6, 0, 0, DARK, end0=False, end1=False)  # split groove
    shell_part(m, x0, x1, hw, Z_SPLIT + 0.6, T_TOP, R_LONG, 0, BLK)               # lid
    details(m, x0, x1, hw, L['sma_z'])
    for x, y in L['bosses']:
        m.prism([(x + 1.7 * math.cos(a), y + 1.7 * math.sin(a)) for a in [i * math.pi / 6 for i in range(12)]], 'z', Z_BOT - 0.05, Z_BOT + 0.01, VOID)

def board(m, dz):
    m.prism([(0, -12.7), (52, -12.7), (52, 12.7), (0, 12.7)], 'z', 3.4 + dz, 5.0 + dz, PCB)
    m.prism([(0.5, -12.5), (51.5, -12.5), (51.5, 12.5), (0.5, 12.5)], 'z', 5.0 + dz, 10.26 + dz, GRY)
    m.prism([(11.0, -6.8), (37.0, -6.8), (37.0, 6.8), (11.0, 6.8)], 'z', 10.26 + dz, 10.36 + dz, SCR)
    m.prism([(5, -10), (30, -10), (30, 10), (5, 10)], 'z', 1.6 + dz, 3.4 + dz, STEEL)          # shield cans
    m.prism([(0.5, -8), (5.5, -8), (5.5, 8), (0.5, 8)], 'z', 0 + dz, 3.4 + dz, LID2)           # JST plugs
    m.prism([(-0.6, -4.5), (7, -4.5), (7, 4.5), (-0.6, 4.5)], 'z', 2.6 + dz, 5.8 + dz, STEEL)  # USB-C

def clamp(m, dz):
    for sd in (1, -1):
        y0, y1 = sorted((sd * 10.6, sd * 13.0))
        m.prism([(-0.5, y0), (53, y0), (53, y1), (-0.5, y1)], 'z', 0.6 + dz, 3.0 + dz, CLAMP)                      # rail
        ty0, ty1 = sorted((sd * 13.0, sd * 14.6))
        m.prism([(0.8, ty0), (4.2, ty0), (4.2, ty1), (0.8, ty1)], 'z', 1.3 + dz, 2.5 + dz, CLAMP)                   # key tab
        ey0, ey1 = sorted((sd * 8.6, sd * 13.0))
        m.prism([(52.0, ey0), (58.6, ey0), (58.6, ey1), (52.0, ey1)], 'z', 0.6 + dz, 3.0 + dz, CLAMP)             # screw ear
        m.prism([(55.3 + 1.0 * math.cos(a), sd * 11 + 1.0 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]], 'z', 3.0 + dz, 3.05 + dz, VOID)
        for xa in (8.0, 38.0):   # leaf springs: rise 0.8 mm above the rail top toward the free end
            m.loft([(None, [[xa, y0 + 0.4, 3.0 + dz], [xa, y1 - 0.4, 3.0 + dz], [xa, y1 - 0.4, 3.0 + dz + 0.01], [xa, y0 + 0.4, 3.0 + dz + 0.01]]),
                    (None, [[xa + 9, y0 + 0.4, 3.0 + dz + 0.8], [xa + 9, y1 - 0.4, 3.0 + dz + 0.8], [xa + 9, y1 - 0.4, 3.0 + dz + 1.6], [xa + 9, y0 + 0.4, 3.0 + dz + 1.6]])], CLAMP)

def exploded(m, L):
    x0, x1, hw = L['x0'], L['x1'], L['hw']
    w = 2.2
    # base tray: floor + walls (open top so the cells show)
    shell_part(m, x0, x1, hw, Z_BOT, Z_BOT + 2.4, 0, R_LONG, BLK)
    for poly in ([(x0 + 1, hw - w), (x1 - 1, hw - w), (x1 - 1, hw), (x0 + 1, hw)], [(x0 + 1, -hw), (x1 - 1, -hw), (x1 - 1, -hw + w), (x0 + 1, -hw + w)],
                 [(x0 + 0.6, -hw + 1), (x0 + 0.6 + 2.5, -hw + 1), (x0 + 0.6 + 2.5, hw - 1), (x0 + 0.6, hw - 1)], [(x1 - 3.1, -hw + 1), (x1 - 0.6, -hw + 1), (x1 - 0.6, hw - 1), (x1 - 3.1, hw - 1)]):
        m.prism(poly, 'z', Z_BOT + 2.3, Z_SPLIT, BLK)
    for x, y in L['bosses']:
        m.prism([(x + 2.3 * math.cos(a), y + 2.3 * math.sin(a)) for a in [i * math.pi / 6 for i in range(12)]], 'z', Z_BOT + 2.3, Z_SPLIT, DARK)
    for cx, cy in L['cells']:
        m.cyl([cx, cy, CELL_ZC], [1, 0, 0], CELL_L, CELL_D / 2, CELL_D / 2, CELLC, n=20)
        m.cyl([cx - 0.4, cy, CELL_ZC], [1, 0, 0], 0.4, 5, 5, CELLEND, n=12)
    clamp(m, 26); board(m, 40)
    lid = Mesh(); shell_part(m, x0, x1, hw, Z_SPLIT + 66, T_TOP + 66, R_LONG, 0, BLK)
    m.prism([(9.5, -8.6), (38.5, -8.6), (38.5, 8.6), (9.5, 8.6)], 'z', T_TOP + 65.99, T_TOP + 66.05, VOID)
    m.cyl([x1 - 0.2, 0, L['sma_z'] + (66 if L['sma_z'] > Z_SPLIT else 0)], [1, 0, 0], 1.0, 5.2, 5.2, STEEL, n=6)

STUDIES = []
def study(key, name, line, notes, L):
    a = Mesh(); closed(a, L); b = Mesh(); exploded(b, L)
    STUDIES.append({'key': key, 'name': name, 'line': line, 'notes': notes, 'L': L, 'm': a, 'x': b})

# A: cells side by side
LA = dict(x0=-8.5, x1=73.0, hw=21.6, sma_z=-4.8,
          cells=[(-1.0, 9.9), (-1.0, -9.9)],
          bosses=[(-3.6, 17.2), (-3.6, -17.2), (68.0, 17.2), (68.0, -17.2)])
study('brick', 'V2-A Brick', 'Cells side by side under the board. The compact option.',
      ['Outside about 82 x 43 x 34 mm, whip excluded', '4 closure screws, in the corners of the cell end bays', 'Whip on the centre line of the end face'], LA)
# B: cells end to end
LB = dict(x0=-8.5, x1=144.5, hw=15.4, sma_z=-4.8,
          cells=[(-1.0, 0.0), (70.5, 0.0)],
          bosses=[(-3.6, 10.6), (-3.6, -10.6), (68.0, 10.6), (68.0, -10.6), (139.6, 10.6), (139.6, -10.6)])
study('stick', 'V2-B Stick', 'Cells end to end under the board. Long and slim, held like a torch.',
      ['Outside about 153 x 31 x 34 mm, whip excluded', '6 closure screws: both ends and the middle bay', 'A free bay above the second cell, for a GPS patch or extras later'], LB)

def pack(m):
    cols, pts, ant = [], [], []
    for col, p, a in m.f:
        cols.append(col); pts.append([round(c * 10) for q in p for c in q]); ant.append(1 if a else 0)
    body = [q for col, p, a in m.f if not a for q in p]
    size = [round(max(q[k] for q in body) - min(q[k] for q in body)) for k in range(3)]
    return {'c': cols, 'p': pts, 'a': ant, 'size': size}

out = [{'key': s['key'], 'name': s['name'], 'line': s['line'], 'notes': s['notes'], 'm': pack(s['m']), 'x': pack(s['x'])} for s in STUDIES]
json.dump({'pal': PAL2, 'glow': sorted(GLOW), 'concepts': out}, open('v2.json', 'w'), separators=(',', ':'))
for o in out: print(o['name'], o['m']['size'], len(o['m']['c']), len(o['x']['c']))
