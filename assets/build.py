"""Build lessons and reference sheets with the explain-html renderer.

The look (CSS, light/dark theme, KaTeX, quiz) comes from
~/.claude/skills/explain-html/render.py. This wrapper only adds what the
renderer lacks: numeric answer inputs (assets/check.js), Portuguese UI strings, the
pen layer from ~/.claude/skills/explain-html-ink/ink.js and the post-it notes layer
(~/.claude/skills/explain-html/add_notes.py).

Usage from a lesson source:  from build import build, prior_post, mc, quote
"""
import html
import importlib.util
import random
import re
import subprocess
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent
SKILLS = Path.home() / ".claude" / "skills"
RENDER = SKILLS / "explain-html" / "render.py"
# Pen layer from explain-html-ink: strokes saved in the artifact db (collection "ink").
INK_JS = SKILLS / "explain-html-ink" / "ink.js"
# Post-it notes layer from explain-html: notes saved in the artifact db (collection "notes").
ADD_NOTES = SKILLS / "explain-html" / "add_notes.py"

# The site: every lesson, in MIT reading order, grouped by part. The top menu, the prev/next links and
# the home page (index.html) all come from this list, so a new lesson only needs a line here.
# (number, file stem, title, sources)
PARTS = [
    ("MLE", [
        ("0000", "0000-mle", "Máxima verossimilhança (MLE)", "MIT10, LMLE 6–10"),
    ]),
    ("Inferência bayesiana", [
        ("0001", "0001-tabela-de-atualizacao-bayesiana", "Tabela de atualização bayesiana", "MIT11, L03 Q1.1"),
        ("0002", "0002-probabilidade-preditiva", "Probabilidade preditiva", "MIT12, L03 Q1.2–1.3"),
        ("0003", "0003-prior-continua", "Prior contínua e MAP", "MIT13, L03 Q2"),
        ("0004", "0004-likelihood-continua", "Likelihood contínua", "MIT14, L03 Q3"),
        ("0005", "0005-priors-conjugadas", "Priors conjugadas", "MIT15, MIT14 §6, L03 Q4, P2-23.2 Q4.1"),
        ("0006", "0006-intervalos-de-probabilidade", "Intervalos de probabilidade", "MIT16, MEX2 13(c–d), P2-23.2 Q4.6"),
    ]),
    ("Testes de hipóteses", [
        ("0007", "0007-testes-de-hipoteses", "Testes de hipóteses (NHST)", "MIT17, L04 (MPS08 3), P2-23.2 Q4.4–4.5"),
        ("0007T", "0007-treino-teste-z", "Treino: teste z", "0007, MEX2 1 e 17"),
        ("0008", "0008-teste-t", "Teste t", "MIT18, P2-23.2 Q3, MEX2 18"),
    ]),
]
LESSONS = [les for _, group in PARTS for les in group]

_spec = importlib.util.spec_from_file_location("render", RENDER)
render = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(render)

