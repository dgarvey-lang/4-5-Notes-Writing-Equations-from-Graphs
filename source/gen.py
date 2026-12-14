"""Generate the 4-5 Writing Equations presentation (HTML) and student notes (HTML -> PDF)
from ONE content spec, so blanks and wording always match."""
import html, re, json

M = "−"  # proper minus

# ---------------------------------------------------------------- content
# [[text]] marks a fill-in blank. Same spec feeds both outputs.
REVIEW_INTRO = [
    "Vertex form: <span class='vf'>y = <i class='ca'>a</i>(x − <i class='ch'>h</i>)² + <i class='ck'>k</i></span>",
    "The vertex is [[(h, k)]].",
    "If a is positive, the parabola opens [[up]]. If a is negative, it opens [[down]].",
    "Inside the parentheses, h has the [[opposite]] sign. Vertex (−2, 5) → y = a(x [[+]] 2)² + 5",
]
REVIEW = [
    ("a)", "Vertex: (−2, 5); a = 2", "y = 2(x + 2)² + 5"),
    ("b)", "Vertex: (3, 0); a = −⅓", "y = −⅓(x − 3)²"),
    ("c)", "Vertex: (−4, 5); a = 2", "y = 2(x + 4)² + 5"),
    ("d)", "Vertex: (1, −6); a = −1", "y = −(x − 1)² − 6"),
]
STEPS = [
    ("1", "Write the coordinates of the [[vertex]]."),
    ("2", "Find the value of [[a]]. Start at the vertex, go [[over 1]], and count how far [[up or down]] you go to reach the next point."),
    ("", "Up means a is [[positive]]. Down means a is [[negative]]."),
    ("3", "Write the equation in [[vertex form]]: y = a(x − h)² + k"),
]
# a, h, k, x-window, y-window
EXAMPLES = [
    (-1, 4, -3, (-1, 8), (-9, 1)),
    (1, 2, 3, (-2, 6), (-1, 9)),
    (3, 3, -2, (-1, 7), (-3, 11)),
    (-2, 3, 1, (-2, 7), (-8, 2)),
]


def n(v):
    return (M if v < 0 else "") + str(abs(v))


def vform(a, h, k):
    A = "" if a == 1 else M if a == -1 else n(a)
    s = f"y = {A}(x {M if h > 0 else '+'} {abs(h)})²"
    if k:
        s += f" {'+' if k > 0 else M} {abs(k)}"
    return s


def ex_lines(a, h, k):
    d = "up" if a > 0 else "down"
    return [
        f"1) Vertex: [[({n(h)}, {n(k)})]]",
        f"2) From the vertex, go over 1, then [[{d} {abs(a)}]].<br><span class='soa'>So a = [[{n(a)}]]</span>",
        f"3) Equation: <span class='eqb'>[[{vform(a, h, k)}]]</span>",
    ]


# ---------------------------------------------------------------- blanks
class Blanks:
    """Turns [[x]] into a revealable underline (deck) or a write-in line (notes)."""

    def __init__(self, mode):
        self.mode, self.i = mode, 0

    def __call__(self, text, order=None):
        def rep(m):
            w = m.group(1)
            if self.mode == "deck":
                self.i += 1
                o = order if order is not None else self.i
                return f"<u class='blank' data-o='{o}'>{w}</u>"
            ch = len(re.sub(r"<[^>]+>", "", w))
            return f"<span class='line' style='min-width:{ch * 0.62 + 2.2:.1f}em'></span>"
        return re.sub(r"\[\[(.+?)\]\]", rep, text)

    def reset(self):
        self.i = 0


