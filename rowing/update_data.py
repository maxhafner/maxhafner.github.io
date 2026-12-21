"""Download rowing conditions for Eleanor Boathouse (Chicago River) and save them as data.json.

The page loads current conditions live from NWS and USGS. data.json holds the
last 7 days for the trend charts, and is the backup when a live request fails.
A GitHub Actions workflow (.github/workflows/update-rowing-data.yml) runs this
script every 3 hours.

Sources:
- NWS observations at Chicago Midway Airport (KMDW): wind, gusts, air temperature, visibility
- NWS hourly forecast and active alerts for the boathouse location
- USGS gauge 05536137 (Chicago Sanitary and Ship Canal at Western Ave): water temperature

Run by hand:  python3 update_data.py
"""
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

DAYS = 7
STATION = "KMDW"
FORECAST = "https://api.weather.gov/gridpoints/LOT/75,71/forecast/hourly"
ALERTS = "https://api.weather.gov/alerts/active?point=41.8436,-87.6616"
WATER_SITE = "05536137"
HEADERS = {
    "User-Agent": "RowingConditions/1.0 (+https://maxhafner.github.io/rowing/)",
    "Accept": "application/geo+json, application/json",
}


def get(url, timeout=60):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def value(field):
    return field.get("value") if isinstance(field, dict) else None


def observations(start):
    """All observations since start, about one every 5 to 20 minutes, newest first."""
    url = f"https://api.weather.gov/stations/{STATION}/observations?start={start}"
    rows = []
    for _ in range(12):  # each page holds up to 500 observations
        page = get(url)
        for f in page.get("features", []):
            p = f["properties"]
            rows.append({
                "t": p["timestamp"],
                "tempC": value(p.get("temperature")),
                "windKmh": value(p.get("windSpeed")),
                "gustKmh": value(p.get("windGust")),
                "dir": value(p.get("windDirection")),
                "visM": value(p.get("visibility")),
                "text": p.get("textDescription") or "",
            })
        nxt = (page.get("pagination") or {}).get("next")
        if not nxt or not page.get("features"):
            break
        url = nxt
    # keep one observation per hour: the hourly reports carry gusts and visibility most reliably
    hourly = {}
    for row in rows:
        key = row["t"][:13]
        if key not in hourly or row["t"][14:16] == "53":
            hourly[key] = row
    return sorted(hourly.values(), key=lambda r: r["t"])


def forecast():
    periods = get(FORECAST)["properties"]["periods"][:36]
    return [{
        "start": p["startTime"],
        "tempF": p["temperature"],
        "wind": p["windSpeed"],
        "dir": p["windDirection"],
        "short": p["shortForecast"],
        "pop": value(p.get("probabilityOfPrecipitation")),
    } for p in periods]


def alerts():
    return [{
        "event": f["properties"]["event"],
        "headline": f["properties"].get("headline") or "",
        "ends": f["properties"].get("ends") or f["properties"].get("expires"),
    } for f in get(ALERTS).get("features", [])]


def water():
    url = (f"https://waterservices.usgs.gov/nwis/iv/?format=json&sites={WATER_SITE}"
           f"&parameterCd=00010&period=P{DAYS}D")
    series = get(url, timeout=120)["value"]["timeSeries"]
    if not series:
        return []
    hourly = {}
    for v in series[0]["values"][0]["value"]:
        t = datetime.fromisoformat(v["dateTime"]).astimezone(timezone.utc)
        hourly[t.strftime("%Y-%m-%dT%H:00:00Z")] = float(v["value"])
    return [{"t": t, "c": c} for t, c in sorted(hourly.items())]


def main():
    now = datetime.now(timezone.utc)
    start = (now - timedelta(days=DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    path = Path(__file__).resolve().parent / "data.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    out = {"fetched": now.strftime("%Y-%m-%dT%H:%M:%SZ")}
    # if one source fails, keep its previous data so the page still has something to show
    for key, fn in [("obs", lambda: observations(start)), ("forecast", forecast),
                    ("alerts", alerts), ("water", water)]:
        try:
            out[key] = fn()
        except Exception as error:  # noqa: BLE001
            print("failed:", key, error)
            out[key] = old.get(key, [])
    path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print("wrote", path, {k: len(v) for k, v in out.items() if isinstance(v, list)})


if __name__ == "__main__":
    main()
