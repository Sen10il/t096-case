import json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2sketch import S, callout, legend
import v21sk

def leaf():
    s = S(-8, -8, 262, 124, 'Leaf-spring rail, free and fitted')
    s.text(-6, -2, 'A  THE LEAF SPRING: AS PRINTED, THEN FITTED (side elevation, normal way up)', 'hd')
    k = 2.0; X = lambda x: 8 + (x + 6) * k
    def frame(oy, camber, title, fitted):
        Z = lambda z: oy - z * k * 1.6
        s.text(X(-6), oy - (46 if fitted else 26), title, 'tx b')
        if fitted:
            s.rect(X(0), Z(5.0), 52 * k, 1.6 * k * 1.6, 'board'); s.rect(X(0.5), Z(10.26), 51 * k, 5.26 * k * 1.6, 'cover')
            s.rect(X(-6), Z(12.3), 66 * k, 2.0 * k * 1.6, 'case')
            s.rect(X(-6), Z(3.25), 6 * k, (3.25 - 1.65) * k * 1.6, 'pocket')
            s.rect(X(53.2), Z(10.3), 4.8 * k, (10.3 - 3.1) * k * 1.6, 'boss')
        bow = lambda x: camber * max(0.0, 1 - ((x - 26.5) / 26.5) ** 2) if 0 <= x <= 53 else 0.0
        xs = [-4] + [53 * i / 30 for i in range(31)]
        top = [(X(x), Z(3.1 + bow(x))) for x in xs]; bot = [(X(x), Z(1.8 + bow(x))) for x in xs[::-1]]
        s.poly(top + bot, 'clamp')
        s.poly([(X(23), Z(3.1 + bow(23))), (X(26.5), Z(3.4 + bow(26.5))), (X(30), Z(3.1 + bow(30)))], 'clamp')
        s.rect(X(53), Z(3.1), 5.5 * k, 2.4 * k * 1.6, 'clamp')
        if not fitted:
            s.line(X(0), Z(3.1), X(53), Z(3.1), 'dm'); s.line(X(26.5), Z(3.1), X(26.5), Z(4.6), 'dm')
            s.text(X(33), Z(6.2), '1.5 mm bow', 'dt'); s.text(X(26.5), Z(-1.4), '53 mm working span', 'dt', 'middle')
        else:
            for x in (55.0, 56.2): s.rect(X(x) - 0.6, Z(0.2), 1.2, 9, 'screw')
            s.add(f'<line x1="{X(26.5):.1f}" y1="{Z(-2.5):.1f}" x2="{X(26.5):.1f}" y2="{Z(3.0):.1f}" class="arrow" marker-end="url(#ar)"/>')
            s.text(X(28), Z(-2), 'about 3 N up into the PCB edge', 'dt')
    frame(28, 1.5, '1  As printed: one strip with a 1.5 mm bow, tongue at the left, ear at the right', False)
    frame(96, 0.0, '2  Fitted: tongue in the key slot, ear screwed to the bosses. The strip is flat, the bow is now spring force', True)
    legend(s, 160, 4, ['Strip: PETG, 7.5 wide x 1.3 thick', 'Only the domed pad touches the PCB, on its edge strip', 'Ear: rigid, 2 screws, seats on the bosses',
                       'Print on its side, so the bow is in the bed plane', 'and the layers run along the spring'], 'NOTES')
    return s.svg()

def midsection():
    s = S(-6, -6, 180, 86, 'Mid-span section')
    s.text(-4, 0, 'B  SECTION AT MID-SPAN (normal way up, looking from the USB end, one side)', 'hd')
    k = 3.4; Yc = 66
    def R(y0, y1, z0, z1, cls):
        a = 6 + y0 * k; b = 6 + y1 * k; s.rect(a, Yc - z1 * k, b - a, (z1 - z0) * k, cls)
    R(0, 24.6, 10.3, 12.3, 'case'); R(19.6, 24.6, -1.0, 10.3, 'case')
    R(0, 7.4, 10.26, 10.3, 'cav')
    R(0, 12.5, 5.0, 10.26, 'cover'); R(0, 6.8, 10.0, 10.26, 'screen'); R(0, 12.7, 3.4, 5.0, 'board'); R(0, 9.9, 1.6, 3.4, 'parts')
    R(10.5, 18.0, 1.8, 3.1, 'clamp'); R(10.8, 12.4, 3.1, 3.4, 'clamp')
    s.add(f'<line x1="{6+11.6*k:.1f}" y1="{Yc+1*k:.1f}" x2="{6+11.6*k:.1f}" y2="{Yc-1.9*k:.1f}" class="arrow" marker-end="url(#ar)"/>')
    callout(s, 6 + 11.6 * k, Yc - 3.25 * k, 1, 7, -12); callout(s, 6 + 14 * k, Yc - 2.45 * k, 2, 0, 12)
    callout(s, 6 + 10 * k, Yc - 10.28 * k, 3, 0, -9); callout(s, 6 + 3.5 * k, Yc - 10.3 * k, 4, 0, -9)
    callout(s, 6 + 5 * k, Yc - 2.5 * k, 5, 0, 12)
    legend(s, 98, 6, ['Domed pad on the PCB edge strip (y 10.8 to 12.4)', 'Strip runs outboard of the board: no load on the parts',
                      'The cover frame bears on the lid ceiling', 'Window 1.5 mm bigger than the glass: the lid never touches it',
                      'Shield cans and plugs stay clear underneath'], 'KEY')
    return s.svg().replace('>5</text>', '>5</text>')

