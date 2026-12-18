# Onshape native feature builder for the T096 case: variables, planes, sketches (fully dimensioned to
# variables / default planes), extrudes, pattern, split, booleans. One POST per feature, paced by osapi.
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import osapi

_DIR = os.environ.get('OSB_DIR', os.path.dirname(__file__))
DOC = json.load(open(os.path.join(_DIR, 'doc.json')))
D = DOC['id']; W = DOC['defaultWorkspace']['id']; E = DOC.get('ps', '39f4a7098c4f4510300c7c32')
STATE = os.path.join(_DIR, 'state.json')
S = json.load(open(STATE)) if os.path.exists(STATE) else {}
PLANE = {'Top': 'JDC', 'Front': 'JCC', 'Right': 'JEC', 'Origin': 'IB'}
MM = 0.001

def save(): json.dump(S, open(STATE, 'w'), indent=1)

def q(ref):
    """query for a default plane name or a feature id (its created face)"""
    if ref in PLANE: return {'btType': 'BTMIndividualQuery-138', 'deterministicIds': [PLANE[ref]], 'queryString': ''}
    return {'btType': 'BTMIndividualQuery-138', 'queryString': 'query=qCreatedBy(makeId("%s"), EntityType.FACE);' % S[ref]}
def qs(s): return {'btType': 'BTMIndividualQuery-138', 'queryString': 'query=' + s + ';'}
def ql(pid, queries): return {'btType': 'BTMParameterQueryList-148', 'parameterId': pid, 'queries': queries}
def qty(pid, expr, integer=False): return {'btType': 'BTMParameterQuantity-147', 'parameterId': pid, 'expression': expr, 'isInteger': integer}
def enum(pid, enumName, v): return {'btType': 'BTMParameterEnum-145', 'parameterId': pid, 'enumName': enumName, 'value': v}
def boo(pid, v): return {'btType': 'BTMParameterBoolean-144', 'parameterId': pid, 'value': v}
def st(pid, v): return {'btType': 'BTMParameterString-149', 'parameterId': pid, 'value': v}

def post(key, feature):
    if key in S:
        print('skip (exists)', key); return S[key]
    r = osapi.call('POST', f'/api/v6/partstudios/d/{D}/w/{W}/e/{E}/features',
                   body={'btType': 'BTFeatureDefinitionCall-1406', 'feature': feature})
    fid = r['feature']['featureId']; status = r.get('featureState', {}).get('featureStatus')
    print(f'{key:28s} {fid}  {status}  rem={osapi.LAST.get("X-Rate-Limit-Remaining")}')
    S[key] = fid; S['_status_' + key] = status; save()
    if status not in ('OK', 'INFO', None):
        print(json.dumps(r.get('featureState'))[:800]); sys.exit(3)
    return fid

# ---------- variables ----------
def variable(name, expr, desc):
    return post('var_' + name, {'btType': 'BTMFeature-134', 'featureType': 'assignVariable', 'name': name, 'parameters': [
        enum('variableType', 'VariableType', 'LENGTH'), st('name', name), qty('lengthValue', expr), st('description', desc)]})

# ---------- planes ----------
def plane(key, name, ref, offset, opposite=False):
    return post(key, {'btType': 'BTMFeature-134', 'featureType': 'cPlane', 'name': name, 'parameters': [
        ql('entities', [q(ref)]), enum('cplaneType', 'CPlaneType', 'OFFSET'), qty('offset', offset),
        boo('oppositeDirection', opposite), boo('flipAlignment', False), boo('flipNormal', False),
        qty('width', '120 mm'), qty('height', '120 mm')]})