# ---------------------------------------------------------------- graph (SVG)
def graph(a, h, k, xr, yr, u, pattern=False, order=0):
    x0, x1 = xr
    y0, y1 = yr
    pad = 18
    W, H = (x1 - x0) * u, (y1 - y0) * u
    X = lambda x: pad + (x - x0) * u
    Y = lambda y: pad + (y1 - y) * u
    out = [f"<svg class='graph' viewBox='0 0 {W + 2 * pad} {H + 2 * pad}' width='{W + 2 * pad}' height='{H + 2 * pad}' xmlns='http://www.w3.org/2000/svg'>",
           "<defs><marker id='ar' viewBox='0 0 10 10' refX='5' refY='5' markerWidth='5' markerHeight='5' orient='auto-start-reverse'>"
           "<path d='M0,0 L10,5 L0,10 z' fill='var(--accent)'/></marker>"
           "<marker id='ax' viewBox='0 0 10 10' refX='5' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'>"
           "<path d='M0,0 L10,5 L0,10 z' fill='var(--axis)'/></marker></defs>",
           f"<rect x='{pad}' y='{pad}' width='{W}' height='{H}' fill='var(--paper)'/>"]
    for x in range(x0, x1 + 1):
        out.append(f"<line x1='{X(x)}' y1='{pad}' x2='{X(x)}' y2='{pad + H}' class='gl'/>")
    for y in range(y0, y1 + 1):
        out.append(f"<line x1='{pad}' y1='{Y(y)}' x2='{pad + W}' y2='{Y(y)}' class='gl'/>")
    out.append(f"<line x1='{X(0)}' y1='{pad + H + 8}' x2='{X(0)}' y2='{pad - 8}' class='axl' marker-start='url(#ax)' marker-end='url(#ax)'/>")
    out.append(f"<line x1='{pad - 8}' y1='{Y(0)}' x2='{pad + W + 8}' y2='{Y(0)}' class='axl' marker-start='url(#ax)' marker-end='url(#ax)'/>")
    fs = max(9, u * 0.42)
    for x in range(x0 + 1, x1):
        if x:
            out.append(f"<text x='{X(x)}' y='{Y(0) + fs + 2}' class='tk' font-size='{fs:.0f}' text-anchor='middle'>{n(x)}</text>")
    for y in range(y0 + 1, y1):
        if y:
            out.append(f"<text x='{X(0) - 4}' y='{Y(y) + fs * 0.35}' class='tk' font-size='{fs:.0f}' text-anchor='end'>{n(y)}</text>")
    out.append(f"<text x='{pad + W + 4}' y='{Y(0) - 6}' class='tk it' font-size='{fs + 2:.0f}' text-anchor='end'>x</text>")
    out.append(f"<text x='{X(0) + 6}' y='{pad + fs}' class='tk it' font-size='{fs + 2:.0f}'>y</text>")
    # curve, clipped to the window (a little inside so arrowheads show)
    pts, steps = [], 600
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i / steps
        y = a * (x - h) ** 2 + k
        if y0 + 0.25 <= y <= y1 - 0.25 and x0 + 0.1 <= x <= x1 - 0.1:
            pts.append(f"{X(x):.1f},{Y(y):.1f}")
    out.append(f"<polyline points='{' '.join(pts)}' class='curve' marker-start='url(#ar)' marker-end='url(#ar)'/>")
    # lattice points on the curve (vertex + over 1, over 2)
    for dx in (-2, -1, 0, 1, 2):
        x, y = h + dx, a * dx * dx + k
        if x0 < x < x1 and y0 < y < y1:
            out.append(f"<circle cx='{X(x)}' cy='{Y(y)}' r='{u * (0.16 if dx else 0.2):.1f}' class='{'vx' if dx == 0 else 'pt'}'/>")
    if pattern:
        o = f" data-o='{order}'"
        out.append(f"<g class='frag'{o}>"
                   f"<line x1='{X(h)}' y1='{Y(k)}' x2='{X(h + 1)}' y2='{Y(k)}' class='pov'/>"
                   f"<line x1='{X(h + 1)}' y1='{Y(k)}' x2='{X(h + 1)}' y2='{Y(k + a)}' class='pup'/>"
                   f"<text x='{X(h + .5)}' y='{Y(k) + (-8 if a > 0 else fs + 6)}' class='plab ov' font-size='{fs + 4:.0f}' text-anchor='middle'>1</text>"
                   f"<text x='{X(h + 1) + 8}' y='{(Y(k) + Y(k + a)) / 2 + fs * 0.4}' class='plab up' font-size='{fs + 4:.0f}'>{'up' if a > 0 else 'down'} {abs(a)}</text>"
                   "</g>")
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- shared CSS
FONTS = "<link rel='stylesheet' href='https://fonts.googleapis.com/css2?family=Lexend:wght@500;700&family=Atkinson+Hyperlegible:wght@400;700&display=swap'>"
BASE_CSS = """
:root{--bg:#f3f6f8;--paper:#fff;--ink:#1d2a33;--muted:#5b6b76;--grid:#dfe6eb;--axis:#6f808b;--accent:#1f6fd1;--accent-soft:#e3eefb;
--good:#1f8a4c;--good-soft:#e2f4e9;--bad:#b8432f;--line:#d3dce2;--over:#d9822b;--up:#7a4fd0;
--display:"Lexend",system-ui,sans-serif;--body:"Atkinson Hyperlegible",system-ui,sans-serif}
*{box-sizing:border-box}
.ca{color:var(--accent);font-style:normal}.ch{color:var(--up);font-style:normal}.ck{color:var(--over);font-style:normal}
.vf{font-family:var(--display);font-weight:700}
svg.graph .gl{stroke:var(--grid);stroke-width:1}
svg.graph .axl{stroke:var(--axis);stroke-width:1.6}
svg.graph .tk{fill:var(--muted);font-family:var(--body)}
svg.graph .it{font-style:italic;font-weight:700}
svg.graph .curve{fill:none;stroke:var(--accent);stroke-width:3}
svg.graph .vx{fill:var(--accent)}
svg.graph .pt{fill:var(--ink)}
svg.graph .pov{stroke:var(--over);stroke-width:3.5;stroke-dasharray:6 4}
svg.graph .pup{stroke:var(--up);stroke-width:3.5;stroke-dasharray:6 4}
svg.graph .plab{font-family:var(--display);font-weight:700}
svg.graph .plab.ov{fill:var(--over)}svg.graph .plab.up{fill:var(--up)}
"""


