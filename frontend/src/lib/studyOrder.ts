// Line order inside a study session (Studying record, section 6: R15). No imports, so the tests can load it.

/** Whether half-move `ply` is the player's own move: White plays 0, 2, 4…, Black 1, 3, 5… */
export const isOwnPly = (ply: number, side: "white" | "black") => ply % 2 === (side === "black" ? 1 : 0);

/** How many half-moves two move lists share from the start. */
export function sharedPrefix(a: string[], b: string[]) {
  let ply = 0;
  while (ply < a.length && ply < b.length && a[ply] === b[ply]) ply++;
  return ply;
}

/**
 * Where each line of a study session starts (R15): the first from move 1, each next one from the last position
 * it shares with a line already played. A start on the opponent's turn is fine: the board plays that move first.
 */
export function sessionStarts(lines: string[][], already: string[][] = []) {
  const played = [...already];
  return lines.map((moves) => {
    const start = Math.min(Math.max(0, ...played.map((other) => sharedPrefix(moves, other))), moves.length - 1);
    played.push(moves);
    return start;
  });
}
