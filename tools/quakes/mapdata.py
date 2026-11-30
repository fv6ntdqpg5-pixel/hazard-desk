import json, csv, datetime as dt, sys
sys.path.insert(0,'code')
A=json.load(open('data/analysis.json')); G=json.load(open('data/gps.json'))
fetched=dt.datetime.strptime(A['fetched'][:19],'%Y-%m-%dT%H:%M:%S')
q=[]
for r in csv.DictReader(open('data/m45_90d.csv',encoding='utf-8')):
    if r['type']!='earthquake' or not r['mag']: continue
    t=dt.datetime.strptime(r['time'][:19],'%Y-%m-%dT%H:%M:%S'); age=(fetched-t).total_seconds()/86400
    if age<0 or age>90: continue
    m=float(r['mag']); row=[round(float(r['longitude']),2),round(float(r['latitude']),2),round(m,1),round(float(r['depth'] or 0)),round(age,2),t.strftime('%b %-d, %H:%M UTC')]
    if m>=5.5: row.append(r['place'])
    q.append(row)
CL={'SUB':0,'OTF':1,'CTF':1,'OSR':2,'CRB':2,'CCB':3,'OCB':3}
st=json.load(open('data/map/steps.json')); P=[]
for f in st['features']:
    p=f['properties']; P.append([round(p['STARTLONG'],2),round(p['STARTLAT'],2),round(p['FINALLONG'],2),round(p['FINALLAT'],2),CL[p['STEPCLASS']],round(p['VELOCITYLE'])])
pos={}
for l in open('data/gps/DataHoldings.txt').read().splitlines()[1:]:
    p=l.split()
    if p and p[0] in G['stations']: lon=float(p[2]); pos[p[0]]=(round(lon-360 if lon>180 else lon,3),round(float(p[1]),3))
S=[[k,pos[k][0],pos[k][1],v['speed'],v['heading'],v['info']] for k,v in G['stations'].items()]
exec(open('code/analyze.py').read().split('def seg(')[0].split('SEG=')[1].join(['SEG=','']) if False else '')
SEG=[('Alaska and the Aleutians',50,62,165,-140),('Kamchatka and the Kurils',43,58,143,165),('Japan',30,43,128,148),('Izu-Bonin and Marianas',10,30,136,150),('Taiwan and the Philippines',4,30,117,130),('Indonesia',-12,8,94,131),('New Guinea, Solomons, Vanuatu',-24,0,131,172),('Tonga, Kermadec, New Zealand',-50,-13,172,-170),('South America (west coast)',-47,8,-84,-65),('Mexico and Central America',8,22,-108,-77),('California and Baja',30,40,-126,-113),('Cascadia (N. California to B.C.)',40,52,-131,-121)]
assert SEG[0][0] in open('code/analyze.py').read() and "('Cascadia (N. California to B.C.)',40,52,-131,-121)" in open('code/analyze.py').read()
week=[dict(lon=e['lon'],lat=e['lat'],label=l) for e,l in ((next(x for x in A['recent6'] if x['mag']==7.4),'M7.4 Aleutians'),(next(x for x in A['recent6'] if 'Yelizovo' in x['place']),'M6.7 Kamchatka'),(next(x for x in A['recent6'] if 'Nuevo' in x['place']),'M6.8 Mexico'))]+[dict(lon=A['la'][0]['lon'],lat=A['la'][0]['lat'],label='M5.0 Los Angeles')]
out=dict(fetched=A['fetched'],quakes=q,plates=P,stations=S,boxes=[list(s) for s in SEG],week=week)
json.dump(out,open('out/map-data.json','w'),separators=(',',':'),ensure_ascii=False)
import shutil; shutil.copy('data/map/package/land-50m.json','out/land-50m.json')
import os; print(len(q),'quakes',len(P),'plate steps',len(S),'stations', os.path.getsize('out/map-data.json'),'bytes')
