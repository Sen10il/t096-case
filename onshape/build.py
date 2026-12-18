# T096 case: native Onshape feature tree. Resumable (state.json); stops on the first error.
# Frame: X long axis (0 = T096 PCB edge at the USB-C end), Y across (0 = centreline), Z up (0 = T096 underside = cell tangent plane).
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from osb import *

STOP = sys.argv[1] if len(sys.argv) > 1 else None
def stop(k):
    if STOP == k: print('stopping after', k); sys.exit(0)

# ---------------- variables ----------------
V = [('wall', '2 mm', 'Wall thickness'),
     ('brdL', '52 mm', 'T096 length'), ('brdW', '25.4 mm', 'T096 width'), ('brdH', '10.26 mm', 'T096 height (underside to top of cover)'),
     ('pcbBot', '3.4 mm', 'PCB underside above the T096 underside'),
     ('cellD', '21.7 mm', '21700 diameter'), ('cellL', '70.5 mm', '21700 length incl. solder tabs'),
     ('cellClr', '0.5 mm', 'Clearance round each cell'), ('cellGap', '0.6 mm', 'Gap between the two cell pockets'),
     ('tabBay', '4 mm', 'Space at each cell end for tabs + right-angle wires'),
     ('endBay', '6 mm', 'USB end bay: battery plug + wires (5 mm) + 1 mm'),
     ('lidTop', '1.6 mm', 'Lid top skin over the T096 cover'),
     ('armT', '1.2 mm', 'Snap arm thickness'), ('armGap', '0.3 mm', 'Gap between board edge and snap arm'),
     ('lip', '1 mm', 'Locating lip height and thickness'), ('twR', '3.5 mm', 'Screw tower radius')]
for n, e, d in V: variable(n, e, d)
stop('vars')

RP = '(#cellD/2 + #cellClr)'; YC = '(#cellD/2 + #cellClr + #cellGap/2)'; ZC = '(#cellD/2)'
BW = '(#brdW/2 + #armGap + #armT + 0.2 mm)'; LIN = '(2*#tabBay + #cellL)'; ZB = '(#cellD + #cellClr + #wall)'
yc, zc, rP, bw = 11.65, 10.85, 11.35, 14.4

# ---------------- planes ----------------
plane('pl_usb', 'Plane USB end inner wall', 'Right', '#endBay', True)
stop('pl_usb')

# ---------------- outer + cavity (section on the USB end inner wall, extruded along X) ----------------
s = Sk('Front', 'Top')
for sg in (-1, 1): s.circle(sg * yc, -zc, 2 * (rP + 2), YC, ZC, '(#cellD + 2*#cellClr + 2*#wall)')
s.rect(-yc, yc, -zc, 1, YC, YC, ZC, '1 mm')                                                  # shoulders between the cells
s.rect(-(bw + 2), bw + 2, -1, 10.26 + 1.6, f'({BW[1:-1]} + #wall)', f'({BW[1:-1]} + #wall)', '1 mm', '(#brdH + #lidTop)')   # board zone
s.rect(yc - 6, yc + 6, -24.2, -zc, f'({YC[1:-1]} - 6 mm)', f'({YC[1:-1]} + 6 mm)', ZB, ZC)   # flat foot
s.rect(-yc - 6, -yc + 6, -24.2, -zc, f'({YC[1:-1]} + 6 mm)', f'({YC[1:-1]} - 6 mm)', ZB, ZC)
sketch('sk_outer', 'Sketch Outer section', 'pl_usb', s)
stop('sk_outer')
extrude('ex_outer', 'Extrude Outer body', 'sk_outer', 'NEW', f'({LIN[1:-1]} + #wall)', second='#wall')
stop('ex_outer')

s = Sk('Front', 'Top')
for sg in (-1, 1): s.circle(sg * yc, -zc, 2 * rP, YC, ZC, '(#cellD + 2*#cellClr)')
s.rect(-yc, yc, -zc, 1, YC, YC, ZC, '1 mm')
s.rect(-bw, bw, -1, 10.26, BW, BW, '1 mm', '#brdH')
sketch('sk_cav', 'Sketch Cavity section', 'pl_usb', s)
extrude('ex_cav', 'Extrude Cavity', 'sk_cav', 'REMOVE', LIN)
stop('cavity')

# ---------------- screw towers + holes ----------------
plane('pl_bot', 'Plane Case bottom', 'Top', ZB, True)
XU = '(#endBay + #wall + #twR - 0.6 mm)'; XF = f'({LIN[1:-1]} - #endBay + #wall + #twR - 0.6 mm)'
xu, xf = -10.9, 77.4
def tower_pts(sk, d, ed):
    for x, ex in ((xu, XU), (xf, XF)):
        for sg in (-1, 1): sk.circle(x, sg * yc, d, ex, YC, ed)
