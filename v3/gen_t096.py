"""Heltec T096 V3 case, layout T3 Stack (one 21700 behind the board), RAK 1W V3 family.
Frame: x up (USB-C end of the PCB = x 0, USB-C points DOWN), y across, z+ = FRONT (screen side).
Board envelope x 0..55, y +-12.7, z 0..9.8 (PCB 3.4..5.0). Front shell = dish; back = flat plate (no clip on the T096).
python3 -I gen_t096.py > out_t096.json"""
import json
r = lambda v: round(v, 3)
W, BT, CLR = 2.5, 3.0, 0.5
# envelope
IX0, IX1 = -8.5, 73.5;   # +2.5 height at the USB-C end (21 Dec note)
IY = 13.7 + 1.25;   # case 2.5 mm wider (21 Dec); hold-down width unchanged
G = 3.0   # extra space between the hold-down and the cell (21 Dec): everything behind the hold-down moves back
IZB, IZF = -26.0 - G, 10.3
X0, X1, Y0, Y1, ZB, ZF = IX0-W, IX1+W, -IY-W, IY+W, IZB-BT, IZF+W
TP = 0.75  # side taper: halfway between straight and the 1.5 mm taper (21 Dec, Scotty)
CELL = dict(x0=0.5, x1=73.0, zc=-14.0 - G, d=23.0)
CS = [(-2.8, -9.4), (-2.8, 9.4)]   # case screws (back plate -> front)
HD = [(-2.8, -11.4), (-2.8, 10.4),   # -y USB-end screw moved 1 mm out (21 Dec)
      (57.5, -11.5), (57.5, 10.5)]   # antenna-end -y screw 1 mm out (21 Dec)
cmds = []
def c(cmd, **kw): cmds.append({"command": cmd, "params": kw})
def box(name, x0, y0, z0, x1, y1, z1, op, tg=None, body=None):
    kw = dict(corner=[r(x0), r(y0), r(z0)], length=f"{r(x1-x0)} mm", width=f"{r(y1-y0)} mm", height=f"{r(z1-z0)} mm", operation=op, name=name)
    if tg: kw["targets"] = tg
    if body: kw["body_name"] = body
    c("solid.box", **kw)
def cyl(name, base, h, d, op, tg=None, axis=None, body=None):
    kw = dict(diameter=d if isinstance(d, str) else f"{d} mm", height=f"{r(h)} mm", base=[r(v) for v in base], operation=op, name=name)
    if tg: kw["targets"] = tg
    if axis: kw["axis"] = axis
    if body: kw["body_name"] = body
    c("solid.cylinder", **kw)
for n, v in [("wall", "2.5 mm"), ("back_t", "3 mm"), ("r_corner", "4 mm"), ("r_front", "2.5 mm"), ("screw_pilot", "2.2 mm"),
             ("screw_clear", "2.8 mm"), ("head_d", "5.6 mm"), ("head_h", "1.7 mm"), ("head_sub", "1 mm"), ("sma_hole", "6.5 mm"),
             ("sma_af", "8.2 mm"), ("sma_hex_t", "2.2 mm"), ("ins_hole", "5.6 mm"), ("ins_l", "4 mm"), ("m4_clear", "4.3 mm"), ("key_slot", "0.6 mm"), ("hook_angle", "15 deg"), ("hook_flat", "2 mm")]:
    c("parameters.add", name=n, expression=v)
# ---------- FRONT shell (dish)
c("sketch.create", plane="XY", name="Front outline", offset=f"{r(IZB)} mm")
c("sketch.draw.dimensioned", command="sketch.rectangle.two_point", params={"p0": [r(X0), r(Y0)], "p1": [r(X1), r(Y1)]}, dimensions={"width": f"{r(X1-X0)} mm", "height": f"{r(Y1-Y0)} mm"}, locate=True)
c("sketch.finish")
c("solid.extrude", distance=f"{r(ZF-IZB)} mm", direction="positive", operation="new", body_name="Front", name="Front block")
if TP > 0:
    c("sketch.create", plane="YZ", name="Side taper", offset=f"{r(X0-1)} mm")
    c("sketch.line", points=[[r(Y1+0.01), 0.0], [r(Y1+0.01), r(IZB-0.01)], [r(Y1-TP), r(IZB-0.01)]], closed=True)
    c("sketch.line", points=[[r(Y0-0.01), 0.0], [r(Y0-0.01), r(IZB-0.01)], [r(Y0+TP), r(IZB-0.01)]], closed=True)
    c("sketch.finish")
    c("solid.extrude", distance=f"{r(X1-X0+2)} mm", direction="positive", operation="cut", name="Side taper")
