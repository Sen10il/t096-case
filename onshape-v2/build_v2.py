# T096 Case V2 (Brick): native, parametric Onshape feature tree. Resumable; stops on the first error.
# Frame: X long (0 = T096 PCB edge at the USB-C end), Y across, Z up (0 = T096 underside).
import sys, os
os.environ.setdefault('OSB_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v2os'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osb import *
import json
STOP = sys.argv[1] if len(sys.argv) > 1 else None
def stop(k):
    if STOP == k: print('stopping after', k); sys.exit(0)

V = [('wallSide', '4 mm', 'Side wall thickness (keep >= rEdge so the side screw heads land on the flat bottom)'),
     ('wallEnd', '3 mm', 'End wall thickness'), ('floor', '3 mm', 'Floor under the cells'), ('topSkin', '2 mm', 'Lid top over the T096 cover'),
     ('rEdge', '4 mm', 'Radius on the long and vertical edges'),
     ('cellD', '18.5 mm', '18650 diameter'), ('cellClr', '0.25 mm', 'Clearance round each cell'), ('cellL', '65.5 mm', '18650 length incl. solder tabs'),
     ('tabBay', '5 mm', 'Bay at each cell end for tabs and wires'), ('endBay', '6 mm', 'USB end bay: battery plug + wires'),
     ('brdH', '10.26 mm', 'T096 height, underside to top of cover = lid ceiling'),
     ('scrY', '21.4 mm', 'Side closure screws: distance from the centre line'), ('scrX1', '21 mm', 'Side closure screws: first X position'),
     ('scrX2', '43 mm', 'Side closure screws: second X position'), ('cbD', '3.4 mm', 'Screw head counterbore diameter'),
     ('cbDepth', '6 mm', 'Screw head counterbore depth from the bottom face (sets screw length)'), ('lipH', '1.5 mm', 'Lip tongue height'),
     ('springT', '1.3 mm', 'Leaf-spring strip thickness')]
for n, e, d in V: variable(n, e, d)
stop('vars')

YI = '(#scrY + 1.9 mm)'; HW = '(#scrY + 1.9 mm + #wallSide)'
XO0 = '(#endBay + #wallEnd)'; XI1 = '(2*#tabBay + #cellL - #endBay)'; XO1 = '(2*#tabBay + #cellL - #endBay + #wallEnd)'
ZT = '(#brdH + #topSkin)'; ZBIN = '(0.5 mm + #cellD + 2*#cellClr)'; ZB = '(0.5 mm + #cellD + 2*#cellClr + #floor)'
CYC = '(#cellD/2 + #cellClr + 0.2 mm)'; CZC = '(0.5 mm + #cellD/2 + #cellClr)'
yi, hw, xo0, xi1, xo1, zt, zbin, zb, cyc, czc = 23.1, 27.1, -9.0, 69.5, 72.5, 12.26, 19.5, 22.5, 9.7, 10.0

# ---- outer block + fillets ----
s = Sk('Right', 'Front'); s.rect(xo0, xo1, -hw, hw, XO0, XO1, HW, HW)
sketch('sk_outer', 'Sketch Outer footprint', 'Top', s)
extrude('ex_outer', 'Extrude Outer block', 'sk_outer', 'NEW', ZT, second=ZB)
stop('outer')
EXO = 'qCreatedBy(makeId("%s"), EntityType.EDGE)' % S['ex_outer']
fillet('fil_edges', 'Fillet Long + vertical edges', 'qUnion([qParallelEdges(%s, vector(1, 0, 0)), qParallelEdges(%s, vector(0, 0, 1))])' % (EXO, EXO), '#rEdge')
stop('fillet')
# ---- cavity ----
s = Sk('Right', 'Front'); s.rect(-6, xi1, -yi, yi, '#endBay', XI1, YI, YI)
sketch('sk_cav', 'Sketch Cavity', 'Top', s)
extrude('ex_cav', 'Extrude Cavity', 'sk_cav', 'REMOVE', '#brdH', second=ZBIN)
# ---- cell bed + pockets ----
plane('pl_cell', 'Plane Cell start', 'Right', '(#endBay - #tabBay)', True)
s = Sk('Front', 'Top'); s.rect(-yi, yi, -zbin, -czc, YI, YI, ZBIN, CZC)
sketch('sk_bed', 'Sketch Cell bed', 'pl_cell', s)
extrude('ex_bed', 'Extrude Cell bed', 'sk_bed', 'ADD', '#cellL')
s = Sk('Front', 'Top')
for sg in (-1, 1): s.circle(sg * cyc, -czc, 19.0, CYC, CZC, '(#cellD + 2*#cellClr)')
sketch('sk_pock', 'Sketch Cell pockets', 'pl_cell', s)
extrude('ex_pock', 'Extrude Cell pockets', 'sk_pock', 'REMOVE', '#cellL')
stop('cells')
# ---- closure bosses and screw holes (8 screws, driven from the bottom) ----
plane('pl_bot', 'Plane Case bottom', 'Top', ZB, True)
CX0 = '(#endBay - #tabBay/2)'; CX1 = '(1.5*#tabBay + #cellL - #endBay)'; CY = '(#scrY - 0.2 mm)'
def screws(sk, d_side, d_corner, e_side, e_corner):
    for x, ex in ((-3.5, CX0), (67.0, CX1)):
        for sg in (-1, 1): sk.circle(x, sg * 21.2, d_corner, ex, CY, e_corner)
    for x, ex in ((21.0, '#scrX1'), (43.0, '#scrX2')):
        for sg in (-1, 1): sk.circle(x, sg * 21.4, d_side, ex, '#scrY', e_side)
s = Sk('Right', 'Front'); screws(s, 4.2, 4.6, '4.2 mm', '4.6 mm')
sketch('sk_boss', 'Sketch Closure bosses', 'pl_bot', s)
extrude('ex_boss', 'Extrude Closure bosses', 'sk_boss', 'ADD', '(0.5 mm + #cellD + 2*#cellClr + #floor + 4 mm)')
for k, d, e, dep, nm in (('cb', 3.4, '#cbD', '#cbDepth', 'Screw head counterbores'),
                         ('cl', 1.9, '1.9 mm', '(0.5 mm + #cellD + 2*#cellClr + #floor - 1 mm)', 'Screw clearance holes'),
                         ('pi', 1.3, '1.3 mm', '(0.5 mm + #cellD + 2*#cellClr + #floor + 3.5 mm)', 'Screw pilot holes')):
    s = Sk('Right', 'Front'); screws(s, d, d, e, e)
    sketch('sk_' + k, 'Sketch ' + nm, 'pl_bot', s)
    extrude('ex_' + k, 'Extrude ' + nm, 'sk_' + k, 'REMOVE', dep)
stop('screws')
# ---- lid features: window, flexure key slots ----
plane('pl_ceil', 'Plane Lid ceiling (top of T096)', 'Top', '#brdH')
s = Sk('Right', 'Front'); s.rect(10.6, 36.6, -8.25, 8.25, '10.6 mm', '36.6 mm', '8.25 mm', '8.25 mm')
sketch('sk_win', 'Sketch Screen window', 'pl_ceil', s)
extrude('ex_win', 'Extrude Screen window', 'sk_win', 'REMOVE', '(#topSkin + 1 mm)', draft=('45 deg', False))
s = Sk('Right', 'Front')
for sg in (-1, 1):
    lo, hi = sorted((sg * 6.9, sg * 12.7)); e_lo, e_hi = ('6.9 mm', '12.7 mm') if sg > 0 else ('12.7 mm', '6.9 mm')
    s.rect(0.3, 0.9, lo, hi, '0.3 mm', '0.9 mm', e_lo, e_hi)
    t0, t1 = sorted((sg * 12.1, sg * 12.7)); f0, f1 = ('12.1 mm', '12.7 mm') if sg > 0 else ('12.7 mm', '12.1 mm')
    s.rect(0.9, 5.5, t0, t1, '0.9 mm', '5.5 mm', f0, f1)
    b0, b1 = sorted((sg * 6.9, sg * 7.5)); g0, g1 = ('6.9 mm', '7.5 mm') if sg > 0 else ('7.5 mm', '6.9 mm')
    s.rect(0.9, 5.5, b0, b1, '0.9 mm', '5.5 mm', g0, g1)
sketch('sk_keys', 'Sketch Flexure key slots', 'pl_ceil', s)
extrude('ex_keys', 'Extrude Flexure key slots', 'sk_keys', 'REMOVE', '(#topSkin + 1 mm)')
stop('lidtop')
# ---- clamp: key blocks + slots (USB end), boss pairs (far end) ----
s = Sk('Front', 'Top')
for sg in (-1, 1):
    a, b = sorted((sg * 9.1, sg * yi)); ea, eb = ('9.1 mm', YI) if sg > 0 else (YI, '9.1 mm')
    s.rect(a, b, 0.6, 10.26, ea, eb, '0.6 mm', '#brdH')
sketch('sk_kblk', 'Sketch Key blocks', 'Right', s)
extrude('ex_kblk', 'Extrude Key blocks', 'sk_kblk', 'ADD', '#endBay', opposite=True)
s = Sk('Front', 'Top')
for sg in (-1, 1):
    a, b = sorted((sg * 10.35, sg * 18.15)); ea, eb = ('10.35 mm', '18.15 mm') if sg > 0 else ('18.15 mm', '10.35 mm')
    s.rect(a, b, 1.65, 3.25, ea, eb, '1.65 mm', '3.25 mm')
sketch('sk_kslot', 'Sketch Key slots', 'Right', s)
extrude('ex_kslot', 'Extrude Key slots', 'sk_kslot', 'REMOVE', '4.15 mm', opposite=True)
s = Sk('Right', 'Front')
for sg in (-1, 1):
    for y in (11.0, 16.8): s.circle(55.6, sg * y, 4.8, '55.6 mm', '%s mm' % y, '4.8 mm')
    a, b = sorted((sg * 11.0, sg * 16.8)); ea, eb = ('11 mm', '16.8 mm') if sg > 0 else ('16.8 mm', '11 mm')
    s.rect(53.2, 58.0, a, b, '53.2 mm', '58 mm', ea, eb)
sketch('sk_rboss', 'Sketch Rail boss pairs', 'pl_ceil', s)
extrude('ex_rboss', 'Extrude Rail boss pairs', 'sk_rboss', 'ADD', '(#brdH - 3.1 mm)', opposite=True)
stop('clampblocks')
# ---- openings ----
s = Sk('Front', 'Top')
for sg in (-1, 1): s.circle(sg * 2.7, 4.2, 7.8, '2.7 mm', '4.2 mm', '7.8 mm')
s.rect(-2.7, 2.7, 0.3, 8.1, '2.7 mm', '2.7 mm', '0.3 mm', '8.1 mm')
sketch('sk_usb', 'Sketch USB-C opening', 'Right', s)
extrude('ex_usb', 'Extrude USB-C opening', 'sk_usb', 'REMOVE', '(#endBay + #wallEnd + 1 mm)', opposite=True)
s = Sk('Front', 'Top'); s.circle(0.0, -5.12, 6.6, None, '((0.5 mm + #cellD + 2*#cellClr + #floor - #brdH - #topSkin)/2)', '6.6 mm')
sketch('sk_sma', 'Sketch SMA bulkhead (whip on the centre of the end face)', 'Right', s)
extrude('ex_sma', 'Extrude SMA bulkhead', 'sk_sma', 'REMOVE', '(2*#tabBay + #cellL - #endBay + #wallEnd + 1 mm)')
stop('openings')
# ---- split + single-step lip ----
plane('pl_split', 'Plane Split', 'Top', '1 mm', True)
post('split', {'btType': 'BTMFeature-134', 'featureType': 'splitPart', 'name': 'Split Base / Lid', 'parameters': [
    enum('splitType', 'SplitType', 'PART'), ql('targets', [qs('qAllModifiableSolidBodiesNoMesh()')]), ql('tool', [q('pl_split')]), boo('keepTools', False)]})
s = Sk('Right', 'Front')
s.rect(-7.5, 71.0, -25.1, 25.1, '(#endBay + #wallEnd/2)', '(2*#tabBay + #cellL - #endBay + #wallEnd/2)', '(#scrY + 1.9 mm + #wallSide/2)', '(#scrY + 1.9 mm + #wallSide/2)')
s.rect(-6.0, xi1, -yi, yi, '#endBay', XI1, YI, YI)
sketch('sk_lip', 'Sketch Lip tongue', 'pl_split', s)
extrude('ex_lip', 'Extrude Lip tongue', 'sk_lip', 'NEW', '#lipH')
LID = 'qContainsPoint(qAllModifiableSolidBodiesNoMesh(), vector(60, 0, 11.76) * millimeter)'
BASE = 'qContainsPoint(qAllModifiableSolidBodiesNoMesh(), vector(30, 0, -21.5) * millimeter)'
LIPB = 'qCreatedBy(makeId("%s"), EntityType.BODY)' % S['ex_lip']
post('bool_reb', {'btType': 'BTMFeature-134', 'featureType': 'booleanBodies', 'name': 'Boolean Lid rebate (0.15 mm clearance)', 'parameters': [
    enum('operationType', 'BooleanOperationType', 'SUBTRACTION'), ql('tools', [qs(LIPB)]), ql('targets', [qs(LID)]),
    boo('offset', True), boo('offsetAll', True), qty('offsetDistance', '0.15 mm'), boo('keepTools', True)]})
post('bool_lip', {'btType': 'BTMFeature-134', 'featureType': 'booleanBodies', 'name': 'Boolean Lip onto base', 'parameters': [
    enum('operationType', 'BooleanOperationType', 'UNION'), ql('tools', [qs(BASE), qs(LIPB)]), boo('keepTools', False)]})
stop('lip')
# ---- leaf-spring rails (separate parts, shown fitted/flat) ----
plane('pl_rail', 'Plane Rail top (fitted)', 'Top', '3.1 mm')
s = Sk('Right', 'Front')
for sg in (-1, 1):
    a, b = sorted((sg * 10.5, sg * 18.0)); ea, eb = ('10.5 mm', '18 mm') if sg > 0 else ('18 mm', '10.5 mm')
    s.rect(-4.0, 53.0, a, b, '4 mm', '53 mm', ea, eb)
sketch('sk_rail', 'Sketch Leaf-spring strips', 'pl_rail', s)
extrude('ex_rail', 'Extrude Leaf-spring strips', 'sk_rail', 'NEW', '#springT', opposite=True)
s = Sk('Right', 'Front')
for sg in (-1, 1):
    a, b = sorted((sg * 10.5, sg * 19.2)); ea, eb = ('10.5 mm', '19.2 mm') if sg > 0 else ('19.2 mm', '10.5 mm')
    s.rect(53.0, 58.5, a, b, '53 mm', '58.5 mm', ea, eb)
sketch('sk_ear', 'Sketch Rail ears', 'pl_rail', s)
extrude('ex_ear', 'Extrude Rail ears', 'sk_ear', 'ADD', '2.4 mm', opposite=True, scope='qCreatedBy(makeId("%s"), EntityType.BODY)' % S['ex_rail'])
s = Sk('Right', 'Front')
for sg in (-1, 1):
    for y in (11.0, 16.8): s.circle(55.6, sg * y, 1.9, '55.6 mm', '%s mm' % y, '1.9 mm')
sketch('sk_rh', 'Sketch Rail screw holes', 'pl_rail', s)
extrude('ex_rh', 'Extrude Rail screw holes', 'sk_rh', 'REMOVE', '2.4 mm', opposite=True)
s = Sk('Right', 'Front')
for sg in (-1, 1):
    for y in (11.0, 16.8): s.circle(55.6, sg * y, 1.3, '55.6 mm', '%s mm' % y, '1.3 mm')
sketch('sk_rp', 'Sketch Rail boss pilots', 'pl_rail', s)
extrude('ex_rp', 'Extrude Rail boss pilots', 'sk_rp', 'REMOVE', '5 mm')
stop('rails')
# ---- reference models ----
SRC = json.load(open(os.path.join(os.environ['OSB_DIR'], 'sources.json')))
names = list(SRC)
derive('der_t096', 'Derived Heltec T096 model (reference)', SRC[names[0]])
derive('der_cell', 'Derived 18650 cell model (reference)', SRC[names[1]])
print('BUILD COMPLETE')
