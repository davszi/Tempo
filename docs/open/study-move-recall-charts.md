# Open: redraw the charts of "Line-level or per-move recall" as drawings

Status: open, not started. The owner decided on 2026-11-29 to record this as
open work instead of changing the charts. His words: "6 put it as open in that
repo". The question he answered: the six charts of the page are built from
HTML boxes, not drawn as drawings, so on a phone they are wider than the
screen and are dragged sideways, while every other figure on the site now fits
its column and opens enlarged on a tap. The choice was to redraw them as
drawings so they behave like all others, or to leave them. No redraw is
approved.

## What is verified

Source inspected at `e7b6ddb`; page built with `docsite.py build` and measured
with a Playwright script on 2026-11-29.

- **The charts.** The page
  [Line-level or per-move recall](../topics/study-move-recall/index.md)
  (`study-move-recall.html`) holds six figures: Figure 1 `fig-gap` (gap
  closed per arm), Figure 2 `fig-bar` (the bar), Figure 3 `fig-verdicts`
  (verdicts), Figure 4 `fig-length` (pass rate by line length), Figure 5
  `fig-days` (days error per arm) and Figure 6 `fig-shipped` (pass chance
  at the due date).
- **How they are built.** Each is a `<div class="smr smr-stack">` of HTML
  and CSS (bars as `<i style="--v:...">` boxes in a grid, the bar as a flow
  of `.smr-node` boxes). The page source is the generator: no script draws
  them, and the figures are not SVG. The styles are in
  [`study-move-recall.css`](../topics/study-move-recall/study-move-recall.css),
  where `.smr-scroll > .smr {min-width:620px;}` forces each chart to be 620 px
  wide. The same page also repeats three of these charts on slide faces,
  which sit in the slide canvas and do not scroll.
- **Measured width, `scrollWidth` against `clientWidth` of the scroll box of
  each chart (class `smr-scroll`).**

  | Window | Figures 1 to 6 |
  |---|---|
  | 390 px | `scrollWidth` 620 px, `clientWidth` 291 px, so each chart is 329 px wider than its box and is dragged sideways; the page itself does not overflow (`scrollWidth` 390 px) |
  | 1920 px | `scrollWidth` 1383 px equals `clientWidth` 1383 px, so nothing scrolls |

- **Scroll regions that stay correct only because these charts scroll.** The
  six wrappers `<div class="smr-scroll" role="region" aria-label="Figure N,
  ...; scroll horizontally on narrow screens" tabindex="0"
  data-reader-horizontal>` in the page source. At 390 px each is a real
  horizontal scroll region, so the role, label and focus stop are right today.
- **Not part of this item.** The five table wrappers on the same page
  (`<div class="scroll" role="region" ...>` around a table with a
  `min-width` of 520 to 720 px) hold tables, which keep their scroll boxes.
  The figure wrappers of the topic `move-recall` are a separate matter: they
  lost their scroll region with the move to kit 6.2.0 (worklog, 2026-11-29);
  do not edit them here.

## The two choices

- **Redraw the six charts as drawings.** Replace each HTML chart by an
  inline SVG that fits its column and opens enlarged on a tap, like the other
  figures of the site; labels at least 11 px in a window of 1280 px or wider
  (`.docs-kit/rules/writing/figures.md`, "Figures and comparisons"). Cost: six
  redrawn figures and a rewrite of the `.smr` bar and flow styles.
- **Leave them.** The charts stay HTML boxes that scroll sideways on a phone.
  The six scroll regions then stay as they are. Cost: this page keeps
  behaving unlike every other figure on the site.

The owner has not chosen between them. The next step is his choice.

## What closes it

- If redrawn: all six charts are drawings that fit the column at 390 px and
  1920 px (`scrollWidth` equal to `clientWidth` for each) and open enlarged on
  a tap, and the six `smr-scroll` wrappers lose `role="region"`,
  `tabindex="0"`, `data-reader-horizontal`, their "scroll horizontally"
  `aria-label` and the `.smr-scroll` min-width rule **in the same change**, so
  that no focusable scroll region is left around a chart that does not scroll.
  The page is rendered at a narrow and a wide width to check it. Then delete
  this record and its line in [`OPEN.md`](OPEN.md), as the worklog records the
  landing.
- If left: the owner says so, and this record and its line are deleted with
  that decision recorded in the worklog.
