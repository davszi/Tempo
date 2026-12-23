"""The batch builder of Learning (Batching record and Opening tree record).

Rules every batch follows:
- rule 1, one own move per position: a position is the board (FEN without move counters, with side to move,
  castling and an en passant square a pawn could take on), so two move orders to one board share one own move;
- rule 2, any number of opponent moves;
- rule 3, no gaps: a line is learned whole, so every move before its new part is learned or in the batch.

`BATCH_CAP` new own moves is a recommendation: going over brings a warning, never a block. An own move counts
once however many lines of the batch play it; own moves already learned do not count.

The suggestion is the default walk (Batching record, section 6): the opening's lines in walk order
(`opening_walk.json`), each kept unless rule 1 drops it, and an opponent move that reaches a known board by
another move order taught once as a joining branch, its moves up to the join. A batch takes candidates in
that order and stops at the first that would go over `BATCH_CAP` (the record's worked examples; skipping to a
smaller candidate instead is not agreed).
"""

from functools import lru_cache

import chess

from .opening_walk import load as load_walk

BATCH_CAP = 15
MAX_OPENINGS_IN_STUDY = 3
STUDY_SESSIONS = 3
STUDY_WINDOW_DAYS = 4


def board_key(board):
    """The board as rule 1 compares it: pieces, side to move, castling and a capturable en passant square."""
    return " ".join(board.fen(en_passant="xfen").split()[:4])


@lru_cache(maxsize=4096)
def board_keys(moves):
    """Board before each ply of `moves` (a tuple of UCI moves), plus the board after the last."""
    board = chess.Board()
    keys = [board_key(board)]
    for move in moves:
        board.push_uci(move)
        keys.append(board_key(board))
    return tuple(keys)


class Opening:
    """One opening's learnable lines, seen from its family side."""

    def __init__(self, family_id, side, lines, walk=None):
        """`lines` maps line ID to its UCI moves (learnable lines only); `walk` is the opening's walk order."""
        self.family_id = family_id
        self.side = side
        self.lines = {line_id: tuple(moves) for line_id, moves in lines.items()}
        data = walk or load_walk().get(family_id)
        if data is None:
            raise LookupError("This opening has no walk order")
        self.main_line_id = data["main_line_id"]
        self.walk = [line_id for line_id in data["walk"] if line_id in self.lines]

    def own_turn(self, ply):
        return (ply % 2 == 0) == (self.side == "white")

    def own_moves(self, moves, upto=None):
        """[(board, move, ply)] for each own move of `moves` before ply `upto`."""
        keys = board_keys(tuple(moves))
        end = len(moves) if upto is None else upto
        return [(keys[ply], moves[ply], ply) for ply in range(end) if self.own_turn(ply)]

    def chosen_from(self, paths):
        """The own move at each board of the given move sequences: {board: (move, path to the board)}."""
        chosen = {}
        for moves in paths:
            for key, move, ply in self.own_moves(moves):
                chosen.setdefault(key, (move, tuple(moves[:ply])))
        return chosen

    def clash(self, moves, chosen):
        """First ply where `moves` plays another own move than the one chosen at that board, else None."""
        for key, move, ply in self.own_moves(moves):
            if key in chosen and chosen[key][0] != move:
                return ply
        return None

    def candidates(self, known_paths=()):
        """The walk from what the player knows: [{"kind", "line_id", "moves", "cost", ...}] in walk order.

        `known_paths` are the move sequences the player has learned or has in study in this opening. Kinds:
        "line" a catalog line to learn, "join" a joining branch (its moves up to the join, `via` the line it
        was found on), "skip" a line rule 1 drops (`ply`, `instead`), "known" a line already learned.
        """
        known = {tuple(moves) for moves in known_paths}
        chosen = self.chosen_from(known)
        counted = {(key, move) for key, (move, _) in chosen.items()}
        joins = set()
        out = []

        def take(moves, upto):
            new = [(key, move) for key, move, _ in self.own_moves(moves, upto) if (key, move) not in counted]
            counted.update(new)
            for key, move, ply in self.own_moves(moves, upto):
                chosen.setdefault(key, (move, tuple(moves[:ply])))
            return len(set(new))

        for line_id in self.walk:
            moves = self.lines[line_id]
            if moves in known:
                out.append({"kind": "known", "line_id": line_id, "moves": list(moves), "cost": 0})
                continue
            ply = self.clash(moves, chosen)
            if ply is not None:
                key = board_keys(moves)[ply]
                path = tuple(moves[:ply])
                if path != chosen[key][1] and path not in joins and path not in known:
                    joins.add(path)
                    out.append({"kind": "join", "line_id": None, "via": line_id, "moves": list(path),
                                "cost": take(moves, ply)})
                out.append({"kind": "skip", "line_id": line_id, "moves": list(moves), "ply": ply,
                            "instead": chosen[key][0], "cost": 0})
                continue
            out.append({"kind": "line", "line_id": line_id, "moves": list(moves), "cost": take(moves, len(moves))})
        return out

    def suggest(self, known_paths=(), cap=BATCH_CAP):
        """The next suggested batch: kept candidates in walk order while the total stays within `cap`.

        Returns (items, total, next candidate or None). A first candidate over `cap` on its own is still taken,
        so a long main line makes a batch by itself (the record splits it; see `split_note`).
        """
        items, total, stopped = [], 0, None
        for candidate in self.candidates(known_paths):
            if candidate["kind"] not in ("line", "join"):
                continue
            if items and total + candidate["cost"] > cap:
                stopped = candidate
                break
            items.append(candidate)
            total += candidate["cost"]
        return items, total, stopped

    def check(self, known_paths, batch_paths):
        """Check a batch the player adjusted: rule 1 against what is known and inside the batch.

        Returns {"total": new own moves, "costs": [per item], "conflicts": [(index, ply)]}; a conflict means
        the item plays another own move at a board where the player already has one.
        """
        known = {tuple(moves) for moves in known_paths}
        chosen = self.chosen_from(known)
        counted = {(key, move) for key, (move, _) in chosen.items()}
        costs, conflicts = [], []
        for index, moves in enumerate(batch_paths):
            moves = tuple(moves)
            ply = self.clash(moves, chosen)
            if ply is not None:
                conflicts.append((index, ply))
                costs.append(0)
                continue
            new = {(key, move) for key, move, _ in self.own_moves(moves) if (key, move) not in counted}
            counted.update(new)
            for key, move, ply in self.own_moves(moves):
                chosen.setdefault(key, (move, moves[:ply]))
            costs.append(len(new))
        return {"total": sum(costs), "costs": costs, "conflicts": conflicts}

    def greyed(self, paths):
        """Lines rule 1 drops given `paths` (what is learned, in study and in the batch): each line, not among
        them, that plays another own move at a board where `paths` already has one. Lines that only clash with a
        later batch are not greyed: the tree shows them as later."""
        known = {tuple(moves) for moves in paths}
        chosen = self.chosen_from(known)
        out = []
        for line_id in self.walk:
            moves = self.lines[line_id]
            if moves in known:
                continue
            ply = self.clash(moves, chosen)
            if ply is not None:
                out.append({"line_id": line_id, "ply": ply, "instead": chosen[board_keys(moves)[ply]][0]})
        return out

    def is_path(self, moves):
        """A batch item must follow the opening's lines: a whole learnable line, or a part of one from the start
        (a joining branch, which ends on the opponent's move that reaches a known board)."""
        moves = tuple(moves)
        return bool(moves) and any(line[:len(moves)] == moves for line in self.lines.values())