s = Sk('Right', 'Front'); tower_pts(s, 7.0, '2*#twR')
for sg in (-1, 1):
    v0, v1 = sorted((sg * (yc - 3.5), sg * (yc + 3.5)))
    e0, e1 = (f'({YC[1:-1]} - #twR)', f'({YC[1:-1]} + #twR)') if sg > 0 else (f'({YC[1:-1]} + #twR)', f'({YC[1:-1]} - #twR)')
    s.rect(xu, -7.5, v0, v1, XU, '(#endBay + #wall - 0.5 mm)', e0, e1)
    s.rect(74.0, xf, v0, v1, f'({LIN[1:-1]} - #endBay + #wall - 0.5 mm)', XF, e0, e1)
sketch('sk_tw', 'Sketch Screw towers', 'pl_bot', s)
extrude('ex_tw', 'Extrude Screw towers', 'sk_tw', 'ADD', '(#cellD/2 + #cellClr + #wall + 9 mm)')
for k, d, ed, dep, nm in (('cb', 4.4, '4.4 mm', '(#cellD/2 + #cellClr + #wall - 4 mm)', 'Counterbores M2'),
                          ('cl', 2.2, '2.2 mm', '(#cellD/2 + #cellClr + #wall + 0.5 mm)', 'Clearance M2'),
                          ('pi', 1.6, '1.6 mm', '(#cellD/2 + #cellClr + #wall + 8 mm)', 'Pilots M2 thread-forming')):
    s = Sk('Right', 'Front'); tower_pts(s, d, ed)
    sketch('sk_' + k, 'Sketch ' + nm, 'pl_bot', s)
    extrude('ex_' + k, 'Extrude ' + nm, 'sk_' + k, 'REMOVE', dep)
stop('towers')

# ---------------- board retention: snap arms, end stops, hooks ----------------
plane('pl_ceil', 'Plane Lid ceiling (top of T096)', 'Top', '#brdH')
s = Sk('Right', 'Front')
A0, A1 = '(#brdW/2 + #armGap)', '(#brdW/2 + #armGap + #armT)'
for x0, x1 in ((11.5, 16.5), (41.5, 46.5)):
    s.rect(x0, x1, 13.0, 14.2, f'{x0} mm', f'{x1} mm', A0, A1)
    s.rect(x0, x1, -14.2, -13.0, f'{x0} mm', f'{x1} mm', A1, A0)
s.rect(52.2, 53.6, 8.7, 11.7, '(#brdL + 0.2 mm)', '(#brdL + 1.6 mm)', '8.7 mm', '(#brdW/2 - 1 mm)')
s.rect(52.2, 53.6, -11.7, -8.7, '(#brdL + 0.2 mm)', '(#brdL + 1.6 mm)', '(#brdW/2 - 1 mm)', '8.7 mm')
sketch('sk_arms', 'Sketch Snap arms + end stops', 'pl_ceil', s)
extrude('ex_arms', 'Extrude Snap arms + end stops', 'sk_arms', 'ADD', '(#brdH - #pcbBot + 1.4 mm)', opposite=True)
plane('pl_hook', 'Plane Snap hooks', 'Right', '11.5 mm')
s = Sk('Front', 'Top')
for sg in (-1, 1):
    s.tri((sg * 11.9, 3.4), (sg * 13.0, 3.4), (sg * 13.0, 2.0), '#pcbBot', A0, '(#armGap + 0.8 mm)', '1.4 mm')
sketch('sk_hook', 'Sketch Snap hooks', 'pl_hook', s)
extrude('ex_hook', 'Extrude Snap hooks', 'sk_hook', 'ADD', '5 mm')
stop('arms')
plane('pl_hook2', 'Plane Snap hooks 2', 'Right', '41.5 mm')
s = Sk('Front', 'Top')
for sg in (-1, 1):
    s.tri((sg * 11.9, 3.4), (sg * 13.0, 3.4), (sg * 13.0, 2.0), '#pcbBot', A0, '(#armGap + 0.8 mm)', '1.4 mm')
sketch('sk_hook2', 'Sketch Snap hooks 2', 'pl_hook2', s)
extrude('ex_hook2', 'Extrude Snap hooks 2', 'sk_hook2', 'ADD', '5 mm')
stop('pattern')

