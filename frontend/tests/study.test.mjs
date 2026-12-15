import test from "node:test";
import assert from "node:assert/strict";
import { isOwnPly, sessionStarts, sharedPrefix } from "../src/lib/studyOrder.ts";

// Alekhine Defense lines played as Black (Studying record, section 6: R15).
const main = "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 g1f3 c8g4 f1e2 c7c6".split(" ");
const flohr = "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 g1f3 c8g4 f1e2 e7e6".split(" ");
const exchange = "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4 d5b6 e5d6 c7d6".split(" ");

test("the first line starts from move 1, each next from the last position it shares with a line played before", () => {
  assert.deepEqual(sessionStarts([main, flohr, exchange]), [0, 9, 6]);
});

test("lines played before the session count as already played", () => {
  assert.deepEqual(sessionStarts([exchange], [main]), [6]);
});

test("a line never starts past its last move", () => {
  assert.deepEqual(sessionStarts([main, main]), [0, 9]);
});

test("own plies follow the side", () => {
  assert.equal(isOwnPly(0, "white"), true);
  assert.equal(isOwnPly(1, "black"), true);
  assert.equal(sharedPrefix(main, exchange), 6);
});
