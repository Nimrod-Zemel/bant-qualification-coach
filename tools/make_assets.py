#!/usr/bin/env python3
"""Draw the README pictures: the header, the social preview and one strip for each part of the skill.

    python3 tools/make_assets.py

Writes the SVG sources to assets/src/ and, when `rsvg-convert` is installed,
renders them to PNG in assets/. The READMEs show the PNG files, so they look
the same on every machine. The drawings are original to this repository and
are made of plain shapes and text, nothing traced or imported.

The pictures show the method. Every name and number in them belongs to an
invented lead, the same one the tests use.

Needs, for the PNG step only: `rsvg-convert` (librsvg) and the Inter typeface
(SIL Open Font License 1.1) installed on the machine. Neither is shipped here.
Nothing in a skill or in the tests depends on this script.

The drawing helpers and the two palettes are carried over from
american-business-playbook, grants-inkind-support-IL and bizdev-cbo, by the same author.
"""

import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
SRC = os.path.join(OUT, "src")
LQ, RQ = chr(0x201C), chr(0x201D)

RED, AMBER, GREEN = "#E5534B", "#F2B134", "#3FB27F"

DARK = {
    "name": "dark",
    "bg1": "#0E1830", "bg2": "#18284D",
    "ink": "#F7F4EC", "muted": "#93A3C4",
    "card": "#F7F4EC", "card_opacity": "0.06", "stroke_opacity": "0.55",
}
LIGHT = {
    "name": "light",
    "bg1": "#F7F4EC", "bg2": "#EFEADD",
    "ink": "#14213D", "muted": "#5C6B8A",
    "card": "#FFFFFF", "card_opacity": "0.9", "stroke_opacity": "0.55",
}

FONT = "Inter, 'Inter Display', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
DISPLAY = "'Inter Display', Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'DejaVu Sans Mono', Menlo, Consolas, monospace"


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(width, height, p):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">\n'
        "<defs>\n"
        '  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">\n'
        '    <stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/>\n'
        "  </linearGradient>\n"
        '  <marker id="arrow" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="9" markerHeight="9" orient="auto-start-reverse">\n'
        '    <path d="M1 1 L11 6 L1 11" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>\n'
        "  </marker>\n"
        "</defs>\n"
        '<rect width="{w}" height="{h}" fill="url(#bg)"/>\n'
    ).format(w=width, h=height, bg1=p["bg1"], bg2=p["bg2"], ink=p["ink"])


def text(x, y, content, p, size=24, weight=400, fill=None, opacity=1.0, anchor="start", family=FONT, spacing=0):
    return (
        '<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
        'fill-opacity="{opacity}" text-anchor="{anchor}" letter-spacing="{spacing}">{content}</text>\n'
    ).format(x=x, y=y, family=family, size=size, weight=weight, fill=fill or p["ink"], opacity=opacity,
             anchor=anchor, spacing=spacing, content=esc(content))


def card(x, y, w, h, p, radius=18):
    return (
        '<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{card}" fill-opacity="{co}" '
        'stroke="{ink}" stroke-opacity="{so}" stroke-width="2"/>\n'
    ).format(x=x, y=y, w=w, h=h, r=radius, card=p["card"], co=p["card_opacity"], ink=p["ink"], so=p["stroke_opacity"])


def bubble(x, y, w, h, p, radius=22):
    """A speech bubble drawn as one outline: a rounded card with a tail under its left corner."""
    r = radius
    d = (
        "M{x1} {y} H{x2} A{r} {r} 0 0 1 {xr} {y1} V{y2} A{r} {r} 0 0 1 {x2} {yb} "
        "H{near} L{tip} {yt} L{far} {yb} H{x1} A{r} {r} 0 0 1 {x} {y2} V{y1} A{r} {r} 0 0 1 {x1} {y} Z"
    ).format(x=x, y=y, r=r, x1=x + r, x2=x + w - r, xr=x + w, y1=y + r, y2=y + h - r, yb=y + h, yt=y + h + 26,
             near=x + 66, tip=x + 30, far=x + 38)
    return (
        '<path d="{d}" fill="{card}" fill-opacity="{co}" stroke="{ink}" stroke-opacity="{so}" stroke-width="2" '
        'stroke-linejoin="round"/>\n'
    ).format(d=d, card=p["card"], co=p["card_opacity"], ink=p["ink"], so=p["stroke_opacity"])


