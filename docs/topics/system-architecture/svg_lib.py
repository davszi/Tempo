"""Small SVG helpers for the How the app is built drawings (used by page_figures.py)."""
import math
from html import escape

def esc(s):
    return escape(s, quote=False)

def tw(s, size, mono=False):
    return len(s) * size * (0.6 if mono else 0.56)

class Svg:
    def __init__(self, w, h, label, cls="sa-svg"):
        self.w, self.h, self.label, self.cls = w, h, label, cls
        self.parts = []
        self.warn = []

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=17, cls="sa-t", anchor="start", weight=None, maxw=None):
        mono = "sa-m" in cls or "sa-cap" in cls
        w = tw(s, size, mono) * (1.12 if "sa-cap" in cls else 1)
        if maxw and w > maxw:
            self.warn.append(f"text too wide ({w:.0f}>{maxw}): {s}")
        a = "" if anchor == "start" else f' text-anchor="{anchor}"'
        wt = f' font-weight="{weight}"' if weight else ""
        self.add(f'<text class="{cls}" x="{x:g}" y="{y:g}" font-size="{size}"{a}{wt}>{esc(s)}</text>')
        return w

    def rect(self, x, y, w, h, cls="sa-node", rx=8, extra=""):
        self.add(f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}"{extra}/>')

    def line(self, pts, cls="sa-a", head=True, hs=9, dash=False):
        d = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
        da = ' stroke-dasharray="6 5"' if dash else ""
        if head:
            (x1, y1), (x2, y2) = pts[-2], pts[-1]
            ang = math.atan2(y2 - y1, x2 - x1)
            # shorten line so it ends at arrow base
            bx, by = x2 - hs * math.cos(ang), y2 - hs * math.sin(ang)
            pts2 = pts[:-1] + [(bx, by)]
            d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts2)
            self.add(f'<path class="{cls}" d="{d}"{da}/>')
            lx = x2 - hs * math.cos(ang) - hs * 0.55 * math.sin(ang)
            ly = y2 - hs * math.sin(ang) + hs * 0.55 * math.cos(ang)
            rx_ = x2 - hs * math.cos(ang) + hs * 0.55 * math.sin(ang)
            ry_ = y2 - hs * math.sin(ang) - hs * 0.55 * math.cos(ang)
            hc = cls.replace("sa-a", "sa-h")
            self.add(f'<path class="{hc}" d="M{x2:.1f} {y2:.1f}L{lx:.1f} {ly:.1f}L{rx_:.1f} {ry_:.1f}Z"/>')
        else:
            self.add(f'<path class="{cls}" d="{d}"{da}/>')

    def render(self, extra_cls=""):
        c = self.cls + (" " + extra_cls if extra_cls else "")
        body = "".join(self.parts)
        return (f'<svg class="{c}" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.label)}">'
                f'{body}</svg>')