# ---------------- lid openings ----------------
s = Sk('Right', 'Front'); s.rect(11.5, 35.7, -7.35, 7.35, '11.5 mm', '35.7 mm', '7.35 mm', '7.35 mm')
sketch('sk_win', 'Sketch Screen window', 'pl_ceil', s)
extrude('ex_win', 'Extrude Screen window', 'sk_win', 'REMOVE', '(#lidTop + 1 mm)', draft=('45 deg', False))
stop('window')
s = Sk('Right', 'Front')
for sg in (-1, 1):
    lo, hi = sorted((sg * 6.9, sg * 12.7)); e_lo, e_hi = ('6.9 mm', '12.7 mm') if sg > 0 else ('12.7 mm', '6.9 mm')
    s.rect(0.3, 0.9, lo, hi, '0.3 mm', '0.9 mm', e_lo, e_hi)
    t0, t1 = sorted((sg * 12.1, sg * 12.7)); f0, f1 = ('12.1 mm', '12.7 mm') if sg > 0 else ('12.7 mm', '12.1 mm')
    s.rect(0.9, 5.5, t0, t1, '0.9 mm', '5.5 mm', f0, f1)
    b0, b1 = sorted((sg * 6.9, sg * 7.5)); g0, g1 = ('6.9 mm', '7.5 mm') if sg > 0 else ('7.5 mm', '6.9 mm')
    s.rect(0.9, 5.5, b0, b1, '0.9 mm', '5.5 mm', g0, g1)
sketch('sk_keys', 'Sketch Flexure key slots', 'pl_ceil', s)
extrude('ex_keys', 'Extrude Flexure key slots', 'sk_keys', 'REMOVE', '(#lidTop + 1 mm)')
plane('pl_top', 'Plane Lid top', 'Top', '(#brdH + #lidTop)')
s = Sk('Right', 'Front')
for sg in (-1, 1): s.circle(2.7, sg * 9.8, 2.8, '2.7 mm', '9.8 mm', '2.8 mm')
sketch('sk_nub', 'Sketch Key nubs', 'pl_top', s)
extrude('ex_nub', 'Extrude Key nubs', 'sk_nub', 'ADD', '0.6 mm')
stop('keys')

s = Sk('Front', 'Top')
for sg in (-1, 1): s.circle(sg * 2.7, 4.2, 7.8, '2.7 mm', '4.2 mm', '7.8 mm')
s.rect(-2.7, 2.7, 0.3, 8.1, '2.7 mm', '2.7 mm', '0.3 mm', '8.1 mm')
sketch('sk_usb', 'Sketch USB-C opening', 'pl_usb', s)
extrude('ex_usb', 'Extrude USB-C opening', 'sk_usb', 'REMOVE', '(#wall + 1 mm)', opposite=True)
s = Sk('Front', 'Top'); s.circle(0.0, 5.2, 6.6, None, '5.2 mm', '6.6 mm')
sketch('sk_sma', 'Sketch SMA bulkhead', 'pl_usb', s)
extrude('ex_sma', 'Extrude SMA bulkhead', 'sk_sma', 'REMOVE', f'({LIN[1:-1]} + #wall + 1 mm)')
stop('openings')

# ---------------- split + lip ----------------
plane('pl_split', 'Plane Split (cell centre line)', 'Top', ZC, True)
post('split', {'btType': 'BTMFeature-134', 'featureType': 'splitPart', 'name': 'Split Base / Lid', 'parameters': [
    enum('splitType', 'SplitType', 'PART'), ql('targets', [qs('qAllModifiableSolidBodiesNoMesh()')]),
    ql('tool', [q('pl_split')]), boo('keepTools', False)]})
OUT = '(#cellD + 2*#cellClr + #cellGap/2)'
s = Sk('Right', 'Front')
s.rect(-7, 73.5, -24, 24, '(#endBay + #lip)', f'({LIN[1:-1]} - #endBay + #lip)', f'({OUT[1:-1]} + #lip)', f'({OUT[1:-1]} + #lip)')
s.rect(-6, 72.5, -23, 23, '#endBay', f'({LIN[1:-1]} - #endBay)', OUT, OUT)
sketch('sk_lip', 'Sketch Locating lip', 'pl_split', s)
extrude('ex_lip', 'Extrude Locating lip', 'sk_lip', 'NEW', '#lip')
LID = 'qContainsPoint(qAllModifiableSolidBodiesNoMesh(), vector(45, 0, 11) * millimeter)'
BASE = 'qContainsPoint(qAllModifiableSolidBodiesNoMesh(), vector(20, 0, -14) * millimeter)'
LIPB = 'qCreatedBy(makeId("%s"), EntityType.BODY)' % S['ex_lip']
post('bool_reb', {'btType': 'BTMFeature-134', 'featureType': 'booleanBodies', 'name': 'Boolean Lid rebate (0.15 mm clearance)', 'parameters': [
    enum('operationType', 'BooleanOperationType', 'SUBTRACTION'), ql('tools', [qs(LIPB)]), ql('targets', [qs(LID)]),
    boo('offset', True), boo('offsetAll', True), qty('offsetDistance', '0.15 mm'), boo('keepTools', True)]})
post('bool_lip', {'btType': 'BTMFeature-134', 'featureType': 'booleanBodies', 'name': 'Boolean Lip onto base', 'parameters': [
    enum('operationType', 'BooleanOperationType', 'UNION'), ql('tools', [qs(BASE), qs(LIPB)]), boo('keepTools', False)]})
print('BUILD COMPLETE')
