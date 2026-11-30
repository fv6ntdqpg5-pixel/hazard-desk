# Download the USGS (ANSS ComCat) catalog: M5+ worldwide 1996-12-01..now, in yearly pieces, and M4.5+ for the last 90 days.
import urllib.request, os, sys, time, datetime as dt
B='https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&orderby=time-asc&limit=20000'
def get(url, out):
    for k in range(3):
        try:
            with urllib.request.urlopen(url, timeout=120) as r: data=r.read()
            open(out,'wb').write(data); return data.count(b'\n')-1
        except Exception as e:
            print('retry', out, e); time.sleep(5)
    raise SystemExit('failed '+out)
now=dt.datetime.utcnow()
for y in range(1996, now.year+1):
    out=f'data/m5_{y}.csv'
    if os.path.exists(out) and y<now.year: continue
    a=f'{y}-01-01'; b=f'{y+1}-01-01'
    n=get(f'{B}&starttime={a}&endtime={b}&minmagnitude=5', out); print(y, n); time.sleep(1)
a=(now-dt.timedelta(days=90)).strftime('%Y-%m-%dT%H:%M:%S')
print('m45 90d', get(f'{B}&starttime={a}&minmagnitude=4.5', 'data/m45_90d.csv'))
open('data/fetched_utc.txt','w').write(now.strftime('%Y-%m-%dT%H:%M:%SZ')+'\n')
