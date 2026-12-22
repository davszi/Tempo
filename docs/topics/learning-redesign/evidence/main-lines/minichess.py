"""Minimal legal-move chess for UCI<->SAN conversion (python-chess not installed)."""
FILES = "abcdefgh"
N_D = [(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]
K_D = [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
B_D = [(1,1),(1,-1),(-1,1),(-1,-1)]
R_D = [(1,0),(-1,0),(0,1),(0,-1)]

def sq(s): return (FILES.index(s[0]), int(s[1]) - 1)
def name(c): return FILES[c[0]] + str(c[1] + 1)

class Board:
    def __init__(self):
        self.b = {}
        back = "RNBQKBNR"
        for i in range(8):
            self.b[(i,0)] = "w" + back[i]; self.b[(i,1)] = "wP"
            self.b[(i,7)] = "b" + back[i]; self.b[(i,6)] = "bP"
        self.turn = "w"; self.castle = set("KQkq"); self.ep = None
    def copy(self):
        n = Board.__new__(Board); n.b = dict(self.b); n.turn = self.turn
        n.castle = set(self.castle); n.ep = self.ep; return n
    def attacked(self, c, by):
        x, y = c
        for dx, dy in N_D:
            if self.b.get((x+dx, y+dy)) == by + "N": return True
        for dx, dy in K_D:
            if self.b.get((x+dx, y+dy)) == by + "K": return True
        py = -1 if by == "w" else 1
        for dx in (-1, 1):
            if self.b.get((x+dx, y+py)) == by + "P": return True
        for dirs, ps in ((B_D, "BQ"), (R_D, "RQ")):
            for dx, dy in dirs:
                nx, ny = x+dx, y+dy
                while 0 <= nx < 8 and 0 <= ny < 8:
                    p = self.b.get((nx, ny))
                    if p:
                        if p[0] == by and p[1] in ps: return True
                        break
                    nx += dx; ny += dy
        return False
    def pseudo(self):
        t = self.turn; o = "b" if t == "w" else "w"; out = []
        for (x, y), p in list(self.b.items()):
            if p[0] != t: continue
            k = p[1]
            if k == "P":
                d = 1 if t == "w" else -1; start = 1 if t == "w" else 6; last = 7 if t == "w" else 0
                promos = ["q","r","b","n"]
                if (x, y+d) not in self.b:
                    if y+d == last: out += [((x,y),(x,y+d),pr) for pr in promos]
                    else: out.append(((x,y),(x,y+d),None))
                    if y == start and (x, y+2*d) not in self.b: out.append(((x,y),(x,y+2*d),None))
                for dx in (-1, 1):
                    tc = (x+dx, y+d)
                    if not (0 <= tc[0] < 8): continue
                    tp = self.b.get(tc)
                    if (tp and tp[0] == o) or tc == self.ep:
                        if y+d == last: out += [((x,y),tc,pr) for pr in promos]
                        else: out.append(((x,y),tc,None))
            elif k in "NK":
                for dx, dy in (N_D if k == "N" else K_D):
                    tc = (x+dx, y+dy)
                    if 0 <= tc[0] < 8 and 0 <= tc[1] < 8:
                        tp = self.b.get(tc)
                        if not tp or tp[0] == o: out.append(((x,y),tc,None))
                if k == "K":
                    r = 0 if t == "w" else 7
                    if (x, y) == (4, r) and not self.attacked((4, r), o):
                        ks, qs = ("K","Q") if t == "w" else ("k","q")
                        if ks in self.castle and (5,r) not in self.b and (6,r) not in self.b and self.b.get((7,r)) == t+"R" \
                           and not self.attacked((5,r),o) and not self.attacked((6,r),o):
                            out.append(((4,r),(6,r),None))
                        if qs in self.castle and all((f,r) not in self.b for f in (1,2,3)) and self.b.get((0,r)) == t+"R" \
                           and not self.attacked((3,r),o) and not self.attacked((2,r),o):
                            out.append(((4,r),(2,r),None))
            else:
                dirs = B_D if k == "B" else R_D if k == "R" else B_D + R_D
                for dx, dy in dirs:
                    nx, ny = x+dx, y+dy
                    while 0 <= nx < 8 and 0 <= ny < 8:
                        tp = self.b.get((nx, ny))
                        if tp and tp[0] == t: break
                        out.append(((x,y),(nx,ny),None))
                        if tp: break
                        nx += dx; ny += dy
        return out
    def apply(self, m):
        f, tc, pr = m; p = self.b.pop(f); t = self.turn
        if p[1] == "P" and tc == self.ep and tc not in self.b:
            self.b.pop((tc[0], f[1]), None)
        if p[1] == "K" and abs(tc[0]-f[0]) == 2:
            r = f[1]
            if tc[0] == 6: self.b[(5,r)] = self.b.pop((7,r))
            else: self.b[(3,r)] = self.b.pop((0,r))
        self.b[tc] = t + pr.upper() if pr else p
        self.ep = (f[0], (f[1]+tc[1])//2) if p[1] == "P" and abs(tc[1]-f[1]) == 2 else None
        for c, rights in (((4,0),"KQ"),((7,0),"K"),((0,0),"Q"),((4,7),"kq"),((7,7),"k"),((0,7),"q")):
            if f == c or tc == c: self.castle -= set(rights)
        self.turn = "b" if t == "w" else "w"
    def legal(self):
        res = []
        for m in self.pseudo():
            n = self.copy(); n.apply(m)
            kc = [c for c, p in n.b.items() if p == self.turn + "K"][0]
            if not n.attacked(kc, n.turn): res.append(m)
        return res
    def in_check(self):
        kc = [c for c, p in self.b.items() if p == self.turn + "K"][0]
        return self.attacked(kc, "b" if self.turn == "w" else "w")
    def san(self, m):
        f, tc, pr = m; p = self.b[f]; k = p[1]
        if k == "K" and abs(tc[0]-f[0]) == 2: s = "O-O" if tc[0] == 6 else "O-O-O"
        else:
            cap = tc in self.b or (k == "P" and tc == self.ep)
            if k == "P":
                s = (FILES[f[0]] + "x" if cap else "") + name(tc) + ("=" + pr.upper() if pr else "")
            else:
                others = [o for o in self.legal() if o[1] == tc and o[0] != f and self.b[o[0]] == p]
                dis = ""
                if others:
                    if all(o[0][0] != f[0] for o in others): dis = FILES[f[0]]
                    elif all(o[0][1] != f[1] for o in others): dis = str(f[1]+1)
                    else: dis = name(f)
                s = k + dis + ("x" if cap else "") + name(tc)
        n = self.copy(); n.apply(m)
        if n.in_check(): s += "#" if not n.legal() else "+"
        return s
    def push_uci(self, u):
        m = (sq(u[0:2]), sq(u[2:4]), u[4] if len(u) > 4 else None)
        if m not in self.legal(): raise ValueError("illegal " + u)
        s = self.san(m); self.apply(m); return s
    def push_san(self, s):
        s = s.rstrip("+#!?")
        for m in self.legal():
            if self.san(m).rstrip("+#") == s:
                u = name(m[0]) + name(m[1]) + (m[2] or ""); self.apply(m); return u
        raise ValueError("illegal SAN " + s)

def uci_to_san(ucis):
    b = Board(); out = []
    for i, u in enumerate(ucis.split()):
        s = b.push_uci(u)
        out.append((f"{i//2+1}." if i % 2 == 0 else "") + s)
    return " ".join(out)

def san_to_uci(sans):
    b = Board(); out = []
    for t in sans.split():
        t = t.split(".")[-1]
        if not t: continue
        out.append(b.push_san(t))
    return " ".join(out)
