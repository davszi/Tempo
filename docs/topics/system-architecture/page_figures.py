"""Inline SVG drawings for the How the app is built page (slide faces and chapter figures).

Each function draws one figure; `drawings()` returns {placeholder name: SVG markup}. build_page.py fills
index.md.tmpl with them. Inputs are the facts in system-architecture.md; no data files are read.
"""
from svg_lib import Svg

FRAG = {}
warns = []

def save(name, svg):
    # Faces carry a wide and a narrow drawing; the page CSS shows one by the face's width.
    extra = "is-wide" if name.endswith("-wide") else "is-narrow" if name.endswith("-narrow") else ""
    FRAG[name] = svg.render(extra)
    for w in svg.warn:
        warns.append(f"{name}: {w}")

# ------------------------------------------------------------------ face 1: where state lives (wide)
def face1_wide():
    s = Svg(1000, 470, "Three columns. The browser runs the React app and keeps the guest ID, saved lesson positions and the session cookie. "
            "One Python process runs the Flask handler, accounts, the practice controller and the ML engine with Py-FSRS, and keeps open "
            "practice sessions, the controller lock and the 21 loaded weights in memory. One SQLite file keeps the catalog, practice events, "
            "repertoire with each FSRS card, and accounts. Offline, ml/tempo_ml fits weights that a commit copies into the app.")
    cols = [(0, 220), (290, 430), (790, 210)]
    caps = ["BROWSER", "ONE PYTHON PROCESS", "ONE SQLITE FILE"]
    for (x, w), c in zip(cols, caps):
        s.text(x, 22, c, 17, "sa-cap")
    # browser
    s.rect(0, 40, 220, 236, "sa-node")
    s.text(20, 82, "React app", 24, "sa-t")
    for i, t in enumerate(["screens and board", "chess.js legal moves", "fetch, JSON"]):
        s.text(20, 116 + i * 28, t, 17, "sa-s", maxw=190)
    # process region
    s.rect(290, 40, 430, 236, "sa-region is-key", rx=12)
    s.rect(310, 56, 390, 54, "sa-node")
    s.text(330, 90, "Flask handler", 20, "sa-t")
    s.text(684, 90, "picks the player", 17, "sa-s", anchor="end")
    s.rect(310, 136, 150, 54, "sa-node")
    s.text(385, 170, "Accounts", 19, "sa-t", anchor="middle")
    s.rect(480, 136, 220, 54, "sa-node")
    s.text(590, 170, "Practice controller", 19, "sa-t", anchor="middle", maxw=205)
    s.rect(480, 212, 220, 54, "sa-node")
    s.text(590, 246, "ML engine + Py-FSRS", 19, "sa-t", anchor="middle", maxw=205)
    s.line([(385, 110), (385, 136)], "sa-a", hs=8)
    s.line([(590, 110), (590, 136)], "sa-a", hs=8)
    s.line([(590, 190), (590, 212)], "sa-a", hs=8)
    s.text(330, 232, "checks moves,", 17, "sa-s")
    s.text(330, 256, "grades, schedules", 17, "sa-s")
    # sqlite cylinder
    x, w = 790, 210
    s.add(f'<path class="sa-db" d="M{x} 60 C{x} 34 {x+w} 34 {x+w} 60 L{x+w} 256 C{x+w} 282 {x} 282 {x} 256 Z"/>')
    s.add(f'<path class="sa-db-rim" d="M{x} 60 C{x} 86 {x+w} 86 {x+w} 60"/>')
    s.text(x + w / 2, 128, "SQLite file", 24, "sa-t is-key", anchor="middle")
    s.text(x + w / 2, 160, "one connection", 17, "sa-s", anchor="middle")
    s.text(x + w / 2, 184, "per operation", 17, "sa-s", anchor="middle")
    s.text(x + w / 2, 222, "BEGIN IMMEDIATE", 17, "sa-m", anchor="middle")
    s.text(x + w / 2, 246, "for writes", 17, "sa-s", anchor="middle")
    # arrows between columns
    s.line([(220, 150), (290, 150)], "sa-a", hs=9)
    s.line([(290, 176), (220, 176)], "sa-a", hs=9, dash=True)
    s.text(255, 138, "HTTP", 17, "sa-m", anchor="middle")
    s.line([(720, 150), (790, 150)], "sa-a", hs=9)
    s.line([(790, 176), (720, 176)], "sa-a", hs=9, dash=True)
    s.text(755, 138, "SQL", 17, "sa-m", anchor="middle")
    # holds row
    s.add('<path class="sa-rule" d="M0 300H1000"/>')
    s.text(0, 330, "KEEPS", 17, "sa-cap")
    s.text(290, 330, "KEEPS IN MEMORY, LOST ON RESTART", 17, "sa-cap is-warm")
    s.text(790, 330, "LASTING STATE", 17, "sa-cap is-key")
    for i, t in enumerate(["guest ID, tempo-player", "saved lesson positions", "session cookie"]):
        s.text(0, 362 + i * 28, t, 18, "sa-s", maxw=270)
    for i, t in enumerate(["open practice sessions", "the controller lock", "21 FSRS weights, read at start"]):
        s.text(290, 362 + i * 28, t, 18, "sa-t is-warm" if i == 0 else "sa-s", maxw=430)
    for i, t in enumerate(["catalog, practice events", "repertoire with FSRS cards", "accounts and sign-ins"]):
        s.text(790, 362 + i * 28, t, 18, "sa-t is-key" if i == 1 else "sa-s", maxw=220)
    s.add('<path class="sa-rule" d="M0 434H1000"/>')
    s.text(0, 462, "OFFLINE", 17, "sa-cap is-alt")
    s.text(100, 462, "ml/tempo_ml fits FSRS weights; a commit copies one fit to backend/fitted_global.csv", 17, "sa-s", maxw=900)
    save("face1-wide", s)

