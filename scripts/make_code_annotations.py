"""Draw the annotated-code figures of the notes as SVG.

Each figure repeats a code chunk of the notes, outlines the parts that matter with
coloured boxes, numbers them in the left gutter, and explains each number next to
the code (short code) or below it (wide code).

Run from the root of the notes:  python3 scripts/make_code_annotations.py
Writes images/chapterN/annot_*.svg.

The code is copied by hand from the chunks in the notes: if you change a chunk,
change its copy in FIGURES too. Explanations accept `code` and **bold**.
"""
import os
import re
import sys
from html import escape

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"

# ---- look ---------------------------------------------------------------------
W = 700                                   # the width of the book's text column, so figures show at 1:1
SANS = "Helvetica, Arial, 'Liberation Sans', sans-serif"
MONO = "Menlo, Consolas, 'DejaVu Sans Mono', 'Liberation Mono', monospace"
INK = "#373a3c"                           # body text of the cosmo theme
INLINE_CODE = "#7d12ba"                   # inline code of the cosmo theme
PANEL_BG, PANEL_EDGE = "#f1f3f5", "#e3e6ea"  # Quarto code block
# Categorical palette of the dataviz reference (blue left out: it marks the
# original text while we compare), ordered so neighbours stay apart under
# colour blindness (worst neighbouring CVD Delta E 15.3).
PALETTE = ["#eb6834", "#6250d6", "#e87ba4", "#008300", "#eda100", "#e34948"]

CODE_FS, LH = 13.5, 22                    # code font size, code line height
CW = CODE_FS * 0.6                        # monospace advance
TEXT_FS, TEXT_LH, INLINE_FS = 15, 21, 13.5  # explanations
R = 10                                    # badge radius
RIGHT_MAX = 380                           # wider code panels put explanations below

# Quarto's "arrow" highlighting, as used by the book
SYN = {"comment": ("#5E5E5E", None), "string": ("#20794D", None),
       "number": ("#AD0000", None), "constant": ("#8f5902", None),
       "keyword": ("#003B4F", "bold"), "assign": ("#003B4F", None),
       "operator": ("#5E5E5E", None), "function": ("#4758AB", None),
       "plain": ("#111111", None)}
KEYWORDS = {"function", "if", "else", "for", "in", "while", "repeat", "next", "break"}
CONSTANTS = {"TRUE", "FALSE", "NULL", "NA", "Inf", "NaN"}
TOKEN = re.compile(r"""(?P<comment>\#.*)|(?P<string>"[^"]*"|'[^']*')
    |(?P<number>\d+\.?\d*)|(?P<name>[A-Za-z_.][A-Za-z0-9_.]*)
    |(?P<op><-|\|>|%%|==|<=|>=|!=|&&|\|\||[-+*/^<>=!&|:$~])|(?P<other>\S)""", re.X)

# Arial advance widths (em) for ASCII 32..126; Helvetica and Liberation Sans match
AR = [0.2778, 0.2778, 0.355, 0.5562, 0.5562, 0.8892, 0.667, 0.1909, 0.333, 0.333, 0.3892, 0.584,
      0.2778, 0.333, 0.2778, 0.2778] + [0.5562] * 10 + [0.2778, 0.2778, 0.584, 0.584, 0.584,
      0.5562, 1.0151, 0.667, 0.667, 0.7222, 0.7222, 0.667, 0.6108, 0.7778, 0.7222, 0.2778, 0.5,
      0.667, 0.5562, 0.833, 0.7222, 0.7778, 0.667, 0.7778, 0.7222, 0.667, 0.6108, 0.7222, 0.667,
      0.9438, 0.667, 0.667, 0.6108, 0.2778, 0.2778, 0.2778, 0.4692, 0.5562, 0.333, 0.5562, 0.5562,
      0.5, 0.5562, 0.5562, 0.2778, 0.5562, 0.5562, 0.2222, 0.2222, 0.5, 0.2222, 0.833, 0.5562,
      0.5562, 0.5562, 0.5562, 0.333, 0.5, 0.2778, 0.5562, 0.5, 0.7222, 0.5, 0.5, 0.5, 0.334,
      0.2598, 0.334, 0.584]
