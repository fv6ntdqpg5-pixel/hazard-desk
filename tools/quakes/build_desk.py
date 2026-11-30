# Builds the Weather Desk copy of the quake report: /quakes/ on hazard-desk. (c) 2026 Randy Barnhill. All rights reserved.
import shutil, os, sys
dst = sys.argv[1]; os.makedirs(dst, exist_ok=True)
s = open('out/pacific-rim-quake-check.html', encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
rep("<title>Pacific Rim Quake Check</title>", '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>Earthquake Globe · Weather Desk</title>\n<meta name="description" content="Every earthquake of magnitude 4.5 or larger in the last 90 days on a globe you can turn, with plate boundaries and GPS ground motion. Live from the USGS.">')
rep('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
rep("fetch('map-data.json')", "fetch('/quakes/map-data.json')"); rep("fetch('land-50m.json')", "fetch('/quakes/land-50m.json')"); rep("img.src=SMALL?'earth-2k.jpg':'earth.jpg'", "img.src=SMALL?'/quakes/earth-2k.jpg':'/quakes/earth.jpg'")
# Globe first: a short page header, then the map, then the dated report as its own part.
h0 = s.index('<header>'); h1 = s.index('</header>') + len('</header>')
m0 = s.index('<section>', h1); m1 = s.index('</section>', m0) + len('</section>')
head, mapsec = s[h0:h1], s[m0:m1]
mapsec = mapsec.replace('<h2>The map</h2>', '', 1)
rhead = head.replace('<header>', '<section class="rep" style="border-top:2px solid var(--fg);padding-top:18px">', 1).replace('</header>', '</section>').replace('<h1>', '<h2 style="margin-top:6px">', 1).replace('</h1>', '</h2>', 1)
top = ('<header>\n  <p style="margin:0 0 14px"><a href="/" style="font-weight:600">&larr; Weather Desk</a></p>\n  <p class="kick">Weather Desk &middot; live from the U.S. Geological Survey</p>\n  <h1>Earthquake Globe</h1>\n'
       '  <p class="lede" style="margin-top:12px">Every earthquake of magnitude 4.5 or larger in the last 90 days, read live from the USGS catalog each time this page opens. Below the globe is a dated report on whether the Pacific Rim is more active than usual and how the ground is moving.</p>\n</header>')
s = s[:h0] + top + '\n\n' + mapsec + '\n\n' + rhead + s[h1:m0] + s[m1:]
THEME = r"""<script>/* the light or dark look chosen on the Weather Desk carries here */try{var qt=/[?&]theme=(light|dark)\b/.exec(location.search),t=qt?qt[1]:localStorage.getItem('haztheme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>"""
rep('\n<main>\n', '\n' + THEME + '\n</head><body>\n<main>\n')
s = s.rstrip() + '\n</body></html>\n'
open(os.path.join(dst, 'index.html'), 'w', encoding='utf-8').write(s)
for f in ('map-data.json', 'land-50m.json', 'earth.jpg', 'earth-2k.jpg'): shutil.copy(os.path.join('out', f), os.path.join(dst, f))
print('wrote', dst, len(s))
