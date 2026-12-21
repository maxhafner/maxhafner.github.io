// Rowing Conditions: loads current data live from NWS and USGS, falls back to
// data.json (saved every 3 hours by update_data.py), rates the conditions and
// draws the page.

const LAT = 41.8436;   // Eleanor Boathouse, Park 571
const LON = -87.6616;
const TZ = "America/Chicago";

const LIVE = {
  obs: "https://api.weather.gov/stations/KMDW/observations?limit=24",
  forecast: "https://api.weather.gov/gridpoints/LOT/75,71/forecast/hourly",
  alerts: `https://api.weather.gov/alerts/active?point=${LAT},${LON}`,
  water: "https://waterservices.usgs.gov/nwis/iv/?format=json&sites=05536137&parameterCd=00010&period=PT12H",
};

// The rating rules. Change the numbers here.
const RULES = {
  windYellow: 12,   // mph, sustained wind
  windRed: 20,
  gustYellow: 18,   // mph
  gustRed: 25,
  airRed: 32,       // °F: spray freezes on the boat and oars
  waterYellow: 50,  // °F: a fall into the water is dangerous
  visYellow: 2,     // miles
  visRed: 0.5,
  popYellow: 50,    // % chance of rain
  staleHours: 3,    // older data is not rated
};

const LEVELS = ["Good to row", "Row with care", "Stay off the water"];

// ---------- small helpers ----------
const $ = (id) => document.getElementById(id);
const mph = (kmh) => (kmh == null ? null : kmh * 0.621371);
const cToF = (c) => (c == null ? null : c * 9 / 5 + 32);
const fToC = (f) => (f - 32) * 5 / 9;
const round = (x) => (x == null ? "–" : Math.round(x));
const fmtTime = (d) => d.toLocaleTimeString("en-US", { timeZone: TZ, hour: "numeric", minute: "2-digit" });
const fmtHour = (d) => d.toLocaleTimeString("en-US", { timeZone: TZ, hour: "numeric" }).replace(" ", "").toLowerCase();
const fmtDay = (d) => d.toLocaleDateString("en-US", { timeZone: TZ, weekday: "short" });
const chicagoDate = (d) => d.toLocaleDateString("en-CA", { timeZone: TZ });
const COMPASS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"];
const compass = (deg) => (deg == null ? "" : COMPASS[Math.round(deg / 22.5) % 16]);

async function getJSON(url, ms = 15000) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), ms);
  try {
    const res = await fetch(url, { signal: ctrl.signal, headers: { Accept: "application/geo+json, application/json" } });
    if (!res.ok) throw new Error(res.status);
    return await res.json();
  } finally {
    clearTimeout(timer);
  }
}

// ---------- turn the raw API answers into the same shape as data.json ----------
function trimObs(raw) {
  return raw.features.map((f) => {
    const p = f.properties;
    return {
      t: p.timestamp,
      tempC: p.temperature?.value ?? null,
      windKmh: p.windSpeed?.value ?? null,
      gustKmh: p.windGust?.value ?? null,
      dir: p.windDirection?.value ?? null,
      visM: p.visibility?.value ?? null,
      text: p.textDescription || "",
    };
  }).sort((a, b) => a.t.localeCompare(b.t));
}
const trimForecast = (raw) => raw.properties.periods.slice(0, 36).map((p) => ({
  start: p.startTime, tempF: p.temperature, wind: p.windSpeed, dir: p.windDirection,
  short: p.shortForecast, pop: p.probabilityOfPrecipitation?.value ?? null,
}));
const trimAlerts = (raw) => raw.features.map((f) => ({
  event: f.properties.event, headline: f.properties.headline || "", ends: f.properties.ends || f.properties.expires,
}));
function trimWater(raw) {
  const s = raw.value.timeSeries[0];
  if (!s) return [];
  return s.values[0].value.map((v) => ({ t: new Date(v.dateTime).toISOString(), c: parseFloat(v.value) }));
}

// ---------- sunrise and sunset (sunrise equation, accurate to about a minute) ----------
function sunTimes(date) {
  const rad = Math.PI / 180;
  const jd = date.getTime() / 86400000 + 2440587.5;
  const n = Math.round(jd - 2451545.0 + 0.0008);
  const jStar = n - LON / 360;
  const M = (357.5291 + 0.98560028 * jStar) % 360;
  const C = 1.9148 * Math.sin(M * rad) + 0.02 * Math.sin(2 * M * rad) + 0.0003 * Math.sin(3 * M * rad);
  const lambda = (M + C + 180 + 102.9372) % 360;
  const jTransit = 2451545.0 + jStar + 0.0053 * Math.sin(M * rad) - 0.0069 * Math.sin(2 * lambda * rad);
  const sinDec = Math.sin(lambda * rad) * Math.sin(23.4397 * rad);
  const cosDec = Math.cos(Math.asin(sinDec));
  const cosW = (Math.sin(-0.833 * rad) - Math.sin(LAT * rad) * sinDec) / (Math.cos(LAT * rad) * cosDec);
  const w = Math.acos(cosW) / rad;
  const toDate = (j) => new Date((j - 2440587.5) * 86400000);
  return { rise: toDate(jTransit - w / 360), set: toDate(jTransit + w / 360) };
}
function isDark(t) {
  // compare with the sunrise and sunset of the same Chicago day (noon UTC+6 as the reference)
  const ref = new Date(chicagoDate(t) + "T18:00:00Z");
  const { rise, set } = sunTimes(ref);
  return t < rise || t > set;
}