def bar(x, y, w, p, opacity=0.38, height=10, color=None):
    return '<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{c}" fill-opacity="{o}"/>\n'.format(
        x=x, y=y, w=w, h=height, c=color or p["ink"], o=opacity)


def dot(cx, cy, r, color, opacity=1.0):
    return '<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}" fill-opacity="{o}"/>\n'.format(cx=cx, cy=cy, r=r, c=color, o=opacity)


def ring(cx, cy, r, p):
    """An empty place: something nobody has filled in yet."""
    return '<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ink}" stroke-opacity="0.5" stroke-width="2" stroke-dasharray="4 5"/>\n'.format(
        cx=cx, cy=cy, r=r, ink=p["ink"])


def ask(cx, cy, color, p):
    """A small round question mark: one thing still to ask."""
    return dot(cx, cy, 15, color) + text(cx, cy + 7, "?", p, size=20, weight=800, fill="#FFFFFF", anchor="middle")


def number(cx, cy, value, p, color=GREEN, opacity=1.0):
    """A step in an order."""
    return dot(cx, cy, 15, color, opacity) + text(cx, cy + 7, str(value), p, size=19, weight=800, fill="#FFFFFF", anchor="middle")


def arrow(x1, y1, x2, y2, p):
    return (
        '<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ink}" stroke-opacity="0.8" stroke-width="2.5" '
        'stroke-linecap="round" marker-end="url(#arrow)"/>\n'
    ).format(x1=x1, y1=y1, x2=x2, y2=y2, ink=p["ink"])


def tick(cx, cy, p):
    return dot(cx, cy, 15, GREEN) + (
        '<path d="M{a} {b} l5 6 l10 -12" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" '
        'stroke-linejoin="round"/>\n'
    ).format(a=cx - 7, b=cy + 1)


def cross(cx, cy, p):
    return dot(cx, cy, 15, RED) + (
        '<path d="M{a} {b} l10 10 M{c} {b} l-10 10" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>\n'
    ).format(a=cx - 5, b=cy - 5, c=cx + 5)


def pill(x, y, w, label, color, p, size=18):
    """A small rounded label in one colour."""
    return (
        '<rect x="{x}" y="{y}" width="{w}" height="36" rx="18" fill="{c}" fill-opacity="0.16" stroke="{c}" stroke-width="2"/>\n'.format(x=x, y=y, w=w, c=color)
        + text(x + w / 2.0, y + 24, label, p, size=size, weight=700, anchor="middle")
    )


def said(words):
    """A line somebody said, in curly quotes."""
    return LQ + words + RQ


def caption(cx, words, p):
    return text(cx, 362, words, p, size=20, fill=p["muted"], anchor="middle")


# --------------------------------------------------------------------- header