# Numeric inputs reuse the renderer's tokens, so they follow the light/dark theme.
EXTRA_CSS = """
  .check-group { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 1.2rem 1.5rem; margin: 1.2rem 0; }
  .check-group input { font: inherit; font-size: .92rem; width: 6rem; padding: .25rem .4rem; text-align: right;
    color: var(--fg); background: var(--bg); border: 1px solid var(--border); border-radius: 5px; }
  .check-group input.right { background: var(--ok-bg); border-color: var(--ok-border); }
  .check-group input.wrong { background: var(--bad-bg); border-color: var(--bad-border); }
  .check-group button.check { font-family: inherit; font-size: .95rem; padding: .45rem 1.1rem; margin-top: .6rem; cursor: pointer;
    color: var(--fg); background: var(--surface); border: 1px solid var(--accent); border-radius: 6px; }
  .check-group button.check:hover { background: var(--hover); }
  .check-group td, .check-group th { text-align: right; }
  .check-group td:first-child, .check-group th:first-child { text-align: left; }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
  td.hl { color: var(--accent); font-weight: 700; }
  body { font-size: 18px; }
  blockquote.src { margin: 1.2rem 0; padding: .8rem 1.2rem; background: var(--surface); border: 1px solid var(--border);
    border-left: 4px solid var(--muted); border-radius: 0 6px 6px 0; font-size: .95em; }
  blockquote.src > :first-child { margin-top: 0; }
  blockquote.src footer { margin-top: .6rem; font-size: .8rem; color: var(--muted); font-family: sans-serif; }
  blockquote.src footer::before { content: "\\2014  "; }
  blockquote.src table { font-size: .85rem; }
  .check-group button.reveal { border-color: var(--border); color: var(--muted); margin-left: .5rem; }
  .check-group input.revealed { border-style: dashed; color: var(--muted); }
  table.bayes-auto td.num { color: var(--muted); font-variant-numeric: tabular-nums; white-space: nowrap; }
  table.bayes-auto .pd { font-weight: 700; white-space: nowrap; }
  /* Block diagram (renderer's .flow/.box/.arrow): .box.plain is the box outside the family, small is its role. */
  .flow .box.plain { border-color: var(--border); background: var(--surface); }
  .flow .box small { display: block; font-family: sans-serif; font-size: .72rem; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }
  .flow-note { text-align: center; font-size: .9em; color: var(--muted); margin-top: .2rem; }
  html { scroll-behavior: smooth; }
  h2[id], h3[id] { scroll-margin-top: 1rem; }
  /* In-page links are frequent, so they stay quiet: text color, dotted underline, accent only on hover. */
  a[href^="#"]:not(.toc a) { color: inherit; text-decoration: underline dotted var(--muted); text-underline-offset: 3px; }
  a[href^="#"]:not(.toc a):hover { color: var(--accent); text-decoration-color: var(--accent); }
  .quiz-ref { font-size: .8rem; color: var(--muted); margin: -.4rem 0 .6rem; }
  .quiz-ref a[href^="#"] { color: var(--muted); }
  /* Formulas never break inside a table cell; a table too wide for the screen scrolls in its own box (.tw, added in build()). */
  td .katex, th .katex { white-space: nowrap; }
  .tw { overflow-x: auto; margin: 1rem 0; } .tw > table { margin: 0; }
  blockquote.src td, blockquote.src th { white-space: nowrap; padding: .4rem .55rem; }
  /* Exercise tables: cells never wrap on their own (an input must not drop below its symbol); line breaks are written as <br>. */
  .check-group td, .check-group th { white-space: nowrap; padding: .4rem .55rem; }
  /* A letter that check.js replaces by the value from an earlier item once that item is right. */
  [data-show] { font-family: KaTeX_Math, serif; font-style: italic; }
  [data-show].shown { font-family: inherit; font-style: normal; color: var(--accent); font-weight: 700; }
  /* "Na prova:" pointer from an explanation to the formula to use. */
  /* Lists whose items are long explanations get room between items. */
  ul.spaced > li, ol.spaced > li { margin-bottom: .7rem; }
  p.uso { font-size: .9rem; color: var(--muted); border-left: 3px solid var(--accent); padding-left: .7rem; }
  details { margin: .5rem 0; } summary { cursor: pointer; color: var(--accent); }
  nav.crumbs { font-size: .85rem; color: var(--muted); }
  /* Site menu (site_nav): home link, lesson picker, prev/next. */
  nav.site { display: flex; flex-wrap: wrap; align-items: center; gap: .4rem 1.1rem; font-size: .95rem;
    padding-bottom: .7rem; margin-bottom: 1.2rem; border-bottom: 1px solid var(--border); position: relative; z-index: 5; }
  /* The saved pen strokes were shifted for a 105.45px h1 offset: keep the menu that tall (measured, body 868px). */
  nav.site { padding-bottom: calc(.7rem - 5.99px); }
  nav.site a { color: var(--accent); text-decoration: none; }
  nav.site a:hover { text-decoration: underline; text-underline-offset: 3px; }
  nav.site .home { font-weight: 700; font-variant: small-caps; letter-spacing: .06em; font-size: 1.05rem; }
  nav.site details { position: relative; }
  nav.site summary { list-style: none; cursor: pointer; color: var(--fg); padding: .15rem .3rem .15rem .1rem;
    border-bottom: 1px dotted var(--muted); }
  nav.site summary::-webkit-details-marker { display: none; }
  nav.site summary::after { content: ""; display: inline-block; width: .38em; height: .38em; margin: 0 0 .2em .55em;
    border-right: 1.5px solid var(--muted); border-bottom: 1.5px solid var(--muted); transform: rotate(45deg); transition: transform .15s; }
  nav.site details[open] summary::after { transform: translateY(.22em) rotate(-135deg); }
  nav.site summary:hover, nav.site details[open] summary { border-bottom-color: var(--accent); }
  nav.site .menu { position: absolute; left: 0; top: calc(100% + .4rem); min-width: min(25rem, 86vw); padding: .4rem 0 .6rem;
    background: var(--bg); border: 1px solid var(--border); border-radius: 8px; box-shadow: 0 6px 20px rgb(0 0 0 / .15); }
  nav.site .menu .part { margin: .6rem 1rem .25rem; font: 700 .7rem sans-serif; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }
  nav.site .menu a { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; padding: .3rem 1rem; color: var(--fg); }
  nav.site .menu a small { font-size: .82em; font-style: italic; color: var(--muted); white-space: nowrap; }
  nav.site .menu a:hover, nav.site .menu a[aria-current] { background: var(--surface); text-decoration: none; }
  nav.site .menu a[aria-current] { color: var(--accent); }
  nav.site .pn { margin-left: auto; margin-right: 2.6rem; display: flex; gap: 1.1rem; }  /* clear of the theme toggle */
  nav.crumbs a { color: var(--accent); }
  /* Two live plots stacked: the renderer's svg.plot draws one curve, so a second svg (same axes) goes on top. */
  .plot-stack { position: relative; }
  .plot-stack > svg.plot + svg.plot { position: absolute; inset: 0; background: none; border-color: transparent; }
  .plot-stack > svg.plot + svg.plot .grid, .plot-stack > svg.plot + svg.plot text { display: none; }
  svg.plot.second .plot-line { stroke: var(--muted); stroke-dasharray: 6 5; }
  svg.plot.second .plot-area { fill: var(--muted); }
  /* A narrow data-shade band used as a marker for the slider's value. */
  svg.plot.marker .plot-area { opacity: .75; }
  .controls button.reset { font: .8rem sans-serif; margin: .4rem 0 .1rem; padding: .3rem .8rem; cursor: pointer; color: var(--muted);
    background: none; border: 1px solid var(--border); border-radius: 6px; }
  .controls button.reset:hover { color: var(--accent); border-color: var(--accent); }
  svg.plot text.axis-label { font-size: 12px; font-style: italic; fill: var(--fg); }
  svg.plot text.legend-text { font-size: 12px; fill: var(--fg); }
  svg.plot .legend-line { stroke: var(--accent); stroke-width: 2.2; }
  svg.plot .legend-line.second { stroke: var(--muted); stroke-dasharray: 6 5; }
  .plot-key { font-family: sans-serif; font-size: .8rem; color: var(--muted); margin: .3rem 0 0; }
  .plot-key b { color: var(--accent); }
"""