# ---------- sketches ----------
class Sk:
    """u,v = sketch coordinates in mm. refU = plane whose distance measures u (a line u=0 in the sketch), refV likewise."""
    def __init__(self, refU, refV):
        self.ents = []; self.cons = []; self.n = 0; self.refU = refU; self.refV = refV
    def nid(self, p): self.n += 1; return f'{p}{self.n}'
    def con(self, ctype, params):
        self.cons.append({'btType': 'BTMSketchConstraint-2', 'constraintType': ctype, 'entityId': self.nid('c'), 'parameters': params})
    def ext(self, pid, ref): return ql(pid, [q(ref)])
    def dist_ext(self, ref, local, expr):
        self.con('DISTANCE', [self.ext('externalFirst', ref), st('localSecond', local), enum('direction', 'DimensionDirection', 'MINIMUM'),
                              qty('length', expr), enum('alignment', 'DimensionAlignment', 'ALIGNED'), qty('labelRatio', '0.5'), qty('labelDistance', '0.005*m')])
    def length(self, local, expr):
        self.con('LENGTH', [st('localFirst', local), enum('direction', 'DimensionDirection', 'MINIMUM'), qty('length', expr),
                            enum('alignment', 'DimensionAlignment', 'ALIGNED'), qty('labelRatio', '0.5'), qty('labelDistance', '0.004*m')])
    def line(self, p0, p1, i=None):
        i = i or self.nid('L'); dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = (dx * dx + dy * dy) ** 0.5
        self.ents.append({'btType': 'BTMSketchCurveSegment-155', 'entityId': i, 'startPointId': i + '.start', 'endPointId': i + '.end',
                          'startParam': 0.0, 'endParam': L * MM, 'isConstruction': False,
                          'geometry': {'btType': 'BTCurveGeometryLine-117', 'pntX': p0[0] * MM, 'pntY': p0[1] * MM, 'dirX': dx / L, 'dirY': dy / L}})
        return i
    def coinc(self, a, b): self.con('COINCIDENT', [st('localFirst', a), st('localSecond', b)])
    def rect(self, u0, u1, v0, v1, eu0, eu1, ev0, ev1):
        """axis-aligned rectangle; eu0.. = distance expressions of each side from refU / refV"""
        b = self.line((u0, v0), (u1, v0)); r = self.line((u1, v0), (u1, v1)); t = self.line((u1, v1), (u0, v1)); l = self.line((u0, v1), (u0, v0))
        for a, c in ((b + '.end', r + '.start'), (r + '.end', t + '.start'), (t + '.end', l + '.start'), (l + '.end', b + '.start')): self.coinc(a, c)
        self.con('HORIZONTAL', [st('localFirst', b)]); self.con('HORIZONTAL', [st('localFirst', t)])
        self.con('VERTICAL', [st('localFirst', l)]); self.con('VERTICAL', [st('localFirst', r)])
        self.dist_ext(self.refU, l, eu0); self.dist_ext(self.refU, r, eu1); self.dist_ext(self.refV, b, ev0); self.dist_ext(self.refV, t, ev1)
    def circle(self, uc, vc, d, eu, ev, ed):
        i = self.nid('C')
        self.ents.append({'btType': 'BTMSketchCurve-4', 'entityId': i, 'centerId': i + '.center', 'isConstruction': False,
                          'geometry': {'btType': 'BTCurveGeometryCircle-115', 'radius': d / 2 * MM, 'xCenter': uc * MM, 'yCenter': vc * MM,
                                       'xDir': 1.0, 'yDir': 0.0, 'clockwise': False}})
        self.con('DIAMETER', [st('localFirst', i), qty('length', ed), qty('labelRatio', '0.5'), qty('labelAngle', '0.7*rad')])
        if eu is None: self.con('COINCIDENT', [st('localFirst', i + '.center'), self.ext('externalSecond', self.refU)])
        else: self.dist_ext(self.refU, i + '.center', eu)
        self.dist_ext(self.refV, i + '.center', ev)
    def tri(self, A, B, C, eAB_v, eBC_u, eAB_len, eBC_len):
        """triangle A-B horizontal, B-C vertical"""
        ab = self.line(A, B); bc = self.line(B, C); ca = self.line(C, A)
        self.coinc(ab + '.end', bc + '.start'); self.coinc(bc + '.end', ca + '.start'); self.coinc(ca + '.end', ab + '.start')
        self.con('HORIZONTAL', [st('localFirst', ab)]); self.con('VERTICAL', [st('localFirst', bc)])
        self.dist_ext(self.refV, ab, eAB_v); self.dist_ext(self.refU, bc, eBC_u); self.length(ab, eAB_len); self.length(bc, eBC_len)

def sketch(key, name, on, sk):
    return post(key, {'btType': 'BTMSketch-151', 'featureType': 'newSketch', 'name': name,
                      'parameters': [ql('sketchPlane', [q(on)])], 'entities': sk.ents, 'constraints': sk.cons})

# ---------- extrude ----------
def extrude(key, name, sketchKey, op, depth, opposite=False, second=None, draft=None, scope=None):
    reg = {'btType': 'BTMIndividualSketchRegionQuery-140', 'featureId': S[sketchKey], 'filterInnerLoops': True,
           'queryString': 'query = qSketchRegion(id + "%s", true);' % S[sketchKey]}
    P = [enum('domain', 'OperationDomain', 'MODEL'), enum('bodyType', 'ExtendedToolBodyType', 'SOLID'),
         enum('operationType', 'NewBodyOperationType', op), ql('entities', [reg]),
         enum('endBound', 'BoundingType', 'BLIND'), qty('depth', depth), boo('oppositeDirection', opposite)]
    if second:
        P += [boo('hasSecondDirection', True), enum('secondDirectionBound', 'BoundingType', 'BLIND'), qty('secondDirectionDepth', second),
              boo('secondDirectionOppositeDirection', True)]
    if draft:
        P += [boo('hasDraft', True), qty('draftAngle', draft[0]), boo('draftPullDirection', draft[1])]
    if scope:
        P += [boo('defaultScope', False), ql('booleanScope', [qs(scope)])]
    else:
        P += [boo('defaultScope', True)]
    return post(key, {'btType': 'BTMFeature-134', 'featureType': 'extrude', 'name': name, 'parameters': P})

def fillet(key, name, edge_query, radius):
    return post(key, {'btType': 'BTMFeature-134', 'featureType': 'fillet', 'name': name, 'parameters': [
        ql('entities', [qs(edge_query)]), enum('blendControlType', 'BlendControlType', 'RADIUS'),
        enum('crossSection', 'FilletCrossSection', 'CIRCULAR'), qty('radius', radius), boo('tangentPropagation', True)]})

def derive(key, name, src):
    ns = 'd%s::v%s::e%s::m%s' % (src['did'], src['vid'], src['eid'], src['mv'])
    return post(key, {'btType': 'BTMFeature-134', 'featureType': 'importDerived', 'name': name, 'parameters': [
        boo('newUI', True),
        {'btType': 'BTMParameterReferencePartStudio-3302', 'parameterId': 'partStudio', 'namespace': ns, 'configuration': [],
         'partIdentity': {'btType': 'BTPSOIdentity-2741', 'theId': ''},
         'partQuery': {'btType': 'BTMParameterQueryList-148', 'parameterId': 'partQuery', 'queries': [qs('qUnion([qEverything(EntityType.BODY)])')]}},
        enum('placement', 'DerivedPlacementType', 'AT_ORIGIN'), boo('includeMateConnectors', False)]})