def cover(w, h, left, right, big, scale):
    """The name, the promise, and three things said about a lead with what each one is worth."""
    p = DARK
    out = [svg_open(w, h, p)]
    size = lambda value: int(round(value * scale))
    for index, color in enumerate((GREEN, AMBER, RED)):
        out.append(dot(left + size(12) + index * size(34), 150, size(11), color))
    out.append(text(left, 210, "A SKILL FOR EARLY-STAGE FOUNDERS", p, size=size(21), weight=600, fill=p["muted"], spacing=3))
    out.append(text(left - 4, 210 + size(108), "BANT", p, size=big, weight=800, family=DISPLAY, spacing=-3))
    out.append(text(left - 4, 210 + size(108) + big + 2, "Coach", p, size=big, weight=800, family=DISPLAY, spacing=-3))
    base = 210 + size(108) + big + 2
    out.append(text(left, base + size(68), "Where a lead stands, from evidence.", p, size=size(34), weight=500, opacity=0.92))
    out.append(text(left, base + size(116), "A score, what is missing, the next question. You decide.", p, size=size(22), fill=p["muted"]))
    rows = [
        (said("They loved the demo!"), AMBER, "your impression: level 1", 366),
        (said("We lose 12 hours a week on it."), GREEN, "a number they gave: level 3", 496),
        (said("No budget before next year."), RED, "an answer, not a gap", 462),
    ]
    y = 96
    for quote, color, meaning, width in rows:
        x = right
        out.append(bubble(x, y, size(width), 70, p))
        out.append(text(x + 30, y + 45, quote, p, size=size(27), weight=500))
        out.append(
            '<path d="M{a} {b} v26 h30" fill="none" stroke="{ink}" stroke-opacity="0.55" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" marker-end="url(#arrow)"/>\n'.format(a=x + 96, b=y + 82, ink=p["ink"])
        )
        out.append(dot(x + 152, y + 108, 10, color))
        out.append(text(x + 174, y + 116, meaning, p, size=size(23), weight=600, opacity=0.95))
        y += 164
    out.append("</svg>\n")
    return "".join(out)


def header():
    """The banner at the top of the README, 1600 by 640."""
    return cover(1600, 640, left=96, right=980, big=104, scale=1.0)


def social_preview():
    """The same cover at 1280 by 640, the size GitHub asks for a social preview."""
    return cover(1280, 640, left=72, right=744, big=88, scale=0.86)


# ---------------------------------------------------------------------- strips

# The example lead of the pictures: the invented one in tests/fixtures/northwind.json.
SCORE = (("N", "Need", 3, False), ("A", "Authority", 2, False), ("B", "Budget", 0, True), ("T", "Timeline", 1, False))


def level_dots(x, y, level, p):
    """Three places for a level: a filled dot for each level reached, an empty ring for the rest."""
    out = []
    for index in range(3):
        cx = x + index * 34
        out.append(dot(cx, y, 11, GREEN) if index < level else ring(cx, y, 11, p))
    return "".join(out)


def score_strip(p):
    """Evidence and the score: a quote checked against its source, and a level for each letter."""
    out = [svg_open(1600, 400, p)]
    out.append(card(96, 44, 690, 280, p))
    out.append(text(126, 88, "what the customer said", p, size=22, weight=700))
    out.append(pill(560, 62, 200, "found in the transcript", GREEN, p, size=16))
    out.append(text(126, 150, LQ + "We lose about twelve hours a week", p, size=24, weight=500))
    out.append(text(126, 184, "keying claims in by hand." + RQ, p, size=24, weight=500))
    out.append(arrow(150, 206, 150, 244, p))
    out.append(pill(126, 256, 92, "need", GREEN, p))
    out.append(text(236, 281, "a number the customer gave: level 3", p, size=20, weight=600))
    out.append(caption(441, "every line of evidence names a sign from a closed list", p))
    out.append(card(846, 44, 686, 280, p))
    out.append(text(876, 88, "the score", p, size=22, weight=700))
    out.append(text(1502, 90, "N3 A2 B0- T1", p, size=24, weight=700, anchor="end", family=MONO))
    for index, (letter, name, level, against) in enumerate(SCORE):
        y = 136 + index * 50
        out.append(text(884, y + 8, letter, p, size=24, weight=800, family=DISPLAY))
        out.append(text(920, y + 7, name, p, size=20, weight=500))
        out.append(level_dots(1070, y, level, p))
        if against:
            out.append(pill(1190, y - 18, 200, "answered against", RED, p, size=16))
    out.append(text(1502, 300, "6 of 12", p, size=22, weight=700, anchor="end"))
    out.append(caption(1189, "a level for each letter, from the evidence only", p))
    out.append("</svg>\n")
    return "".join(out)


