import test from "node:test";
import assert from "node:assert/strict";
import { DAY, dayStart, dueInfo, firstReviewWhen, passChance, passLevel, recallNow, timeline } from "../src/lib/memory.ts";
import { buildFamilies, closestLines, lineLabel, playerMoveCount, playerMovesIn, progressMoves, sharedPlies } from "../src/lib/catalog.ts";

const noon = new Date(2026, 10, 14, 12, 0).getTime();
const at = (offsetMs) => new Date(noon + offsetMs).toISOString();

test("days until forgetting covers new, overdue, due, later-today and future lines", () => {
  assert.equal(dueInfo({ next_review_at: at(0), stability_days: null }, noon, 0.9).text, "First test ready");
  const overdue = dueInfo({ next_review_at: at(-2 * DAY), stability_days: 3 }, noon, 0.9);
  assert.equal(overdue.text, "Overdue 2 days");
  assert.equal(overdue.tone, "bad");
  assert.equal(dueInfo({ next_review_at: at(-60_000), stability_days: 3 }, noon, 0.9).text, "Due now");
  assert.equal(dueInfo({ next_review_at: at(60 * 60_000), stability_days: 3 }, noon, 0.9).text, "Due later today");
  const later = dueInfo({ next_review_at: at(5 * DAY), stability_days: 9 }, noon, 0.9);
  assert.equal(later.text, "5 days left");
  assert.match(later.long, /5 days until the chance to pass drops below 90%/);
});

test("an untested line waits for its first review on the next day", () => {
  const fourTomorrow = new Date(2026, 10, 15, 4, 0).getTime();
  const tomorrow = dueInfo({ next_review_at: new Date(fourTomorrow).toISOString(), stability_days: null }, noon, 0.9);
  assert.equal(tomorrow.text, "First test tomorrow");
  assert.match(tomorrow.long, /scheduled for tomorrow from /);
  assert.match(tomorrow.long, /review early for a grade/);
  const lateNight = new Date(2026, 10, 15, 1, 30).getTime();   // learned after midnight: opens at 04:00 the same morning
  assert.equal(dueInfo({ next_review_at: new Date(fourTomorrow).toISOString(), stability_days: null }, lateNight, 0.9).text,
    "First test later today");
  assert.match(firstReviewWhen(fourTomorrow, lateNight), /^today from /);
  assert.equal(dueInfo({ next_review_at: new Date(fourTomorrow).toISOString(), stability_days: null }, fourTomorrow, 0.9).text,
    "First test ready");
});

test("move counts are the player's own moves, not half-moves", () => {
  const sevenPlies = "f2f3 d7d5 e2e4 g7g6 d2d4 d5e4 c2c3";
  assert.equal(playerMoveCount({ moves_uci: sevenPlies, family_side: "white" }), 4);
  assert.equal(playerMoveCount({ moves_uci: sevenPlies, family_side: "black" }), 3);
  assert.equal(playerMovesIn(7, "both"), 7);
  // A saved lesson at half-move 4 (White to move) has 2 White moves played; at 5 (Black to move), 2 Black moves.
  assert.deepEqual(progressMoves({ ply: 4, total: 7, side: "white" }), { done: 2, total: 4 });
  assert.deepEqual(progressMoves({ ply: 5, total: 7, side: "black" }), { done: 2, total: 3 });
  assert.deepEqual(progressMoves({ ply: 7, total: 7, side: "white" }), { done: 4, total: 4 });
});

test("recall is current: it falls within the first day and reaches 90% after stability days", () => {
  const reviewed = new Date(2026, 10, 14, 9, 0).toISOString();
  const line = { stability_days: 2, last_reviewed_at: reviewed };
  const at = (hours) => Date.parse(reviewed) + hours * 3_600_000;
  const decay = 0.42800040086626656;
  assert.equal(recallNow(line, at(0), decay), 1);
  assert.ok(recallNow(line, at(12), decay) < 1);
  assert.ok(recallNow(line, at(23), decay) < recallNow(line, at(12), decay));
  assert.ok(Math.abs(recallNow(line, at(48), decay) - 0.9) < 1e-12);
  assert.equal(recallNow({ stability_days: null, last_reviewed_at: null }, at(5), decay), null);
});

