# 15 sleek single-21700 T096 case concepts as lofted meshes (mm). X long axis (USB end at -X),
# Y across, Z up (0 = T096 underside). Output: compact JSON meshes with outward-wound faces.
import math, json

def sub(a, b): return [a[0]-b[0], a[1]-b[1], a[2]-b[2]]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def norm(v): l = math.sqrt(dot(v, v)) or 1; return [c/l for c in v]
def newell(P):
    n = [0.0, 0.0, 0.0]
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
    return n
def cen(pts): n = len(pts); return [sum(p[k] for p in pts)/n for k in range(3)]

PAL = ['#2b2e2b', '#1c1e1c', '#ff7a1a', '#b89a6a', '#5d6b3f', '#39e6a0', '#0b0c0b', '#8c918c', '#3a3d3a', '#c8452c']
BLK, DARK, ORG, TAN, OLV, SCR, VOID, STEEL, GRY, RED = range(10)
GLOW = {SCR, VOID}

class Mesh:
    def __init__(self): self.f = []; self.ant = False
    def face(self, pts, col, ref):
        n = newell(pts)
        if dot(n, n) < 1e-10: return
        if dot(n, sub(cen(pts), ref)) < 0: pts = pts[::-1]
        self.f.append((col, pts, self.ant))
    def loft(self, secs, col, caps=True):
        # secs: list of (x, [(y,z)...]) with equal point counts, or list of 3D point rings
        rings = [[[x, y, z] for y, z in poly] if not isinstance(poly[0], list) else poly for x, poly in secs]
        n = len(rings[0])
        for i in range(len(rings) - 1):
            a, b = rings[i], rings[i+1]; ref = cen(a + b)
            for j in range(n):
                k = (j + 1) % n
                self.face([a[j], a[k], b[k], b[j]], col, ref)
        if caps:
            for r, other in ((rings[0], rings[1]), (rings[-1], rings[-2])):
                c = cen(r); o = cen(other); ref = [2*c[0]-0.001*(o[0]-c[0])-c[0]+ (c[0]-o[0])*-1, c[1], c[2]]
                ref = sub(c, sub(c, o))  # point inside = towards the neighbour ring
                self.face(r, col, ref)
    def prism(self, poly, axis, t0, t1, col):
        m = {'x': lambda a, b, t: [t, a, b], 'y': lambda a, b, t: [a, t, b], 'z': lambda a, b, t: [a, b, t]}[axis]
        self.loft([(None, [m(a, b, t) for a, b in poly]) for t in (t0, t1)], col)
    def cyl(self, p0, d, L, r0, r1, col, n=18):
        d = norm(d); a = norm(cross(d, [0, 0, 1] if abs(d[2]) < 0.9 else [1, 0, 0])); b = cross(d, a)
        ring = lambda p, r: [[p[k] + r*(math.cos(2*math.pi*i/n)*a[k] + math.sin(2*math.pi*i/n)*b[k]) for k in range(3)] for i in range(n)]
        p1 = [p0[k] + d[k]*L for k in range(3)]
        self.loft([(None, ring(p0, r0)), (None, ring(p1, r1))], col)
        return p1

def sup(w, t, b, nt=2.0, nb=2.0, N=40, yc=0.0):
    zm, h = (t + b) / 2, (t - b) / 2; out = []
    for i in range(N):
        th = 2 * math.pi * i / N; c, s = math.cos(th), math.sin(th); n = nt if s >= 0 else nb
        out.append((yc + w * math.copysign(abs(c) ** (2 / n), c), zm + h * math.copysign(abs(s) ** (2 / n), s)))
    return out

def ease(u, a):   # 0 at the end, 1 after distance a (quarter-ellipse)
    if u >= a: return 1.0
    return math.sqrt(max(0.0, 1 - ((a - u) / a) ** 2))

def body(m, xa, xb, prof, col=BLK, ns=34, N=40):
    secs = []
    for i in range(ns + 1):
        u = i / ns; x = xa + (xb - xa) * u
        w, t, b, nt, nb = prof(x, u)
        secs.append((x, sup(max(w, 0.6), t, b, nt, nb, N)))
    m.loft(secs, col)