def question_strip(p):
    """What is missing and the next question: the open signs, and one question picked by a table."""
    out = [svg_open(1600, 400, p)]
    out.append(card(96, 44, 690, 280, p))
    out.append(text(126, 88, "still open", p, size=22, weight=700))
    missing = (("how new solutions get approved there", "budget", True), ("who else is involved in the decision", "authority", True),
               ("why now, and what the trigger is", "timeline", True), ("an approved procurement budget", "answered no", False))
    for index, (label, letter, open_sign) in enumerate(missing):
        y = 132 + index * 50
        out.append(ask(142, y, AMBER, p) if open_sign else cross(142, y, p))
        out.append(text(172, y + 7, label, p, size=19, weight=500, opacity=1.0 if open_sign else 0.6))
        out.append(text(756, y + 7, letter, p, size=17, weight=600, anchor="end", fill=p["muted"]))
    out.append(caption(441, "what is missing, and what was already answered", p))
    out.append(card(846, 44, 686, 280, p))
    out.append(text(876, 88, "the next question", p, size=22, weight=700))
    out.append(pill(1310, 62, 196, "from the guide's bank", GREEN, p, size=16))
    out.append(text(876, 150, LQ + "How do new technology solutions", p, size=23, weight=500))
    out.append(text(876, 184, "usually get approved at your company?" + RQ, p, size=23, weight=500))
    out.append(cross(892, 262, p))
    out.append(text(922, 269, said("What's your budget?"), p, size=20, weight=500, opacity=0.6))
    out.append(text(1502, 269, "the guide says not to ask", p, size=17, weight=600, anchor="end", fill=p["muted"]))
    out.append(caption(1189, "one question, from the lowest letter up", p))
    out.append("</svg>\n")
    return "".join(out)


def advice_strip(p):
    """The recommendation with the three things that go with it, and the founder's decision beside it."""
    out = [svg_open(1600, 400, p)]
    out.append(card(96, 44, 690, 280, p))
    out.append(text(126, 88, "the recommendation", p, size=22, weight=700))
    out.append(pill(546, 62, 214, "a recommendation only", AMBER, p, size=16))
    out.append(text(126, 140, "go deeper in discovery before moving forward", p, size=21, weight=600))
    with_it = ("what it rests on", "what the engine does not see", "a question back to you")
    for index, label in enumerate(with_it):
        y = 186 + index * 44
        out.append(number(142, y, index + 1, p, color=AMBER))
        out.append(text(172, y + 7, label, p, size=19, weight=500))
    out.append(caption(441, "never alone: three things go with it", p))
    out.append(card(846, 44, 686, 280, p))
    out.append(text(876, 88, "your decision", p, size=22, weight=700))
    choices = (("go on with discovery", "recommended", False), ("move to a Proof of Value", "yours, recorded", True),
               ("release, or defer and come back", "", False))
    for index, (label, note, chosen) in enumerate(choices):
        y = 140 + index * 56
        out.append(dot(892, y, 11, GREEN) if chosen else ring(892, y, 11, p))
        out.append(text(920, y + 7, label, p, size=20, weight=700 if chosen else 500, opacity=1.0 if chosen else 0.6))
        if note:
            out.append(text(1502, y + 7, note, p, size=17, weight=600, anchor="end", fill=p["muted"]))
    out.append(caption(1189, "the founder decides, also against the score", p))
    out.append("</svg>\n")
    return "".join(out)


STRIPS = (("the-score", score_strip), ("the-next-question", question_strip), ("the-recommendation", advice_strip))


def drawings():
    files = [("header", header()), ("social-preview", social_preview())]
    for name, maker in STRIPS:
        files.append((name, maker(DARK)))
        files.append((name + "-light", maker(LIGHT)))
    return files


def main():
    os.makedirs(SRC, exist_ok=True)
    renderer = shutil.which("rsvg-convert")
    made = drawings()
    for name, svg in made:
        source = os.path.join(SRC, name + ".svg")
        with open(source, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(svg)
        if renderer:
            subprocess.run([renderer, "--format", "png", "--output", os.path.join(OUT, name + ".png"), source], check=True)
    print("%d drawings written to assets/src/%s" % (len(made), "" if renderer else " (rsvg-convert not found: no PNG files rendered)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
