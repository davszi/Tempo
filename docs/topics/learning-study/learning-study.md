# Studying a batch

This record holds how a player starts an opening, the study sessions of a
batch, the order of lines in a session, and what is saved. The page
[Studying a batch](index.md) explains it for people. Terms are those of the
[Learning overview, section 2](../learning-why/learning-why.md#2-terms).

## 1. Status

**Accepted (2026-12-09), implemented since 2026-12-15** (`9fae912`); acceptance, scope
and the list of differences are in the
[Learning overview, section 1](../learning-why/learning-why.md#1-status).

## 2. Starting an opening

Two steps, from "Start an opening" on the Repertoire screen:

1. **Pick the opening** from the catalog (72 families in the catalog rebuilt
   on 2026-12-08). It is learned from its family side; there is no side step
   ([Opening tree, section 5](../learning-opening-tree/learning-opening-tree.md#5-family-side-only)).
2. **Check the first batch.** The app suggests batch 1, starting with the main
   line ([Batching, section 5](../learning-redesign/learning-redesign.md#5-main-line));
   the player may change it on the tree before starting
   ([Batching, section 8](../learning-redesign/learning-redesign.md#8-adjusting-a-batch-on-the-tree)),
   then starts study session 1.

The opening joins the player's repertoire.

## 3. Schedule

R14.

- `STUDY_SESSIONS` study sessions (starting value 3), on different days.
  Finishing all three within `STUDY_WINDOW_DAYS` days (starting value 4;
  session 1 is day 0) is **strongly recommended, not a hard constraint**:
  session 2 typically falls on day 1 or 2 and session 3 on day 2 or 3, but
  the app does not lock or constrain the player to that window.
- Extra practice is allowed and saved, but at most one study session per day
  counts.
- After a pause (or after day 3), completed study sessions still count, and
  the player can finish the remaining sessions on later days without losing
  progress; finishing the remaining sessions within `STUDY_WINDOW_DAYS` days
  from the day the player returns is recommended.
- When the last study session is done, the batch has finished studying and
  its lines enter Repeating.

## 4. Study session 1

R12. Each line of the batch goes through three steps:

1. **Show.** An arrow on each new move, starting where the line leaves what
   is known, with the branch point named. In this step the player can step
   back and forward through the moves already shown, to look at them again,
   and return to where they stopped without replaying anything; looking back
   is not graded and does not change when the line is done (Bogdan,
   2026-12-07). The controls are hidden in the later steps and sessions,
   because there going back would show the answers.
2. **Fading help.** No arrow; it appears after a wrong move or on request.
3. **Recall without help.** The app plays the opponent and brings up every
   line. After a wrong move the right move is shown at once and the line goes
   on; when the line ends its mistakes are shown again; a line with a mistake
   returns later in the session. This is the same rule as study sessions 2
   and 3 (section 5; 2026-12-09, "Show right move, go on").

The session is done when every line of the batch has been played correctly
once, start to end, without help.

## 5. Study sessions 2 and 3

R13. Recall without help only.

- After a wrong move the right move is shown at once and the line goes on
  from it.
- When the line ends, its mistakes are shown again, each wrong move with the
  right one.
- A line with a mistake returns later in the session.
- Done as in study session 1: every line played correctly once.

The plan says "the right move is shown and the line returns later"; "at once,
and the line goes on" and the summary at the end of the line are the
reading applied on 2026-12-09 to reconcile the plan with the handoff
("mistakes are shown at the end of the line") and the page. It was not put
to a person for sessions 2 and 3; it is consistent with the member's decision
of the same day for step 3 of study session 1 ("Show right move, go on",
section 4), which uses the same rule.

## 6. Line order in a session

R15. The next line is the next in the batch's walk order
([Batching, section 6](../learning-redesign/learning-redesign.md#6-batch-order-default-depth-first);
2026-12-10, "Batch's walk order").

**Decided on 2026-12-23, not built.** The app still always rewinds to the
branch point and has no setting for it (`sessionStarts` in
`frontend/src/lib/studyOrder.ts`, read at `f353d09`).

- **Default (full lines):** every line in a study session is played from move 1
  to its end, so you reinforce the shared opening moves on every variation.
- **Optional setting (rewind to the branch point):** when turned on in
  settings, the first line starts from move 1, and after each line the board
  **rewinds back to the branching point** shared with the next line and
  continues from there, so shared moves are not replayed and every move of the
  batch is played once per session.

In the show step of session 1 a line's arrows start where it leaves what is
already known.

## 7. Saving and memory state

- R16. Every study attempt is saved to the practice record, with its batch,
  study session number and step, every move right or wrong, with its time.
- R17 (option 1). Study does not feed FSRS. A line's first Repeating review
  sets its starting stability and difficulty. Whether study results should
  set them instead is workstream W6 (option 3); R17 changes only if the team
  accepts W6's verdict.

## 8. Decisions

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-11-30 | Bogdan (owner), with an agent | "Proposal pending team confirmation" | Three study sessions in four days; help fades in session 1; study does not feed FSRS | Values are starting values, not measured (W5) |
| 2026-12-07 | Bogdan (owner) | (agreed in chat) | Step back and forward in the show step | — |
| 2026-12-07 | Bogdan (owner) | "option B use family side only" | No side step when starting an opening | The other side cannot be prepared |
| 2026-12-10 | the project member (Git author Priyaaaanshu) | "Batch's walk order" | Within a study session the next line is the next in the batch's walk order | The order can jump between distant branches |
| 2026-12-09 | the project member (Git author Priyaaaanshu) | "Show right move, go on" | In step 3 of study session 1, after a wrong move the right move is shown at once, the line goes on, and its mistakes are shown again at the end, as in sessions 2 and 3 | Showing the move at once gives the answer without a second unaided try, unlike a review's one retry |
| 2026-12-16 | Bogdan (owner) | "it shouldnt be a hard set rule, it should be strongly siggested , but the user shouldnt be constraind to learn in that given window" | `STUDY_WINDOW_DAYS` (4 days) is a strong recommendation, not a hard constraint; players can finish remaining study sessions after day 3 without being locked | Long gaps between study sessions may weaken retention before Repeating starts |
| 2026-12-23 | Bogdan (owner) | "it should be a rewind, from the top to the branching point ... this should only be an option in settings: by default u would go through each line/variation from the beginning to the end" | Full lines from move 1 are the default in study sessions; rewinding the board back to the branching point (instead of restarting from move 1) is an optional setting | Default sessions are longer when a batch has several variations |

## 9. Open items

Kept in the [plan, section 5](../../open/learning-repeating-redesign.md#5-not-agreed-yet):
when a line's first Repeating review is due after its batch has finished
studying ([first-review timing](../../open/first-review-timing.md) is to note
that study sessions 2 and 3 take over the next-day first review).
