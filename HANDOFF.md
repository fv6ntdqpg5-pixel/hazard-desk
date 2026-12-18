# Weather Desk (formerly Hazard Desk): handoff

**Read this first in any new chat.** It is the current picture of the site, the rules it runs by, the decisions behind it,
and what is still open. Last updated **November 11, 2026**. Update the "Decisions" and "Open list" sections whenever
something ships (Randy, Oct 24: "Let's periodically update the handoff notes"). README.md covers the North America page's
feeds in detail; this file covers everything, including the World view.

© 2026 Randy Barnhill. All rights reserved.

---

## Open work (read before changing anything; keep it current)

More than one Claude works on Randy's sites (the Claude app and Claude Duet), and they cannot message each other. This
list is how they stay out of each other's way. Rules, agreed with Randy on Nov 19, 2026:
- **Before you change this site:** read this list. If a line covers what you are about to touch, stop and ask Randy.
- **When you start work:** add a line (what, which branch, who, date). **When it is live or dropped:** remove the line.
- **Every change goes on a preview first and goes live only on Randy's "Go".** One agent at a time on this site.

In flight now:
- **Research branch `probe-nws`:** never merge; Randy may delete it in GitHub.

---

## 1. Who and what

- **Owner:** Randy Barnhill, engineering technician (never "engineer"), Nokomis, FL. Built openly with AI (Claude); say so.
- **Site:** https://hazard-desk.vercel.app, repo `fv6ntdqpg5-pixel/hazard-desk` (public), Vercel project `hazard-desk`
  (team `fv6ntdqpg5-pixels-projects`, Vercel Pro).
- **Two pages:**
  - `/` **North America Hazard Desk** (the default; opens first). Hurricanes, tornado/severe/flood warnings, radar,
    SPC/WPC outlooks, fire weather, snow, earthquakes, volcanoes. Live feeds read in the browser.
  - `/world.html` **World Hazard Desk** (an option, via the North America | World toggle under the title). Live Oct 24.
- **Sister desks** (cross-linked by the BDK nav block between `<!--BDK-->` and `<!--/BDK-->`): The Wire & Ledger
  (`global-unrest-desk`), Global Outbreak Desk, Earth Desk (`the-ledger-of-the-earth`), Overhead Now.

## 2. Standing rules (Randy's)

1. **Bad data is no data.** Real agency data only; label gaps as gaps; never invent or "illustrate."
2. **Preview before live** for anything visible: push a branch, Vercel builds
   `hazard-desk-git-<branch>-fv6ntdqpg5-pixels-projects.vercel.app`; merge to `main` only after Randy says "Go".
3. **Ask where the gaps are before building.**
4. **Commits** as `Randy Barnhill <279122844+fv6ntdqpg5-pixel@users.noreply.github.com>` with the Claude co-author trailer.
5. Footer `© 2026 Randy Barnhill. All rights reserved. Built with AI.`; proprietary `LICENSE`.
6. "Not an official warning service" stays on both pages.

## 3. How it is built

- Plain files. Edit `page.html` (North America) or `world_page.html` (World), then `python3 build_site.py`, which writes
  `index.html` and `world.html` (both generated; never edit by hand). `world.html` reuses page.html's stylesheet and BDK block.
- `tools/check.sh` (pre-push hook) rebuilds and **fails if index.html is out of date**, then runs `tools/sitecheck.mjs`.
  Commit the rebuilt files before running it, or it reverts index.html.
- `.github/workflows/site-check.yml` runs the site check on a schedule.
- **World map engine** is borrowed from the Outbreak Desk: Mercator-like `proj()` (y × 0.86), `world-countries.js`
  (Natural Earth borders), pan/pinch/wheel zoom, wrap-around drawing (`wrapDraw`).

### World view data

| Layer / panel | Source | Read where |
|---|---|---|
| Tropical storms (track observed/forecast, 60/90/120 km/h wind zones, alert level) | GDACS (UN/EC), tracks from JTWC/NHC | `/api/world` |
| Floods (Orange/Red only), volcano alerts | GDACS | `/api/world` |
| Wildfires (~5,000 ha and up, burned area) | EU GWIS via GDACS `WF` (paged, up to 300) | `/api/world` |
| Erupting volcanoes | Smithsonian GVP WFS, `ContinuingEruption='True'` | `/api/world` |
| US volcano alert levels | USGS HANS `getElevatedVolcanoes` (coords from GVP Holocene layer) | `/api/world` |
| Tsunami messages | NOAA tsunami.gov Atom feeds PAAQ (Palmer) + PHEB (Honolulu) and bulletin text | `/api/world` |
| Space weather (R/S/G scales, 3-day outlook, Kp, NOAA messages 48 h), aurora oval (≥10%) | NOAA SWPC JSON products | `/api/world` |
| Giant calderas panel | USGS `getMonitoredVolcanoes` (Yellowstone, Long Valley), GeoNet VAL (Taupō), INGV FDSN quakes 7 d within 0.1° (Campi Flegrei), GVP continuing eruption (Aira/Sakurajima). Toba and Valles: no feed, says so | `/api/world` |
| Earthquakes M4.5+ 7 days | USGS `4.5_week.geojson` | browser |
| Sea temperature (Temperature / Vs. normal) | NASA GIBS WMS, GHRSST MUR L4, date today−1 with fallback to −4 | browser |

`api/world.js` (CommonJS) caches at the edge 5 min (`s-maxage=300, stale-while-revalidate=900`) and retries each feed
once on a timeout/5xx/429 (GDACS occasionally drops one of several parallel calls). The caldera eruption facts in
`CALDERAS` are fixed history checked against USGS (Yellowstone 2.1 Ma / 2,450 km³; Long Valley ~760 ka; Valles ~1.25 Ma;
Taupō most recent supereruption ~1,130 km³), INGV (Campi Flegrei uplift since 2005) and Smithsonian/Wikipedia (Toba ~74 ka,
Aira ~30 ka, Campanian Ignimbrite ~39 ka).

## 4. Decisions

| Date | Decision | Why |
|---|---|---|
| Oct 24 | World view as a separate page; North America stays the default, World is the option | Randy: "NA is the default"; NA projection and NA-only layers (radar, NWS warnings, outlooks) untouched |
| Oct 24 | World page states coverage is thinner than NA (no free worldwide warnings/radar/outlooks) | Honesty about gaps |
| Oct 24 | Storm winds shown in km/h and mph; GDACS text shown as published | US audience; don't reword agency text |
| Oct 24 | Finished tsunami messages labeled "Final"; only non-final Warning/Advisory/Watch/Threat within 24 h counts as active (red banner + pulsing ring) | An old cancelled message read "Warning" |
| Oct 24 | Group 2 live: wildfires, space weather + aurora button, giant caldera panel | Randy "Go" 5:20 pm |
| Oct 24 | Calderas panel includes VEI 7 systems, labeled as such; "none of these is a forecast" | Only Yellowstone, Toba, Taupō had VEI 8 |
| Oct 24 | Wildfires from GDACS (no key); NASA FIRMS detections not added | FIRMS needs a free key Randy would add in Vercel; offered as an option |

