#!/usr/bin/env python3
"""Build the panel artwork for the profile README.

Dev tool, run by hand. Needs fontTools and Pillow, plus the fonts and source
pictures listed below (not kept in this repo). Text is outlined to paths, so
the SVGs carry no fonts, scripts or outside files.

  W7_FONTS  folder with BarlowCondensed-ExtraBold.ttf, BarlowCondensed-SemiBold.ttf,
            JetBrainsMono-Medium.ttf, SpaceMono-Bold.ttf, PermanentMarker-Regular.ttf
            (all Open Font License)
  W7_SRC    folder with shots/<site>.png (1280 wide screenshots), games/<name>.webp
            and mascots/boy-front.svg, mascots/girl-front.svg
  W7_OUT    folder for the card SVG sources that scripts/render_cards.cjs turns
            into WebP (default: build/)

Writes assets/panel.svg, assets/panel-mobile.svg and data/glyphs.json directly.
"""
import base64
import io
import json
import os
import random
import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('W7_FONTS', ROOT / 'fonts'))
SRC = Path(os.environ.get('W7_SRC', ROOT / 'src'))
OUT = Path(os.environ.get('W7_OUT', ROOT / 'build'))
ASSETS = ROOT / 'assets'

ORANGE = '#f44901'
WHITE = '#f3f1ec'
W7_W = 'M733-700L733-152L582 0L383-199L185 0L33 0L33-115L383-465L545-303L545-512L733-700ZM221-700L221-399L33-210L33-512L221-700Z'
W7_7 = 'M33-700L733-700L733-512L477-256L477 0L289 0L289-334L310-355L221-444L399-444L467-512L221-512L33-700Z'


def n(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')


class Font:
    def __init__(self, file):
        self.f = TTFont(FONTS / file)
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f['head'].unitsPerEm

    def adv(self, ch):
        g = self.cmap.get(ord(ch))
        return self.gs[g].width if g else self.upm * 0.3

    def width(self, txt, size, track=0):
        return sum(self.adv(c) for c in txt) * size / self.upm + track * (len(txt) - 1)

    def d(self, txt, size, x=0, y=0, track=0):
        sc = size / self.upm
        pen = SVGPathPen(self.gs, ntos=n)
        px = x
        for ch in txt:
            g = self.cmap.get(ord(ch))
            if g:
                self.gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, px, y)))
            px += self.adv(ch) * sc + track
        return pen.getCommands()

    def text(self, txt, size, x, y, fill=WHITE, anchor='start', track=0, fit=None, extra=''):
        if fit:
            w = self.width(txt, size, track)
            if w > fit:
                size *= fit / w
                track *= fit / w
        w = self.width(txt, size, track)
        if anchor == 'middle':
            x -= w / 2
        elif anchor == 'end':
            x -= w
        return f'<path d="{self.d(txt, size, x, y, track)}" fill="{fill}" {extra}/>'

    def glyphs(self, chars):
        """Raw outlines for the stdlib refresh script: y up, font units."""
        out = {}
        for ch in chars:
            g = self.cmap.get(ord(ch))
            pen = SVGPathPen(self.gs, ntos=lambda v: str(int(round(v))))
            if g:
                self.gs[g].draw(pen)
            out[ch] = [int(round(self.adv(ch))), pen.getCommands()]
        return {'upm': self.upm, 'g': out}


XB = Font('BarlowCondensed-ExtraBold.ttf')
SB = Font('BarlowCondensed-SemiBold.ttf')
MONO = Font('JetBrainsMono-Medium.ttf')
TAPE = Font('SpaceMono-Bold.ttf')
MARK = Font('PermanentMarker-Regular.ttf')

