#!/usr/bin/env python3
"""Ground movement for the Earthquake Globe page (/quakes/): GPS positions from the Nevada Geodetic Laboratory.

Writes quakes/ground.json. Run by .github/workflows/ground.yml.
  python3 tools/quakes/ground.py          refresh now
  python3 tools/quakes/ground.py --auto   refresh only when due: on the 1st of the month (UTC), when ground.json is
                                          missing, or every day for 30 days after any quake of magnitude 7.5 or larger
                                          (Randy, Nov 30, 2026: "we'll do monthly unless there's an 8.0 or greater - that
                                          triggers a refresh", then "Okay - we're good with 7.5"; 7.5+ is about 5 a year
                                          since 1997, 8.0+ about 1). GPS data arrives about two weeks after the day it
                                          measures, so a single refresh right after a quake would show nothing yet.

What it computes (no judgment calls: fixed stations, fixed rules):
 - speed and direction of each fixed station over its last six years, against stable North America (NA frame);
 - two station-to-station records: Vandenberg against Goldstone (California, since 2000) and Victoria against
   Penticton (Cascadia, since 2005), weekly middle values;
 - for each tracked quake, the nearest stations and their daily positions around it, with the step: the middle
   position of the 14 days after minus the 14 days before. Tracked quakes: the July 17, 2026 M7.3 off Chiapas
   (station CN25, kept as the worked example) plus every M7.5+ of the last 365 days, with up to three stations
   within 1,000 km that reported within the 60 days before it (until their data reaches past the quake, the step
   is null and the page says the data has not arrived yet).
(c) 2026 Randy Barnhill. All rights reserved. Built with AI (Claude).
"""
import json, math, os, statistics as st, sys, time, urllib.request, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'quakes', 'ground.json')
NGL = 'https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/'
HOLD = 'https://geodesy.unr.edu/NGLStationPages/DataHoldings.txt'
USGS = 'https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventtype=earthquake&orderby=time'
STATIONS = {'AC60': 'Shemya Island, Aleutians', 'AC66': 'Amchitka Island, Aleutians', 'AB21': 'Adak Island, Aleutians',
            'NEAH': 'Neah Bay, Washington coast', 'ALBH': 'Victoria, British Columbia', 'DRAO': 'Penticton, British Columbia interior',
            'VNDP': 'Vandenberg, California coast', 'TORP': 'Torrance, California', 'WRHS': 'Westchester, Los Angeles',
            'GOLD': 'Goldstone, Mojave Desert', 'CN25': 'Chiapas, Mexico'}
EXAMPLE = dict(id='us7000example-chiapas', mag=7.3, place='off the coast of Chiapas, Mexico', t='2026-07-17', lon=None, lat=None, stations=['CN25'], example=True)
UA = {'User-Agent': 'WeatherDesk-ground/1.0 (thewireandledger.com; contact via site)'}


def get(url):
    # one try, no waiting (Randy's rule for GitHub jobs: no sleeps or in-run retries); a failed run tries again tomorrow
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
            return r.read().decode('utf-8', 'replace')
    except Exception as e:
        raise SystemExit('could not download %s: %s' % (url, e))


def tenv3(sta, frame):
    url = NGL + ('NA/%s.NA.tenv3' % sta if frame == 'NA' else 'IGS20/%s.tenv3' % sta)
    out = []
    for l in get(url).splitlines()[1:]:
        p = l.split()
        if len(p) < 13: continue
        out.append((float(p[2]), int(p[3]), int(p[7]) + float(p[8]), int(p[9]) + float(p[10]), int(p[11]) + float(p[12]), p[1]))
    if not out: raise SystemExit('no rows for ' + sta)
    return out  # decimal year, MJD, east m, north m, up m, date label like 26JUL17


def midas(t, x, lo=None):
    """Median of position changes over pairs of days one year apart (after Blewitt et al. 2016, simplified). mm/yr."""
    idx = {round(tt * 365.25): i for i, tt in enumerate(t)}
    s = []
    for i, tt in enumerate(t):
        if lo and tt < lo: continue
        j = idx.get(round(tt * 365.25) + 365)
        if j is not None: s.append((x[j] - x[i]) / (t[j] - t[i]))
    return round(st.median(s) * 1000, 1) if len(s) >= 200 else None


def weekly(rows):
    out, cur, buf = [], None, []
    for r in rows + [None]:
        w = r[1] // 7 if r else None
        if (w != cur or r is None) and buf:
            out.append([round(st.median(b[0] for b in buf), 3), round(st.median(b[2] for b in buf) * 1000, 1), round(st.median(b[3] for b in buf) * 1000, 1)]); buf = []
        if r: cur = w; buf.append(r)
    # drop single-week spikes more than 20 mm from their neighbours, then start at zero
    keep = [r for i, r in enumerate(out) if all(abs(r[k] - st.median(x[k] for x in (out[max(0, i - 4):i] + out[i + 1:i + 5]) or [r])) <= 20 for k in (1, 2))]
    e0 = st.median(x[1] for x in keep[:5]); n0 = st.median(x[2] for x in keep[:5])
    return [[r[0], round(r[1] - e0, 1), round(r[2] - n0, 1)] for r in keep]


def heading(e, n): return round((math.degrees(math.atan2(e, n)) + 360) % 360)


def mjd(d): return (d - dt.date(1858, 11, 17)).days


def dist_km(lat1, lon1, lat2, lon2):
    p = math.pi / 180
    a = math.sin((lat2 - lat1) * p / 2) ** 2 + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))


