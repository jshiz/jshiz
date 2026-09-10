#!/usr/bin/env python3
"""Build original, editable SVG profile art and deterministic GIF frames."""
from pathlib import Path
from html import escape
import math

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
FRAMES = ROOT / '.frames'
DURATION = 12
FPS = 12
BG = '#080d16'
WHITE = '#f1f5ff'
MUTED = '#a4b2ca'
CYAN = '#5bf5e1'
PINK = '#fb65d4'
ORANGE = '#ffab68'


def text(x, y, value, size=24, color=WHITE, weight=400, mono=False, extra=''):
    font = 'DejaVu Sans Mono, monospace' if mono else 'DejaVu Sans, sans-serif'
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}" {extra}>{escape(value)}</text>')


def orbit(cx, cy, r, t):
    out = []
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r+26}" fill="url(#aura)"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r+10}" fill="none" stroke="#283048" stroke-dasharray="2 13"/>')
    for i, color in enumerate([CYAN, PINK, ORANGE]):
        a = math.radians(-32+i*60)
        def pos(theta):
            x, y = r*math.cos(theta), r*.35*math.sin(theta)
            return cx+x*math.cos(a)-y*math.sin(a), cy+x*math.sin(a)+y*math.cos(a)
        points = [pos(j*2*math.pi/120) for j in range(121)]
        path = 'M '+' L '.join(f'{x:.2f},{y:.2f}' for x,y in points)+' Z'
        out.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-opacity=".24" stroke-width="1.4"/>')
        offset = -(t or 0)*76+i*95
        out.append(f'<path d="{path}" pathLength="912" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="65 847" stroke-dashoffset="{offset:.2f}">')
        if t is None:
            out.append(f'<animate attributeName="stroke-dashoffset" from="{i*95}" to="{i*95-912}" dur="12s" repeatCount="indefinite"/>')
        out.append('</path>')
        px,py=pos(((t or 0)/DURATION*2*math.pi)+i*2*math.pi/3)
        if t is None:
            out.append(f'<g class="moving"><circle r="7" fill="{color}" opacity=".2"><animateMotion path="{path}" dur="12s" begin="-{i*4}s" repeatCount="indefinite"/></circle>')
            out.append(f'<circle r="3.5" fill="{color}"><animateMotion path="{path}" dur="12s" begin="-{i*4}s" repeatCount="indefinite"/></circle></g>')
        else:
            out.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="8" fill="{color}" opacity=".14"/><circle cx="{px:.2f}" cy="{py:.2f}" r="3.5" fill="{color}"/>')
    cr=r*.46
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{cr}" fill="#0d1321" stroke="#455172" stroke-width="1.5"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{cr-7}" fill="url(#core)" stroke="#222e45"/>')
    out.append(text(cx,cy+12,'W7',r*.38,WHITE,700,extra='text-anchor="middle" font-style="italic"'))
    out.append(text(cx,cy+35,'THE LAB',max(11,r*.081),ORANGE,500,True,'text-anchor="middle" letter-spacing="2"'))
    return ''.join(out)


def typing(x,y,mobile,t):
    phrases=['websites that work.','AI that gets things done.','ideas into real things.']
    fs=24 if mobile else 23
    cw=fs*.603
    out=[text(x,y,'>',fs,ORANGE,700,True)]
    x+=31
    if t is not None:
        index=int(t//4)%3
        phase=t%4
        phrase=phrases[index]
        count=(min(len(phrase),int(phase/2*len(phrase))) if phase<3.2
               else max(0,int((4-phase)/.8*len(phrase))))
        out.append(text(x,y,phrase[:count],fs,CYAN,400,True))
        if int(t*2)%2==0:
            out.append(f'<rect x="{x+count*cw:.2f}" y="{y-fs+3}" width="11" height="{fs}" fill="{CYAN}" opacity=".85"/>')
    else:
        for i,phrase in enumerate(phrases):
            start=i/3
            end=(i+1)/3
            knots=sorted(set([0,start,start+2/12,start+3.2/12,end,1]))
            vals=[]
            for k in knots:
                phase=(k-start)*12
                v=0 if k<start or k>end else (min(1,phase/2) if phase<=3.2 else max(0,(4-phase)/.8))
                vals.append(round(v*len(phrase)*cw,2))
            keytimes=';'.join(f'{k:.6f}' for k in knots)
            widths=';'.join(str(v) for v in vals)
            out.append(f'<defs><clipPath id="type{i}"><rect x="{x}" y="{y-fs}" width="0" height="{fs+9}"><animate attributeName="width" values="{widths}" keyTimes="{keytimes}" dur="12s" repeatCount="indefinite"/></rect></clipPath></defs>')
            out.append(f'<g clip-path="url(#type{i})">{text(x,y,phrase,fs,CYAN,400,True)}</g>')
        cursor_times=[0];cursor_values=[x]
        for i,phrase in enumerate(phrases):
            start=i/3
            cursor_times.extend([start+2/12,start+3.2/12,(i+1)/3])
            cursor_values.extend([x+len(phrase)*cw,x+len(phrase)*cw,x])
        times=';'.join(f'{k:.6f}' for k in cursor_times)
        values=';'.join(f'{v:.2f}' for v in cursor_values)
        out.append(f'<rect x="{x}" y="{y-fs+3}" width="10" height="{fs}" fill="{CYAN}" opacity=".75"><animate attributeName="x" values="{values}" keyTimes="{times}" dur="12s" repeatCount="indefinite"/><animate attributeName="opacity" values=".75;0;.75" dur="1s" repeatCount="indefinite"/></rect>')
    return ''.join(out)


def header(mobile=False,t=None):
    w,h=(640,690) if mobile else (1200,500)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
        '<title id="title">jShiz at Waldo7Labs</title><desc id="desc">I make ideas work. Websites, AI agents, and automations. Orbiting light trails around W7 and a looping build prompt.</desc>',
        '<defs><radialGradient id="aura"><stop stop-color="#6b3275" stop-opacity=".36"/><stop offset="1" stop-color="#080d16" stop-opacity="0"/></radialGradient><radialGradient id="core" cx="30%" cy="20%"><stop stop-color="#253349"/><stop offset="1" stop-color="#0d1421"/></radialGradient><linearGradient id="edge"><stop stop-color="#5bf5e1"/><stop offset=".55" stop-color="#fb65d4"/><stop offset="1" stop-color="#ffab68"/></linearGradient><clipPath id="bounds"><rect width="100%" height="100%" rx="18"/></clipPath></defs>',
        '<style>@media(prefers-reduced-motion:reduce){.moving{display:none}}</style>',
        f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="18" fill="{BG}" stroke="#29334a" stroke-width="1.5"/>',
        '<g clip-path="url(#bounds)">']
    gx=270 if mobile else 695
    for x in range(gx,w,40):
        out.append(f'<path d="M{x},0 V{h-83}" stroke="#1b2536" stroke-width="1" opacity=".6"/>')
    for y in range(23,h-83,40):
        out.append(f'<path d="M{gx},{y} H{w}" stroke="#1b2536" stroke-width="1" opacity=".6"/>')
    out.append(f'<path d="M32,1 H{w-32}" stroke="url(#edge)" stroke-width="3"/>')
    if mobile:
        out.append(orbit(481,170,113,t))
        out += [text(38,58,'WALDO7LABS',23,CYAN,500,True,'letter-spacing="2"'),
                text(37,210,'jShiz',104,WHITE,700),
                text(40,292,'I MAKE',43,WHITE,700),
                text(40,348,'IDEAS WORK.',43,WHITE,700),
                text(40,405,'Websites. AI agents.',27,MUTED),
                text(40,444,'Automations.',27,MUTED)]
        chips=[(40,483,144,'UI/UX'),(195,483,214,'DEVELOPMENT'),(420,483,179,'WEB3')]
        for x,y,cw,lab in chips:
            out.append(f'<rect x="{x}" y="{y}" width="{cw}" height="39" rx="6" fill="#111a28" stroke="#2c3950"/>')
            out.append(text(x+cw/2,y+27,lab,19,MUTED,500,True,'text-anchor="middle"'))
        out.append(text(40,569,'KEEP CLICKING.',23,PINK,500,True,'letter-spacing="1"'))
        out.append(f'<rect x="22" y="599" width="596" height="69" rx="9" fill="#101927" stroke="#2a3953"/>')
        out.append(typing(42,642,True,t))
    else:
        out.append(orbit(941,229,162,t))
        out += [text(44,55,'WALDO7LABS',19,CYAN,500,True,'letter-spacing="3"'),
                text(1126,55,'01 / THE LAB',15,MUTED,400,True,'text-anchor="end"'),
                text(39,214,'jShiz',126,WHITE,700),
                text(46,279,'I MAKE IDEAS WORK.',39,WHITE,700),
                text(47,322,'Websites. AI agents. Automations.',24,MUTED)]
        chips=[(47,351,97,'UI/UX'),(155,351,198,'DEVELOPMENT'),(364,351,100,'WEB3')]
        for x,y,cw,lab in chips:
            out.append(f'<rect x="{x}" y="{y}" width="{cw}" height="32" rx="5" fill="#111a28" stroke="#2c3950"/>')
            out.append(text(x+cw/2,y+22,lab,15,MUTED,500,True,'text-anchor="middle"'))
        out.append(text(940,406,'KEEP CLICKING.',16,PINK,500,True,'text-anchor="middle" letter-spacing="2"'))
        out.append(f'<rect x="24" y="427" width="1152" height="49" rx="8" fill="#101927" stroke="#2a3953"/>')
        out.append(typing(45,460,False,t))
        out.append(text(1148,458,'WALDO7LABS.COM',17,MUTED,400,True,'text-anchor="end"'))
    out.append('</g></svg>')
    return ''.join(out)


def card(kind):
    w,h=600,255
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{"Waldo7Labs" if kind=="waldo" else "Atlantic Flagpole"}</title>',
         '<defs><linearGradient id="c" x2="1" y2="1"><stop stop-color="#162238"/><stop offset="1" stop-color="#080d16"/></linearGradient></defs>',
         '<rect width="600" height="255" rx="12" fill="url(#c)"/>']
    if kind=='waldo':
        out.append(text(34,57,'W7',45,ORANGE,700,extra='font-style="italic"'))
        out.append(text(34,165,'WALDO7LABS',40,WHITE,700))
        out.append(text(36,209,'DESIGN / CODE / AUTOMATE',18,CYAN,400,True))
        for i in range(4):
            x=350+i*28;y=44+i*10
            out.append(f'<rect x="{x}" y="{y}" width="117" height="{94-i*7}" rx="8" fill="#112031" stroke="{[CYAN,PINK,ORANGE,CYAN][i]}" stroke-opacity=".5"/>')
            out.append(f'<path d="M{x+12},{y+19} H{x+65} M{x+12},{y+32} H{x+94}" stroke="#647d9a"/>')
    else:
        out.append(text(34,52,'ATLANTIC',23,'#e3b876',500,True,'letter-spacing="3"'))
        out.append(text(32,165,'FLAGPOLE',45,WHITE,700))
        out.append(text(35,209,'COMMERCE / BRAND / EXPERIENCE',17,MUTED,400,True))
        out.append('<path d="M456,32 V146" stroke="#dbe5f0" stroke-width="3"/><circle cx="456" cy="29" r="4" fill="#e3b876"/>')
        # An abstract red, white, and blue flag, not a product photograph.
        out.append('<path d="M459,38 C485,23 512,52 540,38 V96 C512,109 485,80 459,96Z" fill="#f4f4ee"/>')
        for y in [38,56,74,91]:
            out.append(f'<path d="M459,{y} C485,{y-15} 512,{y+14} 540,{y}" fill="none" stroke="#d66069" stroke-width="5"/>')
        out.append('<path d="M459,38 C469,32 477,33 489,37 V67 C477,63 469,63 459,69Z" fill="#3e5b8b"/>')
    out.append('</svg>')
    return ''.join(out)


def main():
    ASSETS.mkdir(exist_ok=True)
    FRAMES.mkdir(exist_ok=True)
    for mobile,name in [(False,'header'),(True,'header-mobile')]:
        (ASSETS/f'{name}.svg').write_text(header(mobile),encoding='utf-8')
        (FRAMES/f'{name}-still.svg').write_text(header(mobile,2.5),encoding='utf-8')
        dest=FRAMES/name
        dest.mkdir(exist_ok=True)
        for frame in range(DURATION*FPS):
            (dest/f'{frame:04}.svg').write_text(header(mobile,frame/FPS),encoding='utf-8')
    (ASSETS/'waldo7labs.svg').write_text(card('waldo'),encoding='utf-8')
    (ASSETS/'atlantic.svg').write_text(card('atlantic'),encoding='utf-8')
    print(f'Created vector assets and {DURATION*FPS} frames per layout.')


if __name__=='__main__':main()
