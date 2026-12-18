# Round 3: 15 in-line-whip concepts, mostly rectangular, all features as geometry only (black PCTG).
import math, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

XA, ZC, W0, T0, B0 = -10.0, -6.0, 16.5, 12.9, -25.5
KEY = BLK

def boxsec(s=1.0, c=3.0, W=W0, T=T0, B=B0, zc=ZC):
    y = lambda v: v * s; z = lambda v: zc + (v - zc) * s; cc = c * s
    return [(-y(W) + cc, z(T)), (y(W) - cc, z(T)), (y(W), z(T) - cc), (y(W), z(B) + cc), (y(W) - cc, z(B)), (-y(W) + cc, z(B)), (-y(W), z(B) + cc), (-y(W), z(T) - cc)]

def boxbody(m, c=3.0, nose=((69, 1.0), (84, 0.36), (88, 0.36)), tail=0.9, sec=boxsec):
    st = [(XA, sec(tail, c * 1.6)), (XA + 2.5, sec(1.0, c))] + [(x, sec(s, c)) for x, s in nose]
    m.loft(st, BLK)
    return nose[-1][0]

def side(m, poly_xz, h, W=W0):
    for sd in (1, -1):
        y0, y1 = (W - 0.05, W + h) if sd > 0 else (-W - h, -W + 0.05)
        m.prism(poly_xz, 'y', y0, y1, BLK)

def pyramid(m, x, z, a, h, W=W0):
    for sd in (1, -1):
        yb, yt = sd * (W - 0.05), sd * (W + h)
        base = [[x - a, yb, z - a], [x + a, yb, z - a], [x + a, yb, z + a], [x - a, yb, z + a]]
        apex = [x, yt, z]; ref = [x, sd * (W - 1), z]
        for i in range(4): m.face([base[i], base[(i + 1) % 4], apex], BLK, ref)

def finish(m, tipx, z=T0):
    topfit(m, z, keys=KEY); usb(m, XA + 0.2, 4.2)
    m.cyl([tipx - 1.5, 0, ZC], [1, 0, 0], 2.0, 5.6, 5.6, BLK)
    gizont(m, [tipx + 0.4, 0, ZC], [1, 0, 0])

C = []
def concept(key, name, kind, line, notes, build):
    m = Mesh(); build(m); C.append({'key': key, 'name': name, 'kind': kind, 'line': line, 'notes': notes, 'mesh': m})

# 1 SLAB
def b1(m):
    tip = boxbody(m, c=4.5)
    for z0 in (-19, -12.5, -6, 0.5):
        side(m, [(4, z0), (62, z0), (64, z0 + 1.6), (2, z0 + 1.6)], 1.2)
    for sd in (1, -1):
        m.prism([(2, sd * 7), (64, sd * 7), (64, sd * 11), (2, sd * 11)], 'z', B0 - 1.4, B0 + 0.05, BLK)
    finish(m, tip)
concept('slab', 'Slab', 'rect', 'A heavy-chamfered block with four long ribs down each flank and two skids underneath.',
        ['Ribs run the full length of the cell', 'Skids keep it level on a table', 'Big 4.5 mm chamfers soften the box'], b1)

# 2 INGOT
def b2(m):
    st = [(XA, boxsec(0.88, 9)), (XA + 3, boxsec(1, 6))]
    st += [(69, boxsec(1, 6))]
    m.loft(st, BLK)
    for x0, x1, s in ((69, 74.5, 0.78), (74.5, 79.5, 0.58), (79.5, 86, 0.4)):
        m.loft([(x0, boxsec(s, 6 * s)), (x1, boxsec(s, 6 * s))], BLK)
    for poly in ([(7.4, -10.6), (40.6, -10.6), (40.6, -8.8), (7.4, -8.8)], [(7.4, 8.8), (40.6, 8.8), (40.6, 10.6), (7.4, 10.6)],
                 [(7.4, -8.8), (9.2, -8.8), (9.2, 8.8), (7.4, 8.8)], [(38.8, -8.8), (40.6, -8.8), (40.6, 8.8), (38.8, 8.8)]):
        m.prism(poly, 'z', T0 - 0.05, T0 + 1.4, BLK)
    finish(m, 86)