DEFS = f'''
<linearGradient id="door" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#202226"/><stop offset=".5" stop-color="#17181b"/><stop offset="1" stop-color="#0e0f11"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".32" stop-color="#fff" stop-opacity=".045"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset=".82" stop-color="#fff" stop-opacity=".03"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9ebee"/><stop offset=".45" stop-color="#8d9199"/><stop offset=".55" stop-color="#4d5057"/><stop offset="1" stop-color="#b9bcc2"/></linearGradient>
<linearGradient id="steel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4d54"/><stop offset="1" stop-color="#25272b"/></linearGradient>
<linearGradient id="grip" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b93600"/><stop offset=".3" stop-color="#ff6a26"/><stop offset=".7" stop-color="{ORANGE}"/><stop offset="1" stop-color="#9c2d00"/></linearGradient>
<radialGradient id="lensOff" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#7a2b08"/><stop offset="1" stop-color="#2a0d02"/></radialGradient>
<radialGradient id="lensOn" cx=".42" cy=".36" r=".75"><stop offset="0" stop-color="#fff3e2"/><stop offset=".3" stop-color="#ffab66"/><stop offset=".75" stop-color="{ORANGE}"/><stop offset="1" stop-color="#b93600"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ff6a1a" stop-opacity=".6"/><stop offset=".45" stop-color="{ORANGE}" stop-opacity=".22"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>
<radialGradient id="gglow"><stop offset="0" stop-color="#4dff9a" stop-opacity=".7"/><stop offset="1" stop-color="#4dff9a" stop-opacity="0"/></radialGradient>
<linearGradient id="plate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#111214"/><stop offset="1" stop-color="#050506"/></linearGradient>
'''

STYLE = '''
@keyframes throw{0%{transform:rotate(-80deg)}70%{transform:rotate(5deg)}100%{transform:rotate(0)}}
@keyframes on{0%{opacity:0}35%{opacity:1}50%{opacity:.35}100%{opacity:1}}
@keyframes live{from{opacity:.2}to{opacity:1}}
@keyframes breathe{0%,100%{opacity:1}50%{opacity:.78}}
@keyframes run{0%,62%{opacity:1}72%,90%{opacity:.15}100%{opacity:1}}
.h{animation:throw .55s cubic-bezier(.3,.7,.3,1) .7s both}
.e{animation:live .5s ease-out 1.15s both}
.l{animation:on .5s ease-out both}
.g{animation:on .5s ease-out both,breathe 5s ease-in-out 4s infinite}
.d1{animation-delay:1.3s,4s}.d2{animation-delay:1.55s,4.6s}.d3{animation-delay:1.8s,5.2s}.d4{animation-delay:2.05s,5.8s}.d5{animation-delay:2.3s,6.4s}
.r{animation:run 2.6s linear 2.6s infinite}
@media (prefers-reduced-motion:reduce){.h,.e,.l,.g,.r{animation:none}}
'''

_rng = random.Random(7)


def screw(x, y, r=3.6):
    a = _rng.randint(0, 179)
    return (f'<g transform="translate({n(x)} {n(y)})"><circle r="{r}" fill="url(#chrome)"/><circle r="{r}" fill="none" stroke="#000" stroke-opacity=".55" stroke-width=".7"/>'
            f'<path d="M{-r * .7:.1f} 0H{r * .7:.1f}" stroke="#1b1c1f" stroke-width="1.1" transform="rotate({a})"/></g>')


def w7(x, y, h, fill=ORANGE, outline=True):
    s = h / 700
    st = f'stroke="#070403" stroke-width="{n(46)}" stroke-linejoin="round" paint-order="stroke"' if outline else ''
    return (f'<g transform="translate({n(x - 33 * s)} {n(y + h)}) scale({s:.4f})" fill="{fill}" {st}>'
            f'<path d="{W7_W}"/><path d="{W7_7}" transform="translate(770 0)"/></g>')


def door(w, h):
    return (f'<rect width="{w}" height="{h}" rx="18" fill="#2b2d32"/>'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="17" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="2"/>'
            f'<rect x="7" y="7" width="{w - 14}" height="{h - 14}" rx="12" fill="url(#door)"/>'
            f'<rect x="7" y="7" width="{w - 14}" height="{h - 14}" rx="12" fill="url(#sheen)"/>'
            f'<rect x="7.5" y="7.5" width="{w - 15}" height="{h - 15}" rx="11.5" fill="none" stroke="#fff" stroke-opacity=".07"/>'
            f'<rect x="8.5" y="8.5" width="{w - 17}" height="{h - 17}" rx="10.5" fill="none" stroke="#000" stroke-opacity=".6"/>')


