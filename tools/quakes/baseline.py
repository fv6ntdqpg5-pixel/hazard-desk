#!/usr/bin/env python3
"""The fixed 30-year baseline the Earthquake Globe page measures today's counts against: quakes/baseline.json.

Built once from the USGS catalog (M5+ worldwide since Dec 1, 1996, yearly CSV files as written by fetch.py into
<data dir>/m5_YYYY.csv). The page counts the current numbers live in the browser and places them on this record.
  python3 tools/quakes/baseline.py <data dir>
Contents:
 - regions: the twelve Pacific rim boxes, plus all twelve together and the whole world, each with its back-to-back
   30-day counts of M5+ quakes from Dec 1996 to the build date (sorted), for "typical" (median) and "eight in ten"
   (10th to 90th percentile);
 - years: per full year 1997 to last year, counts of M6 to 6.9, M7 to 7.9, M8+ and M7.5+, and the day of the year (0-based,
   fractional) of every M6+ and M7+ quake, so the page can count "by this date" for any day.
Rebuild about once a year; the record barely moves.
(c) 2026 Randy Barnhill. All rights reserved. Built with AI (Claude).
"""
import csv, glob, json, os, sys, bisect, datetime as dt

SEG = [('Alaska and the Aleutians', 50, 62, 165, -140), ('Kamchatka and the Kurils', 43, 58, 143, 165), ('Japan', 30, 43, 128, 148),
       ('Izu-Bonin and Marianas', 10, 30, 136, 150), ('Taiwan and the Philippines', 4, 30, 117, 130), ('Indonesia', -12, 8, 94, 131),
       ('New Guinea, Solomons, Vanuatu', -24, 0, 131, 172), ('Tonga, Kermadec, New Zealand', -50, -13, 172, -170),
       ('South America (west coast)', -47, 8, -84, -65), ('Mexico and Central America', 8, 22, -108, -77),
       ('California and Baja', 30, 40, -126, -113), ('Cascadia (N. California to B.C.)', 40, 52, -131, -121)]


def seg(lat, lon):
    for n, a, b, w, e in SEG:
        if a <= lat < b and ((w <= lon < e) if w < e else (lon >= w or lon < e)): return n
    return None


def main(d):
    ev = []
    for f in sorted(glob.glob(os.path.join(d, 'm5_*.csv'))):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            if r['type'] != 'earthquake' or not r['mag']: continue
            t = dt.datetime.strptime(r['time'][:19], '%Y-%m-%dT%H:%M:%S')
            ev.append((t, float(r['mag']), seg(float(r['latitude']), float(r['longitude']))))
    ev.sort()
    end = max(e[0] for e in ev); base0 = dt.datetime(1996, 12, 1)
    blocks = []; b = end - dt.timedelta(days=30)  # the record stops where the newest 30 days begin
    while b - dt.timedelta(days=30) >= base0: blocks.append((b - dt.timedelta(days=30), b)); b -= dt.timedelta(days=30)
    regions = []
    for name in [s[0] for s in SEG] + ['All twelve regions', 'Whole world']:
        ts = [e[0] for e in ev if (name == 'Whole world' or (name == 'All twelve regions' and e[2]) or e[2] == name)]
        h = sorted(bisect.bisect_left(ts, b) - bisect.bisect_left(ts, a) for a, b in blocks)
        box = next((list(s[1:]) for s in SEG if s[0] == name), None)
        regions.append(dict(name=name, box=box, h30=h))
    years = []
    for y in range(1997, end.year):
        Y = [e for e in ev if e[0].year == y]; y0 = dt.datetime(y, 1, 1)
        doy = lambda m: [round((e[0] - y0).total_seconds() / 86400, 2) for e in Y if e[1] >= m]
        years.append(dict(y=y, m6=sum(1 for e in Y if 6 <= e[1] < 7), m7=sum(1 for e in Y if 7 <= e[1] < 8), m8=sum(1 for e in Y if e[1] >= 8), m75=sum(1 for e in Y if e[1] >= 7.5),
                          d6=doy(6), d7=doy(7)))
    out = dict(built=end.strftime('%Y-%m-%d'), since='1996-12-01', blocks=len(blocks), total=len(ev), regions=regions, years=years)
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'quakes', 'baseline.json')
    json.dump(out, open(p, 'w'), separators=(',', ':'))
    print('wrote', p, os.path.getsize(p), 'bytes;', len(ev), 'quakes;', len(blocks), '30-day blocks;', len(years), 'full years')


if __name__ == '__main__':
    main(sys.argv[1])
