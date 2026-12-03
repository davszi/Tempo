"""Minimal board replay for the catalog rebuild analysis.

Replays UCI moves from the starting position to name moves in short algebraic
notation (without check signs) and to key positions. A position key is the
piece placement plus the side to move; castling rights and en-passant squares
are ignored, which is enough to find transpositions in these opening lines.
"""

FILES = 'abcdefgh'
# The Lichess explorer writes castling as king-takes-rook; the catalog writes the king's two-square move.
EXPLORER_CASTLING = {'e1h1': 'e1g1', 'e1a1': 'e1c1', 'e8h8': 'e8g8', 'e8a8': 'e8c8'}


def start():
    board = {}
    for i, piece in enumerate('RNBQKBNR'):
        board[FILES[i] + '1'] = piece
        board[FILES[i] + '8'] = piece.lower()
        board[FILES[i] + '2'] = 'P'
        board[FILES[i] + '7'] = 'p'
    return board


def _square(s):
    return FILES.index(s[0]), int(s[1]) - 1


def _name(x, y):
    return FILES[x] + str(y + 1)


def _reaches(board, frm, to, piece):
    fx, fy = _square(frm)
    tx, ty = _square(to)
    dx, dy = tx - fx, ty - fy
    kind = piece.upper()
    if kind == 'N':
        return (abs(dx), abs(dy)) in ((1, 2), (2, 1))
    if kind in 'RBQ':
        straight, diagonal = dx == 0 or dy == 0, abs(dx) == abs(dy)
        if (kind == 'R' and not straight) or (kind == 'B' and not diagonal) or (kind == 'Q' and not (straight or diagonal)):
            return False
        sx, sy = (dx > 0) - (dx < 0), (dy > 0) - (dy < 0)
        x, y = fx + sx, fy + sy
        while (x, y) != (tx, ty):
            if _name(x, y) in board:
                return False
            x, y = x + sx, y + sy
        return True
    return False


def play(board, uci):
    """Apply one UCI move to `board` in place and return its SAN without check sign."""
    if uci in EXPLORER_CASTLING and board.get(uci[:2], '').upper() == 'K':
        uci = EXPLORER_CASTLING[uci]
    frm, to, promo = uci[:2], uci[2:4], uci[4:]
    piece = board[frm]
    kind = piece.upper()
    capture = to in board
    if kind == 'K' and abs(_square(frm)[0] - _square(to)[0]) == 2:
        san = 'O-O' if to[0] == 'g' else 'O-O-O'
        rook_from, rook_to = {'g1': ('h1', 'f1'), 'c1': ('a1', 'd1'), 'g8': ('h8', 'f8'), 'c8': ('a8', 'd8')}[to]
        board[rook_to] = board.pop(rook_from)
    elif kind == 'P':
        if frm[0] != to[0] and not capture:  # en passant
            board.pop(to[0] + frm[1])
            capture = True
        san = (frm[0] + 'x' if capture else '') + to + ('=' + promo.upper() if promo else '')
    else:
        rivals = [s for s, q in board.items() if q == piece and s != frm and _reaches(board, s, to, piece)]
        hint = '' if not rivals else (frm[0] if all(s[0] != frm[0] for s in rivals) else frm[1])
        san = kind + hint + ('x' if capture else '') + to
    board.pop(frm)
    board[to] = (promo.upper() if piece.isupper() else promo) if promo else piece
    return san


def replay(moves):
    """Return (SAN list, position keys); keys[0] is 'S', keys[i] the position after i plies."""
    board, sans, keys = start(), [], ['S']
    for i, uci in enumerate(moves):
        sans.append(play(board, uci))
        keys.append((tuple(sorted(board.items())), (i + 1) % 2))
    return sans, keys


def movetext(sans, a, b, first=None):
    """Number plies a..b-1 as 1.e4 c6 2.d4; `first` is the ply that gets 'n…' when it is Black's."""
    first = a if first is None else first
    out = []
    for i in range(a, b):
        n = i // 2 + 1
        out.append(f'{n}.{sans[i]}' if i % 2 == 0 else (f'{n}…{sans[i]}' if i == first else sans[i]))
    return ' '.join(out)


def short_name(name):
    """Drop the family prefix: 'Caro-Kann Defense: Panov Attack' -> 'Panov Attack'."""
    return name.split(': ', 1)[1] if ': ' in name else name


def case(mine, other, off):
    """How two move lists that reach one position differ, seen from the side that plays plies off, off+2, ...

    '1': that side's moves are the same, in the same order; '2': the other side's are; '3a': both differ
    and the lists part on that side's move; '3b': both differ and they part on the other side's move.
    """
    if mine[off::2] == other[off::2]:
        return '1'
    if mine[1 - off::2] == other[1 - off::2]:
        return '2'
    first = next(i for i, (a, b) in enumerate(zip(mine, other)) if a != b)
    return '3a' if first % 2 == off else '3b'
