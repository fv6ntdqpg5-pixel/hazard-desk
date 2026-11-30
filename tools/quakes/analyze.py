import csv, glob, json, math, datetime as dt, statistics as st
def load(pat):
    out=[]
    for f in sorted(glob.glob(pat)):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            if r['type']!='earthquake' or not r['mag']: continue
            t=dt.datetime.strptime(r['time'][:19],'%Y-%m-%dT%H:%M:%S')
            out.append(dict(t=t, lat=float(r['latitude']), lon=float(r['longitude']), dep=float(r['depth'] or 0), mag=float(r['mag']), place=r['place'], id=r['id']))
    return out
# Pacific rim segments as plain latitude/longitude boxes (lon in -180..180; a box may cross the date line). First match wins.
SEG=[('Alaska and the Aleutians',50,62,165,-140),('Kamchatka and the Kurils',43,58,143,165),('Japan',30,43,128,148),
 ('Izu-Bonin and Marianas',10,30,136,150),('Taiwan and the Philippines',4,30,117,130),('Indonesia',-12,8,94,131),
 ('New Guinea, Solomons, Vanuatu',-24,0,131,172),('Tonga, Kermadec, New Zealand',-50,-13,172,-170),
 ('South America (west coast)',-47,8,-84,-65),('Mexico and Central America',8,22,-108,-77),
 ('California and Baja',30,40,-126,-113),('Cascadia (N. California to B.C.)',40,52,-131,-121)]
def seg(lat,lon):
    for n,a,b,w,e in SEG:
        if a<=lat<b and ((w<=lon<e) if w<e else (lon>=w or lon<e)): return n
    return None
ev=load('data/m5_*.csv')
fetched=dt.datetime.strptime(open('data/fetched_utc.txt').read().strip(),'%Y-%m-%dT%H:%M:%SZ')
for e in ev: e['seg']=seg(e['lat'],e['lon'])
end=fetched; start30=end-dt.timedelta(days=30); start90=end-dt.timedelta(days=90)
base0=dt.datetime(1996,12,1); 
# baseline: non-overlapping 30-day blocks counted back from the start of the current 30-day window to Dec 1996
blocks=[]; b=start30
while b-dt.timedelta(days=30)>=base0: blocks.append((b-dt.timedelta(days=30),b)); b-=dt.timedelta(days=30)
blocks90=[]; b=start90
while b-dt.timedelta(days=90)>=base0: blocks90.append((b-dt.timedelta(days=90),b)); b-=dt.timedelta(days=90)
def pct(xs,p):
    xs=sorted(xs); k=(len(xs)-1)*p; f=math.floor(k); c=min(f+1,len(xs)-1); return xs[f]+(xs[c]-xs[f])*(k-f)
def rank(xs,v): return round(100*sum(1 for x in xs if x<v)/len(xs)), round(100*sum(1 for x in xs if x<=v)/len(xs))
res=[]
names=[s[0] for s in SEG]+['ALL RIM SEGMENTS','WHOLE WORLD']
for n in names:
    if n=='WHOLE WORLD': E=ev
    elif n=='ALL RIM SEGMENTS': E=[e for e in ev if e['seg']]
    else: E=[e for e in ev if e['seg']==n]
    ts=sorted(e['t'] for e in E)
    import bisect
    cnt=lambda a,b: bisect.bisect_left(ts,b)-bisect.bisect_left(ts,a)
    h30=[cnt(a,b) for a,b in blocks]; h90=[cnt(a,b) for a,b in blocks90]
    c30=cnt(start30,end); c90=cnt(start90,end)
    big=[e for e in E if e['t']>=start30]; mx=max(big,key=lambda e:e['mag']) if big else None
    m6=[e for e in E if e['mag']>=6]; yrs=(start30-base0).days/365.25
    res.append(dict(name=n, c30=c30, med30=st.median(h30), p10=round(pct(h30,.1),1), p90=round(pct(h30,.9),1), max30=max(h30), rank30=rank(h30,c30),
        c90=c90, med90=st.median(h90), p10_90=round(pct(h90,.1),1), p90_90=round(pct(h90,.9),1), rank90=rank(h90,c90), nblocks=len(h30), nblocks90=len(h90),
        m6_30=sum(1 for e in m6 if e['t']>=start30), m6_90=sum(1 for e in m6 if e['t']>=start90), m6_per_year=round(sum(1 for e in m6 if e['t']<start30)/yrs,1),
        largest=(mx and dict(mag=mx['mag'],place=mx['place'],t=mx['t'].isoformat()+'Z',dep=mx['dep'])), hist30=h30[::-1]))