AB = [0.2778, 0.333, 0.4741, 0.5562, 0.5562, 0.8892, 0.7222, 0.2378, 0.333, 0.333, 0.3892, 0.584,
      0.2778, 0.333, 0.2778, 0.2778] + [0.5562] * 10 + [0.333, 0.333, 0.584, 0.584, 0.584, 0.6108,
      0.9751, 0.7222, 0.7222, 0.7222, 0.7222, 0.667, 0.6108, 0.7778, 0.7222, 0.2778, 0.5562,
      0.7222, 0.6108, 0.833, 0.7222, 0.7778, 0.667, 0.7778, 0.7222, 0.667, 0.6108, 0.7222, 0.667,
      0.9438, 0.667, 0.667, 0.6108, 0.333, 0.2778, 0.333, 0.584, 0.5562, 0.333, 0.5562, 0.6108,
      0.5562, 0.6108, 0.5562, 0.333, 0.6108, 0.6108, 0.2778, 0.2778, 0.5562, 0.2778, 0.8892,
      0.6108, 0.6108, 0.6108, 0.6108, 0.3892, 0.5562, 0.333, 0.6108, 0.5562, 0.7778, 0.5562,
      0.5562, 0.5, 0.3892, 0.2798, 0.3892, 0.584]
NBSP = "\u00a0"
SAFETY = 1.05   # wrap as if text were 5% wider, for fonts a little wider than Arial


# ---- small helpers --------------------------------------------------------------
def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def lum(hexcol):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def on_colour(hexcol):
    """White or near-black, whichever reads better on hexcol."""
    lw, lb, lc = 1.0, lum("#1a1a1a"), lum(hexcol)
    return "#ffffff" if (lw + .05) / (lc + .05) >= (lc + .05) / (lb + .05) else "#1a1a1a"


def badge(cx, cy, n, col):
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{R}" fill="{col}"/>'
            f'<text x="{f(cx)}" y="{f(cy + 4.3)}" font-size="12.5" font-weight="bold" '
            f'text-anchor="middle" fill="{on_colour(col)}">{n}</text>')


def width(s, style):
    if style == "mono":
        return len(s) * INLINE_FS * 0.6
    table = AB if style == "bold" else AR
    return sum(table[ord(c) - 32] if 32 <= ord(c) < 127 else 0.6 for c in s) * TEXT_FS


# ---- code panel -----------------------------------------------------------------
def tokens(line):
    """(column, text, class) for every non-blank token of an R line."""
    out = []
    for m in TOKEN.finditer(line):
        kind, txt = m.lastgroup, m.group()
        if kind == "name":
            rest = line[m.end():].lstrip()
            kind = ("keyword" if txt in KEYWORDS else "constant" if txt in CONSTANTS
                    else "function" if rest.startswith("(") else "plain")
        elif kind == "op":
            kind = "assign" if txt in ("<-", "=") else "operator"
        elif kind == "other":
            kind = "plain"
        out.append((m.start(), txt, kind))
    return out


def code_line(line, x0, y):
    """One line of code; every glyph sits on the monospace grid, whatever the font."""
    spans = []
    for col, txt, kind in tokens(line):
        fill, weight = SYN[kind]
        for m in re.finditer(r"\S+", txt):          # no spaces: nothing for SVG to collapse
            c0 = col + m.start()
            xs = " ".join(f(x0 + (c0 + i) * CW) for i in range(len(m.group())))
            wt = f' font-weight="{weight}"' if weight else ""
            spans.append(f'<tspan x="{xs}" fill="{fill}"{wt}>{escape(m.group())}</tspan>')
    return f'<text y="{f(y)}" font-family="{MONO}" font-size="{CODE_FS}">{"".join(spans)}</text>'