zt = (0.0+ZF)/2; zs = IZB/2
edges = [[r(X0), r(Y0), r(zt)], [r(X0), r(Y1), r(zt)], [r(X1), r(Y0), r(zt)], [r(X1), r(Y1), r(zt)]]
if TP > 0:
    edges += [[r(X0), r(Y0+TP/2), r(zs)], [r(X0), r(Y1-TP/2), r(zs)], [r(X1), r(Y0+TP/2), r(zs)], [r(X1), r(Y1-TP/2), r(zs)]]
c("solid.fillet", edges=edges, radius="r_corner", name="Corner rounds")
c("solid.fillet", edges=[[r((X0+X1)/2), r(Y0), r(ZF)]], radius="r_front", name="Front edge round")
c("solid.shell", faces=[[r((X0+X1)/2), 0, r(IZB)]], thickness="wall", name="Front shell")
# screen window (1.5 mm bigger than the glass) + outer chamfer
box("Screen window", 10.6, -8.25, IZF-0.5, 36.6, 8.25, ZF+1, "cut", ["Front"])
c("solid.fillet", edges=[[10.6, 8.25, 11.55], [10.6, -8.25, 11.55], [36.6, -8.25, 11.55], [36.6, 8.25, 11.55]], radius="3 mm", body="Front", name="Window corner rounds (Scotty Fillet1)")
c("solid.chamfer", edges=[[23.6, 8.25, r(ZF)]], distance="1.2 mm", body="Front", name="Window chamfer")
# board seat pads (cover face rests on them), outside the window and keys
for (x, y) in [(14, -10.3), (14, 10.3), (46, -10.3), (46, 10.3)]:
    box("Board seat pad", x-1.5, y-1.5, 9.7,   # real screen face 9.7 (PCB back 3.4 + 6.3)
        x+1.5, y+1.5, IZF+0.02, "join", ["Front"])
# flexure keys (Scotty's sketch "New flextur cutouts", 21 Dec): slot midlines offset 0.3 each way.
# L-shaped key: pad x 0.9..6.3 / y 6.9..12.1 over the button, arm y 3.63..6.9 back to a root at x ~ -4.4
SW = 0.6
def slot(name, x0, y0, x1, y1):
    h = SW/2
    box(name, min(x0, x1)-h, min(y0, y1)-h, IZF-1, max(x0, x1)+h, max(y0, y1)+h, ZF+1, "cut", ["Front"])
for s in (-1, 1):
    k = "AB"[s > 0]
    slot(f"Key {k} slot arm top", -4.31, s*6.9, 0.9, s*6.9)
    slot(f"Key {k} slot pad inner", 0.9, s*6.9, 0.9, s*12.1)
    slot(f"Key {k} slot pad outer", 0.9, s*12.1, 6.3, s*12.1)
    slot(f"Key {k} slot pad end", 6.3, s*3.63, 6.3, s*12.1)
    slot(f"Key {k} slot arm bottom", -4.5, s*3.63, 6.3, s*3.63)
    box(f"Key {k} thinning pad", 0.9, min(s*6.9, s*12.1), IZF-0.01, 6.3, max(s*6.9, s*12.1), ZF-1.2, "cut", ["Front"])
    box(f"Key {k} thinning arm", -4.4, min(s*3.63, s*6.9), IZF-0.01, 6.3, max(s*3.63, s*6.9), ZF-1.2, "cut", ["Front"])
    cyl(f"Key nub {s}", [3.2, s*9.8, 10.0], ZF-1.2-10.0+0.02, 2.5, "join", ["Front"])
