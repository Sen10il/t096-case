import json
D = json.load(open('c15.json'))
data = json.dumps(D, separators=(',', ':'))
cards = []
for i, c in enumerate(D['concepts']):
    L, W, H = c['m']['size']
    notes = ''.join(f'<li>{n}</li>' for n in c['notes'])
    cards.append(f'''<article class="card" id="{c['key']}">
  <header><span class="cid">C-{i+1:02d}</span><h2>{c['name']}</h2><span class="size">{L} x {W} x {H} mm</span></header>
  <p class="line">{c['line']}</p>
  <div class="views">
    <figure class="hero"><canvas data-i="{i}" data-v="iso1" aria-label="{c['name']} isometric view, drag to rotate"></canvas><figcaption>Isometric, USB end. Drag to rotate, double-click to reset.</figcaption></figure>
    <figure class="iso2"><canvas data-i="{i}" data-v="iso2" aria-label="{c['name']} rear isometric with full whip"></canvas><figcaption>Isometric, rear, with the full 20 cm whip</figcaption></figure>
    <figure><canvas data-i="{i}" data-v="top" aria-label="{c['name']} top view"></canvas><figcaption>Top</figcaption></figure>
    <figure><canvas data-i="{i}" data-v="side" aria-label="{c['name']} side view"></canvas><figcaption>Side</figcaption></figure>
    <figure><canvas data-i="{i}" data-v="end" aria-label="{c['name']} end view"></canvas><figcaption>End (USB-C)</figcaption></figure>
  </div>
  <ul class="notes">{notes}</ul>
</article>''')

