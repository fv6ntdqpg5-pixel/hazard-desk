import json, statistics as st, math
def load(path):
    out=[]
    for l in open(path).read().splitlines()[1:]:
        p=l.split()
        if len(p)<13: continue
        out.append((float(p[2]), int(p[3]), int(p[7])+float(p[8]), int(p[9])+float(p[10]), int(p[11])+float(p[12]), p[1]))
    return out  # decimal year, MJD, east m, north m, up m, date label
def midas(t, x, lo=None):
    # median of slopes between points about one year apart (after Blewitt et al. 2016, simplified): steps and seasons mostly cancel
    idx={round(tt*365.25):i for i,tt in enumerate(t)}
    s=[]
    for i,tt in enumerate(t):
        if lo and tt<lo: continue
        j=idx.get(round(tt*365.25)+365)
        if j is not None: s.append((x[j]-x[i])/(t[j]-t[i]))
    if len(s)<200: return None
    m=st.median(s); mad=st.median(abs(v-m) for v in s)
    return m*1000, 1.4826*mad*1000/math.sqrt(len(s)/4)*3   # mm/yr, rough uncertainty
def weekly(rows, keys):
    out=[]; cur=None; buf=[]
    for r in rows:
        w=r[1]//7
        if w!=cur and buf: out.append([round(st.median(b[0] for b in buf),3)]+[round(st.median(b[k] for b in buf)*1000,1) for k in keys]); buf=[]
        cur=w; buf.append(r)
    if buf: out.append([round(st.median(b[0] for b in buf),3)]+[round(st.median(b[k] for b in buf)*1000,1) for k in keys])
    return out
res={'stations':{}, 'series':{}}
INFO={'AC66':'Amchitka Island, Aleutians (155 km from the M7.4)','AC60':'Shemya Island, Aleutians (234 km)','AB21':'Adak Island, Aleutians (425 km)','TORP':'Torrance, California (14 km from the M5.0)','WRHS':'Westchester, Los Angeles (12 km)','CN25':'Chiapas, Mexico (150 km from the M6.8)','NEAH':'Neah Bay, Washington coast','ALBH':'Victoria, British Columbia','VNDP':'Vandenberg, California coast','GOLD':'Goldstone, Mojave Desert','DRAO':'Penticton, British Columbia interior'}
for s,info in INFO.items():
    R=load(f'data/gps/{s}.NA.tenv3'); t=[r[0] for r in R]
    lo=t[-1]-6
    ve=midas(t,[r[2] for r in R],lo); vn=midas(t,[r[3] for r in R],lo); vu=midas(t,[r[4] for r in R],lo)
    # last 90 days against the six-year trend: fit line to the 6 years before the last 90 days, compare the median of the last 30 days
    cut=t[-1]-90/365.25; A=[r for r in R if lo<=r[0]<cut]; B=[r for r in R if r[0]>=t[-1]-30/365.25]
    dev={}
    for k,name,v in ((2,'east',ve),(3,'north',vn)):
        tm=st.mean(r[0] for r in A); xm=st.mean(r[k] for r in A)
        sl=sum((r[0]-tm)*(r[k]-xm) for r in A)/sum((r[0]-tm)**2 for r in A)
        resid=[(r[k]-(xm+sl*(r[0]-tm)))*1000 for r in A]; sd=st.pstdev(resid)
        now=st.median((r[k]-(xm+sl*(r[0]-tm)))*1000 for r in B)
        dev[name]=dict(now_mm=round(now,1), usual_scatter_mm=round(sd,1))
    res['stations'][s]=dict(info=info, first=R[0][5], last=R[-1][5], days=len(R), east=ve and round(ve[0],1), north=vn and round(vn[0],1), up=vu and round(vu[0],1),
        speed=ve and vn and round(math.hypot(ve[0],vn[0]),1), heading=ve and vn and round((math.degrees(math.atan2(ve[0],vn[0]))+360)%360), dev=dev)
def baseline(a,b,since):
    A={r[1]:r for r in load(f'data/gps/{a}.tenv3')}; B={r[1]:r for r in load(f'data/gps/{b}.tenv3')}
    rows=[(A[m][0],m,A[m][2]-B[m][2],A[m][3]-B[m][3],A[m][4]-B[m][4]) for m in sorted(A) if m in B and A[m][0]>=since]
    e0=rows[0][2]; n0=rows[0][3]
    rows=[(r[0],r[1],r[2]-e0,r[3]-n0,r[4]) for r in rows]
    t=[r[0] for r in rows]; ve=midas(t,[r[2] for r in rows]); vn=midas(t,[r[3] for r in rows])
    return rows, ve, vn
for a,b,since in (('VNDP','GOLD',2000),('ALBH','DRAO',2005)):
    rows,ve,vn=baseline(a,b,since)
    res['series'][f'{a}-{b}']=dict(east=round(ve[0],1),north=round(vn[0],1),speed=round(math.hypot(ve[0],vn[0]),1),heading=round((math.degrees(math.atan2(ve[0],vn[0]))+360)%360),first=rows[0][0],last=rows[-1][0],days=len(rows),weekly=weekly(rows,(2,3)))
R=[r for r in load('data/gps/AC66.NA.tenv3') if r[0]>=2012]; e0,n0=R[0][2],R[0][3]
res['series']['AC66']=dict(weekly=weekly([(r[0],r[1],r[2]-e0,r[3]-n0) for r in R],(2,3)))
json.dump(res,open('data/gps.json','w'))
for s,v in res['stations'].items(): print(f"{s} {v['info'][:44]:44} {v['first']}..{v['last']} E {v['east']} N {v['north']} U {v['up']} mm/yr -> {v['speed']} mm/yr toward {v['heading']}°; last-30-day offset from trend E {v['dev']['east']} N {v['dev']['north']}")
for k,v in res['series'].items():
    if 'speed' in v: print(k, {x:v[x] for x in ('east','north','speed','heading','first','last','days')}, 'weekly pts',len(v['weekly']))
