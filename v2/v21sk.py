import json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2sketch import S, callout, legend

# ---------- 1. roll stability (plan view of one rail) ----------
def stability():
    s = S(-12, -8, 262, 96, 'Roll stability of the clamp rail')
    k = 2.0; X = lambda x: 4 + (x + 6) * k; Y = lambda y: 10 + (19.6 - y) * k
    s.text(-10, -2, 'A  WHY THE V2 TAB WAS WEAK, AND THE V2.1 FIX (plan view, one rail)', 'hd')
    s.rect(X(-6), Y(19.6), (64.6 + 6) * k * 0 + (64.6) * k, 0.6, 'ln')
    s.add(f'<rect x="{X(-6):.1f}" y="{Y(19.6)-1.2:.1f}" width="{64.6*k:.1f}" height="1.2" class="case"/>')
    s.text(X(25), Y(19.6) - 2.2, 'lid side wall', 'dt', 'middle')
    s.poly([(X(-4), Y(17.0)), (X(0), Y(17.0)), (X(0), Y(19.2)), (X(58.5), Y(19.2)), (X(58.5), Y(10.6)), (X(-4), Y(10.6))], 'clamp')
    s.add(f'<rect x="{X(-6):.1f}" y="{Y(17.15):.1f}" width="{(6-0)*k:.1f}" height="{6.7*k:.1f}" class="keyzone"/>')
    for x in (17.6, 45.6):
        s.circ(X(x), Y(11.8), 1.3, 'force')
    s.line(X(-6), Y(11.8), X(62), Y(11.8), 'loadline')
    for cx, cy in ((55.6, 11.2), (55.6, 16.8)): s.circ(X(cx), Y(cy), 1.6, 'boss'); s.circ(X(cx), Y(cy), 0.65, 'hole')
    s.add(f'<rect x="{X(53.2):.1f}" y="{Y(16.8):.1f}" width="{4.8*k:.1f}" height="{5.6*k:.1f}" class="supzone"/>')
    callout(s, X(-2), Y(13.8), 1, -2, 13); callout(s, X(17.6), Y(11.8), 2, 0, 10); callout(s, X(30), Y(11.8), 3, 0, -9)
    callout(s, X(55.6), Y(14), 4, 8, 10); callout(s, X(30), Y(15.5), 5, 0, -14)
    legend(s, 148, 2, ['Key: tongue 6.4 mm wide in a slot closed on 4 sides', 'Spring contact points on the PCB edge strip',
                       'Load line, y = 11.8 mm', 'Two screws side by side, y = 11.2 and 16.8 mm', 'Plate 8.6 mm wide, bearing on the side wall'], 'KEY')
    for i, t in enumerate(['V2 had a 1.6 mm tab and one screw, both', 'outboard of the load line. The spring push', 'made a lever about the rail axis, so the',
                           'rail could roll and the springs go soft.', '',
                           'V2.1: the load line runs inside the key', 'width at one end and between the two', 'screws at the other. With no lever arm,',
                           'the rail cannot roll. The plate also', 'bears on the lid side wall along its length.']):
        s.text(148, 36 + i * 4.8, t, 'tx b' if i in (0, 5) else 'tx')
    return s.svg()

# ---------- 2. section through the key (YZ at x = -2), lid upside down ----------
def keysection():
    s = S(-6, -6, 150, 84, 'Section through the key slot')
    k = 3.0; Yc = 14
    P = lambda y, z: (8 + (y - 7) * k, Yc + (10.3 - z) * k * -1 + 31 * 0 + (z - 0) * 0)
    def R(y0, y1, z0, z1, cls):
        a = 8 + (y0 - 7) * k; b = 8 + (y1 - 7) * k; top = Yc + (z0 + 1.5) * k; bot = Yc + (z1 + 1.5) * k
        s.rect(a, top, b - a, bot - top, cls)
    s.text(-4, 0, 'B  SECTION THROUGH THE KEY (lid upside down, looking from the far end)', 'hd')
    R(19.6, 24.6, -1.0, 12.3, 'case'); R(7, 24.6, 10.3, 12.3, 'case')
    R(9.1, 19.6, 3.15, 10.3, 'case'); R(9.1, 19.6, -0.4, 0.45, 'case'); R(9.1, 10.45, 0.45, 3.15, 'case'); R(17.15, 19.6, 0.45, 3.15, 'case')
    R(10.6, 17.0, 0.6, 3.0, 'clamp')
    R(7, 9.0, 5.0, 10.26, 'cover'); R(7, 9.0, 3.4, 5.0, 'board')
    callout(s, 8 + (13.8 - 7) * k, Yc + (1.8 + 1.5) * k, 1, 0, 0)
    callout(s, 8 + (14 - 7) * k, Yc + (6.5 + 1.5) * k, 2, 0, 0)
    callout(s, 8 + (22 - 7) * k, Yc + (5 + 1.5) * k, 3, 0, 0)
    callout(s, 8 + (15 - 7) * k, Yc + (11.3 + 1.5) * k, 4, 0, 0)
    s.text(8 + (9.5 - 7) * k, Yc + (-2.6 + 1.5) * k, 'slot: 0.15 mm clearance all round the tongue', 'dt')
    legend(s, 72, 8, ['Rail tongue, 6.4 x 2.4 mm', 'Key block: slot roof takes the spring reaction', 'Lid side wall, 5 mm', 'Lid top skin (lid is upside down)'], 'KEY')
    for i, t in enumerate(['Section is at the USB end, x = -2 mm.', 'The tongue is boxed in on four faces,', 'so the rail can only slide in or out',
                           'along the case axis, and the far-end', 'screws stop that.']):
        s.text(72, 38 + i * 4.8, t)
    return s.svg()

