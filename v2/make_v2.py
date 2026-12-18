import json, re
D = json.load(open('v2.json')); SK = json.load(open('v2sk.json'))
r3 = open('t096_concepts_r3.html').read()
js = r3[r3.rindex('<script>') + 8:r3.rindex('</script>')]
js = js.replace("document.getElementById('c15')", "document.getElementById('v2data')")
js = js.replace("""  var MESH = D.concepts.map(function (c) {{""".replace('{{', '{'), """  function build(M) {""")
# rebuild the MESH section: make a builder used for both meshes
a = js.index("  function build(M) {")
b = js.index("  var LIGHT")
js = js[:a] + """  function build(M) {
    return M.p.map(function (p, i) {
      var pts = []; for (var k = 0; k < p.length; k += 3) pts.push([p[k] / 10, p[k + 1] / 10, p[k + 2] / 10]);
      var n = [0, 0, 0], ce = [0, 0, 0];
      for (var j = 0; j < pts.length; j++) {
        var a = pts[j], b = pts[(j + 1) % pts.length];
        n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1]);
        ce[0] += a[0]; ce[1] += a[1]; ce[2] += a[2];
      }
      return { p: pts, n: nrm(n), c: [ce[0] / pts.length, ce[1] / pts.length, ce[2] / pts.length], col: M.c[i], ant: M.a[i] };
    });
  }
  var MESH = D.concepts.map(function (c) { return build(c.m); });
  var XMESH = D.concepts.map(function (c) { return build(c.x); });
""" + js[b:]
js = js.replace("draw(cv, MESH[i], cam, v === 'iso2', lo);", "draw(cv, v === 'iso2' ? XMESH[i] : MESH[i], cam, v === 'iso2', lo);")
js = js.replace("iso2: function () { return camFrom([0.62, 0.72, 0.42]); }", "iso2: function () { return camFrom([-0.5, -0.8, 0.55]); }")
assert 'XMESH[i]' in js and 'v2data' in js

cards = []
for i, c in enumerate(D['concepts']):
    L, W, H = c['m']['size']
    notes = ''.join(f'<li>{n}</li>' for n in c['notes'])
    cards.append(f'''<article class="card" id="{c['key']}">
  <header><span class="cid">STUDY {'AB'[i]}</span><h2>{c['name']}</h2><span class="size">{L} x {W} x {H} mm</span></header>
  <p class="line">{c['line']}</p>
  <div class="views">
    <figure class="hero"><canvas data-i="{i}" data-v="iso1" aria-label="{c['name']} closed, isometric, drag to rotate"></canvas><figcaption>Closed. Drag to rotate, double-click to reset.</figcaption></figure>
    <figure class="iso2"><canvas data-i="{i}" data-v="iso2" aria-label="{c['name']} exploded view"></canvas><figcaption>Exploded: base and cells, clamp rails, T096, lid</figcaption></figure>
    <figure><canvas data-i="{i}" data-v="top" aria-label="{c['name']} top view"></canvas><figcaption>Top</figcaption></figure>
    <figure><canvas data-i="{i}" data-v="side" aria-label="{c['name']} side view"></canvas><figcaption>Side</figcaption></figure>
    <figure><canvas data-i="{i}" data-v="end" aria-label="{c['name']} end view"></canvas><figcaption>End (USB-C)</figcaption></figure>
  </div>
  <ul class="notes">{notes}</ul>
  <details class="sk" open><summary>Layout sketch</summary><div class="paper">{SK[c['key']]}</div></details>
</article>''')

css_sk = '''.paper{background:var(--paper);border-radius:3px;padding:10px;overflow-x:auto}
.paper svg{display:block;width:100%;min-width:640px;height:auto}
.case{fill:#e7e8e4;stroke:#222;stroke-width:.35}.cav{fill:#fbfbf9;stroke:#999;stroke-width:.2}.cell{fill:#f3efe2;stroke:#8a7a4a;stroke-width:.3;stroke-dasharray:1 .6}
.board{fill:#2f6b3a;stroke:#174020;stroke-width:.25}.cover{fill:#cfd2cc;stroke:#555;stroke-width:.25}.parts{fill:#9aa;stroke:#555;stroke-width:.2}
.screen{fill:#39e6a0;stroke:#111;stroke-width:.3}.clamp,.clamp2{fill:#3b5f8a;stroke:#1c3150;stroke-width:.25}.clamp2{fill:#5f86b8}
.boss{fill:#bfc2bb;stroke:#333;stroke-width:.3}.hole{fill:#fff;stroke:#333;stroke-width:.2}.slot{fill:#111}.usb,.sma{fill:#666;stroke:#222;stroke-width:.2}
.pocket{fill:#fff;stroke:#333;stroke-width:.25}.whip{stroke:#111;stroke-width:1.6}.coax{fill:none;stroke:#c0392b;stroke-width:.4;stroke-dasharray:1.2 .8}
.split{stroke:#c0392b;stroke-width:.3;stroke-dasharray:2 1}.ln{stroke:#222;stroke-width:.3}.ld{stroke:#555;stroke-width:.18}.dot{fill:#555}
.dm{stroke:#555;stroke-width:.2}.arrow{stroke:#c0392b;stroke-width:.5}.arh{fill:#c0392b}
.paper text{font-family:var(--body)}.tx{font-size:2.4px;fill:#222}.tx.b{font-weight:700}.hd{font-size:2.8px;font-weight:700;fill:#111;letter-spacing:.1px}
.dt{font-size:2.3px;font-family:var(--mono)!important;fill:#444}.co{fill:#fff;stroke:#c0392b;stroke-width:.3}.cn{font-size:2.1px;font-weight:700;fill:#c0392b}'''