def band(m, xa, xb, x0, x1, prof, col, grow=1.06, N=40):
    secs = []
    for x in (x0, (x0 + x1) / 2, x1):
        u = (x - xa) / (xb - xa); w, t, b, nt, nb = prof(x, u); zm = (t + b) / 2
        secs.append((x, sup(w * grow, zm + (t - zm) * grow, zm + (b - zm) * grow, nt, nb, N)))
    m.loft(secs, col)

def gizont(m, base, d):
    """Gizont-style 20 cm SMA whip: 8 mm hex nut, 10 mm ferrule, 8 -> 5 mm whip, ~204 mm overall"""
    m.ant = True
    p = m.cyl(base, d, 4, 4.6, 4.6, STEEL, n=6)
    p = m.cyl(p, d, 14, 5.0, 4.6, DARK)
    p = m.cyl(p, d, 180, 4.0, 2.6, DARK)
    m.cyl(p, d, 6, 2.6, 1.2, DARK)
    m.ant = False

def topfit(m, z, x0=11.0, x1=37.0, keys=ORG, keyz=None):
    m.prism([(x0 - 1.5, -8.6), (x1 + 1.5, -8.6), (x1 + 1.5, 8.6), (x0 - 1.5, 8.6)], 'z', z - 0.01, z + 0.25, VOID)   # bezel
    m.prism([(x0, -6.8), (x1, -6.8), (x1, 6.8), (x0, 6.8)], 'z', z + 0.25, z + 0.35, SCR)                          # screen
    for sg in (-1, 1):
        m.prism([(2.0 + 1.7 * math.cos(a), sg * 9.8 + 1.7 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]], 'z', z - 0.01, (keyz or z) + 0.9, keys)

def usb(m, x, z=4.2):
    m.prism([(-4.6 + 1.7 * math.cos(a) if math.cos(a) < 0 else 4.6 + 1.7 * math.cos(a), z + 1.7 * math.sin(a)) for a in [math.pi/2 + i*math.pi/8 for i in range(17)]][:0] or
            [(-4.6, z - 1.7), (4.6, z - 1.7), (6.0, z - 0.6), (6.0, z + 0.6), (4.6, z + 1.7), (-4.6, z + 1.7), (-6.0, z + 0.6), (-6.0, z - 0.6)],
            'x', x - 0.3, x + 0.2, VOID)

XA, XB = -10.0, 78.0
C = []
def concept(key, name, line, notes, build):
    m = Mesh(); build(m); C.append({'key': key, 'name': name, 'line': line, 'notes': notes, 'mesh': m})

# 1 RIDGE
def p1(x, u): e = ease(u, .09) * ease(1 - u, .07); return (16 * (0.55 + 0.45 * e), 13 - 3 * (1 - ease(1 - u, .08)), -25 * (0.6 + 0.4 * e), 4.5, 1.7)
def b1(m): body(m, XA, XB, p1); topfit(m, 13); usb(m, XA + 1.2); m.cyl([66, 0, 12.8], [0, 0, 1], 3, 6, 6, ORG); gizont(m, [66, 0, 15.8], [0, 0, 1])
concept('ridge', 'Ridge', 'A soft-topped body with a sharp crease along the waist.',
        ['Crease at cell height catches light and hides print lines', 'Orange collar at the whip', 'Whip stands straight up from the rear crown'], b1)

# 2 DART
def p2(x, u): e = ease(u, .12); return (16 * (0.6 + 0.4 * e), 12.4 + 5.5 * max(0, (u - .55) / .45) ** 1.6, -25 * (0.7 + 0.3 * e), 5, 2.2)
def b2(m): body(m, XA, XB, p2); topfit(m, 12.4); usb(m, XA + 1.6); gizont(m, [XB - 0.5, 0, 8], [math.cos(.2), 0, math.sin(.2)]); m.cyl([XB - 3, 0, 8], [1, 0, 0], 3, 6.5, 6.5, ORG)
concept('dart', 'Dart', 'A wedge that rises toward the tail, with the whip swept back out of the end.',
        ['Low nose at the USB end, tall tail', 'Whip angled 11 degrees up out of the tail', 'Reads like a fast thing even standing still'], b2)

