# Development conventions

Project-specific conventions that hold across several pages or tools. Shared
rules stay in the pinned kit; this file holds only what TEMPO chose.

## Figure colours

Colour meanings in the figures, mockups and slide faces of the Learning pages
(`docs/topics/learning-*/index.md`) and of the Repeating pages
(`docs/topics/repeating-*/index.md`), drawn by
`docs/topics/learning-redesign/learning_figures.py` with the styles in
`docs/topics/learning-redesign/learning-redesign.css`). Each colour marks one
thing; every coloured item also carries a text label or a legend entry, so
colour never carries a meaning alone
([figures](../../.docs-kit/rules/writing/figures.md#figures-and-comparisons)).
Colours are the theme's palette names.

| Colour | Marks | Where it holds |
|---|---|---|
| `accent` | The player: their own moves, their choices at a split, and their counter of new moves | Learning and Repeating pages |
| `blue` | The opponent: the opponent's moves, the opponent's choices at a split, and the share or reach of an opponent move | Learning and Repeating pages |
| `secondary` | Repeating: learned lines kept by reviews | Learning and Repeating pages |
| `orange` | A warning: a recommendation gone past, such as a batch over the recommended size or overdue reviews; on the Repeating pages also the forgetting date and a line to relearn | Learning and Repeating pages |
| `red` | A mistake: a wrong move in a session or review | Learning and Repeating pages |
| Neutral (`bright`, `text`, `muted`) | Everything else, batches included: batch 1 or the current batch in `bright`, later batches in `muted`, a move or line not kept dotted in `muted` | Learning and Repeating pages |

Batches never take a hue: a batch is a place in a sequence, not a kind of
move, so batches are told apart by brightness, numbers and labels. A state of
a control, such as a pressed button, is outside this table.

Since 2026-12-10 every Learning page follows the table, and since 2026-12-14 the five Repeating pages.
