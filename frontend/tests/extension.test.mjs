import test from "node:test";
import assert from "node:assert/strict";
import { extensionLabel, extensionNote, isExtended } from "../src/lib/extension.ts";

const line = (own_moves_added, original_move_changed = false, learnable = true) => ({ own_moves_added, original_move_changed, learnable });

test("the tag counts the player's added moves, with a singular for one", () => {
  assert.equal(extensionLabel(line(1)), "Extended +1 move");
  assert.equal(extensionLabel(line(2)), "Extended +2 moves");
});

test("only extended lines to learn are tagged, never headings", () => {
  assert.equal(isExtended(line(3)), true);
  assert.equal(isExtended(line(0)), false);
  assert.equal(isExtended(line(3, false, false)), false);
});

test("the note mentions a changed move only when one changed", () => {
  const added = "The named line was short. We added the most-played moves from real games.";
  assert.equal(extensionNote(line(1)), added);
  assert.equal(extensionNote(line(2, true)), `${added} One original move also changed.`);
});