# 3 TORPEDO
def p3(x, u): e = ease(u, .14) * ease(1 - u, .14); return (17 * (0.25 + 0.75 * e), -6 + 19 * (0.3 + 0.7 * e), -6 - 19.5 * (0.3 + 0.7 * e), 2.6, 2.1)
def b3(m): body(m, XA - 6, XB + 6, p3, ns=40); topfit(m, 12.9); usb(m, XA - 5.4, -4); band(m, XA - 6, XB + 6, 4, 9, p3, OLV, 1.04); band(m, XA - 6, XB + 6, 60, 65, p3, OLV, 1.04); gizont(m, [XB + 5.5, 0, -6], [1, 0, 0])
concept('torpedo', 'Torpedo', 'A cigar-shaped body tapering at both ends, with the whip coming straight out of the nose.',
        ['Fits a bottle pocket or a chest pouch', 'Two OD green grip rings', 'Screen sits in a flat cut on the crown'], b3)

# 4 BLADE
def p4(x, u): e = ease(u, .06) * ease(1 - u, .06); return (15.2 * (0.7 + 0.3 * e), 12.6, -27.5 * (0.75 + 0.25 * e), 7, 1.45)
def b4(m): body(m, XA, XB, p4); topfit(m, 12.6, keys=TAN); usb(m, XA + 1); gizont(m, [68, 0, 12.6], [0, 0, 1]); m.cyl([68, 0, 12.4], [0, 0, 1], 2.4, 6.2, 6.2, TAN)
concept('blade', 'Blade', 'Narrow and tall, with a flat deck and a knife-edge keel under the cell.',
        ['Narrowest of the set at about 30 mm', 'Keel gives a natural grip line', 'Coyote tan keys and antenna collar'], b4)

# 5 SHARD (faceted)
def shard_sec(x, s):
    return [(-15.5 * s, 12.6), (15.5 * s, 12.6), (17 * s, 6), (16 * s, -10), (8 * s, -25.5 * (0.8 + 0.2 * s)), (-8 * s, -25.5 * (0.8 + 0.2 * s)), (-16 * s, -10), (-17 * s, 6)]
def b5(m):
    m.loft([(XA - 4, shard_sec(0, 0.55)), (XA + 4, shard_sec(0, 1)), (XB - 8, shard_sec(0, 1)), (XB + 2, shard_sec(0, 0.6))], BLK)
    topfit(m, 12.6); usb(m, XA - 3.2); m.prism([(56, -17.3), (60, -17.3), (60, 17.3), (56, 17.3)], 'z', -6, -4, ORG)
    gizont(m, [70, 0, 12.6], [math.cos(math.radians(55)), 0, math.sin(math.radians(55))])
concept('shard', 'Shard', 'A low-poly faceted body with angled end cuts.',
        ['Flat facets print cleanly and look sharp in black', 'Orange cross-stripe as a quick visual check', 'Whip leans back 35 degrees from vertical'], b5)

# 6 MONOLITH
def p6(x, u): e = ease(u, .07) * ease(1 - u, .07); return (16 * (0.6 + 0.4 * e), 13 - 4 * (1 - e), -25 + 6 * (1 - e), 7, 6)
def b6(m): body(m, XA, XB, p6); topfit(m, 13, keys=GRY); usb(m, XA + 0.6); gizont(m, [67, 0, 13], [0, 0, 1])
concept('monolith', 'Monolith', 'A big-radius rounded block. Everything flush, nothing to snag.',
        ['Calmest shape of the set', 'Grey keys flush with the deck', 'Easiest to print and post-process'], b6)

# 7 MANTIS (rising rear deck)
def p7(x, u): e = ease(u, .08) * ease(1 - u, .05); return (16 * (0.6 + 0.4 * e), 12.6 + 10 * max(0, (u - .6) / .4) ** 1.3, -25 * (0.7 + 0.3 * e), 4, 2.4)
def b7(m): body(m, XA, XB, p7); topfit(m, 12.6); usb(m, XA + 1.2); gizont(m, [70, 0, 21], [0, 0, 1]); m.cyl([70, 0, 20.6], [0, 0, 1], 1, 6.5, 6.5, ORG)
concept('mantis', 'Mantis', 'A low front deck for the screen and a raised rear hump for the whip.',
        ['Hump puts the whip base above your fingers', 'Screen stays low and shaded', 'Hump hides the coax pigtail'], b7)