# ================================================================ DECK
def deck():
    B = Blanks("deck")
    slides = []

    def slide(part, title, body, cls=""):
        slides.append(f"<section class='slide {cls}'>"
                      f"<div class='part'>{part}</div><h1>{title}</h1>{body}</section>")
        B.reset()

    # 1 title
    slides.append("""<section class='slide title'>
      <div class='part'>Unit 4 · Quadratics</div>
      <h1 class='huge'>4-5 Writing Equations</h1>
      <p class='lead'>Today: write the equation of a parabola in <b>vertex form</b>, from the vertex and <i class='ca'>a</i>, and from a graph.</p>
      <div class='bigform'>y = <i class='ca'>a</i>(x − <i class='ch'>h</i>)² + <i class='ck'>k</i></div>
      <p class='muted small'>Get out your 4-5 notes sheet. Fill in each underlined word as it appears.</p></section>""")

    # 2 review
    intro = "".join(f"<li>{B(t)}</li>" for t in REVIEW_INTRO)
    probs = "".join(f"<div class='rv'><b>{l}</b><span>{g}</span><span class='ans'>{B('[[' + e + ']]')}</span></div>" for l, g, e in REVIEW)
    slide("Part 1 · Review", "Write an equation in vertex form",
          f"<div class='cols'><ul class='facts'>{intro}</ul><div class='rvbox'>{probs}</div></div>")

    # 3 steps
    st = "".join(f"<div class='stp'>{'<span class=sbnum>Step ' + s + '</span>' if s else '<span></span>'}<span>{B(t)}</span></div>" for s, t in STEPS)
    slide("Part 2 · From a graph", "Now let's write equations from graphs!",
          f"<div class='stepbox big'>{st}</div><p class='tip'>Tip: check with over 2. You should go {'up or down'} <b>4 × a</b> (the 1, 4, 9 pattern times a).</p>")

    # 4-7 examples
    for i, (a, h, k, xr, yr) in enumerate(EXAMPLES, 1):
        u = min(560 / (yr[1] - yr[0]), 560 / (xr[1] - xr[0]))
        lines = ex_lines(a, h, k)
        body = "".join(f"<div class='exl'>{B(t)}</div>" for t in lines)
        g = graph(a, h, k, xr, yr, u, pattern=True, order=2)  # arrows appear with "down 1"
        slide(f"Part 3 · Example {i}", f"Example {i}: write the equation",
              f"<div class='excols'><div class='gwrap'>{g}</div><div class='exsteps'>{body}"
              f"<div class='remind'>Vertex form: y = <i class='ca'>a</i>(x − <i class='ch'>h</i>)² + <i class='ck'>k</i></div></div></div>", "ex")

    # 8 summary
    slide("Summary", "Any questions?",
          "<div class='rule'><div><b>1. Vertex</b><span>read (h, k) from the graph</span></div>"
          "<div><b>2. Find a</b><span>from the vertex go over 1; up is +, down is −</span></div>"
          "<div><b>3. Vertex form</b><span>y = a(x − h)² + k: flip the sign of h inside the parentheses</span></div></div>"
          "<p class='lead'>Make sure every blank on your notes is filled in.</p>")

    css = BASE_CSS + open("deck.css").read()
    js = open("deck.js").read()
    return f"""<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>4-5 Writing Equations</title><meta name='claude:search' content='A classroom slide presentation for Algebra lesson 4-5 on writing quadratic equations in vertex form from a vertex and a value, and from graphs of parabolas. The teacher clicks to reveal underlined fill-in-the-blank answers that match the student notes. It has a built-in whiteboard for drawing on slides and a scientific calculator.'>{FONTS}<style>{css}</style></head><body>
<div id='viewport'><div id='stage'>{''.join(slides)}<canvas id='wb'></canvas><div id='blankpage'></div></div></div>
<div id='bar'>
 <button id='prev' title='Back (←)'>←</button><span id='count'></span><button id='next' class='pri' title='Next (→ or Space)'>Next →</button>
 <span class='sep'></span>
 <button id='showall' title='Show every blank on this slide (A)'>Show all</button>
 <button id='wbbtn' title='Whiteboard (W)'>✏️ Whiteboard</button>
 <button id='calcbtn' title='Calculator (C)'>🧮 Calculator</button>
 <button id='fs' title='Full screen (F)'>⛶</button>
</div>
<div id='wbtools' hidden>
 <button class='col on' data-c='#1d2a33' style='--c:#1d2a33' aria-label='black pen'></button>
 <button class='col' data-c='#1f6fd1' style='--c:#1f6fd1' aria-label='blue pen'></button>
 <button class='col' data-c='#d0342c' style='--c:#d0342c' aria-label='red pen'></button>
 <button class='col' data-c='#1f8a4c' style='--c:#1f8a4c' aria-label='green pen'></button>
 <button class='tool' data-t='hl' title='Highlighter'>🖍 Highlight</button>
 <button class='tool' data-t='er' title='Eraser'>🧽 Eraser</button>
 <button id='wbundo' title='Undo (Ctrl+Z)'>↶ Undo</button>
 <button id='wbclear'>Clear</button>
 <button id='wbblank' title='Blank whiteboard page over the slide'>⬜ Blank board</button>
</div>
<script>{js}</script></body></html>"""