# board locating ribs (21 Dec note): 2.5 tall from the front inner face, beside the cover's long edges (cover y +-12.2)
for s in (-1, 1):
    for i, (xa, xb) in enumerate(((16.0, 24.0), (38.0, 44.0)), 1):
        box(f"Board locating rib {'AB'[s>0]}{i}", xa, min(s*12.85, s*(IY+0.02)), IZF-2.5, xb, max(s*12.85, s*(IY+0.02)), IZF+0.02, "join", ["Front"])
# USB-C: rounded (stadium) overmold pocket 13.5 x 7.5 from the outside, deep enough that the plug seats fully
# (the receptacle mouth is at x -0.8, 7.7 mm inside the bottom face; plug shell ~6.6 long)
c("sketch.create", plane="YZ", name="USB-C overmold pocket", offset=f"{r(X0-0.5)} mm")
c("sketch.slot.overall", p0=[-6.75, 6.25], p1=[6.75, 6.25], width=7.5)
c("sketch.finish")
c("solid.extrude", distance=f"{r(-1.3-(X0-0.5))} mm", direction="positive", operation="cut", name="USB-C overmold pocket")
# SMA: boss on the inner top wall, anti-rotation hex pocket, hole, outside nut recess
SZ = 3.2   # lowered (21 Dec): lowest the 10.4 hex boss allows over the cell's top end
SB = IZF - SZ   # half size: +Z face meets the front wall inner face (21 Dec)
SD = 5.0        # boss depth into the case
box("SMA boss", IX1-SD, -SB, SZ-SB, IX1+0.02, SB, IZF+0.02, "join", ["Front"])
c("sketch.create", plane="YZ", name="SMA hex", offset=f"{r(IX1-SD)} mm")
c("sketch.draw.dimensioned", command="sketch.polygon.circumscribed", params={"center": [0, SZ], "radius": 4.1, "sides": 6, "angle": 0}, dimensions={"radius": "sma_af/2"}, locate=True)
c("sketch.finish")
c("solid.extrude", distance="sma_hex_t", direction="positive", operation="cut", name="SMA hex pocket")
cyl("SMA hole", [IX1-SD-1, 0, SZ], W+SD+3, "sma_hole", "cut", ["Front"], axis="X")
cyl("SMA nut recess", [X1-2.0, 0, SZ], 3.0, 12.0, "cut", ["Front"], axis="X")
# hold-down bosses (front inner wall down to the frame face z 0), pilots
def corner_boss(name, x, y, rr, z0, z1, to_end):
    sy = 1 if y > 0 else -1
    yw = sy*(IY+0.3)
    if to_end:   # corner: walls in x (bottom) and y (side)
        box(name+" A", IX0-0.3, min(y-sy*rr, yw), z0, x, max(y-sy*rr, yw), z1, "join", ["Front"])
        box(name+" B", IX0-0.3, min(y, yw), z0, x+rr, max(y, yw), z1, "join", ["Front"])
    else:        # side wall only: U shape
        box(name+" U", x-rr, min(y, yw), z0, x+rr, max(y, yw), z1, "join", ["Front"])
    cyl(name, [x, y, z0], z1-z0, 2*rr, "join", ["Front"])
for i, (x, y) in enumerate([p for p in HD if p[1] < 0], 1):
    corner_boss(f"Hold-down boss {i}", x, y, 2.5, 0.0, IZF+0.02, x < 0)
    c("solid.hole", position=[r(x), r(y), 0.0], diameter="screw_pilot", depth="9 mm", direction=[0, 0, 1], name=f"Hold-down pilot {i}")
# case screw bosses (back plate -> front, USB end), webs to the side walls, + top tongue slot
for i, (x, y) in enumerate(CS, 1):
    corner_boss(f"Case boss {i}", x, y, 3.0, IZB+2.0, IZB+9.0, True)
    c("solid.hole", position=[r(x), r(y), r(IZB+2.0)], diameter="screw_pilot", depth="7 mm", direction=[0, 0, 1], name=f"Case pilot {i}")
for i, (xa, xb) in enumerate(((8.0, 20.0), (36.0, 48.0)), 1):
    box(f"Hold-down tongue slot {i}", xa-0.3, IY-0.4, -2.3, xb+0.3, IY+1.5, 0.3, "cut", ["Front"])