concept('ingot', 'Ingot', 'rect', 'A cast-ingot block with deep 6 mm chamfers, a raised guard frame round the screen and a three-step nose.',
        ['Frame protects the screen face-down', 'Stepped nose reads as machined', 'No small details to snag'], b2)

# 3 RAIL
def b3(m):
    tip = boxbody(m, c=2.2)
    m.prism([(42, -5.6), (67, -5.6), (67, 5.6), (42, 5.6)], 'z', T0 - 0.05, T0 + 1.2, BLK)
    for i in range(5):
        x = 43.2 + i * 5.26
        m.prism([(x, -5.6), (x + 2.9, -5.6), (x + 2.9, 5.6), (x, 5.6)], 'z', T0 + 1.15, T0 + 3.0, BLK)
    for i in range(10):
        x = 6 + i * 5.26
        side(m, [(x, -10.5), (x + 2.9, -10.5), (x + 2.9, -3.5), (x, -3.5)], 1.8)
    side(m, [(5, -11.5), (60, -11.5), (60, -2.5), (5, -2.5)], 0.8)
    finish(m, tip)
concept('rail', 'Rail', 'rect', 'Picatinny-style toothed rails on the rear deck and both flanks.',
        ['5.26 mm tooth pitch, the real rail spacing', 'Top rail sits behind the screen', 'The teeth are grip, not a working mount'], b3)

# 4 LOUVRE
def b4(m):
    tip = boxbody(m, c=3)
    for sd in (1, -1):
        for z in range(-18, 6, 3):
            poly = [(sd * (W0 - 0.05), z), (sd * (W0 + 1.7), z - 1.3), (sd * (W0 + 1.7), z - 0.5), (sd * (W0 - 0.05), z + 0.8)]
            m.prism(poly if sd > 0 else poly[::-1], 'x', 10, 58, BLK)
    side(m, [(8, -21.5), (60, -21.5), (60, -19.8), (8, -19.8)], 2.0)
    side(m, [(8, 5.0), (60, 5.0), (60, 6.7), (8, 6.7)], 2.0)
    side(m, [(8, -19.8), (9.7, -19.8), (9.7, 5.0), (8, 5.0)], 2.0)
    side(m, [(58.3, -19.8), (60, -19.8), (60, 5.0), (58.3, 5.0)], 2.0)
    finish(m, tip)
concept('louvre', 'Louvre', 'rect', 'Angled louvre banks on both flanks, set in a raised frame.',
        ['Eight slats per side, angled downward', 'Can be real vents over the cell bay', 'Reads like equipment-rack ventilation'], b4)

# 5 ARMOUR
def b5(m):
    tip = boxbody(m, c=2.5)
    side(m, [(6, -20), (58, -20), (62, -16), (62, 4), (58, 8), (6, 8), (2, 4), (2, -16)], 1.6)
    for sd in (1, -1):
        for x, z in ((6.5, -15.5), (6.5, 3.5), (57.5, -15.5), (57.5, 3.5)):
            y0 = W0 + 1.5 if sd > 0 else -W0 - 2.6
            m.prism([(x + 1.6 * math.cos(a), z + 1.6 * math.sin(a)) for a in [k * math.pi / 3 for k in range(6)]], 'y', y0, y0 + 1.1, BLK)
    m.prism([(4, -9), (62, -9), (62, 9), (4, 9)], 'z', B0 - 1.4, B0 + 0.05, BLK)
    finish(m, tip)
concept('armour', 'Armour', 'rect', 'Bolted armour plates on both flanks and a skid plate underneath.',
        ['Plates can be the real screwed side covers', 'Hex bolt heads at the plate corners', 'Plates take the knocks, not the case'], b5)