style = r3[r3.index('<style>') + 7:r3.index('</style>')]
style = style.replace('--studio:#d7d9d3;', '--studio:#d7d9d3; --paper:#fbfbf8;')
style += css_sk + '''
details.sk summary{cursor:pointer;font-family:var(--mono);font-size:.8rem;color:var(--hivis);margin-bottom:8px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}
.box{background:var(--panel);border:1px solid var(--line);border-radius:4px;padding:16px;min-width:0}
.box h2{font-size:1.4rem;margin-bottom:8px}.box ul{margin:0;padding-left:1.1em;display:grid;gap:4px;color:var(--ink)}
.box a{color:var(--hivis)}
table.spec{border-collapse:collapse;width:100%;font-size:.88rem}table.spec td{border-top:1px solid var(--line);padding:5px 8px 5px 0;vertical-align:top}
table.spec td:first-child{color:var(--muted);font-family:var(--mono);font-size:.78rem;white-space:nowrap}
'''
cp = json.load(open('copies_v.json'))
links = ''.join(f'<li><a href="https://cad.onshape.com/documents/{v["did"]}/w/{v["wid"]}">{k}</a></li>' for k, v in cp.items())
html = f'''<title>T096 Case V2 Studies</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>{style}</style>
<main>
<section class="intro">
  <p class="eyebrow">SN2613 · T096 case V2 · shape studies · 7 Dec 2026</p>
  <h1>T096 V2: two studies and the clamp</h1>
  <p>Two layouts for the T096 on two 18650s, in plain PETG boxes with 4 mm radii on the long edges. Both have flexure keys over the T096's two buttons and the Gizont whip in line with the long axis. The board is held by two screwed clamp rails with printed leaf springs. There are no snap hooks, and every fastener is a 1.6 mm self-tapping screw.</p>
  <ul class="spec"><li>PETG</li><li>2 x 18650</li><li>1.6 mm plastic screws only</li><li>Long-edge radius 4 mm</li><li>Whip on the long axis</li></ul>
</section>
{''.join(cards)}
<section class="box">
  <h2>How the T096 hold-down works</h2>
  <div class="paper">{SK['clamp']}</div>
</section>
<section class="grid2">
  <div class="box"><h2>Spec I'm working to</h2><table class="spec">
    <tr><td>Case screws</td><td>1.6 mm self-tapping for plastic, from below. PETG holes: 1.3 mm pilot, 1.9 mm clearance, 3.4 mm head counterbore.</td></tr>
    <tr><td>Clamp screws</td><td>2 x 1.6 mm, about 6 mm long, up into lid bosses</td></tr>
    <tr><td>Case screw length</td><td>About 8 mm: 4 mm of base plus 4 to 5 mm into the boss</td></tr>
    <tr><td>Bosses</td><td>4.6 mm OD round the 1.3 mm pilot</td></tr>
    <tr><td>Walls</td><td>2.2 to 2.5 mm, PETG</td></tr>
    <tr><td>Edges</td><td>4 mm radius on the four long edges, 3 mm round the end faces</td></tr>
    <tr><td>Cells</td><td>18650, 18.5 x 65.5 mm, printed cradles plus a foam pad</td></tr>
    <tr><td>Whip</td><td>Gizont 20 cm on an SMA bulkhead, centred on the end face</td></tr>
    <tr><td>USB-C</td><td>Stadium opening, with the outside face pocketed so the plug overmould reaches</td></tr>
  </table></div>
  <div class="box"><h2>Questions for you</h2><ul>
    <li>You wrote "either 1.6 mm self-tapping screws for plastic". Was there a second fastener option, such as M2 heat-set inserts?</li>
    <li>Study A (compact) or B (slim and long), or a mix?</li>
    <li>Are your 18650s protected cells, or do you want room for a small 1S protection board?</li>
    <li>Two clamp rails (2 screws, my pick), or one U-shaped clamp with a single screw?</li>
  </ul></div>
  <div class="box"><h2>In Onshape so far</h2><ul>
    <li>Copied into your SN2613 folder, owned by you, public:</li>{links}
    <li>Both have a version "V1 imported", so they can be derived into the new V2 part studio.</li>
    <li>Next: a new "T096 Case V2" document built as editable sketches and features, once you pick a study.</li>
  </ul></div>
</section>
</main>
<script id="v2data" type="application/json">{json.dumps(D, separators=(',', ':'))}</script>
<script>{js}</script>'''
open('t096_v2.html', 'w').write(html)
print(len(html) // 1024, 'KB')