# Functions the sliders' expressions can call (data-fn, data-expr, \\live). In <head>, so they
# exist before the renderer's script draws the plots.
LIVE_JS = """
function fact(n) { var r = 1; for (var i = 2; i <= n; i++) r *= i; return r; }
function beta(x, a, b) { return fact(a + b - 1) / (fact(a - 1) * fact(b - 1)) * Math.pow(x, a - 1) * Math.pow(1 - x, b - 1); }
function normal(x, m, v) { return Math.exp(-(x - m) * (x - m) / (2 * v)) / Math.sqrt(2 * Math.PI * v); }
"""


def slider(var, label, lo, hi, step, value, show=None):
    """One slider row for a .controls box: input[data-var] plus its readout (show: JS expr, default var)."""
    return (f'<label class="control"><span>{label}</span> <input type="range" data-var="{var}" min="{lo}" max="{hi}" '
            f'step="{step}" value="{value}"> <output data-expr="{show or var}"></output></label>')


def quote(body, source, lang="en"):
    """Verbatim excerpt from a source (MIT notes, lists). body is HTML; keep the original wording."""
    return f'<blockquote class="src" lang="{lang}">{body}<footer>{source}</footer></blockquote>'


def _br(x, d=2):
    """Number with a decimal point (the course writes 0.2, never 0,2)."""
    return f"{x:.{d}f}"


def prior_post(rows, caption="", top=None):
    """Slope chart: prior (left) to posterior (right), one line per hypothesis.
    rows: [(label, prior, posterior)]. Each right label shows the factor posterior/prior,
    which equals likelihood / P(D). Lines that go up use the accent color."""
    vals = [v for _, p, q in rows for v in (p, q)]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.08
    lo, top = lo - pad, (top or hi + pad)  # slope charts encode position, so the axis need not start at 0
    W, H, X0, X1, Y0, Y1 = 560, 320, 170, 380, 45, 300
    y = lambda v: Y1 - (Y1 - Y0) * (v - lo) / (top - lo)  # noqa: E731
    parts = [
        f'<line x1="{X0}" y1="{Y0-10}" x2="{X0}" y2="{Y1}" stroke="var(--border)" stroke-width="2"/>',
        f'<line x1="{X1}" y1="{Y0-10}" x2="{X1}" y2="{Y1}" stroke="var(--border)" stroke-width="2"/>',
        f'<text x="{X0}" y="{Y0-18}" text-anchor="middle" fill="var(--muted)" font-size="14">prior</text>',
        f'<text x="{X1}" y="{Y0-18}" text-anchor="middle" fill="var(--muted)" font-size="14">posterior</text>',
    ]
    left = {}
    for label, p, q in rows:
        up = q > p
        color = "var(--accent)" if up else "var(--muted)"
        tip = f"{label}: {_br(p)} → {_br(q, 3)} (× {_br(q/p)})"
        parts.append(f'<g><title>{tip}</title>'
                     f'<line x1="{X0}" y1="{y(p):.1f}" x2="{X1}" y2="{y(q):.1f}" stroke="{color}" stroke-width="2.5"/>'
                     f'<circle cx="{X0}" cy="{y(p):.1f}" r="5" fill="{color}"/><circle cx="{X1}" cy="{y(q):.1f}" r="5" fill="{color}"/>'
                     f'<text x="{X1+12}" y="{y(q)+4.5:.1f}" fill="var(--fg)" font-size="16"><tspan font-weight="700">{label}</tspan> {_br(q, 3)}'
                     f'<tspan fill="var(--muted)" font-size="13">  × {_br(q/p)}</tspan></text></g>')
        left.setdefault(round(p, 6), []).append(label)
    for p, labels in left.items():
        parts.append(f'<text x="{X0-12}" y="{y(p)+4.5:.1f}" text-anchor="end" fill="var(--fg)" font-size="16">'
                     f'<tspan font-weight="700">{", ".join(labels)}</tspan> {_br(p)}</text>')
    svg = f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" style="max-width:{W}px;display:block;margin:auto;font-family:Georgia,serif">{"".join(parts)}</svg>'
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure><div class="diagram">{svg}</div>{cap}</figure>'


def _g(x, d=3):
    """Number without trailing zeros (0.4, 0.005, 0.199)."""
    return f"{round(x, d):g}"