def layout8():
    svg = v21sk.layout8()
    return svg.replace('BRICK V2.1', 'BRICK V2.2')

def sequence():
    s = S(-6, -6, 210, 80, 'Fitting a leaf-spring rail')
    s.text(-4, 0, 'C  FITTING A RAIL (side elevation, drawn the right way up; you do this with the lid upside down)', 'hd')
    k = 0.62
    for f in range(3):
        ox = f * 70; X = lambda x: ox + 6 + (x + 9) * k; base = 44; Zm = lambda z: base - z * 1.7
        s.rect(X(-9), Zm(12.3), 73 * k, 2.0 * 1.7, 'case'); s.rect(X(-9), Zm(12.3), 3 * k, 13.3 * 1.7, 'case')
        s.rect(X(-6), Zm(10.3), 6 * k, (10.3 - 3.25) * 1.7, 'case'); s.rect(X(-6), Zm(1.65), 6 * k, 1.05 * 1.7, 'case')
        s.rect(X(53.2), Zm(10.3), 4.8 * k, 7.2 * 1.7, 'boss')
        s.rect(X(0.5), Zm(10.26), 51 * k, 5.26 * 1.7, 'cover'); s.rect(X(0), Zm(5.0), 52 * k, 1.6 * 1.7, 'board')
        lift = {0: 5.0, 1: 2.65, 2: 0.0}[f]; cam = {0: 1.5, 1: 1.5, 2: 0.0}[f]
        def zc(x):   # strip bottom height: bow (toward the PCB = downward on this upside-down picture) + ear end drop
            b = cam * max(0.0, 1 - ((x - 26.5) / 26.5) ** 2) if 0 <= x <= 53 else 0.0
            return 1.8 + b - lift * max(0.0, x) / 58.5
        xs = [-4] + [53 * i / 20 for i in range(21)]
        s.poly([(X(x), Zm(zc(x) + 1.3)) for x in xs] + [(X(x), Zm(zc(x))) for x in xs[::-1]], 'clamp')
        s.rect(X(53), Zm(3.1 - lift), 5.5 * k, 2.4 * 1.7, 'clamp')
        if f == 0:
            s.add(f'<line x1="{X(10):.1f}" y1="{Zm(-3):.1f}" x2="{X(2):.1f}" y2="{Zm(-3):.1f}" class="arrow" marker-end="url(#ar)"/>')
            s.text(ox + 4, 66, '1  Slide the tongue into the slot', 'tx b')
        elif f == 1:
            s.add(f'<line x1="{X(56):.1f}" y1="{Zm(-6):.1f}" x2="{X(56):.1f}" y2="{Zm(0.5):.1f}" class="arrow" marker-end="url(#ar)"/>')
            s.text(ox + 4, 66, '2  Bow touches the PCB first; the ear', 'tx b'); s.text(ox + 7, 70.5, 'still sits short of the bosses', 'tx')
        else:
            for dxs in (-0.7, 0.7): s.rect(X(55.6) + dxs - 0.5, Zm(1.0), 1.0, 7.0, 'screw')
            s.text(ox + 4, 66, '3  Two screws pull the ear onto the', 'tx b'); s.text(ox + 7, 70.5, 'bosses: the strip goes flat (about 3 N)', 'tx')
    return s.svg()