# ---------- 3. assembly sequence, side elevation ----------
def sequence():
    s = S(-6, -6, 206, 76, 'Fitting a rail')
    s.text(-4, 0, 'C  FITTING A RAIL (lid upside down, side elevation)', 'hd')
    k = 0.62
    for f in range(3):
        ox = f * 68; X = lambda x: ox + 6 + (x + 6) * k; Z = lambda z: 46 - (10.3 - z) * k * 2.2 * -1 * -1
        base = 40
        Zm = lambda z: base - (z) * 1.6
        s.rect(X(-9), Zm(12.3), (64 + 9) * k, (12.3 - 10.3) * 1.6, 'case')
        s.rect(X(-9), Zm(12.3), 3 * k, (12.3 + 1) * 1.6, 'case')
        s.rect(X(-6), Zm(10.3), 6 * k, (10.3 - 3.15) * 1.6, 'case'); s.rect(X(-6), Zm(0.45), 6 * k, 0.85 * 1.6, 'case')
        s.rect(X(53.2), Zm(10.3), 4.8 * k, (10.3 - 3.0) * 1.6, 'boss')
        s.rect(X(0.5), Zm(10.26), 51 * k, 5.26 * 1.6, 'cover'); s.rect(X(0), Zm(5.0), 52 * k, 1.6 * 1.6, 'board')
        if f == 0:
            ang = -0.16; L = 62.5
            pts = [(-4, 0.6), (58.5, 0.6), (58.5, 3.0), (-4, 3.0)]
            rp = [(X(-1 + (x + 4) * math.cos(ang) - (z - 0.6) * math.sin(ang) * 0), Zm(0.6 + (x + 4) * math.sin(-ang) * 1.0 + (z - 0.6))) for x, z in pts]
            s.poly(rp, 'clamp'); s.add(f'<line x1="{X(8):.1f}" y1="{Zm(-1.5):.1f}" x2="{X(1):.1f}" y2="{Zm(-1.5):.1f}" class="arrow" marker-end="url(#ar)"/>')
            s.text(ox + 4, 60, '1  Tongue into the slot, rail tilted', 'tx b')
        elif f == 1:
            s.rect(X(-4), Zm(3.0), 62.5 * k, 2.4 * 1.6, 'clamp')
            for xa in (8, 36): s.poly([(X(xa), Zm(3.0)), (X(xa + 9.6), Zm(3.8)), (X(xa + 9.6), Zm(3.0))], 'clamp')
            s.add(f'<line x1="{X(56):.1f}" y1="{Zm(-6):.1f}" x2="{X(56):.1f}" y2="{Zm(0):.1f}" class="arrow" marker-end="url(#ar)"/>')
            s.text(ox + 4, 60, '2  Swing down: springs touch the PCB', 'tx b')
        else:
            s.rect(X(-4), Zm(3.0), 62.5 * k, 2.4 * 1.6, 'clamp')
            for xa in (8, 36): s.poly([(X(xa), Zm(3.0)), (X(xa + 9.6), Zm(3.4)), (X(xa + 9.6), Zm(3.0))], 'clamp')
            for dxs in (-0.7, 0.7): s.rect(X(55.6) + dxs - 0.5, Zm(5.5), 1.0, 7.0, 'screw')
            s.text(ox + 4, 60, '3  Two screws until the plate meets', 'tx b'); s.text(ox + 7, 64.5, 'the bosses: springs 0.8 to 0.2 mm', 'tx')
    return s.svg()