## 4b. "Your spot" (LIVE Nov 11, 2026 on Randy's Go)

- Randy, Nov 11: focus on the Hazard Desk next. Location first ("if a hurricane is coming that person wants to know
  everything about it"); the page stays continent-wide by default and people zoom in.
- `#spot` panel between the tornado banner and "Right now". Set a spot three ways: device location, town search, or tap
  the map. Stored in localStorage `hazdesk.spot` {lat, lon (2 decimals), name, cc}; never sent anywhere.
- Town search runs on `places.js` (20,388 places: all US and Canadian GeoNames places of 1,000+, Mexico and the
  Caribbean/Central America at 5,000+), loaded only on first use. Built by `tools/build_places.mjs` from the npm package
  all-the-cities 3.1.0 (GeoNames, CC BY 4.0; credited in the footer). No geocoding service is called.
- The panel (`renderSpot`) uses only feeds the page already reads: warnings covering the point and warnings within about
  40 miles (`distPolys`, with a projected arrival time from the warning's own motion, `etaAt`); every active storm with
  distance and bearing, cone in/out, closest forecast approach, the forecast track as a table of distances, wind-field
  reach on the reader's side, NHC watch and hazard text; SPC/WPC outlook for three days (`cityRisks`); quakes within
  300 km; elevated volcanoes within 500 km.
- Honesty rules built in: in snapshot mode it says it cannot tell what is in effect now; if the warning feed is stale it
  says so; outside the US it says NWS warnings stop at the border and links ECCC or SMN.
- Known gaps: (1) live storms carry wind radii and NHC watch/hazard text only when the saved snapshot holds the same
  advisory, so on a new storm those lines are absent; reading them live from NHC is the next step. (2) No ZIP code
  search yet. (3) River flood and marine warnings are not in the mapped set. (4) Tested against the saved snapshot with
  the clock set back; not yet seen with live feeds (the workspace cannot reach them) or on a real phone.

## 4b3. "Rain", not "rain or snow", when it is too warm for snow (LIVE Dec 18, 2026 on Randy's "Go")
Randy, Dec 18, 2026, looking at his Nokomis FL forecast (60 to 80 degrees, every line saying "chance of rain or snow"): "Notice anything weird about the nokomis weather?" / "Snow" / "Go".
- `prWord(minF, text)` in page.html returns "rain" only when the coldest temperature in the period is above 40 F and the forecast wording has none of: snow, sleet, flurr, wintry, freez, ice, icy, blizzard, graupel. Colder, wintry or unknown temperature keeps "rain or snow".
- Used in: the hourly table's row label (coldest of the 24 hours), each day in Next 7 days (colder of the day high and night low), the summary bar's "next 6 hours" line, and the Canadian and worldwide (Open-Meteo) versions via `c2f()`.
- Checked Dec 18 with live forecasts: Nokomis reads "Rain" everywhere; Delafield WI still reads "Rain or snow". tools/check.sh passed.
- Note: tools/check.sh restores an uncommitted index.html, so run build_site.py and commit index.html before the check.
- Not changed (offered, Randy picked only snow): each day still shows the higher of the day and night rain chance beside the daytime wording, so "Slight Chance Rain Showers · 50%" can appear when the 50% is that night's.

## 4b2. Your spot above the map on phones (LIVE Dec 11, 2026 on Randy's "Go")
Randy, Dec 11, 2026: "This should be at the top of the weather page with the map below it / Want to make sure when people open the page they have temp and forecast."
- What changed (page.html CSS only): under 1040px, `.desks{display:contents}` lets Your spot (`.desks>.spot`, order 0) come before the map (`.mapcol`, order 1); the rest of the desks follow (order 2). The `.wbar` summary bar is hidden there because it repeated Your spot.
- Desktop (1040px and up) is unchanged: map left, Your spot top right.
- New visitors with no spot saved see the "Set your location" box first, then the map.
- Checked: phone, 800px tablet and desktop with Delafield saved; no page errors; tools/check.sh passed.
- Still open: nothing.

## 4c. One world map, map-first dark layout, renamed Weather Desk (LIVE Nov 11, 2026 on Randy's Go)

- Randy, Nov 11: "The map is still a little weak. Thinking just a global map, no reason for the switch." He chose a flat
  map over a globe (county-level accuracy, radar and warning outlines).
- `page.html` is now the only page. `world_page.html` and `world.html` are deleted; `vercel.json` forwards `/world.html`
  and `/world` to `/`. `build_site.py` builds `index.html` only. Randy, Nov 11: "Change it to weather instead of hazard desk." Title, H1 and this site's nav label are now
  "Weather Desk". The other desks' nav bars still say "North America Hazard Desk"; change them when this goes live.
  The address is still hazard-desk.vercel.app.
- Map engine: the North America engine, with the projection changed from Lambert azimuthal to Mercator (`proj`, `inv`,
  x measured east from 100°W so North America is mid-sheet). The world repeats every `TAU` in x: `copies()` draws each
  layer on up to three side-by-side copies, `sx()` puts a point on the copy nearest the view center, `ringPath` and
  `linePts` keep shapes in one piece across the date line, `hitPath` tests taps on every copy. World land comes from
  `world-countries.js` (skipping countries the detailed `basemap.js` already draws, `BM_HAS`).
- World layers ported from the World page: `drawWorld`, `wHtml` (pop-ups), `worldDeskHtml` and `spaceDeskHtml` (two new
  tabs: World, Space & supervolcanoes), world items in "Right now", tsunami banner, sea temperature (`sstLoad`, asked in
  two pieces when the view crosses the date line). `wStorms()` drops a GDACS storm the Hurricane Center already covers;
  `wQuakes()` drops world-feed quakes inside the North America feed's box. "Your spot" now also lists quakes and GDACS
  storms worldwide.
- Views: North America (default; a set spot opens on the spot), World, then the regional views as before.
- **Bug found and fixed in `api/world.js`:** every tsunami bulletin's header names the "TSUNAMI WARNING CENTER", and
  the parser read that as a warning. A no-threat information statement (M4.6 near Puerto Rico, Nov 8) was labeled
  "Warning" and would have raised the red tsunami banner for 24 hours. The center's name no longer counts, and "there
  is no tsunami threat" now marks a message final. Put live on its own Nov 11 (section 4d).
- Tested with the saved North America snapshot and a saved copy of the live `/api/world` answer. Not yet seen with live
  North America feeds (radar, warnings) on the new projection: the workspace cannot reach them.
- Step 2 (built on the same branch, Nov 11): Randy on the step-1 preview: "Having trouble moving the map up." The map sat
  under four rows of controls and, being nearly screen-wide, took every finger drag, so the page was hard to scroll.
  Now the map is the first thing after the header; View stays as one row under it; layer chips, outlook day and sea
  temperature fold into "Layers and outlook day"; the legend folds into "Map key" (open on wide screens). On a phone the
  map is `min(66vh,130vw)` tall so part of the page always shows for scrolling; a full-screen button (`#zfull`,
  `setFull`, Escape closes) fills the screen. "Your spot", "Right now" and the desks follow the map (beside it on wide
  screens). One dark look for everyone; the light theme is removed.
- Randy's screenshot of the step-1 preview showed live radar drawing on the new projection over Tennessee and Alabama.
## 4d. Tsunami label fix (LIVE Nov 11, 2026 on Randy's "Go on the tsunami fix")

- `api/world.js`: every tsunami bulletin's header names the issuing "TSUNAMI WARNING CENTER", and the parser read that
  as a warning. A no-threat information statement (M4.6 near Puerto Rico, Nov 8) was labeled "Warning" and would have
  raised the red tsunami banner for 24 hours. The center's name no longer counts, and "there is no tsunami threat" now
  marks a message final. Put live on its own, ahead of the one-map work.

## 4e. Live Hurricane Center details (LIVE Nov 11, 2026 on Randy's Go)

- Gap being closed: live storms carried wind radii and the Hurricane Center's watch and hazard text only when the saved
  snapshot held the same advisory, so a new storm showed a track and cone and nothing else.
- `api/storms.js` (server side, cached 3 min): reads NHC `CurrentStorms.json`, then each storm's Public Advisory (TCP)
  and Forecast/Advisory (TCM) from the URLs that file gives (nhc.noaa.gov only). Returns headline, location line, mph,
  movement, the watches/warnings, hazards and discussion sections as issued (paragraphs kept), wind radii now, every
  forecast point with its own wind radii, dissipation time and next advisory time. `?raw=1` adds the raw text for
  debugging. Nothing is computed there.
- Real-text lesson: NHC pads blank lines with a space, so sections never ended until `productText` strips trailing
  spaces. Covered by `tools/test_storms.js` (run by `tools/check.sh`) against Pena advisory 22 saved as issued in
  `tools/fixtures/` and Rachel advisory 29 in `raw/`.
- Page: `loadNhc`, `applyNhc`, `mergeNhc` join the details to the map service's storms by bin number (a storm in the
  advisory list but not yet in the map service is shown without a cone). The storm list's own position and strength
  win, since an intermediate advisory can be newer than the forecast.
- "Your spot" storm block: NHC headline, a "Winds at your spot" column from each forecast point's wind radii
  (`windAt`), the first forecast time 39+ mph winds cover the spot, dissipation time, watch/hazard text in the
  Hurricane Center's own paragraphs, and the discussion folded under a disclosure.
- Not done: NHC's own "earliest reasonable arrival time of tropical-storm-force winds" product exists only as KMZ
  (`earliestArrivalTimeTSWindsGIS` in CurrentStorms.json); reading it would give an official arrival time. Storm surge
  watch/warning and peak surge files are listed there too.

## 4f. Local weather for a U.S. spot (LIVE Nov 11, 2026 on Randy's Go)

- Randy, Nov 11: make this "more of a local weather site like AccuWeather as well": checking a hurricane or tornado
  from your own location without ads. He approved the plan: U.S. first from the National Weather Service; no 30- or
  90-day daily forecasts (none are reliable); official wind chill / heat index for "feels like".
- All of it is read by the browser straight from `api.weather.gov` (CORS is open; no key). Module `LW` in `page.html`:
  `lwLoad`, `lwPoint` (grid lookup, cached 12 h in localStorage `wxpt`), `lwObs` (nearest of four stations with a
  temperature from the last 3 h), `lwAlertHtml`, `lwNowHtml`, `lwHourlyHtml`, `lwDailyHtml`, `lwSections`.
  Refresh: alerts every 2 min, station reading every 10, forecast every 30.
- "Your spot" for a U.S. spot now leads with the Weather Service's own list of every alert at the point (all types,
  which closes the "river flood and marine warnings are not mapped" gap), each with "What to do" (the alert's
  instruction) and the full text folded. Then Right now, Next 24 hours (a sideways-scrolling table), Next 7 days (day and
  night paired; tap for the full wording), then storms, the severe weather outlook and quakes as before. The older
  polygon method remains the fallback and still supplies nearby warnings and projected arrival times.
