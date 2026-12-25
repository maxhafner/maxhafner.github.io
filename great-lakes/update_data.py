"""Download the latest Great Lakes ice data from NOAA GLERL and save it as data.json.

The website reads data.json, because NOAA's server answers browsers with a bot
check, so the page cannot load the data directly. A GitHub Actions workflow
(.github/workflows/update-ice-data.yml) runs this script twice a day. If NOAA
has nothing new, data.json is left as it is.

Two problems seen in December 2026 are handled here:
- NOAA's server can take more than 30 seconds to answer, so each request waits
  up to 90 seconds and is tried three times.
- The DNSSEC record of glerl.noaa.gov was wrong, so normal DNS lookups failed.
  In that case the address is looked up again without the DNSSEC check. The
  HTTPS certificate is still checked, so data from another server is rejected.

If NOAA does not answer at all, the saved data is kept. The job only fails (and
GitHub sends an email) once the saved data is more than MAX_AGE_DAYS old.

Run by hand:  python3 update_data.py
"""
import json
import socket
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HISTORY_DAYS = 97  # the page shows 90 days; a few extra for the 7-day change
COLUMNS = "time,Superior,Michigan,Huron,Erie,America,GL_Total"  # "America" is Lake Ontario
HOST = "apps.glerl.noaa.gov"
BASE = f"https://{HOST}/erddap/tabledap/glerlIce.json?" + COLUMNS
HEADERS = {"User-Agent": "GreatLakesIceWatch/1.0 (+https://maxhafner.github.io/great-lakes/)"}
TIMEOUT = 90  # seconds per request
WAITS = (15, 45)  # seconds between the three tries
MAX_AGE_DAYS = 4  # NOAA posts data one day late, so this allows an outage of about 3 days
# "cd=1" asks for the address without the DNSSEC check
DNS_SERVICES = ("https://dns.google/resolve", "https://cloudflare-dns.com/dns-query")

system_getaddrinfo = socket.getaddrinfo


def lookup_without_dnssec(host):
    for service in DNS_SERVICES:
        request = urllib.request.Request(
            f"{service}?name={host}&type=A&cd=1", headers={"Accept": "application/dns-json"}
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                answers = json.loads(response.read().decode("utf-8")).get("Answer", [])
        except (OSError, ValueError) as error:
            print("lookup failed at", service, error)
            continue
        addresses = [answer["data"] for answer in answers if answer.get("type") == 1]
        if addresses:
            return addresses[0]
    return None


def getaddrinfo(host, *args, **kwargs):
    try:
        return system_getaddrinfo(host, *args, **kwargs)
    except socket.gaierror:
        address = lookup_without_dnssec(host) if host == HOST else None
        if address is None:
            raise
        print("normal DNS lookup failed, using", address)
        return system_getaddrinfo(address, *args, **kwargs)


def get(url):
    for attempt in range(len(WAITS) + 1):
        try:
            request = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return json.loads(response.read().decode("utf-8"))
        except (OSError, ValueError) as error:
            if is_wrong_request(error) or attempt == len(WAITS):
                raise
            print(f"try {attempt + 1} failed ({error}), waiting {WAITS[attempt]} s")
            time.sleep(WAITS[attempt])


def is_wrong_request(error):
    """A 4xx answer means the request itself is wrong, so waiting does not help."""
    return isinstance(error, urllib.error.HTTPError) and error.code < 500


def age_in_days(saved):
    newest = saved["latest"]["table"]["rows"][-1][0]
    return (datetime.now(timezone.utc) - datetime.fromisoformat(newest.replace("Z", "+00:00"))).days


def main():
    socket.getaddrinfo = getaddrinfo
    path = Path(__file__).resolve().parent / "data.json"
    saved = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    cutoff = (datetime.now(timezone.utc) - timedelta(days=HISTORY_DAYS)).strftime("%Y-%m-%dT00:00:00Z")
    try:
        latest = get(BASE + "&orderByMax(%22time%22)")
        history = get(BASE + f"&time%3E={cutoff}")
    except OSError as error:
        if is_wrong_request(error) or saved is None or age_in_days(saved) > MAX_AGE_DAYS:
            raise
        # "::warning::" makes GitHub show the line on the page of the run
        print(f"::warning::NOAA did not answer ({error}). Kept the saved data, {age_in_days(saved)} days old.")
        return
    out = {
        "source": "NOAA GLERL ERDDAP dataset glerlIce",
        "fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "latest": latest,
        "history": history,
    }
    if saved and (saved.get("latest"), saved.get("history")) == (latest, history):
        print("no new data, latest:", latest["table"]["rows"][-1][0])
        return
    path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print("wrote", path, "latest:", latest["table"]["rows"][-1][0], "history rows:", len(history["table"]["rows"]))


if __name__ == "__main__":
    main()