# yearly world counts
yearly=[]
for y in range(1997,2027):
    Y=[e for e in ev if e['t'].year==y]
    yearly.append(dict(y=y, m5=len(Y), m6=sum(1 for e in Y if 6<=e['mag']<7), m7=sum(1 for e in Y if 7<=e['mag']<8), m8=sum(1 for e in Y if e['mag']>=8)))
doy=(fetched-dt.datetime(2026,1,1)).total_seconds()/86400
ytd=[]  # same part of the year in each earlier year
for y in range(1997,2026):
    lim=dt.datetime(y,1,1)+dt.timedelta(days=doy); Y=[e for e in ev if e['t'].year==y and e['t']<lim]
    ytd.append(dict(y=y,m6=sum(1 for e in Y if e['mag']>=6),m7=sum(1 for e in Y if e['mag']>=7)))
# this week's notable events + everything M6+ in the last 30 days
recent6=[dict(t=e['t'].isoformat()+'Z',mag=e['mag'],place=e['place'],dep=e['dep'],lat=e['lat'],lon=e['lon'],seg=e['seg'],id=e['id']) for e in ev if e['t']>=start30 and e['mag']>=6]
r45=load('data/m45_90d.csv')
la=[e for e in r45 if 33<=e['lat']<=34.6 and -119.5<=e['lon']<=-117.5 and e['t']>=end-dt.timedelta(days=7)]
out=dict(fetched=fetched.isoformat()+'Z', window30=[start30.isoformat()+'Z',end.isoformat()+'Z'], baseline_from=base0.date().isoformat(), segments=res, yearly=yearly, ytd=ytd, doy=round(doy,1), recent6=recent6,
   la=[dict(t=e['t'].isoformat()+'Z',mag=e['mag'],place=e['place'],dep=e['dep'],lat=e['lat'],lon=e['lon'],id=e['id']) for e in la], total=len(ev), unassigned_last30=sum(1 for e in ev if e['t']>=start30 and not e['seg']))
json.dump(out,open('data/analysis.json','w'),indent=1)
print('events',len(ev),'blocks',len(blocks),len(blocks90))
print(f"{'segment':34} last30 median  p10-p90   max  rank%   last90 med90 rank90  M6 30d/90d  M6/yr  largest in 30 days")
for r in res: print(f"{r['name']:34} {r['c30']:5} {r['med30']:6} {r['p10']:5}-{r['p90']:<5} {r['max30']:4} {str(r['rank30']):9} {r['c90']:5} {r['med90']:5} {str(r['rank90']):9} {r['m6_30']:2}/{r['m6_90']:<3} {r['m6_per_year']:5}  {r['largest'] and (str(r['largest']['mag'])+' '+r['largest']['place'][:38])}")
print('2026 so far:',yearly[-1]); print('same part of year, earlier years M6+: median',st.median(x['m6'] for x in ytd),'min',min(x['m6'] for x in ytd),'max',max(x['m6'] for x in ytd),'| M7+: median',st.median(x['m7'] for x in ytd),'min',min(x['m7'] for x in ytd),'max',max(x['m7'] for x in ytd))
print('full years M7+ avg',round(st.mean(x['m7']+x['m8'] for x in yearly[:-1]),1),'M6-6.9 avg',round(st.mean(x['m6'] for x in yearly[:-1]),1),'M8+ total',sum(x['m8'] for x in yearly[:-1]))
for e in recent6: print(e['t'][:16],e['mag'],e['dep'],e['place'],'|',e['seg'])
print('LA last 7d M4.5+:',[(e['t'].isoformat()[:16],e['mag'],e['place'],e['dep']) for e in la])
