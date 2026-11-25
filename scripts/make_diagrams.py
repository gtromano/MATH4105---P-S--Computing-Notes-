"""Draw the diagrams of the notes as SVG (redrawn from the MATH245 raster images).

Run from the root of the notes:  python3 scripts/make_diagrams.py
Writes into images/chapterN/. The annotated ggplot is made by scripts/make_ggplot_figure.R.
"""
import sys, os

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
INK = "#222222"
SANS = "Helvetica, Arial, 'DejaVu Sans', sans-serif"
SERIF = "'Times New Roman', Times, 'DejaVu Serif', serif"


def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{SANS}">\n<defs>{defs}</defs>\n{body}\n</svg>\n')


def write(name, content):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)


def text(x, y, s, size=14, anchor="middle", fill=INK, weight="normal", family=None, style=""):
    fam = f' font-family="{family}"' if family else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'font-weight="{weight}"{fam}{style}>{s}</text>')


def lines(x, y0, rows, dy, **kw):
    return "".join(text(x, y0 + i * dy, r, **kw) for i, r in enumerate(rows))


def arrow_marker(mid, fill, stroke=None, size=10):
    st = f' stroke="{stroke}" stroke-width="1.2"' if stroke else ""
    return (f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{size}" markerHeight="{size}" '
            f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{fill}"{st}/></marker>')


def block_arrow(x0, x1, y, stroke=INK, shaft=6, head=13, headlen=18):
    pts = [(x0, y - shaft), (x1 - headlen, y - shaft), (x1 - headlen, y - head), (x1, y),
           (x1 - headlen, y + head), (x1 - headlen, y + shaft), (x0, y + shaft)]
    p = " ".join(f"{a},{b}" for a, b in pts)
    return f'<polygon points="{p}" fill="white" stroke="{stroke}" stroke-width="1.5" stroke-linejoin="round"/>'


def math_x(x, y, sub, size=17, fill=INK):
    """x_{sub}, centred at x."""
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="middle" fill="{fill}" font-family="{SERIF}">'
            f'<tspan font-style="italic">x</tspan><tspan dy="5" font-size="{size * 0.68:.0f}">{sub}</tspan></text>')


def math_f(x, y, sub, size=17, anchor="middle", fill=INK, arg=None):
    """f_{sub} or f_{sub}(V_{sub})."""
    s = (f'<tspan font-style="italic">f</tspan><tspan dy="5" font-size="{size * 0.68:.0f}">{sub}</tspan>')
    if arg:
        s += (f'<tspan dy="-5">(</tspan><tspan font-style="italic">{arg}</tspan>'
              f'<tspan dy="5" font-size="{size * 0.68:.0f}">{sub}</tspan><tspan dy="-5">)</tspan>')
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'font-family="{SERIF}">{s}</text>')


