import json, html, datetime as dt
A=json.load(open('data/analysis.json')); G=json.load(open('data/gps.json'))
segs=[s for s in A['segments'] if s['name'] not in('ALL RIM SEGMENTS','WHOLE WORLD')]
world=[s for s in A['segments'] if s['name']=='WHOLE WORLD'][0]; rim=[s for s in A['segments'] if s['name']=='ALL RIM SEGMENTS'][0]
def clean(w):
    out=[]
    for i,r in enumerate(w):
        nb=w[max(0,i-4):i]+w[i+1:i+5]
        if all(abs(r[k]-st.median(x[k] for x in nb))<=20 for k in (1,2)): out.append(r)
    e0=st.median(x[1] for x in out[:5]); n0=st.median(x[2] for x in out[:5])
    return [[r[0],round(r[1]-e0,1),round(r[2]-n0,1)] for r in out]
import statistics as st
G['series']['VNDP-GOLD']['weekly']=clean(G['series']['VNDP-GOLD']['weekly']); G['series']['ALBH-DRAO']['weekly']=clean(G['series']['ALBH-DRAO']['weekly'])
D=dict(segs=[{k:s[k] for k in ('name','c30','med30','p10','p90','rank30','c90','med90','rank90','m6_30','m6_90','m6_per_year')} for s in segs],
  yearly=A['yearly'], vg=G['series']['VNDP-GOLD']['weekly'], ad=G['series']['ALBH-DRAO']['weekly'], cn=G['series']['CN25']['daily'])
ytd=A['ytd']; import statistics as st
y26=A['yearly'][-1]; m6now=y26['m6']+y26['m7']+y26['m8']; m7now=y26['m7']+y26['m8']
full=A['yearly'][:-1]
def f(t): return dt.datetime.strptime(t[:16],'%Y-%m-%dT%H:%M').strftime('%b %-d, %H:%M')
rows=''.join(f"<tr><td>{f(e['t'])}</td><td class='n'>{e['mag']:.1f}</td><td>{html.escape(e['place'])}</td><td class='n'>{round(e['dep'])}</td><td>{html.escape(e['seg'] or 'not on the rim')}</td></tr>" for e in sorted(A['recent6'],key=lambda e:e['t'],reverse=True))
ST=G['stations']
def comp(h):
    return ['north','north-northeast','northeast','east-northeast','east','east-southeast','southeast','south-southeast','south','south-southwest','southwest','west-southwest','west','west-northwest','northwest','north-northwest'][round(h/22.5)%16]
grow=''.join(f"<tr><td>{k}</td><td>{html.escape(ST[k]['info'])}</td><td class='n'>{ST[k]['speed']:.1f}</td><td>{comp(ST[k]['heading'])}</td><td class='n'>{ST[k]['up']:+.1f}</td></tr>" for k in ('AC60','AC66','AB21','NEAH','ALBH','DRAO','VNDP','TORP','WRHS','GOLD','CN25'))
segtab=''.join(f"<tr><td>{html.escape({'ALL RIM SEGMENTS':'All twelve regions','WHOLE WORLD':'Whole world'}.get(s['name'],s['name']))}</td><td class='n'>{s['c30']}</td><td class='n'>{s['med30']:g}</td><td class='n'>{s['p10']:g} to {s['p90']:g}</td><td class='n'>{s['c90']}</td><td class='n'>{s['med90']:g}</td><td class='n'>{s['m6_90']}</td><td class='n'>{s['m6_per_year']/4:.1f}</td></tr>" for s in segs+[rim,world])
vg=G['series']['VNDP-GOLD']; ad=G['series']['ALBH-DRAO']; step=G['series']['CN25']['step']
total_vg=round((vg['weekly'][-1][1]**2+vg['weekly'][-1][2]**2)**.5/1000,2)
V=dict(FETCH=dt.datetime.strptime(A['fetched'][:19],'%Y-%m-%dT%H:%M:%S').strftime('%b %-d, %Y, %H:%M UTC'), TOTAL=f"{A['total']:,}", W30=world['c30'], WMED=f"{world['med30']:g}", WP10=f"{world['p10']:g}", WP90=f"{world['p90']:.0f}",
  WR=world['rank30'][0], W6=world['m6_30'], W6EXP=f"{world['m6_per_year']*30/365.25:.0f}", M7NOW=m7now, M7MED=f"{st.median(x['m7'] for x in ytd):g}", M7LO=min(x['m7'] for x in ytd), M7HI=max(x['m7'] for x in ytd),
  M6NOW=m6now, M6MED=f"{st.median(x['m6'] for x in ytd):g}", M6LO=min(x['m6'] for x in ytd), M6HI=max(x['m6'] for x in ytd), M7AVG=f"{st.mean(x['m7']+x['m8'] for x in full):.1f}", M6AVG=f"{st.mean(x['m6'] for x in full):.0f}", M8TOT=sum(x['m8'] for x in full),
  ROWS=rows, GROWS=grow, SEGTAB=segtab, VGSPEED=f"{vg['speed']:.1f}", VGDIR=comp(vg['heading']), VGTOTAL=f"{total_vg:.2f}", ADSPEED=f"{ad['speed']:.1f}", ADDIR=comp(ad['heading']), STEPN=f"{abs(step['north']):.1f}", STEPE=f"{abs(step['east']):.1f}", STEPSC=f"{step['scatter_n']:.1f}",
  GPSEND=dt.datetime.strptime(ST['AC66']['last'],'%y%b%d').strftime('%b %-d, %Y'), DATA=json.dumps(D,separators=(',',':')))
t=open('code/template.html',encoding='utf-8').read()
for k,v in V.items(): t=t.replace('{{'+k+'}}',str(v))
assert '{{' not in t, t[t.index('{{'):t.index('{{')+40]
open('out/pacific-rim-quake-check.html','w',encoding='utf-8').write(t); print(len(t), {k:V[k] for k in V if k not in('ROWS','GROWS','SEGTAB','DATA')})
