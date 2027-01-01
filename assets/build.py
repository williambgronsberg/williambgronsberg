"""Draws the profile cards. Text becomes outlines, so it looks the same on every device.

Edit the copy below, then run: pip install uharfbuzz fonttools && python assets/build.py
Needs the Inter and JetBrains Mono (or DejaVu Sans Mono) fonts. Set FONTS if yours live elsewhere.
"""
import math
import os
from html import escape
from pathlib import Path

import uharfbuzz as hb

OUT = Path(__file__).parent
FONTS = [Path(p) for p in os.environ.get("FONTS", "/usr/share/fonts:/Library/Fonts:" + str(Path.home() / "Library/Fonts")).split(":")]
BLACK, WHITE, YELLOW, GREEN, BLUE = "#0c0c0c", "#ffffff", "#F0FE71", "#0E7C50", "#2F4DF0"


def load(*names):
    for name in names:
        for root in FONTS:
            for path in root.rglob(name):
                return hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    raise SystemExit(f"Font not found: {names}")


BOLD = load("InterDisplay-Bold.otf")
SEMI = load("Inter-SemiBold.otf")
BODY = load("Inter-Medium.otf")
MONO = load("JetBrainsMono-Medium.ttf", "JetBrainsMono-Regular.ttf", "DejaVuSansMono.ttf")
CHESS = load("DejaVuSans.ttf")


def text(s, x, y, size, font=BODY, fill=WHITE, anchor="start", track=0, extra=""):
    if not s:
        return ""
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    k = size / font.face.upem
    width = sum(p.x_advance * k + track for p in buf.glyph_positions)
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    d = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ox, oy = x + pos.x_offset * k, y - pos.y_offset * k
        pen = lambda *a: " ".join(f"{ox + v * k:.1f}" if i % 2 == 0 else f"{oy - v * k:.1f}" for i, v in enumerate(a))
        f = hb.DrawFuncs()
        f.set_move_to_func(lambda a, b, _: d.append("M" + pen(a, b)))
        f.set_line_to_func(lambda a, b, _: d.append("L" + pen(a, b)))
        f.set_quadratic_to_func(lambda a, b, c, e, _: d.append("Q" + pen(a, b, c, e)))
        f.set_cubic_to_func(lambda a, b, c, e, g, h, _: d.append("C" + pen(a, b, c, e, g, h)))
        f.set_close_path_func(lambda _: d.append("Z"))
        font.draw_glyph(info.codepoint, f, None)
        x += pos.x_advance * k + track
    return f'<path fill="{fill}" d="{"".join(d)}" {extra}/>'


def lines(rows, x, y, size, lead, **kw):
    return "".join(text(r, x, y + i * lead, size, **kw) for i, r in enumerate(rows))


def save(name, w, h, label, body, css="", radius=20, gap=(0, 0)):
    # gap: clear space left and right of the card, so two cards can sit side by side on GitHub
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}" if css else ""
    style = f"<style>{css}{still}</style>" if css else ""
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-gap[0]} 0 {w + sum(gap)} {h}" role="img" aria-label="{escape(label)}">{style}'
        f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath><g clip-path="url(#card)">{body}</g></svg>\n')


def edge(h):  # keeps the black cards visible on GitHub's dark theme
    return f'<rect x="1" y="1" width="1198" height="{h - 2}" rx="19" fill="none" stroke="#33363b" stroke-width="2"/>'