# ---------------------------------------------------------------- 1. architecture (week 1)
def architecture():
    DARK, MID, LIGHT, PALE = "#1d3557", "#48cae4", "#0096c7", "#caf0f8"
    ARR = "#3d5a80"
    b = []
    # data paths first, so that the icons sit on top of them
    a = f'fill="none" stroke="{ARR}" stroke-width="3.5" stroke-linejoin="round" marker-end="url(#ah)"'
    b.append(f'<path d="M598,80 L455,40 L182,60" {a}/>')       # storage -> memory
    b.append(f'<path d="M182,92 L300,134 L455,128 L592,106" {a}/>')  # memory -> storage
    b.append(f'<path d="M148,302 L110,212" {a}/>')              # CPU -> memory
    b.append(f'<path d="M160,198 L198,288" {a}/>')              # memory -> CPU
    # memory: two RAM chips with a grid of cells
    for (x, y) in [(58, 40), (22, 66)]:
        b.append(f'<rect x="{x}" y="{y}" width="82" height="92" rx="9" fill="{MID}" stroke="{DARK}" stroke-width="3"/>')
        b.append(f'<rect x="{x + 2}" y="{y + 72}" width="78" height="18" rx="6" fill="{LIGHT}"/>')
        for r in range(5):
            for c in range(6):
                b.append(f'<rect x="{x + 10 + c * 11.5:.1f}" y="{y + 10 + r * 11.5:.1f}" width="5" height="5" fill="{DARK}"/>')
    b.append(text(64, 196, "Memory", size=26))
    # storage: a rack of three drives
    b.append(f'<rect x="605" y="20" width="96" height="172" rx="5" fill="{MID}" stroke="{DARK}" stroke-width="3"/>')
    for i in range(3):
        y0 = 29 + i * 54
        b.append(f'<rect x="613" y="{y0}" width="80" height="45" rx="3" fill="{PALE}" stroke="{DARK}" stroke-width="2"/>')
        b.append(f'<rect x="621" y="{y0 + 10}" width="48" height="6" fill="{DARK}"/>')
        b.append(f'<rect x="621" y="{y0 + 24}" width="32" height="5" fill="{DARK}"/>')
        b.append(f'<circle cx="682" cy="{y0 + 13}" r="3.5" fill="{DARK}"/>')
    for x in range(612, 698, 9):
        b.append(f'<line x1="{x}" y1="192" x2="{x}" y2="202" stroke="{DARK}" stroke-width="3"/>')
    b.append(text(653, 234, "Storage", size=26))

    # files and programs: two stacks of pages
    def page(x, y):
        s = (f'<path d="M{x},{y} H{x + 30} L{x + 42},{y + 12} V{y + 56} H{x} Z" fill="{PALE}" '
             f'stroke="{DARK}" stroke-width="2.5" stroke-linejoin="round"/>'
             f'<path d="M{x + 30},{y} V{y + 12} H{x + 42}" fill="{MID}" stroke="{DARK}" stroke-width="2" stroke-linejoin="round"/>')
        for k, ln in enumerate([22, 28, 18, 26, 14]):
            s += f'<line x1="{x + 7}" y1="{y + 20 + k * 7}" x2="{x + 7 + ln}" y2="{y + 20 + k * 7}" stroke="{DARK}" stroke-width="2" stroke-linecap="round"/>'
        return s
    for (x, y) in [(274, 6), (290, 13), (290, 100), (306, 107)]:
        b.append(page(x, y))
    b.append(lines(403, 82, ["Files and", "programs"], 18, size=15))
    b.append(text(70, 265, "Operations", size=15))
    # CPU: a chip in perspective, with pins
    top = "125,370 245,305 365,370 245,435"
    b.append(f'<polygon points="125,370 245,435 245,452 125,387" fill="{LIGHT}" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/>')
    b.append(f'<polygon points="245,435 365,370 365,387 245,452" fill="{LIGHT}" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/>')
    for i in range(1, 10):
        t = i / 10
        for (xa, ya, xb, yb) in [(125, 387, 245, 452), (245, 452, 365, 387)]:
            px, py = xa + (xb - xa) * t, ya + (yb - ya) * t
            b.append(f'<line x1="{px:.1f}" y1="{py + 3:.1f}" x2="{px:.1f}" y2="{py + 12:.1f}" stroke="{DARK}" stroke-width="4" stroke-linecap="round"/>')
    b.append(f'<polygon points="{top}" fill="{MID}" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/>')
    b.append(f'<polygon points="170,370 245,329 320,370 245,411" fill="{PALE}" fill-opacity="0.55" stroke="{DARK}" stroke-width="2" stroke-dasharray="10 6" stroke-linejoin="round"/>')
    b.append(text(392, 440, "CPU", size=26, anchor="start"))
    write("chapter1/architecture.svg", svg(720, 490, "\n".join(b), arrow_marker("ah", ARR, size=16)))


# ---------------------------------------------------------------- 2. flowchart (week 3)
def code_something():
    b = []
    st = f'fill="white" stroke="{INK}" stroke-width="1.5"'
    ar = f'stroke="{INK}" stroke-width="1.5" marker-end="url(#open)"'
    b.append(f'<rect x="25" y="2" width="120" height="42" rx="8" {st}/>')
    b.append(lines(85, 19, ["I need to code", "something"], 16, size=12))
    b.append(f'<line x1="85" y1="44" x2="85" y2="88" {ar}/>')
    b.append(f'<polygon points="85,88 167,128 85,168 3,128" {st}/>')
    b.append(lines(85, 125, ["chat-GPT can do", "it for me"], 16, size=12))
    b.append(f'<line x1="167" y1="128" x2="224" y2="128" {ar}/>')
    b.append(text(195, 121, "True", size=11))
    b.append(f'<rect x="225" y="99" width="126" height="60" rx="8" {st}/>')
    b.append(lines(288, 118, ["“I am truly the", "greatest programmer", "ever lived”"], 15, size=12))
    b.append(text(377, 133, "OUT 1", size=12))
    b.append(f'<line x1="85" y1="168" x2="85" y2="240" {ar}/>')
    b.append(text(107, 208, "False", size=11))
    b.append(f'<polygon points="85,240 169,280 85,320 1,280" {st}/>')
    b.append(lines(85, 277, ["Claude can do", "it for me"], 16, size=12))
    b.append(f'<line x1="169" y1="280" x2="224" y2="280" {ar}/>')
    b.append(text(196, 273, "True", size=11))
    b.append(f'<rect x="225" y="252" width="126" height="56" rx="8" {st}/>')
    b.append(lines(288, 276, ["“I become Thief, the", "Copy-Paster of Code”"], 15, size=12))
    b.append(text(377, 284, "OUT 2", size=12))
    b.append(f'<line x1="85" y1="320" x2="85" y2="368" {ar}/>')
    b.append(text(107, 348, "False", size=11))
    b.append(f'<rect x="3" y="368" width="164" height="78" rx="8" {st}/>')
    b.append(lines(85, 387, ["Hire a 100x developer on", "Fiverr, who will probably", "use agentic AI more", "effectively than I do"], 16, size=12))
    b.append(text(85, 470, "OUT 3", size=12))
    marker = ('<marker id="open" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="11" markerHeight="11" '
              'markerUnits="userSpaceOnUse" orient="auto"><path d="M0.6,0.6 L9.4,5 L0.6,9.4 z" fill="white" '
              f'stroke="{INK}" stroke-width="1.2"/></marker>')
    write("chapter2/code_something.svg", svg(410, 478, "\n".join(b), marker))


