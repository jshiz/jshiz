#!/usr/bin/env python3
"""Refresh a GitHub profile's public calendar. No dependencies or personal token."""
import argparse
import datetime as dt
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
COLORS=['#172235','#16404b','#197779','#29b3aa','#5bf5e1']


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='td' and a.get('data-date') and 'data-level' in a:
            date=dt.date.fromisoformat(a['data-date'])
            level=int(a['data-level'])
            if not 0<=level<=4:raise ValueError('Unexpected calendar level')
            self.days[date.isoformat()]=level


def parse_calendar(source,username):
    p=Calendar();p.feed(source)
    days=sorted(p.days.items())
    if len(days)<350 or len(days)>380:
        raise ValueError(f'Expected a full contribution calendar, found {len(days)} days. Existing artwork was not changed.')
    first=dt.date.fromisoformat(days[0][0]);last=dt.date.fromisoformat(days[-1][0])
    if (last-first).days+1!=len(days):raise ValueError('Calendar has missing days')
    count=re.search(r'([\d,]+)\s+contributions?\s+in the last year',source)
    if not count:raise ValueError('Contribution total was not found; existing artwork was not changed.')
    return {'username':username,'total':int(count.group(1).replace(',','')),
            'refreshed_at':dt.datetime.now(dt.timezone.utc).date().isoformat(),
            'source':f'https://github.com/users/{username}/contributions',
            'days':[{'date':d,'level':l} for d,l in days]}


def svg(data,mobile=False):
    w,h=(640,407) if mobile else (1200,287)
    days=data['days']
    first=dt.date.fromisoformat(days[0]['date'])
    sunday=first-dt.timedelta(days=(first.weekday()+1)%7)
    items=[]
    for d in days:
        date=dt.date.fromisoformat(d['date'])
        items.append(((date-sunday).days//7,(date.weekday()+1)%7,d))
    maxweek=max(i[0] for i in items)
    minweek=max(0,maxweek-25) if mobile else 0
    items=[i for i in items if i[0]>=minweek]
    cols=maxweek-minweek+1
    x0=40;y0=148 if mobile else 89
    step=21 if mobile else 21
    size=16
    gridw=cols*step-5
    total=f'{data["total"]:,}'
    window='Last 26 weeks shown' if mobile else 'Past year'
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="at ad">',
         f'<title id="at">{escape(data["username"])} contribution calendar</title>',
         f'<desc id="ad">{total} publicly visible contributions in the past year. {window}. Updated {data["refreshed_at"]}. Data comes from the public GitHub calendar.</desc>',
         f'<defs><clipPath id="grid"><rect x="{x0}" y="{y0-6}" width="{gridw}" height="151"/></clipPath><linearGradient id="scan"><stop stop-color="#5bf5e1" stop-opacity="0"/><stop offset="1" stop-color="#5bf5e1" stop-opacity=".17"/></linearGradient></defs>',
         f'<style>@keyframes scan{{from{{transform:translateX(-145px)}}to{{transform:translateX({gridw+10}px)}}}}.scanner{{animation:scan 12s linear infinite}}@media(prefers-reduced-motion:reduce){{.scanner{{display:none}}}}</style>',
         f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="#080d16" stroke="#2b3650"/>']
    def tx(x,y,val,s=21,c='#a4b2ca',anchor='start'):
        return f'<text x="{x}" y="{y}" fill="{c}" font-size="{s}" font-family="DejaVu Sans, sans-serif" text-anchor="{anchor}">{escape(val)}</text>'
    out.append(tx(40,52,'THE BUILD SIGNAL',27 if mobile else 24,'#f1f5ff'))
    if mobile:
        out.append(tx(40,93,f'{total} contributions in the past year',23))
        out.append(tx(40,125,window,20))
    else:out.append(tx(w-40,52,f'{total} contributions · past year',21,anchor='end'))
    for col,row,d in items:
        x=x0+(col-minweek)*step;y=y0+row*step
        label=f'{d["date"]}: contribution intensity {d["level"]} of 4'
        out.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="3" fill="{COLORS[d["level"]]}"><title>{label}</title></rect>')
    out.append(f'<g clip-path="url(#grid)"><g class="scanner"><rect x="{x0}" y="{y0-6}" width="130" height="151" fill="url(#scan)"/><rect x="{x0+129}" y="{y0-6}" width="1.5" height="151" fill="#fb65d4" opacity=".8"/></g></g>')
    fy=377 if mobile else 263
    out.append(tx(40,fy,f'Updated {data["refreshed_at"]}',20 if mobile else 16))
    lx=415 if mobile else 976
    out.append(tx(lx-12,fy,'Less',16,anchor='end'))
    for i,c in enumerate(COLORS):out.append(f'<rect x="{lx+i*20}" y="{fy-14}" width="15" height="15" rx="3" fill="{c}"/>')
    out.append(tx(lx+110,fy,'More',16))
    out.append('</svg>')
    return ''.join(out)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--username',default='jshiz')
    p.add_argument('--html',type=Path,help='Use an already downloaded public calendar')
    args=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}',args.username):
        p.error('Invalid GitHub username')
    if args.html:source=args.html.read_text(encoding='utf-8')
    else:
        req=urllib.request.Request(f'https://github.com/users/{args.username}/contributions',headers={'User-Agent':'github-profile-calendar/1.0','Accept':'text/html'})
        with urllib.request.urlopen(req,timeout=30) as r:source=r.read().decode('utf-8')
    data=parse_calendar(source,args.username)
    outputs={ROOT/'assets/activity.svg':svg(data),ROOT/'assets/activity-mobile.svg':svg(data,True),
             ROOT/'data/contributions.json':json.dumps(data,indent=2)+'\n'}
    # Generate every output before replacing any current asset.
    for dest,content in outputs.items():
        dest.parent.mkdir(parents=True,exist_ok=True)
        staging=dest.with_suffix(dest.suffix+'.tmp')
        staging.write_text(content,encoding='utf-8')
        staging.replace(dest)
    print(f'Refreshed {len(data["days"])} days for {args.username}; {data["total"]:,} contributions.')


if __name__=='__main__':main()