// ---------- the rating ----------
function rate(c) {
  const red = [];
  const yellow = [];
  const text = (c.text || "").toLowerCase();
  if (/thunder|lightning|tornado/.test(text)) red.push("Thunderstorms or lightning");
  for (const a of c.alerts || []) {
    if (/thunder|tornado|warning/i.test(a.event)) red.push(a.event);
    else yellow.push(a.event);
  }
  if (c.wind != null && c.wind >= RULES.windRed) red.push(`Strong wind, ${Math.round(c.wind)} mph`);
  else if (c.wind != null && c.wind >= RULES.windYellow) yellow.push(`Wind ${Math.round(c.wind)} mph`);
  if (c.gust != null && c.gust >= RULES.gustRed) red.push(`Gusts to ${Math.round(c.gust)} mph`);
  else if (c.gust != null && c.gust >= RULES.gustYellow) yellow.push(`Gusts to ${Math.round(c.gust)} mph`);
  if (c.airF != null && c.airF < RULES.airRed) red.push(`Below freezing, ${Math.round(c.airF)} °F`);
  if (c.waterF != null && c.waterF < RULES.waterYellow) yellow.push(`Cold water, ${Math.round(c.waterF)} °F`);
  if (c.visMi != null && c.visMi < RULES.visRed) red.push("Fog, under half a mile of visibility");
  else if (c.visMi != null && c.visMi < RULES.visYellow) yellow.push(`Poor visibility, ${c.visMi.toFixed(1)} miles`);
  if (c.pop != null && c.pop >= RULES.popYellow) yellow.push(`${c.pop}% chance of rain`);
  if (/snow|sleet|freezing/.test(text)) yellow.push(c.text);
  if (red.length) return { level: 2, reasons: red.concat(yellow) };
  if (yellow.length) return { level: 1, reasons: yellow };
  return { level: 0, reasons: ["Light wind, no storms and no warnings"] };
}

const windMax = (s) => Math.max(...(String(s).match(/\d+/g) || [0]).map(Number));

