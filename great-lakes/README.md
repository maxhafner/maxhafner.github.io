# Great Lakes Ice Watch

A small website that shows the ice cover of each Great Lake:

- Lake-shaped ice fill meters for each lake
- The latest percentages from NOAA GLERL
- Trend lines for the last 90 days and the change over 7 days

## How the data gets to the page

NOAA's data server now answers browsers with a bot check, so the page cannot
load the data directly. Instead, `update_data.py` downloads the data and saves
it as `data.json`, and the page reads that file. On GitHub Pages, the workflow
`.github/workflows/update-ice-data.yml` runs the script twice a day.

If NOAA's server does not answer, the script keeps the saved data. The job only
fails once that data is more than 4 days old.

To update the data by hand:

```bash
python3 update_data.py
```

`server.py` still works as a local server with a live NOAA proxy:

```bash
python3 server.py --port 8080
```

## Data source

- NOAA GLERL ERDDAP dataset: https://apps.glerl.noaa.gov/erddap/info/glerlIce/index.html
- Columns used: `time, Superior, Michigan, Huron, Erie, America, GL_Total`.
  NOAA renamed the Lake Ontario column to `America` in late 2026.