- Times in the local sections use the spot's time zone from the Weather Service. Re-rendering keeps open sections
  open and the hourly table's scroll position.
- Privacy line changed: for a U.S. spot the browser sends the coordinates (two decimals) to the Weather Service;
  nothing comes to this site.
- A point outside NWS coverage answers 404 and the panel says so. Coordinates are sent without trailing zeros because
  the Weather Service redirects 43.10 to 43.1.
- Built against real answers fetched through a throwaway branch `probe-nws` (`api/probe.js`, api.weather.gov only),
  emptied after this went live (the probe file is removed from the branch; the branch itself could not be deleted
  from the build workspace and can be deleted in GitHub). Not yet seen in a real browser against the live Weather Service.
- Not built yet: radar loop; notifications when the page is closed. Canada and the rest of the world: see 4g.

## 4g. Local weather for Canada, and a labeled computer model everywhere else (LIVE Nov 11, 2026 on Randy's Go)

Randy, Nov 11: "Add Canada / Show computer model everywhere else".

- New module `GW` in `page.html`, right after the U.S. module `LW`. `gwWant()` picks the source: `''` = U.S. Weather Service
  (unchanged), `'ca'` = Environment and Climate Change Canada, `'om'` = Open-Meteo model. A spot labeled U.S. where the Weather
  Service answers "not covered" (404/400) falls through to Canada (if inside a rough Canada box) and then to the model.
