# When to start more

This record holds the recommendations on how much a player studies at once,
the warnings that replace blocks, and Learning's starting values. The page
[When you can start more](index.md) explains it for people. Terms are those
of the [Learning overview, section 2](../learning-why/learning-why.md#2-terms).

## 1. Status

**Accepted (2026-12-09), implemented since 2026-12-15** (`9fae912`): the
warnings of sections 3 to 5 come from `Learning.warnings`
(`backend/learning.py`); acceptance, scope
and the list of differences are in the
[Learning overview, section 1](../learning-why/learning-why.md#1-status).

## 2. Suggestions, not gates

R11 (Bogdan, 2026-12-07: these "should be all suggestions to the user, we
shouldn't prohibit anything like that in the app").

- The app never prompts the player to start a new batch or a new opening; a
  new batch is prepared only when the player asks
  ([Repertoire, section 5](../learning-repertoire/learning-repertoire.md#5-learn-a-new-batch)).
- Each recommendation below shows one warning when the player goes past it:
  what it will cost, and two choices, follow the suggestion or go ahead
  anyway. None blocks.
- The batch size works the same way
  ([Batching, section 4](../learning-redesign/learning-redesign.md#4-recommended-size)).

## 3. One batch at a time per opening

Start an opening's next batch after its current batch has finished studying
(R14). The warning comes when the player asks for a new batch of an opening
that has a batch in study.

## 4. Openings in study

Keep at most `MAX_OPENINGS_IN_STUDY` openings (starting value 3) with a batch
in study. An opening whose learned lines are all in Repeating does not count,
even if it has more lines to learn. The warning comes when the player starts
a batch that would make one opening more than the limit.

A batch is in study from its first study session until it has finished
studying; this reading of R11 and R14 was not decided separately.

## 5. Overdue reviews first

While an opening has an overdue line (its due date has passed and it has not
been reviewed), do those reviews before its next batch. Other openings are not
affected. The warning comes when the player asks for a new batch of that
opening.

## 6. Why the recommendations exist

Every new own move brings reviews in the following days and weeks; the
recommendations keep that load manageable. How many reviews a day a batch
creates is not measured; the simulator checks it (W5).

## 7. Starting values

All are starting values to tune after testing, not measured choices.

| Setting | Starting value | Where it is used |
|---|---|---|
| `BATCH_CAP` | 15 new own moves, recommended | [Batching, section 4](../learning-redesign/learning-redesign.md#4-recommended-size) (R5, R8) |
| `MAIN_BRANCH_THRESHOLD` | 5% reach, popularity option only | [Popularity, section 4](../learning-popularity/learning-popularity.md#4-the-popularity-option) (R8) |
| `MAX_OPENINGS_IN_STUDY` | 3, recommended | Section 4 (R11) |
| `STUDY_SESSIONS` | 3 | [Studying, section 3](../learning-study/learning-study.md#3-schedule) (R14) |
| `STUDY_WINDOW_DAYS` | 4, strongly recommended | [Studying, section 3](../learning-study/learning-study.md#3-schedule) (R14) |
| `FAILS_TO_RESTUDY` | 2 failed reviews in a row | [Repertoire, section 7](../learning-repertoire/learning-repertoire.md#7-relearn-and-to-relearn) (R23) |

## 8. Decisions

| Date | Who | Words | Decision | Known weakness |
|---|---|---|---|---|
| 2026-12-07 | Bogdan (owner) | "should be all suggestions to the user, we shouldn't prohibit anything like that in the app" | Every limit is a recommendation with a warning | A player can still take on more reviews than they keep up with |
| 2026-12-07 | Bogdan (owner) | (agreed in chat) | The Repertoire screen suggests nothing new; the next batch is prepared only on request | — |

## 9. Open items

Kept in the [plan, section 5](../../open/learning-repeating-redesign.md#5-not-agreed-yet)
and its work table: the daily review load per batch (W5); whether study
results can set better first review dates (W6).
