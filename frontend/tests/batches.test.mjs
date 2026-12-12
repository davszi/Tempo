import test from "node:test";
import assert from "node:assert/strict";
import { batchSize, conflictAt, depthFirstOrder, mainLine, newOwnMoves, ownChoices, ownMoveKeys, sessionStarts, suggestBatch } from "../src/lib/batches.ts";
import { daysBetween, recordSession, studyState } from "../src/lib/study.ts";

// Alekhine Defense, Four Pawns Attack, played as Black (plan section 11.3 of the grading record).
const trunk = "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4 d5b6 f2f4 d6e5 f4e5 b8c6";
const line = (id, name, moves) => ({ line_id: id, name, opening_family: "Alekhine Defense", family_side: "black", moves_uci: moves });
const tartakower = line(993, "Alekhine Defense: Four Pawns Attack, Main Line", `${trunk} c1e3 c8f5 b1c3 e7e6 g1f3 d8d7 f1e2 e8c8 e1g1 f8e7`);
const ilyin = line(990, "Alekhine Defense: Four Pawns Attack, Ilyin-Zhenevsky Variation", `${trunk} g1f3 c8g4 e5e6 f7e6`);
const korchnoi = line(991, "Alekhine Defense: Four Pawns Attack, Korchnoi Variation", "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4 d5b6 f2f4 c8f5");
const exchange = line(980, "Alekhine Defense: Exchange Variation", "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4 d5b6 e5d6 c7d6");
const all = [ilyin, exchange, korchnoi, tartakower];

test("the main line is the one named Main Line, and the walk keeps its branch first", () => {
  assert.equal(mainLine(all), tartakower);
  assert.deepEqual(depthFirstOrder(all, tartakower).map((l) => l.line_id), [993, 990, 991, 980]);
});

test("shared own moves count once", () => {
  assert.equal(ownMoveKeys([tartakower]).size, 11);
  assert.equal(newOwnMoves(ilyin, ownMoveKeys([tartakower])), 2);
  assert.equal(batchSize([tartakower, ilyin], []), 13);
});

test("Rule 1: a line playing another own move at a kept position conflicts", () => {
  const choices = ownChoices([tartakower]);
  assert.equal(conflictAt(ilyin, choices), null);
  assert.equal(conflictAt(korchnoi, choices), 9);   // 5...Bf5 instead of 5...dxe5
});

test("the first suggested batch fills from the main line in walk order, within 15 new moves", () => {
  // 11 + 2 (Ilyin-Zhenevsky) + 1 (Exchange: only 5...cxd6 is new); Korchnoi breaks Rule 1.
  assert.deepEqual(suggestBatch(all, []).map((l) => l.line_id), [993, 990, 980]);
  assert.equal(batchSize(suggestBatch(all, []), []), 14);
  assert.deepEqual(suggestBatch(all, [], 13).map((l) => l.line_id), [993, 990]);
  // The Korchnoi line breaks Rule 1 once the main line is known; the Exchange is next.
  assert.deepEqual(suggestBatch(all, [tartakower, ilyin]).map((l) => l.line_id), [980]);
});

test("each line of a session starts where it leaves the lines already played", () => {
  assert.deepEqual(sessionStarts([tartakower, ilyin]), [0, 12]);
  assert.deepEqual(sessionStarts([exchange], [tartakower]), [8]);
});

test("three sessions on different days, at most one counting per day, with a new window after a pause", () => {
  let batch = { id: "b", family: "Alekhine Defense", lineIds: [993], createdAt: 0, status: "studying", sessions: [], windowStart: null };
  batch = recordSession(batch, "2026-12-12", 1);
  assert.equal(studyState(batch, "2026-12-12").countsToday, false);
  assert.equal(recordSession(batch, "2026-12-12", 2), batch);
  batch = recordSession(batch, "2026-12-13", 3);
  const late = studyState(batch, "2026-12-20");
  assert.equal(late.windowExpired, true);
  batch = recordSession(batch, "2026-12-20", 4);
  assert.equal(batch.windowStart, "2026-12-20");
  assert.equal(batch.status, "done");
  assert.equal(daysBetween("2026-12-12", "2026-12-15"), 3);
});