def hero():
    # A mountain ("berg") in halftone: dot size is how much light hits the slope.
    peaks = [(930, 70, .80), (1120, 165, .72), (735, 215, .62)]
    step, dots = 13, []
    for row in range(34):
        for col in range(100):
            x, y = 520 + col * step + (row % 2) * step / 2, 8 + row * step
            if x > 1215:
                continue
            light = 0
            for px, py, slope in peaks:
                rough = 13 * math.sin(x / 23) + 8 * math.sin(x / 9 + px)
                if y > py + abs(x - px) * slope + rough * min(1, abs(x - px) / 40):
                    ridge = px + 26 * math.sin(y / 31) + 10 * math.sin(y / 11)
                    depth = (y - py) / 360
                    light = (1 - .55 * depth) if x > ridge else (.30 - .12 * depth)
                    break
            r = 5.6 * light * min(1, max(0, (x - 560) / 220))
            if r > .5:
                dots.append(f'<circle cx="{x:.1f}" cy="{y}" r="{r:.1f}"/>')
    save("hero.svg", 1200, 420, "William Berge Grønsberg, web designer and developer in Porsgrunn and Skien, Norway",
         f'<rect width="1200" height="420" fill="{BLACK}"/><g fill="{WHITE}">{"".join(dots)}</g>'
         + lines(["William Berge", "Grønsberg"], 56, 152, 76, 80, font=BOLD, track=-1.5)
         + lines(["Web designer and developer in Porsgrunn", "and Skien. I run Grønsberg Development."], 58, 300, 27, 38, fill="#c9c9c9") + edge(420))


def website():
    save("website.svg", 1200, 96, "Visit williambgronsberg.no",
         f'<rect width="1200" height="96" fill="{BLACK}"/><rect x="24" y="20" width="56" height="56" rx="14" fill="{YELLOW}"/>'
         f'<g fill="none" stroke="{BLACK}" stroke-width="3"><circle cx="52" cy="48" r="15"/><ellipse cx="52" cy="48" rx="6.5" ry="15"/><path d="M37 48h30"/></g>'
         + text("williambgronsberg.no", 102, 58, 29, SEMI)
         + text("See all my projects", 1168, 58, 25, fill="#b5b5b5", anchor="end") + edge(96))


def tavla():
    code = [("navn = ", WHITE, '"klassen"', YELLOW), ("print(", WHITE, 'f"Hei, {navn}!"', YELLOW)]
    cw = 28 * .6
    body = f'<rect width="1200" height="450" fill="{GREEN}"/>'
    body += text("tavla.no", 56, 116, 66, BOLD, track=-1)
    body += lines(["A coding classroom in the", "browser for Norwegian schools.", "Students write code live and", "teachers show it on the board."], 58, 178, 29, 41)
    body += lines(["TypeScript, Python,", "FastAPI, Postgres"], 58, 372, 24, 33, font=SEMI, fill="#c5f0da")
    body += f'<rect x="570" y="52" width="650" height="440" rx="18" fill="#ffffff"/><rect x="586" y="68" width="650" height="440" rx="8" fill="#14211b"/>'
    css = ""
    for i, (a, ca, b, cb) in enumerate(code):
        y = 138 + i * 52
        tail = ")" if i else ""
        n = len(a + b + tail)
        t = text(a, 626, y, 28, MONO, ca) + text(b, 626 + len(a) * cw, y, 28, MONO, cb) + text(tail, 626 + len(a + b) * cw, y, 28, MONO, ca)
        s, e = (3, 18) if i == 0 else (22, 42)
        body += f'<clipPath id="l{i}"><rect class="t{i}" x="620" y="{y - 34}" width="{n * cw + 12:.0f}" height="48"/></clipPath><g clip-path="url(#l{i})">{t}</g>'
        css += f".t{i}{{transform-origin:620px 0;animation:t{i} 9s infinite}}@keyframes t{i}{{0%,{s}%{{transform:scaleX(0);animation-timing-function:steps({n})}}{e}%,100%{{transform:scaleX(1)}}}}"
    body += f'<g class="out"><rect x="586" y="248" width="640" height="2" fill="#3a4d43"/>' + text("Hei, klassen!", 626, 330, 50, BOLD) + "</g>"
    css += ".out{animation:out 9s infinite}@keyframes out{0%,47%{opacity:0}49%,100%{opacity:1}}"
    save("tavla.svg", 1200, 450, "tavla.no, a coding classroom in the browser for Norwegian schools. Built with TypeScript, Python, FastAPI and Postgres.", body, css)