# top-end retention: a ledge in each top corner (front shell) that the back plate's hook lies over, 6.5 mm overlap + 0.9 into the wall
for s_ in (-1, 1):
    box(f"Hook ledge {s_}", 67.0, min(s_*8.8, s_*(IY+0.3)), IZB, IX1+0.02, max(s_*8.8, s_*(IY+0.3)), -22.5 - G, "join", ["Front"])
    box(f"Hook slot {s_}", IX1-1.2, min(s_*10.8, s_*14.2), -22.5 - G, IX1+0.9, max(s_*10.8, s_*14.2), -17.6 - G, "cut", ["Front"])
# ---------- BACK plate
c("sketch.create", plane="XY", name="Back outline", offset=f"{r(ZB)} mm")
c("sketch.draw.dimensioned", command="sketch.rectangle.two_point", params={"p0": [r(X0), r(Y0+TP)], "p1": [r(X1), r(Y1-TP)]}, dimensions={"width": f"{r(X1-X0)} mm", "height": f"{r(Y1-Y0-2*TP)} mm"}, locate=True)
c("sketch.finish")
c("solid.extrude", distance="back_t", direction="positive", operation="new", body_name="Back", name="Back plate")
zb = ZB + 1.5
c("solid.fillet", edges=[[r(X0), r(Y0+TP), r(zb)], [r(X0), r(Y1-TP), r(zb)], [r(X1), r(Y0+TP), r(zb)], [r(X1), r(Y1-TP), r(zb)]], radius="r_corner", body="Back", name="Back corner rounds")
c("solid.fillet", edges=[[r((X0+X1)/2), r(Y0+TP), r(ZB)]], radius="1.5 mm", body="Back", name="Back edge round")
for s_ in (-1, 1):
    box(f"Hook riser {s_}", 61.6, min(s_*11.0, s_*14.0), IZB-0.02, 66.6, max(s_*11.0, s_*14.0), -17.8 - G, "join", ["Back"])
    # lip: 2 mm flat underside from the riser face, then rising at 15 deg to the tip (21 Dec)
    _p = [[66.58, 22.3 + G], [68.6, 22.3 + G], [74.2, 20.799 + G], [74.2, 17.8 + G], [66.58, 17.8 + G]]   # XZ plane: sketch y = -Z
    c("sketch.create", plane="XZ", name=f"Hook lip profile {s_}", offset=f"{11.0 if s_ > 0 else -14.0} mm")
    c("sketch.line", points=_p, closed=True)
    _sk = f"Hook lip profile {s_}"
    for _cid, _l in (("sketch.constraint.horizontal", "l1"), ("sketch.constraint.horizontal", "l4"), ("sketch.constraint.vertical", "l3"), ("sketch.constraint.vertical", "l5")):
        c(_cid, line=_l, sketch=_sk)
    for _e, _t, _v in ((["origin", "l1.start"], "horizontal", "66.58"), (["origin", "l1.start"], "vertical", f"{22.3 + G}"),
                       (["l1"], "distance", "hook_flat + 0.02 mm"), (["l1", "l2"], "angle", "hook_angle"),
                       (["origin", "l3.end"], "horizontal", "74.2"), (["origin", "l4.end"], "vertical", f"{17.8 + G}")):
        c("sketch.dimension", entities=_e, type=_t, value=_v, sketch=_sk)
    c("sketch.finish")
    c("solid.extrude", sketch=f"Hook lip profile {s_}", distance="3 mm", direction="positive", operation="join", targets=["Back"], name=f"Hook lip {s_}")
for i, (x, y) in enumerate(CS, 1):
    cyl(f"Back pad {i}", [x, y, IZB-0.02], 2.0, 5.2, "join", ["Back"])
    c("solid.hole", position=[r(x), r(y), r(ZB)], diameter="screw_clear", type="counterbore", cb_diameter="head_d", cb_depth="head_h + head_sub", direction=[0, 0, 1], depth=f"{r(BT+2.0)} mm", name=f"Case screw hole {i}")