test("pass bands compare with the target", () => {
  assert.equal(passLevel(0.93, 0.9), "ok");
  assert.equal(passLevel(0.85, 0.9), "mid");
  assert.equal(passLevel(0.7, 0.9), "low");
});

test("pass chance matches the backend's p_pass at per-move recall 0.9", () => {
  // Session grading record, section 11.7: limit 1 up to 8 moves, 2 from 9, retry chance 0.5.
  for (const [moves, limit, expected] of [[2, 1, 0.9], [5, 1, 0.755], [8, 1, 0.622], [9, 2, 0.624], [13, 2, 0.499], [18, 2, 0.371]]) {
    assert.ok(Math.abs(passChance(0.9, moves, limit, 0.5) - expected) < 5e-4, `${moves} moves`);
  }
  // At the per-move target R*(M) every length passes with chance 0.9.
  assert.ok(Math.abs(passChance(0.9599, 5, 1, 0.5) - 0.9) < 1e-3);
  assert.ok(Math.abs(passChance(0.9768, 9, 2, 0.5) - 0.9) < 1e-3);
  // Without retries (every miss retried right) it is the plain binomial tail.
  assert.ok(Math.abs(passChance(0.9, 8, 2, 1) - 0.962) < 5e-4);
});

test("the timeline puts overdue lines on today and counts lines beyond the window", () => {
  const lines = [
    { next_review_at: at(-3 * DAY), stability_days: 2 },
    { next_review_at: at(-60_000), stability_days: 2 },
    { next_review_at: at(DAY), stability_days: 4 },
    { next_review_at: at(40 * DAY), stability_days: 60 },
  ];
  const { days, later } = timeline(lines, noon, 30);
  assert.equal(days.length, 30);
  assert.equal(days[0].day, dayStart(noon));
  assert.deepEqual(days[0].lines, [0, 1]);
  assert.equal(days[0].late, 1);
  assert.deepEqual(days[1].lines, [2]);
  assert.equal(later, 1);
});

const line = (line_id, opening_family, family_side, name, moves_uci, learnable = true) =>
  ({ line_id, opening_family, family_side, name, eco: "B02", moves_uci, parent_line_id: null, learnable, learned: false });

test("families keep only learnable lines, take their side from the catalog and label variations", () => {
  const catalog = [
    line(1, "Alekhine Defense", "black", "Alekhine Defense", "e2e4 g8f6", false),
    line(2, "Alekhine Defense", "black", "Alekhine Defense: Four Pawns Attack", "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4 d5b6 f2f4"),
    line(3, "Alekhine Defense", "black", "Alekhine Defense: Exchange Variation", "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4 d5b6 e5d6"),
    line(4, "Alekhine Defense", "black", "Alekhine Defense: Brooklyn Variation", "e2e4 g8f6 e4e5 f6g8 d2d4 d7d6 g1f3"),
    line(5, "Italian Game", "white", "Italian Game", "e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 c2c3"),
  ];
  const families = buildFamilies(catalog);
  assert.deepEqual(families.map((family) => [family.name, family.side, family.lines.length]), [["Alekhine Defense", "black", 3], ["Italian Game", "white", 1]]);
  assert.equal(families[0].root.line_id, 1, "the shortest line of the family is its preview");
  assert.equal(lineLabel(catalog[1]), "Four Pawns Attack");
  assert.equal(lineLabel(catalog[4]), "Main line");
  assert.equal(sharedPlies(catalog[1].moves_uci, catalog[2].moves_uci), 8);
  assert.deepEqual(closestLines(catalog[1], families[0].lines).map((item) => [item.line.line_id, item.shared]), [[3, 8], [4, 3]]);
});