def chesscore():
    sq, left, top = 62, 48, 268
    body = f'<rect width="592" height="520" fill="{BLUE}"/>' + text("ChessCore", 46, 92, 52, BOLD, track=-.8)
    body += lines(["Chess in the terminal,", "against an AI opponent."], 47, 140, 28, 38)
    body += text("Python, Stockfish", 47, 226, 23, SEMI, "#ccd4ff")
    for r in range(5):  # ranks 4 to 1, then the edge of the board
        for c in range(8):
            if r < 4:
                body += f'<rect x="{left + c * sq}" y="{top + r * sq}" width="{sq}" height="{sq}" fill="{"#dfe4ff" if (r + c) % 2 == 0 else "#8798ff"}"/>'
    piece = lambda g, c, r, extra="": text(g, left + (c + .5) * sq, top + r * sq + 47, 54, CHESS, WHITE, "middle", extra=f'stroke="{BLACK}" stroke-width="3" paint-order="stroke" stroke-linejoin="round" {extra}')
    body += "".join(piece("♟", c, 2) for c in range(8) if c != 4)
    body += "".join(piece(g, c, 3) for c, g in enumerate("♜♞♝♛♚♝♞♜"))
    body += piece("♟", 4, 0, 'class="pawn"')
    save("chesscore.svg", 592, 520, "ChessCore, chess in the terminal against an AI opponent. Built with Python and Stockfish.", body,
         ".pawn{animation:pawn 7s infinite}@keyframes pawn{0%,20%{transform:translateY(124px);animation-timing-function:cubic-bezier(.2,0,0,1)}28%,100%{transform:none}}", gap=(0, 12))


def fjellro():
    body = f'<rect width="592" height="520" fill="{YELLOW}"/>' + text("Fjellro", 46, 92, 52, BOLD, BLACK, track=-.8)
    body += lines(["Booking for mountain", "cabins in Norway."], 47, 140, 28, 38, fill=BLACK)
    body += text("Vue, TypeScript, Firebase", 47, 226, 23, SEMI, "#53591a")
    body += '<rect x="46" y="262" width="500" height="290" rx="18" fill="#ffffff"/>'
    cx, cy = lambda c: 95 + c * 67, lambda r: 306 + r * 52
    body += f'<rect class="stay" x="{cx(3) - 25}" y="{cy(2) - 25}" width="{3 * 67 + 50}" height="50" rx="25" fill="{BLACK}"/>'
    for day in range(1, 32):  # January 2027 starts on a Friday
        c, r = (day + 3) % 7, (day + 3) // 7
        if r > 4:
            continue
        on = 14 <= day <= 17
        body += text(str(day), cx(c), cy(r) + 9, 25, SEMI, BLACK, "middle")
        if on:
            body += text(str(day), cx(c), cy(r) + 9, 25, SEMI, YELLOW, "middle", extra=f'class="d d{day - 14}"')
    css = f".stay{{animation:stay 8s infinite}}@keyframes stay{{0%,20%{{width:0;opacity:0}}21%{{width:50px;opacity:1;animation-timing-function:cubic-bezier(.2,0,0,1)}}34%,100%{{width:251px;opacity:1}}}}"
    for i in range(4):
        a = [20, 22, 24, 27][i]
        css += f".d{i}{{animation:d{i} 8s infinite}}@keyframes d{i}{{0%,{a}%{{opacity:0}}{a + 1}%,100%{{opacity:1}}}}"
    save("fjellro.svg", 592, 520, "Fjellro, booking for mountain cabins in Norway. Built with Vue, TypeScript and Firebase.", body, css, gap=(12, 0))


for draw in (hero, website, tavla, chesscore, fjellro):
    draw()