def event_block(ev, sta, km):
    """Daily position of one station from 45 days before the quake to the latest day, zeroed on the days before; and the step."""
    R = tenv3(sta, 'IGS20')
    q = mjd(dt.date.fromisoformat(ev['t'][:10]))
    rows = [r for r in R if r[1] >= q - 45]
    before = [r for r in rows if q - 14 <= r[1] < q]
    after = [r for r in rows if q < r[1] <= q + 14]
    if len(before) < 5: return None
    e0 = st.median(r[2] for r in before); n0 = st.median(r[3] for r in before)
    daily = [[r[1] - q, round((r[3] - n0) * 1000, 1), round((r[2] - e0) * 1000, 1), r[5]] for r in rows]
    scat = st.pstdev([(r[3] - n0) * 1000 for r in before])
    step = None
    if len(after) >= 5:
        step = dict(north=round((st.median(r[3] for r in after) - n0) * 1000, 1), east=round((st.median(r[2] for r in after) - e0) * 1000, 1),
                    days_before=len(before), days_after=len(after), scatter=round(scat, 1))
    return dict(station=sta, km=km, last=R[-1][5], daily=daily, step=step)


def main():
    auto = '--auto' in sys.argv
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    js = json.loads(get('%s&minmagnitude=7.5&starttime=%s' % (USGS, (now - dt.timedelta(days=365)).strftime('%Y-%m-%d'))))
    big = [dict(id=f['id'], mag=round(f['properties']['mag'], 1), place=f['properties']['place'] or '', t=dt.datetime.fromtimestamp(f["properties"]["time"] / 1000, dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
                lon=f['geometry']['coordinates'][0], lat=f['geometry']['coordinates'][1]) for f in js.get('features', [])]
    recent = [b for b in big if (now - dt.datetime.strptime(b['t'], '%Y-%m-%dT%H:%MZ')).days <= 30]
    if auto:
        why = 'missing' if not os.path.exists(OUT) else 'first of the month' if now.day == 1 else ('M7.5+ in the last 30 days: ' + ', '.join('M%.1f %s' % (b['mag'], b['place']) for b in recent)) if recent else None
        if not why: print('not due: no refresh today'); return
        print('refreshing:', why)
    res = dict(built=now.strftime('%Y-%m-%dT%H:%MZ'), stations=[], pairs={}, events=[], m8=big)
    # 1. fixed stations, last six years against stable North America
    pos = {}
    for l in get(HOLD).splitlines()[1:]:
        p = l.split()
        if len(p) >= 10:
            lon = float(p[2]); pos[p[0]] = (round(lon - 360 if lon > 180 else lon, 3), round(float(p[1]), 3), p[8])
    last_day = None
    for s, info in STATIONS.items():
        R = tenv3(s, 'NA'); t = [r[0] for r in R]; lo = t[-1] - 6
        e, n, u = (midas(t, [r[k] for r in R], lo) for k in (2, 3, 4))
        res['stations'].append(dict(id=s, info=info, lon=pos.get(s, (None,))[0], lat=pos.get(s, (None, None))[1], first=R[0][5], last=R[-1][5],
                                    east=e, north=n, up=u, speed=e is not None and n is not None and round(math.hypot(e, n), 1) or None, heading=e is not None and n is not None and heading(e, n) or None))
        last_day = max(last_day or R[-1][0], R[-1][0])
    res['gps_end'] = last_day
    # 2. station-to-station records
    for a, b, since in (('VNDP', 'GOLD', 2000), ('ALBH', 'DRAO', 2005)):
        A = {r[1]: r for r in tenv3(a, 'IGS20')}; B = {r[1]: r for r in tenv3(b, 'IGS20')}
        rows = [(A[m][0], m, A[m][2] - B[m][2], A[m][3] - B[m][3]) for m in sorted(A) if m in B and A[m][0] >= since]
        t = [r[0] for r in rows]; e = midas(t, [r[2] for r in rows]); n = midas(t, [r[3] for r in rows])
        w = weekly(rows)
        res['pairs']['%s-%s' % (a, b)] = dict(east=e, north=n, speed=round(math.hypot(e, n), 1), heading=heading(e, n), first=rows[0][0], last=rows[-1][0],
                                              total_m=round(math.hypot(w[-1][1], w[-1][2]) / 1000, 2), weekly=w)
    # 3. quakes and the stations nearest them
    evs = [dict(EXAMPLE)]
    for b in big:
        cand = []
        q = dt.date.fromisoformat(b['t'][:10])
        for s, (lon, lat, end) in pos.items():
            try: endd = dt.date.fromisoformat(end)
            except Exception: continue
            if endd < q - dt.timedelta(days=60): continue  # still reporting: its data lands about two weeks after each day, so it may not reach the quake day yet
            d = dist_km(b['lat'], b['lon'], lat, lon)
            if d <= 1000: cand.append((d, s))
        b = dict(b, stations=[s for d, s in sorted(cand)[:3]], km={s: round(d) for d, s in sorted(cand)[:3]})
        evs.append(b)
    for ev in evs:
        blocks = []
        for s in ev['stations']:
            km = ev.get('km', {}).get(s, 205 if s == 'CN25' else None)
            try:
                blk = event_block(ev, s, km)
            except SystemExit as e:
                print('skip', s, e); blk = None
            if blk: blocks.append(blk)
        res['events'].append(dict({k: v for k, v in ev.items() if k not in ('stations', 'km')}, blocks=blocks))
    tmp = OUT + '.tmp'
    json.dump(res, open(tmp, 'w'), separators=(',', ':'))
    os.replace(tmp, OUT)
    print('wrote', OUT, os.path.getsize(OUT), 'bytes;', len(res['stations']), 'stations;', len(big), 'M7.5+ in the last year; GPS to', last_day)


if __name__ == '__main__':
    main()
