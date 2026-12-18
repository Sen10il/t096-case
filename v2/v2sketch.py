# Layout + hold-down sketches for the T096 V2 studies, as SVG (mm coordinates). Colours via CSS classes.
import math, json

def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;')

class S:
    def __init__(self, x0, y0, w, h, title):
        self.o = []; self.vb = (x0, y0, w, h); self.title = title
    def add(self, s): self.o.append(s)
    def rect(self, x, y, w, h, cls, rx=0): self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" class="{cls}"/>')
    def circ(self, x, y, r, cls): self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" class="{cls}"/>')
    def line(self, x0, y0, x1, y1, cls='ln'): self.add(f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" class="{cls}"/>')
    def poly(self, pts, cls): self.add('<polygon points="' + ' '.join(f'{a:.2f},{b:.2f}' for a, b in pts) + f'" class="{cls}"/>')
    def pline(self, pts, cls): self.add('<polyline points="' + ' '.join(f'{a:.2f},{b:.2f}' for a, b in pts) + f'" class="{cls}"/>')
    def text(self, x, y, t, cls='tx', anchor='start'): self.add(f'<text x="{x:.2f}" y="{y:.2f}" class="{cls}" text-anchor="{anchor}">{esc(t)}</text>')
    def label(self, x, y, tx, ty, t, anchor='start'):
        self.line(x, y, tx, ty, 'ld'); self.circ(x, y, 0.45, 'dot'); self.text(tx + (0.8 if anchor == 'start' else -0.8), ty + 0.9, t, 'tx', anchor)
    def dim(self, x0, y0, x1, y1, t, off=0):
        self.line(x0, y0, x1, y1, 'dm'); self.add(f'<text x="{(x0 + x1) / 2:.2f}" y="{(y0 + y1) / 2 - 0.8 + off:.2f}" class="dt" text-anchor="middle">{esc(t)}</text>')
    def svg(self):
        x0, y0, w, h = self.vb
        return (f'<svg viewBox="{x0} {y0} {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(self.title)}">'
                '<defs><marker id="ar" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0,0 L6,3 L0,6 z" class="arh"/></marker></defs>'
                + ''.join(self.o) + '</svg>')

def callout(s, x, y, n, dx=0, dy=0):
    if dx or dy: s.line(x, y, x + dx, y + dy, 'ld')
    s.circ(x + dx, y + dy, 1.7, 'co'); s.text(x + dx, y + dy + 0.85, str(n), 'cn', 'middle')

def legend(s, x, y, items, title=None):
    if title: s.text(x, y, title, 'hd'); y += 5
    for i, t in enumerate(items):
        s.circ(x + 1.7, y + i * 5 - 0.85, 1.7, 'co'); s.text(x + 1.7, y + i * 5, str(i + 1), 'cn', 'middle'); s.text(x + 4.8, y + i * 5, t)

def layout(L, name):
    x0, x1, hw = L['x0'], L['x1'], L['hw']; Lx = x1 - x0
    legx = x1 + 30; W = legx + 78 - (x0 - 6)
    top_h = 2 * hw + 22
    s = S(x0 - 6, -hw - 14, W, top_h + 50 + 52 + 34, name)
    Y = lambda y: -y
    # ---------- TOP VIEW ----------
    s.text(x0 - 4, -hw - 8, 'TOP VIEW, lid on, looking down', 'hd')
    s.rect(x0, Y(hw), Lx, 2 * hw, 'case', 4)
    for cx, cy in L['cells']: s.rect(cx, Y(cy + 9.25), 65.5, 18.5, 'cell')
    s.rect(0, Y(12.7), 52, 25.4, 'board'); s.rect(11, Y(6.8), 26, 13.6, 'screen')
    for sd in (1, -1):
        s.rect(-0.5, -13.0 if sd > 0 else 10.6, 53.5, 2.4, 'clamp')
        s.rect(52.0, -13.0 if sd > 0 else 8.6, 6.6, 4.4, 'clamp')
        s.rect(0.8, -14.6 if sd > 0 else 13.0, 3.4, 1.6, 'clamp2')
        s.circ(55.3, Y(sd * 11), 1.9, 'boss'); s.circ(55.3, Y(sd * 11), 0.65, 'hole')
        s.add(f'<path d="M0.3,{Y(sd*6.9)} h0.6 v{-sd*5.2} h4.6 v{-sd*0.6} h-5.2 z" class="slot"/>')
        s.add(f'<path d="M0.3,{Y(sd*6.9)} h5.2 v{-sd*0.6} h-5.2 z" class="slot"/>')
    for x, y in L['bosses']: s.circ(x, Y(y), 2.3, 'boss'); s.circ(x, Y(y), 0.65, 'hole')
    s.rect(x0 - 0.4, Y(4.6), 2.9, 9.2, 'usb')
    s.rect(x1 - 0.3, Y(4), 3, 8, 'sma'); s.line(x1 + 2.7, 0, x1 + 24, 0, 'whip')
    s.pline([(49, Y(3.5)), (56, Y(1.5)), (x1 - 3, 0)], 'coax')
    callout(s, x0 + 1, 0, 1, -4, 8); callout(s, 3, Y(9.8), 2, -6, 6); callout(s, 24, 0, 3)
    callout(s, 30, Y(-11.8), 4, 0, -7); callout(s, 55.3, Y(-11), 5, 3, -7)
    callout(s, L['bosses'][0][0], Y(L['bosses'][0][1]), 6, -3, -6)
    cx, cy = L['cells'][-1]; callout(s, cx + 58, Y(cy - 6), 7)
    callout(s, 60, Y(-1.5), 8, 0, -9); callout(s, x1 + 12, 0, 9, 0, -5)
    s.dim(x0, Y(-hw) + 5.5, x1, Y(-hw) + 5.5, f'{Lx:.0f} mm long', 4.4)
    s.dim(x1 + 5, Y(hw), x1 + 5, Y(-hw), ''); s.text(x1 + 6, 4, f'{2*hw:.0f} mm', 'dt')
    legend(s, legx, -hw - 3, ['USB-C, in the end wall', 'Flexure keys over the 2 cover buttons', 'Screen window in the lid',
                              'Clamp rails under the board edges', 'Clamp screws into lid bosses (x2)', f'Case screws, 1.6 mm, from below (x{len(L["bosses"])})',
                              '18650 cells, under the board', 'Coax pigtail, board IPEX to SMA', 'SMA + Gizont whip, in line'], 'KEY')
    # ---------- SIDE SECTION ----------
    oz = top_h - hw + 30
    Z = lambda z: oz - z
    s.text(x0 - 4, Z(19), 'SIDE SECTION, through a clamp rail', 'hd')
    s.rect(x0, Z(12.3), Lx, 34.2, 'case', 3); s.rect(x0 + 2.4, Z(10.3), Lx - 4.8, 29.8, 'cav')
    s.line(x0, Z(-1), x1, Z(-1), 'split')
    for cx, cy in L['cells']: s.rect(cx, Z(-0.5), 65.5, 18.5, 'cell')
    s.rect(0.5, Z(10.26), 51, 5.26, 'cover'); s.rect(0, Z(5.0), 52, 1.6, 'board'); s.rect(5, Z(3.4), 25, 1.8, 'parts'); s.rect(0.5, Z(3.4), 5, 3.4, 'parts')
    s.rect(-0.5, Z(3.0), 59.1, 2.4, 'clamp')
    for xa in (8, 38): s.poly([(xa, Z(3.0)), (xa + 9, Z(3.4)), (xa + 9, Z(3.0) + 0.01)], 'clamp')
    s.rect(53.3, Z(10.3), 4, 7.3, 'boss')
    s.add(f'<line x1="55.3" y1="{Z(-4.5)}" x2="55.3" y2="{Z(-0.4)}" class="arrow" marker-end="url(#ar)"/>')
    s.rect(x0 - 0.4, Z(5.9), 2.8, 3.4, 'usb'); s.rect(x1 - 0.3, Z(-1.5), 3, 6.6, 'sma'); s.line(x1 + 2.7, Z(-4.8), x1 + 24, Z(-4.8), 'whip')
    callout(s, 22, Z(7.6), 1); callout(s, 13, Z(1.8), 2, 0, 8); callout(s, 55.3, Z(7), 3, 7, 3)
    callout(s, 55.3, Z(-4), 4, 7, -2); callout(s, x1 - 12, Z(-1), 5, 0, -5); callout(s, 30, Z(-10), 6)
    s.dim(x1 + 5, Z(12.3), x1 + 5, Z(-21.9), ''); s.text(x1 + 6, Z(-14), '34 mm', 'dt')
    legend(s, legx, Z(15), ['T096, screen up, cover against the lid ceiling', 'Clamp rail with 2 leaf springs under the PCB edge',
                            'Boss hangs from the lid ceiling (hard stop)', 'Clamp screw goes up into the boss', 'Split line: lid above, base below',
                            '18650 cells in printed cradles'])
    # ---------- END SECTION ----------
    oy = oz + 52
    s.text(x0 - 4, oy - 18, 'END SECTION, looking from the USB end', 'hd')
    E = lambda y, z: (x0 + hw + 2 + y, oy - z)
    a, b = E(-hw, 12.3); s.rect(a, b, 2 * hw, 34.2, 'case', 4)
    a, b = E(-hw + 2.2, 10.3); s.rect(a, b, 2 * hw - 4.4, 30.4, 'cav')
    a, b = E(-hw, -1); s.line(a, b, a + 2 * hw, b, 'split')
    done = set()
    for cx, cy in L['cells']:
        if cy in done: continue
        done.add(cy); c = E(cy, -9.75); s.circ(c[0], c[1], 9.25, 'cell')
    a, b = E(-12.5, 10.26); s.rect(a, b, 25, 5.26, 'cover'); a, b = E(-12.7, 5.0); s.rect(a, b, 25.4, 1.6, 'board')
    a, b = E(-10, 3.4); s.rect(a, b, 20, 1.8, 'parts')
    for sd in (1, -1):
        a, b = E(min(sd * 10.6, sd * 13.0), 3.4); s.rect(a, b, 2.4, 2.8, 'clamp')
        a, b = E(sd * 11.8, 0); s.add(f'<line x1="{a:.2f}" y1="{b + 3:.2f}" x2="{a:.2f}" y2="{b - 2.6:.2f}" class="arrow" marker-end="url(#ar)"/>')
    a, b = E(0, 11.3); callout(s, a, b, 1, hw + 6, -3)
    a, b = E(11.8, 1.5); callout(s, a, b, 2, hw - 7, 2)
    a, b = E(0, -9.75); callout(s, a, b, 3, hw + 6, 3)
    legend(s, legx, oy - 12, ['Cover pressed flat against the lid ceiling', 'Springs push up on the PCB edge strip only', '18650 cells in printed cradles, foam pad above'])
    return s.svg()

def clamp_sketch():
    s = S(-14, -40, 236, 138, 'Clamp rail hold-down mechanism')
    k = 1.25; X = lambda x: 4 + (x + 8) * k
    s.text(-12, -34, 'A  ONE CLAMP RAIL, free (two per case, mirror pair)', 'hd')
    Za = lambda z: -12 - z * k * 1.6
    s.rect(X(-0.5), Za(3.0), (59.1) * k, 2.4 * k * 1.6, 'clamp')
    for xa in (8, 38): s.poly([(X(xa), Za(3.0)), (X(xa + 9), Za(3.8)), (X(xa + 9), Za(4.4)), (X(xa + 1.5), Za(3.0))], 'clamp')
    s.rect(X(0.8), Za(2.5), 3.4 * k, 1.2 * k * 1.6, 'clamp2'); s.circ(X(55.3), Za(1.8), 1.2, 'hole')
    callout(s, X(2.5), Za(1.9), 1, -3, 8); callout(s, X(16.5), Za(4.0), 2, 0, -6); callout(s, X(46.5), Za(4.0), 2, 0, -6); callout(s, X(55.3), Za(1.8), 3, 4, 8)
    s.text(X(25), Za(-3.5), 'springs stand 0.8 mm proud of the rail', 'dt')
    s.text(-12, 6, 'B  CLAMPED IN THE LID (lid upside down on the bench)', 'hd')
    Yc = 66; kk = k * 1.6
    Y = lambda z: Yc - (10.3 - z) * kk
    R = lambda xa, xb, zlo, zhi, cls: s.rect(X(xa), Y(zlo), (xb - xa) * k, (zhi - zlo) * kk, cls)
    R(-8.5, 62, 10.3, 12.3, 'case'); R(-8.5, -6, -1, 10.3, 'case')
    R(0.5, 51.5, 5.0, 10.26, 'cover'); R(0, 52, 3.4, 5.0, 'board'); R(5, 30, 1.6, 3.4, 'parts')
    R(53.3, 57.3, 3.0, 10.3, 'boss')
    R(-0.5, 58.6, 0.6, 3.0, 'clamp')
    for xa in (8, 38): s.poly([(X(xa), Y(3.0)), (X(xa + 9), Y(3.4)), (X(xa + 9), Y(3.0))], 'clamp')
    s.add(f'<rect x="{X(0.2):.2f}" y="{Y(1.0):.2f}" width="{4.6*k:.2f}" height="{2.0*kk:.2f}" class="pocket"/>'); R(0.8, 4.2, 1.3, 2.5, 'clamp2')
    s.add(f'<line x1="{X(55.3):.2f}" y1="{Y(-5):.2f}" x2="{X(55.3):.2f}" y2="{Y(0.3):.2f}" class="arrow" marker-end="url(#ar)"/>')
    callout(s, X(25), Y(8), 4); callout(s, X(2.5), Y(1.9), 1, -3, -8); callout(s, X(12.5), Y(3.1), 5, 0, -9)
    callout(s, X(55.3), Y(7), 6, 6, 0); callout(s, X(55.3), Y(-3.5), 7, 6, 0); callout(s, X(30), Y(11.3), 8, 0, 6)
    legend(s, 122, -34, ['Key tab: hooks into a pocket in the lid side wall', 'Leaf springs, printed as part of the rail',
                        'Screw ear: one 1.6 mm screw per rail', 'T096, face down, cover on the lid ceiling',
                        'Springs squashed from 0.8 to 0.2 mm: about 0.6 mm preload', 'Lid boss: the ear bottoms out here (hard stop)',
                        'Screw driven up into the boss', 'Lid top skin, with the screen window'], 'KEY')
    s.text(122, 14, 'ASSEMBLY', 'hd')
    steps = ['Lid upside down. Drop the T096 in, screen down.', 'Hook each rail\'s key tab into its wall pocket.',
             'Swing the rail down. The springs touch the PCB edge.', 'Screw the ear up into the boss until it bottoms out.',
             'Repeat for the second rail. No play left.', 'Plug in the battery, fit the base, then the case screws.']
    for i, t in enumerate(steps):
        y = 21 + i * 5.4; s.text(122, y, f'{i+1}.', 'tx b'); s.text(127, y, t)
    s.text(122, 57, 'WHY IT HOLDS', 'hd')
    for i, t in enumerate(['Spring force is set by geometry, not screw torque.', 'PETG creep only bleeds a little preload; the', 'hard stop means the board can never rattle.',
                           'Springs press only on the PCB edge strip, clear', 'of the shield cans and plugs underneath.', 'Two screws out and the board lifts free.']):
        s.text(122, 64 + i * 5.2, t)
    return s.svg()

V = json.load(open('v2.json'))
import importlib.util, sys as _s
spec = importlib.util.spec_from_file_location('v2t096', 'v2t096.py'); mod = importlib.util.module_from_spec(spec)
_s.argv = ['x']; spec.loader.exec_module(mod)
out = {'brick': layout(mod.LA, 'V2-A Brick layout'), 'stick': layout(mod.LB, 'V2-B Stick layout'), 'clamp': clamp_sketch()}
json.dump(out, open('v2sk.json', 'w'))
html = '<style>body{background:#fff}svg{width:100%;height:auto;display:block;margin:0 0 20px}' \
       '.case{fill:#e7e8e4;stroke:#222;stroke-width:.35}.cav{fill:#fbfbf9;stroke:#999;stroke-width:.2}.cell{fill:#f3efe2;stroke:#8a7a4a;stroke-width:.3;stroke-dasharray:1 .6}' \
       '.board{fill:#2f6b3a;stroke:#174020;stroke-width:.25}.cover{fill:#cfd2cc;stroke:#555;stroke-width:.25}.parts{fill:#9aa;stroke:#555;stroke-width:.2}' \
       '.screen{fill:#39e6a0;stroke:#111;stroke-width:.3}.clamp,.clamp2{fill:#3b5f8a;stroke:#1c3150;stroke-width:.25}.clamp2{fill:#5f86b8}' \
       '.boss{fill:#bfc2bb;stroke:#333;stroke-width:.3}.hole{fill:#fff;stroke:#333;stroke-width:.2}.slot{fill:#111}.usb,.sma{fill:#666;stroke:#222;stroke-width:.2}' \
       '.pocket{fill:#fff;stroke:#333;stroke-width:.25}.whip{stroke:#111;stroke-width:1.6}.coax{fill:none;stroke:#c0392b;stroke-width:.4;stroke-dasharray:1.2 .8}' \
       '.split{stroke:#c0392b;stroke-width:.3;stroke-dasharray:2 1}.ln{stroke:#222;stroke-width:.3}.ld{stroke:#555;stroke-width:.18}.dot{fill:#555}' \
       '.dm{stroke:#555;stroke-width:.2}.arrow{stroke:#c0392b;stroke-width:.5}.arh{fill:#c0392b}.tx{font:2.4px sans-serif;fill:#222}.tx.b{font-weight:700}' \
       '.hd{font:bold 2.8px sans-serif;fill:#111;letter-spacing:.1px}.dt{font:2.3px monospace;fill:#444}.co{fill:#fff;stroke:#c0392b;stroke-width:.3}.cn{font:bold 2.1px sans-serif;fill:#c0392b}</style>' + ''.join(out.values())
open('v2sk_prev.html', 'w').write(html)
print({k: len(v) for k, v in out.items()})