# locating lip (21 Dec): 1.2 wide, 2 tall, 0.2 inside the front shell's inner wall, sides + USB end (top end: hooks locate)
box("Locating lip side +y", -6.8, 12.8, IZB-0.02, 63.1, 14.0, -24.0 - G, "join", ["Back"])
box("Locating lip side -y", -6.8, -14.0, IZB-0.02, 63.1, -12.8, -24.0 - G, "join", ["Back"])
c("sketch.create", plane="XY", name="Lip taper sketch", offset=f"{r(IZB-0.02)} mm")
c("sketch.line", points=[[40.0, 12.8], [63.1, 11.0], [63.1, 14.0], [40.0, 14.0]], closed=True)
c("sketch.line", points=[[40.0, -12.8], [63.1, -11.0], [63.1, -14.0], [40.0, -14.0]], closed=True)
c("sketch.finish")
c("solid.extrude", sketch="Lip taper sketch", distance="2.02 mm", direction="positive", operation="join", targets=["Back"], name="Lip taper")
box("Locating lip USB end", -8.3, -12.8, IZB-0.02, -7.1, 12.8, -24.0 - G, "join", ["Back"])
c("solid.chamfer", edges=[[20.0, 14.0, -24.0 - G], [20.0, -14.0, -24.0 - G], [-8.3, 0.0, -24.0 - G]], distance="0.6 mm", body="Back", name="Locating lip lead-in")
# cell cradles on the back plate
for i, x in enumerate((15.0, 58.0), 1):
    box(f"Cell cradle {i}", x-1.5, -6.5, IZB-0.02, x+1.5, 6.5, IZB+5.0, "join", ["Back"])
cyl("Cell cradle cut", [CELL["x0"]-1, 0, CELL["zc"]], CELL["x1"]-CELL["x0"]+2, CELL["d"]+0.4, "cut", ["Back"], axis="X")
# ---------- HOLD-DOWN (separate part): frame + 2 PCB-edge rails + 4 screw holes
box("Hold-down frame", -5.5, -13.0, -2.0, 60.0, 13.0, 0.0, "new", body="Hold-down")
for s in (-1, 1):
    box(f"Hold-down rail {s}", 1.0, min(s*11.3, s*12.7), -0.02, 52.0, max(s*11.3, s*12.7), 3.4, "join", ["Hold-down"])
for i, (x, y) in enumerate([p for p in HD if p[1] < 0], 1):
    c("solid.hole", position=[r(x), r(y), -2.0], diameter="screw_clear", depth="2 mm", direction=[0, 0, 1], name=f"Hold-down screw hole {i}")
box("Hold-down thick section (USB end, -y)", -5.5, -13.0, -4.0, 3.0, -8.6, -1.98, "join", ["Hold-down"])
cyl("Hold-down screw bulge", [-2.8, -11.4, -4.0], 4.0, 6.2, "join", ["Hold-down"])
box("Hold-down thick section (antenna end, -y)", 52.0, -13.0, -4.0, 60.0, -8.6, -1.98, "join", ["Hold-down"])
cyl("Hold-down screw bulge (antenna end)", [57.5, -11.5, -4.0], 4.0, 6.2, "join", ["Hold-down"])
c("solid.hole", position=[57.5, -11.5, -4.0], diameter="screw_clear", depth="4.1 mm", direction=[0, 0, 1], name="Hold-down screw hole 2 (through thick section)")
c("solid.hole", position=[-2.8, -11.4, -4.0], diameter="screw_clear", depth="4.1 mm", direction=[0, 0, 1], name="Hold-down screw hole 1 (through thick section)")
for i, (xa, xb) in enumerate(((8.0, 20.0), (36.0, 48.0)), 1):
    box(f"Hold-down tongue {i}", xa, 12.98, -2.0, xb, IY+1.2, 0.0, "join", ["Hold-down"])
# ---------- references: T096 envelope, PCB, cell
if not __import__("os").environ.get("NO_BOARD_REF"):
  box("REF T096 board", 0, -12.7, 3.4, 53, 12.7, 5.0, "new", body="REF PCB")
  box("REF T096 cover", 0.5, -12.2, 5.0, 52.5, 12.2, 9.8, "new", body="REF cover + OLED")
  box("REF T096 underside parts", 3, -10.5, 0.6, 50, 10.5, 3.4, "new", body="REF underside parts")
  box("REF USB-C", -0.8, -4.5, 4.3, 7.0, 4.5, 8.2, "new", body="REF USB-C")
