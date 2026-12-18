import json
C = json.load(open("layouts.json"))
S = 1.25                     # px per mm
col_w, y_front0 = 250, 70    # each concept column; front views start here
parts = []
def R(x, y, w, h, stroke, fill="none", op=1, dash=None, rx=0, sw=1.25):
    d = f" strokeDasharray='{dash}'" if dash else ""
    parts.append(f"<rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{rx:.1f}' fill='{fill}' fillOpacity='{op}' stroke='{stroke}' strokeWidth='{sw}'{d}/>")
def L(x1, y1, x2, y2, stroke, sw=2):
    parts.append(f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='{stroke}' strokeWidth='{sw}'/>")
def Ci(cx, cy, r, stroke, fill, op):
    parts.append(f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{r:.1f}' fill='{fill}' fillOpacity='{op}' stroke='{stroke}' strokeWidth='1.25'/>")
AX, C1, C2, C3, C4, C5 = "var(--cds-chart-axis)", "var(--cds-chart-categorical-1)", "var(--cds-chart-categorical-2)", "var(--cds-chart-categorical-3)", "var(--cds-chart-categorical-4)", "var(--cds-chart-categorical-5)"
maxH = max(v["size_HWT"][0] for v in C.values())
base_front = y_front0 + maxH*S + 40        # bottom line of front views (USB end)
texts = []
for i, (k, v) in enumerate(C.items()):
    o = v["outer"]; cx0 = 24 + i*col_w
    # front view: u = -y, v = x (up)
    Hmm = o[3]-o[0]; Wmm = o[4]-o[1]
    ux = lambda y: cx0 + (o[4]-y)*S           # -y to the right
    vy = lambda x: base_front - (x-o[0])*S
    R(ux(o[4]), vy(o[3]), Wmm*S, Hmm*S, AX, rx=4*S)
    for p in v["prim"]:
        b = p.get("bb"); n = p["n"]
        if p["t"] == "cyl" and p.get("axis") == "x" and "cell" in n:
            x0, y, h, d = p["c0"][0], p["c0"][1], p["h"], p["d"]
            behind = p["c0"][2] < -5
            R(ux(y+d/2), vy(x0+h), d*S, h*S, C1, fill=C1, op=0.14, dash="5 3" if behind else None, rx=d*S/2)
        elif p["t"] == "box" and n.startswith("T096 envelope"):
            R(ux(b[4]), vy(b[3]), (b[4]-b[1])*S, (b[3]-b[0])*S, C2)
        elif p["t"] == "box" and n.startswith("screen window"):
            R(ux(b[4]), vy(b[3]), (b[4]-b[1])*S, (b[3]-b[0])*S, C3, fill=C3, op=0.25)
        elif p["t"] == "box" and n.startswith("flexure key pad"):
            R(ux(b[4]), vy(b[3]), (b[4]-b[1])*S, (b[3]-b[0])*S, C4, fill=C4, op=0.35)
        elif p["t"] == "box" and n.startswith("hold-down frame"):
            R(ux(b[4]), vy(b[3]), (b[4]-b[1])*S, (b[3]-b[0])*S, C5, dash="3 3")
        elif p["t"] == "box" and n.startswith("USB-C opening"):
            R(ux(b[4]), vy(o[0])-1, (b[4]-b[1])*S, 3, AX, fill=AX, op=1)
        elif p["t"] == "cyl" and n.startswith("SMA nut"):
            y = p["c0"][1]; R(ux(y+5.5), vy(o[3])-3, 11*S, 3, AX, fill=AX)
            L(ux(y), vy(o[3])-3, ux(y), vy(o[3])-34, AX, 3)
    # side view, to the right of the front view: u = z (front to the left), v = x
    sx0 = ux(o[1]) + 14
    sz = lambda z: sx0 + (o[5]-z)*S
    T = o[5]-o[2]
    R(sz(o[5]), vy(o[3]), T*S, Hmm*S, AX, rx=2*S)
    for p in v["prim"]:
        n = p["n"]
        if p["t"] == "cyl" and "cell" in n:
            x0, z, h, d = p["c0"][0], p["c0"][2], p["h"], p["d"]
            R(sz(z+d/2), vy(x0+h), d*S, h*S, C1, fill=C1, op=0.14, rx=3)
        elif p["t"] == "box" and n.startswith("T096 envelope"):
            b = p["bb"]; R(sz(b[5]), vy(b[3]), (b[5]-b[2])*S, (b[3]-b[0])*S, C2)
        elif p["t"] == "box" and n.startswith("Kydex belt clip"):
            b = p["bb"]; R(sz(b[5]), vy(b[3]), (b[5]-b[2])*S, (b[3]-b[0])*S, AX, dash="4 3")
    h, w, t = v["size_HWT"]
    texts.append((k, cx0, k + " " + v["name"].split(":")[0], f"{h} x {w} x {t} mm"))
H_svg = base_front + 70
t = []
t.append("<text data-claude-text-id='title' x='24' y='30' fontSize='15' fontWeight='600' fill='var(--cds-text-primary)'>T1 Twin is the only layout the 39 mm clip fits</text>")
t.append("<text data-claude-text-id='subtitle' x='24' y='50' fontSize='11.5' fill='var(--cds-text-secondary)'>Front view (screen side) and side view of each layout, to one scale; USB-C at the bottom, whip on top</text>")
for (k, x, nm, sz) in texts:
    t.append(f"<text data-claude-text-id='{k.lower()}-name' x='{x}' y='{base_front+24:.0f}' fontSize='13' fontWeight='600' fill='var(--cds-text-primary)'>{nm}</text>")
    t.append(f"<text data-claude-text-id='{k.lower()}-size' x='{x}' y='{base_front+40:.0f}' fontSize='11.5' fill='var(--cds-text-secondary)'>{sz}</text>")
leg_y = base_front + 60
t.append(f"<text data-claude-text-id='legend' x='24' y='{leg_y:.0f}' fontSize='11.5' fill='var(--cds-text-secondary)'>Blue cell (dashed = behind the board) · board outline · window · keys · dashed hold-down · dashed clip in side view</text>")
code = ("export default () => <svg viewBox='0 0 760 %d' role='img' aria-label='T1 Twin is the only layout the 39 mm clip fits' fontSize='13'>" % H_svg
        + "<g data-claude-anchor='drawings'>" + "".join(parts) + "</g>" + "".join(t) + "</svg>;")
code = code.replace("<g data-claude-anchor='drawings'>", "<g data-claude-anchor='drawings'>")
open("doc_widget.js", "w").write(code)
print(len(code), H_svg)