def face1_narrow():
    s = Svg(320, 560, "Stacked: the browser with its React app and what it keeps, one Python process with its parts and what it keeps in memory, "
            "and one SQLite file with every lasting fact. Offline fitting supplies weights by a commit.")
    y = 0
    def block(y, h, cap, capcls, title, titlecls, lines, keeps, keepcls, nodecls="sa-node"):
        s.rect(0, y, 320, h, nodecls, rx=10)
        s.text(14, y + 24, cap, 13, capcls)
        s.text(14, y + 50, title, 18, titlecls, maxw=290)
        yy = y + 72
        for t in lines:
            s.text(14, yy, t, 14, "sa-s", maxw=292); yy += 20
        yy += 6
        s.text(14, yy, keeps[0], 13, keepcls); yy += 20
        for t in keeps[1:]:
            s.text(14, yy, t, 14, "sa-s", maxw=292); yy += 20
        return yy
    block(0, 172, "BROWSER", "sa-cap", "React app", "sa-t", ["screens, board, chess.js"],
          ["KEEPS", "guest ID, tempo-player", "saved lesson positions", "session cookie"], "sa-cap")
    s.line([(160, 172), (160, 196)], "sa-a", hs=8)
    s.text(172, 190, "HTTP, JSON", 13, "sa-m")
    s.rect(0, 196, 320, 188, "sa-region is-key", rx=10)
    s.text(14, 218, "ONE PYTHON PROCESS", 13, "sa-cap")
    for i, t in enumerate(["Flask handler, picks the player", "Accounts", "Practice controller", "ML engine + Py-FSRS"]):
        s.text(14, 242 + i * 21, t, 15, "sa-t", maxw=292)
    s.text(14, 330, "IN MEMORY, LOST ON RESTART", 13, "sa-cap is-warm")
    s.text(14, 352, "open practice sessions, lock", 14, "sa-t is-warm", maxw=292)
    s.text(14, 372, "21 FSRS weights, read at start", 14, "sa-s", maxw=292)
    s.line([(160, 384), (160, 414)], "sa-a", hs=8)
    s.text(172, 404, "SQL", 13, "sa-m")
    s.rect(0, 414, 320, 108, "sa-node is-key", rx=10)
    s.text(14, 438, "ONE SQLITE FILE", 13, "sa-cap is-key")
    s.text(14, 460, "catalog, practice events", 14, "sa-s")
    s.text(14, 480, "repertoire with FSRS cards", 14, "sa-t is-key")
    s.text(14, 500, "accounts and sign-ins", 14, "sa-s")
    s.text(0, 548, "OFFLINE", 13, "sa-cap is-alt")
    s.text(90, 548, "ml/tempo_ml fits weights", 14, "sa-s", maxw=230)
    save("face1-narrow", s)

# ------------------------------------------------------------------ face 2: one review (sequence)
LIFE_W = [("Browser", None), ("Practice", "controller"), ("ML controller", "and engine"), ("Py-FSRS", "Scheduler"), ("SQLite", "file")]
def face2_wide():
    s = Svg(1000, 500, "Sequence across five lifelines: browser, practice controller, ML controller and engine, Py-FSRS, SQLite. "
            "Request 1 reads the repertoire and picks the opening with the most due lines. Request 2 opens its line with the lowest pass chance, in memory. Request 3, once per move, "
            "saves an attempt. Request 4, the last move, runs one transaction: save the attempt, read the card and attempts, grade, "
            "ask Py-FSRS for the new card, save it and the completion, commit, and only then delete the session and reply with the grade.")
    xs = [60, 300, 520, 730, 920]
    for (a, b), x in zip(LIFE_W, xs):
        s.text(x, 20, a, 18, "sa-t", anchor="middle")
        if b: s.text(x, 40, b, 17, "sa-s", anchor="middle")
        s.add(f'<path class="sa-life" d="M{x} 50V494"/>')
    B, P, M, F, D = xs
    def msg(y, x1, x2, label, cls="sa-a", dash=False, lx=None, anchor="middle", lcls="sa-s", size=17):
        s.line([(x1, y), (x2, y)], cls, hs=8, dash=dash)
        s.text(lx if lx is not None else (x1 + x2) / 2, y - 7, label, size, lcls, anchor=anchor)
    def num(y, n):
        s.add(f'<circle class="sa-num" cx="16" cy="{y-6}" r="12"/>')
        s.text(16, y - 0.5, str(n), 15, "sa-num-t", anchor="middle")
    # 1
    num(82, 1)
    msg(82, B, P, "POST /api/repertoire", lcls="sa-m")
    msg(104, P, D, "read lines; opening with the most due lines", lx=P + 20, anchor="start")
    # 2
    num(146, 2)
    msg(146, B, P, "POST /api/review/opening", lcls="sa-m")
    s.text(P + 20, 152, "opens its line with the lowest pass chance, no write", 17, "sa-s")
    # 3
    num(196, 3)
    msg(196, B, P, "POST /api/move", lcls="sa-m")
    msg(218, P, D, "each move: save move_attempted, commit", lx=P + 20, anchor="start")
    # 4 band
    s.rect(4, 240, 992, 256, "sa-band", rx=10)
    num(272, 4)
    msg(272, B, P, "POST /api/move", lcls="sa-m is-key")
    s.text(984, 262, "THE LAST MOVE", 17, "sa-cap is-key", anchor="end")
    s.rect(D - 9, 288, 18, 178, "sa-txn", rx=4)
    msg(298, P, D, "BEGIN IMMEDIATE, save attempt", lx=P + 20, anchor="start")
    msg(324, P, M, "complete_review", lcls="sa-m")
    msg(350, M, D, "read card + attempts", lx=M + 16, anchor="start")
    s.text(M + 16, 374, "grade the review", 17, "sa-s")
    msg(402, M, F, "review_card", lcls="sa-m")
    msg(422, F, M, "", dash=True)
    s.text((M + F) / 2, 440, "new card, due", 17, "sa-s", anchor="middle")
    msg(462, P, D, "save card + completion, COMMIT", lx=P + 20, anchor="start", lcls="sa-t is-key")
    s.line([(P, 486), (B, 486)], "sa-a is-key", hs=8, dash=True)
    s.text((B + P) / 2, 480, "grade; session deleted", 17, "sa-s", anchor="middle")
    save("face2-wide", s)

def face2_narrow():
    s = Svg(320, 600, "Compact sequence: five lifelines on the left, one row per message with its label on the right.")
    xs = [16, 44, 72, 100, 128]
    heads = ["Browser", "Practice", "ML engine", "Py-FSRS", "SQLite"]
    for x, h in zip(xs, heads):
        s.add(f'<text class="sa-t" font-size="13" transform="translate({x+4} 78) rotate(-90)">{h}</text>')
        s.add(f'<path class="sa-life" d="M{x} 86V596"/>')
    B, P, M, F, D = xs
    LX = 146
    rows = []
    y = [108]
    def row(x1, x2, label, cls="sa-a", lcls="sa-s", dash=False, gap=26, n=None):
        yy = y[0]
        if x1 != x2:
            s.line([(x1, yy), (x2, yy)], cls, hs=6, dash=dash)
        s.text(LX, yy + 5, label, 13, lcls, maxw=176)
        y[0] += gap
    def head(label, key=False):
        yy = y[0] + 4
        s.text(LX, yy, label, 13, "sa-cap is-key" if key else "sa-cap")
        y[0] += 24
    head("1  PICK OPENING")
    row(B, P, "/api/repertoire", lcls="sa-m")
    row(P, D, "read lines, most due")
    head("2  OPEN LINE")
    row(B, P, "lowest pass chance", lcls="sa-s")
    head("3  EACH MOVE")
    row(B, P, "POST /api/move", lcls="sa-m")
    row(P, D, "save attempt, commit")
    s.rect(2, y[0] - 6, 316, 290, "sa-band", rx=8)
    head("4  LAST MOVE", key=True)
    top = y[0] - 12
    row(B, P, "POST /api/move", lcls="sa-m is-key")
    row(P, D, "BEGIN, save attempt")
    row(P, M, "complete_review", lcls="sa-m")
    row(M, D, "read card + attempts")
    row(M, M, "grade the review")
    row(M, F, "review_card", lcls="sa-m")
    row(F, M, "new card, due", dash=True)
    row(M, D, "save card + completion")
    row(P, D, "COMMIT", lcls="sa-t is-key")
    s.rect(D - 6, top, 12, y[0] - top - 18, "sa-txn", rx=3)
    row(P, B, "grade; session deleted", cls="sa-a is-key", dash=True)
    s.h = int(y[0])
    save("face2-narrow", s)