cyl("REF cell", [CELL["x0"], 0, CELL["zc"]], CELL["x1"]-CELL["x0"], CELL["d"], "new", axis="X", body="REF 21700")

# ---------- outside features (RAK 1W V3 family): side grip grooves on the front band, back label recess
for sy_, nm in ((1, "pos"), (-1, "neg")):
    ya, yb = (Y1-0.8, Y1+1) if sy_ > 0 else (Y0-1, Y0+0.8)
    box(f"Grip groove {nm}", 4.0, ya, 1.0, 5.2, yb, 11.0, "cut", ["Front"])
    c("solid.pattern.rectangular", features=[f"Grip groove {nm}"], dir1=[1, 0, 0], count1=15, spacing1="4 mm", name=f"Grip grooves {nm}")
box("Back label recess", 20.0, -7.0, ZB-1, 50.0, 7.0, ZB+0.6, "cut", ["Back"])
# ---------- cell protection PCB (4 x 29, on the shrink, 45 deg toward the +y back corner), wire notch, lanyard
import math
u = (math.cos(math.radians(45)), -math.sin(math.radians(45))); v = (-u[1], u[0])
R0 = CELL["d"]/2; cyc, czc = 0.0, CELL["zc"]; T = 2.5; WD = 4.0
P = (cyc + R0*u[0], czc + R0*u[1])
pts = [(P[0]-WD/2*v[0], P[1]-WD/2*v[1]), (P[0]+WD/2*v[0], P[1]+WD/2*v[1]),
       (P[0]+WD/2*v[0]+T*u[0], P[1]+WD/2*v[1]+T*u[1]), (P[0]-WD/2*v[0]+T*u[0], P[1]-WD/2*v[1]+T*u[1])]
c("sketch.create", plane="YZ", name="REF protection PCB", offset=f"{r(CELL['x0'])} mm")
c("sketch.line", points=[[r(a), r(b)] for a, b in pts], closed=True)
c("sketch.finish")
c("solid.extrude", distance="60 mm", direction="positive", operation="new", body_name="REF protection PCB", name="REF protection PCB")
c("appearance.assign", bodies=["REF protection PCB"], color="#1f7a45")
box("Hold-down clearance: 2P battery connectors + wires", -5.6, -8.6, -2.1, 7.0, 9.5, 0.1, "cut", ["Hold-down"])
box("Hold-down clearance: UFLs + SMA pigtail", 46.0, -8.6, -2.1, 60.1, 10.5, 0.1, "cut", ["Hold-down"])
# lanyard tunnel round the top / +y side edge: solid block, bore along x from the top face, bore along y from the side face
box("Lanyard block", 64.0, 7.5, 1.0, IX1+0.02, IY+0.02, IZF+0.02, "join", ["Front"])
# lanyard channel (21 Dec, Scotty): Ø2 circle swept along a path parallel to the antenna (y 11.0),
# a R4 bend, then out through the +y side; R1.5 rounds on both exits
LY, LZ, LXB, LR = 10.85, 5.5, 68.5, 4.0   # 11.0 asked: R1.5 top-exit round then runs 0.05 into the R4 corner round, so 0.15 less
c("sketch.create", plane="XY", name="Lanyard path", offset=f"{LZ} mm")
c("sketch.line", points=[[r(X1+1.5), LY], [LXB, LY], [LXB, r(Y1+1.5)]], closed=False)
c("sketch.fillet", point="l1.end", radius=f"{LR} mm")
c("sketch.finish")
c("sketch.create", plane="YZ", name="Lanyard profile", offset=f"{r(X1+1.5)} mm")
c("sketch.draw.dimensioned", command="sketch.circle.center", params={"center": [LY, LZ], "radius": 1.0}, dimensions={"diameter": "2 mm"}, locate=True)
c("sketch.finish")
c("solid.sweep", sketch="Lanyard profile", path_sketch="Lanyard path", path=["l1", "a1", "l2"], operation="cut", targets=["Front"], name="Lanyard channel")
c("solid.fillet", edges=[[r(X1), LY+1.0, LZ], [LXB+1.0, r(Y1), LZ]], radius="1.5 mm", body="Front", name="Lanyard exit rounds")