def hinge(y, hh=46):
    return (f'<rect x="0" y="{y}" width="10" height="{hh}" rx="2" fill="url(#steel)"/>'
            f'<path d="M0 {y + hh / 3:.1f}h10M0 {y + 2 * hh / 3:.1f}h10" stroke="#111" stroke-width="1"/>')


def nameplate(x, y, w, h, size):
    return (f'<rect x="{x}" y="{y + 2}" width="{w}" height="{h}" rx="3" fill="#000" opacity=".5"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="url(#plate)" stroke="#44474d"/>'
            f'<rect x="{x + 3.5}" y="{y + 3.5}" width="{w - 7}" height="{h - 7}" rx="1.5" fill="none" stroke="#fff" stroke-opacity=".16"/>'
            + screw(x + 13, y + h / 2) + screw(x + w - 13, y + h / 2)
            + XB.text('JESSE CHESNUT', size, x + w / 2, y + h / 2 + size * .345, anchor='middle', track=size * .075, fit=w - 56))


def tape(x, y, rot, size=14):
    txt = 'AKA jShiz'
    tw = TAPE.width(txt, size, 1.2)
    w, h = tw + 22, size + 11
    return (f'<g transform="translate({x} {y}) rotate({rot})">'
            f'<rect x="1" y="2" width="{n(w)}" height="{n(h)}" rx="1.5" fill="#000" opacity=".45"/>'
            f'<rect width="{n(w)}" height="{n(h)}" rx="1.5" fill="{ORANGE}"/>'
            f'<rect width="{n(w)}" height="{n(h * .42)}" rx="1.5" fill="#fff" opacity=".14"/>'
            f'<path d="M0 {n(h - 1)}H{n(w)}" stroke="#000" stroke-opacity=".3"/>'
            + TAPE.text(txt, size, 11, h / 2 + size * .33, fill='#7a2400', track=1.2, extra='transform="translate(.8 1)"')
            + TAPE.text(txt, size, 11, h / 2 + size * .33, fill='#fff', track=1.2)
            + '</g>')


def lamp(cx, cy, r, label, i, tagw, ts=10):
    th = ts + 8
    ty = cy + r + 12
    return (f'<circle cx="{cx}" cy="{cy}" r="{n(r * 2.5)}" fill="url(#glow)" class="g d{i}"/>'
            f'<circle cx="{cx}" cy="{cy + 1.5}" r="{n(r + 4.5)}" fill="#000" opacity=".5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{n(r + 4)}" fill="url(#chrome)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{n(r + .6)}" fill="#0a0a0a"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#lensOff)"/>'
            f'<g class="l d{i}"><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#lensOn)"/>'
            f'<ellipse cx="{n(cx - r * .3)}" cy="{n(cy - r * .38)}" rx="{n(r * .34)}" ry="{n(r * .2)}" fill="#fff" opacity=".75" transform="rotate(-28 {n(cx - r * .3)} {n(cy - r * .38)})"/></g>'
            f'<rect x="{n(cx - tagw / 2)}" y="{n(ty)}" width="{tagw}" height="{th}" rx="2" fill="url(#plate)" stroke="#3c3f45"/>'
            + SB.text(label, ts, cx, ty + th / 2 + ts * .35, anchor='middle', track=ts * .12, fit=tagw - 10))


