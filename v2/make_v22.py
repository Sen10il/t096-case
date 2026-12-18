import json, re
D = json.load(open('v22.json')); SK = json.load(open('v22sk.json'))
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
js = js.replace("var cam = v === 'iso1' && st ? camAz(st.az, st.el) : VIEWS[v]();",
  "var cc = D.concepts[i]; var cam = v === 'iso1' && st ? camAz(st.az, st.el) : v === 'iso1' ? camFrom(cc.cam1) : v === 'iso2' ? camFrom(cc.cam2) : v === 'top' ? camFrom(cc.cam3 || [0, 0, 1], [0, 1, 0]) : VIEWS[v]();")
js = js.replace("var H = nrm([LIGHT[0] + cam.V[0], LIGHT[1] + cam.V[1], LIGHT[2] + cam.V[2]]);",
  "var LL = nrm([cam.V[0] - 0.35, cam.V[1] - 0.45, cam.V[2] + 0.5]); var H = nrm([LL[0] + cam.V[0], LL[1] + cam.V[1], LL[2] + cam.V[2]]);")
js = js.replace("Math.max(0, dt(fc.n, LIGHT))", "Math.max(0, dt(fc.n, LL))")
js = js.replace("var st = state[i] || { az: Math.atan2(-0.75, -0.55), el: Math.asin(0.5 / Math.hypot(0.55, 0.75, 0.5)) };",
  "var c1 = D.concepts[i].cam1, st = state[i] || { az: Math.atan2(c1[1], c1[0]), el: Math.asin(c1[2] / Math.hypot(c1[0], c1[1], c1[2])) };")
assert 'cc.cam1' in js and 'LL' in js and 'c1[1]' in js
assert 'XMESH[i]' in js and 'v2data' in js

cards = []
for i, c in enumerate(D['concepts']):
    L, W, H = c['m']['size']
    notes = ''.join(f'<li>{n}</li>' for n in c['notes'])
    cards.append(f'''<article class="card" id="{c['key']}">
  <header><span class="cid">VIEW {i+1}</span><h2>{c['name']}</h2></header>
  <p class="line">{c['line']}</p>
  <div class="views">
    <figure class="hero"><canvas data-i="{i}" data-v="iso1" aria-label="{c['name']} closed, isometric, drag to rotate"></canvas><figcaption>{['Rail as printed, bowed','Lid from below: both rails fitted, flat','Tongue part-way into the slot'][i]}. Drag to rotate.</figcaption></figure>
    <figure class="iso2"><canvas data-i="{i}" data-v="iso2" aria-label="{c['name']} exploded view"></canvas><figcaption>{['Lid from below: one rail fitted, one still bowed','One rail still bowed, before its screws go in','Tongue home in the slot'][i]}</figcaption></figure>
    <figure><canvas data-i="{i}" data-v="top" aria-label="{c['name']} top view"></canvas><figcaption>{['Top','From below','From below'][i]}</figcaption></figure>
    <figure><canvas data-i="{i}" data-v="side" aria-label="{c['name']} side view"></canvas><figcaption>Side</figcaption></figure>
    <figure><canvas data-i="{i}" data-v="end" aria-label="{c['name']} end view"></canvas><figcaption>End</figcaption></figure>
  </div>
  <ul class="notes">{notes}</ul>
</article>''')