def lip():
    s = S(-6, -6, 170, 60, 'Single-step lip')
    s.text(-4, 0, 'E  SINGLE-STEP LIP (section through a 5 mm side wall)', 'hd')
    k = 6.0; ox = 10; oz = 36
    P = lambda y, z: (ox + y * k, oz - z * k)
    base = [(0, -4), (0, 0), (2.5, 0), (2.5, 1.5), (5, 1.5), (5, -4)]
    lidp = [(0, 4.5), (0, 0.15), (2.5 - 0.15, 0.15), (2.5 - 0.15, 1.65), (5, 1.65), (5, 4.5)]
    s.poly([P(y, z) for y, z in base], 'basec'); s.poly([P(y, z) for y, z in lidp], 'lidc')
    s.text(P(0, 0)[0] - 2, P(0, 0)[1] + 1, 'outside', 'dt', 'end'); s.text(P(5, 0)[0] + 2, P(5, 0)[1] + 1, 'inside', 'dt')
    callout(s, *P(2.5, -2), 1); callout(s, *P(2.5, 3.2), 2); callout(s, *P(1.2, 0.07), 3, -6, -4); callout(s, *P(3.75, 1.57), 4, 6, -9)
    legend(s, 62, 8, ['Base wall', 'Lid wall', 'Outer seam: 2.5 mm flat land, the only visible line', 'Step: base tongue 2.5 wide x 1.5 tall, 0.15 mm clearance'], 'KEY')
    for i, t in enumerate(['One step locates the halves sideways and', 'stops light and dust. End walls (3 mm):', '1.5 mm land plus a 1.5 x 1.5 mm tongue.']):
        s.text(62, 34 + i * 4.6, t)
    return s.svg()

def spotface():
    s = S(-6, -6, 196, 78, 'Side screw heads versus the bottom edge radius')
    s.text(-4, 0, 'F  WHY THE SIDE SCREW HEADS MEET THE BOTTOM EDGE RADIUS (section across the case at a side screw)', 'hd')
    k = 5.0; ox = 4; oz = 58
    P = lambda y, z: (ox + (y - 14) * k, oz - (z + 21.9) * k)
    pts = [(14, -21.9), (20.6, -21.9)] + [(20.6 + 4 * math.sin(a), -21.9 + 4 - 4 * math.cos(a)) for a in [i * math.pi / 2 / 8 for i in range(1, 9)]] + [(24.6, -12), (19.6, -12), (19.6, -18.9), (14, -18.9)]
    s.poly([P(y, z) for y, z in pts], 'basec')
    a = P(22.1 - 0.95, -12); s.rect(a[0], a[1], 1.9 * k, 8.0 * k, 'cav')
    a = P(22.1 - 1.7, -21.9 + 1.5); s.rect(a[0], a[1], 3.4 * k, 1.5 * k + 6, 'hole')
    a = P(22.1 - 1.5, -21.9 + 0.2); s.rect(a[0], a[1], 3.0 * k, 1.0 * k, 'screw')
    s.line(*P(20.6, -23.5), *P(20.6, -20.5), 'dm'); s.text(*P(20.6, -24.6), 'flat ends here', 'dt', 'middle')
    callout(s, *P(22.1, -16), 1, 8, 0); callout(s, *P(22.1, -21.3), 2, 9, 3); callout(s, *P(23.9, -20.4), 3, 9, -4); callout(s, *P(17, -20.4), 4)
    legend(s, 74, 8, ['Side screw in the middle of the 5 mm wall, y = 22.1 mm', 'Screw head (about 3 mm) in a 3.4 mm counterbore',
                      'The 4 mm bottom edge radius starts at y = 20.6 mm', 'Base floor and cell pocket'], 'KEY')
    for i, t in enumerate(['The head sits mostly under the rounded edge, not', 'on the flat bottom. To seat it flat, each head needs',
                           'a small spot-face: a short flat pocket cut into the', 'radius. You would see 4 neat scallops along the',
                           'bottom edges (2 per side). Alternatives: the same', 'scallops on the top edge if driven from the top, or', 'a 3 mm radius, which still clips but less.']):
        s.text(74, 34 + i * 4.6, t)
    return s.svg()

out = {'leaf': leaf(), 'mid': midsection(), 'keysection': v21sk.keysection().replace('6.4 x 2.4 mm', '7.5 x 1.3 mm (the strip end)'),
       'sequence': sequence(), 'layout8': layout8(), 'lip': lip(), 'spotface': spotface()}
json.dump(out, open('v22sk.json', 'w'))
print({k: len(v) for k, v in out.items()})
