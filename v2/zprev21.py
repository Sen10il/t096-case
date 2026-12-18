# z-buffer preview (numpy) mirroring the page renderer, with crease/silhouette edge lines.
import json, math, sys
import numpy as np
from PIL import Image
D = json.load(open('v21.json')); PAL = D['pal']; GL = set(D['glow'])
RGB = [np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float) for h in PAL]
def norm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) or 1)
def cam(v, up=(0, 0, 1)):
    V = norm(v); F = -V; R = norm(np.cross(F, up)); U = np.cross(R, F); return V, R, U
VIEWS = [cam([-0.55, -0.75, 0.5]), cam([0.62, 0.72, 0.42]), cam([0, 0, 1], (0, 1, 0)), cam([0, -1, 0]), cam([-1, 0, 0])]
FL = norm([0.6, 0.5, 0.2])
TW, TH = 320, 210
only = [int(a) for a in sys.argv[1:]] or list(range(len(D['concepts'])))
sheet = Image.new('RGB', (TW * 5, TH * len(only)), (200, 203, 196))
for row, ci in enumerate(only):
    c = D['concepts'][ci]
    VIEWS = [cam(c['cam1']), cam(c['cam2']), cam([0, 0, 1], (0, 1, 0)), cam([0, -1, 0]), cam([-1, 0, 0])]
    def mk(M):
      out=[]
      for col, p, a in zip(M['c'], M['p'], M['a']):
        P = np.array(p, float).reshape(-1, 3) / 10
        n = np.zeros(3)
        for i in range(len(P)):
            A, B = P[i], P[(i + 1) % len(P)]
            n += [(A[1]-B[1])*(A[2]+B[2]), (A[2]-B[2])*(A[0]+B[0]), (A[0]-B[0])*(A[1]+B[1])]
        if np.linalg.norm(n) < 1e-9: continue
        out.append((col, P, norm(n), a))
      return out
    FM, FX = mk(c['m']), mk(c['x'])
    faces = []
    for col, p, a in []:
        P = np.array(p, float).reshape(-1, 3) / 10
        n = np.zeros(3)
        for i in range(len(P)):
            A, B = P[i], P[(i + 1) % len(P)]
            n += [(A[1]-B[1])*(A[2]+B[2]), (A[2]-B[2])*(A[0]+B[0]), (A[0]-B[0])*(A[1]+B[1])]
        if np.linalg.norm(n) < 1e-9: continue
        faces.append((col, P, norm(n), a))
    for vi, (V, R, U) in enumerate(VIEWS):
        faces = FX if vi == 1 else FM
        body = np.vstack([P for col, P, n, a in faces if not a])
        S = 2; w, h = TW * S, TH * S
        fitpts = body
        sx, sy = fitpts @ R, -(fitpts @ U)
        s = min(w * 0.8 / (sx.max() - sx.min()), h * 0.8 / (sy.max() - sy.min()))
        ox = (w - s * (sx.max() - sx.min())) / 2 - s * sx.min(); oy = (h - s * (sy.max() - sy.min())) / 2 - s * sy.min()
        zb = np.full((h, w), -1e9); idb = np.full((h, w), -1, int); img = np.zeros((h, w, 3))
        L = norm(V + np.array([-0.35, -0.45, 0.5])); Hh = norm(L + V)
        nrms = []
        for fi, (col, P, n, a) in enumerate(faces):
            nrms.append(n)
            if n @ V <= 1e-4: continue
            if col in GL: rgb = RGB[col]
            else:
                lit = 0.38 + 0.62 * max(0, n @ L) + 0.25 * max(0, n @ FL); sp = max(0, n @ Hh) ** 28 * 110
                rgb = np.minimum(255, RGB[col] * lit + sp + 10)
            X = ox + s * (P @ R); Y = oy - s * (P @ U); Z = P @ V
            for k in range(1, len(P) - 1):
                xs = np.array([X[0], X[k], X[k + 1]]); ys = np.array([Y[0], Y[k], Y[k + 1]]); zs = np.array([Z[0], Z[k], Z[k + 1]])
                x0, x1 = max(0, int(xs.min())), min(w - 1, int(xs.max()) + 1); y0, y1 = max(0, int(ys.min())), min(h - 1, int(ys.max()) + 1)
                if x0 > x1 or y0 > y1: continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
                if abs(d) < 1e-9: continue
                l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
                l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
                l2 = 1 - l0 - l1
                inside = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
                zz = l0 * zs[0] + l1 * zs[1] + l2 * zs[2]
                sub = zb[y0:y1 + 1, x0:x1 + 1]; upd = inside & (zz > sub)
                sub[upd] = zz[upd]; idb[y0:y1 + 1, x0:x1 + 1][upd] = fi; img[y0:y1 + 1, x0:x1 + 1][upd] = rgb
        nr = np.array(nrms)
        bg = (idb < 0)
        grad = np.linspace(228, 195, h)[:, None, None] * np.ones((1, w, 3))
        img[bg] = grad[bg]
        edge = np.zeros((h, w), bool)
        for dy, dx in ((0, 1), (1, 0)):
            a_ = idb[:h - dy, :w - dx]; b_ = idb[dy:, dx:]
            diff = a_ != b_
            sil = diff & ((a_ < 0) | (b_ < 0))
            both = diff & (a_ >= 0) & (b_ >= 0)
            nd = np.einsum('ij,ij->i', nr[np.clip(a_[both], 0, None)], nr[np.clip(b_[both], 0, None)])
            zd = np.abs(zb[:h - dy, :w - dx][both] - zb[dy:, dx:][both])
            cre = np.zeros_like(diff); cre[both] = (nd < 0.94) | (zd > 1.2)
            e = sil | cre
            edge[:h - dy, :w - dx] |= e
        img[edge] = img[edge] * 0.25 + np.array([8, 9, 8]) * 0.75
        tile = Image.fromarray(img.astype(np.uint8)).resize((TW, TH), Image.LANCZOS)
        sheet.paste(tile, (vi * TW, row * TH))
sheet.save('zprev.png'); print('ok')