- **Canada** (`api.weather.gc.ca`, read by the browser, CORS open): nearest forecast city from
  `collections/citypageweather-realtime/items?bbox=` (boxes widen in four steps, limit 12; the city id is cached 7 days in
  localStorage `wxca`, refreshes use `/items/{id}`); current conditions, 24 hourly rows, the day and night periods in
  Environment Canada's own words. Alerts from `collections/weather-alerts/items?bbox=` around the spot, kept only if the
  published polygon contains the spot, status is not "ended" and it has not expired. Warning type drives the red verdict.
  The city name and its distance are always shown. Canada has no time zone in the feed, so times use the device's zone and say so.
  `properties=` is NOT supported on the citypage collection (400). ECCC calls this API experimental; the page says so.
- **Everywhere else** (`api.open-meteo.com/v1/forecast`, `timezone=auto`): current, 24 hours, 7 days. Every heading says
  "(computer model)"; the notes say it is not a measurement, not an agency forecast, and never carries warnings. Times are the
  spot's own clock time as Open-Meteo wrote them (parsed as written, never shifted). If the units in the reply are not °C and
  km/h the reply is rejected, so a number is never mislabeled. Weather-code words are the WMO table in `WMO`.
  Licence: free for non-commercial use, CC BY 4.0, credit "Weather data by Open-Meteo.com" (in the panel and the footer).
  If the desk ever carries ads or sells anything, this needs their paid plan.
- Units outside the U.S.: °C and km/h first, °F and mph beside them. Refresh: Canadian alerts 5 min, forecasts 15 min.
- Privacy line updated: coordinates (to about half a mile) go to the service that covers the spot.
- Tested in a browser against saved real replies (Richmond Hill city page, three Vancouver rainfall warnings, Mexico City model
  reply), plus feed-down cases and the U.S. path. **Not yet seen against the live feeds from a real browser** (this workspace
  cannot reach them); Open-Meteo's browser access (CORS) in particular is unverified until Randy opens the preview.
- Not done: Canadian and Mexican warnings drawn on the map; French text; a °C/°F switch; Mexico's official forecast (no open feed found).

## 4h. Tracking: pick a storm or warning and watch it (LIVE Nov 11, 2026 on Randy's Go)

Randy, Nov 11: anyone must be able to "pinpoint/select" a hurricane, tornado or severe storm "and watch it. This could help save a life".

- Module "tracking" near the end of `page.html` (`trk`, `trkStart`, `trkFind`, `trkCheck`, `trkRender`). No new feed and no
  new estimate: it repeats what the feeds already say about one chosen thing and measures it against "Your spot".
- What can be tracked: an NHC storm (`storm:<id>`), a GDACS storm outside NHC's area (`wstorm:<id>`), and a Tornado, Severe
  Thunderstorm or Flash Flood Warning (`cell:<key>`). "Track this" buttons (`data-tk`) are in the map popup, the red tornado
  banner (tapping a banner line now opens that warning with the button), and the "Your spot" storm and warning lists.
- A warning's identity is its VTEC event (office.hazard.significance.number, `vtecKey`), added to `liveCells` as `key`, so it
  survives the Weather Service's updates. If that event is gone and another warning of the same kind is within 25 miles
  (40 km), the card switches to it and says so in words. If nothing matches, the card says it is no longer in effect and
  that this is not an all-clear. If the 60-second feed is stale the card says it cannot confirm, never "ended".
- The card (`#trk`) is fixed to the bottom of the screen, above the full-screen map too. Compact on phones (More / Less).
  It shows: covers your spot or distance to the nearest edge, projected arrival at the spot (same straight-line method as
  before), in effect until, storm motion, towns along the path; for hurricanes category, movement, distance, closest forecast
  approach, advisory. Changes (new advisory, extended, upgraded tags, now covers your spot, ended, replaced) are announced in
  the card with a marker and time, a tone (Web Audio, "Sound on/off") and vibration where the phone allows. Three tones when
  a warning starts covering the spot.
- Map: frames the warned area plus the spot (if within 75 miles), dashed white outline on the warning, dashed ring and a
  "TRACKING" label on storms; turns radar on for warnings. Panning or zooming stops the auto-centering ("Re-center map").
- Screen Wake Lock keeps the phone awake while tracking, where the browser supports it; the card says which.
- The choice is saved in localStorage `haztrk` and restored on reload (sound stays off until tapped: browsers require a tap).
- Limits, stated on the card: no live tornado position exists, only the warning area and stated motion; it works only while
  the page is open; outside the U.S. only hurricanes can be tracked.
- Tested in a browser with a constructed Tornado Warning in the real feed format (no real tornado warning was available to
  save): start, update (extended + observed + now covers spot), replacement by a new warning, end, reload, stop, map pan;
  and with the saved hurricane. **Not yet seen against a live warning.** Sound and wake lock cannot be tested here at all.

## 4i. Weather bar above the map (LIVE Nov 12, 2026 on Randy's Go)

Randy, Nov 11-12: make the weather more prominent without ruining the look of the main page.

- One row (`#wbar`, a button) between the title and the map: current temperature and sky, the next two forecast periods
  (high / low), the highest rain-or-snow chance in the next 6 hours, and the alert status. Tapping it scrolls to "Your spot".
- It adds no data and no logic of its own: `barData()` reads the same `LW` / `GW` objects as the panel, and the alert status
  is copied from the verdict already rendered in "Your spot" (same words, same shape marker), so the two can never disagree.
- With a warning at the spot the alert moves to the top of the bar in a solid red block with the triangle marker.
- No spot: the bar is a single "Set your spot for local weather and alerts" button that jumps to the search box.
- Model forecasts are marked "(computer model)" in the bar too. A failed forecast says so instead of "Reading…".
- `renderBar()` is called at the end of every `renderSpot()`.

## 4j. Light look, a Top button, and a limit on dragging the map (LIVE Nov 12, 2026 on Randy's Go)

Randy, Nov 12: his mom would prefer a light map (light blue sea, cream or sand land); and "when moving the map around -
can't move back up in the map again".