def bayes_square(cols, caption="", display=None, post=True, wlabel="prior", total="P(D)", live=None):
    """3Blue1Brown's Bayes square: column width = prior, shaded height = likelihood,
    shaded area = Bayes numerator, total shaded = P(D), posterior = share of the shaded area.
    cols: [(label, prior, likelihood)], drawn to scale by default.
    display: [(width, height)] to draw out of scale (e.g. a 0.5% prior). The shaded areas must keep
    the true proportions, so the posterior bar stays honest; this is asserted.
    post: draw the posterior bar (the shaded pieces laid side by side).
    wlabel / total: names for the widths and the shaded total (e.g. a posterior predictive).
    live: (prior0, lik0, lik1) JS expressions in the slider variables, for two columns: SQUARE_JS
    redraws the square and the bar as the sliders move (prior1 = 1 - prior0)."""
    num = [p * lk for _, p, lk in cols]
    tot = sum(num)
    shape = display or [(p, lk) for _, p, lk in cols]
    dtot = sum(w * h for w, h in shape)
    assert all(abs(w * h / dtot - n / tot) < .005 for (w, h), n in zip(shape, num)), "display distorts the posterior"
    S, X0, Y0 = 250, 66, 24
    ops = [.85, .5, .3, .7, .4]
    W, H = (560 if post else S + 2 * X0), Y0 + S + 74
    parts, x = [], X0
    for i, ((label, p, lk), (w, h)) in enumerate(zip(cols, shape)):
        cw, ch = w * S, h * S
        top = Y0 + S - ch
        inside = h > .85 and cw > 40
        ly = top + 16 if inside else (Y0 - 6 if top - 6 < Y0 + 12 else top - 6)
        parts.append(f'<g><title class="sq-tt">{label}: prior {_g(p, 3)} × likelihood {_g(lk, 3)} = {_g(p*lk, 4)}</title>'
                     f'<rect x="{x:.1f}" y="{Y0}" width="{cw:.1f}" height="{S}" fill="none" stroke="var(--border)" stroke-width="1.5" class="sq-o"/>'
                     f'<rect x="{x:.1f}" y="{top:.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="var(--accent)" fill-opacity="{ops[i % 5]}" class="sq-f"/>'
                     f'<text x="{x+cw/2:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="13" '
                     f'fill="var(--fg)" class="sq-l">{_g(lk, 3)}</text>'
                     f'<text x="{x+cw/2:.1f}" y="{Y0+S+18}" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)" class="sq-n">{label}</text>'
                     f'<text x="{x+cw/2:.1f}" y="{Y0+S+35}" text-anchor="middle" font-size="13" fill="var(--muted)" class="sq-p">{_g(p, 3)}</text></g>')
        x += cw
    parts.append(f'<text x="{X0+S/2}" y="{Y0+S+60}" text-anchor="middle" font-size="14" fill="var(--fg)" class="sq-t" data-pre="área pintada = {total} = ">'
                 f'área pintada = {total} = {_g(tot, 5)}</text>'
                 f'<text x="{X0-8}" y="{Y0+S+35}" text-anchor="end" font-size="12" fill="var(--muted)">{wlabel}</text>')
    if post:
        BX, BW, BY = 356, 190, 120
        parts.append(f'<text x="{BX}" y="{BY-14}" font-size="14" fill="var(--muted)">só a área pintada, juntada:</text>')
        bx = BX
        for i, ((label, *_), n) in enumerate(zip(cols, num)):
            sw = BW * n / tot
            parts.append(f'<rect x="{bx:.1f}" y="{BY}" width="{sw:.1f}" height="34" fill="var(--accent)" fill-opacity="{ops[i % 5]}" stroke="var(--surface)" class="sq-b"/>'
                         f'<text x="{bx+sw/2:.1f}" y="{BY+52}" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)" class="sq-bn">{label}</text>'
                         f'<text x="{bx+sw/2:.1f}" y="{BY+69}" text-anchor="middle" font-size="13" fill="var(--fg)" class="sq-bp">{_g(n/tot, 3)}</text>')
            bx += sw
        parts.append(f'<text x="{BX}" y="{BY+94}" font-size="14" fill="var(--muted)">fatia de cada um = posterior</text>')
    svg = f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" style="max-width:{W}px;display:block;margin:auto;font-family:Georgia,serif">{"".join(parts)}</svg>'
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    data = f' data-square="{html.escape(";".join(live))}"' if live else ""
    return f'<figure{data}><div class="diagram">{svg}</div>{cap}</figure>'


# Axis labels and legend for the renderer's svg.plot: data-xlabel / data-ylabel, and data-legend
# ("posterior|prior") on the first plot of a .plot-stack, one entry per stacked plot, drawn in the
# top-right corner with each plot's line style. The renderer draws in a 400x240 box (plot area
# x 40..388, y 12..212), so the viewBox grows on both sides and down to make room; every plot of
# a .plot-stack gets the same viewBox, or the stacked curves would stop lining up.
AXIS_JS = """
document.querySelectorAll('svg.plot[data-xlabel], svg.plot[data-ylabel], svg.plot[data-legend]').forEach(function (svg) {
  var NS = 'http://www.w3.org/2000/svg', stack = svg.closest('.plot-stack');
  var plots = stack ? [].slice.call(stack.querySelectorAll('svg.plot')) : [svg];
  plots.forEach(function (s) { s.setAttribute('viewBox', '-10 0 420 256'); });
  function el(tag, attrs, text) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return svg.appendChild(e);
  }
  if (svg.dataset.xlabel) el('text', { x: 214, y: 250, 'text-anchor': 'middle', class: 'axis-label' }, svg.dataset.xlabel);
  if (svg.dataset.ylabel) el('text', { x: 4, y: 112, 'text-anchor': 'middle', class: 'axis-label', transform: 'rotate(-90 4 112)' }, svg.dataset.ylabel);
  (svg.dataset.legend || '').split('|').filter(Boolean).forEach(function (name, i) {
    var y = 26 + i * 17, second = plots[i] && plots[i].classList.contains('second');
    el('line', { x1: 268, x2: 290, y1: y - 4, y2: y - 4, class: 'legend-line' + (second ? ' second' : '') });
    el('text', { x: 296, y: y, class: 'legend-text' }, name);
  });
});
"""