# ------------------------------------------------------------------ face 3: transaction timeline
STEPS3 = [
    ("take lock", "lock"), ("check move", "mem"), ("BEGIN IMMEDIATE", "db"), ("save attempt", "db"),
    ("grade + FSRS card", "db"), ("save completion", "db"), ("COMMIT", "commit"), ("advance or delete session", "mem2"),
    ("release lock", "lock"), ("reply", "reply")]
def face3_wide():
    s = Svg(1000, 430, "Timeline of the last move. Lane one: the controller lock is held from start to end. Lane two: the SQLite "
            "transaction runs from BEGIN IMMEDIATE through saving the attempt, the new card and the completion, to COMMIT. Lane three: "
            "process memory changes only after COMMIT, when the session advances or is deleted. Below: if a write fails the transaction "
            "rolls back and the session is unchanged; if the reply is lost after COMMIT the browser falls behind and there is no retry key.")
    lanes = [("CONTROLLER LOCK", 70), ("SQLITE TRANSACTION", 150), ("PROCESS MEMORY", 230)]
    x0 = 210
    for name, y in lanes:
        s.text(0, y + 6, name, 17, "sa-cap")
        s.add(f'<path class="sa-life" d="M{x0} {y}H1000"/>')
    # lock span
    s.rect(x0, 58, 760, 24, "sa-span", rx=6)
    s.text(x0 + 12, 50, "one request at a time, all players", 17, "sa-s")
    # txn span
    s.rect(360, 138, 360, 24, "sa-span is-key", rx=6)
    tick = [(360, "BEGIN"), (450, "attempt"), (540, "card"), (630, "completion"), (720, "COMMIT")]
    for x, t in tick:
        s.add(f'<path class="sa-tick" d="M{x} 132V168"/>')
        s.text(x, 190, t, 17, "sa-t is-key" if t == "COMMIT" else "sa-s", anchor="middle")
    s.text(x0, 190, "check move", 17, "sa-s")
    # memory change
    s.add(f'<circle class="sa-dot is-key" cx="800" cy="230" r="9"/>')
    s.text(800, 262, "advance or delete", 17, "sa-t", anchor="middle")
    s.text(800, 284, "the session", 17, "sa-t", anchor="middle")
    s.line([(728, 162), (792, 222)], "sa-a is-key", hs=9)
    s.text(740, 212, "after", 17, "sa-s is-key", anchor="end")
    s.text(970, 50, "reply", 17, "sa-s", anchor="end")
    s.text(x0 + 4, 262, "unchanged while the", 17, "sa-s")
    s.text(x0 + 4, 284, "transaction is open", 17, "sa-s")
    s.add(f'<path class="sa-flat" d="M{x0} 230H790"/>')
    # outcomes
    s.add('<path class="sa-rule" d="M0 316H1000"/>')
    outs = [
        ("NORMAL", "is-key", ["saved, then the session", "moves on"]),
        ("A WRITE FAILS", "is-alert", ["rollback; session unchanged;", "browser gets an error"]),
        ("REPLY LOST AFTER COMMIT", "is-warm", ["saved, but the browser is", "behind; no retry key"]),
    ]
    for i, (cap, cls, lines) in enumerate(outs):
        x = i * 340
        s.text(x, 346, cap, 17, "sa-cap " + cls)
        for j, t in enumerate(lines):
            s.text(x, 374 + j * 26, t, 18, "sa-s", maxw=320)
    save("face3-wide", s)

def face3_narrow():
    s = Svg(320, 520, "Vertical timeline of the last move: lock held throughout, transaction from BEGIN to COMMIT, memory changes after COMMIT; three outcomes below.")
    steps = [("take the lock", "lock"), ("check the move", ""), ("BEGIN IMMEDIATE", "db"), ("save attempt", "db"),
             ("grade, new FSRS card", "db"), ("save completion", "db"), ("COMMIT", "db"),
             ("advance or delete session", "mem"), ("release lock, reply", "lock")]
    y0, dy = 50, 30
    s.text(0, 18, "LOCK", 12, "sa-cap"); s.text(56, 18, "TXN", 12, "sa-cap"); s.text(104, 18, "MEM", 12, "sa-cap")
    s.rect(6, y0 - 12, 10, dy * (len(steps) - 1) + 24, "sa-span", rx=4)
    s.rect(62, y0 + 2 * dy - 12, 10, 4 * dy + 24, "sa-span is-key", rx=4)
    s.add(f'<circle class="sa-dot is-key" cx="114" cy="{y0 + 7 * dy}" r="7"/>')
    for i, (t, k) in enumerate(steps):
        y = y0 + i * dy
        cls = "sa-t is-key" if t in ("COMMIT", "advance or delete session") else "sa-s"
        s.text(138, y + 5, t, 14, cls, maxw=180)
    s.add(f'<path class="sa-rule" d="M0 {y0 + 9 * dy - 6}H320"/>')
    y = y0 + 9 * dy + 18
    for cap, cls, line in [("NORMAL", "is-key", "saved, then session moves on"),
                           ("A WRITE FAILS", "is-alert", "rollback; session unchanged"),
                           ("REPLY LOST AFTER COMMIT", "is-warm", "saved; browser behind, no retry key")]:
        s.text(0, y, cap, 12, "sa-cap " + cls); s.text(0, y + 20, line, 14, "sa-s", maxw=318); y += 50
    s.h = y - 18
    save("face3-narrow", s)

