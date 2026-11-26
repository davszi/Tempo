"""Writes docs/topics/fsrs-training/index.md from index.md.tmpl and the page's inline SVG figures.

Run from the repository root:
    python docs/topics/fsrs-training/build_page.py          # write index.md
    python docs/topics/fsrs-training/build_page.py --check  # exit 1 when index.md differs

Placeholders in the template:
    @@FACE:KEY|alt@@  a slide-face drawing: the wide variant and the narrow (stacked face) variant
    @@FIG:KEY|alt@@   a chapter figure: the wide variant in a keyboard-scrollable region
    @@KEY|alt@@       the drawing KEY as it is

Every drawing is either a formula (log-loss curves, schematic days curves), a constructed example
stated in the training record, or numbers copied from the record with their study named on the page.
Wide variants use font 21 in a 600-unit viewBox; narrow variants use font 25 so labels stay at
least 11 px on a stacked face about 276 px wide.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
import math
H='<svg class="ft-svg" viewBox="0 0 {w} {h}" role="img" aria-label="{{AL}}">'
def T(x,y,s,fs,cls='',anchor=None,extra=''):
    a=f' text-anchor="{anchor}"' if anchor else ''
    c=f' class="{cls}"' if cls else ''
    return f'<text x="{x:.0f}" y="{y:.0f}"{a} font-size="{fs}"{c}{extra}>{s}</text>'

def dots(narrow):
    """One dot per player: each row is a dotted line (round caps on a zero-length dash every 16 units)."""
    fs = 25 if narrow else 21
    d = []
    for x0, name in [(16, 'balanced'), (208, 'blitzer'), (400, 'diligent')]:
        d.append(T(x0 + 80, 34, name, fs, 'sub', 'middle'))
        for cls, rows in [('r-fit', range(7)), ('r-val', [7]), ('r-test', [8, 9])]:
            d.append(f'<path class="{cls}" d="' + ' '.join(f'M{x0 + 8},{56 + 16 * j}h144' for j in rows) + '"/>')
        d.append(f'<path class="r-hold" d="M{x0 + 8},280h144 M{x0 + 8},296h144"/>')
    d.append('<line x1="16" y1="228" x2="584" y2="228" class="grid"/>')
    d.append(T(16, 260, 'hold-out: new players, own seed' if narrow else 'hold-out: new players, generated with their own seed', fs, 'sub'))
    if narrow:
        leg = [(24, 344, 'fit', 'fit 210'), (300, 344, 'val', 'validation 30'), (24, 384, 'test', 'test 60'), (300, 384, 'hold', 'hold-out 60')]
        h = 400
    else:
        leg = [(24, 344, 'fit', 'fit 210'), (146, 344, 'val', 'validation 30'), (318, 344, 'test', 'test 60'), (442, 344, 'hold', 'hold-out 60')]
        h = 364
    for x, y, c, t in leg:
        d.append(f'<path class="r-{c}" d="M{x},{y}h0"/>' + T(x + 16, y + 8, t, fs))
    return H.format(w=600, h=h) + '\n' + '\n'.join(d) + '\n</svg>'

def loss(narrow):
    fs=25 if narrow else 21
    X=lambda p:80+490*p; Y=lambda c:330-c*(300/4.6)
    def path(f):
        pts=[]
        for k in range(1,100):
            p=k/100; c=f(p)
            if c>4.6: continue
            if pts and k not in (98,99) and k%3: continue
            pts.append(f'{X(p):.0f},{Y(c):.0f}')
        return 'M'+' L'.join(pts)
    l=[]
    for c in range(5):
        y=Y(c); l.append(f'<line x1="80" y1="{y:.0f}" x2="570" y2="{y:.0f}" class="grid"/>'+T(66,y+8,str(c),fs,'dim','end'))
    l.append('<line x1="80" y1="330" x2="570" y2="330" class="ax"/><line x1="80" y1="30" x2="80" y2="330" class="ax"/>')
    for p,t in [(0,'0'),(0.5,'0.5'),(0.9,'0.9'),(1,'1')]:
        l.append(T(X(p),360,t,fs,'dim','middle'))
    l.append(T(325,396,'predicted pass chance p',fs,'sub','middle'))
    l.append(T(0,0,'nats per review',fs,'sub','middle',' transform="translate(26 180) rotate(-90)"'))
    l.append(f'<path d="{path(lambda p:-math.log(p))}" class="c-pass"/><path d="{path(lambda p:-math.log(1-p))}" class="c-fail"/>')
    l.append(T(102,58,'if it passed: −ln p',fs,'t-acc b'))
    l.append(T(548,100 if narrow else 58,'if it failed: −ln(1 − p)',fs,'t-alert b','end'))
    yf=Y(math.log(10)); yp=Y(-math.log(0.9))
    l.append(f'<line x1="{X(0.9):.0f}" y1="330" x2="{X(0.9):.0f}" y2="{yf:.0f}" class="grid"/>')
    l.append(f'<circle cx="{X(0.9):.0f}" cy="{yp:.0f}" r="8" class="node-acc"/>'+T(X(0.9)-14,yp-14,'0.105',fs,'t-acc b','end'))
    l.append(f'<circle cx="{X(0.9):.0f}" cy="{yf:.0f}" r="8" fill="var(--alert)"/>'+T(X(0.9)-16,yf+8,'2.303',fs,'t-alert b','end'))
    return H.format(w=600,h=404)+'\n'+'\n'.join(l)+'\n</svg>'

def scale(narrow):
    fs=25 if narrow else 21
    sx=lambda v:44+(v-0.55)*(520/0.30)
    s=[T(20,34,'test log-loss, nats per review',fs,'sub'),T(20,66,'← lower is better',fs,'dim')]
    s.append('<line x1="40" y1="190" x2="575" y2="190" class="ax"/>')
    for v in [0.55,0.60,0.65,0.70,0.75,0.80,0.85]:
        s.append(f'<line x1="{sx(v):.0f}" y1="182" x2="{sx(v):.0f}" y2="198" class="tick"/>')
    for v,name,ref,up in [(0.6084,'trained',False,True),(0.6661,'constant',True,True),(0.8307,'defaults',False,True),(0.5735,'perfect',True,False)]:
        x=sx(v); ny,vy=(126,154) if up else (238,266)
        if name=='trained': x_l=x-8
        elif name=='constant': x_l=x+14
        else: x_l=x
        if name=='perfect': x_l=max(x,52)
        s.append(f'<circle cx="{x:.0f}" cy="190" r="9" class="{"node-acc" if ref else "node"}"/>')
        s.append(T(x_l,ny,name,fs,'b'+(' t-acc' if ref else ''),'middle')+T(x_l,vy,f'{v:.4f}',fs,'mono sub','middle'))
    s.append(f'<line x1="{sx(0.5735):.0f}" y1="304" x2="{sx(0.8307):.0f}" y2="304" class="gap-all"/><line x1="{sx(0.6084):.0f}" y1="304" x2="{sx(0.8307):.0f}" y2="304" class="gap-done"/>')
    s.append(T(320,344,'training closes 86% of the gap',fs,'','middle'))
    return H.format(w=600,h=354)+'\n'+'\n'.join(s)+'\n</svg>'

def bands(narrow):
    fs=25 if narrow else 21
    z=575; k=(z-235)/47.0
    b=[T(20,32,'← earlier than the true time',fs,'dim'),T(z,32,'0 d',fs,'dim','middle')]
    rows=[(102,'all sessions','26,763 sessions',-0.14,'−0.14 d'),(180,'under 7 days','21,185',-0.10,'−0.10 d'),(258,'7–30 days','2,975',-5.2,'−5.2 d'),(336,'30 days or more','2,603',-47.0,'−47.0 d')]
    for y,name,n,v,t in rows:
        w=max(-v*k,3); big=v<-40
        b.append(T(20,y-6,name,fs,'b')+T(20,y+22,n,fs,'dim'))
        b.append(f'<rect x="{z-w:.1f}" y="{y-15}" width="{w:.1f}" height="30" rx="3" class="{"bar-acc" if big else "bar"}"/>')
        if big: b.append(T(z-w+12,y+8,t,fs,'b','start',' style="fill:#0d1117"'))
        else: b.append(T(z-w-10,y+8,t,fs,'b'+(' t-acc' if y==102 else ''),'end'))
    b.append(f'<line x1="{z}" y1="44" x2="{z}" y2="362" stroke="var(--sub)" stroke-width="2"/>')
    return H.format(w=600,h=372)+'\n'+'\n'.join(b)+'\n</svg>'

def clock(narrow):
    fs=25 if narrow else 21
    cx=lambda day:60+160*(day-3)
    c=[]
    for dd in [3,4,5,6]:
        c.append(T(cx(dd),30,f'day {dd}',fs,'dim','middle')+f'<line x1="{cx(dd):.0f}" y1="42" x2="{cx(dd):.0f}" y2="334" class="midnight"/>')
    for t in [3.7,5.2]:
        c.append(f'<circle cx="{cx(t):.0f}" cy="68" r="9" class="node-acc"/>'+T(cx(t),104,str(t),fs,'mono sub','middle'))
    for y,label,x1,x2,cls,val in [(144,'exact elapsed time',3.7,5.2,'span-exact','1.5 d'),(222,'app: whole days',3.7,4.7,'span-app','1 d'),(300,'calendar dates (A1)',3,5,'span-cal','2 d')]:
        c.append(T(20,y,label,fs,'sub'))
        c.append(f'<rect x="{cx(x1):.0f}" y="{y+10}" width="{cx(x2)-cx(x1):.0f}" height="24" rx="4" class="{cls}"/>'+T(cx(x2)+10,y+30,val,fs,'b'))
    return H.format(w=600,h=344)+'\n'+'\n'.join(c)+'\n</svg>'

def construct():
    fs=21; F=19/81
    R=lambda t,S:(1+F*t/S)**-0.5
    dx=lambda t:70+t*17; dy=lambda r:300-(r-0.75)*1080
    cp=lambda S:'M'+' L'.join(f'{dx(t):.0f},{dy(R(t,S)):.0f}' for t in [i*0.5 for i in range(0,61)])
    g=['<line x1="70" y1="300" x2="590" y2="300" class="ax"/><line x1="70" y1="20" x2="70" y2="300" class="ax"/>']
    g.append(f'<line x1="70" y1="{dy(0.9):.0f}" x2="590" y2="{dy(0.9):.0f}" class="grid"/>'+T(60,dy(0.9)+7,'0.9',fs,'dim','end')+T(60,dy(1)+7,'1',fs,'dim','end'))
    g.append(f'<path d="{cp(20)}" class="curve-true"/><path d="{cp(12)}" class="curve-pred"/>')
    for t,lab in [(12,'fitted'),(20,'true')]:
        g.append(f'<line x1="{dx(t):.0f}" y1="62" x2="{dx(t):.0f}" y2="300" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="3 3"/><circle cx="{dx(t):.0f}" cy="{dy(0.9):.0f}" r="7" class="{"node-acc" if t==12 else "node"}"/>'+T(dx(t),326,lab,fs,('t-acc' if t==12 else 'sub')+' b','middle'))
    g.append(f'<line x1="{dx(20)-4:.0f}" y1="62" x2="{dx(12)+10:.0f}" y2="62" class="err"/><path d="M{dx(12):.0f},62 l14,-8 l0,16 z" fill="var(--alert)"/>')
    g.append(T((dx(12)+dx(20))/2,46,'error &lt; 0: early',fs,'t-alert b','middle'))
    g.append(T(330,362,'days since the session',fs,'sub','middle'))
    g.append(T(585,128,'hidden truth',fs,'sub','end')+T(585,286,'fitted model',fs,'t-acc','end'))
    return H.format(w=600,h=372)+'\n'+'\n'.join(g)+'\n</svg>'

S=[('Learning','guided','set from grade','from grade',None,'first row','first row'),('Learning','guided','short-term','short-term',None,'not a test','not a test'),('Review','passed','recall update','recall','scored',None,None),('Review','failed','forget update','forget','scored',None,None),('Relearning','passed','short-term','short-term',None,'under 1 day','&lt; 1 day'),('Relearning','passed','recall update','recall','scored',None,None)]
def timeline():
    gaps=['same day','+1 d','+3 d','same day','+1 d']
    xs=[175+150*i for i in range(6)]
    w=['<line x1="130" y1="175" x2="975" y2="175" class="lane"/>']
    w.append(T(10,54,'session',17,'dim')+T(10,181,'state',17,'dim')+T(10,276,'loss',17,'dim'))
    w.append('<line x1="130" y1="92" x2="975" y2="92" class="ax"/>')
    for i,(typ,out_,st,_,sc,why,_w) in enumerate(S):
        x=xs[i]
        w.append(T(x,42,typ,18,'b','middle')+T(x,66,out_,17,'t-alert' if out_=='failed' else 'sub','middle'))
        w.append(f'<line x1="{x}" y1="84" x2="{x}" y2="100" class="tick"/><circle cx="{x}" cy="175" r="10" class="node"/>'+T(x,212,st,17,'sub','middle'))
        if sc: w.append(f'<line x1="{x}" y1="224" x2="{x}" y2="256" class="arr" stroke-dasharray="4 4"/><circle cx="{x}" cy="270" r="11" class="node-acc"/>'+T(x,306,'scored',17,'t-acc b','middle'))
        else: w.append(f'<circle cx="{x}" cy="270" r="10" class="node-off"/>'+T(x,306,why,17,'dim','middle'))
    for i,gl in enumerate(gaps): w.append(T((xs[i]+xs[i+1])/2,124,gl,17,'mono dim','middle'))
    return H.format(w=1000,h=330)+'\n'+'\n'.join(w)+'\n</svg>'
def timeline_n():
    sub=['guided · first','guided · same day','passed · +1 d','failed · +3 d','passed · same day','passed · +1 d']
    n=[T(6,24,'SESSION',15,'dim')+T(146,24,'STATE',15,'dim')+T(252,24,'LOSS',15,'dim')]
    for i,(typ,out_,_,st,sc,_,why) in enumerate(S):
        y=68+76*i
        n.append(f'<line x1="6" y1="{y-32}" x2="336" y2="{y-32}" class="grid"/>')
        n.append(T(6,y,typ,17,'b')+T(6,y+22,sub[i],15,'t-alert' if out_=='failed' else 'sub'))
        n.append(f'<circle cx="152" cy="{y-5}" r="6" class="node"/>'+T(164,y,st,15,'sub'))
        if sc: n.append(f'<circle cx="260" cy="{y-5}" r="7" class="node-acc"/>'+T(272,y,'scored',15,'t-acc b'))
        else: n.append(T(252,y,why,15,'dim'))
    return H.format(w=340,h=500)+'\n'+'\n'.join(n)+'\n</svg>'


DRAWINGS = {
    'DOTS': dots(False), 'DOTS_N': dots(True),
    'LOSS': loss(False), 'LOSS_N': loss(True),
    'SCALE': scale(False), 'SCALE_N': scale(True),
    'BANDS': bands(False), 'BANDS_N': bands(True),
    'CLOCK': clock(False), 'CLOCK_N': clock(True),
    'CONSTRUCT': construct(), 'TIMELINE': timeline(), 'TIMELINE_N': timeline_n(),
}


def drawing(key, alt):
    return DRAWINGS[key].replace('{AL}', alt.replace('"', '&quot;'))


def render(template):
    def place(match):
        kind, key, alt = match.group(1), match.group(2), match.group(3)
        if kind == 'FACE:':
            return (f'<div class="ft-wide-only">{drawing(key, alt)}</div>\n'
                    f'<div class="ft-narrow-only">{drawing(key + "_N", alt)}</div>')
        if kind == 'FIG:':
            return (f'<div class="scroll" role="region" aria-label="Figure; scroll horizontally on narrow screens" '
                    f'tabindex="0" data-reader-horizontal style="overflow-x:auto">\n'
                    f'<div class="ft-fig">\n{drawing(key, alt)}\n</div>\n</div>')
        return drawing(key, alt)
    page = re.sub(r'@@(FACE:|FIG:)?([A-Z_]+)\|(.*?)@@', place, template)
    if '@@' in page:
        raise SystemExit('unresolved placeholder in index.md.tmpl')
    return page


def main(argv):
    page = render((HERE / 'index.md.tmpl').read_text(encoding='utf-8'))
    target = HERE / 'index.md'
    if '--check' in argv:
        if target.read_text(encoding='utf-8') != page:
            print(f'{target}: differs from build_page.py output; run it without --check')
            return 1
        print(f'{target}: up to date')
        return 0
    target.write_text(page, encoding='utf-8', newline='\n')
    print(f'wrote {target} ({len(page.encode())} bytes)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