# Keep the reader's place across republishes: each republish reloads the artifact on index.html, so
# every page saves {page, scroll} and index.html sends the reader back if that was under 15 min ago.
# Clicking the "probest" home link forgets the place, so going home on purpose still works.
# ponytail: plain scrollY, so an edit above the reader shifts the spot a little; anchor to the nearest h2/h3 if that bothers.
PLACE_JS = """
(function () {
  var KEY = 'probest-place', page = location.pathname.split('/').pop() || '';
  var lesson = /^\\d{4}-.*\\.html$/.test(page), saved = null;
  try { saved = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
  var fresh = saved && Date.now() - saved.t < 15 * 60 * 1000;
  if (!lesson) {
    if (fresh) { location.replace(saved.page); return; }
  } else if (fresh && saved.page === page) {
    window.addEventListener('load', function () { window.scrollTo(0, saved.y); });
  }
  function save() {
    if (!lesson) return;
    try { localStorage.setItem(KEY, JSON.stringify({ page: page, y: window.scrollY, t: Date.now() })); } catch (e) {}
  }
  var timer;
  window.addEventListener('scroll', function () { clearTimeout(timer); timer = setTimeout(save, 300); });
  window.addEventListener('pagehide', save);
  save();
  document.addEventListener('click', function (e) {
    if (e.target.closest('a.home')) try { localStorage.removeItem(KEY); } catch (err) {}
  });
})();
"""

# Live Bayes square (bayes_square(live=...)): same layout constants as bayes_square. A prior under 10% is
# drawn 10% wide so the column shows, and both shaded areas scale by the same k, so the bar stays true.
SQUARE_JS = """
document.addEventListener('click', function (e) {
  var b = e.target.closest('.controls button.reset');
  if (b) b.closest('.controls').querySelectorAll('input[data-var]').forEach(function (i) {
    i.value = i.defaultValue; i.dispatchEvent(new Event('input', { bubbles: true }));
  });
});
document.querySelectorAll('figure[data-square]').forEach(function (fig) {
  var ex = fig.dataset.square.split(';').map(function (s) { return new Function('v', 'with (Math) { with (v) { return (' + s + '); } }'); });
  var q = function (c) { return [].slice.call(fig.querySelectorAll('.' + c)); };
  var g = function (x, d) { return String(+x.toFixed(d)); };
  var S = 250, X0 = 66, Y0 = 24, BX = 356, BW = 190, BY = 120;
  function draw() {
    var v = {};
    document.querySelectorAll('input[data-var]').forEach(function (i) { v[i.dataset.var] = parseFloat(i.value); });
    var p = [ex[0](v)], l = [ex[1](v), ex[2](v)];
    p.push(1 - p[0]);
    var n = [p[0] * l[0], p[1] * l[1]], tot = n[0] + n[1];
    var w = [Math.max(p[0], .1)]; w.push(1 - w[0]);
    var k = Math.min(w[0] / n[0], w[1] / n[1]), x = X0, bx = BX;
    [0, 1].forEach(function (i) {
      var cw = w[i] * S, h = k * n[i] / w[i], ch = h * S, top = Y0 + S - ch;
      var ly = h > .85 && cw > 40 ? top + 16 : (top - 6 < Y0 + 12 ? Y0 - 6 : top - 6);
      q('sq-o')[i].setAttribute('x', x); q('sq-o')[i].setAttribute('width', cw);
      var f = q('sq-f')[i]; f.setAttribute('x', x); f.setAttribute('width', cw); f.setAttribute('y', top); f.setAttribute('height', ch);
      var t = q('sq-l')[i]; t.setAttribute('x', x + cw / 2); t.setAttribute('y', ly); t.textContent = g(l[i], 3);
      q('sq-n')[i].setAttribute('x', x + cw / 2);
      t = q('sq-p')[i]; t.setAttribute('x', x + cw / 2); t.textContent = g(p[i], 3);
      q('sq-tt')[i].textContent = q('sq-n')[i].textContent + ': prior ' + g(p[i], 3) + ' × likelihood ' + g(l[i], 3) + ' = ' + g(n[i], 4);
      var sw = BW * n[i] / tot;
      f = q('sq-b')[i]; if (f) { f.setAttribute('x', bx); f.setAttribute('width', sw);
        q('sq-bn')[i].setAttribute('x', bx + sw / 2); t = q('sq-bp')[i]; t.setAttribute('x', bx + sw / 2); t.textContent = g(n[i] / tot, 3); }
      x += cw; bx += sw;
    });
    q('sq-t')[0].textContent = q('sq-t')[0].dataset.pre + g(tot, 5);
    // The caption says whether the drawing is to scale, and by how much both shaded areas were enlarged.
    var scaled = w[0] !== p[0], big = k > 1.05;
    fig.querySelectorAll('[data-sq-k]').forEach(function (e) {
      e.textContent = (scaled ? 'Fora de escala: com ' + g(100 * p[0], 1) + '% de largura, a faixa dos doentes quase não apareceria, então ela foi desenhada com 10%. ' : '')
        + (big ? 'As duas áreas pintadas foram ampliadas ' + g(k, 1) + ' vezes, por igual, então a proporção entre elas (e a barra da direita) é a verdadeira.'
               : 'O desenho está em escala: largura = prior, altura pintada = likelihood.');
    });
  }
  document.addEventListener('input', function (e) { if (e.target.matches('input[data-var]')) draw(); });
  draw();
});
"""


