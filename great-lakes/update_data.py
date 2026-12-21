"""Download the latest Great Lakes ice data from NOAA GLERL and save it as data.json.

The website reads data.json, because NOAA's server answers browsers with a bot
check, so the page cannot load the data directly. A GitHub Actions workflow
(.github/workflows/update-ice-data.yml) runs this script once a day.

Run by hand:  python3 update_data.py
"""
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HISTORY_DAYS = 97  # the page shows 90 days; a few extra for the 7-day change
COLUMNS = "time,Superior,Michigan,Huron,Erie,America,GL_Total"  # "America" is Lake Ontario
BASE = "https://apps.glerl.noaa.gov/erddap/tabledap/glerlIce.json?" + COLUMNS
HEADERS = {"User-Agent": "GreatLakesIceWatch/1.0 (+https://maxhafner.github.io/great-lakes/)"}


def get(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    cutoff = (datetime.now(timezone.utc) - timedelta(days=HISTORY_DAYS)).strftime("%Y-%m-%dT00:00:00Z")
    latest = get(BASE + "&orderByMax(%22time%22)")
    history = get(BASE + f"&time%3E={cutoff}")
    out = {
        "source": "NOAA GLERL ERDDAP dataset glerlIce",
        "fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "latest": latest,
        "history": history,
    }
    path = Path(__file__).resolve().parent / "data.json"
    path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print("wrote", path, "latest:", latest["table"]["rows"][-1][0], "history rows:", len(history["table"]["rows"]))


if __name__ == "__main__":
    main()
