"""T096 V3 concepts (RAK 1W V3 family). Frame: x up (USB-C end of the T096 PCB = x 0, USB-C points DOWN),
y across, z+ = FRONT (screen faces the front). Board envelope z 0..9.8 (PCB 3.4..5.0, cover/screen top 9.8,
measured 7 Dec). One 21700 in 1 mm shrink = Ø23 x 72.5 (assumed). Writes layouts.json for the concept page."""
import json
W_, BK, CLR, HD = 2.5, 3.0, 0.5, 2.0           # wall, back plate, clearance, hold-down thickness
CELL_D, CELL_L = 23.0, 72.5
BRD = (0.0, -12.7, 0.0, 55.0, 12.7, 9.8)       # board envelope (55 incl. far-end IPEX)
def board_prims(dx=0.0, dy=0.0):
    p = []
    B = lambda n, b, c, op=1: p.append(dict(t="box", n=n, bb=[b[0]+dx, b[1]+dy, b[2], b[3]+dx, b[4]+dy, b[5]], c=c, op=op))
    B("T096 envelope (52 x 25.4 PCB, 9.8 tall)", BRD, "#8a8f98", 0.35)
    B("T096 PCB", (0, -12.7, 3.4, 53, 12.7, 5.0), "#1f7a45")
    B("OLED glass (visible through the window)", (12.1, -6.75, 9.3, 35.1, 6.75, 9.8), "#2b4a8a")
    B("USB-C", (-0.8, -4.5, 4.3, 7.0, 4.5, 8.2), "#ff9f1c")
    B("IPEX (LoRa) far end", (50, 6, 5.0, 53, 9, 6.5), "#c9c9c9")
    for s in (-1, 1):
        p.append(dict(t="cyl", n="button (under flexure key)", c0=[3.2+dx, s*9.8+dy, 9.3], h=0.5, d=3.0, c="#ff4d4d"))
    return p