def pdf_plot(curves, caption="", ymax=None, shade=None, strip=None, marks=(), n=200, xlabel="θ", fills=(), xscale=1, xlo=0, ticks=None):
    """Density curves on [0, 1] (prior/posterior pdfs of a parameter).
    curves: [(label, fn, color, dashed, label_x[, label_y])]; the label sits on the curve at label_x,
    or at (label_x, label_y) in data units when the curve is crowded there.
    shade: (a, b, fn, text) fills the area under fn on [a, b] (a probability as area).
    strip: (x, width, fn, text) draws one thin bar of height fn(x) (the f(x) dx idea).
    marks: [(x, fn, text, color[, "ur"])] vertical dashed line from the axis to fn(x), labelled on top
    (e.g. where a posterior peaks); "ur" puts the label up-right of the point, clear of the lines through it.
    fills: [(fn, color, text, tx, ty[, "hatch"])] the whole area under fn, lightly filled (or hatched),
    with text at (tx, ty) (e.g. "área 1" inside each pdf).
    xscale, xlo: the axis shows [xlo, xlo + xscale] (tick labels only; fn and every x above stay in [0, 1]).
    ticks: tick labels in axis units (default: the quarters of the axis)."""
    W, H, X0, X1, Y0, Y1 = 560, 300, 48, 530, 28, 262
    top = ymax or max(fn(i / n) for _, fn, *_ in curves for i in range(n + 1)) * 1.12
    sx = lambda x: X0 + (X1 - X0) * x  # noqa: E731
    sy = lambda v: Y1 - (Y1 - Y0) * v / top  # noqa: E731
    parts = [f'<line x1="{X0}" y1="{Y1}" x2="{X1}" y2="{Y1}" stroke="var(--border)" stroke-width="1.5"/>',
             f'<line x1="{X0}" y1="{Y0-8}" x2="{X0}" y2="{Y1}" stroke="var(--border)" stroke-width="1.5"/>']
    for t in ([(v - xlo) / xscale for v in ticks] if ticks else (0, 0.25, 0.5, 0.75, 1)):
        parts.append(f'<text x="{sx(t):.1f}" y="{Y1+18}" text-anchor="middle" fill="var(--muted)" font-size="13">{xlo + t * xscale:g}</text>')
    step = 0.5 if top <= 2.6 else 1
    v = step
    for _ in range(int(top / step)):
        parts.append(f'<line x1="{X0-4}" y1="{sy(v):.1f}" x2="{X1}" y2="{sy(v):.1f}" stroke="var(--border)" stroke-width=".5" stroke-dasharray="2 4"/>'
                     f'<text x="{X0-8}" y="{sy(v)+4:.1f}" text-anchor="end" fill="var(--muted)" font-size="13">{v:g}</text>')
        v += step
    parts.append(f'<text x="{X1}" y="{Y1+36}" text-anchor="end" fill="var(--muted)" font-size="13" font-style="italic">{xlabel}</text>')
    if shade:
        a, b, fn, text = shade
        pts = " ".join(f"{sx(a + (b-a)*i/n):.1f},{sy(fn(a + (b-a)*i/n)):.1f}" for i in range(n + 1))
        parts.append(f'<polygon points="{sx(a):.1f},{Y1} {pts} {sx(b):.1f},{Y1}" fill="var(--accent)" fill-opacity=".18" stroke="none"/>'
                     f'<text x="{sx((a+b)/2):.1f}" y="{Y1-14}" text-anchor="middle" fill="var(--fg)" font-size="14">{text}</text>')
    for k, (fn, color, text, tx, ty, *style) in enumerate(fills):
        pts = " ".join(f"{sx(i/n):.1f},{sy(fn(i/n)):.1f}" for i in range(n + 1))
        paint = f'fill="{color}" fill-opacity=".14"'
        if style == ["hatch"]:  # diagonal lines, so an area that overlaps a filled one still reads as its own shape
            pid = f"hatch{k}-{abs(hash(color)) % 10**6}"
            parts.append(f'<defs><pattern id="{pid}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                         f'<line x1="0" y1="0" x2="0" y2="7" stroke="{color}" stroke-width="1.5" stroke-opacity=".55"/></pattern></defs>')
            paint = f'fill="url(#{pid})"'
        parts.append(f'<polygon points="{X0},{Y1} {pts} {X1},{Y1}" {paint} stroke="none"/>'
                     f'<text x="{sx(tx):.1f}" y="{sy(ty):.1f}" text-anchor="middle" fill="{color}" font-size="14">{text}</text>')
    if strip:
        x, w, fn, text = strip
        parts.append(f'<rect x="{sx(x-w/2):.1f}" y="{sy(fn(x)):.1f}" width="{sx(w)-X0:.1f}" height="{Y1-sy(fn(x)):.1f}" fill="var(--accent)" fill-opacity=".55"/>'
                     f'<text x="{sx(x)-10:.1f}" y="{sy(fn(x))-4:.1f}" text-anchor="end" fill="var(--fg)" font-size="14">{text}</text>')
    for label, fn, color, dashed, lx, *ly in curves:
        tx, ty = sx(lx) + 6, (sy(ly[0]) if ly else sy(fn(lx)) - 8)
        pts = " ".join(f"{sx(i/n):.1f},{sy(fn(i/n)):.1f}" for i in range(n + 1))
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.5"{dash}/>'
                     f'<text x="{tx:.1f}" y="{ty:.1f}" fill="{color}" font-size="15" font-weight="700">{label}</text>')
    for x, fn, text, color, *pos in marks:
        lx, ly, anchor = (sx(x) + 8, sy(fn(x)) - 8, "start") if pos == ["ur"] else (sx(x), sy(fn(x)) - 12, "middle")
        parts.append(f'<line x1="{sx(x):.1f}" y1="{Y1}" x2="{sx(x):.1f}" y2="{sy(fn(x)):.1f}" stroke="{color}" stroke-width="1.5" stroke-dasharray="3 3"/>'
                     f'<circle cx="{sx(x):.1f}" cy="{sy(fn(x)):.1f}" r="4.5" fill="{color}"/>'
                     f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" fill="{color}" font-size="13" font-weight="700">{text}</text>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" style="max-width:{W}px;display:block;margin:auto;'
           f'font-family:Georgia,serif">{"".join(parts)}</svg>')
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure><div class="diagram">{svg}</div>{cap}</figure>'


