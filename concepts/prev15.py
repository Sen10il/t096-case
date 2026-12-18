import json, math
from PIL import Image, ImageDraw
D = json.load(open('c15.json')); pal = D['pal']; glow = set(D['glow'])
def norm(v): l = math.sqrt(sum(c*c for c in v)); return [c/l for c in v]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def dot(a, b): return sum(x*y for x, y in zip(a, b))
L = norm([-0.3, -0.5, 1])
def view(V, up=(0, 0, 1)):
    V = norm(V); F = [-c for c in V]; R = norm(cross(F, up)); U = cross(R, F); return V, R, U
VIEWS = [view([-0.55, -0.75, 0.55]), view([0.6, 0.75, 0.5]), view([0, 0, 1], (0, 1, 0)), view([0, -1, 0]), view([-1, 0, 0])]
W, H = 300, 220
img = Image.new('RGB', (W * 5, H * 15), (24, 26, 24)); d = ImageDraw.Draw(img)
for ci, c in enumerate(D['concepts']):
    faces = [(col, [[p[i]/10, p[i+1]/10, p[i+2]/10] for i in range(0, len(p), 3)]) for col, p in zip(c['m']['c'], c['m']['p'])]
    for vi, (V, R, U) in enumerate(VIEWS):
        vis = []
        for col, pts in faces:
            n = [0.0, 0.0, 0.0]
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                n[0] += (a[1]-b[1])*(a[2]+b[2]); n[1] += (a[2]-b[2])*(a[0]+b[0]); n[2] += (a[0]-b[0])*(a[1]+b[1])
            if sum(c*c for c in n) < 1e-9: continue
            n = norm(n)
            if dot(n, V) <= 1e-4: continue
            k = 1 if col in glow else 0.3 + 0.7 * max(0, dot(n, L))
            rgb = tuple(min(255, int(int(pal[col][i:i+2], 16) * k + 8)) for i in (1, 3, 5))
            vis.append((dot([sum(p[j] for p in pts)/len(pts) for j in range(3)], V), pts, rgb))
        vis.sort(key=lambda t: t[0])
        sp = [(dot(p, R), -dot(p, U)) for _, pts, _ in vis for p in pts]
        xs, ys = [p[0] for p in sp], [p[1] for p in sp]
        s = min((W - 20) / (max(xs) - min(xs)), (H - 20) / (max(ys) - min(ys)))
        ox = vi * W + (W - s * (max(xs) - min(xs))) / 2 - s * min(xs); oy = ci * H + (H - s * (max(ys) - min(ys))) / 2 - s * min(ys)
        for _, pts, rgb in vis:
            d.polygon([(ox + s * dot(p, R), oy - s * dot(p, U)) for p in pts], fill=rgb)
    d.text((6, ci * H + 4), c['name'], fill=(255, 140, 40))
img.save('prev15.png'); print('ok')