# ================================================================ NOTES
def notes():
    B = Blanks("notes")
    intro = "".join(f"<li>{B(t)}</li>" for t in REVIEW_INTRO)
    probs = "".join(f"<div class='rv'><b>{l}</b><span>{g}</span><span>{B('[[' + e + ']]')}</span></div>" for l, g, e in REVIEW)
    st = "".join(f"<div class='stp'>{'<span class=sbnum>Step ' + s + '</span>' if s else '<span></span>'}<span>{B(t)}</span></div>" for s, t in STEPS)

    def ex(i):
        a, h, k, xr, yr = EXAMPLES[i - 1]
        u = min(290 / (yr[1] - yr[0]), 290 / (xr[1] - xr[0]), 24)
        lines = "".join(f"<div class='exl'>{B(t)}</div>" for t in ex_lines(a, h, k))
        return (f"<div class='ex'><h3>Example {i}</h3><div class='excols'><div>{graph(a, h, k, xr, yr, u)}</div>"
                f"<div class='exsteps'>{lines}</div></div></div>")

    head = ("<header><div><div class='part'>Unit 4 · Quadratics</div><h1>4-5 Notes: Writing Equations</h1></div>"
            "<div class='nm'>Name <span class='line' style='min-width:13em'></span><br>Date <span class='line' style='min-width:6em'></span> "
            "Period <span class='line' style='min-width:3em'></span></div></header>")
    p1 = (f"<div class='page'>{head}"
          f"<section><h2><span class='tag'>Part 1</span> Review: write an equation in vertex form</h2><ul class='facts'>{intro}</ul>"
          f"<div class='rvbox'>{probs}</div></section>"
          f"<section><h2><span class='tag'>Part 2</span> Writing equations from graphs</h2><div class='stepbox'>{st}</div>"
          "<p class='tip'>Tip: check with over 2. You should go up or down <b>4 × a</b> (the 1, 4, 9 pattern times a).</p></section></div>")
    p2 = (f"<div class='page'><section><h2><span class='tag'>Part 3</span> Examples: write the equation of each graph</h2>"
          f"<p class='small muted'>Vertex form: y = <i class='ca'>a</i>(x − <i class='ch'>h</i>)² + <i class='ck'>k</i></p>{ex(1)}{ex(2)}</section></div>")
    p3 = (f"<div class='page'><section>{ex(3)}{ex(4)}</section>"
          "<section class='sum'><h2>Summary</h2><div class='rule'><div><b>1. Vertex</b><span>read (h, k) from the graph</span></div>"
          "<div><b>2. Find a</b><span>from the vertex go over 1; up is +, down is −</span></div>"
          "<div><b>3. Vertex form</b><span>y = a(x − h)² + k: flip the sign of h inside the parentheses</span></div></div>"
          "<p class='small'>Questions I still have:</p><div class='qlines'><span></span></div></section></div>")
    css = BASE_CSS + open("notes.css").read()
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>4-5 Notes: Writing Equations</title>{FONTS}"
            f"<style>{css}</style></head><body>{p1}{p2}{p3}</body></html>")


if __name__ == "__main__":
    open("deck.html", "w").write(deck())
    open("notes.html", "w").write(notes())
    print("ok")
