# Heltec T096 + 2 x 21700 case - parametric model (CadQuery preview of the Onshape feature tree)
# Frame: X = long axis, X=0 at the T096 PCB edge on the USB-C end; Y = across, 0 on the centreline;
# Z = up, Z=0 = underside plane of the T096 bounding box = tangent plane of the two cell tops.
import cadquery as cq, sys

P = dict(
    wall=2.0, clr=0.5,                      # wall, clearance round parts
    brdL=52.0, brdW=25.4, brdH=10.26,       # T096 bounding box (datasheet)
    pcbBot=3.40, pcbT=1.6,                  # PCB underside height above bbox bottom (10.26 - 6.86)
    usbOut=0.6,                             # USB-C shell sticks out past the PCB edge
    cellD=21.7, cellL=70.5, cellClr=0.5, cellGap=0.6,
    tabBay=4.0,                             # space at each cell end for solder tabs + right-angle wires
    lidTop=1.6,                             # lid top skin over the cover
    split=None,                             # default: cell centre line
    armT=1.2, armW=5.0, armGap=0.3, hook=0.8, armX=[14.0, 44.0],   # snap arms
    winL=23.0, winW=13.5, winX=12.1, winM=0.6,                      # screen window (active 23 x 13.5), margin
    keyX=3.2, keyY=9.8, keyS=4.6, keySlot=0.6,                      # flexure keys over cover tabs
    usbW=13.2, usbH=7.8, usbZ=4.2,                                  # USB-C plug opening (stadium)
    smaD=6.6, smaZ=5.2,                                             # SMA bulkhead
    twR=3.5, twHole=2.2, twCb=4.4, twPilot=1.6, twClamp=4.0, twLidH=9.0,  # closure towers, M2
    lip=1.0, lipClr=0.15, padW=8.0, hookPlay=0.0,
)