# 6 ZIGGURAT
def b6(m):
    lower = lambda s, c=3.0: [(-W0 * s + c * s, ZC + 2 * s), (W0 * s - c * s, ZC + 2 * s), (W0 * s, ZC + 2 * s - 0.01), (W0 * s, ZC + (B0 + c - ZC) * s), (W0 * s - c * s, ZC + (B0 - ZC) * s), (-W0 * s + c * s, ZC + (B0 - ZC) * s), (-W0 * s, ZC + (B0 + c - ZC) * s), (-W0 * s, ZC + 2 * s - 0.01)]
    m.loft([(XA, lower(0.92)), (XA + 2, lower(1)), (69, lower(1)), (84, lower(0.4)), (88, lower(0.4))], BLK)
    up = lambda t, w=14.9, c=2.0: [(-w + c, t), (w - c, t), (w, t - c), (w, -4.1), (-w, -4.1), (-w, t - c)]
    m.loft([(XA + 1, up(T0 - 1.5)), (XA + 3, up(T0)), (56, up(T0)), (66, up(-1.6, 13, 1.0))], BLK)
    finish(m, 88)
concept('ziggurat', 'Ziggurat', 'rect', 'Two stacked tiers: a narrow deck for the board on a wider base for the cell, with a sloped step down to the nose.',
        ['The step line follows the real board and cell layout', 'Ledge along each side for a thumb', 'Deck slopes away in front of the whip'], b6)

# 7 KNURL
def b7(m):
    tip = boxbody(m, c=3)
    for i in range(13):
        for j in range(6):
            x = 8 + i * 4.4 + (2.2 if j % 2 else 0); z = -18 + j * 4.2
            if x < 62: pyramid(m, x, z, 1.55, 1.0)
    finish(m, tip)
concept('knurl', 'Knurl', 'rect', 'Diamond-knurl panels cover both flanks of a plain block.',
        ['Grippy with wet or gloved hands', 'Pyramids 3 mm across, 1 mm tall: prints cleanly on its side', 'Clean top and ends'], b7)

# 8 BAFFLE BLOCK
def b8(m):
    tip = boxbody(m, c=2.5)
    for x in range(40, 68, 5):
        m.loft([(x, boxsec(1.075, 3.2)), (x + 2.4, boxsec(1.075, 3.2))], BLK)
    finish(m, tip)
concept('baffleblock', 'Baffle Block', 'rect', 'Square collars stacked down the rear half of a rectangular body.',
        ['Six collars over the cell end', 'Collars stop it sliding in a pouch', 'Front half left clean round the screen'], b8)

# 9 WEDGE
def b9(m):
    def sec(x):
        t = T0 if x <= 50 else T0 - (T0 - (ZC + 4.5)) * min(1, (x - 50) / 36)
        b = B0 if x <= 68.5 else B0 + (B0 - (ZC - 4.5)) * -min(1, (x - 68.5) / 17.5)
        w = W0 if x <= 66 else W0 - (W0 - 6) * min(1, (x - 66) / 20)
        cr = -2.0 if x <= 66 else -2 + (ZC + 2) * min(1, (x - 66) / 20)
        return [(-(w - 2.2), t), (w - 2.2, t), (w, cr), (w - 4.5, b), (-(w - 4.5), b), (-w, cr)]
    m.loft([(XA, [(a * 0.9, ZC + (b_ - ZC) * 0.9) for a, b_ in sec(0)])] + [(x, sec(x)) for x in (XA + 2.5, 50, 58, 66, 72, 78, 86)], BLK)
    finish(m, 86)
concept('wedge', 'Wedge', 'rect', 'A hard chine runs the full length and the deck ramps down into the whip.',
        ['Hexagonal section with sharp side chines', 'Deck starts dropping right after the board', 'Looks fast, stays printable (no overhangs past 45 degrees)'], b9)

# 10 CHEVRON BLOCK
def b10(m):
    tip = boxbody(m, c=3)
    for x in (16, 26, 36, 46, 56):
        side(m, [(x, -6), (x + 2.4, -6), (x + 2.4 - 7, 4), (x - 7, 4)], 1.3)
        side(m, [(x - 7, -16), (x + 2.4 - 7, -16), (x + 2.4, -6), (x, -6)], 1.3)
    for poly in ([(56, -0.6), (59, -0.6), (52, -8), (49, -8)], [(49, 8), (52, 8), (59, 0.6), (56, 0.6)], [(55, -0.6), (59, -0.6), (59, 0.6), (55, 0.6)]):
        m.prism(poly, 'z', T0 - 0.05, T0 + 1.2, BLK)
    finish(m, tip)
