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

def sup(w, t, b, nt=2.0, nb=2.0, N=40, yc=0.0, mod=None):
    zm, h = (t + b) / 2, (t - b) / 2; out = []
    for i in range(N):
        th = 2 * math.pi * i / N; c, s = math.cos(th), math.sin(th); n = nt if s >= 0 else nb
        k = mod(th, i) if mod else 1.0
        out.append((yc + k * w * math.copysign(abs(c) ** (2 / n), c), zm + k * h * math.copysign(abs(s) ** (2 / n), s)))
    return out

def ease(u, a):   # 0 at the end, 1 after distance a (quarter-ellipse)
    if u >= a: return 1.0
    return math.sqrt(max(0.0, 1 - ((a - u) / a) ** 2))

def body(m, xa, xb, prof, col=BLK, ns=34, N=40, mod=None):
    secs = []
    for i in range(ns + 1):
        u = i / ns; x = xa + (xb - xa) * u
        w, t, b, nt, nb = prof(x, u)
        mf = (lambda th, j, x=x, u=u: mod(x, u, th, j)) if mod else None
        secs.append((x, sup(max(w, 0.6), t, b, nt, nb, N, mod=mf)))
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
    m.prism([(x0 - 1.5, -8.6), (x1 + 1.5, -8.6), (x1 + 1.5, 8.6), (x0 - 1.5, 8.6)], 'z', z - 0.01, z + 0.3, VOID)   # bezel
    m.prism([(x0, -6.8), (x1, -6.8), (x1, 6.8), (x0, 6.8)], 'z', z + 0.3, z + 0.9, SCR)                          # screen
    for sg in (-1, 1):
        m.prism([(2.0 + 1.7 * math.cos(a), sg * 9.8 + 1.7 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]], 'z', z - 0.01, (keyz or z) + 0.9, keys)

def usb(m, x, z=4.2):
    m.prism([(-4.6 + 1.7 * math.cos(a) if math.cos(a) < 0 else 4.6 + 1.7 * math.cos(a), z + 1.7 * math.sin(a)) for a in [math.pi/2 + i*math.pi/8 for i in range(17)]][:0] or
            [(-4.6, z - 1.7), (4.6, z - 1.7), (6.0, z - 0.6), (6.0, z + 0.6), (4.6, z + 1.7), (-4.6, z + 1.7), (-6.0, z + 0.6), (-6.0, z - 0.6)],
            'x', x - 0.3, x + 0.2, VOID)

