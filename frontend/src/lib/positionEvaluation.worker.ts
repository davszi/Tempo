import { Chess } from "chess.js";

const value = { p: 1, n: 3.2, b: 3.3, r: 5, q: 9, k: 0 };

function evaluate(game: Chess) {
  let score = 0;
  for (const row of game.board()) {
    for (const piece of row) {
      if (!piece) continue;
      const file = piece.square.charCodeAt(0) - 97;
      const rank = Number(piece.square[1]) - 1;
      const advance = piece.color === "w" ? rank : 7 - rank;
      const center = 7 - Math.abs(file - 3.5) - Math.abs(rank - 3.5);
      let bonus = 0;
      if (piece.type === "p") bonus = 0.04 * advance + 0.05 * center;
      if (piece.type === "n" || piece.type === "b") bonus = 0.08 * center + (advance > 0 ? 0.12 : 0);
      if (piece.type === "k" && advance === 0 && (file === 2 || file === 6)) bonus = 0.25;
      score += (piece.color === "w" ? 1 : -1) * (value[piece.type] + bonus);
    }
  }
  return score;
}

// Consider a move and its strongest reply. Scores are always from White's perspective.
function search(game: Chess, depth: number, alpha: number, beta: number): number {
  if (game.isCheckmate()) return game.turn() === "w" ? -100 : 100;
  if (game.isDraw()) return 0;
  if (!depth) return evaluate(game);
  const white = game.turn() === "w";
  let best = white ? -Infinity : Infinity;
  const moves = game.moves().sort((a, b) => Number(b.includes("x")) - Number(a.includes("x")));
  for (const move of moves) {
    game.move(move);
    const score = search(game, depth - 1, alpha, beta);
    game.undo();
    best = white ? Math.max(best, score) : Math.min(best, score);
    if (white) alpha = Math.max(alpha, best);
    else beta = Math.min(beta, best);
    if (beta <= alpha) break;
  }
  return best;
}

self.onmessage = ({ data }: MessageEvent<string>) => {
  self.postMessage(search(new Chess(data), 2, -Infinity, Infinity));
};
