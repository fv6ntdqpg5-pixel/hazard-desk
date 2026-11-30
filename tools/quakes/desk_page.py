#!/usr/bin/env python3
"""Builds the Weather Desk's Earthquake Globe page, quakes/index.html, from the report template (tools/quakes/template.html).

Everything that changes is read by the page itself when it opens: the quakes live from USGS, the 30-year record from
quakes/baseline.json (tools/quakes/baseline.py) and ground movement from quakes/ground.json (tools/quakes/ground.py,
refreshed by .github/workflows/ground.yml). No number is written into the page by hand, so it does not go stale.
  python3 tools/quakes/desk_page.py
(c) 2026 Randy Barnhill. All rights reserved. Built with AI (Claude).
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
s = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a)); s = s.replace(a, b)


def cut(a, b, new):
    """replace from the start of a up to (not including) b"""
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]


THEME = r"""<script>/* the light or dark look chosen on the Weather Desk carries here */try{var qt=/[?&]theme=(light|dark)\b/.exec(location.search),t=qt?qt[1]:localStorage.getItem('haztheme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>"""
rep("<title>Pacific Rim Quake Check</title>", '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>Earthquake Globe · Weather Desk</title>\n<meta name="description" content="Every earthquake of magnitude 4.5 or larger in the last 90 days on a globe you can turn, how busy the Pacific rim is against 30 years of records, and how the ground is moving. Live from the USGS.">')
rep('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
rep("fetch('map-data.json')", "fetch('/quakes/map-data.json')"); rep("fetch('land-50m.json')", "fetch('/quakes/land-50m.json')")
rep("img.src=SMALL?'earth-2k.jpg':'earth.jpg'", "img.src=SMALL?'/quakes/earth-2k.jpg':'/quakes/earth.jpg'")
rep('\n<main>\n', '\n' + THEME + '\n</head><body>\n<main>\n')
cut('<header>', '</header>', '''<header>
  <p style="margin:0 0 14px"><a href="/" style="font-weight:600">&larr; Weather Desk</a></p>
  <p class="kick">Weather Desk &middot; live from the U.S. Geological Survey</p>
  <h1>Earthquake Globe</h1>
  <p class="lede" style="margin-top:12px">Every earthquake of magnitude 4.5 or larger in the last 90 days, read from the USGS catalog each time this page opens. Below the globe: how busy the Pacific rim is right now against 30 years of records, and how GPS stations show the ground moving.</p>
''')
rep('<section>\n  <h2>The map</h2>', '<section>')

NEW = '''<section>
  <h2>Right now, against 30 years of records</h2>
  <p class="small" id="nowWhen">Counting from the USGS catalog&hellip;</p>
  <ul id="nowList"></ul>
  <p class="note"><b>Limits.</b> None of this predicts an earthquake. A busy month does not mean a big quake is coming, and a quiet one does not mean the danger is lower; a fault that has been quiet can be storing strain.</p>
</section>

<section>
  <h2>Each stretch of the rim against its own history</h2>
  <p>The Pacific rim is split here into twelve regions. For each, the blue dot is the number of magnitude 5+ quakes in the last 30 days. The grey bar is where that region&rsquo;s 30-day count falls eight times out of ten, and the dark tick is its typical value, both from the <span class="bBlocks">364</span> back-to-back 30-day periods from December 1996 to <span class="bBuilt"></span>.</p>
  <div class="fig"><div class="figwrap" id="segs"></div>
  <p class="cap">A dot inside the grey bar is an ordinary month for that region; a dot to the right of it (marked &#9650;) is a busy one. Hover or tap a row for the numbers.</p></div>
  <details><summary>Table of these numbers</summary>
  <div class="tw"><table><thead><tr><th>Region</th><th class="n">M5+ last 30 days</th><th class="n">Typical</th><th class="n">8 in 10 fall in</th><th>Compared with its record</th></tr></thead><tbody id="segTab"></tbody></table></div></details>
</section>

<section>
  <h2>Is this year unusual?</h2>
  <p id="yearsTxt">Quakes of magnitude 7 or larger, worldwide, per year.</p>
  <div class="fig"><div class="figwrap" id="years"></div><p class="cap">The current year&rsquo;s bar is hatched because the year is not over.</p></div>
</section>

<section>
  <h2>Every magnitude 6+ quake in the last 30 days</h2>
  <div class="tw"><table><thead><tr><th>When (UTC)</th><th class="n">Mag.</th><th>Where</th><th class="n">Depth, km</th><th>Region here</th></tr></thead><tbody id="m6Tab"><tr><td colspan="5">Loading&hellip;</td></tr></tbody></table></div>
  <p class="small" id="m6Txt"></p>
  <h3>Why distance and depth matter</h3>
  <p>USGS describes a large quake as raising the chance of more quakes within about two to three lengths of the fault that broke, which for a magnitude 7 is on the order of 100 to 200 km. A USGS study of every magnitude 7+ quake over 30 years (Parsons and Velasco, 2011) found small tremors set off around the world as the waves passed, but no rise in magnitude 5+ quakes far from the mainshock. Quakes thousands of kilometers apart in the same week are, on that evidence, not set off by one another.</p>
</section>

<section>
  <h2>How the ground is moving</h2>
  <p>Earthquakes are the moments a fault slips. Between them, GPS stations fixed to the ground record the slow motion to within a few millimeters. These records come from the Nevada Geodetic Laboratory, which processes stations worldwide every day; its data arrives about two weeks after the day it measures. This section is refreshed on the 1st of each month, and every day for 30 days after any quake of magnitude 8.0 or larger. <span id="gWhen"></span></p>

  <h3>California: the coast sliding past the desert</h3>
  <p>Vandenberg, on the coast, measured against Goldstone in the Mojave. The two sit on opposite sides of the San Andreas fault system. <span id="vgTxt"></span> The small step in July 2019 is the Ridgecrest earthquakes (magnitude 6.4 and 7.1, about 75 km from Goldstone).</p>
  <div class="fig"><div class="legend"><span><i style="background:var(--s1)"></i>North</span><span><i class="dash"></i>East (negative is west)</span></div><div class="figwrap" id="vg"></div><p class="cap" id="vgCap">Position of Vandenberg relative to Goldstone, millimeters, weekly middle values.</p></div>

  <h3>Cascadia: the coast being squeezed inland</h3>
  <p>Victoria, British Columbia, measured against Penticton in the interior. <span id="adTxt"></span></p>
  <div class="fig"><div class="legend"><span><i style="background:var(--s1)"></i>North</span><span><i class="dash"></i>East</span></div><div class="figwrap" id="ad"></div><p class="cap" id="adCap">Position of Victoria (ALBH) relative to Penticton (DRAO), millimeters, weekly middle values.</p></div>

  <h3>Big quakes and the ground near them</h3>
  <p>For every quake of magnitude 8.0 or larger in the past year, the up to three nearest GPS stations within 1,000 km, and how far each moved: the middle position of the 14 days after the quake minus the 14 days before. The July 2026 magnitude 7.3 off Chiapas is kept as a worked example.</p>
  <div id="evs"></div>

  <h3>Station speeds around the North Pacific</h3>
  <p>Each station&rsquo;s steady motion over its last six years, measured against the stable interior of North America.</p>
  <div class="tw"><table><thead><tr><th>Station</th><th>Where</th><th class="n">Speed, mm/yr</th><th>Toward</th><th class="n">Up or down, mm/yr</th></tr></thead><tbody id="gTab"></tbody></table></div>
</section>

'''
cut('<section>\n  <h2>What the record shows</h2>', '<section>\n  <h2>How this was done', NEW)
rep("every quake of magnitude 5 or larger worldwide from December 1996, {{TOTAL}} events.", "every quake of magnitude 5 or larger worldwide from December 1996 (<span class=\"bTotal\"></span> events to <span class=\"bBuilt\"></span>) for the record, and the live catalog for everything since.")
rep("Recent quakes can still be revised by USGS; this week's magnitudes and depths may change.", "Recent quakes can still be revised by USGS; the newest magnitudes and depths may change.")
rep("<b>GPS speeds.</b> The middle value of all one-year position changes over the last six years, a simplified form of the laboratory's own method.",
    "<b>GPS speeds.</b> The middle value of all one-year position changes over the last six years, a simplified form of the laboratory's own method. Stations near a big quake are picked by distance alone.")
rep("<b>Not done.</b> No strain or stress calculation, no fault-by-fault slip budget, no forecast.", "<b>Wording.</b> &ldquo;Busier than usual&rdquo; means above the range that eight in ten past 30-day periods fall in; &ldquo;quieter than usual&rdquo; means below it. These words follow the numbers by that fixed rule.</li>\n    <li><b>Not done.</b> No strain or stress calculation, no fault-by-fault slip budget, no forecast.")
rep("Prepared by Randy Barnhill, founder of Barnhill Industrial Group, with Claude (AI): the data pulls, calculations and charts were done by AI at his direction.",
    "Built by Randy Barnhill, founder of Barnhill Industrial Group, with Claude (AI): the data pulls, calculations and charts are done by AI at his direction.")

# ---- script: data loaded at run time instead of written in
rep('const D={{DATA}};', 'let D=null;')
OLD_DRAW = s[s.index("function draw(){['segs'"):s.index("/* ---- The map:")]
LIVE = r"""const U='https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventtype=earthquake&orderby=time';
window.QK=fetch(U+'&minmagnitude=4.5&starttime='+new Date(Date.now()-90*864e5).toISOString().slice(0,19)).then(r=>{if(!r.ok)throw 0;return r.json()});
const YR=new Date().getUTCFullYear();
const QY=fetch(U+'&minmagnitude=6&starttime='+YR+'-01-01').then(r=>{if(!r.ok)throw 0;return r.json()});
const getJ=u=>fetch(u).then(r=>{if(!r.ok)throw 0;return r.json()});
const esc=t=>String(t==null?'':t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
function pct(xs,p){const k=(xs.length-1)*p,f=Math.floor(k),c=Math.min(f+1,xs.length-1);return xs[f]+(xs[c]-xs[f])*(k-f)}
const med=xs=>pct(xs,.5),r1=v=>Math.round(v*10)/10;
function segOf(B,lat,lon){for(const r of B.regions){if(!r.box)continue;const[a,b,w,e]=r.box;if(a<=lat&&lat<b&&((w<e)?(w<=lon&&lon<e):(lon>=w||lon<e)))return r.name}return null}
const word=(c,p10,p90)=>c>p90?'busier than usual':c<p10?'quieter than usual':'within its usual range';
const COMP=['north','north-northeast','northeast','east-northeast','east','east-southeast','southeast','south-southeast','south','south-southwest','southwest','west-southwest','west','west-northwest','northwest','north-northwest'];
const comp=h=>COMP[Math.round(h/22.5)%16];
const fUTC=ms=>new Date(ms).toUTCString().replace(/^\w+, /,'').replace(/:\d\d GMT/,'').replace(/ (\d{4}) /,' ');
const fDay=s=>new Date(s+'T00:00:00Z').toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric',timeZone:'UTC'});
const yrDate=y=>{const d=new Date(Date.UTC(Math.floor(y),0,1)+(y-Math.floor(y))*365.25*864e5);return d.toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'})};
document.querySelectorAll('.bBlocks').forEach(e=>e.textContent='');
Promise.all([getJ('/quakes/baseline.json'),window.QK,QY.catch(()=>null)]).then(([B,Q,Y])=>{
  document.querySelectorAll('.bBuilt').forEach(e=>e.textContent=fDay(B.built));document.querySelectorAll('.bTotal').forEach(e=>e.textContent=B.total.toLocaleString());
  document.querySelectorAll('.bBlocks').forEach(e=>e.textContent=B.blocks);
  const now=Date.now(),q30=Q.features.filter(f=>f.properties.mag>=5&&now-f.properties.time<=30*864e5);
  const segs=B.regions.map(r=>{const c=r.name==='Whole world'?q30.length:r.name==='All twelve regions'?q30.filter(f=>segOf(B,f.geometry.coordinates[1],f.geometry.coordinates[0])).length:q30.filter(f=>segOf(B,f.geometry.coordinates[1],f.geometry.coordinates[0])===r.name).length;
    const h=r.h30,below=h.filter(v=>v<c).length;return {name:r.name,c30:c,med30:r1(med(h)),p10:Math.round(pct(h,.1)),p90:Math.round(pct(h,.9)),rank:Math.round(100*below/h.length)}});
  const world=segs.find(x=>x.name==='Whole world'),rim=segs.find(x=>x.name==='All twelve regions'),twelve=segs.filter(x=>x!==world&&x!==rim);
  document.getElementById('nowWhen').textContent='Counted at '+fUTC(now)+' UTC from the live USGS catalog, against the record from December 1996 to '+fDay(B.built)+'.';
  const L=[];
  L.push(`<li><b>The whole world is ${word(world.c30,world.p10,world.p90)}.</b> ${world.c30} quakes of magnitude 5 or larger in the last 30 days. A typical 30 days has ${world.med30}; eight in ten fall between ${world.p10} and ${world.p90}. This one is above ${world.rank}% of the ${B.blocks} 30-day periods on record.</li>`);
  L.push(`<li><b>The Pacific rim as a whole is ${word(rim.c30,rim.p10,rim.p90)}.</b> ${rim.c30} magnitude 5+ quakes in the twelve regions below, against a typical ${rim.med30} (eight in ten: ${rim.p10} to ${rim.p90}).</li>`);
  const busy=twelve.filter(x=>x.c30>x.p90),quiet=twelve.filter(x=>x.c30<x.p10);
  L.push(`<li><b>${busy.length?busy.length+' of the twelve regions '+(busy.length===1?'is':'are')+' busier than usual':'None of the twelve regions is busier than usual'}${busy.length?': '+busy.map(x=>esc(x.name)+' ('+x.c30+', usually '+x.med30+')').join('; '):''}.</b>${quiet.length?' '+quiet.length+' '+(quiet.length===1?'is':'are')+' quieter than usual.':''} A rim-wide surge would lift most regions together.</li>`);
  let ys=null;
  if(Y){const doy=(now-Date.UTC(YR,0,1))/864e5,m7=Y.features.filter(f=>f.properties.mag>=7).length,m6=Y.features.length,
    by7=B.years.map(y=>y.d7.filter(d=>d<=doy).length).sort((a,b)=>a-b),by6=B.years.map(y=>y.d6.filter(d=>d<=doy).length).sort((a,b)=>a-b);
    L.push(`<li><b>${YR} so far: ${m7} quake${m7===1?'':'s'} of magnitude 7 or larger</b>, against a middle value of ${med(by7)} by this date in ${B.years[0].y} to ${B.years[B.years.length-1].y} (range ${by7[0]} to ${by7[by7.length-1]}). Magnitude 6 or larger: ${m6}, middle value ${med(by6)} (range ${by6[0]} to ${by6[by6.length-1]}).</li>`);
    const c={y:YR,m6:Y.features.filter(f=>f.properties.mag<7).length,m7:Y.features.filter(f=>f.properties.mag>=7&&f.properties.mag<8).length,m8:Y.features.filter(f=>f.properties.mag>=8).length};
    ys=B.years.map(y=>({y:y.y,m6:y.m6,m7:y.m7,m8:y.m8})).concat([c]);
    const full=B.years,avg7=full.reduce((a,y)=>a+y.m7+y.m8,0)/full.length,avg6=full.reduce((a,y)=>a+y.m6,0)/full.length,m8t=full.reduce((a,y)=>a+y.m8,0);
    document.getElementById('yearsTxt').textContent=`Quakes of magnitude 7 or larger, worldwide, per year. Over the ${full.length} full years from ${full[0].y} the average is ${avg7.toFixed(1)} a year, with ${Math.round(avg6)} a year between magnitude 6 and 6.9, and ${m8t} of magnitude 8 or larger in all. ${YR} so far: ${c.m8?c.m8+' of magnitude 8 or larger':'none of magnitude 8 or larger'}.`}
  else L.push('<li>The count for this year could not be read from USGS just now.</li>');
  document.getElementById('nowList').innerHTML=L.join('');
  document.getElementById('segTab').innerHTML=twelve.concat([rim,world]).map(x=>`<tr><td>${esc(x.name)}</td><td class="n">${x.c30}</td><td class="n">${x.med30}</td><td class="n">${x.p10} to ${x.p90}</td><td>${word(x.c30,x.p10,x.p90)}</td></tr>`).join('');
  const m6=Q.features.filter(f=>f.properties.mag>=6&&now-f.properties.time<=30*864e5).sort((a,b)=>b.properties.time-a.properties.time);
  document.getElementById('m6Tab').innerHTML=m6.map(f=>{const p=f.properties,g=f.geometry.coordinates;return `<tr><td>${fUTC(p.time)}</td><td class="n">${p.mag.toFixed(1)}</td><td>${esc(p.place)}</td><td class="n">${Math.round(g[2])}</td><td>${esc(segOf(B,g[1],g[0])||'not on the rim')}</td></tr>`}).join('')||'<tr><td colspan="5">None in the last 30 days.</td></tr>';
  const w6=B.years.reduce((a,y)=>a+y.m6+y.m7+y.m8,0)/B.years.length*30/365.25;
  document.getElementById('m6Txt').textContent=`The world had ${m6.length} of these in the last 30 days; the record works out to about ${w6.toFixed(0)} per 30 days.`;
  D=Object.assign(D||{},{segs:twelve,yearly:ys});draw();
}).catch(()=>{document.getElementById('nowWhen').textContent='The USGS catalog could not be reached just now, so the live counts are not shown. Reload the page to try again.';document.getElementById('m6Tab').innerHTML='<tr><td colspan="5">Not available right now.</td></tr>'});
getJ('/quakes/ground.json').then(G=>{
  document.getElementById('gWhen').textContent='Last refreshed '+fDay(G.built.slice(0,10))+', with station data to '+yrDate(G.gps_end)+'.';
  const vg=G.pairs['VNDP-GOLD'],ad=G.pairs['ALBH-DRAO'];
  document.getElementById('vgTxt').textContent=`Since ${Math.floor(vg.first)} the coast station has moved ${vg.total_m.toFixed(2)} meters toward the ${comp(vg.heading)} relative to the desert one, at a steady ${vg.speed.toFixed(1)} mm a year.`;
  document.getElementById('vgCap').textContent=`Position of Vandenberg relative to Goldstone, millimeters, weekly middle values, ${Math.floor(vg.first)} to ${yrDate(vg.last)}.`;
  document.getElementById('adTxt').textContent=`The coast station moves ${ad.speed.toFixed(1)} mm a year toward the ${comp(ad.heading)} relative to the interior, the direction the offshore plate pushes.`;
  document.getElementById('adCap').textContent=`Position of Victoria (ALBH) relative to Penticton (DRAO), millimeters, weekly middle values, ${Math.floor(ad.first)} to ${yrDate(ad.last)}.`;
  document.getElementById('gTab').innerHTML=G.stations.map(t=>`<tr><td>${esc(t.id)}</td><td>${esc(t.info)}</td><td class="n">${t.speed!=null?t.speed.toFixed(1):'&ndash;'}</td><td>${t.heading!=null?comp(t.heading):'&ndash;'}</td><td class="n">${t.up!=null?(t.up>=0?'+':'')+t.up.toFixed(1):'&ndash;'}</td></tr>`).join('');
  const evs=document.getElementById('evs');let h='';
  G.events.forEach((e,i)=>{const when=fDay(e.t.slice(0,10));
    h+=`<div class="evq"><h4>Magnitude ${e.mag.toFixed(1)}, ${esc(e.place)}, ${when}${e.example?' (worked example)':''}</h4>`;
    if(!e.blocks.length)h+='<p class="small">No GPS station within 1,000 km has reported recently enough to show this quake.</p>';
    e.blocks.forEach((b,j)=>{h+=`<p>Station <b>${esc(b.station)}</b>${b.km?', '+b.km.toLocaleString()+' km away':''}: `+(b.step?`moved ${Math.abs(b.step.north).toFixed(1)} mm ${b.step.north<0?'south':'north'} and ${Math.abs(b.step.east).toFixed(1)} mm ${b.step.east<0?'west':'east'}; its day-to-day scatter before the quake was about ${b.step.scatter.toFixed(1)} mm.`:'its data does not reach two weeks past the quake yet (latest day '+esc(b.last)+'); the move will show once it does.')+`</p><div class="fig"><div class="legend"><span><i style="background:var(--s1)"></i>North</span><span><i class="dash"></i>East</span></div><div class="figwrap" id="ev${i}_${j}"></div><p class="cap">${esc(b.station)} daily position, millimeters, against its middle position in the 14 days before the quake. The dotted line is the quake day.</p></div>`});
    h+='</div>'});
  evs.innerHTML=h;D=Object.assign(D||{},{vg:vg.weekly,ad:ad.weekly,events:G.events});draw();
  if(window.setStations)window.setStations(G.stations);
}).catch(()=>{document.getElementById('gWhen').textContent='The ground-movement data could not be loaded just now.'});
function draw(){if(!D)return;
  if(D.segs){document.getElementById('segs').innerHTML='';segChart()}
  if(D.yearly){document.getElementById('years').innerHTML='';yearChart()}
  if(D.vg){['vg','ad'].forEach(i=>document.getElementById(i).innerHTML='');
    const yt=(a,b)=>{const o=[];for(let v=a;v<=b;v+=5)o.push([v,v]);return o};
    lineChart('vg',D.vg.map(d=>[d[0],d[2],d[1]]),{label:'Vandenberg relative to Goldstone, north and east, weekly.',step:200,ticks:yt(2000,2025),names:['North','East'],fmt:d=>ym(d[0]),x0:2000,x1:Math.ceil(D.vg[D.vg.length-1][0]+.05)});
    lineChart('ad',D.ad.map(d=>[d[0],d[2],d[1]]),{label:'Victoria relative to Penticton, north and east, weekly.',step:25,ticks:yt(2005,2025),names:['North','East'],fmt:d=>ym(d[0]),x0:2005,x1:Math.ceil(D.ad[D.ad.length-1][0]+.05)});
    D.events.forEach((e,i)=>e.blocks.forEach((b,j)=>{const id='ev'+i+'_'+j,w=document.getElementById(id);if(!w)return;w.innerHTML='';const x1=Math.max(30,b.daily[b.daily.length-1][0]+2);
      const tk=[];for(let v=-45;v<=x1;v+=(x1>150?60:15))tk.push([v,v===0?'quake':(v>0?'+':'')+v+' d']);
      lineChart(id,b.daily.map(d=>[d[0],d[1],d[2],d[3]]),{label:b.station+' daily position around the quake.',step:b.daily.some(d=>Math.abs(d[1])>60||Math.abs(d[2])>60)?50:5,h:220,ticks:tk,names:['North','East'],fmt:d=>String(d[3]).replace(/^(\d\d)([A-Z]{3})(\d\d)$/,(m,y,a,dd)=>a[0]+a.slice(1).toLowerCase()+' '+(+dd)+', 20'+y),x0:-45,x1:x1,mark:[0,'quake']})}))}}
let rw=innerWidth;addEventListener('resize',()=>{if(Math.abs(innerWidth-rw)>40){rw=innerWidth;draw()}});
"""
s = s.replace(OLD_DRAW, LIVE)
# year chart: the last bar is the current year, labelled by its year
rep("last?'2026 so far':d.y", "last?d.y+' so far':d.y")
# the globe uses the shared live fetch and the current station motions
rep("fetch('https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventtype=earthquake&minmagnitude=4.5&orderby=time&starttime='+t).then(r=>{if(!r.ok)throw 0;return r.json()})", "window.QK")
s = s.rstrip() + '\n</body></html>\n'
s = s.replace('.legend{', '.evq h4{margin:22px 0 4px;font-size:1rem}\n.legend{', 1)
open(os.path.join(ROOT, 'quakes', 'index.html'), 'w', encoding='utf-8').write(s)
print('wrote quakes/index.html', len(s))