# 8 POD
def p8(x, u): e = ease(u, .12) * ease(1 - u, .12); s = 1 + 0.12 * math.sin(math.pi * u); return (15.5 * s * (0.5 + 0.5 * e), 13 * (0.6 + 0.4 * e) + 0.6 * math.sin(math.pi * u), -25 * s * (0.6 + 0.4 * e), 3, 2.2)
def b8(m): body(m, XA - 2, XB + 2, p8); topfit(m, 13.5); usb(m, XA - 1.4, -2); gizont(m, [72, 0, 9], [math.sin(.5), 0, math.cos(.5)])
concept('pod', 'Pod', 'A bean shape that swells in the middle, like a smooth river stone.',
        ['Comfortable in the hand', 'No straight lines on the outside', 'Whip tilted 29 degrees back'], b8)

# 9 KEEL
def p9(x, u): e = ease(u, .08) * ease(1 - u, .1); return (16.5 * (0.6 + 0.4 * e), 12.8, -28 * (0.7 + 0.3 * e), 9, 1.15)
def b9(m): body(m, XA, XB, p9); topfit(m, 12.8, keys=OLV); usb(m, XA + 1.2); gizont(m, [XB - 1, 0, 6], [1, 0, 0]); m.cyl([XB - 4, 0, 6], [1, 0, 0], 3, 6.5, 6.5, OLV)
concept('keel', 'Keel', 'A flat deck on a V-hull, with the whip pointing straight back.',
        ['Sits upright on a flat surface by tipping onto the deck', 'V-hull cradles the cell', 'OD green accents'], b9)

# 10 SPINE
def p10(x, u): e = ease(u, .08) * ease(1 - u, .08); return (16 * (0.6 + 0.4 * e), 13 * (0.8 + 0.2 * e), -25 * (0.7 + 0.3 * e), 3.2, 2.4)
def b10(m):
    body(m, XA, XB, p10); topfit(m, 13); usb(m, XA + 1.2)
    secs = []
    for i in range(13):
        x = 40 + 30 * i / 12; h = 0.6 + 5.4 * (i / 12) ** 1.5
        secs.append((x, [(-2.4, 12.4), (2.4, 12.4), (0.9, 12.6 + h), (-0.9, 12.6 + h)]))
    m.loft(secs, BLK); gizont(m, [70, 0, 18.6], [0, 0, 1]); m.cyl([70, 0, 18.4], [0, 0, 1], 1, 4.8, 4.8, ORG)
concept('spine', 'Spine', 'A raised dorsal ridge runs back from the screen and becomes the whip mount.',
        ['Ridge doubles as a thumb rest', 'Strengthens the lid along its length', 'Whip rises from the end of the ridge'], b10)

# 11 CAPSULE
def p11(x, u):
    r = 16.0; xc0, xc1 = XA + r, XB - r
    k = 1.0 if xc0 <= x <= xc1 else math.sqrt(max(0.02, 1 - ((x - (xc0 if x < xc0 else xc1)) / r) ** 2))
    return (16 * k, 13 * (0.55 + 0.45 * k), -25 * (0.55 + 0.45 * k), 3, 2.4)
def b11(m): body(m, XA, XB, p11, ns=44); topfit(m, 13); usb(m, XA + 1.5, 0); band(m, XA, XB, XA + 2, XA + 7, p11, ORG, 1.05); band(m, XA, XB, XB - 7, XB - 2, p11, ORG, 1.05); gizont(m, [64, 0, 13], [0, 0, 1])
concept('capsule', 'Capsule', 'A pill shape in top view, with orange TPU end caps as bumpers.',
        ['Drop-friendly ends (print the caps in TPU)', 'Round ends in every view', 'Whip from the rear crown'], b11)

# 12 ARROW
def p12(x, u): e = ease(u, .07); tail = 1 if u < .7 else max(0.12, 1 - (u - .7) / .3 * 0.88); return (16 * e ** 0.5 * tail, 13 * (0.75 + 0.25 * tail), -25 * (0.6 + 0.4 * tail), 4, 2.2)
def b12(m): body(m, XA, XB + 12, p12, ns=44); topfit(m, 13); usb(m, XA + 1.5); gizont(m, [XB + 11, 0, -4], [1, 0, 0])
concept('arrow', 'Arrow', 'A chevron in top view that narrows to a point, with the whip leaving from the tip.',
        ['Points where the whip points', 'Tail tapers over the last 30 percent', 'Longest of the set, about 100 mm body'], b12)