def concept(cid, name, desc, cell_c0, cell_axis, extra_top=0.0, clip_ok=True):
    prim = board_prims()
    # cell
    if cell_axis == "x":
        cb = (cell_c0[0], cell_c0[1]-CELL_D/2, cell_c0[2]-CELL_D/2, cell_c0[0]+CELL_L, cell_c0[1]+CELL_D/2, cell_c0[2]+CELL_D/2)
    prim.append(dict(t="cyl", n="21700 cell (Ø23 x 72.5 with shrink)", c0=list(cell_c0), h=CELL_L, d=CELL_D, axis="x", c="#3b6fb6", op=0.8))
    # hold-down: separate part behind the PCB, 2 edge rails + far-end bridge, 4 screws (>= 3 asked)
    hz = (-HD, 0.0)
    for s in (-1, 1):
        prim.append(dict(t="box", n="hold-down rail (presses the PCB edge strip)", bb=[1.0, s*12.7-(1.4 if s > 0 else 0), hz[0], 52.0, s*12.7+(0 if s > 0 else 1.4), 3.4], c="#9bc53d", op=0.85))
    prim.append(dict(t="box", n="hold-down frame (printed separately)", bb=[-5.5, -13.2, hz[0], 60.0, 13.2, hz[1]], c="#9bc53d", op=0.55))
    for (x, y) in [(-3.0, -8.0), (-3.0, 8.0), (57.5, -8.0), (57.5, 8.0)]:
        prim.append(dict(t="cyl", n="hold-down screw M2.5 x 10 (or M1.6 x 4)", c0=[x, y, hz[0]-0.01], h=10.0, d=2.5, c="#111111"))
    # envelope
    xs = [-5.5, max(BRD[3]+extra_top, 60.0), cb[0], cb[3]]; ys = [-13.2, 13.2, cb[1], cb[4]]
    zs_front = BRD[5] + CLR; zs_back = min(hz[0], cb[2]) - CLR
    inner = [min(xs)-CLR, min(ys)-CLR, zs_back, max(xs)+CLR, max(ys)+CLR, max(zs_front, cb[5]+CLR)]
    outer = [inner[0]-W_, inner[1]-W_, inner[2]-BK, inner[3]+W_, inner[4]+W_, inner[5]+W_]
    prim.append(dict(t="shell", n="case outline", bb=outer, c="#d9a441"))
    fz = outer[5]
    prim.append(dict(t="box", n="screen window (1.5 mm bigger than the glass, 45° chamfer)", bb=[10.6, -8.25, fz-W_-0.1, 36.6, 8.25, fz+0.1], c="#7fd4ff", op=0.5))
    for s in (-1, 1):   # flexure keys: pad + L-arm cut in the front wall
        prim.append(dict(t="box", n="flexure key pad (front wall, U-slot round it)", bb=[0.9, s*9.8-2.3, fz-1.2, 5.5, s*9.8+2.3, fz+0.6], c="#7c4dff"))
        prim.append(dict(t="box", n="flexure arm root", bb=[5.5, s*9.8-1.0, fz-1.2, 9.5, s*9.8+1.0, fz], c="#a38bff"))
    # SMA top, recessed: inner anti-rotation hex pocket + outer nut recess; antenna shown cut
    sy, sz = 0.0, (BRD[2]+BRD[5])/2
    prim.append(dict(t="box", n="SMA boss + 8.2 AF hex pocket (inside)", bb=[outer[3]-W_-3, sy-5.2, sz-5.2, outer[3]-W_, sy+5.2, sz+5.2], c="#a0a0a0", op=0.8))
    prim.append(dict(t="cyl", n="SMA nut recess Ø11 x 2 (outside, nut below the surface)", c0=[outer[3]-2.0, sy, sz], h=2.0, d=11.0, axis="x", c="#ffcc66"))
    prim.append(dict(t="cyl", n="Gizont whip (in line, shown cut)", c0=[outer[3], sy, sz], h=40, d=9.5, axis="x", c="#202020", op=0.6))
    # USB-C opening, lanyard, back clip
    prim.append(dict(t="box", n="USB-C opening (bottom)", bb=[outer[0], -5.0, 3.8, inner[0], 5.0, 8.7], c="#ff9f1c"))
    prim.append(dict(t="cyl", n="lanyard bore Ø2.5 (corner pillar)", c0=[inner[0]+3, inner[4]-3, outer[2]], h=outer[5]-outer[2], d=5.5, c="#00a6a6", op=0.8))
    yc = (outer[1]+outer[4])/2
    prim.append(dict(t="box", n="Kydex belt clip 39.0 x 73.4 x 9.0" + ("" if clip_ok else " (WIDER than the case)"), bb=[outer[3]-1-73.4, yc-19.5, outer[2]-10.5, outer[3]-1, yc+19.5, outer[2]-1.5], c="#2b2b2b", op=0.35))
    size = [round(outer[i+3]-outer[i], 1) for i in range(3)]
    return cid, dict(id=cid, name=name, desc=desc, size_HWT=size, outer=outer, inner=inner, prim=prim)
C = dict([
 concept("T1", "Twin: cell beside the board", "RAK 1W V3 sibling. The cell sits beside the T096; the SMA is above the board, so the whip is in line with the board. Thin over the board (step on the back), full depth only at the cell. The clip fits.",
         (4.0, -(13.2+2.0+CELL_D/2), 9.8+CLR-CELL_D/2), "x"),
 concept("T2", "Stick: cell above the board", "Slim walkie. Board at the bottom (USB-C down), cell above it, SMA on top in line. Narrowest, tallest. The 39 mm clip is wider than the case.",
         (60.0+4.0, 0.0, 9.8+CLR-CELL_D/2), "x", clip_ok=False),
 concept("T3", "Stack: cell behind the board", "Smallest footprint. The cell lies behind the hold-down. Thickest. The clip is wider than the case.",
         (-5.0, 0.0, -HD-CLR-CELL_D/2), "x", clip_ok=False),
])
json.dump(C, open("layouts.json", "w"))
for k, v in C.items(): print(k, v["name"], "H x W x T =", v["size_HWT"])