# ---------------------------------------------------------------- 3. dark magic (week 5)
def dark_magic():
    b = []
    ar = f'stroke="{INK}" stroke-width="1.5" marker-end="url(#ah)"'
    b.append(text(4, 42, "Input", size=14, anchor="start"))
    b.append(f'<line x1="44" y1="37" x2="82" y2="37" {ar}/>')
    b.append(f'<rect x="82" y="6" width="140" height="62" fill="white" stroke="{INK}" stroke-width="1.5"/>')
    b.append(lines(152, 30, ["Dark Magic", "[commonly known as", "function]"], 16, size=13))
    b.append(f'<line x1="222" y1="37" x2="258" y2="37" {ar}/>')
    b.append(text(262, 42, "Output", size=14, anchor="start"))
    write("chapter3/dark_magic.svg", svg(312, 74, "\n".join(b), arrow_marker("ah", INK, size=9)))


# ---------------------------------------------------------------- 4. map (week 8)
def map_diagram():
    b = []
    cell = f'fill="white" stroke="{INK}" stroke-width="1.2"'
    b.append(text(18, 124, "map (", size=30, anchor="start"))
    for k in range(5):
        b.append(f'<rect x="128" y="{66 + 20 * k}" width="20" height="20" {cell}/>')
    b.append(text(138, 58, "v", size=19, family=SERIF, style=' font-style="italic"'))
    b.append(text(156, 124, ",", size=30, anchor="start"))
    b.append(text(174, 124, "f", size=30, anchor="start", family=SERIF, style=' font-style="italic"'))
    b.append(text(190, 124, ")", size=30, anchor="start"))
    b.append(block_arrow(236, 300, 116))
    for k in range(5):
        y, cx = 16 + 40 * k, 350
        b.append(f'<rect x="314" y="{y}" width="72" height="40" {cell}/>')
        b.append(f'<text x="{cx - 8}" y="{y + 27}" font-size="21" text-anchor="end" fill="{INK}" font-family="{SERIF}">'
                 f'<tspan font-style="italic">f</tspan> (</text>')
        b.append(f'<rect x="{cx - 6}" y="{y + 12}" width="13" height="14" fill="none" stroke="{INK}" stroke-width="1.1"/>')
        b.append(f'<text x="{cx + 9}" y="{y + 27}" font-size="21" text-anchor="start" fill="{INK}" font-family="{SERIF}">)</text>')
    write("chapter4/map.svg", svg(404, 232, "\n".join(b)))


