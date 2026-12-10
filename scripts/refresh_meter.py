#!/usr/bin/env python3
"""Read the GitHub contribution count and redraw the totalizer.

Standard library only. In GitHub Actions it uses the built in token to ask the
GraphQL API; with no token it reads the public contribution page instead.
If the read fails or looks wrong, nothing is written and the last good
picture stays.

  python scripts/refresh_meter.py            read GitHub, then redraw
  python scripts/refresh_meter.py --redraw   redraw from data/meter.json only
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'meter.json'
GLYPHS = json.loads((ROOT / 'data' / 'glyphs.json').read_text(encoding='utf8'))
USER = os.environ.get('PROFILE_USER', 'jshiz')
ORANGE = '#f44901'
WHITE = '#f3f1ec'
MONTHS = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()


def read_api(token):
    q = ('query($u:String!){user(login:$u){contributionsCollection{'
         'restrictedContributionsCount contributionCalendar{totalContributions}}}}')
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        data=json.dumps({'query': q, 'variables': {'u': USER}}).encode(),
        headers={'Authorization': 'Bearer ' + token, 'User-Agent': 'profile-meter'})
    with urllib.request.urlopen(req, timeout=30) as r:
        c = json.load(r)['data']['user']['contributionsCollection']
    return c['contributionCalendar']['totalContributions'], c['restrictedContributionsCount']


def read_page():
    req = urllib.request.Request(f'https://github.com/users/{USER}/contributions',
                                 headers={'User-Agent': 'profile-meter'})
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode('utf8', 'replace')
    m = re.search(r'([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year', html)
    if not m:
        raise ValueError('contribution total not found on the public page')
    return int(m.group(1).replace(',', '')), None


def read():
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    total = private = None
    if token:
        try:
            total, private = read_api(token)
        except Exception as e:  # fall back to the public page
            print('API read failed:', e, file=sys.stderr)
    if total is None:
        total, private = read_page()
    if not isinstance(total, int) or not 0 <= total < 1000000:
        raise ValueError(f'unexpected total: {total!r}')
    if private is not None and not 0 <= private <= total:
        private = None
    return {'user': USER, 'total': total, 'private': private,
            'read': dt.datetime.now(dt.timezone.utc).date().isoformat()}


# ---------------------------------------------------------------- drawing

def num(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def width(font, txt, size, track=0):
    f = GLYPHS[font]
    return sum(f['g'][c][0] for c in txt) * size / f['upm'] + track * (len(txt) - 1)


def text(font, txt, size, x, y, fill=WHITE, anchor='start', track=0, extra=''):
    f = GLYPHS[font]
    s = size / f['upm']
    w = width(font, txt, size, track)
    if anchor == 'middle':
        x -= w / 2
    elif anchor == 'end':
        x -= w
    out = [f'<g transform="translate({num(x)} {num(y)}) scale({s:.5f} {-s:.5f})" fill="{fill}" {extra}>']
    px = 0
    for c in txt:
        adv, d = f['g'][c]
        if d:
            out.append(f'<path transform="translate({num(px)} 0)" d="{d}"/>')
        px += adv + track / s
    out.append('</g>')
    return ''.join(out)


DEFS = f'''<defs>
<linearGradient id="door" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#202226"/><stop offset=".5" stop-color="#17181b"/><stop offset="1" stop-color="#0e0f11"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".32" stop-color="#fff" stop-opacity=".045"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset=".82" stop-color="#fff" stop-opacity=".03"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9ebee"/><stop offset=".45" stop-color="#8d9199"/><stop offset=".55" stop-color="#4d5057"/><stop offset="1" stop-color="#b9bcc2"/></linearGradient>
<linearGradient id="plate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#111214"/><stop offset="1" stop-color="#050506"/></linearGradient>
<linearGradient id="drum" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".85"/><stop offset=".3" stop-color="#000" stop-opacity="0"/><stop offset=".7" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></linearGradient>
<radialGradient id="gglow"><stop offset="0" stop-color="#4dff9a" stop-opacity=".7"/><stop offset="1" stop-color="#4dff9a" stop-opacity="0"/></radialGradient>
</defs>'''


def door(w, h):
    return (f'<rect width="{w}" height="{h}" rx="18" fill="#2b2d32"/>'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="17" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="2"/>'
            f'<rect x="7" y="7" width="{w - 14}" height="{h - 14}" rx="12" fill="url(#door)"/>'
            f'<rect x="7" y="7" width="{w - 14}" height="{h - 14}" rx="12" fill="url(#sheen)"/>'
            f'<rect x="7.5" y="7.5" width="{w - 15}" height="{h - 15}" rx="11.5" fill="none" stroke="#fff" stroke-opacity=".07"/>')


def screw(x, y, a, r=3.4):
    return (f'<g transform="translate({num(x)} {num(y)})"><circle r="{r}" fill="url(#chrome)"/>'
            f'<path d="M{-r * .7:.1f} 0H{r * .7:.1f}" stroke="#1b1c1f" stroke-width="1.1" transform="rotate({a})"/></g>')


def wheels(x, y, digits, ww, wh):
    """Odometer window. Each wheel rolls up to its digit once, then rests."""
    gap = 4
    total_w = len(digits) * ww + (len(digits) - 1) * gap
    size = wh * .78
    out = [f'<rect x="{num(x - 9)}" y="{num(y - 9)}" width="{num(total_w + 18)}" height="{num(wh + 18)}" rx="6" fill="url(#plate)" stroke="#44474d"/>',
           screw(x - 1, y - 1, 30, 2.4), screw(x + total_w + 1, y - 1, 110, 2.4),
           screw(x - 1, y + wh + 1, 75, 2.4), screw(x + total_w + 1, y + wh + 1, 160, 2.4)]
    css = []
    for i, ch in enumerate(digits):
        d = int(ch)
        wx = x + i * (ww + gap)
        last = i == len(digits) - 1
        bg, fg = (ORANGE, '#0b0b0c') if last else ('#0a0a0b', WHITE)
        roll = 3 + i  # how many digits pass before it lands
        strip = []
        for k in range(roll + 1):
            v = (d - roll + k) % 10
            strip.append(text('xb', str(v), size, wx + ww / 2, y + wh * .5 + size * .355 - (roll - k) * wh, fill=fg, anchor='middle'))
        out.append(f'<clipPath id="w{i}"><rect x="{num(wx)}" y="{y}" width="{ww}" height="{wh}" rx="3"/></clipPath>'
                   f'<g clip-path="url(#w{i})"><rect x="{num(wx)}" y="{y}" width="{ww}" height="{wh}" fill="{bg}"/>'
                   f'<g class="w w{i}">{"".join(strip)}</g>'
                   f'<rect x="{num(wx)}" y="{y}" width="{ww}" height="{wh}" fill="url(#drum)" opacity="{".3" if last else "1"}"/></g>')
        css.append(f'.w{i}{{animation:r{i} {1.1 + i * .28:.2f}s cubic-bezier(.2,.8,.25,1) .4s both}}'
                   f'@keyframes r{i}{{from{{transform:translateY({num(roll * wh)}px)}}to{{transform:translateY(0)}}}}')
    return ''.join(out), ''.join(css), total_w


def sticker(cx, cy, date, rot, k=1.0):
    w, h = 150 * k, 62 * k
    x, y = -w / 2, -h / 2
    return (f'<g transform="translate({num(cx)} {num(cy)}) rotate({rot})">'
            f'<rect x="{num(x + 1.5)}" y="{num(y + 2.5)}" width="{num(w)}" height="{num(h)}" rx="4" fill="#000" opacity=".5"/>'
            f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="4" fill="{WHITE}"/>'
            f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(19 * k)}" rx="4" fill="{ORANGE}"/>'
            f'<rect x="{num(x)}" y="{num(y + 12 * k)}" width="{num(w)}" height="{num(7 * k)}" fill="{ORANGE}"/>'
            + text('xb', 'LAST READ', 12.5 * k, 0, y + 14.2 * k, fill='#0b0b0c', anchor='middle', track=2.2 * k)
            + text('xb', date, 22 * k, 0, y + 41 * k, fill='#0b0b0c', anchor='middle', track=1.2 * k)
            + text('mono', 'BY GITHUB ACTIONS', 6.6 * k, 0, y + 54 * k, fill='#55585e', anchor='middle', track=1 * k)
            + '</g>')


def led(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="9" fill="url(#gglow)" class="r"/><circle cx="{x}" cy="{y}" r="3.6" fill="#0d3a20" stroke="#000"/>'
            f'<circle cx="{x}" cy="{y}" r="3.2" fill="#4dff9a" class="r"/>')


def draw(data, mobile=False):
    total = data['total']
    digits = f'{total:06d}'
    y, m, d = data['read'].split('-')
    date = f'{MONTHS[int(m) - 1]} {int(d)} {y}'
    private = data.get('private')
    note = f'{private:,} OF THEM IN PRIVATE CLIENT REPOS' if private else 'PUBLIC AND PRIVATE WORK, COUNTED BY GITHUB'
    alt = (f'Totalizer on a black panel reading {total:,} GitHub contributions in the last 12 months, '
           f'last read {date}.')
    if mobile:
        w, h = 390, 278
        body = door(w, h)
        body += text('xb', 'GITHUB CONTRIBUTIONS', 25, 24, 48, track=1.4)
        body += text('mono', 'TOTALIZER · LAST 12 MONTHS', 9, 25, 67, fill='#9a9da4', track=1.5)
        ww, wh = 44, 62
        wsvg, css, tw = wheels(33, 94, digits, ww, wh)
        body += wsvg
        body += text('mono', note, 8.2, 24, 186, fill='#9a9da4', track=.9)
        body += sticker(292, 234, date, 3, .92)
        body += led(364, 30)
        body += text('sb', 'THE CODE STAYS PRIVATE.', 10.5, 24, 226, fill=ORANGE, track=1.3)
        body += text('sb', 'THE SITES ARE PUBLIC.', 10.5, 24, 242, fill=ORANGE, track=1.3)
    else:
        w, h = 846, 176
        body = door(w, h)
        body += text('xb', 'GITHUB CONTRIBUTIONS', 30, 34, 62, track=1.6)
        body += text('mono', 'TOTALIZER · LAST 12 MONTHS', 9.5, 35, 84, fill='#9a9da4', track=1.7)
        body += text('mono', note, 9, 35, 128, fill='#9a9da4', track=1.2)
        body += text('sb', 'THE CODE STAYS PRIVATE. THE SITES ARE PUBLIC.', 11, 35, 147, fill=ORANGE, track=1.4)
        ww, wh = 46, 66
        wsvg, css, tw = wheels(352, 55, digits, ww, wh)
        body += wsvg
        body += sticker(742, 90, date, 3)
        body += led(814, 30)
    style = (css + '@keyframes run{0%,62%{opacity:1}72%,90%{opacity:.15}100%{opacity:1}}.r{animation:run 2.6s linear 2.6s infinite}'
             '@media (prefers-reduced-motion:reduce){.w,.r{animation:none}}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{alt}">'
            f'<title>{alt}</title>{DEFS}<style>{style}</style>{body}</svg>\n')


def main():
    if '--redraw' in sys.argv:
        data = json.loads(DATA.read_text(encoding='utf8'))
    else:
        data = read()
        if DATA.exists():
            old = json.loads(DATA.read_text(encoding='utf8'))
            if data['private'] is None and old.get('private') and old.get('total') == data['total']:
                data['private'] = old['private']
    desk, mob = draw(data), draw(data, True)  # draw both before writing anything
    DATA.write_text(json.dumps(data, indent=2) + '\n', encoding='utf8')
    (ROOT / 'assets' / 'meter.svg').write_text(desk, encoding='utf8')
    (ROOT / 'assets' / 'meter-mobile.svg').write_text(mob, encoding='utf8')
    print(f"{data['total']:,} contributions, read {data['read']}")


if __name__ == '__main__':
    main()