# ------------------------------------------------------------------ face 4: weights
def face4_wide():
    s = Svg(1000, 440, "Left, offline: simulated players with seed 20261111, graded by the rule of 2026-12-09, are fitted with the per-move pass arm "
            "into a parameter file (the refit of the 2026-12-09 experiment). Commit d64931c (2026-12-12) "
            "copies its 21 values into backend/fitted_global.csv. Right, at app start: the loader checks columns w0 to w20 in order, one "
            "complete row, finite numbers, and that Py-FSRS keeps them unchanged, then builds one Scheduler with no learning steps. "
            "Each review is scheduled by a copy of it whose target is R*(M), the per-move recall at which a line of M player moves has a "
            "0.9 pass chance, and updates the player's card, stored as JSON in player_lines. Since 2026-12-07 the scheduler matches the "
            "per-move weights. Until 2026-12-12 the file held the A1c-pass fit of 2026-11-16, copied in fd3fe89.")
    # offline region
    s.rect(0, 30, 300, 300, "sa-region is-held", rx=12)
    s.text(16, 20, "OFFLINE  ml/tempo_ml", 17, "sa-cap is-alt")
    s.text(20, 72, "Simulated players", 20, "sa-t")
    s.text(20, 98, "seed 20261111", 17, "sa-m")
    s.line([(60, 112), (60, 146)], "sa-a is-alt", hs=8)
    s.text(20, 176, "Refit of 2026-12-09", 20, "sa-t")
    s.text(20, 202, "pass arm, per-move recall", 17, "sa-s")
    s.line([(60, 216), (60, 250)], "sa-a is-alt", hs=8)
    s.text(20, 280, "fsrs6_general_", 17, "sa-m")
    s.text(20, 302, "parameters.json", 17, "sa-m")
    # gate
    s.add('<path class="sa-gate" d="M330 30V330"/>')
    s.text(345, 52, "COMMIT d64931c", 17, "sa-cap is-alt")
    s.text(345, 76, "copies by hand", 17, "sa-s")
    # 21 cells strip
    cw = 30
    for i in range(21):
        x = 345 + (i % 7) * (cw + 4)
        y = 108 + (i // 7) * 46
        s.rect(x, y, cw, 30, "sa-cell", rx=4)
    s.text(345, 256, "21 values, w0 to w20", 17, "sa-t")
    s.text(345, 280, "backend/fitted_global.csv", 17, "sa-m")
    s.text(345, 304, "equal to the JSON file", 17, "sa-s")
    s.line([(590, 170), (630, 170)], "sa-a is-key", hs=9)
    # loader checks
    s.text(645, 20, "AT APP START", 17, "sa-cap is-key")
    s.rect(640, 30, 360, 150, "sa-node", rx=10)
    s.text(660, 62, "Loader refuses the file unless", 18, "sa-t")
    for i, t in enumerate(["columns w0 to w20, in order", "one complete row, finite numbers", "Py-FSRS keeps every value"]):
        s.add(f'<path class="sa-check" d="M662 {86+i*30} l5 5 l10 -11"/>')
        s.text(686, 92 + i * 30, t, 17, "sa-s", maxw=300)
    s.line([(820, 180), (820, 206)], "sa-a is-key", hs=8)
    s.rect(640, 206, 360, 70, "sa-node is-key", rx=10)
    s.text(660, 236, "One Scheduler, no learning steps", 18, "sa-t is-key", maxw=330)
    s.text(660, 262, "per review: a copy at R*(M)", 17, "sa-s", maxw=330)
    s.line([(820, 276), (820, 300)], "sa-a", hs=8)
    s.text(660, 322, "each review: new card JSON", 17, "sa-t")
    s.text(660, 344, "in player_lines.fsrs_state", 17, "sa-m")
    # limit
    s.add('<path class="sa-rule" d="M0 372H1000"/>')
    s.text(0, 402, "LIMIT", 17, "sa-cap is-warm")
    s.text(130, 402, "Simulated players only; until 2026-12-12 the file held the A1c-pass fit (fd3fe89).", 18, "sa-s", maxw=870)
    s.text(130, 428, "Updating the weights is a manual commit; the app never reads experiment output.", 18, "sa-s", maxw=870)
    save("face4-wide", s)

def face4_narrow():
    s = Svg(320, 560, "Vertical: offline refit of 2026-12-09 with seed 20261111, pass arm; a commit of 2026-12-12 copies 21 values into backend/fitted_global.csv; "
            "the loader checks them; one Scheduler with no learning steps; each review is scheduled by a copy at target R*(M) and stores a new card JSON. "
            "Limit: fitted on simulated players only.")
    s.rect(0, 0, 320, 120, "sa-region is-held", rx=10)
    s.text(14, 24, "OFFLINE  ml/tempo_ml", 13, "sa-cap is-alt")
    s.text(14, 50, "Simulated players, seed 20261111", 14, "sa-t", maxw=292)
    s.text(14, 74, "Refit of 2026-12-09, pass arm", 14, "sa-s", maxw=292)
    s.text(14, 98, "fsrs6_general_parameters.json", 13, "sa-m", maxw=292)
    s.line([(160, 120), (160, 150)], "sa-a is-alt", hs=7)
    s.text(150, 140, "commit d64931c", 13, "sa-m is-alt", anchor="end")
    for i in range(21):
        x = 14 + (i % 7) * 42
        y = 160 + (i // 7) * 26
        s.rect(x, y, 36, 20, "sa-cell", rx=3)
    s.text(14, 256, "21 values in fitted_global.csv", 14, "sa-t", maxw=300)
    s.line([(160, 266), (160, 292)], "sa-a is-key", hs=7)
    s.rect(0, 292, 320, 120, "sa-node", rx=10)
    s.text(14, 316, "AT START, REFUSED UNLESS", 12, "sa-cap is-key")
    for i, t in enumerate(["columns w0 to w20, in order", "one complete row, finite", "Py-FSRS keeps every value"]):
        s.add(f'<path class="sa-check" d="M16 {334+i*24} l4 4 l8 -9"/>')
        s.text(34, 340 + i * 24, t, 14, "sa-s", maxw=280)
    s.line([(160, 412), (160, 436)], "sa-a is-key", hs=7)
    s.rect(0, 436, 320, 64, "sa-node is-key", rx=10)
    s.text(14, 462, "One Scheduler, no learning steps", 16, "sa-t is-key", maxw=300)
    s.text(14, 486, "each review: a copy at target R*(M)", 14, "sa-s", maxw=300)
    s.text(0, 526, "LIMIT", 12, "sa-cap is-warm")
    s.text(0, 548, "fitted on simulated players only", 14, "sa-s", maxw=320)
    save("face4-narrow", s)

# ------------------------------------------------------------------ face 5: which player
def face5_wide():
    s = Svg(1000, 430, "Decision for every practice request. If a valid tempo_session cookie is present, the request acts as the "
            "account's user ID, whatever the body says. Otherwise the body must carry a UUID; a UUID that belongs to an account is "
            "refused with 401, and any other UUID acts as a guest. Beside it: the cookie holds a random token; the database keeps "
            "only its SHA-256 hash for 30 days; passwords are stored as scrypt hashes.")
    def diamond(cx, cy, w, h, cls="sa-node"):
        s.add(f'<path class="{cls}" d="M{cx} {cy-h/2}L{cx+w/2} {cy}L{cx} {cy+h/2}L{cx-w/2} {cy}Z"/>')
    s.rect(0, 30, 170, 64, "sa-node", rx=10)
    s.text(85, 58, "Practice", 19, "sa-t", anchor="middle")
    s.text(85, 82, "request", 19, "sa-t", anchor="middle")
    s.line([(170, 62), (220, 62)], "sa-a", hs=8)
    diamond(330, 62, 220, 84)
    s.text(330, 58, "valid session", 17, "sa-t", anchor="middle")
    s.text(330, 80, "cookie?", 17, "sa-t", anchor="middle")
    s.line([(440, 62), (560, 62)], "sa-a is-key", hs=9)
    s.text(500, 52, "yes", 17, "sa-s is-key", anchor="middle")
    s.rect(560, 26, 220, 72, "sa-node is-key", rx=10)
    s.text(580, 56, "Act as the account", 19, "sa-t is-key")
    s.text(580, 82, "body player_id ignored", 17, "sa-s")
    s.line([(330, 104), (330, 160)], "sa-a", hs=9)
    s.text(342, 138, "no", 17, "sa-s")
    diamond(330, 202, 220, 84)
    s.text(330, 198, "body player_id", 17, "sa-t", anchor="middle")
    s.text(330, 220, "is a UUID?", 17, "sa-t", anchor="middle")
    s.line([(220, 202), (130, 202)], "sa-a is-alert", hs=9)
    s.text(176, 192, "no", 17, "sa-s", anchor="middle")
    s.text(10, 208, "400", 22, "sa-t is-alert")
    s.line([(330, 244), (330, 300)], "sa-a", hs=9)
    s.text(342, 278, "yes", 17, "sa-s")
    diamond(330, 342, 220, 84)
    s.text(330, 338, "UUID belongs", 17, "sa-t", anchor="middle")
    s.text(330, 360, "to an account?", 17, "sa-t", anchor="middle")
    s.line([(220, 342), (130, 342)], "sa-a is-alert", hs=9)
    s.text(176, 332, "yes", 17, "sa-s", anchor="middle")
    s.text(10, 340, "401", 22, "sa-t is-alert")
    s.text(10, 364, "sign in", 17, "sa-s")
    s.line([(440, 342), (560, 342)], "sa-a", hs=9)
    s.text(500, 332, "no", 17, "sa-s", anchor="middle")
    s.rect(560, 306, 220, 72, "sa-node", rx=10)
    s.text(580, 336, "Act as the guest", 19, "sa-t")
    s.text(580, 362, "ID from localStorage", 17, "sa-s")
    # right panel: what is stored
    s.add('<path class="sa-vrule" d="M820 20V410"/>')
    s.text(845, 40, "COOKIE", 17, "sa-cap")
    s.text(845, 66, "random token", 18, "sa-t")
    s.text(845, 90, "HttpOnly, SameSite", 17, "sa-s")
    s.text(845, 140, "DATABASE KEEPS", 17, "sa-cap is-key")
    s.text(845, 166, "SHA-256 of it", 18, "sa-t is-key")
    s.text(845, 190, "for 30 days", 17, "sa-s")
    s.text(845, 240, "PASSWORDS", 17, "sa-cap")
    s.text(845, 266, "scrypt hash", 18, "sa-t")
    s.text(845, 290, "salted, 16 bytes", 17, "sa-s")
    s.text(845, 340, "GOOGLE", 17, "sa-cap")
    s.text(845, 366, "ID token checked", 18, "sa-t")
    s.text(845, 390, "by Google", 17, "sa-s")
    save("face5-wide", s)

def face5_narrow():
    s = Svg(320, 470, "Vertical decision: valid session cookie acts as the account; otherwise a UUID in the body is required; a registered UUID is refused with 401; any other UUID acts as a guest.")
    def q(y, a, b):
        s.rect(0, y, 200, 52, "sa-node", rx=26)
        s.text(100, y + 22, a, 14, "sa-t", anchor="middle"); s.text(100, y + 41, b, 14, "sa-t", anchor="middle")
    s.text(0, 16, "EVERY PRACTICE REQUEST", 12, "sa-cap")
    q(28, "valid session", "cookie?")
    s.line([(200, 54), (226, 54)], "sa-a is-key", hs=6)
    s.text(232, 50, "yes: act as", 13, "sa-s is-key"); s.text(232, 68, "the account", 13, "sa-t is-key")
    s.line([(100, 80), (100, 110)], "sa-a", hs=7); s.text(108, 100, "no", 13, "sa-s")
    q(110, "body player_id", "is a UUID?")
    s.line([(200, 136), (226, 136)], "sa-a is-alert", hs=6); s.text(232, 141, "no: 400", 13, "sa-t is-alert")
    s.line([(100, 162), (100, 192)], "sa-a", hs=7); s.text(108, 182, "yes", 13, "sa-s")
    q(192, "UUID belongs", "to an account?")
    s.line([(200, 218), (226, 218)], "sa-a is-alert", hs=6); s.text(232, 223, "yes: 401", 13, "sa-t is-alert")
    s.line([(100, 244), (100, 274)], "sa-a", hs=7); s.text(108, 264, "no", 13, "sa-s")
    s.rect(0, 274, 200, 44, "sa-node", rx=10); s.text(100, 301, "act as the guest", 14, "sa-t", anchor="middle")
    s.add('<path class="sa-rule" d="M0 340H320"/>')
    rows = [("COOKIE", "random token, HttpOnly"), ("DATABASE KEEPS", "SHA-256 of it, 30 days"), ("PASSWORDS", "scrypt hash, 16-byte salt")]
    for i, (a, b) in enumerate(rows):
        s.text(0, 366 + i * 38, a, 12, "sa-cap is-key" if i == 1 else "sa-cap"); s.text(0, 384 + i * 38, b, 14, "sa-s")
    s.h = 466
    save("face5-narrow", s)

# ------------------------------------------------------------------ face 6: hosting
def face6_wide():
    s = Svg(1000, 430, "Left: the Dockerfile builds in three stages: Node 22 builds the frontend, Alpine fetches Litestream 0.5.17 and checks its hash, "
            "and a Python 3.13 image installs the backend and gunicorn 23.0.0. Right: at start, with LITESTREAM_BUCKET set, the "
            "database is restored from S3-compatible storage, then Litestream runs Gunicorn with 1 worker and 4 threads and copies "
            "changes back about once a second. Gunicorn builds the same Flask app with Secure cookies and fills an empty database "
            "with the catalog. Status: the image was not built on Render according to commit 5be8698; no deployment is verified.")
    s.text(0, 20, "DOCKERFILE, THREE STAGES", 17, "sa-cap")
    stages = [("node:22", "npm ci, npm run build"), ("alpine:3.20", "Litestream 0.5.17, hash checked"), ("python:3.13", "backend + gunicorn 23.0.0")]
    for i, (a, b) in enumerate(stages):
        y = 34 + i * 82
        s.rect(0, y, 300, 66, "sa-node", rx=10)
        s.text(18, y + 28, a, 19, "sa-m")
        s.text(18, y + 52, b, 17, "sa-s", maxw=270)
    s.line([(150, 100), (150, 116)], "sa-a", hs=6)
    s.line([(150, 182), (150, 198)], "sa-a", hs=6)
    s.line([(300, 231), (350, 231)], "sa-a", hs=9)
    s.text(0, 300, "frontend/dist, weights and the", 17, "sa-s")
    s.text(0, 324, "catalog database go into the image", 17, "sa-s")
    # container
    s.text(350, 20, "CONTAINER START, deploy/start.sh", 17, "sa-cap")
    s.rect(350, 34, 650, 300, "sa-region", rx=12)
    s.rect(370, 52, 190, 60, "sa-node", rx=10)
    s.text(386, 78, "restore the file", 18, "sa-t")
    s.text(386, 100, "if a copy exists", 17, "sa-s")
    s.line([(560, 82), (600, 82)], "sa-a", hs=8)
    s.rect(600, 52, 380, 254, "sa-node is-key", rx=10)
    s.text(620, 80, "litestream replicate", 18, "sa-m is-key")
    s.rect(620, 96, 340, 116, "sa-node", rx=8)
    s.text(638, 124, "Gunicorn", 19, "sa-t")
    s.text(638, 150, "1 worker, 4 threads", 18, "sa-t is-key")
    s.text(638, 176, "hosted_app(): same Flask app,", 17, "sa-s")
    s.text(638, 198, "Secure cookies", 17, "sa-s")
    # sqlite + bucket
    s.add('<path class="sa-db" d="M640 238 C640 226 760 226 760 238 L760 286 C760 298 640 298 640 286 Z"/>')
    s.text(700, 270, "SQLite file", 17, "sa-t", anchor="middle")
    s.line([(760, 254), (850, 254)], "sa-a is-key", hs=8)
    s.line([(850, 278), (760, 278)], "sa-a", hs=8, dash=True)
    s.text(805, 244, "~1 s", 17, "sa-s is-key", anchor="middle")
    s.rect(850, 232, 120, 64, "sa-node is-held", rx=8)
    s.text(910, 260, "S3 bucket", 17, "sa-t", anchor="middle")
    s.text(910, 284, "outside", 17, "sa-s", anchor="middle")
    s.line([(910, 232), (910, 212), (545, 212), (545, 112)], "sa-a", hs=8, dash=True)
    s.text(370, 150, "empty database:", 17, "sa-s")
    s.text(370, 174, "copy the catalog", 17, "sa-s")
    s.text(370, 198, "from the image", 17, "sa-s")
    s.text(370, 256, "no bucket set:", 17, "sa-s is-warm")
    s.text(370, 280, "warns, nothing", 17, "sa-s is-warm")
    s.text(370, 304, "is backed up", 17, "sa-s is-warm")
    # status
    s.add('<path class="sa-rule" d="M0 360H1000"/>')
    s.text(0, 392, "NOT VERIFIED", 17, "sa-cap is-alert")
    s.text(160, 392, "Commit 5be8698 (2026-11-17) says the image was not yet built on Render;", 18, "sa-s", maxw=830)
    s.text(160, 418, "no later record says it was. This page makes no claim that a service runs.", 18, "sa-s", maxw=830)
    save("face6-wide", s)

def face6_narrow():
    s = Svg(320, 560, "Vertical: three Docker stages, then container start: restore the database if a copy exists, Litestream runs Gunicorn with 1 worker and 4 threads, changes copied to a bucket about once a second. Not verified on Render.")
    s.text(0, 16, "DOCKERFILE", 12, "sa-cap")
    for i, (a, b) in enumerate([("node:22", "builds the frontend"), ("alpine:3.20", "Litestream 0.5.17"), ("python:3.13", "gunicorn 23.0.0")]):
        y = 26 + i * 52
        s.rect(0, y, 320, 44, "sa-node", rx=8)
        s.text(12, y + 27, a, 14, "sa-m"); s.text(130, y + 27, b, 13, "sa-s", maxw=180)
    s.line([(160, 182), (160, 206)], "sa-a", hs=7)
    s.text(0, 226, "CONTAINER START", 12, "sa-cap")
    s.rect(0, 236, 320, 44, "sa-node", rx=8); s.text(12, 263, "restore the file if a copy exists", 14, "sa-s", maxw=300)
    s.line([(160, 280), (160, 300)], "sa-a", hs=7)
    s.rect(0, 300, 320, 120, "sa-node is-key", rx=8)
    s.text(12, 324, "litestream replicate", 14, "sa-m is-key")
    s.text(12, 350, "Gunicorn", 15, "sa-t"); s.text(100, 350, "1 worker, 4 threads", 14, "sa-t is-key")
    s.text(12, 374, "same Flask app, Secure cookies", 14, "sa-s")
    s.text(12, 400, "SQLite file to bucket, ~1 s", 14, "sa-s")
    s.add('<path class="sa-rule" d="M0 444H320"/>')
    s.text(0, 468, "NOT VERIFIED", 12, "sa-cap is-alert")
    s.text(0, 490, "5be8698: image not yet built", 14, "sa-s")
    s.text(0, 510, "on Render; no service claimed", 14, "sa-s")
    s.h = 520
    save("face6-narrow", s)


# ================================================================== chapter figures
def fig_sequence():
    s = Svg(1000, 640, "Full sequence of one planner review across browser, Flask handler, practice controller, ML controller and engine, Py-FSRS and SQLite, "
            "including the player lookup for each request, the read and write transactions, and the final transaction that grades and reschedules.")
    heads = [("Browser", "React app"), ("Flask handler", "web.py"), ("Practice", "controller"), ("ML controller", "and engine"), ("Py-FSRS", "Scheduler"), ("SQLite", "file")]
    xs = [60, 230, 410, 600, 780, 930]
    for (a, b), x in zip(heads, xs):
        s.text(x, 20, a, 17, "sa-t", anchor="middle"); s.text(x, 40, b, 15, "sa-s", anchor="middle")
        s.add(f'<path class="sa-life" d="M{x} 50V636"/>')
    B, H, P, M, F, D = xs
    y = [76]
    def msg(x1, x2, label, cls="sa-a", dash=False, lcls="sa-s", side="start", step=24):
        yy = y[0]
        if x1 != x2:
            s.line([(x1, yy), (x2, yy)], cls, hs=7, dash=dash)
        lx = min(x1, x2) + 12 if side == "start" else (x1 + x2) / 2
        s.text(lx, yy - 6, label, 15, lcls, anchor="start" if side == "start" else "middle")
        y[0] += step
    def gap(n=10): y[0] += n
    def band(label, h, key=False):
        s.rect(4, y[0] - 20, 992, h, "sa-band" if key else "sa-span", rx=8)
        s.text(14, y[0] - 2, label, 15, "sa-cap is-key" if key else "sa-cap")
        y[0] += 30
    band("1  POST /api/repertoire", 152)
    msg(B, H, "JSON with player_id; cookie if signed in", lcls="sa-s")
    msg(H, D, "read: cookie hash in auth_sessions", lcls="sa-s")
    msg(H, P, "repertoire(player)", lcls="sa-m")
    msg(P, D, "read: player_lines with cards and review history", lcls="sa-s")
    msg(P, B, "lines with pass chances, suggested_family_id", dash=True, side="start", step=30)
    gap(16)
    band("2  POST /api/review/opening", 80)
    msg(B, P, "family_id; due lines ordered, first one opened in memory", lcls="sa-s")
    msg(P, B, "status play, session_id, queue", dash=True, step=30)
    gap(16)
    band("3  POST /api/move, every move before the last", 104)
    msg(B, P, "session_id, move_index, move_uci, response_time_ms", lcls="sa-m")
    msg(P, D, "write txn: INSERT move_attempted; COMMIT; then advance", lcls="sa-s")
    msg(P, B, "right or wrong; no hint after a mistake", dash=True, step=30)
    gap(16)
    top = y[0]
    band("4  POST /api/move, the last move", 248, key=True)
    msg(B, P, "the last move", lcls="sa-m is-key")
    msg(P, D, "BEGIN IMMEDIATE; INSERT move_attempted", lcls="sa-s")
    msg(P, M, "complete_review(db, ...)", lcls="sa-m")
    msg(M, D, "SELECT card + this session's attempts", lcls="sa-s")
    msg(M, F, "grade, then review_card", lcls="sa-s")
    msg(F, M, "new card, due", dash=True)
    msg(M, D, "UPDATE player_lines: card and dates", lcls="sa-s")
    msg(P, D, "INSERT session_completed; COMMIT", lcls="sa-t is-key")
    msg(P, B, "grade and grading details; session deleted", cls="sa-a is-key", dash=True)
    s.rect(D - 8, top + 42, 16, 166, "sa-txn", rx=4)
    s.h = int(y[0])
    save("fig-sequence", s)

def fig_timeline():
    s = Svg(1000, 420, "Detailed order inside submit_move for the last move, with the function at each step and the two failure outcomes.")
    steps = [
        (70, "with self.lock", "take the lock"),
        (175, "check index", "move must match"),
        (280, "BEGIN IMMEDIATE", "SQLite write lock"),
        (385, "add_event", "move_attempted"),
        (490, "complete_review", "grade, Py-FSRS, card"),
        (595, "add_event", "session_completed"),
        (700, "end of with", "COMMIT"),
        (810, "move_index, del", "memory changes"),
        (930, "return", "reply"),
    ]
    s.add('<path class="sa-a" d="M20 120H980"/>')
    s.rect(262, 100, 456, 40, "sa-span is-key", rx=8)
    s.text(490, 152, "one SQLite transaction", 15, "sa-cap is-key", anchor="middle")
    s.rect(30, 166, 920, 22, "sa-span", rx=6)
    s.text(40, 182, "the controller lock is held for the whole request", 15, "sa-s")
    for i, (x, a, b) in enumerate(steps):
        key = b in ("COMMIT", "memory changes")
        s.add(f'<circle class="sa-dot{" is-key" if key else ""}" cx="{x}" cy="120" r="7"/>')
        s.text(x, 50 if i % 2 == 0 else 78, a, 15, "sa-m", anchor="middle")
        s.add(f'<path class="sa-life" d="M{x} {56 if i % 2 == 0 else 84}V112"/>')
        s.text(x, 214 if i % 2 == 0 else 238, b, 15, "sa-t is-key" if key else "sa-s", anchor="middle")
    # branches
    s.line([(490, 222), (490, 262), (300, 262), (300, 290)], "sa-a is-alert", hs=7)
    s.rect(120, 290, 360, 104, "sa-node", rx=10)
    s.text(140, 318, "A step raises before COMMIT", 16, "sa-t is-alert")
    s.text(140, 344, "the transaction rolls back; no row of", 15, "sa-s")
    s.text(140, 366, "this request stays; the session does not", 15, "sa-s")
    s.text(140, 388, "advance; the browser gets a 4xx error", 15, "sa-s")
    s.line([(930, 222), (930, 262), (720, 262), (720, 290)], "sa-a is-alert", hs=7)
    s.rect(540, 290, 440, 104, "sa-node", rx=10)
    s.text(560, 318, "The reply is lost after COMMIT", 16, "sa-t is-warm")
    s.text(560, 344, "the review is saved and the session is gone,", 15, "sa-s")
    s.text(560, 366, "but the browser never sees it; no request ID", 15, "sa-s")
    s.text(560, 388, "lets it retry safely", 15, "sa-s")
    save("fig-timeline", s)

def fig_threads():
    s = Svg(1000, 300, "Gunicorn runs one process with four threads. Every session-changing request waits for one controller lock. "
            "The open sessions live in a dictionary in that process. A second process would have its own dictionary and its own lock, "
            "which is why the hosted start runs one worker.")
    s.rect(0, 20, 640, 270, "sa-region is-key", rx=12)
    s.text(20, 48, "ONE PROCESS, gunicorn --workers 1 --threads 4", 15, "sa-cap is-key")
    for i in range(4):
        y = 72 + i * 50
        s.rect(20, y, 150, 38, "sa-node", rx=8)
        s.text(36, y + 25, f"thread {i+1}", 15, "sa-m")
        s.line([(170, y + 19), (300, 165)], "sa-a", hs=8)
    s.add('<rect class="sa-node is-key" x="300" y="130" width="110" height="70" rx="10"/>')
    s.text(355, 162, "lock", 17, "sa-t is-key", anchor="middle")
    s.text(355, 186, "one at a time", 15, "sa-s", anchor="middle")
    s.line([(410, 165), (450, 165)], "sa-a is-key", hs=8)
    s.rect(450, 80, 170, 170, "sa-node", rx=10)
    s.text(466, 108, "sessions", 16, "sa-t")
    s.text(466, 130, "dict by player", 15, "sa-s")
    for i in range(3):
        s.rect(466, 146 + i * 30, 138, 22, "sa-span", rx=4)
    s.text(466, 240, "one per player", 15, "sa-s")
    s.rect(680, 20, 320, 270, "sa-region is-held", rx=12)
    s.text(700, 48, "A SECOND PROCESS", 15, "sa-cap is-alt")
    s.text(700, 84, "its own lock and its own", 16, "sa-t")
    s.text(700, 106, "sessions dict: a move sent", 16, "sa-t")
    s.text(700, 128, "there finds no session", 16, "sa-t")
    s.text(700, 170, "not used: the hosted start", 15, "sa-s")
    s.text(700, 192, "runs one worker, and the", 15, "sa-s")
    s.text(700, 214, "local server is one process", 15, "sa-s")
    save("fig-threads", s)

def fig_weights():
    s = Svg(1000, 330, "From experiment to card: the offline fit writes a parameter file; a commit of 2026-12-12 copied the 21 values of the 2026-12-09 refit "
            "into backend/fitted_global.csv (commit fd3fe89 had copied the A1c-pass fit); "
            "web.main, hosting.hosted_app and the terminal demo pass that file to MLEngine.from_weights_file, which checks it and builds one Scheduler; "
            "each review reads the player's card JSON, calls review_card on a copy of the Scheduler at target R*(M) and writes the new card back.")
    cols = [
        (0, 190, "OFFLINE", "is-alt", ["2026-12-09 refit", "seed 20261111", "pass arm"], "sa-region is-held"),
        (230, 190, "IN GIT", "is-alt", ["fitted_global.csv", "one row, w0 to w20", "copied 2026-12-12"], "sa-node"),
        (460, 250, "AT START", "is-key", ["from_weights_file", "checks the file, then", "builds one Scheduler"], "sa-node is-key"),
        (750, 250, "EVERY REVIEW", "is-key", ["card from player_lines", "review_card at R*(M)", "new card JSON back"], "sa-node"),
    ]
    for x, w, cap, ccls, lines, ncls in cols:
        s.text(x, 20, cap, 15, "sa-cap " + ccls)
        s.rect(x, 34, w, 150, ncls, rx=10)
        for i, t in enumerate(lines):
            s.text(x + 16, 72 + i * 32, t, 16 if i == 0 else 15, ("sa-t" if i == 0 else "sa-s") if "(" not in t else "sa-m", maxw=w - 24)
    for x1, x2, lab in [(190, 230, ""), (420, 460, ""), (710, 750, "")]:
        s.line([(x1, 109), (x2, 109)], "sa-a is-key" if x1 > 400 else "sa-a is-alt", hs=8)
    s.add('<path class="sa-rule" d="M0 214H1000"/>')
    s.text(0, 244, "WHO PASSES THE FILE", 15, "sa-cap")
    s.text(0, 270, "web.main, hosting.hosted_app and the terminal demo pass backend/fitted_global.csv.", 15, "sa-s")
    s.text(0, 294, "Without a file, create_backend uses the Py-FSRS default weights. Nothing reads newer experiment output.", 15, "sa-s")
    s.text(0, 318, "desired_retention is the review's R*(M) since 2026-12-07; enable_fuzzing is left at True (local fsrs 6.3.2).", 15, "sa-s")
    save("fig-weights", s)

def fig_signin():
    s = Svg(1000, 360, "Three ways to a session. Email and password: scrypt check. Google: ID token checked at Google's tokeninfo for audience, issuer, "
            "verified email and expiry, then linked by Google subject or email. Password reset: a 30-minute single-use link sets a new scrypt hash "
            "and deletes every session, after which the player signs in again. Sign-in writes the SHA-256 of a new token to auth_sessions and "
            "sends the token in an HttpOnly cookie for 30 days.")
    rows = [
        ("Email and password", ["register: new user, scrypt hash", "login: scrypt recomputed, compared"], "sa-node"),
        ("Google", ["tokeninfo: aud, iss, email_verified, exp", "link by google_sub, else by email"], "sa-node"),
        ("Password reset", ["link by email, 30 minutes, single use", "new hash, sessions deleted, sign in again"], "sa-node is-held"),
    ]
    for i, (a, lines, cls) in enumerate(rows):
        y = 20 + i * 110
        s.rect(0, y, 440, 92, cls, rx=10)
        s.text(18, y + 30, a, 17, "sa-t")
        for j, t in enumerate(lines):
            s.text(18, y + 56 + j * 22, t, 15, "sa-s", maxw=410)
        if i < 2:
            s.line([(440, y + 46), (520, 175)], "sa-a is-key", hs=8)
    s.rect(520, 120, 220, 110, "sa-node is-key", rx=10)
    s.text(540, 152, "_sign_in", 17, "sa-m is-key")
    s.text(540, 178, "token: 32 random bytes", 15, "sa-s")
    s.text(540, 200, "store SHA-256 only", 15, "sa-s")
    s.text(540, 222, "expires in 30 days", 15, "sa-s")
    s.line([(740, 175), (780, 175)], "sa-a is-key", hs=8)
    s.rect(780, 100, 220, 150, "sa-node", rx=10)
    s.text(796, 130, "Set-Cookie", 16, "sa-m")
    s.text(796, 156, "tempo_session", 15, "sa-m")
    s.text(796, 182, "HttpOnly, SameSite=Lax", 15, "sa-s")
    s.text(796, 204, "Path=/, 30 days", 15, "sa-s")
    s.text(796, 226, "Secure when hosted", 15, "sa-s")
    save("fig-signin", s)

def fig_hosting():
    s = Svg(1000, 250, "Two ways to run the same create_app. Local: python -m backend.web, Flask's development server on 127.0.0.1:8000, files in backend/, "
            "Vite proxies /api in development. Hosted: the Docker image starts deploy/start.sh, Gunicorn binds 0.0.0.0 on $PORT (10000 by default) "
            "and calls hosting.hosted_app, which gives the database the catalog of the image and turns on Secure cookies.")
    s.rect(0, 20, 470, 210, "sa-node", rx=12)
    s.text(20, 50, "LOCAL", 15, "sa-cap")
    s.text(20, 82, "python -m backend.web", 16, "sa-m")
    for i, t in enumerate(["Flask development server", "127.0.0.1:8000, loopback only", "database and weights from backend/", "Vite dev server proxies /api to it", "cookies without Secure"]):
        s.text(20, 112 + i * 24, t, 15, "sa-s")
    s.rect(530, 20, 470, 210, "sa-node is-key", rx=12)
    s.text(550, 50, "HOSTED IMAGE", 15, "sa-cap is-key")
    s.text(550, 82, "sh deploy/start.sh", 16, "sa-m")
    for i, t in enumerate(["Gunicorn, 1 worker, 4 threads", "0.0.0.0:$PORT, 10000 by default", "TEMPO_DATABASE, given the image's catalog", "built frontend served by Flask", "Secure cookies; HTTPS is the host's"]):
        s.text(550, 112 + i * 24, t, 15, "sa-s")
    s.text(500, 130, "same", 15, "sa-t is-key", anchor="middle")
    s.text(500, 150, "app", 15, "sa-t is-key", anchor="middle")
    save("fig-hosting", s)


def drawings():
    FRAG.clear(); warns.clear()
    for f in [face1_wide, face1_narrow, face2_wide, face2_narrow, face3_wide, face3_narrow, face4_wide, face4_narrow,
              face5_wide, face5_narrow, face6_wide, face6_narrow,
              fig_sequence, fig_timeline, fig_threads, fig_weights, fig_signin, fig_hosting]:
        f()
    return dict(FRAG)