concept('chevronblock', 'Chevron Block', 'rect', 'Raised chevrons march down both flanks toward the whip, with one big chevron on the rear deck.',
        ['Shows which way the whip points by feel', 'Five chevrons per side', 'Deck chevron is a thumb locator'], b10)

# 11 WAFFLE
def b11(m):
    tip = boxbody(m, c=2.5)
    for z in (-20, -13, -6, 1, 8):
        side(m, [(4, z - 0.7), (64, z - 0.7), (64, z + 0.7), (4, z + 0.7)], 1.1)
    for x in range(4, 66, 10):
        side(m, [(x - 0.7, -20.7), (x + 0.7, -20.7), (x + 0.7, 8.7), (x - 0.7, 8.7)], 1.1)
    for y in (-8, 0, 8):
        m.prism([(4, y - 0.7), (64, y - 0.7), (64, y + 0.7), (4, y + 0.7)], 'z', B0 - 1.1, B0 + 0.05, BLK)
    finish(m, tip)
concept('waffle', 'Waffle', 'rect', 'A raised isogrid on the flanks and belly, like a machined aerospace panel.',
        ['Grid ribs stiffen thin walls, so walls could drop to 1.6 mm', 'Pockets 10 x 7 mm', 'Flat-topped ribs print crisply'], b11)

# 12 HEXBAR (faceted)
def hexsec(s, zc=ZC, top=T0, bot=B0, w=18.0):
    h1 = zc + (top - zc) * s; h0 = zc + (bot - zc) * s
    return [(-w * 0.55 * s, h1), (w * 0.55 * s, h1), (w * s, zc + 1.5 * s), (w * 0.55 * s, h0), (-w * 0.55 * s, h0), (-w * s, zc + 1.5 * s)]
def b12(m):
    m.loft([(XA, hexsec(0.86)), (XA + 3, hexsec(1)), (70, hexsec(1)), (84, hexsec(0.42)), (88, hexsec(0.36))], BLK)
    for x in (44, 50, 56): m.loft([(x, hexsec(1.045)), (x + 1.6, hexsec(1.045))], BLK)
    finish(m, 88)
concept('hexbar', 'Hexbar', 'facet', 'Hexagonal bar stock with a long chamfered nose and three raised rings.',
        ['Flat sides stop it rolling', 'Facets hide layer lines', 'Rings mark where the cell ends'], b12)

# 13 LANCE (rounded)
def torp(W=17.0, T=12.9, B=-25.5, zc=ZC, xa=XA, xb=92.0, nose0=66.0, tail=0.06, tipr=0.24, nt=3.4, nb=2.2, tailr=0.82):
    def prof(x, u):
        et = ease(u, tail); k = 1 - (max(0.0, x - nose0) / (xb - nose0)) ** 2
        s = tipr + (1 - tipr) * math.sqrt(max(0.0, k)); r = (tailr + (1 - tailr) * et) * s
        return (W * r, zc + (T - zc) * r, zc + (B - zc) * r, nt, nb)
    return prof
def ringp(m, P, x0, x1, grow, N=64, mod=None, xa=XA, xb=92.0):
    secs = []
    for x in (x0, (x0 + x1) / 2, x1):
        u = (x - xa) / (xb - xa); w, t, b, nt, nb = P(x, u); zm = (t + b) / 2
        secs.append((x, sup(w * grow, zm + (t - zm) * grow, zm + (b - zm) * grow, nt, nb, N, mod=mod)))
    m.loft(secs, BLK)
def b13(m):
    P = torp()
    def mod(x, u, th, j):
        if math.sin(th) > 0.35: return 1.0
        f = max(0.0, min(1.0, (x - 2) / 8, (62 - x) / 8)); return 1 - 0.07 * f * max(0.0, math.cos(10 * th)) ** 8
    body(m, XA, 92, P, ns=44, N=120, mod=mod); ringp(m, P, 77, 80, 1.035)
    topfit(m, 12.9, keys=KEY); usb(m, XA + 1.3, 4.2); gizont(m, [91.4, 0, ZC], [1, 0, 0])