def bayes_table(rows, ok="", lik_header="likelihood", weight_header="prior",
                prod_header="numerador (automático)", total="\\(P(D)\\)", carry_weight=False,
                post_header="posterior"):
    """Fill-in table where each row multiplies two typed columns; check.js computes the
    product column and its sum live.
    Bayes update: weight = prior, product = numerator, sum = P(D), plus a typed posterior column.
    Predictive: weight = posterior, lik = P(next | H), sum = predictive probability; pass posterior None.
    rows: [(label, weight_answer, lik_answer, posterior_answer or None)], answers as "1/16" or "0.6847".
    carry_weight: the weight column comes from an earlier exercise, so a "Preencher anteriores"
    button (check.js) can fill it."""
    has_post = any(q is not None for *_, q in rows)
    wcls = "prior carry" if carry_weight else "prior"
    trs = "".join(
        f'<tr data-h><td>{label}</td>'
        f'<td><input class="{wcls}" data-answer="{p}" data-tol="0.003"></td>'
        f'<td><input class="lik" data-answer="{lk}" data-tol="0.0005"></td>'
        f'<td class="num"></td>'
        + (f'<td><input data-answer="{q}" data-tol="0.003"></td>' if has_post else "") + "</tr>"
        for label, p, lk, q in rows)
    post_th = f"<th>{post_header}</th>" if has_post else ""
    post_tot = "<th>1</th>" if has_post else ""
    return (f'<div class="check-group" data-ok="{html.escape(ok)}"><table class="bayes-auto">'
            f'<tr><th>hipótese</th><th>{weight_header}</th><th>{lik_header}</th><th>{prod_header}</th>{post_th}</tr>'
            f'{trs}<tr><th>total</th><th>1</th><th></th><th>{total} = <span class="pd"></span></th>{post_tot}</tr>'
            f'</table><button class="check">Verificar</button><div class="feedback"></div></div>')


# Runs after the renderer's quiz handler, which wrote the feedback as text: feedback that
# build() pre-rendered with KaTeX is shown as HTML instead.
QUIZ_MATH_JS = """
document.querySelectorAll('.quiz-opt').forEach(function (o) {
  if (!(o.dataset.feedback || '').includes('class="katex')) return;
  o.addEventListener('click', function () {
    var fb = o.nextElementSibling;
    if (fb && fb.classList.contains('feedback'))
      fb.innerHTML = (o.dataset.correct === 'true' ? '\\u2705 ' : '\\u274c ') + o.dataset.feedback;
  });
});
"""


def _visible(s):
    """Rough visible text of an option: LaTeX delimiters, commands and braces dropped."""
    s = re.sub(r"\\[()\[\],;! ]|[{}$]", "", s)
    return re.sub(r"\\[a-zA-Z]+", "x", s).strip()  # a command such as \theta shows as one symbol


def check_options(question, options):
    """Refuse options that give the answer away by length (the "long correct answer" flaw):
    the correct one may not be clearly the longest, and all must be about the same size.
    options: [(text, correct)]."""
    lens = [len(_visible(t)) for t, _ in options]
    right = [n for n, (_, c) in zip(lens, options) if c]
    wrong = [n for n, (_, c) in zip(lens, options) if not c]
    assert len(right) == 1, f"one correct option expected: {question[:60]}"
    problems = []
    if right[0] > max(wrong) + 3:
        problems.append("a certa é a mais longa")
    if max(lens) - min(lens) > max(6, .25 * max(lens)):
        problems.append("tamanhos muito diferentes")
    if problems:
        raise SystemExit(f"Quiz com pista ({', '.join(problems)}): {lens}\n  {question[:90]}")


def mc(question, options):
    """Inline multiple-choice question (same widget as the renderer's end quiz).
    options: [(text, correct, feedback)], checked by check_options and shuffled with a seed taken
    from the question, so the order is not a cue and a rebuild keeps it."""
    check_options(question, [(t, c) for t, c, _ in options])
    options = list(options)
    random.Random(question).shuffle(options)
    # Math in a feedback attribute is rendered now: the page-wide KaTeX pass would put raw HTML
    # (with quotes) inside the attribute and break the button. QUIZ_MATH_JS shows it as HTML.
    options = [(t, c, render.render_math(html.escape(f, quote=False)) if "\\(" in f else f) for t, c, f in options]
    btns = "".join(
        f'<button class="quiz-opt" data-correct="{"true" if c else "false"}" data-feedback="{html.escape(f)}">{t}</button>'
        for t, c, f in options)
    return f'<div class="quiz-q"><p><strong>{question}</strong></p>{btns}</div>'


def site_nav(current=None):
    """Top menu: home, a dropdown of every lesson grouped by part, and prev/next around current (a number)."""
    nums = [n for n, *_ in LESSONS]
    items = ""
    for part, group in PARTS:
        items += f'<p class="part">{part}</p>'
        for n, stem, title, srcs in group:
            cur = ' aria-current="page"' if n == current else ""
            items += f'<a href="{stem}.html"{cur}><span>{n} · {title}</span><small>{srcs.split(",")[0]}</small></a>'
    label = next((f"{n} · {t}" for n, _, t, _ in LESSONS if n == current), "Lições")
    pn = ""
    if current in nums:
        i = nums.index(current)
        if i > 0:
            pn += f'<a href="{LESSONS[i-1][1]}.html" rel="prev">← {LESSONS[i-1][0]}</a>'
        if i + 1 < len(LESSONS):
            pn += f'<a href="{LESSONS[i+1][1]}.html" rel="next">{LESSONS[i+1][0]} →</a>'
    return (f'<nav class="site" aria-label="Lições"><a class="home" href="./">probest</a>'
            f'<details><summary>{label}</summary><div class="menu">{items}</div></details>'
            f'<span class="pn">{pn}</span></nav>')