css_sk = '''.co{fill:#fff;stroke:#c0392b;stroke-width:.3}.cn{font-size:2.1px;font-weight:700;fill:#c0392b}.keyzone,.supzone{fill:none;stroke:#c0392b;stroke-width:.35;stroke-dasharray:1 .6}.force{fill:#c0392b}.loadline{stroke:#c0392b;stroke-width:.3;stroke-dasharray:3 1.5}.keyblk{fill:#c9a86a;stroke:#5a4520;stroke-width:.25}.csb{fill:#e9d8b0;stroke:#333;stroke-width:.3}.screw{fill:#444}.basec{fill:#cfd2cc;stroke:#222;stroke-width:.25}.lidc{fill:#c9a86a;stroke:#222;stroke-width:.25}
.paper{background:var(--paper);border-radius:3px;padding:10px;overflow-x:auto}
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
html = f'''<title>T096 Brick V2.2 Leaf Spring</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>{style}</style>
<main>
<section class="intro">
  <p class="eyebrow">SN2613 · T096 Brick V2.2 · leaf-spring hold-down · 7 Dec 2026</p>
  <h1>A real leaf spring, gentle on the front</h1>
  <p>Each rail is now one curved PETG strip with a 1.5 mm bow, like a leaf spring. Its tongue keys into a closed slot at the USB end, and two screws pull its ear onto the lid bosses at the far end. That flattens the bow, and the stored bend becomes the clamping force. A small domed pad at mid-span is the only part that touches the T096, on the PCB edge strip.</p>
  <ul class="spec"><li>About 3 N per rail</li><li>No more than 10 N total</li><li>4 clamp screws (key + 2 per rail)</li><li>8 closure screws</li><li>Single-step lip</li></ul>
</section>
<section class="box"><h2>The leaf spring</h2><div class="paper">{SK['leaf']}</div></section>
<section class="grid2">
  <div class="box"><h2>Force on the T096 front</h2><table class="spec">
    <tr><td>Strip</td><td>PETG, 7.5 wide x 1.3 thick, 53 mm span, 1.5 mm bow</td></tr>
    <tr><td>Expected</td><td>About 3.0 N per rail (key end pivots slightly, ear clamped)</td></tr>
    <tr><td>Range</td><td>1.3 N (both ends free to pivot) to 5.3 N (both fully clamped)</td></tr>
    <tr><td>Worst total</td><td>About 10.6 N for both rails, roughly a 1 kg weight</td></tr>
    <tr><td>Front-face pressure</td><td>Spread over about 780 mm<sup>2</sup> of cover frame: 0.013 MPa. Plastic covers take hundreds of times this.</td></tr>
    <tr><td>Display glass</td><td>Not loaded: the window is 1.5 mm bigger than the glass all round</td></tr>
    <tr><td>Overload</td><td>Not possible: the ears bottom out on the bosses, so extra screw torque adds no force</td></tr>
    <tr><td>Strip stress</td><td>14 to 17 MPa, about a third of PETG's strength. Some creep over months only softens the grip, it never adds force.</td></tr>
  </table></div>
  <div class="box"><h2>Tuning after a test print</h2><ul>
    <li>Force scales with the bow: 1.0 mm gives about 2 N per rail, 2.0 mm about 4 N.</li>
    <li>Force scales with thickness cubed: 1.2 mm gives about 2.3 N, 1.4 mm about 3.8 N.</li>
    <li>Both will be variables in the Onshape model.</li>
    <li>Print the rails on their side, so the bow lies in the bed plane and the layers run along the spring.</li>
  </ul></div>
</section>
{''.join(cards)}
<section class="box"><h2>Section at mid-span</h2><div class="paper">{SK['mid']}</div></section>
<section class="box"><h2>Section through the key</h2><div class="paper">{SK['keysection']}</div></section>
<section class="box"><h2>Fitting a rail</h2><div class="paper">{SK['sequence']}</div></section>
<section class="box"><h2>Brick layout: 8 screws, walls, rails</h2><div class="paper">{SK['layout8']}</div></section>
<section class="box"><h2>Single-step lip</h2><div class="paper">{SK['lip']}</div></section>
<section class="box"><h2>The side screw heads and the bottom edge</h2><div class="paper">{SK['spotface']}</div></section>
</main>
<script id="v2data" type="application/json">{json.dumps(D, separators=(',', ':'))}</script>
<script>{js}</script>'''
open('t096_v22.html', 'w').write(html)
print(len(html) // 1024, 'KB')
