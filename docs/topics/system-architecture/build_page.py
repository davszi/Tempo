"""Regenerate the How the app is built page and its component figure.

Writes three files from tracked inputs:
  - index.md: index.md.tmpl with each @@name@@ replaced by the SVG that page_figures.py draws;
  - system-architecture.html: the component map body (component_map.py) inside its <svg> element;
  - docs/figures/tempo-system-architecture.svg: extracted from that HTML by the recipe in
    docs/figures/manifest.json, whose sha256 must match.

Usage, from the repository root:
  python docs/topics/system-architecture/build_page.py           # write
  python docs/topics/system-architecture/build_page.py --check   # exit 1 if any file on disk differs
"""
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))

import component_map  # noqa: E402
import page_figures  # noqa: E402

FIGURE = "tempo-system-architecture.svg"


def page_text():
    frags = page_figures.drawings()
    template = (HERE / "index.md.tmpl").read_text(encoding="utf-8")
    names = set(re.findall(r"@@([a-z0-9-]+)@@", template))
    missing, unused = names - frags.keys(), frags.keys() - names
    if missing or unused:
        raise SystemExit(f"placeholders missing drawings: {sorted(missing)}; drawings unused: {sorted(unused)}")
    return re.sub(r"@@([a-z0-9-]+)@@", lambda m: frags[m.group(1)], template)


def html_text():
    html = (HERE / "system-architecture.html").read_text(encoding="utf-8")
    pattern = re.compile(r"(<svg\b.*?</defs>\n).*?(\n\s*</svg>)", re.S)
    if not pattern.search(html):
        raise SystemExit("system-architecture.html: no <svg> with <defs> found")
    return pattern.sub(lambda m: m.group(1) + component_map.BODY + m.group(2), html, count=1)


def figure_text(html):
    entry = json.loads((REPO / "docs/figures/manifest.json").read_text(encoding="utf-8"))[FIGURE]
    scope = {"re": re, "Path": Path}
    # The manifest recipe reads `source` and writes `output`; run it on the text in memory.
    lines = [line for line in entry["recipe"] if not line.startswith(("html = ", "Path(output)"))]
    scope["html"] = html
    for line in lines:
        exec(line, scope)
    return scope["svg"], entry["sha256"]


def main():
    check = "--check" in sys.argv[1:]
    html = html_text()
    svg, recorded = figure_text(html)
    outputs = {
        HERE / "index.md": page_text(),
        HERE / "system-architecture.html": html,
        REPO / "docs/figures" / FIGURE: svg,
    }
    stale = []
    for path, text in outputs.items():
        current = path.read_text(encoding="utf-8") if path.is_file() else None
        if current != text:
            stale.append(path.relative_to(REPO).as_posix())
            if not check:
                path.write_text(text, encoding="utf-8", newline="\n")
    digest = sha256(svg.encode("utf-8")).hexdigest()
    if digest != recorded:
        print(f"docs/figures/manifest.json: sha256 of {FIGURE} is {digest}, manifest records {recorded}")
        return 1
    for w in page_figures.warns:
        print("width estimate:", w)
    if check:
        if stale:
            print("out of date:", ", ".join(stale))
            return 1
        print("up to date")
    else:
        print("wrote:", ", ".join(stale) or "nothing changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