// ---------- drawing ----------
function chart(el, series, opts) {
  const W = 840, H = 170, L = 38, R = 10, T = 10, B = 24;
  const all = series.flatMap((s) => s.points.map((p) => p.v)).filter((v) => v != null);
  if (!all.length) { el.innerHTML = '<p class="note">No data.</p>'; return; }
  const t0 = Date.now() - 7 * 86400000;
  const t1 = Date.now();
  let lo = Math.min(...all), hi = Math.max(...all);
  for (const line of opts.lines || []) { if (line.v >= lo - 8 && line.v <= hi + 8) { lo = Math.min(lo, line.v); hi = Math.max(hi, line.v); } }
  lo = Math.floor((lo - 2) / 5) * 5; hi = Math.ceil((hi + 2) / 5) * 5;
  if (opts.zero) lo = 0;
  const x = (t) => L + (t - t0) / (t1 - t0) * (W - L - R);
  const y = (v) => T + (hi - v) / (hi - lo) * (H - T - B);
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${opts.label}">`;
  const step = (hi - lo) / 5 >= 10 ? 10 : 5;
  for (let v = lo; v <= hi; v += step) {
    s += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="#eee"/>`;
    s += `<text x="${L - 6}" y="${y(v) + 4}" font-size="11" fill="#5f6368" text-anchor="end">${v}</text>`;
  }
  // a tick at each Chicago midnight
  for (let d = 0; d <= 7; d++) {
    const day = new Date(t1 - d * 86400000);
    const mid = new Date(chicagoDate(day) + "T06:00:00Z"); // midnight CST
    if (mid.getTime() < t0) continue;
    s += `<line x1="${x(mid)}" x2="${x(mid)}" y1="${T}" y2="${H - B}" stroke="#e3e3e3"/>`;
    s += `<text x="${x(mid) + 4}" y="${H - 8}" font-size="11" fill="#5f6368">${fmtDay(new Date(mid.getTime() + 12 * 3600000))}</text>`;
  }
  for (const line of opts.lines || []) {
    if (line.v < lo || line.v > hi) continue;
    s += `<line x1="${L}" x2="${W - R}" y1="${y(line.v)}" y2="${y(line.v)}" stroke="${line.color}" stroke-dasharray="5 4"/>`;
    s += `<text x="${W - R - 2}" y="${y(line.v) - 4}" font-size="10.5" fill="${line.color}" text-anchor="end">${line.label}</text>`;
  }
  for (const ser of series) {
    const pts = ser.points.filter((p) => p.v != null && p.t >= t0);
    if (ser.dots) {
      for (const p of pts) s += `<circle cx="${x(p.t)}" cy="${y(p.v)}" r="2.2" fill="${ser.color}"/>`;
    } else if (pts.length) {
      s += `<polyline fill="none" stroke="${ser.color}" stroke-width="2" stroke-linejoin="round" points="${pts.map((p) => `${x(p.t).toFixed(1)},${y(p.v).toFixed(1)}`).join(" ")}"/>`;
    }
  }
  s += "</svg>";
  if (opts.legend) s += `<div class="note">${opts.legend}</div>`;
  el.innerHTML = s;
}

function render(data, sourceNote) {
  const now = new Date();
  const obs = data.obs.filter((o) => o.tempC != null && o.windKmh != null);
  const latest = obs[obs.length - 1];
  const water = data.water[data.water.length - 1];
  const ageH = latest ? (now - new Date(latest.t)) / 3600000 : Infinity;
  const waterF = water ? cToF(water.c) : null;

  $("updated").textContent = latest
    ? `Weather observed ${fmtTime(new Date(latest.t))}${water ? `, water measured ${fmtTime(new Date(water.t))}` : ""} (Chicago time). ${sourceNote}`
    : "No current data could be loaded.";

  // current status
  const status = $("status");
  if (!latest || ageH > RULES.staleHours) {
    status.className = "status level-none";
    $("status-label").textContent = "No current data";
    $("status-reasons").innerHTML = "<li>The latest weather data is too old to rate.</li>";
  } else {
    const nowHour = data.forecast.find((p) => new Date(p.start) <= now && now - new Date(p.start) < 3600000);
    const r = rate({
      wind: mph(latest.windKmh), gust: mph(latest.gustKmh), airF: cToF(latest.tempC), waterF,
      visMi: latest.visM == null ? null : latest.visM / 1609.34,
      text: latest.text + " " + (nowHour ? nowHour.short : ""), pop: nowHour ? nowHour.pop : null,
      alerts: data.alerts,
    });
    status.className = `status level-${r.level}`;
    $("status-label").textContent = LEVELS[r.level] + (isDark(now) ? " (but it is dark now)" : "");
    $("status-reasons").innerHTML = r.reasons.map((x) => `<li>${x}</li>`).join("");
  }

  // alerts
  const al = $("alerts");
  if (data.alerts.length) {
    al.classList.remove("hidden");
    al.innerHTML = data.alerts.map((a) => `<p><strong>${a.event}</strong>${a.ends ? ` until ${fmtTime(new Date(a.ends))}` : ""}. ${a.headline}</p>`).join("");
  } else al.classList.add("hidden");

  // tiles
  if (latest) {
    const w = mph(latest.windKmh), g = mph(latest.gustKmh);
    $("wind").textContent = `${round(w)} mph`;
    $("wind-sub").textContent = `${compass(latest.dir) ? "from " + compass(latest.dir) : "calm"}${g ? `, gusts ${round(g)} mph` : ", no gusts"}`;
    $("air").textContent = `${round(cToF(latest.tempC))} °F`;
    $("air-sub").textContent = `${round(latest.tempC)} °C · ${latest.text || ""}`;
  }
  if (water) {
    $("water").textContent = `${round(waterF)} °F`;
    $("water-sub").textContent = `${water.c.toFixed(1)} °C`;
  }
  const today = sunTimes(new Date(chicagoDate(now) + "T18:00:00Z"));
  const tomorrow = sunTimes(new Date(new Date(chicagoDate(now) + "T18:00:00Z").getTime() + 86400000));
  const nextRise = now < today.rise ? today.rise : tomorrow.rise;
  const daytime = now > today.rise && now < today.set;
  $("sun-label").textContent = daytime ? "Sunset" : "Sunrise";
  $("sun").textContent = fmtTime(daytime ? today.set : nextRise);
  $("sun-sub").textContent = daytime ? `Light now · sunrise tomorrow ${fmtTime(tomorrow.rise)}` : "Dark now: boats need lights";

  // next 24 hours
  const hours = data.forecast.filter((p) => new Date(p.start) > new Date(now - 3600000)).slice(0, 24);
  let lastDay = null;
  $("hours").innerHTML = hours.map((p) => {
    const t = new Date(p.start);
    const r = rate({ wind: windMax(p.wind), airF: p.tempF, waterF, text: p.short, pop: p.pop, alerts: [] });
    const day = chicagoDate(t);
    const dayStart = lastDay !== null && day !== lastDay;
    lastDay = day;
    const label = dayStart ? fmtDay(t) : fmtHour(t);
    return `<div class="hour l${r.level}${isDark(t) ? " dark" : ""}${dayStart ? " day-start" : ""}" title="${fmtDay(t)} ${fmtHour(t)}: ${LEVELS[r.level]}. ${p.short}. ${r.reasons.join("; ")}">
      <div class="h-time">${label}</div><div class="h-dot"></div>
      <div class="h-temp">${p.tempF}°</div><div class="h-wind">${windMax(p.wind)} mph</div></div>`;
  }).join("");

  // last 7 days
  const pts = (arr, f) => arr.map((o) => ({ t: new Date(o.t).getTime(), v: f(o) }));
  chart($("chart-wind"), [
    { points: pts(data.obs, (o) => mph(o.windKmh)), color: "#800000" },
    { points: pts(data.obs, (o) => mph(o.gustKmh)), color: "#c98a8a", dots: true },
  ], { label: "Wind over the last 7 days", zero: true, legend: "Line: sustained wind. Dots: gusts.",
       lines: [{ v: RULES.windYellow, color: "#b7791f", label: "care" }, { v: RULES.windRed, color: "#c62828", label: "stay off" }] });
  chart($("chart-air"), [{ points: pts(data.obs, (o) => cToF(o.tempC)), color: "#800000" }],
    { label: "Air temperature over the last 7 days", lines: [{ v: RULES.airRed, color: "#c62828", label: "freezing" }] });
  chart($("chart-water"), [{ points: pts(data.water, (o) => cToF(o.c)), color: "#1f5f8b" }],
    { label: "Water temperature over the last 7 days", lines: [{ v: RULES.waterYellow, color: "#b7791f", label: "cold water" }] });
}

function renderRules() {
  $("rules").innerHTML = `
    <div><h3><i style="background:var(--red)"></i>Stay off the water</h3><ul>
      <li>Thunderstorms, lightning or a weather warning</li>
      <li>Wind ${RULES.windRed} mph or more, or gusts ${RULES.gustRed} mph or more</li>
      <li>Air below ${RULES.airRed} °F</li>
      <li>Fog: under ${RULES.visRed} miles of visibility</li></ul></div>
    <div><h3><i style="background:var(--yellow)"></i>Row with care</h3><ul>
      <li>Wind ${RULES.windYellow} to ${RULES.windRed - 1} mph, or gusts ${RULES.gustYellow} to ${RULES.gustRed - 1} mph</li>
      <li>Water below ${RULES.waterYellow} °F (about ${Math.round(fToC(RULES.waterYellow))} °C): stay close to a launch</li>
      <li>Visibility under ${RULES.visYellow} miles, ${RULES.popYellow}% or more chance of rain, snow, or a weather advisory</li></ul></div>`;
}

async function main() {
  renderRules();
  let backup = null;
  try { backup = await getJSON("data.json?" + Date.now(), 10000); } catch (e) { /* no backup */ }
  const live = {};
  await Promise.all(Object.entries(LIVE).map(async ([key, url]) => {
    try { live[key] = await getJSON(url, key === "water" ? 30000 : 15000); } catch (e) { /* use backup */ }
  }));
  const data = { obs: [], forecast: [], alerts: [], water: [] };
  const missing = [];
  const pick = (key, trim) => {
    if (live[key]) { try { return trim(live[key]); } catch (e) { /* fall through */ } }
    missing.push(key);
    return backup ? backup[key] || [] : [];
  };
  // history comes from data.json; newer live readings are added on top
  const liveObs = pick("obs", trimObs);
  const histObs = backup ? backup.obs : [];
  const lastHist = histObs.length ? histObs[histObs.length - 1].t : "";
  data.obs = histObs.concat(liveObs === histObs ? [] : liveObs.filter((o) => o.t > lastHist));
  data.forecast = pick("forecast", trimForecast);
  data.alerts = pick("alerts", trimAlerts);
  const liveWater = pick("water", trimWater);
  const histWater = backup ? backup.water : [];
  const lastWater = histWater.length ? histWater[histWater.length - 1].t : "";
  data.water = histWater.concat(liveWater === histWater ? [] : liveWater.filter((o) => o.t > lastWater));
  const note = missing.length === 4 ? "Live data could not be loaded; showing the saved copy."
    : missing.length ? "Some live data could not be loaded; using the saved copy for it." : "";
  render(data, note);
}

main();
setInterval(main, 10 * 60 * 1000); // refresh every 10 minutes while the page is open