def build_index(out):
    """Home page of the site artifact: the lessons table. Written without <html>/<head>/<body>,
    since the artifact wraps its main page in its own skeleton."""
    rows = "".join(
        f'<tr><td class="num">{n}</td><td><a href="{stem}.html">{title}</a></td><td>{part}</td><td>{srcs.split(",")[0]}</td></tr>'
        for part, group in PARTS for n, stem, title, srcs in group)
    body = ('<p>Lições para a P2 de COE241, na ordem de leitura do MIT 18.05. Os módulos aparecem como MIT10, MIT11, …; '
            'as listas como L03, LMLE; as provas antigas como P2-23.2.</p>'
            f'<table><tr><th>#</th><th>Lição</th><th>Parte</th><th>Fonte principal</th></tr>{rows}</table>')
    page = render.render({"title": "probest", "subtitle": "COE241 · Estatística e Modelos Probabilísticos · P2",
                          "sections": [{"id": "licoes", "heading": "Lições", "html": body}]})
    page = (page.replace('<html lang="en">', '<html lang="pt-BR">').replace("<strong>Contents</strong>", "<strong>Sumário</strong>")
            .replace("</style>", EXTRA_CSS + "</style>", 1).replace("<h1>", site_nav() + "\n<h1>", 1))
    page = re.sub(r"<!DOCTYPE[^>]*>|</?html[^>]*>|</?head>|</?body[^>]*>", "", page, flags=re.I)
    Path(out).write_text(page + f"<script>{PLACE_JS}</script>\n", encoding="utf-8")


def build(spec, out):
    """Render spec (render.py format) to the path out, with the extras injected."""
    spec.setdefault("math", True)
    spec.setdefault("_base", str(Path(out).parent))
    for q in spec.get("quiz", []):
        check_options(q["question"], [(o["text"], o["correct"]) for o in q["options"]])
    # The renderer shows quiz feedback as plain text, so math in it is rendered here, ahead of
    # time; QUIZ_MATH_JS then shows that feedback as HTML.
    for q in spec.get("quiz", []):
        for o in q["options"]:
            if "\\(" in o.get("feedback", ""):
                o["feedback"] = render.render_math(html.escape(o["feedback"], quote=False))
    page = render.render(spec)
    # Quiz questions may carry "ref": [(anchor_id, label), ...]: a "Rever:" line linking to the section.
    # Matched by position (the end quiz keeps question order), since math changes the question text.
    head, sep, tail = page.partition('<h2 id="quiz">')
    blocks = tail.split('<div class="quiz-q">')
    for i, q in enumerate(spec.get("quiz", []), 1):
        if q.get("ref") and i < len(blocks):
            links = " · ".join(f'<a href="#{a}">{lbl}</a>' for a, lbl in q["ref"])
            blocks[i] = blocks[i].replace("</strong></p>", f'</strong></p>\n<p class="quiz-ref">Rever: {links}</p>', 1)
    page = head + sep + '<div class="quiz-q">'.join(blocks)
    page = re.sub(r"(<table\b.*?</table>)", r'<div class="tw">\1</div>', page, flags=re.S)
    check_js = (ASSETS / "check.js").read_text(encoding="utf-8")
    ink_js = INK_JS.read_text(encoding="utf-8")
    page = (page
            .replace('<html lang="en">', '<html lang="pt-BR">')
            .replace("<strong>Contents</strong>", "<strong>Sumário</strong>")
            .replace('<a href="#quiz">Quiz</a>', '<a href="#quiz">Quiz final</a>')
            .replace('<h2 id="quiz">Quiz</h2>', '<h2 id="quiz">Quiz final</h2>')
            .replace("</style>", EXTRA_CSS + "</style>", 1)
            .replace("</head>", f"<script>{LIVE_JS}</script>\n</head>", 1)
            .replace("</body>", f"<script>{check_js}</script>\n<script>{QUIZ_MATH_JS}</script>\n<script>{ink_js}</script>\n<script>{SQUARE_JS}</script>\n<script>{AXIS_JS}</script>\n<script>{PLACE_JS}</script>\n</body>"))
    # The page's id comes from PARTS (by file name), so a practice page like 0007T keeps its own notes collection.
    num = next((n for n, stem, *_ in LESSONS if stem == Path(out).stem), Path(out).name[:4])
    lesson = any(n == num for n, *_ in LESSONS)
    if lesson:
        page = page.replace("<h1>", site_nav(num) + "\n<h1>", 1)
    elif spec.get("crumbs"):
        page = page.replace("<h1>", f'<nav class="crumbs">{spec["crumbs"]}</nav>\n<h1>', 1)
    Path(out).write_text(page, encoding="utf-8")
    subprocess.run([sys.executable, str(ADD_NOTES), str(out)], check=True)
    if lesson:
        # All lessons share one artifact db, so each lesson keeps its notes and strokes in its own collections.
        page = Path(out).read_text(encoding="utf-8")
        for col in ("notes", "ink"):
            assert page.count(f"db.collection('{col}')") == 1, f"{col} collection not found once in {out}"
            page = page.replace(f"db.collection('{col}')", f"db.collection('{col}-{num}')")
        Path(out).write_text(page, encoding="utf-8")


if __name__ == "__main__":
    # python assets/build.py: rebuild every lesson and the site's home page (lessons/index.html).
    root = ASSETS.parent
    for _, stem, *_ in LESSONS:
        subprocess.run([sys.executable, str(root / "lessons" / "src" / f"{stem}.py")], check=True)
    build_index(root / "lessons" / "index.html")