# Targets: what a box goes around.  Lines count from 1, as in the chunk.
def T(line, sub, nth=1):
    """Single-line target: the nth occurrence of sub on that line."""
    return ("text", line, sub, nth)


def L(a, b):
    """Rectangle around whole lines a..b."""
    return ("lines", a, b)


def S(la, sub_a, lb, sub_b):
    """Selection from the start of sub_a (line la) to the end of sub_b (line lb)."""
    return ("sel", la, sub_a, lb, sub_b)


def find(line, sub, nth=1):
    i = -1
    for _ in range(nth):
        i = line.index(sub, i + 1)
    return i


def resolve(code, tgt):
    """Turn a target into (first row, list of (row, col0, col1)) on the code grid."""
    kind = tgt[0]
    if kind == "text":
        _, r, sub, nth = tgt
        c = find(code[r - 1], sub, nth)
        return r, [(r, c, c + len(sub))]
    if kind == "lines":
        _, a, b = tgt
        rows = [code[r - 1] for r in range(a, b + 1)]
        c0 = min(len(s) - len(s.lstrip()) for s in rows if s.strip())
        c1 = max(len(s.rstrip()) for s in rows)
        return a, [(r, c0, c1) for r in range(a, b + 1)]
    _, la, sa, lb, sb = tgt
    ca, cb = find(code[la - 1], sa), find(code[lb - 1], sb) + len(sb)
    m = max(len(code[r - 1].rstrip()) for r in range(la, lb + 1))   # like an editor selection
    rows = [(la, ca, m)] + [(r, 0, m) for r in range(la + 1, lb)] + [(lb, 0, cb)]
    return la, rows


def box_path(rows, x_of, mid_of, pad, lead=None):
    """Outline of the union of per-row rectangles (rows are consecutive).
    lead: padding on the left of the first row only (default: pad)."""
    hh = LH / 2
    rects = [(x_of(c0) - pad, x_of(c1) + pad, mid_of(r) - hh, mid_of(r) + hh) for r, c0, c1 in rows]
    if lead is not None:
        x0, x1, t, b = rects[0]
        rects[0] = (x0 + pad - lead, x1, t, b)
    # shrink the first top and last bottom so neighbouring boxes do not touch
    gap = 1.5 - (pad - 3)
    x0, x1, t, b = rects[0]
    rects[0] = (x0, x1, t + gap, b)
    x0, x1, t, b = rects[-1]
    rects[-1] = (x0, x1, t, b - gap)
    if len(rects) > 1 and all(r[:2] == rects[0][:2] for r in rects):
        rects = [(rects[0][0], rects[0][1], rects[0][2], rects[-1][3])]
    pts = []
    for x0, x1, t, b in rects:                      # down the right side
        pts += [(x1, t), (x1, b)]
    for x0, x1, t, b in reversed(rects):            # up the left side
        pts += [(x0, b), (x0, t)]
    clean = [p for i, p in enumerate(pts) if p != pts[i - 1]]
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in clean) + " Z"


# ---- explanations ---------------------------------------------------------------
def words_of(s):
    """Split rich text into words; each word is a list of (text, style) runs."""
    words, cur, gap = [], [], None
    for m in re.finditer(r"`([^`]+)`|\*\*([^*]+)\*\*|([^`*]+)", s):
        txt, st = ((m.group(1), "mono") if m.group(1) is not None else
                   (m.group(2), "bold") if m.group(2) is not None else (m.group(3), "sans"))
        if st == "mono" and len(txt) <= 24:     # keep short code in one piece
            txt = txt.replace(" ", NBSP)
        for i, part in enumerate(txt.split(" ")):
            if i > 0:
                if cur:
                    words.append((gap, cur))
                    cur = []
                gap = st
            if part:
                if cur and cur[-1][1] == st:
                    cur[-1] = (cur[-1][0] + part, st)
                else:
                    cur.append((part, st))
    if cur:
        words.append((gap, cur))
    return words