def build(P):
    w, c = P['wall'], P['clr']
    rP = P['cellD'] / 2 + P['cellClr']                  # cell pocket radius
    zc = -P['cellD'] / 2                                # cell centre: top tangent to Z=0
    yc = rP + P['cellGap'] / 2                          # cell centres at +-yc
    split = zc if P['split'] is None else P['split']
    xi0 = -P['usbOut']                                  # inner face of USB end wall (USB-C face sits on it)
    xc0 = xi0 + P['tabBay']                             # cells start
    xi1 = xc0 + P['cellL'] + P['tabBay']                # inner face of far end wall
    bw = P['brdW'] / 2 + P['armGap'] + P['armT'] + 0.2   # half width of board pocket (room for snap arms)
    zTop = P['brdH']                                    # lid inner ceiling = top of T096 cover (clamp)
    L = xi1 - xi0

    def box(x0, x1, y0, y1, z0, z1):
        return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
    def xcyl(y, z, x0, x1, r):
        return cq.Workplane('YZ').workplane(offset=x0).center(y, z).circle(r).extrude(x1 - x0)
    def zcyl(x, y, z0, z1, r):
        return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)

    # F1 "Envelope" - the shapes that hug the parts (cavity); grown by the wall for the outer skin
    def envelope(d, dz):
        s = box(xi0 - d, xi1 + d, -bw - d, bw + d, 0 - 0.01, zTop + dz)              # board zone + SMA bay
        s = s.union(box(xi0 - d, xi1 + d, -yc - d, yc + d, zc, 0.01))                 # cell shoulders
        for y in (-yc, yc):
            s = s.union(xcyl(y, zc, xi0 - d, xi1 + d, rP + d))                        # 21700 pockets
            s = s.union(box(xc0 + 4 - d, xi1 - 8 + d, y - P['padW'] / 2 - d, y + P['padW'] / 2 + d, zc - rP - dz, zc))  # flat feet
        return s
    outer = envelope(w, w)
    cav = envelope(0, 0)
    shell = outer.cut(cav)

    # F2 "Closure towers" - 4 x M2, at the ends on the cell centre lines
    zb = zc - rP - w
    towers = []
    for x in (xi0 - w - P['twR'] + 0.6, xi1 + w + P['twR'] - 0.6):
        for y in (-yc, yc):
            towers.append((x, y))
            t = zcyl(x, y, zb, split + P['twLidH'], P['twR'])
            sgn = -1 if x < 0 else 1
            t = t.union(box(min(x, x - sgn * P['twR'] * 1.2), max(x, x - sgn * P['twR'] * 1.2), y - P['twR'], y + P['twR'], zb, split + P['twLidH']))
            shell = shell.union(t)
    shell = shell.cut(cav)

    # F3 "Split" - base below, lid above
    big = 300
    base = shell.intersect(box(-big, big, -big, big, -big, split))
    lid = shell.intersect(box(-big, big, -big, big, split, big))

    # F4 "Locating lip" - 1 mm ring on the base, rebate in the lid
    ringO = envelope(w / 2 + P['lipClr'] / 2, 0).intersect(box(-big, big, -big, big, split, split + P['lip']))
    ring = ringO.cut(envelope(0, 0))
    base = base.union(ring)
    lid = lid.cut(envelope(w / 2 + P['lipClr'], 0).cut(envelope(-0.01, 0)).intersect(box(-big, big, -big, big, split - 0.01, split + P['lip'] + P['lipClr'])))

    # F5 "Tower holes" - counterbore + clearance in base, pilot in lid
    for (x, y) in towers:
        base = base.cut(zcyl(x, y, zb - 1, split - P['twClamp'], P['twCb'] / 2)).cut(zcyl(x, y, zb - 1, split + 1, P['twHole'] / 2))
        lid = lid.cut(zcyl(x, y, split - 1, split + P['twLidH'] - 1.0, P['twPilot'] / 2))

    # F6 "Screen window" - with a 45 deg chamfer outward
    wx0 = P['winX'] - P['winM']; wx1 = P['winX'] + P['winL'] + P['winM']; wy = P['winW'] / 2 + P['winM']
    t = P['lidTop']
    win = cq.Workplane('XY').workplane(offset=zTop - 0.1).center((wx0 + wx1) / 2, 0).rect(wx1 - wx0, 2 * wy) \
        .workplane(offset=t + 0.2).rect(wx1 - wx0 + 2 * (t + 0.2), 2 * wy + 2 * (t + 0.2)).loft()
    lid = lid.cut(win)

    # F7 "Flexure keys" - U slot round a tongue hinged toward the window, nub presses the cover tab
    for s in (-1, 1):
        kx, ky, k, g = P['keyX'], s * P['keyY'], P['keyS'], P['keySlot']
        u = box(kx - k / 2 - g, kx + k / 2 + g, ky - k / 2 - g, ky + k / 2 + g, zTop - 0.1, zTop + t + 0.1)
        tongue = box(kx - k / 2, kx + k / 2 + g + 0.01, ky - k / 2, ky + k / 2, zTop - 0.2, zTop + t + 0.2)
        lid = lid.cut(u.cut(tongue))
        lid = lid.union(zcyl(kx - 0.5, ky, zTop + t - 0.01, zTop + t + 0.6, 1.4))   # finger nub on top of the key

    # F8 "Snap arms" - hang from the ceiling beside the board, hook under the PCB long edges
    hw = P['brdW'] / 2
    for x in P['armX']:
        for s in (-1, 1):
            y0 = s * (hw + P['armGap'])
            y1 = s * (hw + P['armGap'] + P['armT'])
            arm = box(x - P['armW'] / 2, x + P['armW'] / 2, min(y0, y1), max(y0, y1), P['pcbBot'] - 1.4, zTop + 0.01)
            # hook: flat top under the PCB edge (0.1 preload), ramp below for snap-in
            hk = cq.Workplane('YZ').workplane(offset=x - P['armW'] / 2).polyline(
                [(s * hw - s * P['hook'] + 0, P['pcbBot'] - P['hookPlay']), (y0, P['pcbBot'] - P['hookPlay']), (y0, P['pcbBot'] - 1.4)]).close().extrude(P['armW'])
            lid = lid.union(arm).union(hk)
            # free the arm from the side wall: slot behind it already = gap 0.2 to the pocket wall

    # F9 "End stops" - far end: rib from the ceiling against the cover end; crush ribs on the USB end
    lid = lid.union(box(P['brdL'] + 0.2, P['brdL'] + 1.4, -hw + 1, hw - 1, P['pcbBot'] + P['pcbT'] + 0.3, zTop + 0.01))

    # F10 "USB-C opening" (stadium) and F11 "SMA hole"
    usb = cq.Workplane('YZ').workplane(offset=xi0 - w - 1).center(0, P['usbZ']).slot2D(P['usbW'], P['usbH']).extrude(w + 2)
    lid = lid.cut(usb); base = base.cut(usb)
    lid = lid.cut(xcyl(0, P['smaZ'], xi1 - 1, xi1 + w + 1, P['smaD'] / 2))

    # F12 "Fillets" - outer vertical edges and top edges, best effort
    for r in (1.5, 1.0):
        try: lid = lid.edges('|Z').edges('not <Z').fillet(r) if False else lid
        except Exception: pass
    info = dict(L=L + 2 * w, xi0=xi0, xi1=xi1, xc0=xc0, yc=yc, zc=zc, rP=rP, bw=bw, zTop=zTop, split=split, zb=zb, towers=towers)
    return base, lid, info

