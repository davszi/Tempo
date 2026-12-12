// Learning in batches: a local prototype of the proposal in docs/open/learning-repeating-redesign.md
// (section 2.1, R1–R9). Proposal pending team confirmation; nothing here is an accepted requirement.

/** Recommended new own moves per batch (R5): a suggestion, never a limit. */
export const BATCH_CAP = 15;

export type BatchLine = { line_id: number; name: string; opening_family: string; moves_uci: string; family_side: "white" | "black"; master_games?: number | null };

const split = (line: { moves_uci: string }) => line.moves_uci.split(" ");
/** Whether half-move `ply` is the player's own move: White plays 0, 2, 4…, Black 1, 3, 5… */
export const isOwnPly = (ply: number, side: "white" | "black") => ply % 2 === (side === "black" ? 1 : 0);
const key = (moves: string[], ply: number) => moves.slice(0, ply + 1).join(" ");

/**
 * The opening's main line, the first suggested batch (R8). The team has not chosen main lines yet
 * (plan section 5, `MAIN_LINE`); this prototype takes the line named after the family, then one
 * named "Main Line", then the line most played in master games (the plan's suggested source), then the
 * first line in catalog order.
 */
export function mainLine<T extends BatchLine>(lines: T[]): T | undefined {
  return lines.find((line) => line.name === line.opening_family)
    ?? [...lines].filter((line) => /main line/i.test(line.name)).sort((a, b) => a.name.length - b.name.length || a.moves_uci.localeCompare(b.moves_uci))[0]
    ?? [...lines].sort((a, b) => (b.master_games ?? -1) - (a.master_games ?? -1) || a.moves_uci.localeCompare(b.moves_uci))[0];
}

/**
 * The lines in the order of a pre-order depth-first walk of the opening's tree from the main line (R8):
 * at every split the main line's move comes first, then the others in catalog order.
 */
export function depthFirstOrder<T extends BatchLine>(lines: T[], main: T | undefined): T[] {
  const mainMoves = main ? split(main) : [];
  const parts = new Map(lines.map((line) => [line.line_id, split(line)]));
  return [...lines].sort((a, b) => {
    const x = parts.get(a.line_id)!, y = parts.get(b.line_id)!;
    let ply = 0;
    while (ply < x.length && ply < y.length && x[ply] === y[ply]) ply++;
    if (ply >= x.length || ply >= y.length) return x.length - y.length;
    const onMain = mainMoves.slice(0, ply).every((move, index) => move === x[index]);
    if (onMain && x[ply] === mainMoves[ply]) return -1;
    if (onMain && y[ply] === mainMoves[ply]) return 1;
    return x[ply].localeCompare(y[ply]);
  });
}

/** The own move chosen at each position (Rule 1, R2), keyed by the moves that lead to it. */
export function ownChoices(lines: BatchLine[]) {
  const choices = new Map<string, string>();
  for (const line of lines) {
    const moves = split(line);
    moves.forEach((move, ply) => { if (isOwnPly(ply, line.family_side)) choices.set(moves.slice(0, ply).join(" "), move); });
  }
  return choices;
}

/** The first position where `line` plays another own move than `choices` keeps, or null when it fits Rule 1. */
export function conflictAt(line: BatchLine, choices: Map<string, string>): number | null {
  const moves = split(line);
  for (let ply = 0; ply < moves.length; ply++) {
    if (!isOwnPly(ply, line.family_side)) continue;
    const kept = choices.get(moves.slice(0, ply).join(" "));
    if (kept && kept !== moves[ply]) return ply;
  }
  return null;
}

/** Own moves of a set of lines, each counted once even when several lines share it (R5). */
export function ownMoveKeys(lines: BatchLine[]) {
  const keys = new Set<string>();
  for (const line of lines) split(line).forEach((_, ply, moves) => { if (isOwnPly(ply, line.family_side)) keys.add(key(moves, ply)); });
  return keys;
}

/** New own moves a line adds beyond the moves already `covered` (R5, R7). */
export function newOwnMoves(line: BatchLine, covered: Set<string>) {
  const moves = split(line);
  return moves.filter((_, ply) => isOwnPly(ply, line.family_side) && !covered.has(key(moves, ply))).length;
}

/**
 * The suggested next batch (R8, default order): lines in depth-first order that keep Rule 1 with what the
 * player knows, added while the batch stays within `cap` new own moves. When the next line would go over,
 * the suggestion stops there (plan section 5, the suggested choice). A first line longer than the cap is
 * taken whole; the plan's split over batches is left out of this prototype.
 */
export function suggestBatch<T extends BatchLine>(lines: T[], known: T[], cap = BATCH_CAP): T[] {
  const knownIds = new Set(known.map((line) => line.line_id));
  const order = depthFirstOrder(lines, mainLine(lines));
  const batch: T[] = [];
  for (const line of order) {
    if (knownIds.has(line.line_id)) continue;
    if (conflictAt(line, ownChoices([...known, ...batch])) !== null) continue;
    if (batch.length && batchSize([...batch, line], known) > cap) break;
    batch.push(line);
    if (batchSize(batch, known) >= cap) break;
  }
  return batch;
}

/** New own moves of a whole batch, beyond what the player already knows. */
export function batchSize(batch: BatchLine[], known: BatchLine[]) {
  const covered = ownMoveKeys(known);
  return [...ownMoveKeys(batch)].filter((move) => !covered.has(move)).length;
}

/** How many half-moves two lines share from the start. */
export function sharedPrefix(a: string[], b: string[]) {
  let ply = 0;
  while (ply < a.length && ply < b.length && a[ply] === b[ply]) ply++;
  return ply;
}

/**
 * Where each line of a session starts (R15): the first line from move 1, each next line from the last
 * position it shares with a line already played. A start on the opponent's turn is fine: the board plays
 * the opponent's move there before the player's first move.
 */
export function sessionStarts(lines: BatchLine[], already: BatchLine[] = []) {
  const played: string[][] = already.map(split);
  return lines.map((line) => {
    const moves = split(line);
    const start = Math.min(Math.max(0, ...played.map((other) => sharedPrefix(moves, other))), moves.length - 1);
    played.push(moves);
    return start;
  });
}