def wrap(s, maxw):
    lines, line, used = [], [], 0.0
    for gap, runs in words_of(s):
        w = sum(width(t, st) for t, st in runs)
        g = width(" ", gap or "sans") if line else 0
        if line and (used + g + w) * SAFETY > maxw:
            lines.append(line)
            line, used, g = [], 0.0, 0
        line.append((g, runs))
        used += g + w
    if line:
        lines.append(line)
    return lines


def text_block(lines, x, y):
    out = []
    for k, line in enumerate(lines):
        cx, spans = x, []
        for g, runs in line:
            cx += g
            for t, st in runs:
                if st == "mono":                 # glyphs on a grid, as in the code panel
                    xs = " ".join(f(cx + i * INLINE_FS * 0.6) for i in range(len(t)))
                    spans.append(f'<tspan x="{xs}" font-family="{MONO}" font-size="{INLINE_FS}" '
                                 f'fill="{INLINE_CODE}">{escape(t)}</tspan>')
                else:
                    wt = ' font-weight="bold"' if st == "bold" else ""
                    spans.append(f'<tspan x="{f(cx)}"{wt}>{escape(t)}</tspan>')
                cx += width(t, st)
        out.append(f'<text y="{f(y + k * TEXT_LH)}" font-size="{TEXT_FS}" fill="{INK}">{"".join(spans)}</text>')
    return "".join(out)


def item(n, s, x, y, w):
    """Badge plus wrapped explanation, top at y. Returns (svg, height)."""
    lines = wrap(s, w - 2 * R - 9)
    base = y + TEXT_FS
    svg = badge(x + R, base - TEXT_FS * 0.35, n, PALETTE[n - 1]) + text_block(lines, x + 2 * R + 9, base)
    return svg, len(lines) * TEXT_LH - (TEXT_LH - TEXT_FS) + 4


def plain(s):
    return s.replace("`", "").replace("**", "")