# 13 WING (side fins with strap slots)
def p13(x, u): e = ease(u, .07) * ease(1 - u, .07); return (15.5 * (0.6 + 0.4 * e), 13 * (0.8 + 0.2 * e), -25 * (0.7 + 0.3 * e), 4, 2.3)
def b13(m):
    body(m, XA, XB, p13); topfit(m, 13); usb(m, XA + 1.2)
    for sg in (-1, 1):
        m.loft([(x, [(sg * 14, -12), (sg * (14 + 6.5 * f), -11.2), (sg * (14 + 6.5 * f), -9.6), (sg * 14, -8)]) for x, f in ((6, .15), (12, 1), (56, 1), (62, .15))], BLK)
        for x0 in (16, 30, 44):
            m.prism([(x0, sg * 16.5), (x0 + 8, sg * 16.5), (x0 + 8, sg * 19.2), (x0, sg * 19.2)], 'z', -11.3, -9.5, VOID)
    gizont(m, [67, 0, 13], [0, 0, 1]); m.cyl([67, 0, 12.8], [0, 0, 1], 1.5, 6, 6, ORG)
concept('wing', 'Wing', 'Thin side fins at cell height, with strap slots for a 25 mm webbing strap.',
        ['Straps flat to a pack shoulder strap or bike bar', 'Three slots per side', 'Fins taper into the body'], b13)

# 14 HALO
def p14(x, u):
    r = 14.0; xc0, xc1 = XA + r, XB - r
    k = 1.0 if xc0 <= x <= xc1 else math.sqrt(max(0.03, 1 - ((x - (xc0 if x < xc0 else xc1)) / r) ** 2))
    return (16 * k, 13 * (0.6 + 0.4 * k), -25 * (0.6 + 0.4 * k), 3.4, 2.4)
def b14(m): body(m, XA, XB, p14, ns=44); topfit(m, 13); usb(m, XA + 1.8, 0); band(m, XA, XB, 41, 58, p14, ORG, 1.07); gizont(m, [66, 0, 13], [0, 0, 1])
concept('halo', 'Halo', 'A smooth capsule with one wide hi-vis TPU grip band round its middle.',
        ['Band is a separate TPU print that slides on', 'Easy to find in a bag or the grass', 'Clean black ends'], b14)

# 15 STEALTH (faceted with chines)
def st_sec(s, k=1.0):
    return [(-12 * s, 12.8), (12 * s, 12.8), (18 * s, 2.5), (14 * s, -14), (6 * s, -25.5 * k), (-6 * s, -25.5 * k), (-14 * s, -14), (-18 * s, 2.5)]
def b15(m):
    m.loft([(XA - 2, st_sec(0.45, .7)), (XA + 6, st_sec(1)), (XB - 12, st_sec(1)), (XB + 6, st_sec(0.35, .65))], BLK)
    topfit(m, 12.8, keys=GRY); usb(m, XA - 1.6, 1)
    gizont(m, [66, 0, 12.8], [math.sin(math.radians(30)), 0, math.cos(math.radians(30))])
concept('stealth', 'Stealth', 'Angled panels with sharp chines at the board line, like a low-observable airframe.',
        ['Chine edges at the widest point', 'Every surface tilted, no flat sides', 'Whip raked back 30 degrees'], b15)

def pack(m):
    pts = []; cols = []
    ant = []
    for col, p, a in m.f:
        cols.append(col); pts.append([round(c * 10) for q in p for c in q]); ant.append(1 if a else 0)
    body = [q for col, p, a in m.f if not a for q in p]
    size = [round(max(q[k] for q in body) - min(q[k] for q in body)) for k in range(3)]
    return {'c': cols, 'p': pts, 'a': ant, 'size': size}

out = [{k: v for k, v in c.items() if k != 'mesh'} | {'m': pack(c['mesh'])} for c in C]
json.dump({'pal': PAL, 'glow': sorted(GLOW), 'concepts': out}, open('c15.json', 'w'), separators=(',', ':'))
print(len(out), 'concepts', sum(len(c['m']['c']) for c in out), 'faces', round(len(open('c15.json').read()) / 1e6, 2), 'MB')
