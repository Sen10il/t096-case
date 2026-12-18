import os, sys, json, time, hmac, hashlib, base64, random, string, urllib.request, urllib.parse
from email.utils import formatdate
env = dict(l.strip().split('=',1) for l in open('/root/.ots-setup/onshape.env') if '=' in l)
AK, SK = env['ACCESS'], env['SECRET']
BASE = 'https://cad.onshape.com'
_last = [0.0]
LAST = {}
def call(method, path, query=None, body=None, accept='application/json;charset=UTF-8; qs=0.09', raw=False):
    dt = time.time() - _last[0]
    if dt < 1.2: time.sleep(1.2 - dt)
    _last[0] = time.time()
    q = urllib.parse.urlencode(query or {})
    nonce = ''.join(random.choice(string.ascii_letters+string.digits) for _ in range(25))
    date = formatdate(usegmt=True)
    ctype = 'application/json'
    s = (method + '\n' + nonce + '\n' + date + '\n' + ctype + '\n' + path + '\n' + q + '\n').lower().encode()
    sig = base64.b64encode(hmac.new(SK.encode(), s, hashlib.sha256).digest()).decode()
    url = BASE + path + ('?' + q if q else '')
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        'Content-Type': ctype, 'Date': date, 'On-Nonce': nonce, 'Accept': accept,
        'Authorization': 'On ' + AK + ':HmacSHA256:' + sig, 'User-Agent': 'eitri-cad/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            b = r.read()
            LAST.clear(); LAST.update({k: v for k, v in r.headers.items() if 'Rate' in k})
            return b if raw else json.loads(b or b'null')
    except urllib.error.HTTPError as e:
        if e.code in (307, 302): raise
        msg = e.read()[:2000]
        print('HTTP', e.code, {k:v for k,v in e.headers.items() if 'Rate' in k or 'Retry' in k}, msg, file=sys.stderr)
        if e.code == 429: sys.exit(42)
        raise