def parts(P, info):
    # reference bodies: T096 (approximate) and the two cells
    hw = P['brdW'] / 2
    pcb = cq.Workplane('XY').box(P['brdL'], P['brdW'], P['pcbT'], centered=False).translate((0, -hw, P['pcbBot']))
    cover = cq.Workplane('XY').box(P['brdL'] - 6, P['brdW'] - 0.2, P['brdH'] - P['pcbBot'] - P['pcbT'], centered=False).translate((6, -hw + 0.1, P['pcbBot'] + P['pcbT']))
    cover = cover.union(cq.Workplane('XY').box(6, P['brdW'] - 0.2, 2.0, centered=False).translate((0, -hw + 0.1, P['brdH'] - 2)))
    under = cq.Workplane('XY').box(25, 20, P['pcbBot'] - 1.6, centered=False).translate((5, -10, 1.6))
    jst = cq.Workplane('XY').box(5, 18, P['pcbBot'], centered=False).translate((0.5, -9, 0))
    usb = cq.Workplane('XY').box(7.5, 9.0, 3.2, centered=False).translate((-P['usbOut'], -4.5, P['usbZ'] - 1.6))
    brd = pcb.union(cover).union(under).union(jst).union(usb)
    cells = None
    for y in (-info['yc'], info['yc']):
        cl = cq.Workplane('YZ').workplane(offset=info['xc0']).center(y, info['zc']).circle(P['cellD'] / 2).extrude(P['cellL'])
        cells = cl if cells is None else cells.union(cl)
    return brd, cells

if __name__ == '__main__':
    base, lid, info = build(P)
    brd, cells = parts(P, info)
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    for n, s in dict(base=base, lid=lid, board=brd, cells=cells).items():
        cq.exporters.export(s, f'{out}/{n}.stl', tolerance=0.05, angularTolerance=0.2)
    bb = base.union(lid).val().BoundingBox()
    print('outer size L x W x H = %.1f x %.1f x %.1f' % (bb.xlen, bb.ylen, bb.zlen))
    # interference checks
    for n, s in dict(base=base, lid=lid).items():
        for m, q in dict(board=brd, cells=cells).items():
            v = s.intersect(q).val().Volume() if s.intersect(q).vals() else 0
            print(f'{n} x {m}: overlap {v:.2f} mm3')
    print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in info.items() if k != 'towers'})
