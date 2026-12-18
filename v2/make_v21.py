import json, re
D = json.load(open('v21.json')); SK = json.load(open('v21sk.json'))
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
    <figure class="hero"><canvas data-i="{i}" data-v="iso1" aria-label="{c['name']} closed, isometric, drag to rotate"></canvas><figcaption>{['Rail, springs up','Lid from below, empty','Tongue part-way into the slot'][i]}. Drag to rotate.</figcaption></figure>
    <figure class="iso2"><canvas data-i="{i}" data-v="iso2" aria-label="{c['name']} exploded view"></canvas><figcaption>{['Lid from below: one rail in place, the other coming in','Lid from below: T096 and both rails fitted','Tongue home in the slot'][i]}</figcaption></figure>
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
html = f'''<title>T096 Brick V2.1 Clamp</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>{style}</style>
<main>
<section class="intro">
  <p class="eyebrow">SN2613 · T096 Brick V2.1 · clamp interface · 7 Dec 2026</p>
  <h1>Keyed clamp rails that can't roll</h1>
  <p>You were right about the V2 rail. Its key tab was 1.6 mm wide and sat outboard of the spring load, with a single screw at the other end, so the spring push acted as a lever and could roll the rail. In V2.1 each rail is a wide plate. A 6.4 mm tongue at the USB end slides into a slot closed on four sides, and two screws sit side by side at the far end. The spring load line runs inside both supports, so there's no lever to roll it.</p>
  <ul class="spec"><li>Brick: 2 x 18650 side by side</li><li>8 closure screws, 1.6 mm</li><li>4 clamp screws, 2 per rail</li><li>Walls: sides 5, ends 3 mm</li><li>Two-step lip</li></ul>
</section>
<section class="box"><h2>Why it was weak, and the fix</h2><div class="paper">{SK['stability']}</div></section>
{''.join(cards)}
<section class="box"><h2>Section through the key</h2><div class="paper">{SK['keysection']}</div></section>
<section class="box"><h2>Fitting a rail</h2><div class="paper">{SK['sequence']}</div></section>
<section class="box"><h2>Brick V2.1 layout: 8 screws, walls, rails</h2><div class="paper">{SK['layout8']}</div></section>
<section class="box"><h2>Two-step lip</h2><div class="paper">{SK['lip']}</div></section>
<section class="grid2">
  <div class="box"><h2>Changes from V2</h2><ul>
    <li>Brick chosen: cells side by side under the board.</li>
    <li>Walls: sides 5 mm (the side screws live inside them), ends 3 mm. Outside is now 82.5 x 49.2 x 34.2 mm.</li>
    <li>8 closure screws: 4 in the corners of the cell end bays, 2 in each side wall.</li>
    <li>Two-step lip all round, 0.15 mm clearance.</li>
    <li>Clamp: wide rails, a 4-sided key slot, and 2 screws per rail (4 in total).</li>
  </ul></div>
  <div class="box"><h2>Check with you</h2><ul>
    <li>The side screws sit in the 5 mm walls. Their heads need small spot-faces that just clip the 4 mm bottom edge radius. Is that OK, or would you rather they go in from the top?</li>
    <li>I went with key + 2 screws per rail. The alternative is 2 screws at each end (8 clamp screws) and no key. Key + 2 is my pick: fewer screws, the same stiffness, and quicker to fit.</li>
    <li>Top skin over the screen is 2 mm (thicker narrows the viewing angle). The floor is 3 mm.</li>
  </ul></div>
</section>
</main>
<script id="v2data" type="application/json">{json.dumps(D, separators=(',', ':'))}</script>
<script>{js}</script>'''
open('t096_v21.html', 'w').write(html)
print(len(html) // 1024, 'KB')
