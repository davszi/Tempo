"""Draw the chess boards of the Learning and Repeating page.

The page `docs/topics/app-practice/index.md` marks each board with a pair of
comments, `<!-- board:NAME -->` and `<!-- /board -->`; this script writes the
inline SVG between them. The boards place piece images from
`docs/figures/chess-piece-<code>.svg`, which this script also writes: the "Chunky"
piece set by RhosGFX (CC0, from the Lichess project), taken from the app's
`frontend/src/assets/pieces.json` (set `rhosgfx`) and coloured with the app's
Forest theme (`frontend/src/lib/appearance.ts`).

Run from the repository root:

    python docs/topics/app-practice/board_figures.py          # write
    python docs/topics/app-practice/board_figures.py --check  # compare only

`--check` exits 1 when the page or a piece file differs from what the script
would write. The positions are drawings of the app's rules, not captures.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PAGE = ROOT / "docs/topics/app-practice/index.md"
PIECE_SOURCE = ROOT / "frontend/src/assets/pieces.json"
FIGURES = ROOT / "docs/figures"
PIECE_HREF = "../figures/chess-piece-"   # from the built page, docs/html/

# Forest theme, frontend/src/lib/appearance.ts: [dark, light] per side, and the board squares.
PIECE_COLOURS = {"w": ("#1d3527", "#fbfaf1"), "b": ("#1f3a2c", "#cfe3d6")}
LIGHT, DARK, LAST_MOVE = "#ecf1e8", "#7e9c85", "#d8c66a"
S = 50  # square size in the 400 x 400 board

# The worked-example line, catalog line 2446 (app-practice.md, "What one session saves"):
# after 1.e4 e5 White plays Nf3.
AFTER_E4_E5 = ["e2e4", "e7e5"]


def mix(a, b, t):
    rgb = lambda v: [int(v[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(rgb(a), rgb(b)))


def piece_svg(source, code):
    """One piece as a standalone SVG with literal fills (the app mixes the same shades at run time)."""
    dark, light = PIECE_COLOURS[code[0]]
    classes = dict(re.findall(r"\.(cls-\d+)\{fill:%%([\d.]+)%%\}", source))
    body = re.sub(r"^<svg[^>]*>|</svg>$", "", source)
    body = re.sub(r"<defs>.*?</defs>", "", body, flags=re.S)
    body = re.sub(r'<g id="Lichess">', "<g>", body)
    body = re.sub(r'class="(cls-\d+)"', lambda m: f'fill="{mix(dark, light, float(classes[m.group(1)]))}"', body)
    body = re.sub(r'style="fill:%%([\d.]+)%%"', lambda m: f'fill="{mix(dark, light, float(m.group(1)))}"', body)
    assert "%%" not in body and "class=" not in body and "style=" not in body, code
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72">'
            f"<!-- Chunky chess piece by RhosGFX, CC0, from the Lichess project; Forest colours -->{body}</svg>\n")


def start_position():
    pos = {}
    for f, p in zip("abcdefgh", "RNBQKBNR"):
        pos[f + "1"], pos[f + "2"], pos[f + "7"], pos[f + "8"] = "w" + p, "wP", "bP", "b" + p
    return pos


def position(moves):
    pos = start_position()
    for m in moves:
        pos[m[2:4]] = pos.pop(m[0:2])
    return pos


def centre(square):
    return "abcdefgh".index(square[0]) * S + S // 2, (8 - int(square[1])) * S + S // 2


def arrow(frm, to, tone, dashed=False):
    """A move arrow from square centre to square centre; its look comes from the page CSS."""
    (x1, y1), (x2, y2) = centre(frm), centre(to)
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    bx, by = x2 - ux * 26, y2 - uy * 26       # head base
    px, py = -uy * 13, ux * 13                # half head width
    dash = ' stroke-dasharray="10 9"' if dashed else ""
    r = lambda v: f"{v:.0f}"
    return (f'<g class="lr-arr {tone}"><path class="lr-shaft" d="M{r(x1 + ux * 8)} {r(y1 + uy * 8)}L{r(bx)} {r(by)}"{dash}/>'
            f'<path class="lr-head" d="M{r(x2)} {r(y2)}L{r(bx + px)} {r(by + py)}L{r(bx - px)} {r(by - py)}Z"/></g>')


def marker(square, label, tone):
    x, y = centre(square)
    return f'<g class="lr-mark {tone}"><circle cx="{x}" cy="{y}" r="19"/><text x="{x}" y="{y + 6}" text-anchor="middle">{label}</text></g>'


def board(moves, overlay, label, last=("e7", "e5")):
    dark = "".join(f"M{c * S} {r * S}h{S}v{S}h-{S}z" for r in range(8) for c in range(8) if (r + c) % 2)
    marks = "".join(f'<rect x="{centre(s)[0] - S // 2}" y="{centre(s)[1] - S // 2}" width="{S}" height="{S}"/>' for s in last)
    pieces = "".join(f'<image href="{PIECE_HREF}{p}.svg" x="{centre(s)[0] - 23}" y="{centre(s)[1] - 23}" width="46" height="46"/>'
                     for s, p in sorted(position(moves).items()))
    return (f'<svg class="lr-board" viewBox="0 0 400 400" role="img" aria-label="{label}">'
            f'<rect width="400" height="400" fill="{LIGHT}"/><path fill="{DARK}" d="{dark}"/>'
            f'<g fill="{LAST_MOVE}" fill-opacity=".55">{marks}</g><g>{pieces}</g>{overlay}</svg>')


BOARDS = {
    "modes-learn": lambda: board(AFTER_E4_E5, arrow("g1", "f3", "is-guide"),
                                 "Board after 1.e4 e5 with an arrow from g1 to f3: Nf3, the move the line prescribes"),
    "modes-repeat": lambda: board(AFTER_E4_E5, "",
                                  "The same board after 1.e4 e5 with no arrow: the player recalls Nf3 without help"),
    "check": lambda: board(AFTER_E4_E5,
                           arrow("c1", "f4", "is-ignored", dashed=True) + arrow("f1", "c4", "is-wrong") + arrow("g1", "f3", "is-right")
                           + marker("f3", "01", "is-right") + marker("c4", "02", "is-wrong") + marker("f4", "03", "is-ignored"),
                           "Board after 1.e4 e5 with three attempted moves: 01, Nf3, the line's move; 02, Bc4, a legal move "
                           "from another opening; 03, bishop c1 to f4, illegal because the d2 pawn blocks it"),
}

REGION = re.compile(r"(<!-- board:([a-z-]+) -->)(.*?)(<!-- /board -->)", re.S)


def page_text(current):
    names = []

    def fill(m):
        names.append(m.group(2))
        return m.group(1) + BOARDS[m.group(2)]() + m.group(4)

    text = REGION.sub(fill, current)
    assert names and set(names) <= set(BOARDS), names
    return text


def outputs():
    source = json.loads(PIECE_SOURCE.read_text(encoding="utf-8"))["rhosgfx"]
    files = {FIGURES / f"chess-piece-{code}.svg": piece_svg(svg, code).encode() for code, svg in source.items()}
    current = PAGE.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in current else "\n"
    files[PAGE] = page_text(current.replace("\r\n", "\n")).replace("\n", newline).encode("utf-8")
    return files


def main(argv):
    check = "--check" in argv
    stale = []
    for path, data in outputs().items():
        if not path.is_file() or path.read_bytes() != data:
            stale.append(path.relative_to(ROOT).as_posix())
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
    if check and stale:
        print("board figures out of date:", *stale, sep="\n  ")
        return 1
    print(("checked" if check else "wrote") + f" {len(BOARDS)} boards and 12 pieces" + (f"; updated {len(stale)} files" if stale and not check else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