html = f'''<title>T096 Single-Cell Concepts</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* layout: field-manual sheet. One card per concept: big draggable isometric, full-whip isometric, then top / side / end strip */
:root{{
  --ground:#121412; --panel:#1b1e1b; --line:#2e332e; --ink:#e9ebe6; --muted:#9aa197; --hivis:#ff7a1a; --studio:#d7d9d3;
  --display:"Saira Condensed","Arial Narrow",sans-serif; --body:"IBM Plex Sans",system-ui,sans-serif; --mono:"IBM Plex Mono",ui-monospace,monospace;
  color-scheme:dark;
}}
body{{background:var(--ground);color:var(--ink);font-family:var(--body);font-size:15px;line-height:1.55;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:28px 48px}}
main{{max-width:1180px;margin:0 auto;display:grid;gap:28px}}
.intro{{display:grid;gap:10px;max-width:72ch}}
.eyebrow{{font-family:var(--mono);font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;color:var(--hivis);margin:0}}
h1{{font-family:var(--display);font-weight:700;font-size:clamp(2rem,5vw,3.1rem);line-height:1;margin:0;letter-spacing:.01em;text-wrap:balance}}
.intro p{{margin:0;color:var(--muted)}}
.spec{{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}}
.spec li{{font-family:var(--mono);font-size:.8rem;border:1px solid var(--line);padding:4px 8px;border-radius:3px;color:var(--ink)}}
.jump{{display:flex;flex-wrap:wrap;gap:6px}}
.jump a{{font-family:var(--mono);font-size:.8rem;color:var(--ink);text-decoration:none;border-bottom:1px solid var(--line);padding:2px 4px}}
.jump a:hover,.jump a:focus-visible{{color:var(--hivis);border-color:var(--hivis);outline:none}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:4px;padding:18px;display:grid;gap:12px;scroll-margin-top:16px}}
.card header{{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}}
.cid{{font-family:var(--mono);font-size:.8rem;color:var(--hivis);letter-spacing:.08em}}
h2{{font-family:var(--display);font-weight:600;font-size:1.9rem;line-height:1;margin:0;letter-spacing:.02em;text-transform:uppercase}}
.size{{font-family:var(--mono);font-size:.8rem;color:var(--muted);margin-left:auto;font-variant-numeric:tabular-nums}}
.line{{margin:0;color:var(--ink);max-width:70ch}}
.views{{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px}}
.views figure{{margin:0;display:grid;gap:4px;min-width:0;grid-column:span 2}}
.views .hero{{grid-column:span 4;grid-row:span 2}}
.views .iso2{{grid-row:span 2}}
canvas{{display:block;width:100%;background:var(--studio);border-radius:3px;touch-action:pan-y}}
.hero canvas{{aspect-ratio:16/10;cursor:grab}}
.iso2 canvas{{aspect-ratio:4/5.2}}
.views figure:not(.hero):not(.iso2) canvas{{aspect-ratio:16/9}}
figcaption{{font-family:var(--mono);font-size:.72rem;color:var(--muted)}}
.notes{{margin:0;padding-left:1.1em;color:var(--muted);display:grid;gap:2px}}
.foot{{color:var(--muted);max-width:72ch;display:grid;gap:8px}}
.foot h2{{font-size:1.4rem;color:var(--ink)}}
@media (max-width:760px){{
  .views{{grid-template-columns:repeat(2,minmax(0,1fr))}}
  .views .hero{{grid-column:span 2;grid-row:auto}}
  .views .iso2{{grid-column:span 2;grid-row:auto}}
  .iso2 canvas{{aspect-ratio:16/10;height:auto}}
  .views figure{{grid-column:span 1}}
  .views figure:last-child{{grid-column:span 2}}
}}
</style>
<main>
<section class="intro">
  <p class="eyebrow">SN2613 follow-on · concept sheet · 5 Dec 2026</p>
  <h1>Heltec T096, one 21700, black PCTG</h1>
  <p>Fifteen sleek directions for a single-cell T096 case. Each shows the board on top with the screen and two keys, one 21700 underneath, the USB-C at one end, and the same Gizont 20 cm SMA whip. Accent parts are orange, coyote tan or OD green, printed in TPU or PCTG.</p>
  <ul class="spec"><li>T096 52 x 25.4 x 10.3</li><li>1 x 21700, 21.7 x 70.5</li><li>Gizont whip ~204 mm, 10 mm ferrule</li><li>Sizes exclude the whip</li></ul>
  <nav class="jump" aria-label="Concepts">{''.join(f'<a href="#{c["key"]}">C-{i+1:02d} {c["name"]}</a>' for i, c in enumerate(D['concepts']))}</nav>
</section>
{''.join(cards)}
<section class="foot">
  <h2>What these are</h2>
  <p>Shape studies, not engineered parts. They're drawn around the real board, cell and whip sizes, but the walls, split line, screws and board retention aren't modelled yet. Pick two or three and I'll build them properly in Onshape, using the same parametric feature tree as the dual-cell case.</p>
  <p>Black PCTG shows layer lines on curved surfaces, so the smooth shapes (Torpedo, Pod, Capsule, Halo) look best printed on their side or lightly sanded. The faceted ones (Shard, Stealth, Keel) hide layer lines well.</p>
</section>
</main>
<script id="c15" type="application/json">{data}</script>
<script>
(function () {{
  var D = JSON.parse(document.getElementById('c15').textContent), PAL = D.pal, GLOW = {{}};
  D.glow.forEach(function (g) {{ GLOW[g] = 1; }});
  var RGB = PAL.map(function (h) {{ return [parseInt(h.substr(1, 2), 16), parseInt(h.substr(3, 2), 16), parseInt(h.substr(5, 2), 16)]; }});
  function nrm(v) {{ var l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }}
  function crs(a, b) {{ return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }}
  function dt(a, b) {{ return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }}
  var MESH = D.concepts.map(function (c) {{
    return c.m.p.map(function (p, i) {{
      var pts = []; for (var k = 0; k < p.length; k += 3) pts.push([p[k] / 10, p[k + 1] / 10, p[k + 2] / 10]);
      var n = [0, 0, 0], ce = [0, 0, 0];
      for (var j = 0; j < pts.length; j++) {{
        var a = pts[j], b = pts[(j + 1) % pts.length];
        n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1]);
        ce[0] += a[0]; ce[1] += a[1]; ce[2] += a[2];
      }}
      return {{ p: pts, n: nrm(n), c: [ce[0] / pts.length, ce[1] / pts.length, ce[2] / pts.length], col: c.m.c[i], ant: c.m.a[i] }};
    }});
  }});
  var LIGHT = nrm([-0.35, -0.55, 1]), FILL = nrm([0.6, 0.5, 0.2]);
  function camFrom(v, up) {{ var V = nrm(v), F = [-V[0], -V[1], -V[2]], R = nrm(crs(F, up || [0, 0, 1])), U = crs(R, F); return {{ V: V, R: R, U: U }}; }}
  function camAz(az, el) {{ return camFrom([Math.cos(el) * Math.cos(az), Math.cos(el) * Math.sin(az), Math.sin(el)]); }}
  var VIEWS = {{
    iso1: function () {{ return camAz(-2.2, 0.55); }},
    iso2: function () {{ return camFrom([0.62, 0.72, 0.42]); }},
    top: function () {{ return camFrom([0, 0, 1], [0, 1, 0]); }},
    side: function () {{ return camFrom([0, -1, 0]); }},
    end: function () {{ return camFrom([-1, 0, 0]); }}
  }};
  function draw(cv, mesh, cam, withAnt) {{
    var dpr = Math.min(window.devicePixelRatio || 1, 2), w = cv.clientWidth, h = cv.clientHeight;
    if (!w || !h) return;
    cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
    var g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    var grd = g.createLinearGradient(0, 0, 0, h); grd.addColorStop(0, '#e4e6e1'); grd.addColorStop(1, '#c3c6bf');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    var H = nrm([LIGHT[0] + cam.V[0], LIGHT[1] + cam.V[1], LIGHT[2] + cam.V[2]]);
    var vis = [], x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (var i = 0; i < mesh.length; i++) {{
      var f = mesh[i];
      var fit = withAnt || !f.ant;
      for (var j = 0; j < f.p.length && fit; j++) {{
        var sx = dt(f.p[j], cam.R), sy = -dt(f.p[j], cam.U);
        if (sx < x0) x0 = sx; if (sx > x1) x1 = sx; if (sy < y0) y0 = sy; if (sy > y1) y1 = sy;
      }}
      if (dt(f.n, cam.V) > 1e-4) vis.push(f);
    }}
    vis.sort(function (a, b) {{ return dt(a.c, cam.V) - dt(b.c, cam.V); }});
    var pad = 0.1, s = Math.min(w * (1 - 2 * pad) / (x1 - x0), h * (1 - 2 * pad) / (y1 - y0));
    var ox = (w - s * (x1 - x0)) / 2 - s * x0, oy = (h - s * (y1 - y0)) / 2 - s * y0;
    g.fillStyle = 'rgba(0,0,0,0.14)'; g.beginPath();
    g.ellipse(w / 2, Math.min(h - 8, oy + s * y1 + 6), s * (x1 - x0) * 0.42, 7, 0, 0, Math.PI * 2); g.fill();
    g.lineJoin = 'round';
    for (var k = 0; k < vis.length; k++) {{
      var f2 = vis[k], base = RGB[f2.col], rgb;
      if (GLOW[f2.col]) rgb = base;
      else {{
        var d = Math.max(0, dt(f2.n, LIGHT)), fl = Math.max(0, dt(f2.n, FILL)) * 0.25;
        var sp = Math.pow(Math.max(0, dt(f2.n, H)), 28) * 110;
        var lit = 0.38 + 0.62 * d + fl;
        rgb = [Math.min(255, base[0] * lit + sp + 10), Math.min(255, base[1] * lit + sp + 10), Math.min(255, base[2] * lit + sp + 10)];
      }}
      var col = 'rgb(' + (rgb[0] | 0) + ',' + (rgb[1] | 0) + ',' + (rgb[2] | 0) + ')';
      g.fillStyle = col; g.strokeStyle = col; g.lineWidth = 0.6; g.beginPath();
      for (var m = 0; m < f2.p.length; m++) {{
        var X = ox + s * dt(f2.p[m], cam.R), Y = oy - s * dt(f2.p[m], cam.U);
        if (m) g.lineTo(X, Y); else g.moveTo(X, Y);
      }}
      g.closePath(); g.fill(); g.stroke();
    }}
  }}
  var cvs = Array.prototype.slice.call(document.querySelectorAll('canvas[data-v]'));
  var state = {{}};
  function render(cv) {{
    var i = +cv.dataset.i, v = cv.dataset.v, st = state[i];
    var cam = v === 'iso1' && st ? camAz(st.az, st.el) : VIEWS[v]();
    draw(cv, MESH[i], cam, v === 'iso2');
  }}
  function renderAll() {{ cvs.forEach(render); }}
  cvs.filter(function (c) {{ return c.dataset.v === 'iso1'; }}).forEach(function (cv) {{
    var i = +cv.dataset.i, drag = null;
    cv.addEventListener('pointerdown', function (e) {{
      var st = state[i] || {{ az: -2.2, el: 0.55 }}; state[i] = st;
      drag = {{ x: e.clientX, y: e.clientY, az: st.az, el: st.el }}; cv.setPointerCapture(e.pointerId); cv.style.cursor = 'grabbing';
    }});
    cv.addEventListener('pointermove', function (e) {{
      if (!drag) return;
      var st = state[i]; st.az = drag.az - (e.clientX - drag.x) * 0.012;
      st.el = Math.max(-1.4, Math.min(1.45, drag.el + (e.clientY - drag.y) * 0.01)); render(cv);
    }});
    function end() {{ drag = null; cv.style.cursor = 'grab'; }}
    cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);
    cv.addEventListener('dblclick', function () {{ delete state[i]; render(cv); }});
  }});
  renderAll();
  var t; window.addEventListener('resize', function () {{ clearTimeout(t); t = setTimeout(renderAll, 120); }});
}})();
</script>'''
open('t096_concepts.html', 'w').write(html)
print(len(html) // 1024, 'KB')