# ---------- 4. updated top layout with 8 closure screws ----------
def layout8():
    XI0, XI1, YI = -6.0, 70.5, 19.6; X0, X1, HW = -9.0, 73.5, 24.6
    s = S(X0 - 6, -HW - 14, (X1 - X0) + 120, 2 * HW + 26, 'Brick V2.1 layout')
    Y = lambda y: -y
    s.text(X0 - 4, -HW - 8, 'D  BRICK V2.1, TOP VIEW (lid off)', 'hd')
    s.rect(X0, Y(HW), X1 - X0, 2 * HW, 'case', 4); s.rect(XI0, Y(YI), XI1 - XI0, 2 * YI, 'cav')
    for cy in (9.9, -9.9): s.rect(-1, Y(cy + 9.25), 65.5, 18.5, 'cell')
    s.rect(0, Y(12.7), 52, 25.4, 'board')
    for sd in (1, -1):
        s.poly([(-4, Y(sd * 10.6)), (-4, Y(sd * 17.0)), (0, Y(sd * 17.0)), (0, Y(sd * 19.2)), (58.5, Y(sd * 19.2)), (58.5, Y(sd * 10.6))], 'clamp')
        s.rect(XI0, -19.6 if sd > 0 else 9.1, 6.0, 10.5, 'keyblk')
        for cy in (11.2, 16.8): s.circ(55.6, Y(sd * cy), 2.4, 'boss'); s.circ(55.6, Y(sd * cy), 0.65, 'hole')
    pos = [(-3.5, 17.0), (-3.5, -17.0), (67.5, 17.0), (67.5, -17.0), (21.0, 22.1), (43.0, 22.1), (21.0, -22.1), (43.0, -22.1)]
    for x, y in pos: s.circ(x, Y(y), 2.2, 'csb'); s.circ(x, Y(y), 0.65, 'hole')
    s.rect(X0 - 0.4, Y(4.6), 3.4, 9.2, 'usb'); s.rect(X1 - 0.4, Y(4), 3.4, 8, 'sma'); s.line(X1 + 3, 0, X1 + 16, 0, 'whip')
    callout(s, 21, Y(22.1), 1, 0, -6); callout(s, -3.5, Y(17), 2, -3, -7); callout(s, 30, Y(-14.9), 3, 0, 6); callout(s, -3, Y(-14.4), 4, -3, 8)
    callout(s, 55.6, Y(14), 5, 7, -4); callout(s, 60, Y(-YI - 2.5), 6, 0, 7); callout(s, X1 - 1.5, Y(-10), 7, 4, 5)
    s.dim(X0, Y(-HW) + 4.5, X1, Y(-HW) + 4.5, f'{X1 - X0:.1f} mm', 4.2)
    legend(s, X1 + 22, -HW - 2, ['Side closure screws in the 5 mm side walls (x4)', 'Corner closure screws in the end bays (x4)',
                               'Clamp rails (x2)', 'Key blocks with slots (x2)', 'Clamp screws, 2 per rail (x4)', 'Side walls 5 mm, end walls 3 mm',
                               'SMA + Gizont whip, in line'], 'KEY')
    s.text(X1 + 22, 14, f'Outside: {X1 - X0:.1f} x {2*HW:.1f} x 34.2 mm (whip excluded)', 'tx b')
    return s.svg()

# ---------- 5. two-step lip ----------
def lip():
    s = S(-6, -6, 170, 64, 'Two-step lip')
    s.text(-4, 0, 'E  TWO-STEP LIP (section through a 5 mm side wall)', 'hd')
    k = 6.0; ox = 10; oz = 38
    P = lambda y, z: (ox + y * k, oz - z * k)
    base = [(0, -4), (0, 0), (1.6, 0), (1.6, 1.2), (3.3, 1.2), (3.3, 2.4), (5, 2.4), (5, -4)]
    lidp = [(0, 5), (0, 0.0 + 0.15), (1.6 - 0.15, 0.15), (1.6 - 0.15, 1.35), (3.3 - 0.15, 1.35), (3.3 - 0.15, 2.55), (5, 2.55), (5, 5)]
    s.poly([P(y, z) for y, z in base], 'basec'); s.poly([P(y, z) for y, z in lidp], 'lidc')
    s.text(P(0, 0)[0] - 2, P(0, 0)[1] + 1, 'outside', 'dt', 'end'); s.text(P(5, 0)[0] + 2, P(5, 0)[1] + 1, 'inside', 'dt')
    callout(s, *P(2.5, -2), 1); callout(s, *P(2.5, 3.8), 2); callout(s, *P(0.8, 0.07), 3, -6, -4); callout(s, *P(2.4, 1.27), 4, 0, -10); callout(s, *P(4.1, 2.47), 5, 7, -8)
    legend(s, 62, 8, ['Base wall', 'Lid wall', 'Outer seam: 1.6 mm flat land, the only visible line', 'Step 1: +1.2 mm, locates the halves', 'Step 2: +2.4 mm, a second wall against light and dust'], 'KEY')
    for i, t in enumerate(['The steps stop the halves sliding in any', 'direction before the screws go in, and', 'give a labyrinth seal. 0.15 mm clearance',
                           'on every face. The end walls (3 mm) use', 'the same two steps at 1.0 mm each.']):
        s.text(62, 38 + i * 4.6, t)
    return s.svg()

out = {'stability': stability(), 'keysection': keysection(), 'sequence': sequence(), 'layout8': layout8(), 'lip': lip()}
json.dump(out, open('v21sk.json', 'w'))
print({k: len(v) for k, v in out.items()})