# ---------------------------------------------------------------- 5. reduce (week 8)
def reduce_diagram():
    b = []
    cell = f'fill="white" stroke="{INK}" stroke-width="1.3"'
    W, H = 36, 34

    def row(y, cells):  # cells: list of (x, width, label, size)
        for (x, w, lab, size) in cells:
            b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{H}" {cell}/>')
            b.append(text(x + w / 2, y + H / 2 + size * 0.36, lab, size=size))

    def brace(x1, x2, y, h=20):
        q, m = h / 2, (x1 + x2) / 2
        d = (f"M{x1},{y} Q{x1},{y + q} {x1 + q},{y + q} L{m - q},{y + q} Q{m},{y + q} {m},{y + h} "
             f"Q{m},{y + q} {m + q},{y + q} L{x2 - q},{y + q} Q{x2},{y + q} {x2},{y}")
        b.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.5"/>')
        return m, y + h

    def step(x1, x2, y_top, x_target, y_target):
        m, tip = brace(x1, x2, y_top)
        b.append(f'<line x1="{m}" y1="{tip}" x2="{x_target}" y2="{y_target - 2}" stroke="{INK}" stroke-width="1.5" marker-end="url(#ah)"/>')
        mx, my = (m + x_target) / 2, (tip + y_target) / 2
        b.append(text(mx + 12, my + 6, "f", size=19, anchor="start", family=SERIF, style=' font-style="italic"'))

    def label(y, s):
        b.append(f'<text x="232" y="{y + H / 2 + 6}" font-size="17" text-anchor="end" fill="{INK}" font-family="{SERIF}">{s}</text>')

    f = '<tspan font-style="italic">f</tspan> '
    x0 = 250
    ys = [8, 104, 200, 296]
    row(ys[0], [(x0 + i * W, W, str(i + 1), 18) for i in range(4)])
    step(x0, x0 + 2 * W, ys[0] + H + 4, x0 + W, ys[1])
    row(ys[1], [(x0, 2 * W, "out 1", 15), (x0 + 2 * W, W, "3", 18), (x0 + 3 * W, W, "4", 18)])
    label(ys[1], f"out 1 = {f}(1, 2)")
    step(x0, x0 + 3 * W, ys[1] + H + 4, x0 + 2 * W, ys[2])
    row(ys[2], [(x0 + W, 2 * W, "out 2", 15), (x0 + 3 * W, W, "4", 18)])
    label(ys[2], f"out 2 = {f}({f}(1, 2), 3)")
    step(x0 + W, x0 + 4 * W, ys[2] + H + 4, x0 + 3 * W, ys[3])
    row(ys[3], [(x0 + 2 * W, 2 * W, "out 3", 15)])
    label(ys[3], f"out 3 = {f}({f}({f}(1, 2), 3), 4)")
    write("chapter4/reduce.svg", svg(400, 340, "\n".join(b), arrow_marker("ah", INK, size=9)))


# ---------------------------------------------------------------- 6. group by and summarise (week 9)
def groupbysumm():
    PURPLE, GREEN, DGREEN = "#9933ff", "#009900", "#006600"
    b = []
    b.append(lines(50, 20, ["Grouping", "Variable"], 15, size=13, weight="bold"))
    b.append(text(140, 28, "V1", size=13, weight="bold"))
    b.append(text(190, 28, "V2", size=13, weight="bold"))
    rows = [75, 105, 135, 187, 217, 247]
    for gy in (55, 167):
        b.append(f'<rect x="10" y="{gy}" width="210" height="100" rx="14" fill="none" stroke="{PURPLE}" stroke-width="1.6"/>')
    for i, y in enumerate(rows):
        if i < 3:
            b.append(f'<circle cx="50" cy="{y}" r="10" fill="white" stroke="{INK}" stroke-width="1.3"/>')
        else:
            b.append(f'<rect x="40" y="{y - 10}" width="20" height="20" fill="white" stroke="{INK}" stroke-width="1.3"/>')
        b.append(math_x(140, y + 5, f"{i + 1},1"))
        b.append(math_x(190, y + 5, f"{i + 1},2"))
    b.append(text(115, 293, "Group By", size=13, fill=PURPLE))
    # f1, f2 : R^p -> R
    b.append(f'<text x="284" y="143" font-size="14" text-anchor="middle" fill="{GREEN}" font-family="{SERIF}">'
             f'<tspan font-style="italic">f</tspan><tspan dy="4" font-size="10">1</tspan><tspan dy="-4">, </tspan>'
             f'<tspan font-style="italic">f</tspan><tspan dy="4" font-size="10">2</tspan><tspan dy="-4"> : ℝ</tspan>'
             f'<tspan dy="-6" font-size="10" font-style="italic">p</tspan><tspan dy="6"> → ℝ</tspan></text>')
    b.append(block_arrow(254, 316, 166, stroke=DGREEN))
    b.append(text(285, 200, "Summarize", size=13, fill=GREEN))
    # the summarised groups
    for col, (bx, fsub, vsub) in enumerate([(346, "1", "1"), (454, "2", "2")]):
        b.append(math_f(bx + 48, 30, fsub, size=17, arg="V"))
        for g, by in enumerate([48, 172]):
            b.append(f'<rect x="{bx}" y="{by}" width="96" height="116" rx="12" fill="none" stroke="{GREEN}" stroke-width="1.6"/>')
            b.append(math_f(bx + 15, by + 64, fsub, size=17))
            for side, x in ((-1, bx + 33), (1, bx + 87)):
                b.append(f'<path d="M{x},{by + 10} Q{x + side * 12},{by + 58} {x},{by + 106}" fill="none" stroke="{INK}" stroke-width="1.3"/>')
            for r in range(3):
                b.append(math_x(bx + 60, by + 30 + r * 33, f"{3 * g + r + 1},{vsub}", size=16))
    write("chapter5/groupbysumm.svg", svg(556, 302, "\n".join(b)))


architecture()
code_something()
dark_magic()
map_diagram()
reduce_diagram()
groupbysumm()
print("done")
