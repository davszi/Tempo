import type { OpeningLine } from "./practiceApi.ts";

/** What the catalog rebuild did to a line (rule CR13, docs/open/catalog-rebuild.md, section 3.6). */
type Extension = Pick<OpeningLine, "learnable" | "own_moves_added" | "original_move_changed">;

/** A line to learn that the rebuild extended; headings are never marked. */
export const isExtended = (line: Extension) => line.learnable && line.own_moves_added > 0;

/** The tag on an extended line, counting the player's own moves: "Extended +2 moves". */
export const extensionLabel = (line: Extension) =>
  `Extended +${line.own_moves_added} ${line.own_moves_added === 1 ? "move" : "moves"}`;

/** Why the line is tagged. The changed move is the opponent's: the last move of the originally stored line. */
export const extensionNote = (line: Extension) =>
  `The named line was short. We added the most-played moves from real games.${line.original_move_changed ? " One original move also changed." : ""}`;
