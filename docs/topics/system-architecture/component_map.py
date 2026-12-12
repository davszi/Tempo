"""Body of the component map (Figure 1) inside system-architecture.html, using that file's svg classes.

build_page.py places BODY in the HTML; the manifest recipe then extracts docs/figures/tempo-system-architecture.svg.
"""
P = []
def a(s): P.append(s)
def t(x, y, s, cls=None, anchor=None):
    c = f' class="{cls}"' if cls else ""
    an = f' text-anchor="{anchor}"' if anchor else ""
    a(f'<text{c} x="{x:g}" y="{y:g}"{an}>{s}</text>')
def r(x, y, w, h, cls="node", rx=8):
    a(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>')
def p(d, cls="request", m="request-arrow"):
    a(f'<path class="{cls}" d="{d}" marker-end="url(#{m})"/>')

a('<rect width="1100" height="600" fill="#101822"/>')
r(16, 44, 236, 380, "region", 12); t(34, 74, "Player's browser", "region-title")
r(300, 16, 560, 432, "region", 12); t(320, 46, "One Python process · Flask app", "region-title")
r(16, 488, 1068, 96, "region training", 12); t(34, 516, "Offline · ml/tempo_ml · outside the app", "region-title")
# browser
r(36, 92, 196, 64); t(134, 120, "React app", None, "middle"); t(134, 143, "screens, board, chess.js", "label", "middle")
t(36, 198, "localStorage", "label key"); t(36, 221, "guest ID, tempo-player", "label"); t(36, 244, "lesson saves, appearance", "label")
t(36, 286, "Cookie", "label key"); t(36, 309, "tempo_session, HttpOnly", "label")
t(36, 351, "frontend/dist is built", "label"); t(36, 374, "by Vite, served by Flask", "label")
# python process
r(320, 64, 520, 64); t(580, 92, "Flask handler · web.py", None, "middle"); t(580, 115, "routes /api/*, picks the player, serves frontend/dist", "label", "middle")
r(320, 190, 210, 64); t(425, 218, "Accounts", None, "middle"); t(425, 241, "auth.py, reset_email.py", "label", "middle")
r(580, 190, 260, 64); t(710, 218, "Practice controller", None, "middle"); t(710, 241, "lock, open sessions in memory", "label", "middle")
r(320, 330, 210, 64, "ext"); t(425, 357, "Google, optional", None, "middle"); t(425, 380, "tokeninfo, Gmail API", "label", "middle")
r(580, 290, 260, 52); t(710, 321, "ML controller", None, "middle")
r(580, 370, 260, 64, "node key"); t(710, 397, "ML engine + Py-FSRS", None, "middle"); t(710, 420, "grades; Scheduler with 21 weights", "label", "middle")
# sqlite
a('<path class="db" d="M920 100 C920 74 1084 74 1084 100 L1084 390 C1084 416 920 416 920 390 Z"/>')
a('<path class="db-rim" d="M920 100 C920 126 1084 126 1084 100"/>')
t(1002, 156, "SQLite file", None, "middle")
rows = [("catalog", ["opening_families,", "opening_lines"]), ("practice", ["practice_events,", "player_lines + card"]), ("accounts", ["users, auth_sessions,", "password_resets"])]
y = 190
for h, bs in rows:
    t(936, y, h, "label key"); y += 22
    for b in bs:
        t(936, y, b, "label"); y += 21
    y += 14
# requests
p("M232 112H320"); t(276, 102, "JSON", "label", "middle"); t(276, 132, "HTTP", "label", "middle")
p("M425 128V190"); t(415, 164, "who is it?", "label", "end")
p("M710 128V190"); t(720, 164, "practice action", "label", "start")
p("M710 254V290"); t(720, 277, "suggest, complete", "label", "start")
p("M710 342V370")
p("M425 254V330", "request ext-line"); t(435, 296, "sign-in checks", "label", "start")
p("M860 250H920"); t(890, 240, "SQL", "label", "middle")
# offline lane
boxes = [(34, 196, "Synthetic players"), (276, 196, "Simulated reviews"), (518, 196, "FSRS fitter"), (760, 170, "Dated run")]
for i, (x, w, s) in enumerate(boxes):
    r(x, 528, w, 42, "node training-node"); t(x + w / 2, 555, s, None, "middle")
    nx = boxes[i + 1][0] if i < 3 else 972
    p(f"M{x+w} 549H{nx}", "transfer", "transfer-arrow")
r(972, 528, 100, 42, "node training-node"); t(1022, 555, "CSV", None, "middle")
t(966, 520, "commit by hand", "label", "end")
p("M1022 528V458H896V402H840", "transfer", "transfer-arrow")
t(1010, 480, "fitted_global.csv,", "label", "end"); t(1010, 500, "read at start", "label", "end")
BODY = "\n".join(P)