# ---- one figure -----------------------------------------------------------------
def figure(name, title, code, notes):
    code = code.strip("\n").split("\n")
    targets = [(n, *resolve(code, nt["on"])) for n, nt in enumerate(notes, 1)]

    # gutter: one badge column for each annotation sharing a row (by default
    # the target's first row; badge_row moves it)
    per_row = {}
    for n, r0, _ in targets:
        per_row.setdefault(notes[n - 1].get("badge_row", r0), []).append(n)
    slots = max(len(v) for v in per_row.values())
    gx = 9                                   # first badge column (left edge)
    maxpad = max(nt.get("pad", 3) for nt in notes)   # keep outer boxes clear of the badges
    x_code = gx + slots * (2 * R + 4) + 5 + maxpad
    longest = max(len(s.rstrip()) for s in code)
    natural = x_code + longest * CW + 16
    right = natural <= RIGHT_MAX
    pw = natural if right else W
    PT = 9
    ph = PT * 2 + len(code) * LH
    x_of = lambda c: x_code + c * CW
    mid_of = lambda r: PT + (r - 0.5) * LH

    body = [f'<rect x="0.5" y="0.5" width="{f(pw - 1)}" height="{f(ph - 1)}" rx="6" '
            f'fill="{PANEL_BG}" stroke="{PANEL_EDGE}"/>']
    # boxes, biggest first so nested ones sit on top
    order = sorted(targets, key=lambda t: -sum(c1 - c0 for _, c0, c1 in t[2]))
    for n, r0, rows in order:
        nt = notes[n - 1]
        col = PALETTE[n - 1]
        pad = nt.get("pad", 3)
        dash = ' stroke-dasharray="6 4"' if nt.get("dash") else ""
        op = "0.05" if nt.get("dash") else "0.13"
        lead = min(pad, 2) if nt["on"][0] == "sel" and len(rows) > 1 else None
        body.append(f'<path d="{box_path(rows, x_of, mid_of, pad, lead)}" fill="{col}" fill-opacity="{op}" '
                    f'stroke="{col}" stroke-width="1.8" stroke-linejoin="round"{dash}/>')
    for r, s in enumerate(code, 1):
        if s.strip():
            body.append(code_line(s.rstrip(), x_code, mid_of(r) + CODE_FS * 0.35))
    for r0, ns in per_row.items():
        for k, n in enumerate(sorted(ns)):
            body.append(badge(gx + R + k * (2 * R + 4), mid_of(r0), n, PALETTE[n - 1]))

    # explanations
    if right:
        x, y = pw + 22, 2
        for n, nt in enumerate(notes, 1):
            svg, h = item(n, nt["text"], x, y, W - x)
            body.append(svg)
            y += h + 12
        height = max(ph, y - 12) + 2
    else:
        top = ph + 16
        if len(notes) < 3:
            y = top
            for n, nt in enumerate(notes, 1):
                svg, h = item(n, nt["text"], 0, y, W)
                body.append(svg)
                y += h + 12
            height = y - 10
        else:
            colw, gapx = (W - 30) / 2, 30
            hs = [item(n, nt["text"], 0, 0, colw)[1] + 12 for n, nt in enumerate(notes, 1)]
            # split into two contiguous columns with the smallest tallest column
            k = min(range(1, len(hs)), key=lambda k: max(sum(hs[:k]), sum(hs[k:])))
            y = top
            for n, nt in enumerate(notes, 1):
                if n == k + 1:
                    y = top
                x = 0 if n <= k else colw + gapx
                svg, h = item(n, nt["text"], x, y, colw)
                body.append(svg)
                y += h + 12
            height = top + max(sum(hs[:k]), sum(hs[k:])) - 10

    desc = " ".join(f"({n}) {plain(nt['text'])}" for n, nt in enumerate(notes, 1))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{f(height)}" '
           f'viewBox="0 0 {W} {f(height)}" font-family="{SANS}" role="img">\n'
           f'<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n'
           + "\n".join(body) + "\n</svg>\n")
    with open(os.path.join(OUT, name), "w") as fh:
        fh.write(svg)
    print(f"{name}: {W} x {f(height)} ({'right' if right else 'below'})")