def main_switch(cx, cy, size):
    k = size / 150
    p = size / 2
    out = (f'<rect x="{n(cx - p)}" y="{n(cy - p + 3)}" width="{size}" height="{size}" rx="9" fill="#000" opacity=".5"/>'
           f'<rect x="{n(cx - p)}" y="{n(cy - p)}" width="{size}" height="{size}" rx="9" fill="url(#plate)" stroke="#44474d"/>'
           f'<rect x="{n(cx - p + 4)}" y="{n(cy - p + 4)}" width="{size - 8}" height="{size - 8}" rx="6" fill="none" stroke="{ORANGE}" stroke-opacity=".55" stroke-width="1.2"/>')
    for sx in (-1, 1):
        for sy in (-1, 1):
            out += screw(cx + sx * (p - 13 * k), cy + sy * (p - 13 * k), 3.4 * k)
    out += f'<circle cx="{cx}" cy="{n(cy + 6 * k)}" r="{n(44 * k)}" fill="#08080a" stroke="#2f3136" stroke-width="{n(1.5 * k)}"/>'
    # OFF and ON legends, with ticks
    out += SB.text('OFF', 13 * k, cx - 47 * k, cy - 42 * k, fill='#8d9199', anchor='middle', track=1.2 * k)
    out += XB.text('ON', 16 * k, cx + 46 * k, cy - 41 * k, fill=ORANGE, anchor='middle', track=1.4 * k, extra='class="e"')
    out += (f'<g transform="translate({cx} {n(cy + 6 * k)}) rotate(40)"><g class="h">'
            f'<circle r="{n(31 * k)}" fill="#1b1c1f" stroke="#000" stroke-width="{n(1.5 * k)}"/>'
            f'<circle r="{n(30 * k)}" fill="none" stroke="#fff" stroke-opacity=".12"/>'
            f'<rect x="{n(-12 * k)}" y="{n(-56 * k)}" width="{n(24 * k)}" height="{n(84 * k)}" rx="{n(9 * k)}" fill="#000" opacity=".5" transform="translate({n(2 * k)} {n(3 * k)})"/>'
            f'<rect x="{n(-12 * k)}" y="{n(-56 * k)}" width="{n(24 * k)}" height="{n(84 * k)}" rx="{n(9 * k)}" fill="url(#grip)" stroke="#5c1b00" stroke-width="{n(1.2 * k)}"/>'
            f'<path d="M{n(-6 * k)} {n(-44 * k)}H{n(6 * k)}M{n(-6 * k)} {n(-38 * k)}H{n(6 * k)}M{n(-6 * k)} {n(-32 * k)}H{n(6 * k)}" stroke="#5c1b00" stroke-width="{n(1.6 * k)}" stroke-linecap="round"/>'
            f'<circle r="{n(7 * k)}" fill="url(#chrome)"/><circle r="{n(2.4 * k)}" fill="#1b1c1f"/>'
            f'</g></g>')
    return out


def small_tag(cx, y, txt, size=11, w=None):
    tw = XB.width(txt, size, size * .16)
    w = w or tw + 20
    h = size + 9
    return (f'<rect x="{n(cx - w / 2)}" y="{y}" width="{n(w)}" height="{h}" rx="2" fill="{WHITE}" stroke="#000" stroke-opacity=".5"/>'
            + XB.text(txt, size, cx, y + h / 2 + size * .35, fill='#0b0b0c', anchor='middle', track=size * .16))


def caution(cx, cy, w, rot):
    k = w / 190
    h = 64 * k
    x, y = -w / 2, -h / 2
    band = 24 * k
    bolt = f'M{n(x + 16 * k)} {n(y + 4 * k)}l{n(-6 * k)} {n(9 * k)}h{n(4.5 * k)}l{n(-2.5 * k)} {n(7.5 * k)}l{n(8 * k)} {n(-10.5 * k)}h{n(-4.5 * k)}z'
    return (f'<g transform="translate({cx} {cy}) rotate({rot})">'
            f'<rect x="{n(x + 1.5)}" y="{n(y + 2.5)}" width="{n(w)}" height="{n(h)}" rx="{n(4 * k)}" fill="#000" opacity=".5"/>'
            f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(4 * k)}" fill="{WHITE}"/>'
            f'<path d="M{n(x)} {n(y + band)}V{n(y + 4 * k)}a{n(4 * k)} {n(4 * k)} 0 0 1 {n(4 * k)} {n(-4 * k)}H{n(x + w - 4 * k)}a{n(4 * k)} {n(4 * k)} 0 0 1 {n(4 * k)} {n(4 * k)}V{n(y + band)}z" fill="{ORANGE}"/>'
            f'<path d="{bolt}" fill="#0b0b0c"/>'
            + XB.text('CAUTION', 17 * k, x + 30 * k, y + 18.5 * k, fill='#0b0b0c', track=2.6 * k)
            + XB.text('LIVE SITES INSIDE', 23 * k, 0, y + band + 28 * k, fill='#0b0b0c', anchor='middle', track=1.1 * k, fit=w - 20 * k)
            + f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(4 * k)}" fill="none" stroke="#000" stroke-opacity=".35"/>'
            + '</g>')


