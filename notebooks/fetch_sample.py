"""Rebuild the frozen sample the response-time notebook reads.

Downloads every 311 request created Monday 2026-10-19 through Sunday 2026-10-25
(New York local time, as the API stores it), then draws 10,000 at random with a
fixed seed. A fixed past week is used instead of the newest records because the
newest records are hours old: most slow complaints would still be open, and the
response times would be cut off at the age of the download.

Run from the repository root:  python -m notebooks.fetch_sample
"""

import gzip
import json
from pathlib import Path

import pandas as pd
import requests

from src.config import NYC_311_API_URL, SOCRATA_APP_TOKEN
from src.extract import FIELDS

WEEK_START = "2026-10-19T00:00:00"
WEEK_END = "2026-10-26T00:00:00"
SAMPLE_SIZE = 10_000
SEED = 311
PAGE = 50_000
OUT = Path(__file__).parent / "data" / "311_sample_week_2026-10-19.json.gz"

# resolution_description is free text the analysis does not use; leaving it out
# keeps the committed sample small.
SELECTED = [field for field in FIELDS if field != "resolution_description"]


def download_week():
    headers = {"X-App-Token": SOCRATA_APP_TOKEN} if SOCRATA_APP_TOKEN else {}
    rows, offset = [], 0
    while True:
        response = requests.get(
            NYC_311_API_URL,
            params={
                "$select": ", ".join(SELECTED),
                "$where": f"created_date >= '{WEEK_START}' AND created_date < '{WEEK_END}'",
                "$order": "unique_key",
                "$limit": PAGE,
                "$offset": offset,
            },
            headers=headers,
            timeout=120,
        )
        response.raise_for_status()
        page = response.json()
        rows.extend(page)
        offset += len(page)
        if len(page) < PAGE:
            return rows


def main():
    week = pd.DataFrame(download_week())
    sample = week.sample(n=SAMPLE_SIZE, random_state=SEED).sort_values("unique_key")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT, "wt", encoding="utf-8") as handle:
        json.dump({"week_records": len(week), "records": sample.to_dict("records")}, handle)
    print(f"{len(week)} records in the week; wrote {SAMPLE_SIZE} to {OUT}")


if __name__ == "__main__":
    main()