# ---- the figures ------------------------------------------------------------------
FIGURES = [
    ("chapter2/annot_if.svg", "Anatomy of an if statement", r'''
# Assigning a value to a variable
x <- 10

# Using an if statement
if (x > 0) {
  print("x is positive")
}
''', [
        dict(on=T(5, "if (x > 0)"),
             text="R uses `if` followed by parentheses `()`, where the condition goes: a logical "
                  "expression that evaluates either to `TRUE` or `FALSE`."),
        dict(on=S(5, "{", 7, "}"),
             text="Curly braces `{}` enclose the block of code that is executed if the condition is "
                  "`TRUE`. All the code relative to the `if` goes within these brackets."),
    ]),

    ("chapter3/annot_function.svg", "Anatomy of a function", r'''
lbs_to_grams <- function(lbs) {
  grams <- 453.5924 * lbs
  return(grams)
}
''', [
        dict(on=T(1, "lbs_to_grams <-"),
             text="We assign the new function to a variable, `lbs_to_grams`, which will contain our "
                  "function: this is the name we call it with."),
        dict(on=T(1, "function(lbs)"),
             text="The `function` statement creates a new function. Its inputs (arguments) go in the "
                  "parentheses: here just `lbs`, the weight in pounds."),
        dict(on=T(3, "return(grams)"),
             text="`return()` specifies the result that the function should output: the equivalent "
                  "weight in grams."),
    ]),

    ("chapter3/annot_for.svg", "Anatomy of a for loop", r'''
for (i in 1:10) {
  print(i)
}
''', [
        dict(on=T(1, "for (i in 1:10)"),
             text="The start of the for loop. `1:10` creates a vector: the sequence of values we want "
                  "to iterate over."),
        dict(on=T(1, "i"), pad=1,
             text="The iterator `i` stores the current value. It gets updated at each step: 1, then "
                  "2, and so on up to 10."),
        dict(on=T(2, "print(i)"), pad=2.5,
             text="The code we want to repeat. Here it prints the current value of `i`."),
        dict(on=S(1, "{", 3, "}"), pad=6, badge_row=3,
             text="The whole block, between the curly braces `{}`. Once we reach the end of the "
                  "block, we restart from the top of the block, with the next value of `i`. The loop "
                  "ends when it has exhausted the sequence, i.e. when `i` has taken all values from "
                  "1 to 10."),
    ]),

    ("chapter3/annot_fibonacci.svg", "The Fibonacci loop, annotated", r'''
# Initialize the first two numbers in the sequence
fibonacci <- c(0, 1)

# Generate the next 18 numbers in the sequence
for (i in 3:20) {
  fibonacci[i] <- fibonacci[i - 1] + fibonacci[i - 2]
  # alternatively
  # fibonacci <- c(fibonacci, fibonacci[i - 1] + fibonacci[i - 2])
}
''', [
        dict(on=T(2, "fibonacci <- c(0, 1)"),
             text="Initializes the first two numbers in the Fibonacci sequence."),
        dict(on=T(5, "for (i in 3:20)"),
             text="The start of the for loop: the iterator `i` goes from 3 to 20, as positions 1 "
                  "and 2 are already filled."),
        dict(on=T(6, "fibonacci[i] <- fibonacci[i - 1] + fibonacci[i - 2]"),
             text="The code we repeat: the `i`th number is the sum of the two preceding ones. At "
                  "iteration `i` the vector is only `i - 1` long, so R **extends it** by one element "
                  "to store `fibonacci[i]`."),
        dict(on=T(8, "fibonacci <- c(fibonacci, fibonacci[i - 1] + fibonacci[i - 2])"),
             text="The alternative: `c()` concatenates an extra vector, with one element, to the end "
                  "of the existing vector."),
    ]),

    ("chapter3/annot_while.svg", "Anatomy of a while loop", r'''
i <- 1
while (i <= 10) {
  print(i)
  i <- i + 1
}
''', [
        dict(on=T(1, "i <- 1"),
             text="Initializes the counter at 1."),
        dict(on=T(2, "while (i <= 10)"),
             text="Starts the while loop. The condition `i <= 10` is checked at each step: if it's "
                  "`TRUE`, we execute the code inside the loop."),
        dict(on=T(3, "print(i)"), pad=2.5,
             text="The code we want to repeat: it prints the current value of `i`."),
        dict(on=T(4, "i <- i + 1"), pad=2.5,
             text="Crucial! It updates `i` at each step, so the condition will eventually be `FALSE`. "
                  "Without this line `i` would always be 1, and the loop would run forever."),
        dict(on=S(2, "{", 5, "}"), pad=6, badge_row=5,
             text="The whole block, between the curly braces `{}`. Once we reach the end of the "
                  "block, we go back to the top and check the condition again. The loop ends when "
                  "`i <= 10` is no longer met, i.e. when `i` is greater than 10."),
    ]),

    ("chapter3/annot_break_next.svg", "Break and next, annotated", r'''
for (i in 1:10) {
  if (i == 5) {
    next  # Skip the rest of the iteration
          # and continue with the next iteration
  }
  if (i > 8) {
    break  # Immediately terminate the loop
  }
  print(i)  # Print the current value of i
}
''', [
        dict(on=L(2, 5),
             text="The `next` statement. If `i` is equal to 5, R skips the rest of this iteration and "
                  "continues with the next one: 5 won't be printed!"),
        dict(on=L(6, 8),
             text="The `break` statement. If `i` is greater than 8, the loop ends immediately, "
                  "regardless of the loop condition: we stop at 8 and never reach 10. `break` could be an "
                  "alternative stopping condition to a while loop."),
    ]),

    ("chapter4/annot_fizzbuzz.svg", "Fizzbuzz v10299384, annotated", r'''
# A lambda that prints a message
# given a remainder
remainder_printer <- \(p, q, message)
  if (p %% q == 0) message else ""

fizzbuzz_v10299384 <- function(x) {
  f <- \(printer)
    \(x) paste0(printer(x, 3, "fizz"), printer(x, 5, "buzz"))

  # creating a new function and calling it directly!
  out <- f(remainder_printer)(x)

  if (nchar(out) == 0)
    out <- x
  out
}

fizzbuzz_v10299384(15)
fizzbuzz_v10299384(7)
''', [
        dict(on=L(3, 4),
             text="`remainder_printer` is a lambda with three arguments. If `p` is divisible by `q` "
                  "(`p %% q == 0`) it returns `message`, otherwise an empty string `\"\"`."),
        dict(on=L(6, 16), pad=7, dash=True,
             text="`fizzbuzz_v10299384` takes our number, `x`, and returns the FizzBuzz string. "
                  "Inside it, boxes 3 to 6."),
        dict(on=T(7, "f <- \\(printer)"),
             text="`f` is a lambda whose only argument, `printer`, is itself a function. What `f` "
                  "returns is not a value but a new function: box 4."),
        dict(on=T(8, '\\(x) paste0(printer(x, 3, "fizz"), printer(x, 5, "buzz"))'),
             text="The function returned by `f`: it takes `x` and pastes together "
                  "`printer(x, 3, \"fizz\")` and `printer(x, 5, \"buzz\")`."),
        dict(on=T(11, "f(remainder_printer)(x)"),
             text="Two calls in a row. `f(remainder_printer)` builds a new function, with no name; "
                  "`(x)` then calls it straight away. The result: \"fizz\", \"buzz\", \"fizzbuzz\" "
                  "or \"\"."),
        dict(on=L(13, 14),
             text="If the result is an empty string (zero characters, checked with `nchar`), we "
                  "return `x` instead."),
    ]),

    ("chapter5/annot_pipe.svg", "A pipe, step by step", r'''
x <- 1:10 # create a vector with the first 10 integers
x |> sum() |> log()
''', [
        dict(on=T(2, "x", 1),
             text="We start with the vector `x`, containing the numbers from 1 to 10."),
        dict(on=T(2, "|> sum()"),
             text="The pipe passes `x` to `sum()` as its first argument: `sum(x)` is 55."),
        dict(on=T(2, "|> log()"),
             text="The result, 55, is passed on to `log()`, which calculates its natural logarithm."),
    ]),

    ("chapter5/annot_ggplot.svg", "Anatomy of a ggplot", r'''
ggplot(mtcars, aes(x=mpg)) +
  geom_histogram(binwidth=5)
''', [
        dict(on=T(1, "ggplot(mtcars, aes(x=mpg))"),
             text="Initializes a ggplot object. `mtcars` is the data frame we take the data from, and "
                  "`aes(x=mpg)` sets the aesthetic mappings: how variables in the data are mapped to "
                  "visual properties of the plot. Here, `mpg` goes on the x-axis."),
        dict(on=T(1, "+"),
             text="The plus operator adds layers to the plot. You can chain as many as you want."),
        dict(on=T(2, "geom_histogram(binwidth=5)"),
             text="Adds a histogram layer. Geometries can have different options: `binwidth` sets "
                  "the width of the bins. Try to change it and see what happens."),
    ]),
]

if __name__ == "__main__":
    for name, title, code, notes in FIGURES:
        figure(name, title, code, notes)