def mascot(name):
    """Inner markup of a mascot sheet, without the white backdrop or live text."""
    src = (SRC / 'mascots' / f'{name}-front.svg').read_text(encoding='utf8')
    body = re.search(r'<svg[^>]*>(.*)</svg>', src, re.S).group(1)
    body = re.sub(r'<rect width="1024" height="1024"[^>]*/>', '', body)

    def w7_text(m):
        x, y = float(m.group(1)), float(m.group(2))
        hgt = 15
        wid = hgt * 1503 / 700
        return w7(x - wid / 2, y - hgt - 1, hgt, fill='#fff', outline=False)
    body = re.sub(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>W7</text>', w7_text, body)
    assert '<text' not in body
    body = re.sub(r'\s*\n\s*', '', body)
    body = body.replace(' stroke-linejoin="round" stroke-linecap="round"', '')
    if name == 'boy':  # his bubble gum, as in the original avatar
        body += ('<circle cx="512" cy="318" r="40" fill="#ff7ab8" stroke="#1d1418" stroke-width="7"/>'
                 '<ellipse cx="497" cy="302" rx="11" ry="7" fill="#fff" opacity=".8" transform="rotate(-30 497 302)"/>')
    return f'<g stroke-linejoin="round" stroke-linecap="round">{body}</g>'


def sticker(x, y, w, rot):
    """Die cut sticker with both mascots from the chest up."""
    h = w * .66
    k = (w / 2) / 400  # each bust shows 400 source units across
    cid = f'st{int(x)}'
    out = (f'<g transform="translate({x} {y}) rotate({rot})">'
           f'<clipPath id="{cid}"><rect x="4" y="4" width="{n(w - 8)}" height="{n(h - 8)}" rx="6"/></clipPath>'
           f'<rect x="1.5" y="3" width="{n(w)}" height="{n(h)}" rx="9" fill="#000" opacity=".5"/>'
           f'<rect width="{n(w)}" height="{n(h)}" rx="9" fill="{WHITE}"/>'
           f'<g clip-path="url(#{cid})"><rect width="{n(w)}" height="{n(h)}" fill="{ORANGE}"/>'
           f'<path d="M0 {n(h * .62)}L{n(w)} {n(h * .3)}V{n(h)}H0z" fill="#000" opacity=".16"/>'
           f'<g transform="translate({n(w * .0 - 312 * k + 4)} {n(-30 * k + 6)}) scale({k:.4f})">{mascot("girl")}</g>'
           f'<g transform="translate({n(w * .5 - 312 * k - 4)} {n(-30 * k + 6)}) scale({k:.4f})">{mascot("boy")}</g>'
           f'</g></g>')
    return out


def note(x, y, rot, size=17):
    return (f'<g transform="translate({x} {y}) rotate({rot})" opacity=".9">'
            + MARK.text('leave', size, 0, 0, fill='#ece9e2')
            + MARK.text('it ON', size, 4, size * 1.05, fill='#ece9e2')
            + f'<path d="M{n(size * 3.2)} {n(size * .8)}q{n(size * 1.1)} {n(size * .1)} {n(size * 1.7)} {n(-size * .9)}m{n(-size * .62)} {n(size * .05)}l{n(size * .66)} {n(-size * .1)}l{n(-size * .06)} {n(size * .66)}" fill="none" stroke="#ece9e2" stroke-width="{n(size * .13)}" stroke-linecap="round" stroke-linejoin="round"/>'
            + '</g>')


def run_led(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="9" fill="url(#gglow)" class="r"/><circle cx="{x}" cy="{y}" r="3.6" fill="#0d3a20" stroke="#000"/>'
            f'<circle cx="{x}" cy="{y}" r="3.2" fill="#4dff9a" class="r"/>'
            + MONO.text('RUN', 8.5, x - 10, y + 3, fill='#8d9199', anchor='end', track=1.2))


LAMPS = ['SITES', 'STORES', 'DASHBOARDS', 'PHONE HELPERS', 'GAMES']
LINES = [('I WIRED CONTROL PANELS', 0), ('FOR TEN YEARS.', 0), ('NOW I BUILD WEBSITES', 1), ('THE SAME WAY.', 1)]
ALT = ('Jesse Chesnut, Waldo7Labs, Iron Station NC. A black control panel door: '
       'I wired control panels for ten years. Now I build websites the same way.')


def wrap(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">'
            f'<title>{title}</title><defs>{DEFS}</defs><style>{STYLE}</style>{body}</svg>')


def headline(x, y, size, gap, fit):
    out = ''
    widest = max(XB.width(t, size, size * .012) for t, _ in LINES)
    if widest > fit:
        size *= fit / widest
    for i, (t, hot) in enumerate(LINES):
        yy = y + i * size * .98 + (gap if i >= 2 else 0)
        if hot:
            out += XB.text(t, size, x, yy, fill='#7a2400', track=size * .012)
            out += XB.text(t, size, x, yy, fill=ORANGE, track=size * .012, extra='class="e"')
        else:
            out += XB.text(t, size, x, yy, fill=WHITE, track=size * .012)
    return out


def header():
    w, h = 846, 440
    b = door(w, h) + hinge(74) + hinge(320)
    b += w7(34, 28, 42)
    b += nameplate(140, 25, 300, 48, 31)
    b += tape(456, 38, -4)
    b += MONO.text('WALDO7LABS · WEB STUDIO · IRON STATION, NC · EST. 2026', 10.5, 36, 101, fill='#9a9da4', track=1.9)
    b += headline(35, 164, 50, 9, 520)
    for i, lab in enumerate(LAMPS):
        b += lamp(80 + i * 104, 362, 13, lab, i + 1, 90)
    b += run_led(814, 30)
    b += small_tag(704, 44, 'MAIN', 12)
    b += main_switch(704, 144, 144)
    b += note(548, 150, -7)
    b += caution(704, 266, 200, -2.5)
    b += sticker(662, 316, 138, 4)
    return wrap(w, h, b, ALT)


def header_mobile():
    w, h = 390, 600
    b = door(w, h) + hinge(60, 40) + hinge(500, 40)
    b += w7(22, 24, 34)
    b += nameplate(106, 20, 262, 42, 27)
    b += MONO.text('WALDO7LABS · IRON STATION, NC · EST. 2026', 9.2, 23, 88, fill='#9a9da4', track=1)
    b += headline(22, 138, 44, 8, 346)
    b += main_switch(96, 376, 132)
    b += small_tag(96, 286, 'MAIN', 11)
    b += tape(196, 292, -4, 13)
    b += caution(272, 358, 186, -2.5)
    b += sticker(210, 404, 132, 5)
    b += run_led(364, 82)
    for i, lab in enumerate(LAMPS):
        b += lamp(45 + i * 75, 528, 11, lab, i + 1, 70, 8.6)
    return wrap(w, h, b, ALT)


# ---------------------------------------------------------------- circuit cards

SITES = [
    ('MAIN', 'WALDO7LABS', 'WEB STUDIO', 'w7', 44),
    ('01', 'NEEDLESS TOYS', 'TOY STORE', 'needless', 0),
    ('02', 'SMITH MINE', 'DIRT AND GRAVEL', 'smith', 0),
    ('03', 'CREO CLASSICAL ACADEMY', 'SCHOOL', 'creo', 0),
    ('04', 'WICKED KREATIONS', 'CUSTOM CAR SHOP', 'wicked', 0),
    ('05', 'BBQ KING', 'RESTAURANT', 'bbq', 0),
    ('06', 'MARQUEE MOMENTS', 'EVENT RENTALS', 'marquee', 0),
    ('07', 'KOLLECTNOIR', 'DIORAMA SHOP', 'kollect', 0),
    ('08', 'FREEDOM LOCKSMITH', 'LOCKSMITH', 'freedom', 0),
    ('09', 'ATLANTIC FLAGPOLE', 'FLAGPOLE STORE', 'afp', 0),
]


def data_uri(im, quality=88):
    buf = io.BytesIO()
    im.convert('RGB').save(buf, 'JPEG', quality=quality)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def shot(name, top, w, h):
    im = Image.open(SRC / 'shots' / f'{name}.png').convert('RGB')
    ch = round(im.width * h / w)
    im = im.crop((0, top, im.width, top + ch)).resize((w * 2, h * 2), Image.LANCZOS)
    return data_uri(im)


def breaker(x, y):
    """A small breaker, handle up in the ON position."""
    return (f'<rect x="{x}" y="{y}" width="30" height="38" rx="3" fill="#060607" stroke="#3c3f45"/>'
            f'<rect x="{x + 7}" y="{y + 5}" width="16" height="28" rx="2" fill="#000" stroke="#26282c"/>'
            f'<rect x="{x + 8.5}" y="{y + 6.5}" width="13" height="15" rx="2" fill="url(#grip)" stroke="#5c1b00" stroke-width=".8"/>'
            f'<path d="M{x + 11.5} {y + 11}h7M{x + 11.5} {y + 14}h7M{x + 11.5} {y + 17}h7" stroke="#5c1b00" stroke-width="1"/>'
            + SB.text('ON', 7.5, x + 15, y + 31, fill='#8d9199', anchor='middle', track=.8))


def card(num, name, kind, file, top):
    w, h = 410, 318
    iw, ih = 390, 244
    b = (f'<rect width="{w}" height="{h}" rx="12" fill="#2b2d32"/>'
         f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="9.5" fill="url(#door)"/>'
         f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="9.5" fill="url(#sheen)"/>'
         f'<clipPath id="c"><rect x="10" y="10" width="{iw}" height="{ih}" rx="5"/></clipPath>'
         f'<image href="{shot(file, top, iw, ih)}" x="10" y="10" width="{iw}" height="{ih}" clip-path="url(#c)" preserveAspectRatio="none"/>'
         f'<rect x="10" y="10" width="{iw}" height="{ih}" rx="5" fill="none" stroke="#000" stroke-width="1.5"/>'
         f'<rect x="9" y="9" width="{iw + 2}" height="{ih + 2}" rx="6" fill="none" stroke="#fff" stroke-opacity=".1"/>')
    b += breaker(14, 266)
    main = num == 'MAIN'
    b += MONO.text(num if main else 'CKT ' + num, 9.5, 54, 280, fill=ORANGE if main else '#9a9da4', track=1.3)
    b += XB.text(name, 23, 53.5, 302, fill=WHITE, track=.7, fit=230)
    kw = SB.width(kind, 11, 1.5) + 18
    b += (f'<rect x="{n(w - 14 - kw)}" y="275" width="{n(kw)}" height="21" rx="2" fill="url(#plate)" stroke="{ORANGE}" stroke-opacity=".7"/>'
          + SB.text(kind, 11, w - 14 - kw / 2, 289.6, fill=ORANGE, anchor='middle', track=1.5))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{DEFS}</defs>{b}</svg>')


# ---------------------------------------------------------------- games card

GAMES = [('HOLLER WARS', 'holler-wars', 'PLAYS IN YOUR BROWSER', 1),
         ('GULL ARMY', 'gull-army', 'PLAYS IN YOUR BROWSER', 1),
         ('WASHED UP', 'washed-up', 'IN THE LAB', 0)]


def screen(x, y, w, name, file, status, live):
    h = round(w * 9 / 16)
    im = Image.open(SRC / 'games' / f'{file}.webp').convert('RGB').resize((w * 2, h * 2), Image.LANCZOS)
    cid = 'g' + file[:2] + str(x)
    col = '#4dff9a' if live else '#ffb020'
    return (f'<rect x="{x - 5}" y="{y - 5}" width="{w + 10}" height="{h + 44}" rx="6" fill="url(#plate)" stroke="#3c3f45"/>'
            f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/></clipPath>'
            f'<image href="{data_uri(im, 86)}" x="{x}" y="{y}" width="{w}" height="{h}" clip-path="url(#{cid})"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="none" stroke="#000"/>'
            + XB.text(name, 17, x + 2, y + h + 20, fill=WHITE, track=.8)
            + f'<circle cx="{x + 5}" cy="{y + h + 30}" r="3" fill="{col}"/>'
            + MONO.text(status, 7.6, x + 13, y + h + 32.8, fill='#9a9da4', track=.9, fit=w - 16))


def games_card(mobile=False):
    if mobile:
        w, h = 390, 452
        b = door(w, h)
        b += small_tag(70, 22, 'LOW VOLTAGE', 11)
        b += XB.text('AFTER HOURS I BUILD GAMES.', 30, 22, 82, fill=WHITE, track=.4, fit=346)
        b += MONO.text('WALDO7LABS GAMES · 3D, RIGHT IN THE BROWSER', 8.6, 23, 102, fill='#9a9da4', track=1, fit=346)
        sw = 166
        b += screen(25, 124, sw, *GAMES[0])
        b += screen(25 + sw + 8 + 6, 124, sw, *GAMES[1])
        b += screen(25, 124 + 150, sw, *GAMES[2])
        k = 170 / 940
        b += f'<g transform="translate({n(212 - 250 * k)} {n(268 - 40 * k)}) scale({k:.4f})">{mascot("girl")}</g>'
        b += f'<g transform="translate({n(288 - 250 * k)} {n(268 - 40 * k)}) scale({k:.4f})">{mascot("boy")}</g>'
    else:
        w, h = 846, 290
        b = door(w, h) + hinge(40, 40) + hinge(210, 40)
        b += small_tag(80, 24, 'LOW VOLTAGE', 12)
        b += XB.text('AFTER HOURS I BUILD GAMES.', 34, 150, 47, fill=WHITE, track=.5)
        b += MONO.text('WALDO7LABS GAMES · 3D, RIGHT IN THE BROWSER', 9.5, 35, 80, fill='#9a9da4', track=1.7)
        sw = 190
        for i, g in enumerate(GAMES):
            b += screen(34 + i * (sw + 20), 104, sw, *g)
        k = 236 / 940
        b += f'<g transform="translate({n(712 - 512 * k)} {n(40 - 40 * k)}) scale({k:.4f})">{mascot("girl")}</g>'
        b += f'<g transform="translate({n(782 - 512 * k)} {n(40 - 40 * k)}) scale({k:.4f})">{mascot("boy")}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{DEFS}</defs>{b}</svg>'


def webp(folder):
    for f in sorted(Path(folder).glob('*.png')):
        Image.open(f).save(ASSETS / (f.stem + '.webp'), 'WEBP', quality=84, method=6)
        print(f.stem + '.webp', (ASSETS / (f.stem + '.webp')).stat().st_size)


def main():
    import sys
    if '--webp' in sys.argv:
        return webp(sys.argv[sys.argv.index('--webp') + 1])
    ASSETS.mkdir(exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (ASSETS / 'panel.svg').write_text(header(), encoding='utf8')
    (ASSETS / 'panel-mobile.svg').write_text(header_mobile(), encoding='utf8')
    for num, name, kind, file, top in SITES:
        (OUT / f'ckt-{file}.svg').write_text(card(num, name, kind, file, top), encoding='utf8')
    (OUT / 'games.svg').write_text(games_card(), encoding='utf8')
    (OUT / 'games-mobile.svg').write_text(games_card(True), encoding='utf8')
    caps = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789,.· '
    glyphs = {'xb': XB.glyphs(caps), 'sb': SB.glyphs(caps), 'mono': MONO.glyphs(caps)}
    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'data' / 'glyphs.json').write_text(json.dumps(glyphs, separators=(',', ':')), encoding='utf8')
    for f in ('panel.svg', 'panel-mobile.svg'):
        print(f, (ASSETS / f).stat().st_size)


if __name__ == '__main__':
    main()