- Light look: `:root[data-theme="light"]` redefines the same color variables (sea #B7D6EA, land #F2E8D0). Dark stays the
  default. "Light look / Dark look" button under the clock (`#themeBtn`), saved in localStorage `haztheme`. A link ending
  in `?theme=light` opens light and remembers it, so a link can be sent to someone already set up. A tiny script in the
  head applies it before the page paints. The map reads the variables through `readCss()`, so it follows.
- The "can't move back up" report could not be reproduced here. Two things that fit it were fixed: (1) `clampView()` keeps
  the middle of the map on the world, so it can no longer be dragged off into empty sea; (2) a fixed "Top" button
  (`#toTop`, phones and tablets only) because a finger on the map moves the map and never the page. If Randy still sees
  it, ask exactly what he was dragging and on which screen.
- Randy then pinned it down: on his phone he can drag the map up (to look south) but not down (to look north). The code
  has no such limit (tested both ways with a mouse), so the phone's browser is taking the downward drag for itself (pull to
  refresh or an in-app browser's swipe-down-to-close). Fix: the map canvas now cancels `touchstart` / `touchmove`
  (non-passive `preventDefault`) and sets `overscroll-behavior`. **Not verifiable here; needs Randy's phone.** If it still
  fails, ask which app the page is open in (Safari itself, or a link opened inside another app).

## 4k. Radar loop (LIVE Nov 12, 2026 on Randy's Go)

- "Radar loop" button at the top left of the map (`#rl`, shown when radar is on and live). It replays the past hour of
  NOAA's MRMS radar: about one scan every 6 minutes, up to 11 frames, for the area on screen. Play / pause, a slider, and
  the scan time with its age on every frame. The words "Past hour, observed. Not a forecast." stay under it.
- Scan times are NOAA's own: the `time` list in the layer's WMS GetCapabilities
  (`opengeo.ncep.noaa.gov/geoserver/conus/conus_bref_qcd/ows`, verified Nov 12: 60 times, about 2 minutes apart, two hours
  back, CORS open). Each frame is the same GetMap request the single radar image uses, plus `TIME=`.
- Backup when NOAA's list or image fails: Iowa State's fixed layers `nexrad-n0q-900913-m05m` … `-m50m` (verified in its
  capabilities). Those have no exact times, so frames are labeled "about N min before the latest scan" and the note says
  "backup source, times approximate".
- Frames are warped with the existing `warp()` at a capped pixel ratio (1.5) to keep phone memory down. Moving or zooming
  the map reloads the frames for the new view; new scans are picked up every 5 minutes. With "reduce motion" set on the
  device it does not auto-play; the slider still works.
- Tested with mock radar images and a mock time list in the real format. **Not yet seen against NOAA's live images.**
  The research probe was re-armed for this and removed again from `probe-nws`.

## 4l. Weather symbols and a brighter forecast (LIVE Nov 12, 2026 on Randy's Go)

Randy, Nov 12: "How do we brighten this up and add little weather symbols" in the weather section.
- `wxIco(kind,size)` draws eleven small pictures as inline SVG (sun, moon, partly sunny, partly cloudy night, cloud, rain,
  snow, rain-and-snow, thunderstorm, fog, wind). No image files and no emoji (emoji look different on every phone).
- The picture is chosen from the forecast's own words: `wxKind(text,night)` for the Weather Service and Environment Canada,
  `wmoKind(code,night)` for the model's weather code. Night comes from the forecast's own day/night flag or from that
  place's sunrise and sunset (`nightAt`). If no word matches, no picture is shown. The words always stay beside the picture.
- Where: beside the big temperature in "Right now", above each hour's temperature, beside each day's name, and in the weather
  bar. Highs are warm-colored and lows cool-colored (`--hi`, `--lo`) with the words "High" and "Low" kept; rain bars are blue.
- Each picture has its own shape, so it does not depend on color.

## 5. Open list

1. **NASA FIRMS fire detections** (every hotspot, not just big fires): needs `FIRMS_MAP_KEY` in Vercel; aggregate
   server-side to a grid (a world day of VIIRS is tens of thousands of rows).
2. Campi Flegrei official alert level (Italian Civil Protection) has no machine-readable feed; Toba (PVMBG) and Valles
   likewise. Revisit if a feed appears.
3. (Done on branch `one-map`, see 4c.) One map engine for North America and the world.
4. World page has no snapshot fallback (`data.js` is NA-only); if `/api/world` fails the lists say "not reachable".

## 6. Gotchas

- The Claude workspace cannot reach USGS, NASA, GDACS etc. directly. Research goes through the `probe-gn` preview branch of
  `global-unrest-desk` (`api/probe.js`, host allowlist; push with `--no-verify`; never merge). Read protected previews with
  the Vercel MCP `web_fetch_vercel_url`; big answers land in a tool-results file (parse `json.load(f)['text']`).
- Local screenshots: serve files by routing in Playwright and fulfil `/api/world` from a saved copy; USGS/NASA requests
  fail locally (blocked), which is expected.
- `.sw` is the layer-chip swatch class; don't reuse it (space weather boxes are `.swc`).
- Saved layer choices live in localStorage `worlddesk`; new layers merge into saved state by key.

- **Oct 25: "Built by Randy Barnhill" credit line live** (Randy: self-marketing). Small line under the Desks bar on every desk (class `rbby`, just after `<!--/BDK-->`; on Hazard World it sits right after `<!--BDK-->` because build_site.py copies only the BDK block). It links to the About the Builder page at https://www.thewireandledger.com/builder (bio, the five desks as a portfolio, "Work with me", Email button; the address is assembled in script against scrapers). On The Wire & Ledger the line sits under the tagline.

## Oct 27, 2026: World map markers (live Oct 27)
- `wrapDraw` now draws one copy of each point (the copy nearest the map's middle). Before, points near the dateline
  (Taupō, Pacific quakes) showed twice on the full-world view, one copy cut in half at the edge.
- Caldera rings scale with zoom (radius 4.5 to 9 px, `view.k*3.3`) so Yellowstone, Long Valley and Valles don't pile up
  on a phone; VEI 8 calderas draw last so Yellowstone is never covered. Desktop size unchanged.

- **Nov 4, 2026: Global Vaccine Desk added to the Desks row** (https://global-vaccine-desk.vercel.app, chip colour #C2418F, label "Global Vaccine Desk" / "Vaccine"), last in the row after Overhead Now, on every site in the network (Randy: "Yes" to adding it everywhere).

## Nov 12, 2026: the light or dark look carries between desks (LIVE Nov 12, 2026)
Randy: if someone picks dark (or light) on one desk, every other desk they open should match; each desk keeps its own switch.
- The sites are on different addresses, so a saved choice cannot be shared. Instead a small script (comment "Desk network: the
  light or dark look") adds `?theme=light|dark` to any link to another desk at the moment it is tapped, using the look the
  visitor chose with a switch (Randy, Nov 12: "viewer choice ... carries through"). A visitor who never pressed a switch gets
  each desk's own default. Each desk reads `?theme=` from its own address, saves it as that desk's choice and applies it
  before the page paints.
- Per desk: Wire & Ledger key `theme` (front page and editions, builder, about); Weather Desk `haztheme`; Outbreak Desk `obtheme`;
  Earth Desk and Vaccine Desk `deskTheme` plus a new "Light look / Dark look" button beside the credit line (they had no
  switch); Overhead Now has one dark look only, so it just remembers an incoming choice and passes it on.
- LIVE Nov 12, 2026 on Randy's "Go on the look".

## Nov 12, 2026: map touch fixes after Randy reported "still some bugs in the drag, expand, on the map" (LIVE Nov 12, 2026 ~1:20 pm CT on Randy's Go)
He gave no detail, so these are the faults found by reading the code and testing with touch emulation:
- Full screen ("expand"): the page behind is now pinned (`lockPage`: body `position:fixed`) and returns to the same scroll
  position on close. `overflow:hidden` on the body alone does not stop some phones scrolling the page under a fixed layer.
- A first finger down now clears any touch whose end was never reported (`e.isPrimary`), and `lostpointercapture` ends a
  touch. A leftover touch made the next one-finger drag act like a pinch (zoom or nothing instead of moving).
- Taps forgive more finger wobble (14 px for touch, was 6), so a tap on a storm is not mistaken for a drag.
- If Randy still sees a problem, ask: which desk, what the map did (jumped, zoomed, did not move, page moved instead), and
  whether the page was open in Safari or inside another app. Inside the Claude app a downward swipe closes the page; no
  website can override that.
- Randy then answered: Weather Desk, opened from a home-screen icon on his iPhone, and the map "wouldn't move one way".
  That could not be reproduced in emulation, so finger input was moved off pointer events: one-finger pan, two-finger pinch
  (with pan) and taps now come from `touchstart` / `touchmove` / `touchend` with the default cancelled (`TOUCH`, `tpts`,
  `tend`); the pointer handlers ignore `pointerType==='touch'` and still serve mouse and pen. Tested with touch emulation in
  all four directions, pinch, lifting one of two fingers, and tap. **Only Randy's phone can confirm it.** If it is still
  stuck, the next step is north / south / east / west buttons on the map. The Outbreak Desk still uses pointer events for
  fingers; port this there if it fixes the Weather Desk.

## Copy protection (Nov 15, 2026)
- Vercel no longer serves the build files or these notes. They're listed in `.vercelignore`, so only the page and the files it loads are public.
- The page has the BIG domain lock and watermark: a `<!--BIGLOCK-->` block added by `tools/lock.py`, allowed on hazard-desk.vercel.app, the vercel.app previews and claude.ai. Anywhere else, an "Unlicensed copy" overlay covers the page after 30 s. Watermark: `window.__BIGW = sha256('BIG|(c) 2026 Randy Barnhill|weather|0511ee2e4405')`.
- build_site.py re-adds the lock (fixed build id) every time it writes index.html.
- This deters copying; it doesn't stop it. Someone who knows what they're doing can strip the block. The proof of copying is the watermark plus the LICENSE.

## Iowa detonation watch (LIVE Nov 24, 2026, ~10:45 am ET, Randy: "Go")

**Randy's words:** "Can we monitor this blast when it happens and have dispersal patterns / Would be a great way to gain
some watchers/ followers", then "Build it - can we run any modeling from what's know about lead azide / The amount the
blast contains / Possible air patterns".
**The event:** the Army plans to detonate 68 drums of degraded lead azide (reported about 9,500 lb) at the Iowa Army
Ammunition Plant, Middletown, Iowa, planned 9:00 AM Central on Wed Nov 25, 2026, in two controlled detonations.

**What was built:** a "Watch" card above the map and a map overlay, both from the new `/api/airpath`:
- the plant marked on the map (the plant, not the blast: the Army has not published where inside the plant the drums are);
- three forward air paths from the planned time (A near the ground, B 260 ft, C about 1,800 ft above the ground), each
  a different line style and letter, with dots at 1, 3, 6 and 12 hours, and in words where each point is against a
  named city; the wind at the start; and, if the reader has set a spot, how close the nearest path passes;
- the reported quantity and one computed figure, about 6,800 lb of lead (71.1% of 9,500 lb), labelled as our arithmetic;
- links to the EPA results page, the Army advisory and EPA lead guidance.
The card hides itself after `showUntil` (Nov 28, 06:00 UTC). To reuse this for another event, change `EVENT` in
api/airpath.js; if the Army moves the time, change `planned` there.

**How the paths are worked out:** a marker is moved from the plant by NOAA forecast winds (HRRR/GFS through
open-meteo.com), the wind re-read each hour at the place the marker has reached and applied in 20-minute steps. It
stays at its height (no rising or sinking air), which is the main simplification against NOAA's HYSPLIT.

**What was deliberately NOT built (told to Randy):** any estimate of lead in the air or on the ground. That needs the
share of the lead that becomes airborne dust, the particle sizes and the cloud height, none of which is published (the
permit papers are partly redacted), and the Army is burying, wetting and misting to hold dust down. A made-up figure on
a public page could frighten or falsely reassure people who live there. The card says so in a boxed line. Do not add a
concentration or "danger zone" layer without a published source for the inputs.

**Not verified / open:** the exact blast point; the actual detonation time (the page only knows the planned one); the
EPA had not posted measured results when this was built. The city list used to describe points is a hand-entered list
of about 30 Midwest cities with rounded coordinates.

**After the first preview runs (Nov 24):** the middle path was moved from 590 ft to 260 ft because the NOAA models return
no wind at 180 m. The wind source refused a request twice during testing (once on Randy's phone: "The wind forecast is
not answering right now"), then answered on the next try. So the route now tries a failed run once more after 1.5
seconds, a failure is never cached, the page asks again after 45 seconds instead of 10 minutes, and the route reports
the source's own error text as `detail`. First real forecast (read 15:33 UTC Nov 24): winds from the NE and E, paths
heading SW into Missouri.
**Open, asked of Randy:** the copy-protection overlay ("Unlicensed copy") appears on Vercel preview addresses. Cause:
tools/lock.py allows `fv6ntdqpg5-pixels-projects.vercel.app` but compares whole dot-separated parts, and a preview
address is one part (`hazard-desk-<hash>-fv6ntdqpg5-pixels-projects`), so it never matches. Not changed; waiting on him.

**Detonation confirmed (Nov 25, ~9:20 am CT; LIVE on Randy's "Go", 9:23 am CT):** Randy: "Let's track it - looks like they detonated - please confirm".
Confirmed from The Wire & Ledger's own feed: the first headlines saying the Army had detonated were stamped 15:08 to
15:18 UTC (The Guardian, DW, Fox News, CBS News, The Hill, ABC News). No exact minute and no official post-blast
statement was readable at the time (fetched article pages were still the pre-blast versions). `EVENT.confirmed` was
added and the card now leads with "Detonated", names those outlets, and says the paths still start at the planned 9:00.

## Earth Desk link removed from the Desks row (LIVE Nov 27, 2026 ~10:20 am CT; Randy: "Go")
The Earth Desk (the-ledger-of-the-earth) was idled on Nov 27, 2026: Randy said its data is the hardest to get right and it stays in its repo "for future use and refinement". Asked whether the other desks should stop linking to it, he said: "Yes - remove the links for now".
- The Earth Desk link is out of this site's Desks row. Where this repo has a site check (`tools/sitecheck.mjs`), the Earth Desk is out of its list of sister sites, or the check would fail for a link that was removed on purpose.
- Its host stays in the look-carrying script's host list on purpose (harmless, and one less edit when the desk returns).
- To put it back: restore the link (and the sister-site entry) from git history; the Earth Desk repo's MAINTAIN.md has the rest.

## Vaccine Desk link removed (LIVE Nov 27, 2026 ~4:20 pm CT; Randy: "Go")
Randy, Nov 27, 2026 ~4:07 pm CT: "Let's do the same with the vaccine desk as we [did with] the earth desk / We can cover some of that inside of the outbreak desk - they're related". So the Global Vaccine Desk is idled the way the Earth Desk was that morning: kept in its repo, its monthly refresh task paused, a PAUSED line on its page, and no desk links to it.
- Here: the Vaccine Desk link is out of this site's Desks row (on The Wire & Ledger also the card on the Health page and the entry on the builder page). Its host stays in the look-carrying script's host list on purpose.
- Open: which vaccine material moves into the Outbreak Desk is Randy's call and is not built; see the Outbreak Desk's HANDOFF.md.
- To put it back: restore the link from git history; the Vaccine Desk repo's REFRESH.md has the rest.

## 4n. Terrain map and the Earthquake globe page (LIVE Nov 30, 2026 ~1:10 pm CT on Randy's "Go")
Randy, Nov 30, 2026, after the Pacific Rim Quake Check globe got NASA terrain: "Now back to the earth quake tracker - which will go on the weather desk I'm thinking", then "Like the idea of a button on the weather desk / We need to get the weather desk map looking this good too".
- **Terrain layer** (`drawTerrain`, `TER`): NASA GIBS tiles of Blue Marble shaded relief + bathymetry (`BlueMarble_ShadedRelief_Bathymetry`, EPSG:3857 GoogleMapsCompatible, levels 2 to 8, public domain, CORS open) drawn under everything in the map's own Mercator. First layer in LAYERS, on by default; a saved `hazdesk` setting without `terrain` keeps the default. Level 2 is preloaded; while closer tiles load, the nearest loaded parent tile is enlarged. Past level 8 (about 600 m a pixel) the picture is enlarged and blurs. A wash over it (dark look 34% dark, light look 6% white) keeps radar and warnings readable; with terrain on, coast/state lines are light and, in the light look, map labels switch to light text on a dark edge (`TLT` in `label`). Turning Terrain off gives the old plain map exactly. Sources paragraph credits NASA GIBS.
- **Earthquake globe page** `/quakes/` (static files in `quakes/`: index.html, map-data.json, land-50m.json, earth.jpg 0.7 MB). The globe from the Pacific Rim Quake Check (claude.ai artifact RVQBccMyxH3p5iedT5SDf1): d3 orthographic on canvas, turns freely over the poles, spin button, NASA Blue Marble surface (equirectangular 4096x2048, raster per pixel), Terrain switch. **Live:** reads the USGS FDSN catalog in the browser (M4.5+, last 90 days); if that fails it shows the saved copy and says so. Labels by rule: the largest quakes of the last 7 days, M6+, up to four. Plate boundaries (Bird 2003 PB2002, ODC-By) and GPS arrows are from the Nov 30 report data and do not update; the written report under the globe is dated (data pulled Nov 30, 2026, GPS to Nov 14). Carries the desk's light/dark look (`haztheme`).
- **Button:** `.qglobe` card under the View row, plus a "globe →" link on the world quake list.
- **Rebuild the page:** the report's code is in `tools/quakes/` (fetch.py, analyze.py, gps.py, mapdata.py, build.py, template.html, build_desk.py). It expects the working folder layout data/, out/ of the original report; build_desk.py writes `quakes/`.
- **Not verified:** spin smoothness on a real phone (about 9 to 10 frames a second in the cloud workspace, which has no graphics chip); terrain on Randy's phone.

## 4o. Earthquake globe memory fix for phones and preview lock fix (LIVE Nov 30, 2026 ~5:30 pm CT on Randy's "Go")
Randy reported the Outbreak Desk closing when he swiped after its terrain went live ("The outbreak desk keeps closing the site when I swipe on it"); `/quakes/` loads its picture the same way (4096 picture, its canvas and pixel copy, about 67 MB, plus a new frame buffer each redraw). Same fix: phones load `quakes/earth-2k.jpg`, the loading canvas is released, one frame buffer is reused (`off._im`; not `off.id`, which is the canvas element's own id), phone detail capped at 1.5x. The Weather Desk map itself uses NASA tiles and was not affected.
- **Copy lock and preview links** (same branch, Nov 30, 2026; Randy: "And I keep getting booted out of preview"): `tools/lock.py` matched allowed addresses only on dot-joined endings, but Vercel previews join the team name with a dash, so previews showed "Unlicensed copy" after 30 seconds. A dash-joined ending may now match the team entry (ALLOW[4]) only; look-alike addresses stay locked. Same fix as the Outbreak Desk.

## 4p. Earthquake Globe: live numbers, ground movement monthly or after an M7.5+, labels inside the frame, same map controls on every desk (LIVE Nov 30, 2026 ~5:55 pm CT on Randy's "Go")
Randy, Nov 30, 2026, asked whether the quake page was done; told the written report would go stale, he chose: "Refreshed monthly - this is for ground movement right?", then "Hang on - we'll do monthly unless there's an 8.0 or greater - that triggers a refresh".
- **The page no longer carries any hand-written number.** `tools/quakes/desk_page.py` builds `quakes/index.html` from `tools/quakes/template.html` (the report template) and replaces the dated Nov 30 report sections with ones the page fills itself when it opens:
  - **Live from USGS** (one shared fetch `window.QK`, M4.5+ last 90 days, also used by the globe; plus M6+ since Jan 1): last-30-day M5+ counts for the world, the rim and each of the twelve regions; this year's M7+ and M6+ so far; every M6+ of the last 30 days; the year bar chart's current year.
  - **Against `quakes/baseline.json`** (`tools/quakes/baseline.py <data dir>`, built once from the M5+ catalog since Dec 1996 to Nov 30, 2026: 364 back-to-back 30-day counts per region, and per full year the counts and day-of-year of every M6+ and M7+). Wording by fixed rule: above the 90th percentile "busier than usual", below the 10th "quieter than usual", else "within its usual range". Checked at build time: the live numbers matched the Nov 30 report exactly (159 vs typical 130, 73rd percentile; 14 M7+ vs 14). Rebuild the baseline about once a year (needs the yearly CSVs from `tools/quakes/fetch.py`).
  - **Ground movement from `quakes/ground.json`** (`tools/quakes/ground.py`): fixed station speeds (six years, NA frame), the Vandenberg-Goldstone and Victoria-Penticton records, and for every M7.5+ of the past year the up to three nearest NGL stations within 1,000 km still reporting, with daily positions and the step (median 14 days after minus 14 before; null until the data arrives, and the page says so). The Jul 17, 2026 M7.3 / CN25 stays as the worked example (step now 6.4 mm S, 2.3 mm W by this fixed rule; the Nov 30 report's 6.8 / 2.4 used slightly different windows). The globe's GPS arrows now use these station speeds (`window.setStations`). Tested the big-quake path with M7.4+ standing in: it found and charted real stations (Panama, Indonesia, Venezuela, Japan, Tonga).
- **Refresh: `.github/workflows/ground.yml`**, daily 09:37 UTC: asks USGS for M7.5+ and runs `ground.py --auto`, which refreshes only on the 1st of the month (UTC), or every day for 30 days after an M7.5+ (Randy first said 8.0, then "Okay - we're good with 7.5": about 5 a year since 1997 against 1 for 8.0+, and 7.5+ moves stations measurably at a few hundred km) (GPS data lands about two weeks after the day it measures). Commits only `quakes/ground.json`, as Randy's account, to main (data only, like the other refresh routines). One try, no sleeps or retries: a failed run tries again the next day.
- **Labels:** the globe's quake labels try four positions, avoid each other and the zoom buttons, stay inside the frame and are shortened with an ellipsis if too long (one ran off the edge on a phone).
- `tools/quakes/build_desk.py` (the old post-processor) is removed; the Pacific Rim Quake Check artifact (claude.ai RVQBccMyxH3p5iedT5SDf1) stays as the dated Nov 30 report.
- **Same map controls on every desk** (same branch; Randy: "Map should expand just like the others as well - want to keep continuity across controls in the sites - looks unprofessional if someone has to figure out new controls for each map"). Standard: one joined stack at top right, 40 x 38 px, order + / - / reset (ALL or NA) / map-specific extras / terrain (mountain, dark when on) / full screen (&#x26F6;, hidden while full); full screen closes with the "x Close map" pill at top left, Escape or back. Earthquake Globe: round separate buttons replaced by that stack, home icon became ALL, the Terrain checkbox became the mountain button, and it now has full screen (`setFull`, fills the window; the globe re-sizes to it). Weather Desk map: mountain button `#zter` kept in step with the Terrain layer chip (`terBtn`), full-screen icon now &#x26F6;, its in-stack x replaced by the Close map pill, and the radar-loop strip moves down 48 px in full screen to clear the pill. The Outbreak Desk got the same button size on its own branch `map-controls`.

## 4q. Earthquake Desk: breaking alert and a report page for every M7.5+ (LIVE Nov 30, 2026 ~6:25 pm CT on Randy's "Go")
Randy, Nov 30, 2026: "Okay - can a large 7.5 quack trigger an article that we generate ourselves and go on a headline", then (asked: a strip above the headlines, kept out of the ranked list; Spanish too?) "Yes [on] both desks - and like a breaking news headline".
- **Report page `quakes/event.html?id=<USGS event id>`** (`&lang=es` for Spanish): every sentence is a fixed template filled from data when the page opens, never written by hand or by AI for a given quake. It shows magnitude (and type), depth with shallow / intermediate / deep (same cut-offs as the globe key: under 70 km, 70 to 300, over 300), time in UTC and the reader's own time, the USGS review status (reviewed, or automatic and subject to change), the USGS PAGER alert with USGS's own level definitions (green 0 deaths and under $1M; yellow 1-99 or $1M-$100M; orange 100-999 or $100M-$1B; red 1,000+ or over $1B; the higher of the two sets the level; from earthquake.usgs.gov/data/pager/background.php), the USGS tsunami flag worded as USGS defines it (set for large quakes in ocean regions; does not by itself say a tsunami happened) with tsunami.gov for warnings, felt reports, how often 7.5+ happens (5.2 a year, 1997-2025, from `baseline.json`, which now has `m75` per year), aftershocks (live: M4.5+ within 100 km since, ten largest), GPS steps from `ground.json` when the stations' data has arrived, and links to USGS, tsunami.gov and the globe. It never states deaths, damage or predictions and says so. Bad or unknown id: "USGS has no earthquake with this id."
- **Alert strip on the Weather Desk main page** (`#qbrk`, under the header): any M7.5+ in the USGS catalog in the last 24 hours, read in the browser every 5 minutes; "BREAKING" tag, our headline ("Magnitude 7.7 earthquake 10 km WSW of ..."), "Our Earthquake Desk · USGS data · N min ago", links to the report. Hidden when there is none. Look-test: `?quaketest=1` shows the most recent 7.5+ of the past year, marked "Test of the strip · this quake is not new".
- The Wire & Ledger carries the same item in its BREAKING strip (its branch `quake-breaking`).


## Dec 2, 2026: Star Atlas added to the Desks row (LIVE ~8:43 pm CT; Randy: "Go")
Randy launched a new desk, Star Atlas (https://star-atlas-three.vercel.app, repo fv6ntdqpg5-pixel/star-atlas), and added it to
The Wire & Ledger's Desks row the same evening; then: "As always - work down the list" (next on the list: link it from the
other desks). Here: "Star Atlas" (dot #3A9BDC) added at the end of the Desks row; `star-atlas-three` added to the look-carrying
script's host list; `tools/sitecheck.mjs` now also expects a Star Atlas link in the Desks row.

## Dec 2, 2026 (late): Star Atlas link moved to stars.thewireandledger.com (LIVE ~8:57 pm CT; Randy: "Go")
Randy picked a better address for Star Atlas: stars.thewireandledger.com (old star-atlas-three.vercel.app still works). Desks
row link now points there; the look-carrying script matches it (`(www\.|stars\.)?thewireandledger\.com`); site check expects it.