concept('lance', 'Lance', 'round', 'The torpedo you liked, refined: deep flutes along the belly and a raised collar before the nose.',
        ['Ten flutes, about 1 mm deep', 'Collar marks the start of the nose cone', 'Rounded option'], b13)

# 14 TORCH (rounded)
def b14(m):
    P = torp(nt=3.8)
    body(m, XA, 92, P, ns=40, N=64)
    ringp(m, P, 46, 64, 1.035, N=160, mod=lambda th, i: 1 + 0.035 * (i % 2))
    ringp(m, P, 44.6, 46, 1.05); ringp(m, P, 64, 65.4, 1.05)
    def cren(th):
        return [surf_t(P, XA + 0.6, th + d, g) for d, g in ((-0.22, 0.99), (0.22, 0.99), (0.22, 1.09), (-0.22, 1.09))]
    for k in range(8):
        th = math.radians(22.5 + 45 * k)
        if 60 < math.degrees(th) % 360 < 120: continue
        a = cren(th); b_ = [[p[0] + 4, p[1], p[2]] for p in a]
        m.loft([(None, a), (None, b_)], BLK)
    topfit(m, 12.9, keys=KEY); usb(m, XA + 1.3, 4.2); gizont(m, [91.4, 0, ZC], [1, 0, 0])
def surf_t(P, x, th, grow):
    u = (x - XA) / (92 - XA); w, t, b, nt, nb = P(x, u); zm, h = (t + b) / 2, (t - b) / 2
    c, s = math.cos(th), math.sin(th); n = nt if s >= 0 else nb
    return [x, grow * w * math.copysign(abs(c) ** (2 / n), c), zm + grow * h * math.copysign(abs(s) ** (2 / n), s)]
concept('torch', 'Torch', 'round', 'Flashlight language: a straight-knurled grip collar and a crenellated tail round the USB-C.',
        ['Knurl band sits behind the screen', 'Crenellations guard the USB-C plug', 'Rounded option'], b14)

# 15 MAKO (rounded)
def b15(m):
    P = torp(tipr=0.17, nose0=60)
    body(m, XA, 92, P, ns=44, N=64)
    for sd in (1, -1):
        for i, x in enumerate((46, 50, 54)):
            h = 9 - i * 1.2; y0 = sd * 16.0
            poly = [(x, -6 - h / 2), (x + 1.3, -6 - h / 2), (x + 2.6, -6 + h / 2), (x + 1.3, -6 + h / 2)]
            m.prism(poly, 'y', min(y0, y0 + sd * 1.5), max(y0, y0 + sd * 1.5), VOID)
    m.loft([(x, [(-1.4, 12.2), (1.4, 12.2), (0.5, 12.2 + h), (-0.5, 12.2 + h)]) for x, h in ((40, 0.3), (46, 6.5), (50, 7.5), (52, 0.3))], BLK)
    topfit(m, 12.9, keys=KEY); usb(m, XA + 1.3, 4.2); gizont(m, [91.4, 0, ZC], [1, 0, 0])
concept('mako', 'Mako', 'round', 'Shark-nosed, with three real gill vents each side and a small dorsal fin behind the screen.',
        ['Gills are through-vents, so they cost nothing to print', 'Fin is a thumb stop', 'Rounded option'], b15)

def pack(m):
    cols, pts, ant = [], [], []
    for col, p, a in m.f:
        cols.append(col); pts.append([round(c * 10) for q in p for c in q]); ant.append(1 if a else 0)
    body = [q for col, p, a in m.f if not a for q in p]
    size = [round(max(q[k] for q in body) - min(q[k] for q in body)) for k in range(3)]
    return {'c': cols, 'p': pts, 'a': ant, 'size': size}

out = [{k: v for k, v in c.items() if k != 'mesh'} | {'m': pack(c['mesh'])} for c in C]
json.dump({'pal': PAL, 'glow': sorted(GLOW), 'concepts': out}, open('c15.json', 'w'), separators=(',', ':'))
print(len(out), 'concepts', sum(len(c['m']['c']) for c in out), 'faces', round(len(open('c15.json').read()) / 1e6, 2), 'MB')
for c in out: print(c['name'], c['m']['size'], len(c['m']['c']))