# ---------- rounds + print chamfers (21 Dec; built live on Scotty's PC first)
F = lambda nm, e, rad, body, tc=True, **kw: c("solid.fillet", edges=e, radius=rad, body=body, name=nm, **({} if tc else {"tangent_chain": False}), **kw)
F("Hook ledge rounds", [[70.0, 8.8, -22.5 - G], [70.0, -8.8, -22.5 - G], [67.0, 11.5, -22.5 - G], [67.0, -11.5, -22.5 - G], [67.0, 8.8, -24.25 - G], [67.0, -8.8, -24.25 - G]], "1 mm", "Front")
F("Hook root rounds", [[63.1, 12.5, -24.0 - G], [63.1, -12.5, -24.0 - G]], "1.5 mm", "Back")
F("Hook back top round", [[61.6, 12.5, -17.8 - G], [61.6, -12.5, -17.8 - G]], "1 mm", "Back", False)
F("Hook outer top round", [[68.0, 14.0, -17.8 - G], [68.0, -14.0, -17.8 - G]], "1 mm", "Back", False)
F("Hold-down rail rounds (Scotty Fillet2)", [[26.5, 11.3, 0.0], [26.5, -11.3, 0.0]], "2 mm", "Hold-down", overflow="keep_edges", turn="auto")
# 45 deg print chamfer under the back-panel screw bosses (they overhang when the front prints screen-down)
ZU = IZB + 9.0      # underside of the back-screw bosses
for i, (cx, cy) in enumerate(CS, 1):
    sy = 1 if cy > 0 else -1; rr = 3.0; xw = IX0 - 0.3; yw = IY + 0.3
    yf = cy - sy*rr            # free edge along x (y = +-6.4)
    xf = cx + rr               # free edge along y (x = 0.2)
    # wedge A: under the free edge x = xf, slope 45 deg to the end wall, from y = cy to the side wall
    c("sketch.create", plane="XZ", name=f"Boss taper A {i}", offset=f"{r(min(cy, sy*yw))} mm")
    c("sketch.line", points=[[r(xf), r(-ZU)], [r(xw), r(-ZU)], [r(xw), r(-(ZU + (xf - xw)))]], closed=True)
    c("sketch.finish")
    c("solid.extrude", sketch=f"Boss taper A {i}", distance=f"{r(abs(yw - abs(cy)))} mm", direction="positive", operation="join", targets=["Front"], name=f"Boss print taper A {i}")
    # wedge B: under the free edge y = yf, slope 45 deg to the side wall, from the end wall to x = cx
    c("sketch.create", plane="YZ", name=f"Boss taper B {i}", offset=f"{r(xw)} mm")
    c("sketch.line", points=[[r(yf), r(ZU)], [r(sy*yw), r(ZU)], [r(sy*yw), r(ZU + abs(sy*yw - yf))]], closed=True)
    c("sketch.finish")
    c("solid.extrude", sketch=f"Boss taper B {i}", distance=f"{r(cx - xw)} mm", direction="positive", operation="join", targets=["Front"], name=f"Boss print taper B {i}")
    # cone under the rounded corner (45 deg)
    c("solid.cone", radius=f"{rr} mm", top_radius="0.001 mm", height=f"{rr} mm", base=[r(cx), r(cy), r(ZU - 0.01)], operation="join", targets=["Front"], name=f"Boss print taper cone {i}")
for b, col in [("Front", "#2f3338"), ("Back", "#1d2024"), ("Hold-down", "#9bc53d"), ("REF 21700", "#3b6fb6")] + ([] if __import__("os").environ.get("NO_BOARD_REF") else [("REF PCB", "#1f7a45"), ("REF cover + OLED", "#2b4a8a"), ("REF USB-C", "#ff9f1c"), ("REF underside parts", "#777777")]):
    c("appearance.assign", bodies=[b], color=col)
print(json.dumps({"commands": cmds}, indent=1))
import sys; print("outer H", r(X1-X0), "W", r(Y1-Y0), "T", r(ZF-ZB), file=sys.stderr)
